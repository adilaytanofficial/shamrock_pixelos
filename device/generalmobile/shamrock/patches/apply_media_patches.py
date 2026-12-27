#!/usr/bin/env python3
"""Install the msm8974 (3.10 kernel) OMX video codec libraries in /vendor.

The upstream makefiles predate Treble and put the libraries in /system, where
the vendor OMX service cannot load them."""
import glob
import os
import re

TOP = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
ROOT = os.path.join(TOP, "hardware/qcom/media/msm8974")
MODULES = ("libOmxCore", "libmm-omxcore", "libstagefrighthw", "libc2dcolorconvert",
           "libOmxVdec", "libOmxVenc")

for path in glob.glob(os.path.join(ROOT, "**", "*.mk"), recursive=True):
    with open(path) as f:
        text = f.read()
    new = text
    for name in MODULES:
        pattern = r"(?m)^(LOCAL_MODULE[ \t]*:=[ \t]*%s[ \t]*\n)(?!LOCAL_PROPRIETARY_MODULE)" % re.escape(name)
        new = re.sub(pattern, r"\1LOCAL_PROPRIETARY_MODULE := true\n", new)
    if new != text:
        with open(path, "w") as f:
            f.write(new)

# The encoder links libgui without using it, which would keep it out of /vendor.
venc = os.path.join(ROOT, "mm-video-v4l2/vidc/venc.mk")
with open(venc) as f:
    text = f.read()
new = text.replace("libc2dcolorconvert libdl libgui", "libc2dcolorconvert libdl")
if new != text:
    with open(venc, "w") as f:
        f.write(new)

# Vendor modules see no platform headers unless they are declared.
EXTRA = ("LOCAL_HEADER_LIBRARIES += libutils_headers liblog_headers libcutils_headers media_plugin_headers "
         "libnativebase_headers libhardware_headers\n"
         "LOCAL_CFLAGS += -include pthread.h -include unistd.h\n")

for path in glob.glob(os.path.join(ROOT, "**", "*.mk"), recursive=True):
    if "mm-video-legacy" in path or "/test" in path:
        continue
    with open(path) as f:
        text = f.read()
    new = re.sub(r"(?m)^(include[ \t]+\$\(BUILD_(?:SHARED|STATIC)_LIBRARY\))",
                 lambda m: m.group(1) if EXTRA in text else EXTRA + m.group(1), text)
    if new != text:
        with open(path, "w") as f:
            f.write(new)

# Camera recording: with an opaque input format the encoder read every queued frame as a
# gralloc handle and rejected the camera's (fd, offset, size) handle with "Incorrect color
# format". Camera frames (both camera metadata types) take the camera path instead.
base = os.path.join(ROOT, "mm-video-v4l2/vidc/venc/src/omx_video_base.cpp")
CAMERA = ("(media_buffer->buffer_type == kMetadataBufferTypeCameraSource ||\n"
          "             media_buffer->buffer_type == kMetadataBufferTypeNativeHandleSource)")
EDITS = (
    ("    if (buffer->nFilledLen > 0 && handle) {\n",
     "    if (buffer->nFilledLen > 0 && handle && !" + CAMERA + ") {\n"),
    ("        /*Will enable to verify camcorder in current TIPS can be removed*/\n"
     "        if (media_buffer->buffer_type == kMetadataBufferTypeCameraSource) {\n",
     "        /*Will enable to verify camcorder in current TIPS can be removed*/\n"
     "        if " + CAMERA + " {\n"),
    ("        // Graphic-source meta-buffers queued with opaque color-format\n"
     "        if (media_buffer->buffer_type == kMetadataBufferTypeGrallocSource) {\n",
     "        // Graphic-source meta-buffers queued with opaque color-format\n"
     "        if " + CAMERA + " {\n"
     "            fd = media_buffer->meta_handle->data[0];\n"
     "        } else if (media_buffer->buffer_type == kMetadataBufferTypeGrallocSource) {\n"),
)
with open(base) as f:
    text = f.read()
for old, new in EDITS:
    if new not in text:
        if text.count(old) != 1:
            raise SystemExit("apply_media_patches: unexpected omx_video_base.cpp")
        text = text.replace(old, new)
        with open(base, "w") as f:
            f.write(text)

# The camera HAL records in NV21; the encoder assumed NV12 and swapped red and blue.
v4l2 = os.path.join(ROOT, "mm-video-v4l2/vidc/venc/src/video_encoder_device_v4l2.cpp")
ANCHOR = '                    DEBUG_PRINT_LOW("venc_empty_buf: camera buf: fd = %d filled %d of %d flag 0x%x",\n'
NV21 = "                    m_sVenc_cfg.inputformat = V4L2_PIX_FMT_NV21; // shamrock camera order\n"
with open(v4l2) as f:
    text = f.read()
if NV21 not in text:
    if text.count(ANCHOR) != 1:
        raise SystemExit("apply_media_patches: unexpected video_encoder_device_v4l2.cpp")
    with open(v4l2, "w") as f:
        f.write(text.replace(ANCHOR, NV21 + ANCHOR))

# Photo apps lock the preview to 30 fps, which caps exposure at 33 ms and leaves
# the picture nearly black indoors. Let exposure control slow down when the app
# is not recording.
import os as _os
_p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "../../../..",
                   "hardware/interfaces/camera/device/1.0/default/CameraDevice.cpp")
with open(_p) as _f:
    _s = _f.read()
if "shamrock: variable preview fps" not in _s:
    _old = """    if (mDevice->ops->set_parameters) {
        return getHidlStatus(mDevice->ops->set_parameters(mDevice, params.c_str()));
    }
"""
    _new = """    if (mDevice->ops->set_parameters) {
        // shamrock: variable preview fps outside recording
        std::string fixed(params.c_str());
        const std::string locked = "preview-fps-range=30000,30000";
        const size_t at = fixed.find(locked);
        if (at != std::string::npos && fixed.find("recording-hint=true") == std::string::npos) {
            fixed.replace(at, locked.size(), "preview-fps-range=7000,30000");
        }
        // shamrock: exposure control will not arm the LED while exposure is locked
        const std::string aeLocked = "auto-exposure-lock=true";
        const size_t lockAt = fixed.find(aeLocked);
        const bool wantsFlash = fixed.find("flash-mode=on") != std::string::npos ||
                                fixed.find("flash-mode=auto") != std::string::npos;
        if (wantsFlash && lockAt != std::string::npos) {
            fixed.replace(lockAt, aeLocked.size(), "auto-exposure-lock=false");
            ALOGI("shamrock: AE unlocked for flash");
        }
        return getHidlStatus(mDevice->ops->set_parameters(mDevice, fixed.c_str()));
    }
"""
    assert _old in _s, "CameraDevice.cpp setParameters not found"
    with open(_p, "w") as _f:
        _f.write(_s.replace(_old, _new))

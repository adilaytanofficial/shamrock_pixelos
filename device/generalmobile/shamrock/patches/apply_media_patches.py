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

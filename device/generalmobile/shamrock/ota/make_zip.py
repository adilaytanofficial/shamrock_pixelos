#!/usr/bin/env python3
"""Turn the OTA zip that "bacon" produces into the shamrock flashable zip.

The generated updater-script is replaced by the one below, the boot splash is added and the zip is
signed again with the key it was signed with.

  make_zip.py                      rewrite the newest zip in out/ (in place)
  make_zip.py IN.zip -o OUT.zip    work on a given zip
  make_zip.py --splash FILE        splash.img, or a 1080x1920 picture to convert
                                   (default: splash.img or splash.png next to this script)

  SHAMROCK_EXTRA_APPS="maps youtube ytmusic" (or "all") adds those apps to the zip. Recovery
  copies them to /data and they are installed as normal apps on the next boot. Unset: the zip
  and the installation are as usual.
"""
import argparse
import glob
import hashlib
import os
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../.."))
# Where the build's signing key can be: the device's own keys first.
KEY_DIRS = (os.path.join(HERE, "../keys"), os.path.join(ROOT, "build/target/product/security"))
SPLASH_ENTRY = "install/firmware-update/splash.img"
SPLASH_PARTITION = 11534336
WIDTH, HEIGHT = 1080, 1920
EXTRA_DIR = os.path.join(HERE, "../prebuilt/extra_apps")
EXTRA_ENTRY = "install/preload/"
# Header of the splash partition: magic, width, height, then zeros up to 512 bytes.
SPLASH_HEADER = (b"SPLASH!!" + WIDTH.to_bytes(4, "little") + HEIGHT.to_bytes(4, "little")).ljust(512, b"\0")

SCRIPT = """assert(getprop("ro.product.device") == "shamrock" || getprop("ro.build.product") == "shamrock" || abort("E3004: This package is for device: shamrock; this device is " + getprop("ro.product.device") + "."););
ui_print("*********************************");
ui_print("*                               *");
ui_print("*          Pixel OS 11          *");
ui_print("*     General Mobile 5 Plus     *");
ui_print("*                               *");
ui_print("*********************************");
ui_print("Build: @BUILD@");
ui_print("Target: @TARGET@");
ifelse(is_mounted("/system"), unmount("/system"));
show_progress(0.800000, 0);
ui_print("Patching system image unconditionally...");
block_image_update("/dev/block/bootdevice/by-name/system", package_extract_file("system.transfer.list"), "system.new.dat.br", "system.patch.dat") ||
  abort("E1001: Failed to update system image.");
show_progress(0.100000, 0);
ui_print("Patching vendor image unconditionally...");
block_image_update("/dev/block/bootdevice/by-name/vendor", package_extract_file("vendor.transfer.list"), "vendor.new.dat.br", "vendor.patch.dat") ||
  abort("E2001: Failed to update vendor image.");
delete_recursive("/data/system/package_cache");
ui_print("Flashing boot image...");
package_extract_file("boot.img", "/dev/block/bootdevice/by-name/boot");
@EXTRA@@SPLASH@set_progress(1.000000);
"""

SPLASH_STEP = """ui_print("Flashing splash...");
package_extract_file("install/firmware-update/splash.img", "/dev/block/bootdevice/by-name/splash");
"""

EXTRA_STEP = """ui_print("Copying extra apps to data: @APPS@");
ifelse(is_mounted("/data"), "", mount("ext4", "EMMC", "/dev/block/bootdevice/by-name/userdata", "/data", ""));
delete_recursive("/data/shamrock_preload");
package_extract_dir("install/preload", "/data/shamrock_preload") || abort("E4001: Failed to copy extra apps.");
"""

REQUIRED = ("boot.img", "system.new.dat.br", "system.transfer.list", "system.patch.dat",
            "vendor.new.dat.br", "vendor.transfer.list", "vendor.patch.dat",
            "META-INF/com/google/android/update-binary", "META-INF/com/android/metadata")


def newest_zip():
    zips = glob.glob(os.path.join(ROOT, "out/target/product/shamrock/PixelOS_shamrock-*.zip"))
    if not zips:
        sys.exit("make_zip: no PixelOS_shamrock-*.zip in out/; build with ./build_shamrock.sh bacon")
    return max(zips, key=os.path.getmtime)


def load_splash(path):
    if path is None:
        for name in ("splash.img", "splash.png"):
            if os.path.isfile(os.path.join(HERE, name)):
                path = os.path.join(HERE, name)
                break
        else:
            return None
    if path.endswith(".img"):
        with open(path, "rb") as f:
            data = f.read()
    else:
        from PIL import Image
        picture = Image.open(path).convert("RGB").resize((WIDTH, HEIGHT))
        data = SPLASH_HEADER + picture.tobytes("raw", "BGR")
    if not data.startswith(b"SPLASH!!"):
        sys.exit(f"make_zip: {path} is not a splash image (no SPLASH!! header)")
    if len(data) > SPLASH_PARTITION:
        sys.exit(f"make_zip: {path} is {len(data)} bytes, the partition holds {SPLASH_PARTITION}")
    return data


def extra_apps(value):
    """The apps named in SHAMROCK_EXTRA_APPS, as (name, [apk paths])."""
    available = sorted(n for n in os.listdir(EXTRA_DIR) if os.path.isdir(os.path.join(EXTRA_DIR, n)))
    names = available if value.strip() == "all" else value.replace(",", " ").split()
    apps = []
    for name in names:
        apks = sorted(glob.glob(os.path.join(EXTRA_DIR, name, "*.apk"))) if name in available else []
        if not apks:
            sys.exit(f"make_zip: unknown extra app {name!r}; available: {' '.join(available)}")
        apps.append((name, apks))
    return apps


def signing_key(source):
    """The key the input zip was signed with, found through its certificate."""
    cert = source.read("META-INF/com/android/otacert").strip()
    for directory in KEY_DIRS:
        for pem in glob.glob(os.path.join(directory, "*.x509.pem")):
            with open(pem, "rb") as f:
                if f.read().strip() == cert:
                    return pem, pem[:-len(".x509.pem")] + ".pk8"
    sys.exit("make_zip: the key that signed the input zip was not found")

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?")
    parser.add_argument("-o", "--output")
    parser.add_argument("--splash")
    args = parser.parse_args()
    source_path = args.input or newest_zip()
    output = args.output or source_path
    splash = load_splash(args.splash)
    extra = extra_apps(os.environ.get("SHAMROCK_EXTRA_APPS", ""))

    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(output))) as tmp, \
            zipfile.ZipFile(source_path) as source:
        missing = [n for n in REQUIRED if n not in source.namelist()]
        if missing:
            sys.exit(f"make_zip: {source_path} lacks {', '.join(missing)}")
        cert, key = signing_key(source)
        metadata = dict(line.split("=", 1) for line in
                        source.read("META-INF/com/android/metadata").decode().splitlines() if "=" in line)
        script = (SCRIPT.replace("@BUILD@", os.path.basename(source_path)[:-4].split("-", 1)[-1])
                  .replace("@TARGET@", metadata.get("post-build", "unknown"))
                  .replace("@EXTRA@", EXTRA_STEP.replace("@APPS@", " ".join(n for n, _ in extra)) if extra else "")
                  .replace("@SPLASH@", SPLASH_STEP if splash else ""))

        unsigned = os.path.join(tmp, "unsigned.zip")
        replaced = ("META-INF/com/google/android/updater-script", "META-INF/com/android/otacert", SPLASH_ENTRY)
        with zipfile.ZipFile(unsigned, "w", allowZip64=True) as target:
            for info in source.infolist():
                if info.filename in replaced or info.filename.startswith(EXTRA_ENTRY):
                    continue
                # Keep each entry's compression: the updater reads *.new.dat.br straight from the zip.
                with source.open(info) as entry, target.open(info, "w") as copy:
                    while True:
                        block = entry.read(1 << 20)
                        if not block:
                            break
                        copy.write(block)
            target.writestr("META-INF/com/google/android/updater-script", script, zipfile.ZIP_DEFLATED)
            if splash:
                target.writestr(SPLASH_ENTRY, splash, zipfile.ZIP_DEFLATED)
            for name, apks in extra:
                for apk in apks:
                    target.write(apk, f"{EXTRA_ENTRY}{name}/{os.path.basename(apk)}", zipfile.ZIP_STORED)

        signed = os.path.join(tmp, "signed.zip")
        subprocess.check_call([
            os.path.join(ROOT, "prebuilts/jdk/jdk11/linux-x86/bin/java"), "-Xmx3g",
            "-Djava.library.path=" + os.path.join(ROOT, "out/host/linux-x86/lib64"),
            "-jar", os.path.join(ROOT, "out/host/linux-x86/framework/signapk.jar"),
            "-w", cert, key, unsigned, signed])
        os.replace(signed, output)

    for suffix, algorithm in ((".md5sum", hashlib.md5), (".sha256sum", hashlib.sha256)):
        if os.path.isfile(output + suffix):
            digest = algorithm()
            with open(output, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    digest.update(block)
            with open(output + suffix, "w") as f:
                f.write(f"{digest.hexdigest()}  {os.path.basename(output)}\n")
    print(f"make_zip: {output} ({'with' if splash else 'WITHOUT'} splash, extra apps: {' '.join(n for n, _ in extra) or 'none'})")


if __name__ == "__main__":
    main()

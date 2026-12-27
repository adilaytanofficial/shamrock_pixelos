#!/usr/bin/env python3
"""Run every apply_*_patches.py and keep the mtime of files that end up unchanged.

The scripts rewrite their targets on each build, which made Soong recompile SystemUI,
Settings and their dependents although nothing had changed.
"""
import builtins, os, runpy, shutil, sys

SCRIPTS = ["framework", "settings", "audio", "external_apps", "font", "android17",
           "reboot_nav", "telephony", "media"]
HERE = os.path.dirname(os.path.abspath(__file__))

real_open, real_copyfile = builtins.open, shutil.copyfile
before = {}


def visible(data):
    return [line.strip() for line in data.splitlines() if line.strip()]


def remember(path):
    path = os.path.abspath(os.fspath(path))
    if path not in before and os.path.isfile(path):
        st = os.stat(path)
        with real_open(path, "rb") as f:
            before[path] = (f.read(), st.st_atime_ns, st.st_mtime_ns)


def tracking_open(file, mode="r", *args, **kwargs):
    if isinstance(file, (str, os.PathLike)) and any(c in mode for c in "wa+"):
        remember(file)
    return real_open(file, mode, *args, **kwargs)


def tracking_copyfile(src, dst, *args, **kwargs):
    remember(dst)
    return real_copyfile(src, dst, *args, **kwargs)


builtins.open, shutil.copyfile = tracking_open, tracking_copyfile
try:
    for name in SCRIPTS:
        script = os.path.join(HERE, "apply_%s_patches.py" % name)
        try:
            runpy.run_path(script, run_name="__main__")
        except SystemExit:
            pass
        except Exception as error:
            print("[shamrock-patches] %s failed: %r" % (name, error), file=sys.stderr)
finally:
    builtins.open, shutil.copyfile = real_open, real_copyfile
    for path, (data, atime, mtime) in before.items():
        if os.path.isfile(path):
            with real_open(path, "rb") as f:
                now = f.read()
            if now != data and visible(now) != visible(data):
                continue
            # Some patches add a blank line or indentation on every run; that is not a change.
            if now != data:
                with real_open(path, "wb") as f:
                    f.write(data)
            os.utime(path, ns=(atime, mtime))

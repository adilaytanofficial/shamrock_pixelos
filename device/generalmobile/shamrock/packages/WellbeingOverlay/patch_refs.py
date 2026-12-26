#!/usr/bin/env python3
"""Point the row backgrounds at Wellbeing's own shape 0x7f08041b (which the overlay replaces with a 28dp card).

Its resource names are obfuscated, so aapt2 cannot name it: the layouts are linked
with a placeholder (id/usage_layout, 0x7f0a0677) that is rewritten here.
Usage: patch_refs.py in.apk out.apk   (zipalign and sign out.apk afterwards)
"""
import struct
import sys
import zipfile

OLD, NEW = struct.pack("<I", 0x7F0A0677), struct.pack("<I", 0x7F08041B)
src, dst = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2], "w")
patched = 0
for info in src.infolist():
    if info.filename.startswith("META-INF/"):
        continue
    data = src.read(info)
    if info.filename.startswith("res/layout"):
        patched += data.count(OLD)
        data = data.replace(OLD, NEW)
    dst.writestr(info, data)
dst.close()
assert patched == 4, "expected one placeholder per card layout, found %d" % patched

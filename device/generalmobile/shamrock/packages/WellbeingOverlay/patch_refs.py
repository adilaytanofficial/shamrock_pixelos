#!/usr/bin/env python3
"""Point card backgrounds at the target drawables that the overlay replaces.

Wellbeing's resource names are obfuscated, so aapt2 cannot name them: each layout is
linked with a view id as a placeholder, and only android:background values are
rewritten here. Usage: patch_refs.py in.apk out.apk (then zipalign and sign).
"""
import struct
import sys
import zipfile

BACKGROUND = 0x010100D4
MAP = {0x7F0A0677: 0x7F08041B,   # id/usage_layout    -> card
       0x7F0A0099: 0x7F080477,   # id/app_bar         -> card_top
       0x7F0A064A: 0x7F08047B,   # id/toolbar         -> card_bottom_left
       0x7F0A04B5: 0x7F08038F}   # id/settings_layout -> card_bottom_right


def patch(data, seen):
    buf, off, resids = bytearray(data), 8, ()
    while off < len(buf):
        kind, header, size = struct.unpack_from("<HHI", buf, off)
        if kind == 0x0180:
            resids = struct.unpack_from("<%dI" % ((size - header) // 4), buf, off + header)
        elif kind == 0x0102:
            _, _, start, step, count = struct.unpack_from("<IIHHH", buf, off + 16)
            for i in range(count):
                at = off + 16 + start + i * step
                name = struct.unpack_from("<I", buf, at + 4)[0]
                dtype, value = struct.unpack_from("<BI", buf, at + 15)
                if name < len(resids) and resids[name] == BACKGROUND and dtype == 1 and value in MAP:
                    struct.pack_into("<I", buf, at + 16, MAP[value])
                    seen.add(value)
        off += size
    return bytes(buf)


src, dst = zipfile.ZipFile(sys.argv[1]), zipfile.ZipFile(sys.argv[2], "w")
seen = set()
for info in src.infolist():
    if info.filename.startswith("META-INF/"):
        continue
    data = src.read(info)
    if info.filename.startswith("res/layout"):
        data = patch(data, seen)
    dst.writestr(info, data)
dst.close()
assert seen == set(MAP), "placeholders not all found: %s" % [hex(x) for x in set(MAP) - seen]

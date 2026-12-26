#!/usr/bin/env python3
"""Apply Android 17 system fonts (variable Roboto) to the local framework tree."""
import os, re, shutil, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
SRC = os.path.join(ROOT, "device/generalmobile/shamrock/prebuilt/fonts")
DST = os.path.join(ROOT, "frameworks/base/data/fonts")
FONTS_XML = os.path.join(DST, "fonts.xml")
ROBOTO_SANS = '    <family name="sans-serif">\n        <font weight="100" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="100" />\n        </font>\n        <font weight="200" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="200" />\n        </font>\n        <font weight="300" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="300" />\n        </font>\n        <font weight="400" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="400" />\n        </font>\n        <font weight="500" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="500" />\n        </font>\n        <font weight="600" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="600" />\n        </font>\n        <font weight="700" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="700" />\n        </font>\n        <font weight="800" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="800" />\n        </font>\n        <font weight="900" style="normal">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="0" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="900" />\n        </font>\n        <font weight="100" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="100" />\n        </font>\n        <font weight="200" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="200" />\n        </font>\n        <font weight="300" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="300" />\n        </font>\n        <font weight="400" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="400" />\n        </font>\n        <font weight="500" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="500" />\n        </font>\n        <font weight="600" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="600" />\n        </font>\n        <font weight="700" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="700" />\n        </font>\n        <font weight="800" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="800" />\n        </font>\n        <font weight="900" style="italic">Roboto-Regular.ttf\n          <axis tag="ital" stylevalue="1" />\n          <axis tag="wdth" stylevalue="100" />\n          <axis tag="wght" stylevalue="900" />\n        </font>\n   </family>'

for name in ("Roboto-Regular.ttf", "RobotoFlex-Regular.ttf", "RobotoStatic-Regular.ttf"):
    src = os.path.join(SRC, name)
    dst = os.path.join(DST, name)
    if os.path.isfile(src):
        if not os.path.isfile(dst) or open(src, "rb").read() != open(dst, "rb").read():
            shutil.copyfile(src, dst)
            print(f"[shamrock-fonts] installed {name}", file=sys.stderr)
if os.path.isfile(FONTS_XML):
    data = open(FONTS_XML, encoding="utf-8").read()
    new = re.sub(r'    <family name="sans-serif">.*?</family>', ROBOTO_SANS, data, count=1, flags=re.S)
    if new != data:
        open(FONTS_XML, "w", encoding="utf-8").write(new)
        print("[shamrock-fonts] patched fonts.xml sans-serif", file=sys.stderr)
else:
    print("[shamrock-fonts] ERROR: fonts.xml missing", file=sys.stderr)
    sys.exit(1)

# --- Same UI fonts as the reference phone, and no fonts nothing uses ----------------------
def edit(path, func, label):
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-fonts] WARN: missing {path}", file=sys.stderr)
        return
    old = open(full, encoding="utf-8").read()
    new = func(old)
    if new != old:
        open(full, "w", encoding="utf-8").write(new)
        print(f"[shamrock-fonts] {label}", file=sys.stderr)


THEME_FAMILIES = ("arbutus-slab", "lustria", "lato", "rubik", "zilla-slab-medium", "karla",
                  "fraunces", "big-shoulders-text", "barlow")
THEME_FILES = r"(?:ArbutusSlab|Lustria|Lato|Rubik|ZillaSlab|Karla|Fraunces|BigShouldersText|Barlow)-\w+\.ttf"


def customization(data):
    with open(os.path.join(os.path.dirname(__file__), "google_sans_text.xml"), encoding="utf-8") as f:
        text_family = f.read().rstrip("\n")
    data = re.sub(r'[ \t]*<family [^>]*name="google-sans-text">.*?</family>',
                  lambda _: text_family, data, count=1, flags=re.S)
    for name in THEME_FAMILIES:
        data = re.sub(r'[ \t]*<family(-list)? [^>]*name="%s">.*?</family(-list)?>\n' % name,
                      "", data, flags=re.S)
    return data


def drop_modules(data, pattern):
    """Remove the matching entries from PRODUCT_PACKAGES lists, then any list left empty."""
    data = re.sub(r"^[ \t]*(?:%s)[ \t]*\\?\n" % pattern, "", data, flags=re.M)
    data = re.sub(r"\\\n(?=[ \t]*\n|\Z)", "\n", data)
    return re.sub(r"(?:^#[^\n]*\n)?^PRODUCT_PACKAGES \+= \\?\n(?=\n|\Z)\n?", "", data, flags=re.M)


edit("vendor/aosp/fonts/fonts_customization.xml", customization, "customization: reference fonts")
edit("vendor/aosp/config/fonts.mk",
     lambda d: drop_modules(d, THEME_FILES + r"|GoogleSans-(?:Bold|BoldItalic|Medium|MediumItalic)\.ttf"),
     "dropped unused product fonts")
edit("vendor/aosp/config/rro_overlays.mk",
     lambda d: drop_modules(d, r"Font\w+Overlay"), "dropped font style overlays")
edit("frameworks/base/packages/overlays/Android.mk",
     lambda d: drop_modules(d, "FontNotoSerifSourceOverlay"), "dropped Noto Serif style overlay")
edit("external/roboto-fonts/fonts.mk",
     lambda d: drop_modules(d, r"Roboto-(?!Regular)\w+\.ttf"), "dropped static Roboto files")
edit("external/noto-fonts/fonts.mk",
     lambda d: drop_modules(d, r"NotoSansJavanese-Regular\.otf"), "dropped unreferenced Javanese font")
edit("frameworks/base/data/fonts/Android.mk",
     lambda d: d.replace("DroidSans-Bold.ttf,Roboto-Bold.ttf", "DroidSans-Bold.ttf,Roboto-Regular.ttf"),
     "DroidSans-Bold -> Roboto-Regular")

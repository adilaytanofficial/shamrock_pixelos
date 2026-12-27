#!/bin/bash
# Build ShamrockCamera.apk from the stock Camera Go and classes-dex.patch.
# usage: ./build.sh [android tree root, default /mnt/pixelos/pixelos-11]
# needs: apktool, baksmali, smali, patch, python3
set -e
H=$(cd "$(dirname "$0")" && pwd)
T=${1:-/mnt/pixelos/pixelos-11}
SRC=$H/../../prebuilt/camera_go
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
J=$T/prebuilts/jdk/jdk11/linux-x86/bin/java
AS=$T/prebuilts/sdk/tools/windows/lib/apksigner.jar
ZA=$T/out/soong/host/linux-x86/bin/zipalign
K=$T/build/target/product/security

unzip -q "$SRC/CameraGo.apk" classes.dex -d "$W"
baksmali d "$W/classes.dex" -o "$W/smali"
patch -p1 -s -d "$W/smali" < "$H/classes-dex.patch"
apktool d -s -f -o "$W/res" "$SRC/CameraGo.apk" >/dev/null
python3 -I "$H/pack.py" "$W/res" "$H"
smali a -a 23 "$W/smali" -o "$W/res/classes.dex"
apktool b --use-aapt2 -a "$T/prebuilts/sdk/tools/linux/bin/aapt2" -o "$W/unsigned.apk" "$W/res" >/dev/null
"$ZA" -p -f 4 "$W/unsigned.apk" "$W/aligned.apk"
"$J" -jar "$AS" sign --min-sdk-version 26 --key "$K/platform.pk8" --cert "$K/platform.x509.pem" \
    --out "$SRC/ShamrockCamera.apk" "$W/aligned.apk"
"$J" -jar "$AS" verify --verbose "$SRC/ShamrockCamera.apk" 2>/dev/null | grep -qx Verifies
"$ZA" -c -p 4 "$SRC/ShamrockCamera.apk"
rm -f "$SRC/ShamrockCamera.apk.idsig"
echo "built, signed and aligned: $SRC/ShamrockCamera.apk"

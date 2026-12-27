set -e
W=${W:?work dir with apk/CameraGo.apk and smali/}; T=/mnt/pixelos/pixelos-11; cd $W
J=$T/prebuilts/jdk/jdk11/linux-x86/bin/java; AS=$T/prebuilts/sdk/tools/windows/lib/apksigner.jar; ZA=$T/out/soong/host/linux-x86/bin/zipalign; K=$T/build/target/product/security
rm -rf res_dec new; mkdir new
apktool d -s -f -o res_dec apk/CameraGo.apk > apktool_d.log 2>&1
python3 -I pack.py res_dec $T/device/generalmobile/shamrock/packages/ShamrockCamera
smali a -a 23 smali/classes -o res_dec/classes.dex
apktool b --use-aapt2 -a $T/prebuilts/sdk/tools/linux/bin/aapt2 -o new/unsigned.apk res_dec > apktool_b.log 2>&1
$ZA -p -f 4 new/unsigned.apk new/aligned.apk
$J -jar $AS sign --min-sdk-version 26 --key $K/platform.pk8 --cert $K/platform.x509.pem --out new/ShamrockCamera.apk new/aligned.apk
$J -jar $AS verify --verbose new/ShamrockCamera.apk 2>/dev/null | grep -qx Verifies && echo verified
$ZA -c -p 4 new/ShamrockCamera.apk && echo aligned

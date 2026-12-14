#!/system/bin/sh
# Run as root once after flashing a vendor image:
#   adb root; adb shell fix_vendor_hal_libs.sh
# The legacy QTI vendor binaries need the HIDL/VNDK libs in the flat
# /vendor/lib(64) search path. The device tree already ships the critical
# libhwbinder/libhidlbase/libminijail prebuilts; this fills in the rest of the
# VNDK 30 set from the apex.
mount -o rw,remount /vendor || exit 1
for f in /apex/com.android.vndk.v30/lib64/*.so; do
    b=${f##*/}
    [ -e "/vendor/lib64/$b" ] || cp -a "$f" "/vendor/lib64/$b"
done
for f in /apex/com.android.vndk.v30/lib/*.so; do
    b=${f##*/}
    [ -e "/vendor/lib/$b" ] || cp -a "$f" "/vendor/lib/$b"
done
[ -e /system/lib64/libminijail.so ] && cp -a /system/lib64/libminijail.so /vendor/lib64/ 2>/dev/null
[ -e /system/lib/libminijail.so ] && cp -a /system/lib/libminijail.so /vendor/lib/ 2>/dev/null
sync
echo "vendor HAL libs installed"

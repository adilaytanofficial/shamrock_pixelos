#!/bin/bash
# PixelOS shamrock build helper
#   ./build_shamrock.sh [target] [jobs] [logfile]
#   ./build_shamrock.sh                     -> bootimage, nproc jobs
#   ./build_shamrock.sh bacon 12            -> full ROM
#   ./build_shamrock.sh bootimage 12 /tmp/x.log
#
# Kullanım notları:
#  - ccache acik (50G), ~/.bashrc icindeki USE_CCACHE/CCACHE_DIR ayarlari kullanilir.
#  - Cikti hem ekrana hem log dosyasina yazilir; ninja ilerlemesi [ x% n/m ] olarak gorunur.

set -o pipefail
cd "$(dirname "$(readlink -f "$0")")" || exit 1

# ccache ayarlari (build_shamrock.sh ile ayni)
source "$HOME/.bashrc" 2>/dev/null
# Android 11 build scripts (normalize_path.py vb.) Python 2 ister.
if [ -d /home/backenddeveloper/python2.7/bin ]; then
    export PATH="/home/backenddeveloper/python2.7/bin:$PATH"
fi
export USE_CCACHE=1
export CCACHE_EXEC="$(command -v ccache)"
export CCACHE_DIR="${CCACHE_DIR:-$HOME/.cache/ccache}"
ccache -M 50G >/dev/null 2>&1

# Incremental build hızlandırma:
# - SHAMROCK_STATIC_VERSION: build numarası/tarihi sabitler, böylece kati her
#   dakika başında build.ninja'yı yeniden üretmez.
# - BUILD_DATETIME: ro.build.date sabitlenir (reproducible + hızlı).
export SHAMROCK_STATIC_VERSION=true
export BUILD_DATETIME="${BUILD_DATETIME:-1797120000}"
# ABI dump/check adimlarini atla (hiz)
export SKIP_ABI_CHECKS=true

TARGET="${1:-bootimage}"
JOBS="${2:-$(nproc)}"
LOG="${3:-/mnt/pixelos/_tmpfix/build-$(date +%Y%m%d-%H%M%S).log}"

# A full ROM carries the real date and time (zip name, updater-script, About phone).
# Module builds keep the fixed ones above so that they stay fast.
if [ "$TARGET" = bacon ]; then
    export SHAMROCK_STATIC_VERSION=false
    export BUILD_DATETIME="$(date +%s)"
fi
mkdir -p "$(dirname "$LOG")"

echo "=== build_shamrock.sh ==="
echo "target : $TARGET"
echo "jobs   : $JOBS"
echo "ccache : $(ccache -s 2>/dev/null | awk '/Hits|Misses/ {printf "%s ", $0}' | head -c 200)"
echo "log    : $LOG"
echo "========================="

source build/envsetup.sh
lunch aosp_shamrock-userdebug

mka $TARGET -j"$JOBS" 2>&1 | tee "$LOG"
rc=${PIPESTATUS[0]}

# The ROM zip gets the shamrock updater-script and the boot splash.
if [ "$rc" = 0 ] && [ "$TARGET" = bacon ]; then
    python3 device/generalmobile/shamrock/ota/make_zip.py 2>&1 | tee -a "$LOG"
    rc=${PIPESTATUS[0]}
fi

echo
if [ "$rc" -eq 0 ]; then
    echo "=== BUILD OK ($TARGET) ==="
    for img in boot.img ramdisk.img system.img vendor.img; do
        f="out/target/product/shamrock/$img"
        [ -f "$f" ] && ls -lh "$f"
    done
else
    echo "=== BUILD FAILED (exit $rc) ==="
    echo "Son hatalar:"
    grep -nE "error:|FAILED|\*\*\*" "$LOG" | tail -15
fi
exit "$rc"

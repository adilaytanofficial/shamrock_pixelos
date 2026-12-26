#!/bin/bash
# Build the shamrock kernel from kernel/generalmobile/shamrock-108 and shamrock_defconfig,
# append the board DTB and write device/generalmobile/shamrock/prebuilt/kernel.
# usage: ./build_kernel.sh [android tree root, default /mnt/pixelos/pixelos-11] [work dir]
set -e
R=$(cd "$(dirname "$0")" && pwd)
T=${1:-/mnt/pixelos/pixelos-11}
W=${2:-$HOME/.cache/shamrock-kernel}
K=kernel/generalmobile/shamrock-108
D=device/generalmobile/shamrock
TC=$T/prebuilts/gcc/linux-x86/aarch64/aarch64-linux-android-4.9/bin/aarch64-linux-android-
mkdir -p "$W/out"
# build from a copy on a native filesystem: NTFS breaks the dts symlinks
rsync -a --delete "$R/$K/" "$W/src/"
M() { make -C "$W/src" O="$W/out" ARCH=arm64 CROSS_COMPILE="$TC" \
        CC="$T/$D/prebuilt/bin/kernel-gcc.sh" HOSTCFLAGS="-O2 -fcommon" "$@"; }
M shamrock_defconfig
M -j"$(nproc)" Image.gz
cat "$W/out/arch/arm64/boot/Image.gz" "$R/$D/prebuilt/dtb/shamrock.dtb" > "$R/$D/prebuilt/kernel"
ls -l "$R/$D/prebuilt/kernel"

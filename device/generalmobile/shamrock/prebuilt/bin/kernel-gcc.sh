#!/bin/sh
ROOT=$(cd "$(dirname "$0")/../../../../.." && pwd)
B="$ROOT/prebuilts/gcc/linux-x86/aarch64/aarch64-linux-android-4.9/bin"
exec "$B/real-aarch64-linux-android-gcc" -B"$B" -fno-use-linker-plugin "$@"

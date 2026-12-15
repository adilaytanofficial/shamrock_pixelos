#!/bin/bash
# Apply this overlay on top of a synced PixelOS 11 tree.
set -e
: "${PIXELOS_DIR:=$HOME/pixelos-11}"
if [ ! -d "$PIXELOS_DIR" ]; then
    echo "PixelOS tree not found: $PIXELOS_DIR (set PIXELOS_DIR=...)" >&2
    exit 1
fi
HERE=$(cd "$(dirname "$0")" && pwd)
for d in frameworks device kernel vendor hardware; do
    [ -d "$HERE/$d" ] || continue
    mkdir -p "$PIXELOS_DIR/$d"
    rsync -a --exclude='.git' "$HERE/$d/" "$PIXELOS_DIR/$d/"
done
cp -f "$HERE/build_shamrock.sh" "$HERE/ATTEMPTS_LOG.md" "$PIXELOS_DIR/" 2>/dev/null || true
chmod +x "$PIXELOS_DIR/build_shamrock.sh" 2>/dev/null || true
[ -x "$PIXELOS_DIR/device/generalmobile/shamrock/prebuilt/updated_apps/prepare.sh" ] && /bin/bash "$PIXELOS_DIR/device/generalmobile/shamrock/prebuilt/updated_apps/prepare.sh" || true
echo "Overlay applied to $PIXELOS_DIR"

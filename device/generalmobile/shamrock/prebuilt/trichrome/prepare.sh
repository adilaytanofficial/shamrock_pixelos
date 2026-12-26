#!/bin/bash
# Unpack TrichromeLibrary from vendor/gapps. It holds the 32-bit libmonochrome.so that
# WebViewGoogle needs; without it WebView renderers die and Google sign-in fails.
dir=$(dirname "$0")
src=vendor/gapps/product/packages/apps/TrichromeLibrary/TrichromeLibrary.apk.gz
out=$dir/TrichromeLibrary.apk
if [ -f "$src" ] && { [ ! -f "$out" ] || [ "$src" -nt "$out" ]; }; then
    gzip -dc "$src" > "$out.tmp" && mv "$out.tmp" "$out"
fi

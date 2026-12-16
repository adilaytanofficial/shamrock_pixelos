#!/bin/bash
# Reassemble chunked APKs (for files >100MB in git) and sync updated base APKs
# into the vendor/gapps prebuilt source paths before the build parses them.
set -u
APPS="$(cd "$(dirname "$0")" && pwd)"
WS="$(cd "$APPS/../../../../.." && pwd)"

# Reassemble any *.apk.part.aa, .ab, ... chunks if the full APK is missing.
for d in "$APPS"/*/; do
    for first in "$d"*.apk.part.aa; do
        [ -e "$first" ] || continue
        apk="${first%.part.aa}"
        if [ ! -f "$apk" ]; then
            cat "$d$(basename "$apk").part."* > "$apk"
        fi
    done
done

sync_base() {
    local folder="$1" dest="$2" src
    src="$APPS/$folder/base.apk"
    [ -f "$src" ] || src="$APPS/$folder/WebViewGoogle.apk"
    [ -f "$src" ] || return 0
    mkdir -p "$(dirname "$WS/$dest")"
    if [ ! -f "$WS/$dest" ] || [ "$(stat -c %s "$src")" != "$(stat -c %s "$WS/$dest")" ]; then
        cp -f "$src" "$WS/$dest"
    fi
}

# Apps whose manifest uses extractNativeLibs=true need their JNI libraries
# installed as system app libs under lib/arm64 (not loaded from the APK).
extract_arm64_libs() {
    local folder="$1" apk="$APPS/$1/base.apk" outdir
    [ -f "$apk" ] || return 0
    outdir="$APPS/$folder/extracted/lib/arm64"
    if [ ! -d "$outdir" ] || [ -z "$(ls -A "$outdir" 2>/dev/null)" ]; then
        rm -rf "$outdir"
        mkdir -p "$outdir"
        unzip -j -q -o "$apk" 'lib/arm64-v8a/*.so' -d "$outdir"
    fi
}

extract_arm64_libs Gallery_com.google.android.apps.photosgo
extract_arm64_libs Recorder_com.google.android.apps.recorder

G=vendor/gapps/product/packages
sync_base Android_Accessibility_Suite_com.google.android.marvin.talkback "$G/apps/talkback/talkback.apk"
sync_base Android_Auto_com.google.android.projection.gearhead "$G/privileged_apps/AndroidAutoStubPrebuilt/AndroidAutoStubPrebuilt.apk"
sync_base Android_System_WebView_com.google.android.webview "$G/apps/WebViewGoogle-Stub/WebViewGoogle-Stub.apk"
sync_base Calculator_com.google.android.calculator "$G/apps/CalculatorGooglePrebuilt/CalculatorGooglePrebuilt.apk"
sync_base Calendar_com.google.android.calendar "$G/apps/CalendarGooglePrebuilt/CalendarGooglePrebuilt.apk"
sync_base Carrier_Services_com.google.android.ims "$G/privileged_apps/CarrierServices/CarrierServices.apk"
sync_base Chrome_com.android.chrome "$G/apps/Chrome-Stub/Chrome-Stub.apk"
sync_base Clock_com.google.android.deskclock "$G/apps/PrebuiltDeskClockGoogle/PrebuiltDeskClockGoogle.apk"
sync_base Contacts_com.google.android.contacts "$G/apps/GoogleContacts/GoogleContacts.apk"
sync_base Digital_Wellbeing_com.google.android.apps.wellbeing "$G/privileged_apps/WellbeingPrebuilt/WellbeingPrebuilt.apk"
sync_base Files_by_Google_com.google.android.apps.nbu.files "$G/privileged_apps/FilesPrebuilt/FilesPrebuilt.apk"
sync_base Gboard_com.google.android.inputmethod.latin "$G/apps/LatinIMEGooglePrebuilt/LatinIMEGooglePrebuilt.apk"
sync_base Google_com.google.android.googlequicksearchbox "$G/privileged_apps/Velvet/Velvet.apk"
sync_base Google_Play_services_com.google.android.gms "$G/privileged_apps/PrebuiltGmsCore/PrebuiltGmsCoreRvc.apk"
sync_base Google_Play_Store_com.android.vending "$G/privileged_apps/Phonesky/Phonesky.apk"
sync_base Google_Wi_Fi_Provisioner_com.google.android.apps.carrier.carrierwifi "$G/privileged_apps/CarrierWifi/CarrierWifi.apk"
sync_base Live_Transcribe_Sound_Notifications_com.google.audio.hearing.visualization.accessibility.scribe "$G/privileged_apps/ScribePrebuilt/ScribePrebuilt.apk"
sync_base Messages_com.google.android.apps.messaging "$G/apps/PrebuiltBugle/PrebuiltBugle.apk"
sync_base Phone_com.google.android.dialer "$G/privileged_apps/GoogleDialer/GoogleDialer.apk"
sync_base Pixel_Buds_com.google.android.apps.wearables.maestro.companion "$G/privileged_apps/MaestroPrebuilt/MaestroPrebuilt.apk"
sync_base Sound_Amplifier_com.google.android.accessibility.soundamplifier "$G/apps/SoundAmplifierPrebuilt/SoundAmplifierPrebuilt.apk"
sync_base Sounds_com.google.android.soundpicker "$G/apps/SoundPickerPrebuilt/SoundPickerPrebuilt.apk"
sync_base Speech_Recognition_and_Synthesis_from_Google_com.google.android.tts "$G/apps/GoogleTTS/GoogleTTS.apk"

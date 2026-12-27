#!/system/bin/sh
# First-boot launcher/display setup + Settings warm-up.
# - Locks the Pixel Launcher hotseat to Phone, Messages, Clock, Chrome, Camera Go.
# - Disables Android System Intelligence app suggestions (all-apps row + hotseat).
# - Warms up Settings behind the keyguard so the first user open is fast.
# - Keeps all CPU cores online and makes animations instant.

MARKER=/data/misc/shamrock_firstboot_done
GBOARD_TR_MARKER=/data/misc/shamrock_gboard_tr_done
GBOARD_PKG=com.google.android.inputmethod.latin

# Set Gboard's initial language/layout to Turkish Q (tr:turkish_q).
# Runs once per data partition so the user's later keyboard choices are kept.
setup_gboard_turkish_q() {
    [ -f "$GBOARD_TR_MARKER" ] && return 0
    [ -f /data/system/packages.list ] || return 0
    GB_UID=$(/system/bin/awk -v p="$GBOARD_PKG" '$1 == p { print $2; exit }' /data/system/packages.list 2>/dev/null)
    [ -n "$GB_UID" ] || return 0
    GB_CTX="u:object_r:app_data_file:s0:c$((GB_UID - 10000)),c256,c512,c768"

    # Stop Gboard first so a running process cannot write its old prefs back.
    /system/bin/am force-stop "$GBOARD_PKG" >/dev/null 2>&1
    sleep 1

    for base in /data/user_de/0 /data/user/0; do
        appdir="$base/$GBOARD_PKG"
        prefsdir="$appdir/shared_prefs"
        if [ ! -d "$appdir" ]; then
            mkdir -p "$appdir"
            chown "$GB_UID:$GB_UID" "$appdir"
            chmod 700 "$appdir"
            chcon "$GB_CTX" "$appdir" 2>/dev/null
        fi
        mkdir -p "$prefsdir"
        chown "$GB_UID:$GB_UID" "$prefsdir"
        chmod 771 "$prefsdir"
        chcon "$GB_CTX" "$prefsdir" 2>/dev/null
    done

    de_prefs=/data/user_de/0/$GBOARD_PKG/shared_prefs/com.google.android.inputmethod.latin_preferences.xml
    ce_prefs=/data/user/0/$GBOARD_PKG/shared_prefs/com.google.android.inputmethod.latin_preferences.xml
    de_tmp="$de_prefs.new.$$"
    ce_tmp="$ce_prefs.new.$$"
    gb_ok=1

    if [ -f "$de_prefs" ]; then
        if /system/bin/awk '
            /name="current_input_method_entry"/ { print "    <string name=\"current_input_method_entry\">tr:turkish_q</string>"; cur=1; next }
            /name="enabled_input_method_entries"/ { print "    <string name=\"enabled_input_method_entries\">tr:turkish_q</string>"; en=1; next }
            /name="enabled_ime_language_tags"/ { print "    <string name=\"enabled_ime_language_tags\">tr</string>"; lang=1; next }
            /name="enable_reason_tr_turkish_q"/ { print "    <int name=\"enable_reason_tr_turkish_q\" value=\"2\" />"; reason=1; next }
            /<boolean name="tr" / { print "    <boolean name=\"tr\" value=\"true\" />"; trb=1; next }
            /<set name="previously_enabled_entries">/ {
                in_prev=1; prev=1
                print "    <set name=\"previously_enabled_entries\">"
                print "        <string>tr</string>"
                print "    </set>"
                next
            }
            in_prev && /<\/set>/ { in_prev=0; next }
            in_prev { next }
            /<\/map>/ {
                if (!cur) print "    <string name=\"current_input_method_entry\">tr:turkish_q</string>"
                if (!en) print "    <string name=\"enabled_input_method_entries\">tr:turkish_q</string>"
                if (!lang) print "    <string name=\"enabled_ime_language_tags\">tr</string>"
                if (!reason) print "    <int name=\"enable_reason_tr_turkish_q\" value=\"2\" />"
                if (!trb) print "    <boolean name=\"tr\" value=\"true\" />"
                if (!prev) {
                    print "    <set name=\"previously_enabled_entries\">"
                    print "        <string>tr</string>"
                    print "    </set>"
                }
                print
                next
            }
            { print }
        ' "$de_prefs" > "$de_tmp"; then
            chown "$GB_UID:$GB_UID" "$de_tmp"
            chmod 660 "$de_tmp"
            chcon "$GB_CTX" "$de_tmp" 2>/dev/null
            mv -f "$de_tmp" "$de_prefs"
        else
            rm -f "$de_tmp"
            gb_ok=0
        fi
    else
        cat > "$de_tmp" <<'XML'
<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <string name="additional_keyboard_theme">system_auto:dark</string>
    <string name="current_input_method_entry">tr:turkish_q</string>
    <string name="enabled_input_method_entries">tr:turkish_q</string>
    <string name="enabled_ime_language_tags">tr</string>
    <int name="enable_reason_tr_turkish_q" value="2" />
    <set name="previously_enabled_entries">
        <string>tr</string>
    </set>
    <boolean name="tr" value="true" />
</map>
XML
        chown "$GB_UID:$GB_UID" "$de_tmp"
        chmod 660 "$de_tmp"
        chcon "$GB_CTX" "$de_tmp" 2>/dev/null
        mv -f "$de_tmp" "$de_prefs"
    fi

    if [ -f "$ce_prefs" ]; then
        if /system/bin/awk '
            /name="current_input_method_entry"/ { print "    <string name=\"current_input_method_entry\">tr:turkish_q</string>"; cur=1; next }
            /<\/map>/ {
                if (!cur) print "    <string name=\"current_input_method_entry\">tr:turkish_q</string>"
                print
                next
            }
            { print }
        ' "$ce_prefs" > "$ce_tmp"; then
            chown "$GB_UID:$GB_UID" "$ce_tmp"
            chmod 660 "$ce_tmp"
            chcon "$GB_CTX" "$ce_tmp" 2>/dev/null
            mv -f "$ce_tmp" "$ce_prefs"
        else
            rm -f "$ce_tmp"
            gb_ok=0
        fi
    else
        cat > "$ce_tmp" <<'XML'
<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <string name="current_input_method_entry">tr:turkish_q</string>
</map>
XML
        chown "$GB_UID:$GB_UID" "$ce_tmp"
        chmod 660 "$ce_tmp"
        chcon "$GB_CTX" "$ce_tmp" 2>/dev/null
        mv -f "$ce_tmp" "$ce_prefs"
    fi

    if [ "$gb_ok" = 1 ]; then
        touch "$GBOARD_TR_MARKER"
        chmod 600 "$GBOARD_TR_MARKER"
    fi
}

# Default timezone GMT+3, applied after boot to avoid AlarmManager onStart NPE (item 15)
TZ_MARKER=/data/misc/shamrock_timezone_done
if [ ! -f "$TZ_MARKER" ]; then
    settings put global auto_time_zone 0 2>/dev/null
    /system/bin/cmd alarm set-timezone Europe/Istanbul >/dev/null 2>&1
    touch "$TZ_MARKER"
    chmod 600 "$TZ_MARKER"
fi

setup_rules_flags() {
    # Enable Settings Intelligence Routines (System > Rules / Kurallar) flags and
    # components. Flags live in the package's SharedPreferences file.
    PKG=com.google.android.settings.intelligence
    [ -f /data/system/packages.list ] || return 0
    RUID=$(/system/bin/awk -v p="$PKG" '$1 == p { print $2; exit }' /data/system/packages.list 2>/dev/null)
    [ -n "$RUID" ] || return 0
    APPDIR=/data/user/0/$PKG
    i=0
    while [ ! -d "$APPDIR" ] && [ "$i" -lt 30 ]; do
        sleep 1
        i=$((i + 1))
    done
    [ -d "$APPDIR" ] || return 0
    PREFS="$APPDIR/shared_prefs/SettingsGoogleIntelligenceSharedPrefFile.xml"
    if [ ! -f "$PREFS" ] || ! /system/bin/grep -q 'name="RoutinesPrototype__is_module_enabled" value="true"' "$PREFS" 2>/dev/null; then
        /system/bin/am force-stop "$PKG" >/dev/null 2>&1
        sleep 1
        mkdir -p "$APPDIR/shared_prefs"
        chown "$RUID:$RUID" "$APPDIR/shared_prefs" 2>/dev/null
        chmod 771 "$APPDIR/shared_prefs" 2>/dev/null
        cat > "$PREFS.tmp" <<'XML'
<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="RoutinesPrototype__enable_naive_bootstrap_scheduler" value="true" />
    <boolean name="RoutinesPrototype__enable_wifi_driven_bootstrap" value="true" />
    <boolean name="RoutinesPrototype__is_action_notifications_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_activities_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_collection_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_debug_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_device_pregrant_background_location_permission_allowed" value="true" />
    <boolean name="RoutinesPrototype__is_feedback_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_inference_notifications_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_logging_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_manual_location_rule_adding_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_module_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_routine_inference_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_routineless_user_heuristic_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_slices_enabled" value="true" />
    <boolean name="RoutinesPrototype__is_suggest_space_enabled" value="true" />
    <boolean name="RoutinesPrototype__squash_provider_init_errors" value="true" />
</map>
XML
        chown "$RUID:$RUID" "$PREFS.tmp" 2>/dev/null
        chmod 660 "$PREFS.tmp" 2>/dev/null
        restorecon "$PREFS.tmp" 2>/dev/null
        mv -f "$PREFS.tmp" "$PREFS"
        restorecon "$PREFS" 2>/dev/null
    fi
    # Pre-grant the background location consent stored in the Routines module
    # prefs so "Kural ekle" (add rule) is enabled on a fresh install instead of
    # waiting for the in-app "Sonraki" onboarding cards.
    MODPREFS="$APPDIR/shared_prefs/$PKG.modules.routines.PREFERENCE_FILE_KEY.xml"
    if [ ! -f "$MODPREFS" ] || ! /system/bin/grep -q 'PREFERENCE_KEY_IS_LOCATION_CONSENT_CHANGED_BY_USER' "$MODPREFS" 2>/dev/null || ! /system/bin/grep -q 'PREFERENCE_KEY_IS_LOCATION_GRANTED_EXPLICATLY' "$MODPREFS" 2>/dev/null; then
        /system/bin/am force-stop "$PKG" >/dev/null 2>&1
        sleep 1
        mkdir -p "$APPDIR/shared_prefs"
        chown "$RUID:$RUID" "$APPDIR/shared_prefs" 2>/dev/null
        chmod 771 "$APPDIR/shared_prefs" 2>/dev/null
        if [ -f "$MODPREFS" ]; then
            /system/bin/awk '
                /PREFERENCE_KEY_IS_LOCATION_CONSENT_CHANGED_BY_USER|PREFERENCE_KEY_IS_LOCATION_GRANTED_EXPLICATLY/ { next }
                /<\/map>/ {
                    print "    <boolean name=\"com.google.android.settings.intelligence.modules.routines.impl.util.PREFERENCE_KEY_IS_LOCATION_CONSENT_CHANGED_BY_USER\" value=\"true\" />"
                    print "    <boolean name=\"com.google.android.settings.intelligence.modules.routines.impl.util.PREFERENCE_KEY_IS_LOCATION_GRANTED_EXPLICATLY\" value=\"true\" />"
                }
                { print }
            ' "$MODPREFS" > "$MODPREFS.tmp"
        else
            cat > "$MODPREFS.tmp" <<'XML'
<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="com.google.android.settings.intelligence.modules.routines.impl.util.ENABLE_ROUTINE_INFERENCE" value="true" />
    <boolean name="com.google.android.settings.intelligence.modules.routines.impl.util.PREFERENCE_KEY_IS_LOCATION_CONSENT_CHANGED_BY_USER" value="true" />
    <boolean name="com.google.android.settings.intelligence.modules.routines.impl.util.PREFERENCE_KEY_IS_LOCATION_GRANTED_EXPLICATLY" value="true" />
</map>
XML
        fi
        chown "$RUID:$RUID" "$MODPREFS.tmp" 2>/dev/null
        chmod 660 "$MODPREFS.tmp" 2>/dev/null
        restorecon "$MODPREFS.tmp" 2>/dev/null
        mv -f "$MODPREFS.tmp" "$MODPREFS"
        restorecon "$MODPREFS" 2>/dev/null
    fi
    for c in RoutinesSettingsActivity RoutineEditActivity ChooseWifiActivity; do
        /system/bin/pm enable "$PKG/$PKG.modules.routines.impl.settings.$c" >/dev/null 2>&1
    done
}

setup_rules_flags

wait_for_setup_wizard_done() {
    # The wizard must be over: the launcher database does not exist before that,
    # and changing overlays under its video relaunches it into an ANR.
    until [ "$(settings get secure user_setup_complete)" = 1 ]; do
        sleep 3
    done
    sleep 5
}

# Gallery: skip the welcome sheet. Writing UserConsent accepts its terms,
# including face grouping, on the owner's behalf.
setup_gallery_welcome() {
    APPDIR=/data/user/0/com.google.android.apps.photosgo
    [ -d "$APPDIR" ] && [ ! -f "$APPDIR/files/UserConsent.pb" ] || return 0
    mkdir -p "$APPDIR/files"
    printf '\010\003\020\001' > "$APPDIR/files/UserConsent.pb"
    printf '\010\001' > "$APPDIR/files/FirstTimeAppOpen.pb"
    chown -R "$(stat -c %u:%g "$APPDIR")" "$APPDIR/files"
    chmod 771 "$APPDIR/files"
    chmod 600 "$APPDIR/files/UserConsent.pb" "$APPDIR/files/FirstTimeAppOpen.pb"
    chcon -R "$(stat -c %C "$APPDIR")" "$APPDIR/files"
}

# Locale-aware Camera launcher title (Camera Go -> Camera / Kamera).
CAM_LABEL='Camera'
SYS_LOC=$(getprop persist.sys.locale 2>/dev/null)
[ -n "$SYS_LOC" ] || SYS_LOC=$(getprop ro.product.locale 2>/dev/null)
case "$SYS_LOC" in
    tr-*|tr_*|*_TR*) CAM_LABEL='Kamera' ;;
esac

if [ ! -f "$MARKER" ]; then
    # Keep native 1080x1920 resolution (no display size/density override)

    # Disable the rotate-suggestion button globally (0 = off, 1 = on)
    settings put secure show_rotation_suggestions 0 2>/dev/null
    settings put system accelerometer_rotation 0 2>/dev/null
    settings put secure lockdown_in_power_menu 1 2>/dev/null

    # Config-changing first-boot work must wait until SetupWizard exits:
    # force-stopping Gboard or changing overlays while its illustration video
    # is active triggers an activity relaunch and blocks MediaPlayer.release().
    if wait_for_setup_wizard_done; then
        setup_gallery_welcome
        setup_gboard_turkish_q

        # Match LineageOS default theme: Roboto font, circle icon shape, default color/icon pack
        for p in $(/system/bin/cmd overlay list 2>/dev/null | /system/bin/grep '^\[x\] com.android.theme\.' | /system/bin/cut -d' ' -f2); do
            /system/bin/cmd overlay disable --user 0 "$p" 2>/dev/null
        done
        settings delete secure theme_customization_overlay_packages >/dev/null 2>&1

        # Keep Pixel gesture navigation (do not switch to 3-button)
        for p in threebutton twobutton; do
            /system/bin/cmd overlay disable --user 0 "com.android.internal.systemui.navbar.$p" 2>/dev/null
        done
        /system/bin/cmd overlay enable --user 0 com.android.internal.systemui.navbar.gestural 2>/dev/null
        settings put secure navigation_mode 2 2>/dev/null

        # Hide the Assistant corner handles (the L-shaped lines at the screen corners)
        /system/bin/device_config put systemui assist_handles_behavior_mode OFF 2>/dev/null
        settings put secure assist_gesture_enabled 0 2>/dev/null
        sui=$(/system/bin/pidof com.android.systemui 2>/dev/null)
        [ -n "$sui" ] && kill "$sui" 2>/dev/null
        sleep 2

        DB_OK=0
        ASI_OK=0
        LDB=/data/data/com.google.android.apps.nexuslauncher/databases/launcher.db
        i=0
        while [ ! -f "$LDB" ] && [ "$i" -lt 90 ]; do
            sleep 1
            i=$((i + 1))
        done

        if [ -f "$LDB" ] && [ -x /system/bin/sqlite3 ]; then
            LUID=$(stat -c %u:%g "$LDB" 2>/dev/null)
            /system/bin/am force-stop com.google.android.apps.nexuslauncher 2>/dev/null
            sleep 1
            if /system/bin/sqlite3 "$LDB" <<SQL
BEGIN;
DELETE FROM favorites WHERE container=-101;
INSERT INTO favorites (_id,title,intent,container,screen,cellX,cellY,spanX,spanY,itemType,appWidgetId,profileId,rank,options) VALUES
(1,'Phone','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.google.android.dialer/.extensions.GoogleDialtactsActivity;end',-101,0,0,0,1,1,0,-1,0,0,0),
(2,'Messages','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.google.android.apps.messaging/.ui.ConversationListActivity;end',-101,1,1,0,1,1,0,-1,0,1,0),
(3,'Clock','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.google.android.deskclock/com.android.deskclock.DeskClock;end',-101,2,2,0,1,1,0,-1,0,2,0),
(4,'Chrome','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.android.chrome/com.google.android.apps.chrome.Main;end',-101,3,3,0,1,1,0,-1,0,3,0),
(5,'$CAM_LABEL','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.shamrock.camera/com.google.android.apps.cameralite.capture.CaptureActivity;end',-101,4,4,0,1,1,0,-1,0,4,0);
COMMIT;
SQL
            then
                # Original PixelOS app icons scaled to LOS 88px size
                [ -f /vendor/etc/shamrock-icons.sql ] && /system/bin/sqlite3 "$LDB" < /vendor/etc/shamrock-icons.sql 2>/dev/null
                [ -n "$LUID" ] && chown "$LUID" "$LDB" "$LDB-journal" 2>/dev/null
                DB_OK=1
            fi
        fi

        # Disable "Suggestions in all apps list" and "Suggestions on Home screen"
        ASI=/data/data/com.google.android.as
        if [ -d "$ASI" ]; then
            ASP="$ASI/shared_prefs"
            mkdir -p "$ASP"
            cat > "$ASP/echo_shared_prefs.xml" <<'XML'
<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="echo_pref_key_all_apps_suggestions_enabled" value="false" />
    <boolean name="echo_pref_key_hotseat_suggestions_enabled" value="false" />
</map>
XML
            AUID=$(stat -c %u:%g "$ASI" 2>/dev/null)
            [ -n "$AUID" ] && chown "$AUID" "$ASP/echo_shared_prefs.xml" 2>/dev/null
            chmod 660 "$ASP/echo_shared_prefs.xml" 2>/dev/null
            restorecon "$ASP/echo_shared_prefs.xml" 2>/dev/null
            /system/bin/am force-stop com.google.android.as 2>/dev/null
            ASI_OK=1
        fi

        if [ "$DB_OK" = 1 ] && [ "$ASI_OK" = 1 ] && [ -f "$GBOARD_TR_MARKER" ]; then
            touch "$MARKER"
        fi
    fi
fi

# Keep Camera Go pinned at the far-right slot of the Pixel Launcher dock.
# Runs on every boot (idempotent) so upgraded data partitions and accidental
# removal restore the same fixed dock layout.
CAM_LDB=/data/data/com.google.android.apps.nexuslauncher/databases/launcher.db
if [ -f "$CAM_LDB" ] && [ -x /system/bin/sqlite3 ]; then
    CAM_HAS=$(/system/bin/sqlite3 "$CAM_LDB" "SELECT COUNT(*) FROM favorites WHERE container=-101 AND intent LIKE '%com.shamrock.camera%';" 2>/dev/null)
    if [ "$CAM_HAS" = "1" ]; then
        CAM_TITLE=$(/system/bin/sqlite3 "$CAM_LDB" "SELECT title FROM favorites WHERE container=-101 AND intent LIKE '%com.shamrock.camera%' LIMIT 1;" 2>/dev/null)
        if [ "$CAM_TITLE" != "$CAM_LABEL" ]; then
            CAM_TUID=$(stat -c %u:%g "$CAM_LDB" 2>/dev/null)
            /system/bin/am force-stop com.google.android.apps.nexuslauncher 2>/dev/null
            sleep 1
            /system/bin/sqlite3 "$CAM_LDB" "UPDATE favorites SET title='$CAM_LABEL' WHERE container=-101 AND intent LIKE '%com.shamrock.camera%';" 2>/dev/null
            [ -n "$CAM_TUID" ] && chown "$CAM_TUID" "$CAM_LDB" "$CAM_LDB-journal" 2>/dev/null
        fi
    fi
    if [ "$CAM_HAS" != "1" ]; then
        CAM_LUID=$(stat -c %u:%g "$CAM_LDB" 2>/dev/null)
        /system/bin/am force-stop com.google.android.apps.nexuslauncher 2>/dev/null
        sleep 1
        if /system/bin/sqlite3 "$CAM_LDB" <<SQL
BEGIN;
DELETE FROM favorites WHERE container=-101 AND (intent LIKE '%com.android.camera2%' OR intent LIKE '%com.google.android.apps.cameralite%');
INSERT INTO favorites (title,intent,container,screen,cellX,cellY,spanX,spanY,itemType,appWidgetId,profileId,rank,options) VALUES
('$CAM_LABEL','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.shamrock.camera/com.google.android.apps.cameralite.capture.CaptureActivity;end',-101,4,4,0,1,1,0,-1,0,4,0);
COMMIT;
SQL
        then
            [ -n "$CAM_LUID" ] && chown "$CAM_LUID" "$CAM_LDB" "$CAM_LDB-journal" 2>/dev/null
        fi
    fi
fi
# Invalidate stale Pixel Launcher icon cache for Camera Go once after ROM update
# so the Google Camera icon overlay shows in hotseat and app drawer.
CAM_ICON_MARKER=/data/misc/shamrock_camera_icon_v1
# Invalidate stale Pixel Launcher icon cache for Files once after ROM update
# so the ShamrockFilesLabelOverlay shows in hotseat and app drawer.
# Settings search: group results under section labels, as on newer Pixels. The flag
# file is created by the app itself, so on a fresh install this applies from the
# next boot. Rewritten in place to keep the app's owner and SELinux label.
SI_PREFS=/data/data/com.google.android.settings.intelligence/shared_prefs/SettingsGoogleIntelligenceSharedPrefFile.xml
SI_FLAG=SearchGrouping__is_grouping_result_enabled
if grep -q "</map>" $SI_PREFS 2>/dev/null && ! grep -q "$SI_FLAG\" value=\"true" $SI_PREFS; then
    SI_REST=$(grep -v -e $SI_FLAG -e "</map>" $SI_PREFS)
    printf '%s\n    <boolean name="%s" value="true" />\n</map>\n' "$SI_REST" $SI_FLAG > $SI_PREFS
    am force-stop com.google.android.settings.intelligence
fi

FILES_ICON_MARKER=/data/misc/shamrock_files_icon_v1
FILES_ICON_DB=/data/data/com.google.android.apps.nexuslauncher/databases/app_icons.db
if [ ! -f "$FILES_ICON_MARKER" ] && [ -f "$FILES_ICON_DB" ] && [ -x /system/bin/sqlite3 ]; then
    FI_LUID=$(stat -c %u:%g "$FILES_ICON_DB" 2>/dev/null)
    FILES_ICON_HAS=$(/system/bin/sqlite3 "$FILES_ICON_DB" "SELECT COUNT(*) FROM icons WHERE componentName LIKE '%com.google.android.apps.nbu.files%';" 2>/dev/null)
    if [ -n "$FILES_ICON_HAS" ] && [ "$FILES_ICON_HAS" != "0" ]; then
        /system/bin/am force-stop com.google.android.apps.nexuslauncher 2>/dev/null
        sleep 1
        /system/bin/sqlite3 "$FILES_ICON_DB" "DELETE FROM icons WHERE componentName LIKE '%com.google.android.apps.nbu.files%';" 2>/dev/null
        [ -n "$FI_LUID" ] && chown "$FI_LUID" "$FILES_ICON_DB" "$FILES_ICON_DB-journal" 2>/dev/null
    fi
    touch "$FILES_ICON_MARKER"
    chmod 600 "$FILES_ICON_MARKER"
fi
CAM_ICON_DB=/data/data/com.google.android.apps.nexuslauncher/databases/app_icons.db
if [ ! -f "$CAM_ICON_MARKER" ] && [ -f "$CAM_ICON_DB" ] && [ -x /system/bin/sqlite3 ]; then
    CI_LUID=$(stat -c %u:%g "$CAM_ICON_DB" 2>/dev/null)
    CAM_ICON_HAS=$(/system/bin/sqlite3 "$CAM_ICON_DB" "SELECT COUNT(*) FROM icons WHERE componentName LIKE '%com.shamrock.camera%';" 2>/dev/null)
    if [ -n "$CAM_ICON_HAS" ] && [ "$CAM_ICON_HAS" != "0" ]; then
        /system/bin/am force-stop com.google.android.apps.nexuslauncher 2>/dev/null
        sleep 1
        /system/bin/sqlite3 "$CAM_ICON_DB" "DELETE FROM icons WHERE componentName LIKE '%com.shamrock.camera%';" 2>/dev/null
        [ -n "$CI_LUID" ] && chown "$CI_LUID" "$CAM_ICON_DB" "$CAM_ICON_DB-journal" 2>/dev/null
    fi
    touch "$CAM_ICON_MARKER"
    chmod 600 "$CAM_ICON_MARKER"
fi
# Ensure recents persistence directory exists (avoids TaskPersister errors)
mkdir -p /data/system_ce/0/recent_tasks
chown system system /data/system_ce/0/recent_tasks
chmod 700 /data/system_ce/0/recent_tasks
restorecon /data/system_ce/0/recent_tasks 2>/dev/null

# Enable GMS feature entry points themed by ShamrockGmsOverlay so Quick Share
# and Chromebook rows are reachable from Google Settings.
pm enable com.google.android.gms/.nearby.sharing.main.MainActivity >/dev/null 2>&1
pm enable com.google.android.gms/.nearby.sharing.main.SettingsMainActivity >/dev/null 2>&1
pm enable com.google.android.gms/.auth.proximity.multidevice.SettingsMaterialNextActivity >/dev/null 2>&1
# Disable Google Settings launcher entry to hide "Google Ayarları" from app drawer
# while preserving Settings > Google tile and deep links (GoogleSettingsLink/GoogleSettingsIALink)
pm disable --user 0 com.google.android.gms/.app.settings.GoogleSettingsActivity >/dev/null 2>&1

for d in /sys/devices/system/cpu/cpu0/core_ctl /sys/devices/system/cpu/cpu4/core_ctl; do
    [ -d "$d" ] && echo 1 > "$d/disable" 2>/dev/null
done
for c in 1 3 4 5 6; do
    [ -e "/sys/devices/system/cpu/cpu$c/online" ] && echo 1 > "/sys/devices/system/cpu/cpu$c/online" 2>/dev/null
done
# keep the GPU at max while the UI is active (old Adreno 405 ramps slowly)
[ -e /sys/class/kgsl/kgsl-3d0/devfreq/governor ] && echo performance > /sys/class/kgsl/kgsl-3d0/devfreq/governor 2>/dev/null
[ -e /sys/class/kgsl/kgsl-3d0/devfreq/min_freq ] && echo 650000000 > /sys/class/kgsl/kgsl-3d0/devfreq/min_freq 2>/dev/null

settings put global window_animation_scale 1
settings put global transition_animation_scale 1
settings put global animator_duration_scale 1

if [ "$(settings get secure user_setup_complete 2>/dev/null)" = "1" ]; then
    sleep 3
    /system/bin/am start -a android.settings.SETTINGS >/dev/null 2>&1
    sleep 8
    /system/bin/am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null 2>&1
fi

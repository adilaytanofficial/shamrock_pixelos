#!/system/bin/sh
# First-boot launcher/display setup + Settings warm-up.
# - Locks the Pixel Launcher hotseat to Phone, Messages, Clock, Chrome, Camera.
# - Disables Android System Intelligence app suggestions (all-apps row + hotseat).
# - Warms up Settings behind the keyguard so the first user open is fast.
# - Keeps all CPU cores online and makes animations instant.

MARKER=/data/misc/shamrock_firstboot_done

if [ ! -f "$MARKER" ]; then
    # Keep native 1080x1920 resolution (no display size/density override)

    # Disable the rotate-suggestion button globally (0 = off, 1 = on)
    settings put secure show_rotation_suggestions 0 2>/dev/null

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
        if /system/bin/sqlite3 "$LDB" <<'SQL'
BEGIN;
DELETE FROM favorites WHERE container=-101;
INSERT INTO favorites (_id,title,intent,container,screen,cellX,cellY,spanX,spanY,itemType,appWidgetId,profileId,rank,options) VALUES
(1,'Phone','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.google.android.dialer/.extensions.GoogleDialtactsActivity;end',-101,0,0,0,1,1,0,-1,0,0,0),
(2,'Messages','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.google.android.apps.messaging/.ui.ConversationListActivity;end',-101,1,1,0,1,1,0,-1,0,1,0),
(3,'Clock','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.google.android.deskclock/com.android.deskclock.DeskClock;end',-101,2,2,0,1,1,0,-1,0,2,0),
(4,'Chrome','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.android.chrome/com.google.android.apps.chrome.Main;end',-101,3,3,0,1,1,0,-1,0,3,0),
(5,'Camera','#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;launchFlags=0x10200000;component=com.android.camera2/com.android.camera.CameraLauncher;end',-101,4,4,0,1,1,0,-1,0,4,0);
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

    if [ "$DB_OK" = 1 ] && [ "$ASI_OK" = 1 ]; then
        touch "$MARKER"
    fi
fi

# Ensure recents persistence directory exists (avoids TaskPersister errors)
mkdir -p /data/system_ce/0/recent_tasks
chown system system /data/system_ce/0/recent_tasks
chmod 700 /data/system_ce/0/recent_tasks
restorecon /data/system_ce/0/recent_tasks 2>/dev/null

for d in /sys/devices/system/cpu/cpu0/core_ctl /sys/devices/system/cpu/cpu4/core_ctl; do
    [ -d "$d" ] && echo 1 > "$d/disable" 2>/dev/null
done
for c in 1 3 4 5 6; do
    [ -e "/sys/devices/system/cpu/cpu$c/online" ] && echo 1 > "/sys/devices/system/cpu/cpu$c/online" 2>/dev/null
done
# keep the GPU at max while the UI is active (old Adreno 405 ramps slowly)
[ -e /sys/class/kgsl/kgsl-3d0/devfreq/governor ] && echo performance > /sys/class/kgsl/kgsl-3d0/devfreq/governor 2>/dev/null
[ -e /sys/class/kgsl/kgsl-3d0/devfreq/min_freq ] && echo 650000000 > /sys/class/kgsl/kgsl-3d0/devfreq/min_freq 2>/dev/null

settings put global window_animation_scale 0
settings put global transition_animation_scale 0
settings put global animator_duration_scale 0

sleep 3
/system/bin/am start -a android.settings.SETTINGS >/dev/null 2>&1
sleep 8
/system/bin/am start -a android.intent.action.MAIN -c android.intent.category.HOME >/dev/null 2>&1

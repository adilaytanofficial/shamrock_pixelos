#!/system/bin/sh
# Warm up Settings behind the keyguard so the first user open is fast.
# On Adreno 405 the first SkiaGL frame compiles shaders (~3 s cold);
# the hidden warm-up pays that cost before the user opens Settings.
# Also keep all CPU cores online and make animations instant.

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

#!/system/bin/sh
# After a clean install the modem can drop SIM data registration when it gets
# its first attach APN, and never take it back. Restarting rild recovers it.
# Watches the first boot only, and restarts rild at most once.
stuck() {
    [ "$(getprop debug.shamrock.datacheck.force)" = 1 ] && return 0
    s="$(dumpsys telephony.registry)"
    # not while a call is up
    echo "$s" | grep -qE "mCallState=[12]" && return 1
    # voice registered, data not
    echo "$s" | grep -qE "mVoiceRegState=0\(IN_SERVICE\), mDataRegState=1\("
}

bad=0
n=0
while [ $n -lt 30 ]; do          # 30 x 10 s
    sleep 10
    n=$((n + 1))
    if stuck; then bad=$((bad + 1)); else bad=0; fi
    if [ $bad -ge 3 ]; then
        log -t shamrock-datacheck "no data registration, restarting ril-daemon"
        setprop debug.shamrock.datacheck.force 0
        setprop persist.shamrock.datacheck restarted
        setprop ctl.restart ril-daemon
        setprop ctl.restart vendor.ril-daemon2
        exit 0
    fi
done
log -t shamrock-datacheck "data registration fine"
setprop persist.shamrock.datacheck ok

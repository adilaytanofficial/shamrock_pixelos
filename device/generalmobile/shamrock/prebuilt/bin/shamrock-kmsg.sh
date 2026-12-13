#!/system/bin/sh
# Preserve the previous boot's kernel log before the loop overwrites it.
cp /data/local/tmp/dmesg.txt /data/local/tmp/dmesg.prev.txt 2>/dev/null
chmod 644 /data/local/tmp/dmesg.prev.txt 2>/dev/null
{
  echo "=== ramoops/pstore dmesg ==="
  dmesg | grep -i -E "ramoops|pstore"
  echo "=== pstore files ==="
  ls -la /sys/fs/pstore
  for f in /sys/fs/pstore/*; do
    [ -f "$f" ] || continue
    echo "--- $f"
    cat "$f"
  done
} > /data/local/tmp/pstore_dump.txt 2>&1
sync
while true; do
  dmesg > /data/local/tmp/dmesg.txt
  chmod 644 /data/local/tmp/dmesg.txt 2>/dev/null
  /system/bin/sync
  sleep 1
done

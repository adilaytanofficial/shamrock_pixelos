#!/usr/bin/env python3
"""Apply Android 17 SystemUI/SettingsLib icon patches (Poco X3 reference)."""
import os, re, shutil, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
ASSETS = os.path.join(ROOT, "device/generalmobile/shamrock/patches/android17_assets/systemui/drawable")
SYS = os.path.join(ROOT, "frameworks/base/packages/SystemUI")

def copy_assets():
    dst = os.path.join(SYS, "res/drawable")
    for name in os.listdir(ASSETS):
        src = os.path.join(ASSETS, name)
        out = os.path.join(dst, name)
        data = open(src, "rb").read()
        if not os.path.isfile(out) or open(out, "rb").read() != data:
            open(out, "wb").write(data)
            print(f"[shamrock-a17] copied SystemUI drawable {name}", file=sys.stderr)

def patch_wifi_icons():
    p = os.path.join(SYS, "src/com/android/systemui/statusbar/policy/WifiIcons.java")
    data = open(p).read()
    old = """    static final int[] WIFI_FULL_ICONS = {
            com.android.internal.R.drawable.ic_wifi_signal_0,
            com.android.internal.R.drawable.ic_wifi_signal_1,
            com.android.internal.R.drawable.ic_wifi_signal_2,
            com.android.internal.R.drawable.ic_wifi_signal_3,
            com.android.internal.R.drawable.ic_wifi_signal_4
    };"""
    new = """    static final int[] WIFI_FULL_ICONS = {
            R.drawable.ic_qs_wifi_0,
            R.drawable.ic_qs_wifi_1,
            R.drawable.ic_qs_wifi_2,
            R.drawable.ic_qs_wifi_3,
            R.drawable.ic_qs_wifi_4
    };"""
    if old in data:
        data = data.replace(old, new, 1)
        open(p, "w").write(data)
        print("[shamrock-a17] patched WifiIcons", file=sys.stderr)
    if "R.drawable.ic_qs_wifi_0" not in data:
        print("[shamrock-a17] WARN WifiIcons patch failed", file=sys.stderr)

def patch_battery():
    p = os.path.join(ROOT, "frameworks/base/packages/SettingsLib/src/com/android/settingslib/graph/ThemedBatteryDrawable.kt")
    data = open(p).read()
    if "// Shamrock Android 17 pill battery" in data:
        pass
    else:
        start = data.find("    override fun draw(c: Canvas) {")
        end = data.find("    private fun batteryColorForLevel(level: Int): Int {")
        if start == -1 or end == -1:
            print("[shamrock-a17] WARN ThemedBatteryDrawable markers missing", file=sys.stderr)
        else:
            new_draw = '''    override fun draw(c: Canvas) {
        // Shamrock Android 17 pill battery
        val b = bounds
        if (b.isEmpty) return
        val w = b.width().toFloat()
        val h = b.height().toFloat()
        val radius = h / 2f
        val remainder = Paint(Paint.ANTI_ALIAS_FLAG).also {
            it.color = Color.parseColor("#FF8E8E93")
        }
        c.drawRoundRect(0f, 0f, w, h, radius, radius, remainder)
        val clip = Path().also {
            it.addRoundRect(RectF(0f, 0f, w, h), radius, radius, Path.Direction.CW)
        }
        c.save()
        c.clipPath(clip)
        val fill = Paint(Paint.ANTI_ALIAS_FLAG)
        fill.color = when {
            charging -> Color.parseColor("#FF34C759")
            powerSaveEnabled -> Color.parseColor("#FFFFC107")
            batteryLevel <= CRITICAL_LEVEL -> Color.parseColor("#FFFF3B30")
            else -> fillColor
        }
        val fraction = batteryLevel.coerceIn(0, 100) / 100f
        c.drawRect(0f, 0f, w * fraction, h, fill)
        c.restore()
        if (charging) {
            val bolt = Path()
            val bx = w * 0.60f
            val by = h * 0.14f
            val bw = w * 0.28f
            val bh = h * 0.78f
            bolt.moveTo(bx + bw * 0.55f, by)
            bolt.lineTo(bx, by + bh * 0.58f)
            bolt.lineTo(bx + bw * 0.42f, by + bh * 0.58f)
            bolt.lineTo(bx + bw * 0.28f, by + bh)
            bolt.lineTo(bx + bw, by + bh * 0.40f)
            bolt.lineTo(bx + bw * 0.56f, by + bh * 0.40f)
            bolt.close()
            val bp = Paint(Paint.ANTI_ALIAS_FLAG).also { it.color = Color.WHITE }
            c.drawPath(bolt, bp)
        }
    }

'''
            data = data[:start] + new_draw + data[end:]
            open(p, "w").write(data)
            print("[shamrock-a17] patched ThemedBatteryDrawable pill battery", file=sys.stderr)
    p = os.path.join(ROOT, "frameworks/base/packages/SettingsLib/src/com/android/settingslib/graph/ThemedBatteryDrawable.kt")
    data = open(p).read()
    data = data.replace("private const val WIDTH = 12f", "private const val WIDTH = 24f")
    data = data.replace("private const val HEIGHT = 20f", "private const val HEIGHT = 14f")
    open(p, "w").write(data)
    # battery icon dimens
    p = os.path.join(SYS, "res/values/dimens.xml")
    data = open(p).read()
    data = re.sub(r'<dimen name="status_bar_battery_icon_width">[^<]*</dimen>',
                  '<dimen name="status_bar_battery_icon_width">24.0dp</dimen>', data)
    data = re.sub(r'<dimen name="status_bar_battery_icon_height">[^<]*</dimen>',
                  '<dimen name="status_bar_battery_icon_height">14.0dp</dimen>', data)
    open(p, "w").write(data)

def patch_signal_drawable():
    p = os.path.join(ROOT, "frameworks/base/packages/SettingsLib/src/com/android/settingslib/graph/SignalDrawable.java")
    data = open(p).read()
    if "// Shamrock Android 17 signal bars" not in data:
        if "private int mCurrentDot;" in data and "private int mCurrentLevel" not in data:
            data = data.replace("    private int mCurrentDot;\n",
                                "    private int mCurrentDot;\n    private int mCurrentLevel;\n", 1)
        old_level = """    @Override
    protected boolean onLevelChange(int packedState) {
        super.onLevelChange(unpackLevel(packedState));"""
        new_level = """    @Override
    protected boolean onLevelChange(int packedState) {
        final int level = unpackLevel(packedState);
        mCurrentLevel = level;
        super.onLevelChange(level);"""
        if old_level in data:
            data = data.replace(old_level, new_level, 1)
        start = data.find("    @Override\n    public void draw(@NonNull Canvas canvas) {")
        end = data.find("    private void drawDotAndPadding(", start)
        if start == -1 or end == -1:
            print("[shamrock-a17] WARN SignalDrawable markers missing", file=sys.stderr)
        else:
            new_draw = '''    @Override
    public void draw(@NonNull Canvas canvas) {
        // Shamrock Android 17 signal bars
        final float w = getBounds().width();
        final float h = getBounds().height();
        if (w <= 0 || h <= 0) return;
        final int color = mForegroundPaint.getColor();
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        p.setColor(color);
        final Paint dim = new Paint(Paint.ANTI_ALIAS_FLAG);
        dim.setColor((color & 0x00FFFFFF) | 0x66000000);
        final boolean isRtl = getLayoutDirection() == LayoutDirection.RTL;
        if (isRtl) {
            canvas.save();
            canvas.translate(w, 0);
            canvas.scale(-1.0f, 1.0f);
        }
        final float sx = w / 16f;
        final float sy = h / 12f;
        final float[] heights = {5f, 7.5f, 10f, 12f};
        final float[] lefts = {0f, 4.5f, 9f, 13.5f};
        final float bw = 2.5f;
        int lvl = mCurrentLevel;
        if (lvl >= 10) lvl -= 10;
        lvl = Math.min(4, Math.max(0, lvl));
        for (int i = 0; i < 4; i++) {
            final float l = lefts[i] * sx;
            final float r = (lefts[i] + bw) * sx;
            final float t = (12f - heights[i]) * sy;
            final float b = 12f * sy;
            final float rad = (r - l) / 2f;
            canvas.drawRoundRect(l, t, r, b, rad, rad, i < lvl ? p : dim);
        }
        if (isRtl) canvas.restore();
    }

'''
            data = data[:start] + new_draw + data[end:]
        open(p, "w").write(data)
        print("[shamrock-a17] patched SignalDrawable rounded bars", file=sys.stderr)


def patch_qs_tiles():
    base = os.path.join(SYS, "src/com/android/systemui/qs/tiles")
    repls = {
        "AirplaneModeTile.java": [("com.android.internal.R.drawable.ic_qs_airplane", "R.drawable.stat_sys_airplane_mode")],
        "BatterySaverTile.java": [("com.android.internal.R.drawable.ic_qs_battery_saver", "R.drawable.ic_power_saver")],
        "BluetoothTile.java": [("com.android.internal.R.drawable.ic_qs_bluetooth", "R.drawable.ic_qs_bluetooth_on")],
        "DndTile.java": [("com.android.internal.R.drawable.ic_qs_dnd", "R.drawable.ic_qs_dnd_on")],
        "FlashlightTile.java": [("com.android.internal.R.drawable.ic_qs_flashlight", "R.drawable.ic_cancel_24")],
        "NightDisplayTile.java": [("com.android.internal.R.drawable.ic_qs_night_display_on", "R.drawable.ic_add_to_home")],
        "RotationLockTile.java": [("com.android.internal.R.drawable.ic_qs_auto_rotate", "R.drawable.stat_sys_rotate_portrait")],
        "UiModeNightTile.java": [("com.android.internal.R.drawable.ic_qs_ui_mode_night", "R.drawable.ic_important")],
    }
    for fn, pairs in repls.items():
        fp = os.path.join(base, fn)
        if not os.path.isfile(fp):
            print(f"[shamrock-a17] WARN missing {fn}", file=sys.stderr)
            continue
        data = open(fp).read()
        changed = False
        for old, new in pairs:
            if old in data:
                data = data.replace(old, new)
                changed = True
        if changed:
            open(fp, "w").write(data)
            print(f"[shamrock-a17] patched {fn}", file=sys.stderr)


FM = os.path.join(ROOT, "packages/apps/FMRadio")
FM_ASSETS = os.path.join(ROOT, "device/generalmobile/shamrock/patches/android17_assets/fmradio")


def patch_fmradio_icon():
    for rel in (
        "res/drawable/ic_launcher_background.xml",
        "res/drawable/ic_launcher_foreground.xml",
        "res/mipmap-anydpi-v26/ic_launcher.xml",
    ):
        src = os.path.join(FM_ASSETS, rel)
        dst = os.path.join(FM, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        data = open(src, "rb").read()
        if not os.path.isfile(dst) or open(dst, "rb").read() != data:
            open(dst, "wb").write(data)
            print(f"[shamrock-a17] copied FMRadio asset {rel}", file=sys.stderr)
    manifest = os.path.join(FM, "AndroidManifest.xml")
    data = open(manifest).read()
    if 'android:icon="@drawable/ic_launcher"' in data:
        data = data.replace('android:icon="@drawable/ic_launcher"',
                            'android:icon="@mipmap/ic_launcher"', 1)
        open(manifest, "w").write(data)
        print("[shamrock-a17] patched FMRadio manifest icon", file=sys.stderr)
    elif 'android:icon="@mipmap/ic_launcher"' not in data:
        print("[shamrock-a17] WARN FMRadio manifest icon patch failed", file=sys.stderr)

def main():
    copy_assets()
    patch_wifi_icons()
    patch_battery()
    patch_signal_drawable()
    patch_qs_tiles()
    patch_fmradio_icon()
    return 0

if __name__ == "__main__":
    sys.exit(main())

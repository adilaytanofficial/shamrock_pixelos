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
    old2 = """    public static final int QS_WIFI_DISABLED = com.android.internal.R.drawable.ic_wifi_signal_0;
    public static final int QS_WIFI_NO_NETWORK = com.android.internal.R.drawable.ic_wifi_signal_0;"""
    new2 = """    public static final int QS_WIFI_DISABLED = R.drawable.ic_qs_wifi_disconnected;
    public static final int QS_WIFI_NO_NETWORK = R.drawable.ic_qs_wifi_disconnected;"""
    changed = False
    if old2 in data:
        data = data.replace(old2, new2, 1)
        changed = True
    if old in data or changed:
        open(p, "w").write(data)
        print("[shamrock-a17] patched WifiIcons", file=sys.stderr)
    if "R.drawable.ic_qs_wifi_0" not in data or "R.drawable.ic_qs_wifi_disconnected" not in data:
        print("[shamrock-a17] WARN WifiIcons patch failed", file=sys.stderr)

def patch_battery():
    p = os.path.join(ROOT, "frameworks/base/packages/SettingsLib/src/com/android/settingslib/graph/ThemedBatteryDrawable.kt")
    data = open(p).read()
    start = data.find("    override fun draw(c: Canvas) {")
    end = data.find("    private fun batteryColorForLevel(level: Int): Int {")
    if start == -1 or end == -1:
        print("[shamrock-a17] WARN ThemedBatteryDrawable markers missing", file=sys.stderr)
    else:
        new_draw = '''    override fun draw(c: Canvas) {
        // Shamrock Android 17 Poco-style battery chip
        val b = bounds
        if (b.isEmpty) return
        val w = b.width().toFloat()
        val h = b.height().toFloat()
        val margin = h * (1f / 35f)
        val bodyH = h - margin * 2f
        val radius = bodyH / 2f
        val bodyW = bodyH * (61f / 33f)
        val fraction = batteryLevel.coerceIn(0, 100) / 100f
        val top = margin
        val bottom = top + bodyH
        val remainderPaint = Paint(Paint.ANTI_ALIAS_FLAG).also {
            it.color = Color.parseColor("#FF7B7F86")
        }
        val shamSettingsBattery = this@ThemedBatteryDrawable.fillPaint.colorFilter != null
        val shamLevelColor = when {
            batteryLevel <= 15 -> Color.parseColor("#FFF44336")
            batteryLevel <= 40 -> Color.parseColor("#FFFFC917")
            else -> Color.parseColor("#FF18CC47")
        }
        val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG).also {
            it.color = when {
                charging -> Color.parseColor("#FF18CC47")
                powerSaveEnabled -> Color.parseColor("#FFFFC917")
                shamSettingsBattery -> shamLevelColor
                else -> fillColor
            }
        }

        if (charging || powerSaveEnabled) {
            val extension = bodyH * (18f / 33f)
            val left = w - bodyW - extension
            val bodyRight = left + bodyW
            val bodyPath = Path().also {
                it.addRoundRect(RectF(left, top, bodyRight, bottom), radius, radius, Path.Direction.CW)
            }
            val symbol = Path()
            if (charging) {
                val bw = bodyH * (18f / 33f)
                val bh = bodyH * (23f / 33f)
                val bx = bodyRight - bodyH * (2f / 33f)
                val by = top + bodyH * (4f / 33f)
                symbol.moveTo(bx + bw * 0.58f, by)
                symbol.lineTo(bx, by + bh * 0.58f)
                symbol.lineTo(bx + bw * 0.42f, by + bh * 0.58f)
                symbol.lineTo(bx + bw * 0.30f, by + bh)
                symbol.lineTo(bx + bw, by + bh * 0.42f)
                symbol.lineTo(bx + bw * 0.58f, by + bh * 0.42f)
                symbol.close()
            } else {
                val size = bodyH * (20f / 33f)
                val sw = bodyH * (6f / 33f)
                val cx = bodyRight + bodyH * (7f / 33f)
                val cy = top + bodyH / 2f
                val hbar = Path().also {
                    it.addRoundRect(RectF(cx - size / 2f, cy - sw / 2f, cx + size / 2f, cy + sw / 2f), sw / 2f, sw / 2f, Path.Direction.CW)
                }
                val vbar = Path().also {
                    it.addRoundRect(RectF(cx - sw / 2f, cy - size / 2f, cx + sw / 2f, cy + size / 2f), sw / 2f, sw / 2f, Path.Direction.CW)
                }
                symbol.op(hbar, vbar, Path.Op.UNION)
            }
            val expanded = Path(symbol)
            val stroke = Path()
            val gapPaint = Paint().also {
                it.style = Paint.Style.STROKE
                it.strokeWidth = bodyH * (6f / 33f)
                it.strokeJoin = Paint.Join.ROUND
                it.strokeCap = Paint.Cap.ROUND
            }
            gapPaint.getFillPath(symbol, stroke)
            expanded.op(stroke, Path.Op.UNION)
            val visibleBody = Path().also { it.op(bodyPath, expanded, Path.Op.DIFFERENCE) }
            c.drawPath(visibleBody, remainderPaint)
            c.save()
            c.clipPath(visibleBody)
            c.drawRect(left, top, left + bodyW * fraction, bottom, fillPaint)
            c.restore()
            val symbolPaint = Paint(Paint.ANTI_ALIAS_FLAG).also { it.color = Color.WHITE }
            c.drawPath(symbol, symbolPaint)
        } else {
            val nubW = bodyH * (4f / 33f)
            val nubGap = bodyH * (3f / 33f)
            val nubH = bodyH * (13f / 33f)
            val bodyRight = w - nubGap - nubW
            val left = bodyRight - bodyW
            val bodyRect = RectF(left, top, bodyRight, bottom)
            c.drawRoundRect(bodyRect, radius, radius, remainderPaint)
            val clip = Path().also {
                it.addRoundRect(bodyRect, radius, radius, Path.Direction.CW)
            }
            c.save()
            c.clipPath(clip)
            c.drawRect(left, top, left + bodyW * fraction, bottom, fillPaint)
            c.restore()
            val nubTop = top + (bodyH - nubH) / 2f
            val nubPaint = if (fraction >= 0.999f) fillPaint else remainderPaint
            c.drawRoundRect(RectF(w - nubW, nubTop, w, nubTop + nubH), nubW / 2f, nubW / 2f, nubPaint)
        }
    }

'''
        data = data[:start] + new_draw + data[end:]
    data = data.replace("private var fillColor: Int = Color.MAGENTA",
                        "private var fillColor: Int = Color.WHITE")
    data = data.replace("private var backgroundColor: Int = Color.MAGENTA",
                        "private var backgroundColor: Int = Color.WHITE")
    data = data.replace("private var levelColor: Int = Color.MAGENTA",
                        "private var levelColor: Int = Color.WHITE")
    data = re.sub(r'private const val WIDTH = [0-9.]+f', 'private const val WIDTH = 31.5f', data)
    data = re.sub(r'private const val HEIGHT = [0-9.]+f', 'private const val HEIGHT = 14f', data)
    open(p, "w").write(data)
    print("[shamrock-a17] patched ThemedBatteryDrawable Poco battery chip", file=sys.stderr)
    p = os.path.join(SYS, "res/values/dimens.xml")
    data = open(p).read()
    data = re.sub(r'<dimen name="status_bar_battery_icon_width">[^<]*</dimen>',
                  '<dimen name="status_bar_battery_icon_width">31.5dp</dimen>', data)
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
        "CellularTile.java": [(
            """        if (cb.noSim) {
            state.icon = ResourceIcon.get(R.drawable.ic_qs_no_sim);
        } else {
            state.icon = ResourceIcon.get(R.drawable.ic_swap_vert);
        }""",
            """        if (cb.noSim) {
            state.icon = ResourceIcon.get(R.drawable.ic_qs_no_sim);
        } else if (mobileDataEnabled) {
            state.icon = ResourceIcon.get(R.drawable.ic_swap_vert);
        } else {
            state.icon = ResourceIcon.get(R.drawable.ic_qs_no_sim);
        }""",
        )],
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

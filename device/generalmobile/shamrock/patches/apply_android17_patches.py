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

def patch_wifi_activity():
    """Traffic arrows on the Wi-Fi/mobile icons; new-style connecting animation."""
    for rel, old, new in (
            ("res/values/config.xml",
             '<bool name="config_showActivity">false</bool>',
             '<bool name="config_showActivity">true</bool>'),
            ("src/com/android/systemui/qs/tiles/WifiTile.java",
             "com.android.internal.R.drawable.ic_signal_wifi_transient_animation",
             "com.android.systemui.R.drawable.ic_qs_wifi_transient")):
        p = os.path.join(SYS, rel)
        data = open(p).read()
        if old in data:
            open(p, "w").write(data.replace(old, new))
            print(f"[shamrock-a17] patched {rel}", file=sys.stderr)
        elif new not in data:
            print(f"[shamrock-a17] WARN pattern missing {rel}", file=sys.stderr)

def patch_activity_arrows():
    """Wi-Fi: mini arrows in the icon's corner. Mobile: arrows right of the signal.
    The active direction is solid, the other one dim."""
    def edit(rel, change):
        path = os.path.join(SYS, rel)
        data = open(path).read()
        new = change(data)
        if new != data:
            open(path, "w").write(new)
            print(f"[shamrock-a17] patched activity arrows in {rel}", file=sys.stderr)

    def image(name, src, size):
        extra = ('android:layout_height="@dimen/status_bar_wifi_signal_size"\n'
                 '                    android:layout_width="@dimen/status_bar_wifi_signal_size"'
                 if size == "wifi" else
                 'android:layout_height="wrap_content"\n'
                 '                    android:layout_width="wrap_content"\n'
                 '                    android:layout_gravity="center_vertical"')
        return (f'                <ImageView\n                    android:id="@+id/{name}"\n'
                f'                    {extra}\n                    android:src="@drawable/{src}"\n'
                f'                    android:visibility="gone" />\n')

    block = re.compile(r'[ \t]*<FrameLayout\s+android:id="@\+id/inout_container".*?</FrameLayout>\n', re.S)

    def wifi(data):
        if "ic_sb_wifi_in" in data:
            return data
        data, n = block.subn("", data, count=1)
        signal = re.compile(r'(android:id="@\+id/wifi_signal".*?/>\n)', re.S)
        arrows = ('            <FrameLayout\n                android:id="@+id/inout_container"\n'
                  '                android:layout_width="wrap_content"\n'
                  '                android:layout_height="wrap_content">\n'
                  + image("wifi_in", "ic_sb_wifi_in", "wifi")
                  + image("wifi_out", "ic_sb_wifi_out", "wifi")
                  + '            </FrameLayout>\n')
        data, m = signal.subn(lambda x: x.group(1) + arrows, data, count=1)
        assert n == 1 and m == 1, "wifi layout changed"
        return data

    def mobile(data):
        if "ic_sb_data_in" in data:
            return data
        data, n = block.subn("", data, count=1)
        arrows = ('        <FrameLayout\n            android:id="@+id/inout_container"\n'
                  '            android:layout_width="wrap_content"\n'
                  '            android:layout_height="17dp"\n'
                  '            android:paddingStart="2dp"\n'
                  '            android:layout_gravity="center_vertical">\n'
                  + image("mobile_in", "ic_sb_data_in", "data")
                  + image("mobile_out", "ic_sb_data_out", "data")
                  + '        </FrameLayout>\n')
        end = "    </com.android.keyguard.AlphaOptimizedLinearLayout>"
        assert n == 1 and end in data, "mobile layout changed"
        return data.replace(end, arrows + end, 1)

    def view(data):
        pattern = re.compile(
            r"mIn\.setVisibility\((\w+)\.activityIn \? View\.VISIBLE : View\.GONE\);\n"
            r"([ \t]+)mOut\.setVisibility\(\w+\.activityOut \? View\.VISIBLE : View\.GONE\);")
        return pattern.sub(lambda m: (
            "mIn.setVisibility(View.VISIBLE);\n"
            f"{m[2]}mOut.setVisibility(View.VISIBLE);\n"
            f"{m[2]}mIn.setImageAlpha({m[1]}.activityIn ? 255 : 90);\n"
            f"{m[2]}mOut.setImageAlpha({m[1]}.activityOut ? 255 : 90);"), data)

    edit("res/layout/status_bar_wifi_group.xml", wifi)
    edit("res/layout/status_bar_mobile_signal_group.xml", mobile)
    for name in ("StatusBarWifiView", "StatusBarMobileView"):
        edit(f"src/com/android/systemui/statusbar/{name}.java", view)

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

SIGNAL_OLD_GEOMETRY = '        final float sx = w / 16f;\n        final float sy = h / 12f;\n'
SIGNAL_NEW_GEOMETRY = '        // Android 17 draws these in 17x12; keep that shape inside any bounds.\n        final float dh = Math.min(h, w * 12f / 17f);\n        final float sx = dh * 17f / 12f / 16f;\n        final float sy = dh / 12f;\n        final float ox = (w - 16f * sx) / 2f;\n        final float oy = (h - dh) / 2f;\n'
SIGNAL_OLD_RECT = '            final float l = lefts[i] * sx;\n            final float r = (lefts[i] + bw) * sx;\n            final float t = (12f - heights[i]) * sy;\n            final float b = 12f * sy;\n'
SIGNAL_NEW_RECT = '            final float l = ox + lefts[i] * sx;\n            final float r = ox + (lefts[i] + bw) * sx;\n            final float t = oy + (12f - heights[i]) * sy;\n            final float b = oy + 12f * sy;\n'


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
        // Android 17 draws these in 17x12; keep that shape inside any bounds.
        final float dh = Math.min(h, w * 12f / 17f);
        final float sx = dh * 17f / 12f / 16f;
        final float sy = dh / 12f;
        final float ox = (w - 16f * sx) / 2f;
        final float oy = (h - dh) / 2f;
        final float[] heights = {5f, 7.5f, 10f, 12f};
        final float[] lefts = {0f, 4.5f, 9f, 13.5f};
        final float bw = 2.5f;
        int lvl = mCurrentLevel;
        if (lvl >= 10) lvl -= 10;
        lvl = Math.min(4, Math.max(0, lvl));
        for (int i = 0; i < 4; i++) {
            final float l = ox + lefts[i] * sx;
            final float r = ox + (lefts[i] + bw) * sx;
            final float t = oy + (12f - heights[i]) * sy;
            final float b = oy + 12f * sy;
            final float rad = (r - l) / 2f;
            canvas.drawRoundRect(l, t, r, b, rad, rad, i < lvl ? p : dim);
        }
        if (isRtl) canvas.restore();
    }

'''
            data = data[:start] + new_draw + data[end:]
        open(p, "w").write(data)
        print("[shamrock-a17] patched SignalDrawable rounded bars", file=sys.stderr)


def patch_turkish_ims_apns():
    """IMS APN entries for the Turkish operators."""
    p = os.path.join(ROOT, "vendor/aosp/prebuilt/common/etc/apns-conf.xml")
    data = open(p, encoding="utf-8").read()
    changed = False
    for mnc, name in (("01", "Turkcell"), ("02", "Vodafone TR"), ("03", "Turk Telekom")):
        if 'carrier="%s IMS"' % name in data:
            continue
        at = data.find('mcc="286" mnc="%s"' % mnc)
        if at == -1:
            continue
        at = data.rindex("\n", 0, at) + 1
        entry = ('  <apn carrier="%s IMS" mcc="286" mnc="%s" apn="ims" type="ims" '
                 'protocol="IPV4V6" roaming_protocol="IPV4V6" />\n' % (name, mnc))
        data = data[:at] + entry + data[at:]
        changed = True
    if changed:
        open(p, "w", encoding="utf-8").write(data)
        print("[shamrock-a17] added Turkish IMS APNs", file=sys.stderr)


def patch_signal_shape():
    """Trees patched earlier: fix the bar shape and widen the icon to Android 17's 17dp."""
    p = os.path.join(ROOT, "frameworks/base/packages/SettingsLib/src/com/android/settingslib/graph/SignalDrawable.java")
    data = open(p).read()
    new = data.replace(SIGNAL_OLD_GEOMETRY, SIGNAL_NEW_GEOMETRY).replace(SIGNAL_OLD_RECT, SIGNAL_NEW_RECT)
    new = new.replace("""    public int getIntrinsicWidth() {
        return mIntrinsicSize;""", """    public int getIntrinsicWidth() {
        return mIntrinsicSize * 17 / 15;""")
    if new != data:
        open(p, "w").write(new)
        print("[shamrock-a17] signal bars in Android 17 shape", file=sys.stderr)


def patch_volte_icon():
    """VoLTE status bar icon (SystemUI has none)."""
    base = os.path.join(ROOT, "frameworks/base/packages/SystemUI")
    assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "android17_assets/volte")
    for name, target in (
            ("VolteIconController.java", "src/com/android/systemui/statusbar/phone"),
            ("stat_sys_volte.xml", "res/drawable")):
        with open(os.path.join(assets, name), encoding="utf-8") as f:
            data = f.read()
        out = os.path.join(base, target, name)
        if not os.path.isfile(out) or open(out, encoding="utf-8").read() != data:
            open(out, "w", encoding="utf-8").write(data)
    p = os.path.join(base, "src/com/android/systemui/statusbar/phone/PhoneStatusBarPolicy.java")
    data = open(p, encoding="utf-8").read()
    if "mVolteIconController" in data:
        return
    for old, new in (
            ("    private final TelecomManager mTelecomManager;\n",
             "    private final TelecomManager mTelecomManager;\n"
             "    private final VolteIconController mVolteIconController;\n"),
            ("            PrivacyItemController privacyItemController) {\n",
             "            PrivacyItemController privacyItemController,\n"
             "            VolteIconController volteIconController) {\n"
             "        mVolteIconController = volteIconController;\n"),
            ("        // listen for broadcasts\n",
             "        mVolteIconController.init();\n\n        // listen for broadcasts\n")):
        if old not in data:
            print("[shamrock-a17] WARN VoLTE icon marker missing", file=sys.stderr)
            return
        data = data.replace(old, new, 1)
    open(p, "w", encoding="utf-8").write(data)
    print("[shamrock-a17] added VoLTE icon", file=sys.stderr)


def patch_volte_per_sim():
    """Each mobile signal icon carries its own VoLTE label, with a gap between two SIMs."""
    base = os.path.join(ROOT, "frameworks/base/packages/SystemUI")
    edits = (
        ("res/layout/status_bar_mobile_signal_group.xml", "@+id/mobile_volte", (
            ('        android:gravity="center_vertical"\n        android:orientation="horizontal" >\n',
             '        android:gravity="center_vertical"\n        android:orientation="horizontal"\n'
             '        android:paddingStart="4dp" >\n'),
            ('        <FrameLayout\n            android:layout_width="wrap_content"\n'
             '            android:layout_height="wrap_content"\n'
             '            android:layout_gravity="center_vertical">\n',
             '        <ImageView\n            android:id="@+id/mobile_volte"\n'
             '            android:layout_width="wrap_content"\n'
             '            android:layout_height="wrap_content"\n'
             '            android:layout_gravity="center_vertical"\n'
             '            android:src="@drawable/stat_sys_volte"\n'
             '            android:contentDescription="VoLTE"\n'
             '            android:visibility="gone" />\n'
             '        <FrameLayout\n            android:layout_width="wrap_content"\n'
             '            android:layout_height="wrap_content"\n'
             '            android:layout_gravity="center_vertical">\n'))),
        ("src/com/android/systemui/statusbar/StatusBarMobileView.java", "mMobileVolte", (
            ("import com.android.systemui.plugins.DarkIconDispatcher.DarkReceiver;\n",
             "import com.android.systemui.plugins.DarkIconDispatcher.DarkReceiver;\n"
             "import com.android.systemui.statusbar.phone.VolteIconController;\n"),
            ("    private View mMobileRoamingSpace;\n",
             "    private View mMobileRoamingSpace;\n"
             "    private ImageView mMobileVolte;\n"
             "    private final Runnable mVolteListener = this::bindVolte;\n"),
            ("        mMobileDrawable = new SignalDrawable(getContext());\n",
             "        mMobileVolte = findViewById(R.id.mobile_volte);\n"
             "        VolteIconController.addListener(mVolteListener);\n\n"
             "        mMobileDrawable = new SignalDrawable(getContext());\n"),
            ("            initViewState();\n", "            initViewState();\n            bindVolte();\n"),
            ("            requestLayout = updateState(state.copy());\n",
             "            requestLayout = updateState(state.copy());\n            bindVolte();\n"),
            ("    private void initViewState() {\n",
             "    private void bindVolte() {\n"
             "        int visibility = mState != null && VolteIconController.isVolte(mState.subId)\n"
             "                ? View.VISIBLE : View.GONE;\n"
             "        if (mMobileVolte.getVisibility() != visibility) {\n"
             "            mMobileVolte.setVisibility(visibility);\n"
             "            requestLayout();\n"
             "        }\n"
             "    }\n\n"
             "    private void initViewState() {\n"),
            ("        mMobileRoaming.setImageTintList(color);\n",
             "        mMobileRoaming.setImageTintList(color);\n"
             "        mMobileVolte.setImageTintList(color);\n"),
            ("        mMobileRoaming.setImageTintList(list);\n",
             "        mMobileRoaming.setImageTintList(list);\n"
             "        mMobileVolte.setImageTintList(list);\n"))))
    for rel, marker, replacements in edits:
        p = os.path.join(base, rel)
        data = open(p, encoding="utf-8").read()
        if marker in data:
            continue
        for old, new in replacements:
            if data.count(old) != 1:
                print("[shamrock-a17] WARN VoLTE per SIM marker missing in " + rel, file=sys.stderr)
                return
            data = data.replace(old, new, 1)
        open(p, "w", encoding="utf-8").write(data)
        print("[shamrock-a17] VoLTE label per SIM: " + rel, file=sys.stderr)


def patch_hide_lte_label():
    """No "LTE" text next to the signal bars (the VoLTE icon already says it)."""
    p = os.path.join(ROOT, "frameworks/base/packages/SystemUI/src/com/android/systemui/statusbar/phone/StatusBarSignalPolicy.java")
    data = open(p, encoding="utf-8").read()
    old = "        state.typeId = statusType;\n"
    new = ("        // Shamrock: no LTE label beside the signal bars.\n"
           "        state.typeId = statusType == com.android.systemui.R.drawable.ic_lte_mobiledata\n"
           "                || statusType == com.android.systemui.R.drawable.ic_lte_plus_mobiledata\n"
           "                ? 0 : statusType;\n")
    if new in data:
        return
    if old not in data:
        print("[shamrock-a17] WARN mobile type marker missing", file=sys.stderr)
        return
    open(p, "w", encoding="utf-8").write(data.replace(old, new, 1))
    print("[shamrock-a17] hid the LTE label", file=sys.stderr)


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


def patch_power_menu_centering():
    grid_content = '<?xml version="1.0" encoding="utf-8"?>\n<LinearLayout\n    xmlns:android="http://schemas.android.com/apk/res/android"\n    xmlns:app="http://schemas.android.com/apk/res-auto"\n    android:id="@+id/global_actions_container"\n    android:layout_width="match_parent"\n    android:layout_height="match_parent"\n    android:orientation="vertical"\n    android:gravity="center">\n\n  <com.android.systemui.globalactions.GlobalActionsFlatLayout\n      android:id="@id/global_actions_view"\n      android:layout_width="wrap_content"\n      android:layout_height="wrap_content"\n      android:layout_gravity="center"\n      android:layout_marginStart="@dimen/global_actions_side_margin"\n      android:orientation="vertical"\n      android:theme="@style/qs_theme"\n      android:clipChildren="false"\n      android:clipToPadding="false">\n\n    <GridLayout\n        android:id="@android:id/list"\n        android:layout_width="wrap_content"\n        android:layout_height="wrap_content"\n        android:layout_gravity="center_horizontal"\n        android:columnCount="2"\n        android:orientation="horizontal"\n        android:useDefaultMargins="false">\n\n      <RelativeLayout\n          android:id="@+id/global_actions_overflow_button"\n          android:layout_width="0dp"\n          android:layout_height="0dp"\n          android:visibility="gone" />\n    </GridLayout>\n  </com.android.systemui.globalactions.GlobalActionsFlatLayout>\n\n  <androidx.constraintlayout.widget.ConstraintLayout\n      android:id="@+id/global_actions_lock_message_container"\n      android:layout_width="match_parent"\n      android:layout_height="match_parent"\n      android:visibility="gone">\n    <TextView\n        android:id="@+id/global_actions_lock_message"\n        style="@style/TextAppearance.Control.Title"\n        android:layout_width="match_parent"\n        android:layout_height="wrap_content"\n        android:layout_marginHorizontal="@dimen/global_actions_side_margin"\n        android:drawablePadding="12dp"\n        android:gravity="center"\n        android:text="@string/global_action_lock_message"\n        app:layout_constraintBottom_toBottomOf="parent"\n        app:layout_constraintTop_toTopOf="parent"\n        app:layout_constraintVertical_bias="0.35"/>\n  </androidx.constraintlayout.widget.ConstraintLayout>\n\n  <com.android.systemui.globalactions.MinHeightScrollView\n      android:id="@+id/global_actions_scroll"\n      android:layout_width="match_parent"\n      android:layout_height="match_parent"\n      android:orientation="vertical"\n      android:visibility="gone"\n      android:scrollbars="none">\n\n    <LinearLayout\n        android:id="@+id/global_actions_grid_root"\n        android:layout_width="match_parent"\n        android:layout_height="wrap_content"\n        android:clipChildren="false"\n        android:orientation="vertical"\n        android:clipToPadding="false">\n\n      <FrameLayout\n          android:id="@+id/global_actions_wallet"\n          android:layout_width="match_parent"\n          android:layout_height="wrap_content"/>\n\n      <LinearLayout\n          android:id="@+id/global_actions_controls"\n          android:layout_width="match_parent"\n          android:layout_height="wrap_content"\n          android:orientation="vertical"/>\n\n    </LinearLayout>\n  </com.android.systemui.globalactions.MinHeightScrollView>\n</LinearLayout>\n'
    item_content = '<?xml version="1.0" encoding="utf-8"?>\n<com.android.systemui.globalactions.GlobalActionsItem\n    xmlns:android="http://schemas.android.com/apk/res/android"\n    android:layout_width="112dp"\n    android:layout_height="wrap_content"\n    android:layout_margin="4dp"\n    android:gravity="center_horizontal"\n    android:orientation="vertical"\n    android:paddingTop="6dp"\n    android:paddingBottom="6dp"\n    android:background="@android:color/transparent"\n    android:stateListAnimator="@anim/control_state_list_animator">\n    <FrameLayout\n        android:layout_width="72dp"\n        android:layout_height="72dp">\n        <ImageView\n            android:id="@*android:id/icon"\n            android:layout_width="36dp"\n            android:layout_height="36dp"\n            android:layout_gravity="center"\n            android:scaleType="centerInside"\n            android:tint="#FFFFFFFF" />\n    </FrameLayout>\n    <TextView\n        android:id="@*android:id/message"\n        android:layout_width="match_parent"\n        android:layout_height="wrap_content"\n        android:layout_marginTop="8dp"\n        android:singleLine="true"\n        android:ellipsize="end"\n        android:textSize="12sp"\n        android:fontFamily="google-sans-medium"\n        android:gravity="center"\n        android:textColor="#FFFFFFFF"\n        android:maxLines="1" />\n</com.android.systemui.globalactions.GlobalActionsItem>\n'
    for rel, content in (("res/layout/global_actions_grid_v2.xml", grid_content),
                         ("res/layout/global_actions_grid_item_v2.xml", item_content)):
        dst = os.path.join(SYS, rel)
        if not os.path.isfile(dst) or open(dst).read() != content:
            open(dst, "w").write(content)
            print("[shamrock-a17] wrote Poco power menu layout " + rel, file=sys.stderr)
    cfg_path = os.path.join(SYS, "res/values/config.xml")
    cfg = open(cfg_path).read()
    old_cfg = '<integer name="power_menu_max_columns">3</integer>'
    new_cfg = '<integer name="power_menu_max_columns">4</integer>'
    if old_cfg in cfg:
        open(cfg_path, "w").write(cfg.replace(old_cfg, new_cfg, 1))
    java_path = os.path.join(SYS, "src/com/android/systemui/globalactions/GlobalActionsDialog.java")
    j = open(java_path).read()
    changed = False
    if "updateShamrockPowerMenuScroll" not in j and '            initializeWalletView();\n            if (mBackgroundDrawable == null) {' in j:
        j = j.replace('            initializeWalletView();\n            if (mBackgroundDrawable == null) {', '            initializeWalletView();\n            updateShamrockPowerMenuScroll();\n            if (mBackgroundDrawable == null) {', 1)
        changed = True
    if "private void updateShamrockPowerMenuScroll()" not in j and '        private void fixNavBarClipping() {' in j:
        j = j.replace('        private void fixNavBarClipping() {', '        private void updateShamrockPowerMenuScroll() {\n            View scroll = findViewById(com.android.systemui.R.id.global_actions_scroll);\n            if (scroll == null) return;\n            View controls = findViewById(com.android.systemui.R.id.global_actions_controls);\n            View wallet = findViewById(com.android.systemui.R.id.global_actions_wallet);\n            boolean hasContent = (controls instanceof ViewGroup\n                    && ((ViewGroup) controls).getChildCount() > 0)\n                    || (wallet instanceof ViewGroup\n                    && ((ViewGroup) wallet).getChildCount() > 0);\n            scroll.setVisibility(hasContent ? View.VISIBLE : View.GONE);\n        }\n\n        private void fixNavBarClipping() {', 1)
        changed = True
    if "mControlsView.post(this::updateShamrockPowerMenuScroll)" not in j and '            if (mControlsUiController != null) {\n                mControlsUiController.show(mControlsView, this::dismissForControlsActivity);\n            }\n\n            mBackgroundDrawable.setAlpha(0);' in j:
        j = j.replace('            if (mControlsUiController != null) {\n                mControlsUiController.show(mControlsView, this::dismissForControlsActivity);\n            }\n\n            mBackgroundDrawable.setAlpha(0);', '            if (mControlsUiController != null) {\n                mControlsUiController.show(mControlsView, this::dismissForControlsActivity);\n            }\n            if (mControlsView != null) {\n                mControlsView.post(this::updateShamrockPowerMenuScroll);\n            }\n\n            mBackgroundDrawable.setAlpha(0);', 1)
        changed = True
    if "Shamrock Poco power menu card" not in j and '            initializeWalletView();\n            updateShamrockPowerMenuScroll();\n            if (mBackgroundDrawable == null) {' in j:
        j = j.replace('            initializeWalletView();\n            updateShamrockPowerMenuScroll();\n            if (mBackgroundDrawable == null) {', '            initializeWalletView();\n            // Shamrock Poco power menu card (slightly smaller)\n            final float powerDensity = mContext.getResources().getDisplayMetrics().density;\n            android.graphics.drawable.GradientDrawable powerCard =\n                    new android.graphics.drawable.GradientDrawable();\n            powerCard.setShape(android.graphics.drawable.GradientDrawable.RECTANGLE);\n            powerCard.setColor(0xFF1F1F1F);\n            powerCard.setCornerRadius(24f * powerDensity);\n            mGlobalActionsLayout.setBackground(powerCard);\n            mGlobalActionsLayout.setPadding(Math.round(12f * powerDensity),\n                    Math.round(15f * powerDensity), Math.round(12f * powerDensity),\n                    Math.round(15f * powerDensity));\n            updateShamrockPowerMenuScroll();\n            if (mBackgroundDrawable == null) {', 1)
        changed = True
    if "Shamrock Poco power action view" not in j and '        public View getView(int position, View convertView, ViewGroup parent) {\n            Action action = getItem(position);\n            View view = action.create(mContext, convertView, parent, LayoutInflater.from(mContext));\n            view.setOnClickListener(v -> onClickItem(position));\n            if (action instanceof LongPressAction) {\n                view.setOnLongClickListener(v -> onLongClickItem(position));\n            }\n            return view;\n        }' in j:
        j = j.replace('        public View getView(int position, View convertView, ViewGroup parent) {\n            Action action = getItem(position);\n            View view = action.create(mContext, convertView, parent, LayoutInflater.from(mContext));\n            view.setOnClickListener(v -> onClickItem(position));\n            if (action instanceof LongPressAction) {\n                view.setOnLongClickListener(v -> onLongClickItem(position));\n            }\n            return view;\n        }', '        public View getView(int position, View convertView, ViewGroup parent) {\n            Action action = getItem(position);\n            View view = action.create(mContext, convertView, parent, LayoutInflater.from(mContext));\n            view.setOnClickListener(v -> onClickItem(position));\n            if (action instanceof LongPressAction) {\n                view.setOnLongClickListener(v -> onLongClickItem(position));\n            }\n            // Shamrock Poco power action view\n            View icon = view.findViewById(android.R.id.icon);\n            if (icon != null) {\n                if (icon.getParent() instanceof View) {\n                    android.graphics.drawable.GradientDrawable circle =\n                            new android.graphics.drawable.GradientDrawable();\n                    circle.setShape(android.graphics.drawable.GradientDrawable.OVAL);\n                    circle.setColor(action instanceof EmergencyAction\n                            ? 0xFFFF5A52 : 0xFF3A3C40);\n                    ((View) icon.getParent()).setBackground(circle);\n                }\n                if (icon instanceof android.widget.ImageView) {\n                    ((android.widget.ImageView) icon).setScaleType(\n                            android.widget.ImageView.ScaleType.CENTER_INSIDE);\n                    ((android.widget.ImageView) icon).setColorFilter(\n                            action instanceof EmergencyAction ? 0xFF1F1F1F : 0xFFFFFFFF);\n                }\n            }\n            View message = view.findViewById(android.R.id.message);\n            if (message instanceof android.widget.TextView) {\n                ((android.widget.TextView) message).setTextColor(0xFFFFFFFF);\n                ((android.widget.TextView) message).setTextSize(\n                        android.util.TypedValue.COMPLEX_UNIT_SP, 12f);\n                ((android.widget.TextView) message).setTypeface(\n                        android.graphics.Typeface.create("google-sans-medium",\n                                android.graphics.Typeface.NORMAL));\n            }\n            if (getCount() == 3 && position == 2\n                    && view.getLayoutParams() instanceof android.widget.GridLayout.LayoutParams) {\n                android.widget.GridLayout.LayoutParams glp =\n                        (android.widget.GridLayout.LayoutParams) view.getLayoutParams();\n                glp.columnSpec = android.widget.GridLayout.spec(0, 2);\n                glp.rowSpec = android.widget.GridLayout.spec(1);\n                glp.setGravity(android.view.Gravity.CENTER_HORIZONTAL);\n                view.setLayoutParams(glp);\n            }\n            return view;\n        }', 1)
        changed = True
    if "LOCKDOWN_IN_POWER_MENU, 0, userId" in j:
        j = j.replace("LOCKDOWN_IN_POWER_MENU, 0, userId",
                      "LOCKDOWN_IN_POWER_MENU, 1, userId", 1)
        changed = True
    if "view.setBackgroundTintList(null);" not in j and "// Shamrock Poco power action view" in j:
        j = j.replace("// Shamrock Poco power action view\n            View icon",
                      "// Shamrock Poco power action view\n            view.setBackgroundTintList(null);\n            View icon", 1)
        changed = True
    if changed:
        open(java_path, "w").write(j)
        print("[shamrock-a17] patched Poco power menu dialog", file=sys.stderr)

def patch_charging_animation():
    layout = '<?xml version="1.0" encoding="utf-8"?>\n<FrameLayout\n    xmlns:android="http://schemas.android.com/apk/res/android"\n    android:layout_width="match_parent"\n    android:layout_height="match_parent">\n\n    <LinearLayout\n        android:id="@+id/charging_content"\n        android:layout_width="wrap_content"\n        android:layout_height="wrap_content"\n        android:layout_gravity="center"\n        android:gravity="center_horizontal"\n        android:orientation="vertical">\n\n        <FrameLayout\n            android:id="@+id/charging_ring"\n            android:layout_width="200dp"\n            android:layout_height="200dp">\n\n            <TextView\n                android:id="@+id/wireless_charging_percentage"\n                android:layout_width="wrap_content"\n                android:layout_height="wrap_content"\n                android:layout_gravity="center"\n                android:includeFontPadding="false"\n                android:singleLine="true"\n                android:textSize="52sp"\n                android:fontFamily="google-sans-medium"\n                android:textColor="#FFFFFFFF"\n                android:gravity="center" />\n        </FrameLayout>\n\n        <TextView\n            android:id="@+id/charging_status_label"\n            android:layout_width="wrap_content"\n            android:layout_height="wrap_content"\n            android:layout_marginTop="16dp"\n            android:gravity="center_vertical"\n            android:singleLine="true"\n            android:textSize="14sp"\n            android:fontFamily="google-sans-medium"\n            android:textColor="#FFE2E8F0"\n            android:text="Şarj ediliyor" />\n    </LinearLayout>\n</FrameLayout>\n'
    src = '/*\n * Copyright (C) 2018 The Android Open Source Project\n *\n * Licensed under the Apache License, Version 2.0 (the "License");\n * you may not use this file except in compliance with the License.\n * You may obtain a copy of the License at\n *\n *      http://www.apache.org/licenses/LICENSE-2.0\n *\n * Unless required by applicable law or agreed to in writing, software\n * distributed under the License is distributed on an "AS IS" BASIS,\n * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.\n * See the License for the specific language governing permissions and\n * limitations under the License.\n */\n\npackage com.android.systemui.charging;\n\nimport android.animation.ValueAnimator;\nimport android.content.Context;\nimport android.graphics.Canvas;\nimport android.graphics.Color;\nimport android.graphics.ColorFilter;\nimport android.graphics.Matrix;\nimport android.graphics.Paint;\nimport android.graphics.Path;\nimport android.graphics.PixelFormat;\nimport android.graphics.Rect;\nimport android.graphics.RectF;\nimport android.graphics.SweepGradient;\nimport android.graphics.Typeface;\nimport android.graphics.drawable.Drawable;\nimport android.graphics.drawable.GradientDrawable;\nimport android.util.AttributeSet;\nimport android.view.View;\nimport android.view.animation.PathInterpolator;\nimport android.widget.FrameLayout;\nimport android.widget.TextView;\n\nimport com.android.systemui.R;\n\n/**\n * Poco-style charging animation: progress ring with centered percentage and status pill.\n */\npublic class WirelessChargingLayout extends FrameLayout {\n    public final static int UNKNOWN_BATTERY_LEVEL = -1;\n    private static final int TRACK_COLOR = 0xFF41434A;\n    private static final int ARC_START = 0xFF8AB4F8;\n    private static final int ARC_END = 0xFF67D4FF;\n\n    private View mRing;\n    private boolean mNight;\n    private TextView mPercentage;\n    private TextView mStatus;\n    private final Rect mRingRect = new Rect();\n    private float mProgress = 0f;\n    private float mTargetProgress = 1f;\n    private boolean mUnknownLevel;\n\n    public WirelessChargingLayout(Context context) {\n        super(context);\n        init(context, null, UNKNOWN_BATTERY_LEVEL, UNKNOWN_BATTERY_LEVEL, false);\n    }\n\n    public WirelessChargingLayout(Context context, int transmittingBatteryLevel, int batteryLevel,\n            boolean isDozing) {\n        super(context);\n        init(context, null, transmittingBatteryLevel, batteryLevel, isDozing);\n    }\n\n    public WirelessChargingLayout(Context context, AttributeSet attrs) {\n        super(context, attrs);\n        init(context, attrs, UNKNOWN_BATTERY_LEVEL, UNKNOWN_BATTERY_LEVEL, false);\n    }\n\n    private void init(Context context, AttributeSet attrs, int transmittingBatteryLevel,\n            int batteryLevel, boolean isDozing) {\n        setWillNotDraw(false);\n        setClipChildren(false);\n        mNight = (context.getResources().getConfiguration().uiMode\n                & android.content.res.Configuration.UI_MODE_NIGHT_MASK)\n                == android.content.res.Configuration.UI_MODE_NIGHT_YES;\n        inflate(context, R.layout.wireless_charging_layout, this);\n\n        mRing = findViewById(R.id.charging_ring);\n        mPercentage = findViewById(R.id.wireless_charging_percentage);\n        mStatus = findViewById(R.id.charging_status_label);\n\n        GradientDrawable bg = new GradientDrawable(GradientDrawable.Orientation.TL_BR,\n                mNight ? new int[]{0xFF121214, 0xFF1C1E24, 0xFF15161A}\n                        : new int[]{0xFFFFFFFF, 0xFFECF2FD, 0xFFF8F9FA});\n        setBackground(bg);\n\n        mUnknownLevel = batteryLevel == UNKNOWN_BATTERY_LEVEL;\n        if (mUnknownLevel) {\n            mPercentage.setVisibility(GONE);\n            mTargetProgress = 0.65f;\n        } else {\n            int clamped = Math.max(0, Math.min(100, batteryLevel));\n            mTargetProgress = clamped / 100f;\n            mPercentage.setText(clamped + "%");\n        }\n\n        final float density = getResources().getDisplayMetrics().density;\n        final int dp = Math.round(density);\n        if (transmittingBatteryLevel != UNKNOWN_BATTERY_LEVEL) {\n            mStatus.setText("Kablosuz şarj");\n        } else {\n            mStatus.setText("Şarj ediliyor");\n        }\n        GradientDrawable pill = new GradientDrawable();\n        pill.setShape(GradientDrawable.RECTANGLE);\n        pill.setCornerRadius(999f * density);\n        pill.setColor(mNight ? 0xCC2A2E36 : 0xFFFFFFFF);\n        pill.setStroke(Math.max(1, Math.round(density)), mNight ? 0x8867D4FF : 0x881A73E8);\n        mStatus.setBackground(pill);\n        BoltDrawable bolt = new BoltDrawable(density);\n        mStatus.setCompoundDrawablesRelativeWithIntrinsicBounds(bolt, null, null, null);\n        mStatus.setCompoundDrawablePadding(Math.round(10f * density));\n        mStatus.setPadding(Math.round(14f * density), Math.round(9f * density),\n                Math.round(18f * density), Math.round(9f * density));\n        mStatus.setTextColor(mNight ? 0xFFE2E8F0 : 0xFF1A73E8);\n        mStatus.setTextSize(12f);\n        mStatus.setTypeface(Typeface.create("google-sans-medium", Typeface.NORMAL));\n\n        mPercentage.setTextSize(52f);\n        mPercentage.setTextColor(mNight ? Color.WHITE : 0xFF202124);\n        mPercentage.setTypeface(Typeface.create("google-sans-medium", Typeface.NORMAL));\n        mPercentage.setIncludeFontPadding(false);\n\n        mPercentage.setAlpha(0f);\n        mStatus.setAlpha(0f);\n        invalidate();\n\n        ValueAnimator progress = ValueAnimator.ofFloat(0f, mTargetProgress);\n        progress.setDuration(750);\n        progress.setInterpolator(new PathInterpolator(0.1f, 0f, 0f, 1f));\n        progress.addUpdateListener(a -> {\n            mProgress = (float) a.getAnimatedValue();\n            if (!mUnknownLevel) {\n                mPercentage.setText(Math.round(mProgress * 100f) + "%");\n            }\n            invalidate();\n        });\n\n        ValueAnimator alpha = ValueAnimator.ofFloat(0f, 1f);\n        alpha.setDuration(250);\n        alpha.setStartDelay(80);\n        alpha.addUpdateListener(a -> {\n            float v = (float) a.getAnimatedValue();\n            mPercentage.setAlpha(v);\n            mStatus.setAlpha(v);\n        });\n\n        ValueAnimator fade = ValueAnimator.ofFloat(1f, 0f);\n        fade.setDuration(300);\n        fade.setStartDelay(1480);\n        fade.addUpdateListener(a -> setAlpha((float) a.getAnimatedValue()));\n\n        progress.start();\n        alpha.start();\n        fade.start();\n        // IsDoing parameter is kept for API compatibility; background follows the system theme.\n        if (isDozing) {\n            setAlpha(1f);\n        }\n    }\n\n    @Override\n    public void draw(Canvas canvas) {\n        super.draw(canvas);\n    }\n\n    @Override\n    protected void onDraw(Canvas canvas) {\n        super.onDraw(canvas);\n        if (mRing == null || mRing.getVisibility() != VISIBLE) return;\n        final float density = getResources().getDisplayMetrics().density;\n        mRingRect.set(0, 0, mRing.getWidth(), mRing.getHeight());\n        offsetDescendantRectToMyCoords(mRing, mRingRect);\n        final float cx = mRingRect.exactCenterX();\n        final float cy = mRingRect.exactCenterY();\n        final float radius = 90f * density;\n        final float stroke = 10f * density;\n        final RectF oval = new RectF(cx - radius, cy - radius, cx + radius, cy + radius);\n\n        Paint track = new Paint(Paint.ANTI_ALIAS_FLAG);\n        track.setStyle(Paint.Style.STROKE);\n        track.setStrokeWidth(stroke);\n        track.setColor(mNight ? TRACK_COLOR : 0xFFDADCE0);\n        canvas.drawCircle(cx, cy, radius, track);\n\n        if (mProgress <= 0f) return;\n        final float sweep = 360f * Math.min(1f, mProgress);\n\n        Paint glow = new Paint(Paint.ANTI_ALIAS_FLAG);\n        glow.setStyle(Paint.Style.STROKE);\n        glow.setStrokeCap(Paint.Cap.ROUND);\n        glow.setStrokeWidth(stroke + 6f * density);\n        glow.setColor(mNight ? 0x3367D4FF : 0x331A73E8);\n        canvas.drawArc(oval, -90f, sweep, false, glow);\n\n        Paint arc = new Paint(Paint.ANTI_ALIAS_FLAG);\n        arc.setStyle(Paint.Style.STROKE);\n        arc.setStrokeCap(Paint.Cap.ROUND);\n        arc.setStrokeWidth(stroke);\n        SweepGradient gradient = new SweepGradient(cx, cy,\n                mNight ? new int[]{ARC_START, ARC_END, ARC_START}\n                        : new int[]{0xFF1A73E8, 0xFF00A8F0, 0xFF1A73E8},\n                new float[]{0f, 0.5f, 1f});\n        Matrix gradientMatrix = new Matrix();\n        gradientMatrix.setRotate(-90f, cx, cy);\n        gradient.setLocalMatrix(gradientMatrix);\n        arc.setShader(gradient);\n        canvas.drawArc(oval, -90f, sweep, false, arc);\n    }\n\n    private static class BoltDrawable extends Drawable {\n        private final Paint mPaint = new Paint(Paint.ANTI_ALIAS_FLAG);\n        private final Path mBolt = new Path();\n        private final float mSize;\n\n        BoltDrawable(float density) {\n            mSize = 28f * density;\n        }\n\n        @Override\n        public int getIntrinsicWidth() {\n            return Math.round(mSize);\n        }\n\n        @Override\n        public int getIntrinsicHeight() {\n            return Math.round(mSize);\n        }\n\n        @Override\n        public void draw(Canvas canvas) {\n            float s = mSize;\n            float r = s / 2f;\n            mPaint.setStyle(Paint.Style.FILL);\n            mPaint.setColor(0xFF18CC47);\n            canvas.drawCircle(r, r, r, mPaint);\n            mPaint.setColor(Color.WHITE);\n            mBolt.reset();\n            mBolt.moveTo(s * 0.58f, s * 0.12f);\n            mBolt.lineTo(s * 0.25f, s * 0.56f);\n            mBolt.lineTo(s * 0.48f, s * 0.56f);\n            mBolt.lineTo(s * 0.40f, s * 0.88f);\n            mBolt.lineTo(s * 0.76f, s * 0.42f);\n            mBolt.lineTo(s * 0.53f, s * 0.42f);\n            mBolt.close();\n            canvas.drawPath(mBolt, mPaint);\n        }\n\n        @Override\n        public void setAlpha(int alpha) {\n            mPaint.setAlpha(alpha);\n        }\n\n        @Override\n        public void setColorFilter(ColorFilter colorFilter) {\n            mPaint.setColorFilter(colorFilter);\n        }\n\n        @Override\n        public int getOpacity() {\n            return PixelFormat.TRANSLUCENT;\n        }\n    }\n}\n'
    dst_layout = os.path.join(SYS, "res/layout/wireless_charging_layout.xml")
    if open(dst_layout).read() != layout:
        open(dst_layout, "w").write(layout)
        print("[shamrock-a17] wrote Poco charging layout", file=sys.stderr)
    dst_src = os.path.join(SYS, "src/com/android/systemui/charging/WirelessChargingLayout.java")
    if open(dst_src).read() != src:
        open(dst_src, "w").write(src)
        print("[shamrock-a17] wrote Poco WirelessChargingLayout", file=sys.stderr)
    anim_path = os.path.join(SYS, "src/com/android/systemui/charging/WirelessChargingAnimation.java")
    a = open(anim_path).read()
    if "DURATION = 1133" in a:
        a = a.replace("DURATION = 1133", "DURATION = 1800", 1)
    old = '            params.height = WindowManager.LayoutParams.WRAP_CONTENT;\n            params.width = WindowManager.LayoutParams.MATCH_PARENT;\n            params.format = PixelFormat.TRANSLUCENT;'
    if old in a: a = a.replace(old, '            params.height = WindowManager.LayoutParams.MATCH_PARENT;\n            params.width = WindowManager.LayoutParams.MATCH_PARENT;\n            params.format = PixelFormat.TRANSLUCENT;', 1)
    old2 = '            params.flags = WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE\n                    | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE\n                    | WindowManager.LayoutParams.FLAG_DIM_BEHIND;'
    if old2 in a: a = a.replace(old2, '            params.flags = WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE\n                    | WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE\n                    | WindowManager.LayoutParams.FLAG_DIM_BEHIND\n                    | WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN\n                    | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS;', 1)
    # Draw above the navigation bar so the gesture handle does not show over the animation.
    nav_old = "params.type = WindowManager.LayoutParams.TYPE_KEYGUARD_DIALOG;"
    nav_new = ("params.type = WindowManager.LayoutParams.TYPE_NAVIGATION_BAR_PANEL;\n"
               "            params.setFitInsetsTypes(0);")
    if nav_old in a: a = a.replace(nav_old, nav_new, 1)
    if "params.dimAmount = .3f;" in a: a = a.replace("params.dimAmount = .3f;", "params.dimAmount = 0f;", 1)
    open(anim_path, "w").write(a)

def patch_color_fade():
    """Fade mode uses a colour layer with no buffers, so it must not get an EGL surface."""
    path = os.path.join(os.environ.get("ANDROID_BUILD_TOP", os.getcwd()),
                        "frameworks/base/services/core/java/com/android/server/display/ColorFade.java")
    a = open(path).read()
    old = "        // Prepare the surface for drawing.\n        if (!(createSurface() &&"
    new = ("        // Fading only changes the alpha of a colour layer; there is nothing to render.\n"
           "        if (mode == MODE_FADE) {\n"
           "            if (!createSurface()) {\n"
           "                return false;\n"
           "            }\n"
           "            mPrepared = true;\n"
           "            return true;\n"
           "        }\n\n") + old
    if "Fading only changes the alpha" not in a and old in a:
        open(path, "w").write(a.replace(old, new, 1))
        print("[shamrock-a17] patched ColorFade fade mode", file=sys.stderr)

def patch_hidl_get_service_sleep():
    """Without an enforced VINTF manifest every getService() slept 1 s (backlight off, app start)."""
    path = os.path.join(os.environ.get("ANDROID_BUILD_TOP", os.getcwd()),
                        "system/libhidl/transport/ServiceManagement.cpp")
    a = open(path).read()
    old = "    if (!kEnforceVintfManifest) {\n        ALOGE(\"getService: Potential race detected."
    new = ("    // Declared services are waited for below, and graphics HALs are either passthrough\n"
           "    // or absent, so only other undeclared services still need the grace period.\n"
           "    if (!kEnforceVintfManifest && transport == Transport::EMPTY &&\n"
           "        descriptor.find(\"android.hardware.graphics.\") != 0) {\n"
           "        ALOGE(\"getService: Potential race detected.")
    if old in a:
        open(path, "w").write(a.replace(old, new, 1))
        print("[shamrock-a17] patched HIDL getService sleep", file=sys.stderr)

def patch_idmap_id_targets():
    """Let an overlay target "id:7f......" for apps whose resource names are obfuscated."""
    base = os.path.join(os.environ.get("ANDROID_BUILD_TOP", os.getcwd()),
                        "frameworks/base/cmds/idmap2/libidmap2/ResourceMapping.cpp")
    a = open(base).read()
    old = ("    ResourceId target_id =\n"
           "        target_am->GetResourceId(*target_resource, \"\", target_package->GetPackageName());\n")
    new = ("    // \"id:7f......\" names a resource by number. Ids move when the target is rebuilt, so\n"
           "    // these entries only apply to the copy shipped on a system partition.\n"
           "    ResourceId target_id = 0U;\n"
           "    if (target_resource->rfind(\"id:\", 0) == 0) {\n"
           "      if (target_path.rfind(\"/data/\", 0) != 0) {\n"
           "        constexpr int kHexBase = 16;\n"
           "        target_id = static_cast<ResourceId>(strtoul(target_resource->c_str() + 3, nullptr, kHexBase));\n"
           "        if (!utils::ResToTypeEntryName(*target_am, target_id)) {\n"
           "          target_id = 0U;\n"
           "        }\n"
           "      }\n"
           "    } else {\n"
           "      target_id =\n"
           "          target_am->GetResourceId(*target_resource, \"\", target_package->GetPackageName());\n"
           "    }\n")
    if "target_path" not in a and old in a:
        a = a.replace(old, new, 1)
        a = a.replace("                                                               const XmlParser& overlay_parser,\n"
                      "                                                               LogInfo& log_info) {",
                      "                                                               const XmlParser& overlay_parser,\n"
                      "                                                               const std::string& target_path,\n"
                      "                                                               LogInfo& log_info) {", 1)
        a = a.replace("string_pool_offset, *(*parser), log_info);",
                      "string_pool_offset, *(*parser),\n                              target_apk_assets.GetPath(), log_info);", 1)
        open(base, "w").write(a)
        h = base.replace("ResourceMapping.cpp", "../include/idmap2/ResourceMapping.h")
        t = open(h).read()
        t = t.replace("const XmlParser& overlay_parser,", "const XmlParser& overlay_parser,\n"
                      "                                                       const std::string& target_path,", 1)
        open(h, "w").write(t)
        print("[shamrock-a17] patched idmap2 id targets", file=sys.stderr)

def patch_qs_header_color():
    """The strip behind the quick settings clock was hard-coded black; use the Settings surface."""
    for name, old, new in (
            ("res/layout/qs_panel.xml", 'android:background="#ff000000"', 'android:background="#ff1f1f1f"'),
            ("res/drawable/qs_bg_gradient.xml", '"#ff000000"', '"#ff1f1f1f"'),
            ("res/drawable/qs_bg_gradient.xml", '"#00000000"', '"#001f1f1f"')):
        path = os.path.join(SYS, name)
        data = open(path).read()
        if old in data:
            open(path, "w").write(data.replace(old, new))
            print("[shamrock-a17] patched " + name, file=sys.stderr)

def patch_status_bar_spacing():
    """Bring Wi-Fi and location close to the battery."""
    edit(os.path.join(SYS, "src/com/android/systemui/statusbar/phone/PhoneStatusBarPolicy.java"),
         "static final int LOCATION_STATUS_ICON_ID = PrivacyType.TYPE_LOCATION.getIconId();",
         "static final int LOCATION_STATUS_ICON_ID = R.drawable.stat_sys_location_narrow;")
    edit(os.path.join(SYS, "res/values/dimens.xml"),
         '<dimen name="signal_cluster_battery_padding">6dp</dimen>',
         '<dimen name="signal_cluster_battery_padding">4dp</dimen>')

def edit(path, old, new):
    data = open(path).read()
    if new in data:
        return
    if old not in data:
        print(f"[shamrock-a17] pattern not found in {path}: {old}", file=sys.stderr)
        return
    open(path, "w").write(data.replace(old, new, 1))
    print(f"[shamrock-a17] patched {os.path.basename(path)}", file=sys.stderr)

def patch_wifi_no_internet_icons():
    """Settings' "connected, no internet" icons: status bar arcs plus "!" instead of the old wedge."""
    base = os.path.join(ROOT, "frameworks/base/packages")
    for level in range(5):
        src = open(os.path.join(base, "SystemUI/res/drawable/ic_qs_wifi_%d.xml" % level)).read()
        paths = re.findall(r"<path[^>]*/>", src, re.S)
        paths = [p.replace("#FF000000", "@android:color/white").replace("#FFFFFFFF", "@android:color/white")
                 for p in paths]
        out = ('<?xml version="1.0" encoding="utf-8"?>\n'
               '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
               '    android:width="24dp" android:height="24dp"\n'
               '    android:viewportWidth="24" android:viewportHeight="24">\n'
               '  <group>\n'
               '    <clip-path android:pathData="M0,0H24V24H0Z M18.6,12.4a5.4,5.4 0,1 0,0.01 0Z"\n'
               '        />\n'
               '    <group android:scaleX="1.4806" android:scaleY="1.4806" android:translateY="3.12">\n'
               '      ' + "\n      ".join(paths) + "\n"
               '    </group>\n'
               '  </group>\n'
               '  <path android:fillColor="@android:color/white"\n'
               '      android:pathData="M17.4,13.6a1.2,1.2 0,0 1,2.4 0v3.8a1.2,1.2 0,0 1,-2.4 0z"/>\n'
               '  <path android:fillColor="@android:color/white"\n'
               '      android:pathData="M18.6,19.2a1.4,1.4 0,1 0,0.01 0z"/>\n'
               '</vector>\n')
        dst = os.path.join(base, "SettingsLib/res/drawable/ic_show_x_wifi_signal_%d.xml" % level)
        if open(dst).read() != out:
            open(dst, "w").write(out)
            print("[shamrock-a17] wrote no-internet Wi-Fi icon %d" % level, file=sys.stderr)

def patch_wifi_statusbar_no_internet():
    """Status bar: connected without internet shows the arcs plus "!", with no data arrows on top."""
    base = os.path.join(ROOT, "frameworks/base/packages/SystemUI/src/com/android/systemui/statusbar/policy")
    edits = {
        "WifiIcons.java": [(
            "static final int[][] WIFI_SIGNAL_STRENGTH = QS_WIFI_SIGNAL_STRENGTH;",
            "static final int[][] WIFI_SIGNAL_STRENGTH = {\n"
            "            {\n"
            + "".join("                    R.drawable.ic_show_x_wifi_signal_%d,\n" % i for i in range(5)) +
            "            },\n"
            "            WIFI_FULL_ICONS\n"
            "    };")],
        "WifiSignalController.java": [(
            "ssidPresent && mCurrentState.activityIn, ssidPresent && mCurrentState.activityOut,",
            "ssidPresent && mCurrentState.inetCondition == 1 && mCurrentState.activityIn,\n"
            "                ssidPresent && mCurrentState.inetCondition == 1 && mCurrentState.activityOut,")],
    }
    for name, pairs in edits.items():
        path = os.path.join(base, name)
        data = open(path).read()
        for old, new in pairs:
            if new in data:
                continue
            if old not in data:
                print("[shamrock-a17] pattern not found in %s: %s" % (name, old), file=sys.stderr)
                continue
            data = data.replace(old, new, 1)
            open(path, "w").write(data)
            print("[shamrock-a17] patched %s" % name, file=sys.stderr)

def main():
    copy_assets()
    patch_wifi_icons()
    patch_wifi_activity()
    patch_activity_arrows()
    patch_battery()
    patch_signal_drawable()
    patch_turkish_ims_apns()
    patch_signal_shape()
    patch_volte_icon()
    patch_volte_per_sim()
    patch_hide_lte_label()
    patch_qs_tiles()
    patch_power_menu_centering()
    patch_charging_animation()
    patch_wifi_no_internet_icons()
    patch_wifi_statusbar_no_internet()
    patch_color_fade()
    patch_hidl_get_service_sleep()
    patch_idmap_id_targets()
    patch_qs_header_color()
    patch_status_bar_spacing()
    return 0

if __name__ == "__main__":
    sys.exit(main())

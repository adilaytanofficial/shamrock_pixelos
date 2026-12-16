#!/usr/bin/env python3
"""Apply device-specific Settings patches to the local source tree.

The repository is restricted to device/, vendor/ and kernel/, so this patch
lives in device/ and is applied automatically from device.mk before Settings
is compiled.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))

SETTINGS_HOMEPAGE = "packages/apps/Settings/src/com/android/settings/homepage/SettingsHomepageActivity.java"
SOUND_SETTINGS_XML = "packages/apps/Settings/res/xml/sound_settings.xml"
APP_HEADER_CONTROLLER = "packages/apps/Settings/src/com/android/settings/applications/appinfo/AppHeaderViewPreferenceController.java"
ADAPTER_JAVA = "packages/apps/Settings/src/com/android/settings/widget/HighlightablePreferenceGroupAdapter.java"

APP_HEADER_OLD = """        mEntityHeaderController
                .setLabel(appEntry)
                .setIcon(appEntry)
                .setIsInstantApp(isInstantApp)
                .done(activity, false /* rebindActions */);
"""
APP_HEADER_NEW = """        mEntityHeaderController
                .setLabel(appEntry)
                .setIcon(appEntry)
                .setIsInstantApp(isInstantApp)
                .setSummary(mPackageName)
                .done(activity, false /* rebindActions */);
"""

DOLBY_PREF = """    <!-- Dolby Atmos -->
    <Preference
        android:key="dolby_atmos"
        android:title="Dolby Atmos"
        android:summary="Immersive sound enhancement"
        android:order="-173"
        settings:searchable="false">
        <intent
            android:action="com.shamrock.dolbyatmos.OPEN"
            android:targetPackage="com.shamrock.dolbyatmos"
            android:targetClass="com.shamrock.dolbyatmos.DolbyAtmosActivity" />
    </Preference>

"""
SOUND_ANCHOR = "    <!-- Call volume -->\n"

OLD_BLOCK = """        if (!getSystemService(ActivityManager.class).isLowRamDevice()) {
            // Only allow contextual feature on high ram devices.
            showFragment(new ContextualCardsFragment(), R.id.contextual_cards_content);
        }
"""
NEW_BLOCK = """        // Shamrock: top suggestion/contextual cards area removed.
"""

PREF_LAYOUT = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="74dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="12dp"
    android:paddingBottom="12dp"
    android:clipToPadding="false"
    android:focusable="true">

    <ImageView
        android:id="@android:id/icon"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:layout_marginEnd="16dp"
        android:scaleType="fitCenter"
        android:importantForAccessibility="no" />

    <RelativeLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1">

        <TextView
            android:id="@android:id/title"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textSize="18sp"
            android:fontFamily="sans-serif-medium"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />

        <TextView
            android:id="@android:id/summary"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_below="@android:id/title"
            android:layout_alignStart="@android:id/title"
            android:layout_marginTop="2dp"
            android:textSize="14sp"
            android:fontFamily="sans-serif"
            android:textColor="@color/shamrock_card_summary_color"
            android:maxLines="4"
            android:ellipsize="end" />
    </RelativeLayout>

    <LinearLayout
        android:id="@android:id/widget_frame"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:gravity="end|center_vertical"
        android:orientation="vertical"
        android:paddingStart="12dp" />
</LinearLayout>
"""

SEARCH_BAR_LAYOUT = """<?xml version="1.0" encoding="utf-8"?>
<com.google.android.material.card.MaterialCardView
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:id="@+id/search_bar"
    style="@style/SearchBarStyle"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    app:layout_scrollFlags="scroll|enterAlways">
    <Toolbar
        android:id="@+id/search_action_bar"
        android:layout_width="match_parent"
        android:layout_height="@dimen/search_bar_height"
        android:background="@android:color/transparent"
        android:contentInsetStartWithNavigation="@dimen/search_bar_content_inset"
        android:navigationIcon="@drawable/shamrock_search_icon">
        <TextView
            android:id="@+id/search_action_bar_title"
            style="@style/TextAppearance.SearchBar"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_gravity="start|center_vertical"
            android:text="@string/search_menu"/>
    </Toolbar>
    <ImageView
        android:id="@+id/account_avatar"
        android:visibility="gone"
        android:paddingEnd="@dimen/search_bar_avatar_end_padding"
        android:paddingTop="@dimen/search_bar_avatar_top_bottom_padding"
        android:paddingBottom="@dimen/search_bar_avatar_top_bottom_padding"
        android:layout_width="@dimen/search_bar_avatar_width"
        android:layout_height="@dimen/search_bar_height"
        android:layout_gravity="end"
        android:contentDescription="@string/search_bar_account_avatar_content_description"/>
</com.google.android.material.card.MaterialCardView>
"""

SEARCH_ICON = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="@color/shamrock_search_bar_text_color"
        android:pathData="M20.49,19l-5.73,-5.73C15.53,12.2 16,10.91 16,9.5C16,5.91 13.09,3 9.5,3S3,5.91 3,9.5C3,13.09 5.91,16 9.5,16c1.41,0 2.7,-0.47 3.77,-1.24L19,20.49L20.49,19zM5,9.5C5,7.01 7.01,5 9.5,5S14,7.01 14,9.5S11.99,14 9.5,14S5,11.99 5,9.5z"/>
</vector>
"""


def card_bg_xml(tl, tr, bl, br):
    return f"""<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android"
    android:color="#26FFFFFF">
    <item>
        <shape android:shape="rectangle">
            <solid android:color="@color/shamrock_card_background" />
            <corners android:topLeftRadius="{tl}dp" android:topRightRadius="{tr}dp"
                android:bottomLeftRadius="{bl}dp" android:bottomRightRadius="{br}dp" />
        </shape>
    </item>
</ripple>
"""


ICON_BG_COLORS = {
    "homepage_network_background": "#FF67D4FF",
    "homepage_connected_device_background": "#FF67D4FF",
    "homepage_app_and_notification_background": "#FFA1C9FF",
    "homepage_battery_background": "#FFB6E3C0",
    "homepage_display_background": "#FFFFB683",
    "homepage_sound_background": "#FFF2B8D0",
    "homepage_storage_background": "#FFF6C453",
    "homepage_security_background": "#FFD0BCFF",
    "homepage_accounts_background": "#FFFFE08A",
    "homepage_accessibility_background": "#FFB7E4C7",
    "homepage_system_background": "#FFC9C9C9",
    "homepage_support_background": "#FFA1C9FF",
    "homepage_generic_icon_background": "#FFF2B8D0",
    "homepage_location_background": "#FF9BE7C4",
    "homepage_about_background": "#FFA1C9FF",
    "homepage_privacy_background": "#FFD0BCFF",
}

# icon file -> (homepage bg color resource, original foreground drawable, dark glyph color)
HOMEPAGE_ICONS = {
    "network": ("homepage_network_background", "ic_settings_wireless_white", "#FF0C4A6E"),
    "connected_device": ("homepage_connected_device_background", "ic_devices_other", "#FF0C4A6E"),
    "apps": ("homepage_app_and_notification_background", "ic_apps", "#FF173A6B"),
    "battery": ("homepage_battery_background", "ic_settings_battery_white", "#FF103D1F"),
    "display": ("homepage_display_background", "ic_settings_display_white", "#FF4A2600"),
    "sound": ("homepage_sound_background", "ic_volume_up_24dp", "#FF4A0D2B"),
    "storage": ("homepage_storage_background", "ic_storage_white", "#FF4A3200"),
    "privacy": ("homepage_privacy_background", "ic_settings_privacy", "#FF2A1B4A"),
    "location": ("homepage_location_background", "ic_settings_location", "#FF0B3D2E"),
    "security": ("homepage_security_background", "ic_settings_security_white", "#FF2A1B4A"),
    "accounts": ("homepage_accounts_background", "ic_settings_accounts", "#FF4A3200"),
    "accessibility": ("homepage_accessibility_background", "ic_settings_accessibility", "#FF0B3D2E"),
    "system_dashboard": ("homepage_system_background", "ic_settings_system_dashboard_white", "#FF202020"),
    "about": ("homepage_about_background", "ic_phone_info", "#FF173A6B"),
    "support": ("homepage_support_background", "ic_help", "#FF173A6B"),
    "night_display": ("homepage_generic_icon_background", "ic_settings_night_display_white", "#FF4A2600"),
    "notification": ("homepage_generic_icon_background", "ic_notifications_white", "#FF4A0D2B"),
}

DARK_COLORS = {
    "shamrock_settings_background": "#FF1F1F1F",
    "shamrock_card_background": "#FF393939",
    "shamrock_card_title_color": "#FFE2E2E2",
    "shamrock_card_summary_color": "#FFC6C6C6",
    "shamrock_search_bar_background": "#FF0E0E0E",
    "shamrock_search_bar_stroke": "#FF474747",
    "shamrock_search_bar_text_color": "#FFC6C6C6",
    "shamrock_category_title_color": "#FF9CC7FF",
}
LIGHT_COLORS = {
    "shamrock_settings_background": "#FFF7F7F7",
    "shamrock_card_background": "#FFFFFFFF",
    "shamrock_card_title_color": "#FF1F1F1F",
    "shamrock_card_summary_color": "#FF5F6368",
    "shamrock_search_bar_background": "#FFFFFFFF",
    "shamrock_search_bar_stroke": "#FFDADADA",
    "shamrock_search_bar_text_color": "#FF5F6368",
    "shamrock_category_title_color": "#FF1A73E8",
}


def patch_text(path, replacements, label):
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path} for {label}", file=sys.stderr)
        return True
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    changed = False
    for old, new in replacements:
        if old in data:
            data = data.replace(old, new, 1)
            changed = True
    if changed:
        with open(full, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"[shamrock-settings] updated {label}", file=sys.stderr)
    return True


def patch_colors(path, updates):
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    changed = False
    for name, value in updates.items():
        pat = re.compile(r'(<color\s+name="' + re.escape(name) + r'">)[^<]*(</color>)')
        if pat.search(data):
            new_data = pat.sub(lambda m: m.group(1) + value + m.group(2), data)
        else:
            new_data = data.replace("</resources>", f'    <color name="{name}">{value}</color>\n</resources>', 1)
        if new_data != data:
            data = new_data
            changed = True
    if changed:
        with open(full, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"[shamrock-settings] updated colors in {path}", file=sys.stderr)


def patch_style_block(path, style_name, new_block, label):
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path} for {label}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    pat = re.compile(r'(<style\s+name="' + re.escape(style_name) + r'"[^>]*>).*?(</style>)', re.S)
    if pat.search(data):
        new_data = pat.sub(lambda m: new_block, data, count=1)
    else:
        print(f"[shamrock-settings] WARN: style {style_name} not found in {path}", file=sys.stderr)
        return
    if new_data != data:
        with open(full, "w", encoding="utf-8") as f:
            f.write(new_data)
        print(f"[shamrock-settings] updated {label}", file=sys.stderr)


def patch_overlay_dimens():
    path = "vendor/aosp/overlay-pixel/common/packages/apps/Settings/res/values/dimens.xml"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    updates = {
        "search_bar_margin": "12.0dip",
        "search_bar_corner_radius": "36.0dip",
        "search_bar_height": "72.0dip",
        "search_bar_text_size": "18sp",
        "search_bar_content_inset": "56.0dip",
        "search_bar_card_elevation": "0.0dip",
    }
    for name, value in updates.items():
        pat = re.compile(r'(<dimen\s+name="' + re.escape(name) + r'">)[^<]*(</dimen>)')
        if pat.search(data):
            data = pat.sub(lambda m: m.group(1) + value + m.group(2), data)
        else:
            data = data.replace("</resources>", f'    <dimen name="{name}">{value}</dimen>\n</resources>', 1)
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print("[shamrock-settings] updated Android 17 search bar dimensions overlay", file=sys.stderr)


def patch_overlay_ui():
    # Search bar text style (shared static overlay for Settings)
    patch_style_block(
        "vendor/aosp/overlay-pixel/common/packages/apps/Settings/res/values/styles.xml",
        "TextAppearance.SearchBar",
        """    <style name="TextAppearance.SearchBar" parent="@android:style/TextAppearance.Material.Widget.Toolbar.Subtitle">
        <item name="android:textSize">@dimen/search_bar_text_size</item>
        <item name="android:textColor">@color/shamrock_search_bar_text_color</item>
        <item name="android:layout_gravity">start|center_vertical</item>
        <item name="android:fontFamily">sans-serif</item>
    </style>""",
        "Android 17 search bar text style",
    )
    patch_overlay_dimens()
    patch_colors(
        "vendor/aosp/overlay-pixel/common/packages/apps/Settings/res/values-night/colors.xml",
        {"search_bar_background": "#FF0E0E0E"},
    )
    patch_text(
        "vendor/aosp/overlay-pixel/common/packages/apps/Settings/res/values/bools.xml",
        [('<bool name="config_show_avatar_in_homepage">true</bool>',
          '<bool name="config_show_avatar_in_homepage">false</bool>')],
        "hide homepage account avatar",
    )


def install_files(base):
    layout = os.path.join(base, "layout/preference_material.xml")
    if not os.path.isfile(layout) or open(layout, encoding="utf-8").read() != PREF_LAYOUT:
        open(layout, "w", encoding="utf-8").write(PREF_LAYOUT)
        print("[shamrock-settings] installed Android 17 style preference row layout", file=sys.stderr)
    search_layout = os.path.join(base, "layout/search_bar.xml")
    if not os.path.isfile(search_layout) or open(search_layout, encoding="utf-8").read() != SEARCH_BAR_LAYOUT:
        open(search_layout, "w", encoding="utf-8").write(SEARCH_BAR_LAYOUT)
        print("[shamrock-settings] installed Android 17 search bar layout", file=sys.stderr)
    drawable_dir = os.path.join(base, "drawable")
    os.makedirs(drawable_dir, exist_ok=True)
    cards = {
        "shamrock_pref_card_bg.xml": card_bg_xml(28, 28, 28, 28),
        "shamrock_card_single_bg.xml": card_bg_xml(28, 28, 28, 28),
        "shamrock_card_top_bg.xml": card_bg_xml(28, 28, 2, 2),
        "shamrock_card_middle_bg.xml": card_bg_xml(2, 2, 2, 2),
        "shamrock_card_bottom_bg.xml": card_bg_xml(2, 2, 28, 28),
    }
    for name, content in cards.items():
        p = os.path.join(drawable_dir, name)
        if not os.path.isfile(p) or open(p, encoding="utf-8").read() != content:
            open(p, "w", encoding="utf-8").write(content)
    p = os.path.join(drawable_dir, "shamrock_search_icon.xml")
    if not os.path.isfile(p) or open(p, encoding="utf-8").read() != SEARCH_ICON:
        open(p, "w", encoding="utf-8").write(SEARCH_ICON)


def patch_homepage_icons(base):
    drawable_dir = os.path.join(base, "drawable")
    for name, (bg_res, orig_fg, glyph) in HOMEPAGE_ICONS.items():
        fg_src = orig_fg + ".xml"
        fg_path = os.path.join(drawable_dir, fg_src)
        if not os.path.isfile(fg_path):
            print(f"[shamrock-settings] WARN: missing icon foreground {fg_src}", file=sys.stderr)
            continue
        data = open(fg_path, encoding="utf-8").read()
        m = re.search(r'<com\.android\.settings\.widget\.TintDrawable[^>]*android:drawable="@drawable/([\w]+)"', data, re.S)
        if m:
            inner = os.path.join(drawable_dir, m.group(1) + ".xml")
            if os.path.isfile(inner):
                data = open(inner, encoding="utf-8").read()
        data = re.sub(r'\s+android:tint="[^"]*"', '', data)
        for token in ("?android:attr/colorPrimary", "#FFFFFFFF", "#ffffffff",
                      "@android:color/white", "#FFFFFF", "#ffffff"):
            data = data.replace(token, glyph)
        out_fg = os.path.join(drawable_dir, f"shamrock_fg_{name}.xml")
        if not os.path.isfile(out_fg) or open(out_fg, encoding="utf-8").read() != data:
            open(out_fg, "w", encoding="utf-8").write(data)
        homepage_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <com.android.settingslib.widget.AdaptiveIconShapeDrawable
            android:width="@dimen/dashboard_tile_image_size"
            android:height="@dimen/dashboard_tile_image_size"
            android:color="@color/{bg_res}" />
    </item>
    <item
        android:width="@dimen/dashboard_tile_foreground_image_size"
        android:height="@dimen/dashboard_tile_foreground_image_size"
        android:start="@dimen/dashboard_tile_foreground_image_inset"
        android:top="@dimen/dashboard_tile_foreground_image_inset"
        android:drawable="@drawable/shamrock_fg_{name}" />
</layer-list>
"""
        out_home = os.path.join(drawable_dir, f"ic_homepage_{name}.xml")
        if not os.path.isfile(out_home) or open(out_home, encoding="utf-8").read() != homepage_xml:
            open(out_home, "w", encoding="utf-8").write(homepage_xml)


def patch_adapter():
    full = os.path.join(ROOT, ADAPTER_JAVA)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {ADAPTER_JAVA}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    if "// Shamrock card grouping" in data:
        old_cond = """        if (p instanceof com.android.settingslib.widget.LayoutPreference) return false;
        if (p.getClass().getName().contains("AppHeaderPreference")) return false;
        return true;
"""
        new_cond = """        if (p instanceof com.android.settingslib.widget.LayoutPreference) return false;
        if (p.getClass().getName().contains("AppHeaderPreference")) return false;
        return true;
"""
        if old_cond in data:
            data = data.replace(old_cond, new_cond, 1)
            with open(full, "w", encoding="utf-8") as f:
                f.write(data)
            print("[shamrock-settings] updated card grouping for custom preference layouts", file=sys.stderr)
        return
    data = data.replace(
        "import android.view.View;\n",
        "import android.view.View;\nimport android.view.ViewGroup;\nimport androidx.preference.Preference;\nimport androidx.preference.PreferenceCategory;\n",
        1,
    )
    old_bind = """    @Override
    public void onBindViewHolder(PreferenceViewHolder holder, int position) {
        super.onBindViewHolder(holder, position);
        updateBackground(holder, position);
    }
"""
    new_bind = """    @Override
    public void onBindViewHolder(PreferenceViewHolder holder, int position) {
        super.onBindViewHolder(holder, position);
        updateBackground(holder, position);
        applyShamrockCard(holder, position);
    }

    // Shamrock card grouping: grouped rounded cards with 2dp inner gaps and 16dp section gaps.
    private boolean isShamrockCardItem(int position) {
        if (position < 0 || position >= getItemCount()) return false;
        Preference p = getItem(position);
        if (p == null || p instanceof PreferenceCategory) return false;
        if (p instanceof com.android.settingslib.widget.LayoutPreference) return false;
        if (p.getClass().getName().contains("AppHeaderPreference")) return false;
        return true;
    }

    private boolean isShamrockGroupEnd(int position) {
        Preference p = getItem(position);
        String key = p != null ? p.getKey() : null;
        return "top_level_connected_devices".equals(key)
                || "top_level_sound".equals(key)
                || "top_level_accounts".equals(key)
                || "top_level_accessibility".equals(key);
    }

    private void applyShamrockCard(PreferenceViewHolder holder, int position) {
        if (!isShamrockCardItem(position)) return;
        final View v = holder.itemView;
        final Context context = v.getContext();
        final boolean start = !isShamrockCardItem(position - 1)
                || isShamrockGroupEnd(position - 1);
        final boolean end = !isShamrockCardItem(position + 1)
                || isShamrockGroupEnd(position);
        final int bgRes;
        if (start && end) {
            bgRes = R.drawable.shamrock_card_single_bg;
        } else if (start) {
            bgRes = R.drawable.shamrock_card_top_bg;
        } else if (end) {
            bgRes = R.drawable.shamrock_card_bottom_bg;
        } else {
            bgRes = R.drawable.shamrock_card_middle_bg;
        }
        v.setBackgroundResource(bgRes);
        ViewGroup.LayoutParams rawLp = v.getLayoutParams();
        if (rawLp instanceof ViewGroup.MarginLayoutParams) {
            ViewGroup.MarginLayoutParams lp = (ViewGroup.MarginLayoutParams) rawLp;
            final float d = context.getResources().getDisplayMetrics().density;
            final int side = Math.round(16f * d);
            int top;
            if (start) {
                if (position == 0) {
                    top = Math.round(8f * d);
                } else if (position > 0 && getItem(position - 1) instanceof PreferenceCategory) {
                    top = Math.round(4f * d);
                } else {
                    top = Math.round(16f * d);
                }
            } else {
                top = Math.round(2f * d);
            }
            final int bottom = position == getItemCount() - 1 ? Math.round(24f * d) : 0;
            lp.setMargins(side, top, side, bottom);
            v.setLayoutParams(lp);
        }
    }
"""
    if old_bind not in data:
        print("[shamrock-settings] WARN: unexpected HighlightablePreferenceGroupAdapter source", file=sys.stderr)
        return
    data = data.replace(old_bind, new_bind, 1)
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print("[shamrock-settings] patched HighlightablePreferenceGroupAdapter for grouped cards", file=sys.stderr)


def patch_fragment_divider():
    path = "packages/apps/Settings/src/com/android/settings/SettingsPreferenceFragment.java"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    if "Shamrock: grouped cards" in data:
        return
    anchor = "    @Override\n    public void addPreferencesFromResource(@XmlRes int preferencesResId) {\n"
    addition = """    @Override
    public void onViewCreated(View view, Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        // Shamrock: grouped cards draw their own spacing; hide framework dividers.
        setDivider(null);
    }

"""
    if anchor not in data:
        print("[shamrock-settings] WARN: unexpected SettingsPreferenceFragment source", file=sys.stderr)
        return
    data = data.replace(anchor, addition + anchor, 1)
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print("[shamrock-settings] patched SettingsPreferenceFragment to hide list dividers", file=sys.stderr)


def apply_expressive_ui():
    base = os.path.join(ROOT, "packages/apps/Settings/res")
    if not os.path.isdir(base):
        print("[shamrock-settings] ERROR: Settings res directory missing", file=sys.stderr)
        return False
    install_files(base)
    patch_colors("packages/apps/Settings/res/values/colors.xml", {**LIGHT_COLORS, **ICON_BG_COLORS})
    patch_colors("packages/apps/Settings/res/values-night/colors.xml", {**DARK_COLORS, **ICON_BG_COLORS})
    patch_homepage_icons(base)

    patch_style_block(
        "packages/apps/Settings/res/values/styles.xml",
        "TextAppearance.CategoryTitle",
        """    <style name="TextAppearance.CategoryTitle"
           parent="@*android:style/TextAppearance.DeviceDefault.Body2">
        <item name="android:textAllCaps">false</item>
        <item name="android:textSize">14sp</item>
        <item name="android:fontFamily">sans-serif-medium</item>
        <item name="android:letterSpacing">0.01</item>
    </style>""",
        "Android 17 Settings category title style",
    )
    patch_style_block(
        "packages/apps/Settings/res/values/styles.xml",
        "SearchBarStyle",
        """    <style name="SearchBarStyle">
        <item name="android:layout_marginStart">16dp</item>
        <item name="android:layout_marginEnd">16dp</item>
        <item name="android:layout_marginTop">8dp</item>
        <item name="android:layout_marginBottom">8dp</item>
        <item name="cardCornerRadius">@dimen/search_bar_corner_radius</item>
        <item name="cardBackgroundColor">@color/shamrock_search_bar_background</item>
        <item name="strokeColor">@color/shamrock_search_bar_stroke</item>
        <item name="strokeWidth">1dp</item>
        <item name="enforceMaterialTheme">true</item>
        <item name="cardElevation">0dp</item>
        <item name="shapeAppearance">@null</item>
    </style>""",
        "Android 17 Settings search bar style",
    )
    patch_text(
        "packages/apps/Settings/res/values/styles_preference.xml",
        [
            ("<item name=\"preferenceCategoryTitleTextColor\">?android:attr/textColorSecondary</item>",
             "<item name=\"preferenceCategoryTitleTextColor\">@color/shamrock_category_title_color</item>"),
            ("<item name=\"preferenceCategoryTitleTextColor\">?android:attr/colorAccent</item>",
             "<item name=\"preferenceCategoryTitleTextColor\">@color/shamrock_category_title_color</item>"),
        ],
        "Settings category title color",
    )
    patch_text(
        "packages/apps/Settings/res/values/themes.xml",
        [
            ("""    <style name="Theme.Settings" parent="Theme.SettingsBase">
        <item name="preferenceTheme">@style/PreferenceTheme</item>""",
             """    <style name="Theme.Settings" parent="Theme.SettingsBase">
        <item name="android:windowBackground">@color/shamrock_settings_background</item>
        <item name="android:colorBackground">@color/shamrock_settings_background</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>"""),
            ("""        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:windowBackground">@android:color/white</item>""",
             """        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:windowBackground">@color/shamrock_settings_background</item>"""),
        ],
        "Settings theme background",
    )
    patch_text(
        "packages/apps/Settings/res/values-night/themes.xml",
        [
            ("""    <style name="Theme.Settings.Home" parent="Theme.Settings.HomeBase">
        <item name="colorPrimary">@*android:color/primary_device_default_settings</item>
        <item name="colorPrimaryDark">@*android:color/primary_dark_device_default_settings</item>
        <item name="android:colorBackground">?android:attr/colorPrimaryDark</item>
    </style>""",
             """    <style name="Theme.Settings.Home" parent="Theme.Settings.HomeBase">
        <item name="colorPrimary">@*android:color/primary_device_default_settings</item>
        <item name="colorPrimaryDark">@*android:color/primary_dark_device_default_settings</item>
        <item name="android:colorBackground">@color/shamrock_settings_background</item>
        <item name="android:windowBackground">@color/shamrock_settings_background</item>
    </style>"""),
            ("""    <style name="Theme.SubSettings" parent="Theme.SubSettings.Base"/>""",
             """    <style name="Theme.SubSettings" parent="Theme.SubSettings.Base">
        <item name="android:colorBackground">@color/shamrock_settings_background</item>
        <item name="android:windowBackground">@color/shamrock_settings_background</item>
    </style>"""),
        ],
        "Settings dark theme background",
    )
    patch_overlay_ui()
    patch_adapter()
    patch_fragment_divider()
    return True


def main():
    path = os.path.join(ROOT, SETTINGS_HOMEPAGE)
    if not os.path.isfile(path):
        print(f"[shamrock-settings] ERROR: missing {SETTINGS_HOMEPAGE}", file=sys.stderr)
        return 1
    with open(path, "r", encoding="utf-8") as f:
        data = f.read()
    if OLD_BLOCK in data:
        data = data.replace(OLD_BLOCK, NEW_BLOCK, 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        print("[shamrock-settings] patched SettingsHomepageActivity (removed suggestions)", file=sys.stderr)
    elif NEW_BLOCK in data:
        print("[shamrock-settings] SettingsHomepageActivity already patched", file=sys.stderr)
    else:
        print("[shamrock-settings] ERROR: unexpected SettingsHomepageActivity source",
              file=sys.stderr)
        return 1
    sound_path = os.path.join(ROOT, SOUND_SETTINGS_XML)
    if not os.path.isfile(sound_path):
        print(f"[shamrock-settings] ERROR: missing {SOUND_SETTINGS_XML}", file=sys.stderr)
        return 1
    with open(sound_path, "r", encoding="utf-8") as f:
        sound = f.read()
    if 'android:key="dolby_atmos"' not in sound:
        if SOUND_ANCHOR not in sound:
            print("[shamrock-settings] ERROR: unexpected sound_settings.xml source",
                  file=sys.stderr)
            return 1
        sound = sound.replace(SOUND_ANCHOR, DOLBY_PREF + SOUND_ANCHOR, 1)
        with open(sound_path, "w", encoding="utf-8") as f:
            f.write(sound)
        print("[shamrock-settings] added Dolby Atmos preference to Sound settings",
              file=sys.stderr)
    else:
        print("[shamrock-settings] Sound settings Dolby preference already present",
              file=sys.stderr)
    header_path = os.path.join(ROOT, APP_HEADER_CONTROLLER)
    if not os.path.isfile(header_path):
        print(f"[shamrock-settings] ERROR: missing {APP_HEADER_CONTROLLER}", file=sys.stderr)
        return 1
    with open(header_path, "r", encoding="utf-8") as f:
        header = f.read()
    if APP_HEADER_OLD in header:
        header = header.replace(APP_HEADER_OLD, APP_HEADER_NEW, 1)
        with open(header_path, "w", encoding="utf-8") as f:
            f.write(header)
        print("[shamrock-settings] enabled package name under app name in App info",
              file=sys.stderr)
    elif APP_HEADER_NEW in header:
        print("[shamrock-settings] App info package name already enabled", file=sys.stderr)
    else:
        print("[shamrock-settings] ERROR: unexpected AppHeaderViewPreferenceController source",
              file=sys.stderr)
        return 1
    if not apply_expressive_ui():
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

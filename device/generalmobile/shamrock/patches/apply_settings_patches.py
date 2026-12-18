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
SETTINGS_HOMEPAGE_ASSETS = os.path.join(ROOT, "device/generalmobile/shamrock/patches/settings_assets/homepage")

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
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="0dp"
    android:paddingBottom="0dp"
    android:clipToPadding="false"
    android:focusable="true">

    <ImageView
        android:id="@android:id/icon"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:layout_marginEnd="12dp"
        android:scaleType="fitCenter"
        android:importantForAccessibility="no" />

    <RelativeLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingTop="16dp"
        android:paddingBottom="16dp">

        <TextView
            android:id="@android:id/title"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />

        <TextView
            android:id="@android:id/summary"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_below="@android:id/title"
            android:layout_alignStart="@android:id/title"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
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



BASE_LAYOUT = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout
    android:id="@+id/content_parent"
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:fitsSystemWindows="true"
    android:background="@color/shamrock_settings_background"
    android:orientation="vertical">
    <FrameLayout
        android:id="@+id/shamrock_appbar"
        android:layout_width="match_parent"
        android:layout_height="56dp"
        android:background="@color/shamrock_settings_background">
        <Toolbar
            android:id="@+id/action_bar"
            style="?android:attr/actionBarStyle"
            android:layout_width="match_parent"
            android:layout_height="56dp"
            android:layout_gravity="top"
            android:background="@color/shamrock_settings_background"
            android:elevation="0dp"
            android:theme="?android:attr/actionBarTheme" />
        <TextView
            android:id="@+id/shamrock_toolbar_title"
            android:layout_width="wrap_content"
            android:layout_height="match_parent"
            android:layout_marginStart="84dp"
            android:gravity="center_vertical"
            android:singleLine="true"
            android:ellipsize="end"
            android:textSize="22sp"
            android:fontFamily="google-sans-medium"
            android:textColor="@color/shamrock_toolbar_title_color"
            android:elevation="100dp" />
    </FrameLayout>
    <FrameLayout
        android:id="@+id/content_frame"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:layout_weight="1"/>
</LinearLayout>
"""

VOLUME_LAYOUT = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="12dp"
    android:paddingBottom="4dp"
    android:clickable="false">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <TextView
            android:id="@android:id/title"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:singleLine="true"
            android:textSize="16sp"
            android:fontFamily="google-sans-text-medium"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />

        <LinearLayout
            android:id="@android:id/widget_frame"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:gravity="end|center_vertical"
            android:orientation="vertical" />
    </LinearLayout>

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <SeekBar
            android:id="@*android:id/seekbar"
            android:layout_width="0dp"
            android:layout_height="48dp"
            android:layout_weight="1"
            android:paddingStart="0dp"
            android:paddingEnd="0dp" />

        <LinearLayout
            android:id="@+id/icon_frame"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:gravity="center_vertical"
            android:orientation="horizontal"
            android:paddingStart="16dp">
            <com.android.internal.widget.PreferenceImageView
                android:id="@android:id/icon"
                android:layout_width="24dp"
                android:layout_height="24dp" />
        </LinearLayout>
    </LinearLayout>

    <TextView
        android:id="@+id/suppression_text"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:paddingStart="0dp"
        android:textSize="14sp"
        android:textColor="?android:attr/textColorSecondary"
        android:singleLine="true"
        android:ellipsize="end"
        android:visibility="gone" />
</LinearLayout>
"""

TOOLBAR_UP = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="40dp"
    android:height="40dp"
    android:viewportWidth="40"
    android:viewportHeight="40">
    <path
        android:fillColor="@color/shamrock_toolbar_circle_color"
        android:pathData="M20,0A20,20 0 1,0 20,40A20,20 0 1,0 20,0Z"/>
    <group
        android:translateX="8"
        android:translateY="8">
        <path
            android:fillColor="@color/shamrock_toolbar_title_color"
            android:pathData="M20,11H7.83l5.59,-5.59L12,4l-8,8 8,8 1.41,-1.41L7.83,13H20v-2z"/>
    </group>
</vector>
"""

TOOLBAR_TITLE_STYLES = """    <style name="ShamrockToolbarTitleExpanded"
           parent="@android:style/TextAppearance.Material.Widget.Toolbar.Title">
        <item name="android:textSize">26sp</item>
        <item name="android:textColor">@color/shamrock_toolbar_title_color</item>
        <item name="android:fontFamily">sans-serif-medium</item>
    </style>

    <style name="ShamrockToolbarTitleCollapsed"
           parent="@android:style/TextAppearance.Material.Widget.Toolbar.Title">
        <item name="android:textSize">20sp</item>
        <item name="android:textColor">@color/shamrock_toolbar_title_color</item>
        <item name="android:fontFamily">sans-serif-medium</item>
    </style>

"""
SETTINGS_ICON_VECTOR = '<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android"\n    xmlns:aapt="http://schemas.android.com/aapt"\n    android:width="108dp"\n    android:height="108dp"\n    android:viewportWidth="108"\n    android:viewportHeight="108">\n    <path android:pathData="M54,28c1.33,0,2.63.1,3.91.29,1.49.22,2.69,1.29,3.26,2.68l.99,2.4c.92,2.24,3.23,3.57,5.63,3.25l2.57-.35c1.49-.2,3.01.3,3.95,1.48,1.63,2.03,2.95,4.31,3.92,6.77.55,1.4.22,2.97-.7,4.16l-1.59,2.06c-1.48,1.91-1.48,4.59,0,6.5l1.59,2.06c.92,1.19,1.24,2.76.7,4.16-.96,2.46-2.29,4.74-3.92,6.77-.94,1.17-2.46,1.68-3.95,1.48l-2.57-.35c-2.4-.32-4.71,1.01-5.63,3.25l-.99,2.4c-.57,1.39-1.77,2.46-3.26,2.68-1.27.19-2.58.29-3.91.29s-2.63-.1-3.91-.29c-1.49-.22-2.69-1.29-3.26-2.68l-.99-2.4c-.92-2.24-3.23-3.57-5.63-3.25l-2.57.35c-1.49.2-3.01-.3-3.95-1.48-1.63-2.03-2.95-4.31-3.92-6.77-.55-1.4-.22-2.97.7-4.16l1.59-2.06c1.48-1.91,1.48-4.59,0-6.5l-1.59-2.06c-.92-1.19-1.24-2.76-.7-4.16.96-2.46,2.29-4.74,3.92-6.77.94-1.17,2.46-1.68,3.95-1.48l2.57.35c2.4.32,4.71-1.01,5.63-3.25l.99-2.4c.57-1.39,1.77-2.46,3.26-2.68,1.27-.19,2.58-.29,3.91-.29Z">\n        <aapt:attr name="android:fillColor">\n            <gradient\n                android:type="linear"\n                android:startX="54"\n                android:startY="-11.71"\n                android:endX="54"\n                android:endY="82.44">\n                <item android:color="#FF3A4BDF" android:offset="0.5" />\n                <item android:color="#FF7473FE" android:offset="1.0" />\n            </gradient>\n        </aapt:attr>\n    </path>\n    <path android:fillColor="#FF9DD2FF" android:fillAlpha="0.35" android:pathData="M 54 54 m -14.18, 0 a 14.18,14.18 0 1,1 28.36,0 a 14.18,14.18 0 1,1 -28.36,0" />\n    <path android:fillColor="#FF2C3796" android:pathData="M 54 54 m -7.09, 0 a 7.09,7.09 0 1,1 14.18,0 a 7.09,7.09 0 1,1 -14.18,0" />\n</vector>\n'
SETTINGS_ICON_ADAPTIVE = '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n    <background android:drawable="@color/icon_launcher_setting_color" />\n    <foreground android:drawable="@drawable/ic_settings_24dp" />\n</adaptive-icon>\n'

ICON_BG_COLORS = {
    "homepage_network_background": "#FF67D4FF",
    "homepage_connected_device_background": "#FF67D4FF",
    "homepage_app_and_notification_background": "#FFA1C9FF",
    "homepage_apps_background": "#FFA1C9FF",
    "homepage_battery_background": "#FF80DA88",
    "homepage_display_background": "#FFFFB683",
    "homepage_wallpaper_background": "#FFFFB683",
    "homepage_sound_background": "#FFFFAEE4",
    "homepage_notification_background": "#FFFFAEE4",
    "homepage_modes_background": "#FFFFAEE4",
    "homepage_generic_icon_background": "#FFFFAEE4",
    "homepage_storage_background": "#FFFCBD00",
    "homepage_security_background": "#FF60D5F3",
    "homepage_privacy_background": "#FF60D5F3",
    "homepage_location_background": "#FF60D5F3",
    "homepage_accounts_background": "#FF60D5F3",
    "homepage_accessibility_background": "#FFD9BAFD",
    "homepage_support_background": "#FFD9BAFD",
    "homepage_system_background": "#FFC7C7C7",
    "homepage_about_background": "#FFC7C7C7",
    "homepage_pixel_background": "#FF1A73E8",
}
# icon file -> (homepage bg color resource, original foreground drawable, dark glyph color)
HOMEPAGE_ICONS = {
    "network": ("homepage_network_background", "ic_settings_wireless_white", "#FF004D68"),
    "connected_device": ("homepage_connected_device_background", "ic_devices_other", "#FF004D68"),
    "apps": ("homepage_app_and_notification_background", "ic_apps", "#FF04409F"),
    "battery": ("homepage_battery_background", "ic_settings_battery_white", "#FF00522C"),
    "display": ("homepage_display_background", "ic_settings_display_white", "#FF753403"),
    "sound": ("homepage_sound_background", "ic_volume_up_24dp", "#FF8D0053"),
    "storage": ("homepage_storage_background", "ic_storage_white", "#FF6D3A01"),
    "privacy": ("homepage_privacy_background", "ic_settings_privacy", "#FF004E5D"),
    "location": ("homepage_location_background", "ic_settings_location", "#FF004E5D"),
    "security": ("homepage_security_background", "ic_settings_security_white", "#FF004E5D"),
    "accounts": ("homepage_accounts_background", "ic_settings_accounts", "#FF004E5D"),
    "accessibility": ("homepage_accessibility_background", "ic_settings_accessibility", "#FF5629A4"),
    "system_dashboard": ("homepage_system_background", "ic_settings_system_dashboard_white", "#FF474747"),
    "about": ("homepage_about_background", "ic_phone_info", "#FF474747"),
    "support": ("homepage_support_background", "ic_help", "#FF5629A4"),
    "night_display": ("homepage_generic_icon_background", "ic_settings_night_display_white", "#FF8D0053"),
    "notification": ("homepage_pixel_background", "ic_notifications_white", "#FFFFFFFF"),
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
    "shamrock_toolbar_title_color": "#FFE2E2E2",
    "shamrock_toolbar_circle_color": "#FF353535",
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
    "shamrock_toolbar_title_color": "#FF1F1F1F",
    "shamrock_toolbar_circle_color": "#FFE8E8E8",
    "icon_launcher_setting_color": "#FFE8F0FE",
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



def patch_toolbar_styles():
    path = "packages/apps/Settings/res/values/styles.xml"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    changed = False
    if "<style name=\"ShamrockToolbarTitleExpanded\"" not in data:
        data = data.replace("</resources>", TOOLBAR_TITLE_STYLES + "</resources>", 1)
        changed = True
    if changed:
        with open(full, "w", encoding="utf-8") as f:
            f.write(data)
        print("[shamrock-settings] installed Android 16 toolbar title styles", file=sys.stderr)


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
        "search_bar_text_size": "20sp",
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



def patch_settings_dimens():
    path = "packages/apps/Settings/res/values/dimens.xml"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    updates = {
        "dashboard_tile_image_size": "40dp",
        "dashboard_tile_foreground_image_size": "24dp",
        "dashboard_tile_foreground_image_inset": "8dp",
    }
    for name, value in updates.items():
        pat = re.compile(r'(<dimen\s+name="' + re.escape(name) + r'">)[^<]*(</dimen>)')
        if pat.search(data):
            data = pat.sub(lambda m: m.group(1) + value + m.group(2), data)
        else:
            data = data.replace("</resources>", f'    <dimen name="{name}">{value}</dimen>\n</resources>', 1)
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print("[shamrock-settings] updated Poco dashboard tile dimensions", file=sys.stderr)

def patch_overlay_ui():
    # Search bar text style (shared static overlay for Settings)
    patch_style_block(
        "vendor/aosp/overlay-pixel/common/packages/apps/Settings/res/values/styles.xml",
        "TextAppearance.SearchBar",
        """    <style name="TextAppearance.SearchBar" parent="@android:style/TextAppearance.Material.Widget.Toolbar.Subtitle">
        <item name="android:textSize">@dimen/search_bar_text_size</item>
        <item name="android:textColor">@color/shamrock_search_bar_text_color</item>
        <item name="android:layout_gravity">start|center_vertical</item>
        <item name="android:fontFamily">google-sans</item>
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
    p = os.path.join(drawable_dir, "ic_arrow_back.xml")
    if not os.path.isfile(p) or open(p, encoding="utf-8").read() != TOOLBAR_UP:
        open(p, "w", encoding="utf-8").write(TOOLBAR_UP)
    base_layout = os.path.join(base, "layout/settings_base_layout.xml")
    if not os.path.isfile(base_layout) or open(base_layout, encoding="utf-8").read() != BASE_LAYOUT:
        open(base_layout, "w", encoding="utf-8").write(BASE_LAYOUT)
        print("[shamrock-settings] installed Android 16 collapsible toolbar base layout", file=sys.stderr)
    volume_layout = os.path.join(base, "layout/preference_volume_slider.xml")
    if not os.path.isfile(volume_layout) or open(volume_layout, encoding="utf-8").read() != VOLUME_LAYOUT:
        open(volume_layout, "w", encoding="utf-8").write(VOLUME_LAYOUT)
        print("[shamrock-settings] installed Poco-style volume slider layout", file=sys.stderr)
    icon_adaptive = os.path.join(base, "drawable/ic_launcher_settings.xml")
    if not os.path.isfile(icon_adaptive) or open(icon_adaptive, encoding="utf-8").read() != SETTINGS_ICON_ADAPTIVE:
        open(icon_adaptive, "w", encoding="utf-8").write(SETTINGS_ICON_ADAPTIVE)
        print("[shamrock-settings] installed Android 17 Settings adaptive icon", file=sys.stderr)
    icon_vector = os.path.join(base, "drawable/ic_settings_24dp.xml")
    if not os.path.isfile(icon_vector) or open(icon_vector, encoding="utf-8").read() != SETTINGS_ICON_VECTOR:
        open(icon_vector, "w", encoding="utf-8").write(SETTINGS_ICON_VECTOR)
        print("[shamrock-settings] installed Android 17 Settings icon vector", file=sys.stderr)


def patch_homepage_icons(base):
    drawable_dir = os.path.join(base, "drawable")
    for name, (bg_res, orig_fg, glyph) in HOMEPAGE_ICONS.items():
        asset_path = os.path.join(SETTINGS_HOMEPAGE_ASSETS, name + ".xml")
        data = None
        if os.path.isfile(asset_path):
            data = open(asset_path, encoding="utf-8").read()
        else:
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
        changed = False
        old_cond = """        if (p instanceof com.android.settingslib.widget.LayoutPreference) return false;
        return p.getLayoutResource() == R.layout.preference_material;
"""
        new_cond = """        if (p instanceof com.android.settingslib.widget.LayoutPreference) return false;
        if (p.getClass().getName().contains("AppHeaderPreference")) return false;
        return true;
"""
        if old_cond in data:
            data = data.replace(old_cond, new_cond, 1)
            changed = True
        if "// Shamrock hide empty icon space" not in data:
            a = """        if (!isShamrockCardItem(position)) return;
        final View v = holder.itemView;
        final Context context = v.getContext();
"""
            b = """        if (!isShamrockCardItem(position)) return;
        final View v = holder.itemView;
        final Context context = v.getContext();
        // Shamrock hide empty icon space
        final View iconView = v.findViewById(android.R.id.icon);
        if (iconView instanceof android.widget.ImageView
                && ((android.widget.ImageView) iconView).getDrawable() == null) {
            iconView.setVisibility(View.GONE);
            final int frameId = context.getResources().getIdentifier(
                    "icon_frame", "id", context.getPackageName());
            if (frameId != 0) {
                final View frame = v.findViewById(frameId);
                if (frame != null && frame != iconView) frame.setVisibility(View.GONE);
            }
        }
"""
            if a in data:
                data = data.replace(a, b, 1)
                changed = True
        if "// Shamrock normalize row fonts" not in data:
            font_code = """        // Shamrock normalize row fonts
        final android.widget.TextView shamTitle = v.findViewById(android.R.id.title);
        if (shamTitle != null) {
            shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);
            shamTitle.setTypeface(android.graphics.Typeface.create(
                    "google-sans", android.graphics.Typeface.NORMAL));
            shamTitle.setTextColor(context.getColor(R.color.shamrock_card_title_color));
        }
        final android.widget.TextView shamSummary = v.findViewById(android.R.id.summary);
        if (shamSummary != null) {
            shamSummary.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f);
            shamSummary.setTypeface(android.graphics.Typeface.create(
                    "google-sans-text", android.graphics.Typeface.NORMAL));
            shamSummary.setTextColor(context.getColor(R.color.shamrock_card_summary_color));
        }
"""
            anchor = "        v.setBackgroundResource(bgRes);"
            if anchor in data:
                data = data.replace(anchor, font_code + anchor, 1)
                changed = True
        old_font_title = """            shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 18f);
            shamTitle.setTypeface(android.graphics.Typeface.create(
                    "sans-serif", android.graphics.Typeface.NORMAL));"""
        new_font_title = """            shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);
            shamTitle.setTypeface(android.graphics.Typeface.create(
                    "google-sans", android.graphics.Typeface.NORMAL));"""
        old_font_sum = """            shamSummary.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f);
            shamSummary.setTypeface(android.graphics.Typeface.create(
                    "sans-serif", android.graphics.Typeface.NORMAL));"""
        new_font_sum = """            shamSummary.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f);
            shamSummary.setTypeface(android.graphics.Typeface.create(
                    "google-sans-text", android.graphics.Typeface.NORMAL));"""
        if old_font_title in data:
            data = data.replace(old_font_title, new_font_title, 1)
            changed = True
        if old_font_sum in data:
            data = data.replace(old_font_sum, new_font_sum, 1)
            changed = True
        if "shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 20f);" in data:
            data = data.replace("shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 20f);",
                                "shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);", 1)
            changed = True
        if changed:
            with open(full, "w", encoding="utf-8") as f:
                f.write(data)
            print("[shamrock-settings] updated adapter card/icon handling", file=sys.stderr)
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
        // Shamrock hide empty icon space
        final View iconView = v.findViewById(android.R.id.icon);
        if (iconView instanceof android.widget.ImageView
                && ((android.widget.ImageView) iconView).getDrawable() == null) {
            iconView.setVisibility(View.GONE);
            final int frameId = context.getResources().getIdentifier(
                    "icon_frame", "id", context.getPackageName());
            if (frameId != 0) {
                final View frame = v.findViewById(frameId);
                if (frame != null && frame != iconView) frame.setVisibility(View.GONE);
            }
        }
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
        // Shamrock normalize row fonts
        final android.widget.TextView shamTitle = v.findViewById(android.R.id.title);
        if (shamTitle != null) {
            shamTitle.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);
            shamTitle.setTypeface(android.graphics.Typeface.create(
                    "google-sans", android.graphics.Typeface.NORMAL));
            shamTitle.setTextColor(context.getColor(R.color.shamrock_card_title_color));
        }
        final android.widget.TextView shamSummary = v.findViewById(android.R.id.summary);
        if (shamSummary != null) {
            shamSummary.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f);
            shamSummary.setTypeface(android.graphics.Typeface.create(
                    "google-sans-text", android.graphics.Typeface.NORMAL));
            shamSummary.setTextColor(context.getColor(R.color.shamrock_card_summary_color));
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



def patch_base_activity():
    path = "packages/apps/Settings/src/com/android/settings/core/SettingsBaseActivity.java"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    if "import android.app.ActionBar;" not in data:
        data = data.replace("import android.app.ActivityManager;\n",
                            "import android.app.ActionBar;\nimport android.app.ActivityManager;\n", 1)
    if "import androidx.recyclerview.widget.RecyclerView;" not in data:
        data = data.replace("import androidx.fragment.app.FragmentActivity;\n",
                            "import androidx.fragment.app.FragmentActivity;\nimport androidx.recyclerview.widget.RecyclerView;\n", 1)
    if "private android.widget.TextView mShamrockTitle;" not in data:
        data = data.replace("    private int mCategoriesUpdateTaskCount;\n",
                            "    private int mCategoriesUpdateTaskCount;\n    private android.widget.TextView mShamrockTitle;\n    private RecyclerView mShamrockRecyclerView;\n", 1)
    if "protected void onCreate(@Nullable Bundle savedInstanceState)" not in data:
        create = """    @Override
    protected void onCreate(@Nullable Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (isLockTaskModePinned() && !isSettingsRunOnTop() && !isLaunchableInTaskModePinned()) {
            Log.w(TAG, "Devices lock task mode pinned.");
            finish();
        }
        final long startTime = System.currentTimeMillis();
        getLifecycle().addObserver(new HideNonSystemOverlayMixin(this));

        final TypedArray theme = getTheme().obtainStyledAttributes(android.R.styleable.Theme);
        if (!theme.getBoolean(android.R.styleable.Theme_windowNoTitle, false)) {
            requestWindowFeature(Window.FEATURE_NO_TITLE);
        }
        // Apply SetupWizard light theme during setup flow. This is for SubSettings pages.
        if (WizardManagerHelper.isAnySetupWizard(getIntent()) && this instanceof SubSettings) {
            setTheme(R.style.LightTheme_SubSettings_SetupWizard);
        }
        super.setContentView(R.layout.settings_base_layout);

        final Toolbar toolbar = findViewById(R.id.action_bar);
        if (theme.getBoolean(android.R.styleable.Theme_windowNoTitle, false)) {
            toolbar.setVisibility(View.GONE);
            return;
        }
        setActionBar(toolbar);
        setupShamrockCollapsibleToolbar(toolbar);

        if (DEBUG_TIMING) {
            Log.d(TAG, "onCreate took " + (System.currentTimeMillis() - startTime)
                    + " ms");
        }
    }

"""
        anchor = "    // Shamrock compact Poco-style toolbar"
        idx = data.find(anchor)
        if idx == -1:
            idx = data.find("    @Override\n    public boolean onNavigateUp() {")
        if idx != -1:
            data = data[:idx] + create + data[idx:]
        else:
            print("[shamrock-settings] WARN: unable to restore SettingsBaseActivity.onCreate", file=sys.stderr)
    if "setupShamrockCollapsibleToolbar(toolbar);" not in data:
        data = data.replace("        setActionBar(toolbar);\n",
                            "        setActionBar(toolbar);\n        setupShamrockCollapsibleToolbar(toolbar);\n", 1)
    methods = """    // Shamrock compact Poco-style toolbar
    private void setupShamrockCollapsibleToolbar(final Toolbar toolbar) {
        mShamrockTitle = findViewById(R.id.shamrock_toolbar_title);
        final float d = getResources().getDisplayMetrics().density;
        toolbar.setPadding(Math.round(16f * d), 0, Math.round(16f * d), 0);
        final ViewGroup parent = findViewById(R.id.content_parent);
        if (parent != null) {
            parent.setClipChildren(true);
            parent.setClipToPadding(true);
        }
        final View appBar = findViewById(R.id.shamrock_appbar);
        if (appBar instanceof ViewGroup) {
            ((ViewGroup) appBar).setClipChildren(true);
            ((ViewGroup) appBar).setClipToPadding(true);
        }
        final ViewGroup contentFrame = findViewById(R.id.content_frame);
        if (contentFrame != null) {
            contentFrame.setClipChildren(true);
            contentFrame.setClipToPadding(true);
        }
        final ActionBar actionBar = getActionBar();
        if (actionBar != null) {
            actionBar.setDisplayShowTitleEnabled(false);
        }
        if (mShamrockTitle != null) {
            mShamrockTitle.setElevation(100f);
            mShamrockTitle.bringToFront();
            final CharSequence title = getTitle();
            if (!TextUtils.isEmpty(title)) {
                mShamrockTitle.setText(title);
            }
        }
    }

    @Override
    protected void onTitleChanged(CharSequence title, int color) {
        super.onTitleChanged(title, color);
        if (mShamrockTitle != null) {
            mShamrockTitle.setText(title);
        }
    }

    public void bindShamrockRecyclerView(final RecyclerView recyclerView) {
        mShamrockRecyclerView = recyclerView;
    }

"""
    pat = re.compile(r'    // Shamrock (?:compact Poco-style|collapsible) toolbar[^\n]*\n    private void setupShamrockCollapsibleToolbar\(.*?(?=    @Override\n    public boolean onNavigateUp\(\) \{)', re.S)
    if pat.search(data):
        data = pat.sub(lambda m: methods, data, count=1)
    else:
        idx = data.find("    @Override\n    public boolean onNavigateUp() {")
        if idx == -1:
            print("[shamrock-settings] WARN: unexpected SettingsBaseActivity source", file=sys.stderr)
            return
        data = data[:idx] + methods + data[idx:]
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print("[shamrock-settings] patched SettingsBaseActivity compact Poco toolbar", file=sys.stderr)


def patch_hide_subpage_menu():
    path = "packages/apps/Settings/src/com/android/settings/SettingsPreferenceFragment.java"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        return
    data = open(full, encoding="utf-8").read()
    old = """        SearchMenuController.init(this /* host */);
        HelpMenuController.init(this /* host */);"""
    new = """        // Shamrock: Poco expressive subpages have no search/help action icons"""
    if old in data:
        data = data.replace(old, new, 1)
        open(full, "w", encoding="utf-8").write(data)
        print("[shamrock-settings] hidden default subpage search/help icons", file=sys.stderr)

def patch_fragment_divider():
    path = "packages/apps/Settings/src/com/android/settings/SettingsPreferenceFragment.java"
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path}", file=sys.stderr)
        return
    with open(full, "r", encoding="utf-8") as f:
        data = f.read()
    if "import com.android.settings.core.SettingsBaseActivity;" not in data:
        data = data.replace(
            "import com.android.settings.core.InstrumentedPreferenceFragment;\n",
            "import com.android.settings.core.InstrumentedPreferenceFragment;\nimport com.android.settings.core.SettingsBaseActivity;\n", 1)
    old_method = """    @Override
    public void onViewCreated(View view, Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        // Shamrock: grouped cards draw their own spacing; hide framework dividers.
        setDivider(null);
    }
"""
    new_method = """    @Override
    public void onViewCreated(View view, Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        // Shamrock: grouped cards draw their own spacing; hide framework dividers.
        setDivider(null);
        if (getActivity() instanceof SettingsBaseActivity) {
            ((SettingsBaseActivity) getActivity()).bindShamrockRecyclerView(getListView());
        }
    }
"""
    if "Shamrock: grouped cards" in data:
        if old_method in data:
            data = data.replace(old_method, new_method, 1)
            with open(full, "w", encoding="utf-8") as f:
                f.write(data)
            print("[shamrock-settings] bound SettingsRecyclerView to collapsible toolbar", file=sys.stderr)
        return
    anchor = "    @Override\n    public void addPreferencesFromResource(@XmlRes int preferencesResId) {\n"
    addition = new_method + "\n"
    if anchor not in data:
        print("[shamrock-settings] WARN: unexpected SettingsPreferenceFragment source", file=sys.stderr)
        return
    data = data.replace(anchor, addition + anchor, 1)
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print("[shamrock-settings] patched SettingsPreferenceFragment to hide list dividers", file=sys.stderr)



ROUND2_FILES = {}

ROUND2_FILES["packages/apps/Settings/res/layout/search_bar.xml"] = """<?xml version="1.0" encoding="utf-8"?>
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
        android:contentInsetStart="0dp"
        android:contentInsetEnd="0dp"
        android:paddingStart="20dp"
        android:paddingEnd="20dp">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:layout_gravity="start|center_vertical"
            android:gravity="center_vertical"
            android:orientation="horizontal">
            <ImageView
                android:id="@+id/shamrock_search_icon_view"
                android:layout_width="24dp"
                android:layout_height="24dp"
                android:scaleType="centerInside"
                android:src="@drawable/shamrock_search_icon"
                android:importantForAccessibility="no" />
            <TextView
                android:id="@+id/search_action_bar_title"
                style="@style/TextAppearance.SearchBar"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginStart="16dp"
                android:includeFontPadding="false"
                android:text="@string/search_menu" />
        </LinearLayout>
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

ROUND2_FILES["packages/apps/Settings/res/layout/preference_material.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="0dp"
    android:paddingBottom="0dp"
    android:clipToPadding="false"
    android:focusable="true">

    <ImageView
        android:id="@android:id/icon"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:layout_marginEnd="12dp"
        android:scaleType="centerInside"
        android:importantForAccessibility="no" />

    <RelativeLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingTop="16dp"
        android:paddingBottom="16dp">

        <TextView
            android:id="@android:id/title"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />

        <TextView
            android:id="@android:id/summary"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_below="@android:id/title"
            android:layout_alignStart="@android:id/title"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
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

ROUND2_FILES["packages/apps/Settings/res/layout/preference_category_material.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="16dp"
    android:paddingStart="24dp"
    android:paddingEnd="16dp"
    android:background="?android:attr/selectableItemBackground"
    android:baselineAligned="false"
    android:gravity="center_vertical">
    <RelativeLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingTop="8dp"
        android:paddingBottom="8dp">
        <TextView
            android:id="@android:id/title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_gravity="start"
            android:textAlignment="viewStart"
            style="@style/PreferenceCategoryTitleTextStyle"/>
        <TextView
            android:id="@android:id/summary"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_below="@android:id/title"
            android:layout_alignStart="@android:id/title"
            android:layout_gravity="start"
            android:textAlignment="viewStart"
            android:ellipsize="end"
            android:singleLine="true"
            android:textColor="?android:attr/textColorSecondary"
            android:maxLines="10"
            style="@style/PreferenceSummaryTextStyle" />
    </RelativeLayout>
</LinearLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/layout/expand_button.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:background="?android:attr/selectableItemBackground"
    android:clipToPadding="false"
    android:baselineAligned="false">
    <RelativeLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingTop="16dp"
        android:paddingBottom="16dp">
        <TextView
            android:id="@android:id/title"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />
        <TextView
            android:id="@android:id/summary"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_below="@android:id/title"
            android:layout_alignStart="@android:id/title"
            android:singleLine="true"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color"
            android:ellipsize="end" />
    </RelativeLayout>
    <ImageView
        android:id="@android:id/icon"
        android:layout_width="24dp"
        android:layout_height="24dp"
        android:layout_marginStart="12dp"
        android:scaleType="centerInside"
        android:importantForAccessibility="no" />
</LinearLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/layout/preference_footer.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="?android:attr/listPreferredItemHeight"
    android:orientation="horizontal"
    android:gravity="top"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:clipToPadding="false">
    <ImageView
        android:id="@android:id/icon"
        android:layout_width="20dp"
        android:layout_height="20dp"
        android:layout_marginTop="18dp"
        android:layout_marginEnd="12dp"
        android:scaleType="centerInside"
        android:importantForAccessibility="no" />
    <com.android.settingslib.widget.LinkTextView
        android:id="@android:id/title"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingTop="16dp"
        android:paddingBottom="16dp"
        android:maxLines="10"
        android:textSize="14sp"
        android:fontFamily="google-sans-text"
        android:textColor="@color/shamrock_card_summary_color"
        android:ellipsize="marquee" />
</LinearLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/layout/app_entities_header.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="8dp"
    android:paddingBottom="8dp">
    <LinearLayout
        android:id="@+id/app_entities_header"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="@drawable/shamrock_card_single_bg"
        android:orientation="vertical"
        android:paddingTop="4dp"
        android:paddingBottom="4dp">
        <TextView
            android:id="@+id/header_title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:paddingStart="16dp"
            android:paddingEnd="16dp"
            android:paddingTop="16dp"
            android:paddingBottom="8dp"
            android:gravity="start"
            android:textAlignment="viewStart"
            android:textSize="14sp"
            android:fontFamily="google-sans-text-medium"
            android:textColor="@color/shamrock_category_title_color" />
        <LinearLayout
            android:id="@+id/app_views_container"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:gravity="start">
            <include android:id="@+id/app1_view" layout="@layout/app_view" />
            <include android:id="@+id/app2_view" layout="@layout/app_view" />
            <include android:id="@+id/app3_view" layout="@layout/app_view" />
        </LinearLayout>
        <Button
            android:id="@+id/header_details"
            style="@*android:style/Widget.DeviceDefault.Button.Borderless.Colored"
            android:layout_width="match_parent"
            android:layout_height="56dp"
            android:paddingStart="16dp"
            android:paddingEnd="16dp"
            android:gravity="start|center_vertical"
            android:textAllCaps="false"
            android:textSize="16sp"
            android:fontFamily="google-sans-text-medium" />
        <TextView
            android:id="@+id/empty_view"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:minHeight="72dp"
            android:paddingStart="16dp"
            android:paddingEnd="16dp"
            android:gravity="start|center_vertical"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color"
            android:visibility="gone" />
    </LinearLayout>
</FrameLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/layout/app_view.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:clickable="true"
    android:background="?android:attr/selectableItemBackground"
    android:baselineAligned="false">
    <ImageView
        android:id="@+id/app_icon"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:layout_marginEnd="16dp"
        android:scaleType="fitCenter" />
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical"
        android:paddingTop="12dp"
        android:paddingBottom="12dp">
        <TextView
            android:id="@+id/app_title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:ellipsize="end"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="@color/shamrock_card_title_color" />
        <TextView
            android:id="@+id/app_summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:ellipsize="end"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color" />
    </LinearLayout>
</LinearLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/layout/battery_header.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/battery_entity_header"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_gravity="center"
    android:orientation="vertical"
    android:gravity="center_horizontal"
    android:background="@android:color/transparent"
    android:paddingTop="24dp"
    android:paddingBottom="16dp">
    <LinearLayout
        android:id="@+id/battery_info_layout"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:gravity="center_horizontal">
        <FrameLayout
            android:layout_width="200dp"
            android:layout_height="80dp"
            android:layout_gravity="center_horizontal">
            <com.android.settings.fuelgauge.BatteryMeterView
                android:id="@+id/battery_header_icon"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:layout_gravity="center"
                android:scaleType="fitXY" />
            <TextView
                android:id="@+id/battery_percent"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_gravity="center"
                android:gravity="center"
                android:includeFontPadding="false"
                android:textSize="24sp"
                android:fontFamily="google-sans-medium"
                android:textColor="#FFFFFFFF"
                android:shadowColor="#99000000"
                android:shadowDy="1"
                android:shadowRadius="2" />
        </FrameLayout>
        <TextView
            android:id="@+id/summary1"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="8dp"
            android:gravity="center"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color" />
    </LinearLayout>
</LinearLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/layout/preference_widget_seekbar_settings.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="12dp"
    android:paddingBottom="4dp">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal">
        <TextView
            android:id="@android:id/title"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:singleLine="true"
            android:ellipsize="end"
            android:textSize="16sp"
            android:fontFamily="google-sans-text-medium"
            android:textColor="@color/shamrock_card_title_color" />
    </LinearLayout>
    <TextView
        android:id="@android:id/summary"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:maxLines="4"
        android:ellipsize="end"
        android:textSize="14sp"
        android:fontFamily="google-sans-text"
        android:textColor="@color/shamrock_card_summary_color" />
    <com.android.settings.widget.DefaultIndicatorSeekBar
        android:id="@*android:id/seekbar"
        android:layout_width="match_parent"
        android:layout_height="48dp"
        android:layout_marginTop="4dp"
        android:paddingStart="0dp"
        android:paddingEnd="0dp" />
</LinearLayout>
"""

ROUND2_FILES["packages/apps/Settings/res/xml/rom_info.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<PreferenceScreen
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:settings="http://schemas.android.com/apk/res-auto"
    android:key="rom_info_screen"
    android:title="@string/shamrock_rom_title">
    <Preference
        android:key="rom_version"
        android:title="@string/shamrock_rom_version_title"
        android:summary="@string/shamrock_rom_version_value"
        android:selectable="false"
        settings:enableCopying="true" />
    <Preference
        android:key="rom_device"
        android:title="@string/shamrock_rom_device_title"
        android:summary="@string/shamrock_rom_device_value"
        android:selectable="false"
        settings:enableCopying="true" />
    <Preference
        android:key="rom_developer"
        android:title="@string/shamrock_rom_developer_title"
        android:summary="@string/shamrock_rom_developer_value"
        android:selectable="false"
        settings:enableCopying="true" />
    <Preference
        android:key="rom_design"
        android:title="@string/shamrock_rom_design_title"
        android:summary="@string/shamrock_rom_design_value"
        android:selectable="false" />
    <Preference
        android:key="rom_source"
        android:title="@string/shamrock_rom_source_title"
        android:summary="@string/shamrock_rom_source_value"
        android:selectable="false"
        settings:enableCopying="true" />
    <Preference
        android:key="rom_build"
        android:title="@string/shamrock_rom_build_title"
        android:summary="@string/shamrock_rom_build_value"
        android:selectable="false"
        settings:enableCopying="true" />
    <Preference
        android:key="rom_kernel"
        android:title="@string/shamrock_rom_kernel_title"
        android:summary="@string/shamrock_rom_kernel_value"
        android:selectable="false"
        settings:enableCopying="true" />
    <Preference
        android:key="rom_note"
        android:title="@string/shamrock_rom_note"
        android:selectable="false" />
</PreferenceScreen>
"""

ROUND2_JAVA = """
    public static class RomInfoFragment extends DashboardFragment {

        private static final String ROM_TAG = "RomInfoFragment";

        @Override
        public void onCreatePreferences(Bundle savedInstanceState, String rootKey) {
            super.onCreatePreferences(savedInstanceState, rootKey);
            Preference version = findPreference("rom_version");
            if (version != null) {
                version.setSummary(getString(R.string.shamrock_rom_version_value)
                        + "  \\u2022  Android " + android.os.Build.VERSION.RELEASE);
            }
            Preference build = findPreference("rom_build");
            if (build != null) {
                build.setSummary(android.os.Build.DISPLAY);
            }
            Preference kernel = findPreference("rom_kernel");
            if (kernel != null) {
                kernel.setSummary(System.getProperty("os.version",
                        getString(R.string.shamrock_rom_kernel_value)));
            }
        }

        @Override
        protected int getPreferenceScreenResId() {
            return R.xml.rom_info;
        }

        @Override
        protected String getLogTag() {
            return ROM_TAG;
        }

        @Override
        public int getMetricsCategory() {
            return android.app.settings.SettingsEnums.DEVICEINFO;
        }
    }
"""

ROM_STRINGS_EN = {
    "shamrock_rom_title": "About PixelOS",
    "shamrock_rom_summary": "Version, developer and build information",
    "shamrock_rom_version_title": "PixelOS version",
    "shamrock_rom_version_value": "PixelOS 11",
    "shamrock_rom_device_title": "Device",
    "shamrock_rom_device_value": "GM 5 Plus (shamrock)",
    "shamrock_rom_developer_title": "Developer",
    "shamrock_rom_developer_value": "Adil AYTAN (@adilaytanofficial)",
    "shamrock_rom_design_title": "Interface",
    "shamrock_rom_design_value": "Android 17 / Poco X3 inspired design",
    "shamrock_rom_source_title": "Source code",
    "shamrock_rom_source_value": "github.com/adilaytanofficial/pixelos_shamrock",
    "shamrock_rom_build_title": "Build number",
    "shamrock_rom_build_value": "Unknown",
    "shamrock_rom_kernel_title": "Kernel",
    "shamrock_rom_kernel_value": "Unknown",
    "shamrock_rom_note": "Developed and maintained for GM 5 Plus (shamrock).",
}

ROM_STRINGS_TR = {
    "shamrock_rom_title": "PixelOS Hakkında",
    "shamrock_rom_summary": "Sürüm, geliştirici ve derleme bilgileri",
    "shamrock_rom_version_title": "PixelOS sürümü",
    "shamrock_rom_version_value": "PixelOS 11",
    "shamrock_rom_device_title": "Cihaz",
    "shamrock_rom_device_value": "GM 5 Plus (shamrock)",
    "shamrock_rom_developer_title": "Geliştirici",
    "shamrock_rom_developer_value": "Adil AYTAN (@adilaytanofficial)",
    "shamrock_rom_design_title": "Arayüz",
    "shamrock_rom_design_value": "Android 17 / Poco X3 ilhamlı tasarım",
    "shamrock_rom_source_title": "Kaynak kodu",
    "shamrock_rom_source_value": "github.com/adilaytanofficial/pixelos_shamrock",
    "shamrock_rom_build_title": "Derleme numarası",
    "shamrock_rom_build_value": "Bilinmiyor",
    "shamrock_rom_kernel_title": "Çekirdek",
    "shamrock_rom_kernel_value": "Bilinmiyor",
    "shamrock_rom_note": "GM 5 Plus (shamrock) için geliştirildi ve bakımı yapılmaktadır.",
}


def write_round2_file(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if not os.path.isfile(full) or open(full, encoding="utf-8").read() != content:
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[shamrock-settings] installed {path}", file=sys.stderr)


def replace_source(path, old, new, label, allow_missing=False):
    full = os.path.join(ROOT, path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {path} for {label}", file=sys.stderr)
        return False
    data = open(full, encoding="utf-8").read()
    if new and new in data:
        return False
    if old not in data:
        if not allow_missing:
            print(f"[shamrock-settings] WARN: pattern missing in {path} for {label}", file=sys.stderr)
        return False
    data = data.replace(old, new, 1)
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print(f"[shamrock-settings] updated {label}", file=sys.stderr)
    return True


def add_rom_strings(locale_path, strings):
    full = os.path.join(ROOT, locale_path)
    if not os.path.isfile(full):
        print(f"[shamrock-settings] WARN: missing {locale_path}", file=sys.stderr)
        return
    data = open(full, encoding="utf-8").read()
    additions = []
    for name, value in strings.items():
        if f'name="{name}"' not in data:
            additions.append(f'    <string name="{name}">{value}</string>\n')
    if additions:
        data = data.replace("</resources>", "".join(additions) + "</resources>", 1)
        with open(full, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"[shamrock-settings] added ROM about strings to {locale_path}", file=sys.stderr)


def apply_poco_round2():
    for path, content in ROUND2_FILES.items():
        write_round2_file(path, content)
    # Add nested RomInfoFragment to existing MyDeviceInfoFragment (no new source file needed).
    mydev_path = "packages/apps/Settings/src/com/android/settings/deviceinfo/aboutphone/MyDeviceInfoFragment.java"
    full_mydev = os.path.join(ROOT, mydev_path)
    if os.path.isfile(full_mydev):
        data = open(full_mydev, encoding="utf-8").read()
        if "import androidx.preference.Preference;" not in data:
            data = data.replace("import android.view.View;\n",
                    "import android.view.View;\n\nimport androidx.preference.Preference;\n", 1)
            open(full_mydev, "w", encoding="utf-8").write(data)
        if "class RomInfoFragment extends DashboardFragment" not in data:
            idx = data.rfind("}")
            if idx != -1:
                data = data[:idx] + ROUND2_JAVA + "\n" + data[idx:]
                open(full_mydev, "w", encoding="utf-8").write(data)
                print("[shamrock-settings] added nested RomInfoFragment", file=sys.stderr)
    add_rom_strings("packages/apps/Settings/res/values/strings.xml", ROM_STRINGS_EN)
    add_rom_strings("packages/apps/Settings/res/values-tr/strings.xml", ROM_STRINGS_TR)

    # Hide transparent placeholder icons in addition to null icons.
    full_adapter = os.path.join(ROOT, ADAPTER_JAVA)
    if os.path.isfile(full_adapter):
        ad = open(full_adapter, encoding="utf-8").read()
        old_icon_block = """        // Shamrock hide empty icon space
        final View iconView = v.findViewById(android.R.id.icon);
        if (iconView instanceof android.widget.ImageView
                && ((android.widget.ImageView) iconView).getDrawable() == null) {
            iconView.setVisibility(View.GONE);
            final int frameId = context.getResources().getIdentifier(
                    "icon_frame", "id", context.getPackageName());
            if (frameId != 0) {
                final View frame = v.findViewById(frameId);
                if (frame != null && frame != iconView) frame.setVisibility(View.GONE);
            }
        }
"""
        if "// Shamrock hide empty/transparent icon space" in ad and old_icon_block in ad:
            ad = ad.replace(old_icon_block, "", 1)
            open(full_adapter, "w", encoding="utf-8").write(ad)
            print("[shamrock-settings] cleaned duplicate adapter icon block", file=sys.stderr)
    replace_source(ADAPTER_JAVA,
        """        // Shamrock hide empty icon space
        final View iconView = v.findViewById(android.R.id.icon);
        if (iconView instanceof android.widget.ImageView
                && ((android.widget.ImageView) iconView).getDrawable() == null) {
            iconView.setVisibility(View.GONE);""",
        """        // Shamrock hide empty/transparent icon space
        final View iconView = v.findViewById(android.R.id.icon);
        boolean shamHideIcon = false;
        if (iconView instanceof android.widget.ImageView) {
            final android.graphics.drawable.Drawable shamIcon =
                    ((android.widget.ImageView) iconView).getDrawable();
            if (shamIcon == null
                    || shamIcon.getIntrinsicWidth() <= 1
                    || shamIcon.getIntrinsicHeight() <= 1
                    || shamIcon.getOpacity() == android.graphics.PixelFormat.TRANSPARENT
                    || shamIcon.getAlpha() == 0) {
                shamHideIcon = true;
            }
        }
        if (shamHideIcon) {
            iconView.setVisibility(View.GONE);""",
        "adapter hide transparent icons")

    # Accessibility Live Caption has no visible icon but keeps the icon column;
    # hide the empty icon slot so it left-aligns like other iconless rows.
    replace_source(ADAPTER_JAVA,
        """        if (shamHideIcon) {
            iconView.setVisibility(View.GONE);""",
        """        final Preference shamItem = getItem(position);
        final boolean shamForceHideIcon = shamItem != null
                && "live_caption".equals(shamItem.getKey());
        if (shamHideIcon || shamForceHideIcon) {
            iconView.setVisibility(View.GONE);""",
        "align live caption without icon space")

    # Developer options: getService(true) blocks forever when the optional
    # IDumpstateDevice HAL is absent, causing an ANR in DashboardFragment.
    verbose_ctrl = ("packages/apps/Settings/src/com/android/settings/development/"
                    "EnableVerboseVendorLoggingPreferenceController.java")
    replace_source(verbose_ctrl,
        """            service = android.hardware.dumpstate.V1_1.IDumpstateDevice
                    .getService(true /* retry */);""",
        """            service = android.hardware.dumpstate.V1_1.IDumpstateDevice
                    .getService(false /* retry */);""",
        "avoid blocking on missing dumpstate HAL 1.1")
    replace_source(verbose_ctrl,
        """                service = android.hardware.dumpstate.V1_0.IDumpstateDevice
                        .getService(true /* retry */);""",
        """                service = android.hardware.dumpstate.V1_0.IDumpstateDevice
                        .getService(false /* retry */);""",
        "avoid blocking on missing dumpstate HAL 1.0")

    # Avoid any HwBinder lookup for the missing IDumpstateDevice HAL: on this
    # device even getService(false) can stall and ANR Developer options.
    full_verbose = os.path.join(ROOT, verbose_ctrl)
    if os.path.isfile(full_verbose):
        vd = open(full_verbose, encoding="utf-8").read()
        vmarker = "// Shamrock: no IDumpstateDevice HAL"
        vstart = vd.find("    @VisibleForTesting\n    @Nullable IDumpstateDevice getDumpstateDeviceService()")
        if vstart != -1 and vmarker not in vd:
            vend = vd.find("\n    }\n", vstart)
            if vend != -1:
                vend += len("\n    }\n")
                vnew = """    @VisibleForTesting
    @Nullable IDumpstateDevice getDumpstateDeviceService() {
        // Shamrock: no IDumpstateDevice HAL; avoid blocking HwBinder lookup
        return null;
    }
"""
                vd = vd[:vstart] + vnew + vd[vend:]
                open(full_verbose, "w", encoding="utf-8").write(vd)
                print("[shamrock-settings] bypassed missing dumpstate HAL lookup", file=sys.stderr)

    # Center the battery header percentage inside the Poco battery body.
    battery_ctrl = ("packages/apps/Settings/src/com/android/settings/fuelgauge/"
                    "BatteryHeaderPreferenceController.java")
    replace_source(battery_ctrl,
        """        mSummary1 = mBatteryLayoutPref.findViewById(R.id.summary1);

        if (com.android.settings.Utils.isBatteryPresent(mContext)) {""",
        """        mSummary1 = mBatteryLayoutPref.findViewById(R.id.summary1);
        mBatteryMeterView.addOnLayoutChangeListener(
                (v, left, top, right, bottom, oldLeft, oldTop, oldRight, oldBottom) ->
                        updateBatteryPercentPosition());

        if (com.android.settings.Utils.isBatteryPresent(mContext)) {""",
        "battery percent layout listener")
    replace_source(battery_ctrl,
        """        mBatteryMeterView.setBatteryLevel(info.batteryLevel);
        mBatteryMeterView.setCharging(!info.discharging);
        mBatteryMeterView.setPowerSave(mPowerManager.isPowerSaveMode());
    }""",
        """        mBatteryMeterView.setBatteryLevel(info.batteryLevel);
        mBatteryMeterView.setCharging(!info.discharging);
        mBatteryMeterView.setPowerSave(mPowerManager.isPowerSaveMode());
        updateBatteryPercentPosition();
    }""",
        "battery percent update on battery info")
    replace_source(battery_ctrl,
        """        mBatteryPercentText.setText(formatBatteryPercentageText(batteryLevel));
    }""",
        """        mBatteryPercentText.setText(formatBatteryPercentageText(batteryLevel));
        updateBatteryPercentPosition();
    }""",
        "battery percent update on quick refresh")
    replace_source(battery_ctrl,
        """    private CharSequence formatBatteryPercentageText(int batteryLevel) {""",
        """    private void updateBatteryPercentPosition() {
        if (mBatteryMeterView == null || mBatteryPercentText == null) {
            return;
        }
        final int w = mBatteryMeterView.getWidth();
        final int h = mBatteryMeterView.getHeight();
        if (w <= 0 || h <= 0) {
            return;
        }
        final float bodyH = h * 33f / 35f;
        final float bodyW = bodyH * 61f / 33f;
        final float shift;
        if (mBatteryMeterView.getCharging() || mBatteryMeterView.getPowerSave()) {
            shift = w / 2f - bodyW / 2f - bodyH * 18f / 33f;
        } else {
            shift = w / 2f - bodyH * 7f / 33f - bodyW / 2f;
        }
        mBatteryPercentText.setTranslationX(shift);
    }

    private CharSequence formatBatteryPercentageText(int batteryLevel) {""",
        "battery percent body centering helper")

    # Battery tip / contextual card: keep the outer Shamrock card background
    # visible by making the nested MaterialCardView transparent.
    card_layout = "packages/apps/Settings/res/layout/card_preference_layout.xml"
    replace_source(card_layout,
        '''<FrameLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"''',
        '''<FrameLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"''',
        "card preference layout app namespace")
    replace_source(card_layout,
        """        android:layout_margin="8dp"
        style="@style/ContextualCardStyle">""",
        """        android:layout_margin="8dp"
        style="@style/ContextualCardStyle"
        app:cardBackgroundColor="@android:color/transparent"
        app:strokeWidth="0dp"
        app:strokeColor="@android:color/transparent">""",
        "transparent contextual card background")

    # --- Third-round Poco design revision ---
    # 1) Rebuild preference row layout: vertically center title when summary is empty.
    ROUND2_FILES["packages/apps/Settings/res/layout/preference_material.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="0dp"
    android:paddingBottom="0dp"
    android:clipToPadding="false"
    android:focusable="true">
    <ImageView
        android:id="@android:id/icon"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:layout_marginEnd="12dp"
        android:scaleType="centerInside"
        android:importantForAccessibility="no" />
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical"
        android:gravity="center_vertical"
        android:paddingTop="12dp"
        android:paddingBottom="12dp">
        <TextView
            android:id="@android:id/title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />
        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color"
            android:maxLines="4"
            android:ellipsize="end" />
    </LinearLayout>
    <LinearLayout
        android:id="@android:id/widget_frame"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:gravity="end|center_vertical"
        android:orientation="vertical"
        android:paddingStart="12dp" />
</LinearLayout>
"""
    # 2) Poco-style horizontal preference rows (app storage / data usage totals).
    ROUND2_FILES["packages/apps/Settings/res/layout/horizontal_preference.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:paddingStart="16dp"
    android:paddingEnd="16dp">
    <TextView
        android:id="@android:id/title"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:singleLine="true"
        android:ellipsize="end"
        android:textSize="17sp"
        android:fontFamily="google-sans"
        android:textColor="@color/shamrock_card_title_color" />
    <TextView
        android:id="@android:id/summary"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginStart="12dp"
        android:singleLine="true"
        android:ellipsize="end"
        android:textSize="14sp"
        android:fontFamily="google-sans-text"
        android:textColor="@color/shamrock_card_summary_color"
        android:gravity="end|center_vertical" />
</LinearLayout>
"""
    # 3) Progress category (Bluetooth available devices / Wi-Fi scan) left aligned.
    ROUND2_FILES["packages/apps/Settings/res/layout/preference_progress_category.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="16dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:paddingStart="24dp"
    android:paddingEnd="16dp"
    android:paddingTop="8dp"
    android:paddingBottom="8dp">
    <TextView
        android:id="@android:id/title"
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:layout_gravity="start|center_vertical"
        android:textAlignment="viewStart"
        style="@style/PreferenceCategoryTitleTextStyle" />
    <ProgressBar
        android:id="@+id/scanning_progress"
        style="?android:attr/progressBarStyleSmallTitle"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_gravity="center_vertical"
        android:layout_marginStart="16dp"
        android:minWidth="32dp" />
</LinearLayout>
"""
    ROUND2_FILES["packages/apps/Settings/res/xml/language_and_input.xml"] = None  # placeholder
    del ROUND2_FILES["packages/apps/Settings/res/xml/language_and_input.xml"]

    # 4) Adapter grouping: FooterPreference is a standalone rounded card, Space/Video are not card rows,
    #    no-icon preferences hide icon space, unlabeled categories get full 16dp section gaps.
    replace_source(ADAPTER_JAVA,
        """    private boolean isShamrockCardItem(int position) {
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
    }""",
        """    private boolean isShamrockCardItem(int position) {
        if (position < 0 || position >= getItemCount()) return false;
        Preference p = getItem(position);
        if (p == null || p instanceof PreferenceCategory) return false;
        if (p instanceof com.android.settingslib.widget.LayoutPreference) return false;
        final String cls = p.getClass().getName();
        if (cls.contains("AppHeaderPreference")) return false;
        if (cls.contains("SpacePreference")) return false;
        if (cls.contains("VideoPreference")) return false;
        return true;
    }

    private boolean isShamrockStandaloneCard(Preference p) {
        return p instanceof com.android.settingslib.widget.FooterPreference
                || (p != null && p.getClass().getSimpleName().contains("ExpandButton"));
    }

    private boolean isShamrockGroupEnd(int position) {
        Preference p = getItem(position);
        String key = p != null ? p.getKey() : null;
        return isShamrockStandaloneCard(p)
                || "tether_settings".equals(key)
                || "top_level_connected_devices".equals(key)
                || "top_level_sound".equals(key)
                || "top_level_accounts".equals(key)
                || "top_level_accessibility".equals(key);
    }""",
        "adapter grouping helper upgrade")
    replace_source(ADAPTER_JAVA,
        """        final Preference shamItem = getItem(position);
        final boolean shamForceHideIcon = shamItem != null
                && "live_caption".equals(shamItem.getKey());
        if (shamHideIcon || shamForceHideIcon) {""",
        """        final Preference shamItem = getItem(position);
        final boolean shamForceHideIcon = shamItem != null
                && (shamItem.getIcon() == null || "live_caption".equals(shamItem.getKey()));
        if (shamHideIcon || shamForceHideIcon) {""",
        "adapter hide all iconless row slots")
    replace_source(ADAPTER_JAVA,
        """        final boolean start = !isShamrockCardItem(position - 1)
                || isShamrockGroupEnd(position - 1);
        final boolean end = !isShamrockCardItem(position + 1)
                || isShamrockGroupEnd(position);""",
        """        final boolean shamStandalone = isShamrockStandaloneCard(shamItem);
        final Preference shamPrevPref = position > 0 ? getItem(position - 1) : null;
        final Preference shamNextPref = position + 1 < getItemCount()
                ? getItem(position + 1) : null;
        final boolean start = shamStandalone
                || !isShamrockCardItem(position - 1)
                || isShamrockGroupEnd(position - 1)
                || isShamrockStandaloneCard(shamPrevPref);
        final boolean end = shamStandalone
                || !isShamrockCardItem(position + 1)
                || isShamrockGroupEnd(position)
                || isShamrockStandaloneCard(shamNextPref);""",
        "adapter standalone footer cards")
    replace_source(ADAPTER_JAVA,
        """            if (start) {
                if (position == 0) {
                    top = Math.round(8f * d);
                } else if (position > 0 && getItem(position - 1) instanceof PreferenceCategory) {
                    top = Math.round(4f * d);
                } else {
                    top = Math.round(16f * d);
                }
            } else {""",
        """            if (start) {
                if (position == 0) {
                    top = Math.round(8f * d);
                } else if (position > 0 && getItem(position - 1) instanceof PreferenceCategory) {
                    final Preference prevCat = getItem(position - 1);
                    top = Math.round((TextUtils.isEmpty(prevCat.getTitle()) ? 16f : 4f) * d);
                } else {
                    top = Math.round(16f * d);
                }
            } else {""",
        "adapter section gap after unlabeled category")

    # 5) SwitchBar: rounded Poco card (blue when on, dark card when off) with margins via inset drawable.
    switchbar_java = "packages/apps/Settings/src/com/android/settings/widget/SwitchBar.java"
    replace_source(switchbar_java,
        """import android.graphics.drawable.Drawable;\n""",
        """import android.graphics.drawable.Drawable;\nimport android.graphics.drawable.GradientDrawable;\nimport android.graphics.drawable.InsetDrawable;\n""",
        "switchbar drawable imports")
    replace_source(switchbar_java,
        """        LayoutInflater.from(context).inflate(R.layout.switch_bar, this);
        // Set the whole SwitchBar focusable and clickable.""",
        """        LayoutInflater.from(context).inflate(R.layout.switch_bar, this);
        setOrientation(HORIZONTAL);
        setGravity(android.view.Gravity.CENTER_VERTICAL);
        setMinimumHeight(Math.round(88f * getResources().getDisplayMetrics().density));
        // Set the whole SwitchBar focusable and clickable.""",
        "switchbar Poco card minimum height and centering")
    replace_source(switchbar_java,
        """        setBackgroundColor(mBackgroundColor);
""",
        """        applyShamrockSwitchBarBackground(false);
""",
        "switchbar initial rounded background")
    replace_source(switchbar_java,
        """    public void setTextViewLabelAndBackground(boolean isChecked) {
        mLabel = isChecked ? mOnText : mOffText;
        setBackgroundColor(isChecked ? mBackgroundActivatedColor : mBackgroundColor);
        updateText();
    }""",
        """    public void setTextViewLabelAndBackground(boolean isChecked) {
        mLabel = isChecked ? mOnText : mOffText;
        applyShamrockSwitchBarBackground(isChecked);
        if (mTextView != null) {
            mTextView.setTextColor(isChecked ? 0xFF000000
                    : getContext().getColor(R.color.shamrock_card_title_color));
        }
        updateText();
    }

    private void applyShamrockSwitchBarBackground(boolean isChecked) {
        final float d = getResources().getDisplayMetrics().density;
        final int color = isChecked ? mBackgroundActivatedColor
                : getContext().getColor(R.color.shamrock_card_background);
        final GradientDrawable shape = new GradientDrawable();
        shape.setShape(GradientDrawable.RECTANGLE);
        shape.setCornerRadius(28f * d);
        shape.setColor(color);
        setBackground(new InsetDrawable(shape,
                Math.round(16f * d), Math.round(8f * d),
                Math.round(16f * d), Math.round(8f * d)));
    }""",
        "switchbar rounded card drawable")
    replace_source("packages/apps/Settings/res/values/dimens.xml",
        """<dimen name="switchbar_subsettings_margin_start">72dp</dimen>""",
        """<dimen name="switchbar_subsettings_margin_start">16dp</dimen>""",
        "switchbar text start margin inside card")
    replace_source("packages/apps/Settings/res/layout/settings_main_prefs.xml",
        """        android:id="@+id/switch_bar"
        android:layout_height="?android:attr/actionBarSize"
        android:layout_width="match_parent"
        android:theme="?attr/switchBarTheme"/>""",
        """        android:id="@+id/switch_bar"
        android:layout_height="wrap_content"
        android:layout_width="match_parent"
        android:minHeight="88dp"
        android:theme="?attr/switchBarTheme"/>""",
        "switchbar wrap height for Poco card")
    replace_source("packages/apps/Settings/res/values-night/colors.xml",
        """    <color name="switchbar_switch_track_tint">#82000000</color>
    <color name="switchbar_switch_thumb_tint">@android:color/black</color>""",
        """    <color name="switchbar_switch_track_tint">#66000000</color>
    <color name="switchbar_switch_thumb_tint">@android:color/white</color>""",
        "switchbar switch visible on card")

    # 6) Storage summary left alignment and smaller unit text.
    for storage_layout in (
            "packages/apps/Settings/res/layout/storage_summary_donut.xml",
            "packages/apps/Settings/res/layout-sw360dp/storage_summary_donut.xml",
            "packages/apps/Settings/res/layout-land/storage_summary_donut.xml"):
        replace_source(storage_layout,
            """        android:paddingStart="@dimen/preference_no_icon_padding_start\"""",
            """        android:paddingStart="16dp\"""",
            "storage summary left padding")
        replace_source(storage_layout,
            """            android:layout_marginStart="4dp"
            android:layout_marginEnd="4dp\"""",
            """            android:layout_marginStart="0dp"
            android:layout_marginEnd="0dp\"""",
            "storage summary text left alignment")
    replace_source("packages/apps/Settings/src/com/android/settings/deviceinfo/storage/StorageSummaryDonutPreferenceController.java",
        """        final Formatter.BytesResult result = Formatter.formatBytes(context.getResources(),
                usedBytes, 0);
        return TextUtils.expandTemplate(context.getText(R.string.storage_size_large_alternate),
                result.value, result.units);""",
        """        final Formatter.BytesResult result = Formatter.formatBytes(context.getResources(),
                usedBytes, 0);
        final android.text.SpannableString text =
                new android.text.SpannableString(result.value + " " + result.units);
        text.setSpan(new android.text.style.RelativeSizeSpan(0.55f),
                result.value.length(), text.length(),
                android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        return text;""",
        "storage summary smaller GB unit")

    # 7) Languages & input: move Pointer speed and TTS into Tools card.
    lang_xml = "packages/apps/Settings/res/xml/language_and_input.xml"
    replace_source(lang_xml,
        """        <Preference
            android:key="key_user_dictionary_settings"
            android:title="@string/user_dict_settings_title"
            android:fragment="com.android.settings.inputmethod.UserDictionaryList"
            settings:controller="com.android.settings.language.UserDictionaryPreferenceController" />
    </PreferenceCategory>

    <PreferenceCategory
        android:key="pointer_and_tts_category"
        android:layout="@layout/preference_category_no_label">

        <com.android.settings.PointerSpeedPreference
            android:key="pointer_speed"
            android:title="@string/pointer_speed"
            android:dialogTitle="@string/pointer_speed" />

        <Preference
            android:key="tts_settings_summary"
            android:title="@string/tts_settings_title"
            android:fragment="com.android.settings.tts.TextToSpeechSettings"
            settings:searchable="false"/>

        <com.android.settings.custom.preference.SecureSettingSwitchPreference
            android:key="feature_touch_hovering"
            android:title="@string/touchscreen_hovering_title"
            android:summary="@string/touchscreen_hovering_summary"
            android:defaultValue="false"
            settings:controller="com.android.settings.custom.touch.TouchHoveringSettingsPreferenceController" />

    </PreferenceCategory>""",
        """        <Preference
            android:key="key_user_dictionary_settings"
            android:title="@string/user_dict_settings_title"
            android:fragment="com.android.settings.inputmethod.UserDictionaryList"
            settings:controller="com.android.settings.language.UserDictionaryPreferenceController" />

        <com.android.settings.PointerSpeedPreference
            android:key="pointer_speed"
            android:title="@string/pointer_speed"
            android:dialogTitle="@string/pointer_speed" />

        <Preference
            android:key="tts_settings_summary"
            android:title="@string/tts_settings_title"
            android:fragment="com.android.settings.tts.TextToSpeechSettings"
            settings:searchable="false"/>

        <com.android.settings.custom.preference.SecureSettingSwitchPreference
            android:key="feature_touch_hovering"
            android:title="@string/touchscreen_hovering_title"
            android:summary="@string/touchscreen_hovering_summary"
            android:defaultValue="false"
            settings:controller="com.android.settings.custom.touch.TouchHoveringSettingsPreferenceController" />
    </PreferenceCategory>""",
        "move pointer and TTS into Tools card")
    replace_source("packages/apps/Settings/src/com/android/settings/language/LanguageAndInputSettings.java",
        """        controllers.add(new PreferenceCategoryController(context,
                KEY_POINTER_AND_TTS_CATEGORY).setChildren(
                Arrays.asList(pointerController, ttsPreferenceController)));
""",
        "",
        "remove pointer and TTS category controller")

    # 8) Remove PixelOS Hakkinda from About phone (keep top-level row) and give it a Pixel icon.
    about_xml = "packages/apps/Settings/res/xml/my_device_info.xml"
    replace_source(about_xml,
        """    <Preference
        android:key="rom_info"
        android:order="43"
        android:title="@string/shamrock_rom_title"
        android:summary="@string/shamrock_rom_summary">
        <intent
            android:action="android.intent.action.MAIN"
            android:targetPackage="com.android.settings"
            android:targetClass="com.android.settings.Settings$RomInfoActivity" />
    </Preference>

""",
        "",
        "remove PixelOS Hakkinda from About phone")
    replace_source("packages/apps/Settings/res/xml/top_level_settings.xml",
        """    <Preference
        android:key="top_level_rom_about"
        android:title="@string/shamrock_rom_title"
        android:summary="@string/shamrock_rom_summary"
        android:icon="@drawable/ic_homepage_about"
        android:order="25">""",
        """    <Preference
        android:key="top_level_rom_about"
        android:title="@string/shamrock_rom_title"
        android:summary="@string/shamrock_rom_summary"
        android:icon="@drawable/ic_homepage_notification"
        android:order="25">""",
        "PixelOS Hakkinda top-level Pixel icon")

    # Write updated third-round resource overrides (ROUND2_FILES was already consumed above).
    for path, content in ROUND2_FILES.items():
        if content is not None:
            write_round2_file(path, content)

    # Guard icon hiding for custom layouts without android:id/icon.
    replace_source(ADAPTER_JAVA,
        """        if (shamHideIcon || shamForceHideIcon) {
            iconView.setVisibility(View.GONE);""",
        """        if ((shamHideIcon || shamForceHideIcon) && iconView != null) {
            iconView.setVisibility(View.GONE);""",
        "adapter guard null icon view")
    # Hide empty summary view so title remains vertically centered.
    replace_source(ADAPTER_JAVA,
        """        if (shamSummary != null) {
            shamSummary.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f);""",
        """        if (shamSummary != null) {
            if (TextUtils.isEmpty(shamSummary.getText())) {
                shamSummary.setVisibility(View.GONE);
            } else {
                shamSummary.setVisibility(View.VISIBLE);
            }
            shamSummary.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 14f);""",
        "adapter hide empty summary for centered title")

    # Treat NBSP summary_placeholder as empty so title is centered.
    replace_source(ADAPTER_JAVA,
        """            if (TextUtils.isEmpty(shamSummary.getText())) {
                shamSummary.setVisibility(View.GONE);""",
        """            final CharSequence shamSummaryText = shamSummary.getText();
            if (shamSummaryText == null
                    || shamSummaryText.toString().replace('\u00A0', ' ').trim().isEmpty()) {
                shamSummary.setVisibility(View.GONE);""",
        "adapter treat NBSP summary as empty")
    # SwitchBar text needs 16dp inset card + 16dp internal padding.
    replace_source("packages/apps/Settings/res/values/dimens.xml",
        """<dimen name="switchbar_subsettings_margin_start">16dp</dimen>""",
        """<dimen name="switchbar_subsettings_margin_start">32dp</dimen>""",
        "switchbar text start margin aligned inside card")
    # ExpandButton rows (Advanced) are standalone rounded cards.
    replace_source(ADAPTER_JAVA,
        """    private boolean isShamrockStandaloneCard(Preference p) {
        return p instanceof com.android.settingslib.widget.FooterPreference;
    }""",
        """    private boolean isShamrockStandaloneCard(Preference p) {
        return p instanceof com.android.settingslib.widget.FooterPreference
                || (p != null && p.getClass().getSimpleName().contains("ExpandButton"));
    }""",
        "adapter standalone expand button cards")
    # Hide icon_frame wrapper even when id namespace differs.
    replace_source(ADAPTER_JAVA,
        """            if (frameId != 0) {
                final View frame = v.findViewById(frameId);
                if (frame != null && frame != iconView) frame.setVisibility(View.GONE);
            }""",
        """            if (frameId != 0) {
                final View frame = v.findViewById(frameId);
                if (frame != null && frame != iconView) frame.setVisibility(View.GONE);
            }
            final android.view.ViewParent iconParent = iconView.getParent();
            if (iconParent instanceof ViewGroup && iconParent != v) {
                ((View) iconParent).setVisibility(View.GONE);
            }""",
        "adapter hide icon wrapper")

    # SettingsLib resource colors used by the Poco two-target row layouts.
    replace_source("frameworks/base/packages/SettingsLib/res/values/colors.xml",
        """</resources>""",
        """    <color name="shamrock_card_title_color">#FFE2E2E2</color>
    <color name="shamrock_card_summary_color">#FFC6C6C6</color>
</resources>""",
        "SettingsLib Poco row colors")

    # SettingsLib two-target / restricted-switch rows: Poco card row layout.
    ROUND2_FILES["frameworks/base/packages/SettingsLib/res/layout/preference_two_target.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:background="@android:color/transparent"
    android:clipToPadding="false"
    android:paddingStart="16dp"
    android:paddingEnd="16dp">
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:gravity="start|center_vertical"
        android:orientation="horizontal">
        <LinearLayout
            android:id="@+id/icon_frame"
            android:layout_width="40dp"
            android:layout_height="40dp"
            android:layout_marginEnd="12dp"
            android:gravity="center"
            android:orientation="horizontal">
            <ImageView
                android:id="@android:id/icon"
                android:layout_width="40dp"
                android:layout_height="40dp"
                android:scaleType="centerInside" />
        </LinearLayout>
        <LinearLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:orientation="vertical"
            android:gravity="center_vertical"
            android:paddingTop="12dp"
            android:paddingBottom="12dp">
            <TextView
                android:id="@android:id/title"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:singleLine="true"
                android:textSize="17sp"
                android:fontFamily="google-sans"
                android:textColor="@color/shamrock_card_title_color"
                android:ellipsize="end" />
            <TextView
                android:id="@android:id/summary"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:textSize="14sp"
                android:fontFamily="google-sans-text"
                android:textColor="@color/shamrock_card_summary_color"
                android:maxLines="10"
                android:ellipsize="end" />
        </LinearLayout>
    </LinearLayout>
    <include layout="@layout/preference_two_target_divider" />
    <LinearLayout
        android:id="@android:id/widget_frame"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:gravity="end|center_vertical"
        android:orientation="vertical"
        android:paddingStart="12dp" />
</LinearLayout>
"""
    ROUND2_FILES["frameworks/base/packages/SettingsLib/res/layout/restricted_switch_preference.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:clipToPadding="false">
    <LinearLayout
        android:id="@+id/icon_frame"
        android:layout_width="40dp"
        android:layout_height="40dp"
        android:layout_marginEnd="12dp"
        android:gravity="center"
        android:orientation="horizontal">
        <ImageView
            android:id="@android:id/icon"
            android:layout_width="40dp"
            android:layout_height="40dp"
            android:scaleType="centerInside" />
    </LinearLayout>
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical"
        android:gravity="center_vertical"
        android:paddingTop="12dp"
        android:paddingBottom="12dp">
        <TextView
            android:id="@android:id/title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="@color/shamrock_card_title_color"
            android:ellipsize="end" />
        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color"
            android:maxLines="10"
            android:ellipsize="end" />
        <TextView
            android:id="@+id/additional_summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="@color/shamrock_card_summary_color"
            android:maxLines="10"
            android:visibility="gone" />
    </LinearLayout>
    <LinearLayout
        android:id="@android:id/widget_frame"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:gravity="end|center_vertical"
        android:orientation="vertical"
        android:paddingStart="12dp" />
</LinearLayout>
"""
    ROUND2_FILES["frameworks/base/packages/SettingsLib/res/layout/preference_checkable_two_target.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:background="@android:color/transparent"
    android:clipToPadding="false"
    android:paddingStart="16dp"
    android:paddingEnd="16dp">
    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:gravity="start|center_vertical"
        android:orientation="horizontal">
        <LinearLayout
            android:id="@+id/checkbox_container"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:gravity="start|center_vertical"
            android:orientation="horizontal"
            android:paddingEnd="12dp">
            <include layout="@layout/preference_widget_checkbox" />
        </LinearLayout>
        <LinearLayout
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:orientation="vertical"
            android:gravity="center_vertical"
            android:paddingTop="12dp"
            android:paddingBottom="12dp">
            <TextView
                android:id="@android:id/title"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:singleLine="true"
                android:textSize="17sp"
                android:fontFamily="google-sans"
                android:textColor="@color/shamrock_card_title_color"
                android:ellipsize="end" />
            <TextView
                android:id="@android:id/summary"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:textSize="14sp"
                android:fontFamily="google-sans-text"
                android:textColor="@color/shamrock_card_summary_color"
                android:maxLines="10"
                android:ellipsize="end" />
        </LinearLayout>
    </LinearLayout>
    <include layout="@layout/preference_two_target_divider" />
    <LinearLayout
        android:id="@android:id/widget_frame"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:gravity="end|center_vertical"
        android:orientation="vertical"
        android:paddingStart="12dp" />
</LinearLayout>
"""
    # Re-write ROUND2_FILES after our overrides (also done before anchor below).
    for path, content in ROUND2_FILES.items():
        if content is not None:
            write_round2_file(path, content)

    # Hide empty Bluetooth device settings slice card.
    replace_source("packages/apps/Settings/src/com/android/settings/bluetooth/BluetoothDeviceDetailsFragment.java",
        """        use(BlockingSlicePrefController.class).setSliceUri(sliceEnabled
                ? featureProvider.getBluetoothDeviceSettingsUri(mCachedDevice.getDevice())
                : null);""",
        """        // Shamrock: device returns an empty slice card; keep it hidden.
        use(BlockingSlicePrefController.class).setSliceUri(null);""",
        "hide empty Bluetooth device slice")
    # Ensure our SettingsLib layouts use standard ImageView and are rewritten.
    for path, content in ROUND2_FILES.items():
        if content is not None and "SettingsLib/res/layout" in path:
            write_round2_file(path, content)

    # Search toolbar has no android navigation icon anymore.
    replace_source("packages/apps/Settings/src/com/android/settings/search/SearchFeatureProvider.java",
        """        final View navView = toolbar.getNavigationView();
        navView.setClickable(false);
        navView.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
        navView.setBackground(null);""",
        """        final View navView = toolbar.getNavigationView();
        if (navView != null) {
            navView.setClickable(false);
            navView.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
            navView.setBackground(null);
        }""",
        "search toolbar optional navigation view")

    # All apps list (App info) help icon removed.
    replace_source("packages/apps/Settings/src/com/android/settings/applications/manageapplications/ManageApplications.java",
        """        HelpUtils.prepareHelpMenuItem(activity, menu, getHelpResource(), getClass().getName());""",
        """        // Shamrock: Poco app list has no help icon in the toolbar""",
        "remove app list help icon")

    # Entity headers must not repaint the toolbar black.
    replace_source("packages/apps/Settings/src/com/android/settings/widget/EntityHeaderController.java",
        """        actionBar.setBackgroundDrawable(
                new ColorDrawable(
                        Utils.getColorAttrDefaultColor(activity, android.R.attr.colorPrimaryDark)));""",
        """        actionBar.setBackgroundDrawable(
                new ColorDrawable(
                        activity.getColor(R.color.shamrock_settings_background)));""",
        "keep Poco toolbar background in entity headers")

    # Default Settings action bar background and scroll effects across all pages.
    base = "packages/apps/Settings/src/com/android/settings/core/SettingsBaseActivity.java"
    replace_source(base,
        """        final ViewGroup contentFrame = findViewById(R.id.content_frame);
        if (contentFrame != null) {
            contentFrame.setClipChildren(true);
            contentFrame.setClipToPadding(true);
        }
        final ActionBar actionBar = getActionBar();""",
        """        final ViewGroup contentFrame = findViewById(R.id.content_frame);
        if (contentFrame != null) {
            contentFrame.setClipChildren(true);
            contentFrame.setClipToPadding(true);
        }
        final int shamrockBg = getColor(R.color.shamrock_settings_background);
        toolbar.setBackgroundColor(shamrockBg);
        getWindow().setStatusBarColor(shamrockBg);
        final View shamrockRoot = findViewById(R.id.content_parent);
        if (shamrockRoot != null) {
            shamrockRoot.setBackgroundColor(shamrockBg);
        }
        disableShamrockScrollEffects(findViewById(R.id.content_parent));
        final ActionBar actionBar = getActionBar();""",
        "default Settings toolbar background")
    replace_source(base,
        """    public void bindShamrockRecyclerView(final RecyclerView recyclerView) {
        mShamrockRecyclerView = recyclerView;
    }""",
        """    public void bindShamrockRecyclerView(final RecyclerView recyclerView) {
        mShamrockRecyclerView = recyclerView;
        disableShamrockScrollEffects(recyclerView);
    }

    public static void disableShamrockScrollEffects(View view) {
        if (view == null) return;
        view.setOverScrollMode(View.OVER_SCROLL_NEVER);
        view.setVerticalScrollBarEnabled(false);
        view.setHorizontalScrollBarEnabled(false);
        if (view instanceof ViewGroup) {
            final ViewGroup group = (ViewGroup) view;
            for (int i = 0; i < group.getChildCount(); i++) {
                disableShamrockScrollEffects(group.getChildAt(i));
            }
        }
    }""",
        "disable scrollbars and overscroll effect")
    replace_source(base,
        """    protected void onResume() {
        super.onResume();
        final IntentFilter filter = new IntentFilter(Intent.ACTION_PACKAGE_ADDED);""",
        """    protected void onResume() {
        super.onResume();
        disableShamrockScrollEffects(findViewById(R.id.content_parent));
        final IntentFilter filter = new IntentFilter(Intent.ACTION_PACKAGE_ADDED);""",
        "disable scroll effects on resume")
    # Also apply after super.setContentView and injected content views.
    replace_source(base,
        """        super.setContentView(R.layout.settings_base_layout);

        final Toolbar toolbar = findViewById(R.id.action_bar);""",
        """        super.setContentView(R.layout.settings_base_layout);

        final Toolbar toolbar = findViewById(R.id.action_bar);""",
        "base layout hook", allow_missing=True)
    replace_source(base,
        """        LayoutInflater.from(this).inflate(layoutResID, parent);
    }

    @Override
    public void setContentView(View view) {
        ((ViewGroup) findViewById(R.id.content_frame)).addView(view);
    }

    @Override
    public void setContentView(View view, ViewGroup.LayoutParams params) {
        ((ViewGroup) findViewById(R.id.content_frame)).addView(view, params);
    }""",
        """        LayoutInflater.from(this).inflate(layoutResID, parent);
        disableShamrockScrollEffects(parent);
    }

    @Override
    public void setContentView(View view) {
        ((ViewGroup) findViewById(R.id.content_frame)).addView(view);
        disableShamrockScrollEffects(view);
    }

    @Override
    public void setContentView(View view, ViewGroup.LayoutParams params) {
        ((ViewGroup) findViewById(R.id.content_frame)).addView(view, params);
        disableShamrockScrollEffects(view);
    }""",
        "disable scroll effects on content view")

    # Subpages: disable scrollbars/overscroll and keep toolbar background.
    replace_source("packages/apps/Settings/src/com/android/settings/SettingsPreferenceFragment.java",
        """        if (getActivity() instanceof SettingsBaseActivity) {
            ((SettingsBaseActivity) getActivity()).bindShamrockRecyclerView(getListView());
        }""",
        """        SettingsBaseActivity.disableShamrockScrollEffects(view);
        if (getActivity() instanceof SettingsBaseActivity) {
            ((SettingsBaseActivity) getActivity()).bindShamrockRecyclerView(getListView());
        }""",
        "disable subpage scroll effects")

    homepage = "packages/apps/Settings/src/com/android/settings/homepage/SettingsHomepageActivity.java"
    replace_source(homepage,
        """import com.android.settings.core.HideNonSystemOverlayMixin;""",
        """import com.android.settings.core.HideNonSystemOverlayMixin;
import com.android.settings.core.SettingsBaseActivity;""",
        "homepage import SettingsBaseActivity")
    replace_source(homepage,
        """        ((FrameLayout) findViewById(R.id.main_content))
                .getLayoutTransition().enableTransitionType(LayoutTransition.CHANGING);
    }""",
        """        ((FrameLayout) findViewById(R.id.main_content))
                .getLayoutTransition().enableTransitionType(LayoutTransition.CHANGING);
        SettingsBaseActivity.disableShamrockScrollEffects(root);
    }

    @Override
    protected void onResume() {
        super.onResume();
        SettingsBaseActivity.disableShamrockScrollEffects(findViewById(android.R.id.content));
    }""",
        "disable homepage scroll effects")

    # EntityHeader style background override in Settings resources.
    styles_path = "packages/apps/Settings/res/values/styles.xml"
    full_styles = os.path.join(ROOT, styles_path)
    if os.path.isfile(full_styles):
        data = open(full_styles, encoding="utf-8").read()
        if '<style name="EntityHeader">' not in data:
            data = data.replace("</resources>",
                """    <style name="EntityHeader">
        <item name="android:background">@color/shamrock_settings_background</item>
        <item name="android:paddingTop">24dp</item>
        <item name="android:paddingBottom">16dp</item>
        <item name="android:paddingEnd">16dp</item>
    </style>
</resources>""", 1)
            open(full_styles, "w", encoding="utf-8").write(data)
            print("[shamrock-settings] overrode EntityHeader background", file=sys.stderr)

    # Connected devices: See all under Connection preferences, smaller icon via layout scale.
    connected_xml = "packages/apps/Settings/res/xml/connected_devices.xml"
    replace_source(connected_xml,
        """    <PreferenceCategory
        android:key="previously_connected_devices"
        android:title="@string/connected_device_previously_connected_title"
        settings:controller="com.android.settings.connecteddevice.PreviouslyConnectedDevicePreferenceController">

        <Preference
            android:key="previously_connected_devices_see_all"
            android:title="@string/previous_connected_see_all"
            android:icon="@drawable/ic_chevron_right_24dp"
            android:order="10"
            settings:searchable="false"
            android:fragment="com.android.settings.connecteddevice.PreviouslyConnectedDeviceDashboardFragment"/>
    </PreferenceCategory>

    <Preference
        android:key="connection_preferences"
        android:title="@string/connected_device_connections_title"
        android:summary="@string/summary_placeholder"
        android:fragment="com.android.settings.connecteddevice.AdvancedConnectedDeviceDashboardFragment"
        settings:allowDividerAbove="true"
        settings:controller="com.android.settings.connecteddevice.AdvancedConnectedDeviceController"/>""",
        """    <PreferenceCategory
        android:key="previously_connected_devices"
        android:title="@string/connected_device_previously_connected_title"
        settings:controller="com.android.settings.connecteddevice.PreviouslyConnectedDevicePreferenceController" />

    <Preference
        android:key="connection_preferences"
        android:title="@string/connected_device_connections_title"
        android:summary="@string/summary_placeholder"
        android:order="10"
        android:fragment="com.android.settings.connecteddevice.AdvancedConnectedDeviceDashboardFragment"
        settings:allowDividerAbove="true"
        settings:controller="com.android.settings.connecteddevice.AdvancedConnectedDeviceController"/>

    <Preference
        android:key="previously_connected_devices_see_all"
        android:title="@string/previous_connected_see_all"
        android:icon="@drawable/ic_chevron_right_24dp"
        android:order="11"
        settings:searchable="false"
        android:fragment="com.android.settings.connecteddevice.PreviouslyConnectedDeviceDashboardFragment"/>""",
        "move connected See all below Connection preferences")

    prev_ctrl = "packages/apps/Settings/src/com/android/settings/connecteddevice/PreviouslyConnectedDevicePreferenceController.java"
    replace_source(prev_ctrl,
        """        mPreferenceGroup = screen.findPreference(getPreferenceKey());
        mSeeAllPreference = mPreferenceGroup.findPreference(KEY_SEE_ALL);
        updatePreferenceVisibility();""",
        """        mPreferenceGroup = screen.findPreference(getPreferenceKey());
        mSeeAllPreference = screen.findPreference(KEY_SEE_ALL);
        if (mPreferenceGroup != null) {
            mPreferenceGroup.setVisible(mPreferenceGroup.getPreferenceCount() > 0);
        }
        updatePreferenceVisibility();""",
        "find connected See all from screen root")
    replace_source(prev_ctrl,
        """        mPreferenceGroup.removeAll();
        mPreferenceGroup.addPreference(mSeeAllPreference);
        final int size = getDeviceListSize();""",
        """        mPreferenceGroup.removeAll();
        final int size = getDeviceListSize();""",
        "do not re-add See all into device category")
    replace_source(prev_ctrl,
        """                mPreferenceGroup.addPreference(mDockDevicesList.get(i));
            }
        }
    }""",
        """                mPreferenceGroup.addPreference(mDockDevicesList.get(i));
            }
        }
        if (mPreferenceGroup != null) {
            mPreferenceGroup.setVisible(mPreferenceGroup.getPreferenceCount() > 0);
        }
    }""",
        "hide empty previously connected category")
    replace_source(prev_ctrl,
        """    void updatePreferenceVisibility() {
        if (mBluetoothAdapter != null && mBluetoothAdapter.isEnabled()) {""",
        """    void updatePreferenceVisibility() {
        if (mSeeAllPreference == null) {
            return;
        }
        if (mBluetoothAdapter != null && mBluetoothAdapter.isEnabled()) {""",
        "guard connected See all summary update")

    # Apps & notifications: move Conversations under Special app access.
    app_xml = "packages/apps/Settings/res/xml/app_and_notification.xml"
    replace_source(app_xml,
        """    <Preference
        android:key="conversations"
        android:title="@string/conversations_category_title"
        android:order="-550"
        settings:controller="com.android.settings.notification.ConversationListSummaryPreferenceController"
        android:fragment="com.android.settings.notification.app.ConversationListSettings"
    />

""",
        "", "remove old Conversations position")
    replace_source(app_xml,
        """    <Preference
        android:key="special_access"
        android:fragment="com.android.settings.applications.specialaccess.SpecialAccessSettings"
        android:title="@string/special_access"
        android:order="20"
        settings:controller="com.android.settings.applications.SpecialAppAccessPreferenceController"/>""",
        """    <Preference
        android:key="special_access"
        android:fragment="com.android.settings.applications.specialaccess.SpecialAccessSettings"
        android:title="@string/special_access"
        android:order="20"
        settings:controller="com.android.settings.applications.SpecialAppAccessPreferenceController"/>

    <Preference
        android:key="conversations"
        android:title="@string/conversations_category_title"
        android:order="21"
        settings:controller="com.android.settings.notification.ConversationListSummaryPreferenceController"
        android:fragment="com.android.settings.notification.app.ConversationListSettings" />""",
        "move Conversations under Special app access")

    # About phone: add PixelOS / ROM about entry and top-level row.
    about_xml = "packages/apps/Settings/res/xml/my_device_info.xml"
    replace_source(about_xml,
        """    <!--IP address -->
    <Preference
        android:key="wifi_ip_address\"""",
        """    <Preference
        android:key="rom_info"
        android:order="43"
        android:title="@string/shamrock_rom_title"
        android:summary="@string/shamrock_rom_summary">
        <intent
            android:action="android.intent.action.MAIN"
            android:targetPackage="com.android.settings"
            android:targetClass="com.android.settings.Settings$RomInfoActivity" />
    </Preference>

    <!--IP address -->
    <Preference
        android:key="wifi_ip_address\"""",
        "add ROM info to About phone")
    top_xml = "packages/apps/Settings/res/xml/top_level_settings.xml"
    replace_source(top_xml,
        """    <Preference
        android:key="top_level_about_device"
        android:title="@string/about_settings"
        android:summary="@string/summary_placeholder"
        android:icon="@drawable/ic_homepage_about"
        android:order="20"
        android:fragment="com.android.settings.deviceinfo.aboutphone.MyDeviceInfoFragment"
        settings:controller="com.android.settings.deviceinfo.aboutphone.TopLevelAboutDevicePreferenceController"/>""",
        """    <Preference
        android:key="top_level_about_device"
        android:title="@string/about_settings"
        android:summary="@string/summary_placeholder"
        android:icon="@drawable/ic_homepage_about"
        android:order="20"
        android:fragment="com.android.settings.deviceinfo.aboutphone.MyDeviceInfoFragment"
        settings:controller="com.android.settings.deviceinfo.aboutphone.TopLevelAboutDevicePreferenceController"/>

    <Preference
        android:key="top_level_rom_about"
        android:title="@string/shamrock_rom_title"
        android:summary="@string/shamrock_rom_summary"
        android:icon="@drawable/ic_homepage_about"
        android:order="25">
        <intent
            android:action="android.intent.action.MAIN"
            android:targetPackage="com.android.settings"
            android:targetClass="com.android.settings.Settings$RomInfoActivity" />
    </Preference>""",
        "add top-level ROM about row")

    # Activity class, manifest entry and fragment gateway registration.
    replace_source("packages/apps/Settings/src/com/android/settings/Settings.java",
        """    public static class MyDeviceInfoActivity extends SettingsActivity { /* empty */ }""",
        """    public static class MyDeviceInfoActivity extends SettingsActivity { /* empty */ }
    public static class RomInfoActivity extends SettingsActivity { /* empty */ }""",
        "Settings.RomInfoActivity")
    replace_source("packages/apps/Settings/AndroidManifest.xml",
        """        <activity
            android:name="SettingsLicenseActivity\"""",
        """        <activity
            android:name="Settings$RomInfoActivity"
            android:label="@string/shamrock_rom_title"
            android:icon="@drawable/ic_homepage_about">
            <meta-data
                android:name="com.android.settings.FRAGMENT_CLASS"
                android:value="com.android.settings.deviceinfo.aboutphone.MyDeviceInfoFragment$RomInfoFragment" />
            <meta-data
                android:name="com.android.settings.PRIMARY_PROFILE_CONTROLLED"
                android:value="true" />
        </activity>

        <activity
            android:name="SettingsLicenseActivity\"""",
        "manifest RomInfoActivity")
    gw = "packages/apps/Settings/src/com/android/settings/core/gateway/SettingsGateway.java"
    replace_source(gw,
        """import com.android.settings.deviceinfo.aboutphone.MyDeviceInfoFragment;""",
        """import com.android.settings.deviceinfo.aboutphone.MyDeviceInfoFragment;""",
        "SettingsGateway RomInfo import")
    replace_source(gw,
        """            MyDeviceInfoFragment.class.getName(),""",
        """            MyDeviceInfoFragment.class.getName(),
            MyDeviceInfoFragment.RomInfoFragment.class.getName(),""",
        "SettingsGateway RomInfo entry")

    # App notifications: show Advanced as a labeled category with its rows directly visible.
    replace_source("packages/apps/Settings/res/xml/app_notification_settings.xml",
        """    <PreferenceCategory
        android:key="app_advanced"
        android:order="1000"
        settings:initialExpandedChildrenCount="0">""",
        """    <PreferenceCategory
        android:key="app_advanced"
        android:title="@string/advanced_section_header"
        android:order="1000">""",
        "label app notifications advanced category")

    # VideoPreference: avoid synchronous MediaPlayer creation on main thread (Settings ANR);
    # keep static preview illustration for MP4 gesture/animation headers.
    video_pref = "packages/apps/Settings/src/com/android/settings/widget/VideoPreference.java"
    replace_source(video_pref,
        """            if (mAnimationController != null && mAnimationController.getDuration() > 0) {
                setVisible(true);
                setLayoutResource(R.layout.video_preference);
                mAnimationAvailable = true;
                updateAspectRatio();
            } else {
                setVisible(false);
            }""",
        """            if (mAnimationController != null && mAnimationController.getDuration() > 0) {
                setVisible(true);
                setLayoutResource(R.layout.video_preference);
                mAnimationAvailable = true;
                updateAspectRatio();
            } else if (mPreviewId != 0) {
                // Shamrock: show static preview instead of blocking UI with MediaPlayer
                setVisible(true);
                setLayoutResource(R.layout.video_preference);
                mAnimationAvailable = true;
                final android.graphics.drawable.Drawable preview =
                        mContext.getDrawable(mPreviewId);
                if (preview != null && preview.getIntrinsicHeight() > 0) {
                    mAspectRatio = preview.getIntrinsicWidth()
                            / (float) preview.getIntrinsicHeight();
                }
            } else {
                setVisible(false);
            }""",
        "VideoPreference static preview fallback")
    replace_source(video_pref,
        """        if (mAnimationController != null) {
            mAnimationController.attachView(mVideo, mPreviewImage, mPlayButton);
        }
    }""",
        """        if (mAnimationController != null) {
            mAnimationController.attachView(mVideo, mPreviewImage, mPlayButton);
        } else {
            mVideo.setVisibility(View.GONE);
            mPreviewImage.setVisibility(View.VISIBLE);
            mPlayButton.setVisibility(View.GONE);
        }
    }""",
        "VideoPreference show preview view")

    # Async MediaPlayer controller for VideoPreference animations.
    media_ctrl = "packages/apps/Settings/src/com/android/settings/widget/MediaAnimationController.java"
    media_full = os.path.join(ROOT, media_ctrl)
    media_src = '/*\n * Copyright (C) 2019 The Android Open Source Project\n *\n * Licensed under the Apache License, Version 2.0 (the "License");\n * you may not use this file except in compliance with the License.\n * You may obtain a copy of the License at\n *\n *      http://www.apache.org/licenses/LICENSE-2.0\n *\n * Unless required by applicable law or agreed to in writing, software\n * distributed under the License is distributed on an "AS IS" BASIS,\n * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.\n * See the License for the specific language governing permissions and\n * limitations under the License.\n */\n\npackage com.android.settings.widget;\n\nimport android.content.ContentResolver;\nimport android.content.Context;\nimport android.graphics.SurfaceTexture;\nimport android.media.MediaPlayer;\nimport android.net.Uri;\nimport android.os.Handler;\nimport android.os.HandlerThread;\nimport android.os.Looper;\nimport android.view.Surface;\nimport android.view.TextureView;\nimport android.view.View;\n\n/**\n * Async MediaPlayer animation controller: prepares MP4 off the main thread so\n * Settings never ANRs on slow media startup; shows the preview until ready.\n */\nclass MediaAnimationController implements VideoPreference.AnimationController {\n    private final Object mLock = new Object();\n    private final Context mContext;\n    private final int mVideoId;\n    private final HandlerThread mThread;\n    private final Handler mBgHandler;\n    private final Handler mMainHandler = new Handler(Looper.getMainLooper());\n    private MediaPlayer mMediaPlayer;\n    private boolean mReleased;\n    private boolean mPlaying;\n    private boolean mVideoReady;\n    private int mVideoWidth;\n    private int mVideoHeight;\n    private int mDuration;\n    private Surface mSurface;\n    private SurfaceTexture mPendingSurfaceTexture;\n    private TextureView mVideo;\n    private View mPreview;\n    private View mPlayButton;\n\n    MediaAnimationController(Context context, int videoId) {\n        Context app = context.getApplicationContext();\n        mContext = app != null ? app : context;\n        mVideoId = videoId;\n        mThread = new HandlerThread("MediaAnimationController");\n        mThread.start();\n        mBgHandler = new Handler(mThread.getLooper());\n        mBgHandler.post(this::prepareMedia);\n    }\n\n    private void prepareMedia() {\n        MediaPlayer mp = null;\n        try {\n            final Uri videoPath = new Uri.Builder()\n                    .scheme(ContentResolver.SCHEME_ANDROID_RESOURCE)\n                    .authority(mContext.getPackageName())\n                    .appendPath(String.valueOf(mVideoId))\n                    .build();\n            mp = new MediaPlayer();\n            mp.setDataSource(mContext, videoPath);\n            mp.setLooping(true);\n            mp.prepare();\n            boolean released;\n            synchronized (mLock) {\n                released = mReleased;\n                if (!released) {\n                    mMediaPlayer = mp;\n                    mVideoReady = true;\n                    mVideoWidth = mp.getVideoWidth();\n                    mVideoHeight = mp.getVideoHeight();\n                    mDuration = mp.getDuration();\n                }\n            }\n            if (released) {\n                try {\n                    mp.release();\n                } catch (Exception ignored) {\n                }\n                return;\n            }\n            applySurfaceAndStartLocked();\n        } catch (Exception e) {\n            if (mp != null) {\n                try {\n                    mp.release();\n                } catch (Exception ignored) {\n                }\n            }\n            synchronized (mLock) {\n                mVideoReady = false;\n            }\n        }\n    }\n\n    @Override\n    public int getVideoWidth() {\n        synchronized (mLock) {\n            return mVideoWidth;\n        }\n    }\n\n    @Override\n    public int getVideoHeight() {\n        synchronized (mLock) {\n            return mVideoHeight;\n        }\n    }\n\n    @Override\n    public void pause() {\n        if (mBgHandler != null) {\n            mBgHandler.post(this::pauseLocked);\n        }\n    }\n\n    @Override\n    public void start() {\n        if (mBgHandler != null) {\n            mBgHandler.post(this::startLocked);\n        }\n    }\n\n    @Override\n    public boolean isPlaying() {\n        synchronized (mLock) {\n            return mPlaying;\n        }\n    }\n\n    @Override\n    public int getDuration() {\n        synchronized (mLock) {\n            return mDuration;\n        }\n    }\n\n    private void startLocked() {\n        boolean started = false;\n        synchronized (mLock) {\n            if (!mReleased && mMediaPlayer != null && mVideoReady && mSurface != null) {\n                try {\n                    if (!mPlaying) {\n                        mMediaPlayer.start();\n                        mPlaying = true;\n                    }\n                    started = true;\n                } catch (Exception ignored) {\n                }\n            }\n        }\n        if (started) {\n            mMainHandler.post(this::onPlaybackStarted);\n        }\n    }\n\n    private void pauseLocked() {\n        boolean paused = false;\n        synchronized (mLock) {\n            if (!mReleased && mMediaPlayer != null && mPlaying) {\n                try {\n                    mMediaPlayer.pause();\n                    mPlaying = false;\n                    paused = true;\n                } catch (Exception ignored) {\n                }\n            }\n        }\n        if (paused) {\n            mMainHandler.post(this::onPlaybackPaused);\n        }\n    }\n\n    private void onPlaybackStarted() {\n        synchronized (mLock) {\n            if (mReleased) {\n                return;\n            }\n        }\n        if (mPreview != null) {\n            mPreview.setVisibility(View.GONE);\n        }\n        if (mPlayButton != null) {\n            mPlayButton.setVisibility(View.GONE);\n        }\n    }\n\n    private void onPlaybackPaused() {\n        synchronized (mLock) {\n            if (mReleased) {\n                return;\n            }\n        }\n        if (mPreview != null) {\n            mPreview.setVisibility(View.VISIBLE);\n        }\n        if (mPlayButton != null) {\n            mPlayButton.setVisibility(View.VISIBLE);\n        }\n    }\n\n    private void applySurfaceAndStartLocked() {\n        boolean started = false;\n        synchronized (mLock) {\n            if (mReleased || mMediaPlayer == null) {\n                return;\n            }\n            if (mPendingSurfaceTexture != null) {\n                if (mSurface != null) {\n                    try {\n                        mSurface.release();\n                    } catch (Exception ignored) {\n                    }\n                    mSurface = null;\n                }\n                mSurface = new Surface(mPendingSurfaceTexture);\n                mPendingSurfaceTexture = null;\n                try {\n                    mMediaPlayer.setSurface(mSurface);\n                } catch (Exception ignored) {\n                }\n            }\n            if (mSurface != null && mVideoReady) {\n                try {\n                    mMediaPlayer.start();\n                    mPlaying = true;\n                    started = true;\n                } catch (Exception ignored) {\n                }\n            }\n        }\n        if (started) {\n            mMainHandler.post(this::onPlaybackStarted);\n        }\n    }\n\n    @Override\n    public void attachView(TextureView video, View preview, View playButton) {\n        mVideo = video;\n        mPreview = preview;\n        mPlayButton = playButton;\n        if (preview != null) {\n            preview.setVisibility(View.VISIBLE);\n            preview.setOnClickListener(v -> togglePlayback());\n        }\n        if (playButton != null) {\n            playButton.setVisibility(View.GONE);\n            playButton.setOnClickListener(v -> togglePlayback());\n        }\n        if (video != null) {\n            video.setVisibility(View.VISIBLE);\n            video.setSurfaceTextureListener(new TextureView.SurfaceTextureListener() {\n                @Override\n                public void onSurfaceTextureAvailable(SurfaceTexture st, int w, int h) {\n                    provideSurface(st);\n                }\n\n                @Override\n                public void onSurfaceTextureSizeChanged(SurfaceTexture st, int w, int h) {\n                }\n\n                @Override\n                public boolean onSurfaceTextureDestroyed(SurfaceTexture st) {\n                    synchronized (mLock) {\n                        mPendingSurfaceTexture = null;\n                        if (mSurface != null) {\n                            try {\n                                mSurface.release();\n                            } catch (Exception ignored) {\n                            }\n                            mSurface = null;\n                        }\n                    }\n                    if (preview != null) {\n                        preview.setVisibility(View.VISIBLE);\n                    }\n                    return true;\n                }\n\n                @Override\n                public void onSurfaceTextureUpdated(SurfaceTexture st) {\n                }\n            });\n            if (video.isAvailable() && video.getSurfaceTexture() != null) {\n                provideSurface(video.getSurfaceTexture());\n            }\n            video.setOnClickListener(v -> togglePlayback());\n        }\n    }\n\n    private void provideSurface(SurfaceTexture st) {\n        synchronized (mLock) {\n            mPendingSurfaceTexture = st;\n        }\n        if (mBgHandler != null) {\n            mBgHandler.post(this::applySurfaceAndStartLocked);\n        }\n    }\n\n    private void togglePlayback() {\n        if (mBgHandler == null) {\n            return;\n        }\n        mBgHandler.post(() -> {\n            final boolean playing;\n            synchronized (mLock) {\n                playing = mPlaying;\n            }\n            if (playing) {\n                pauseLocked();\n            } else {\n                startLocked();\n            }\n        });\n    }\n\n    @Override\n    public void release() {\n        synchronized (mLock) {\n            mReleased = true;\n        }\n        if (mBgHandler == null) {\n            return;\n        }\n        mBgHandler.post(() -> {\n            MediaPlayer mp;\n            Surface surface;\n            synchronized (mLock) {\n                mp = mMediaPlayer;\n                mMediaPlayer = null;\n                mPlaying = false;\n                mVideoReady = false;\n                surface = mSurface;\n                mSurface = null;\n                mPendingSurfaceTexture = null;\n            }\n            if (mp != null) {\n                try {\n                    mp.stop();\n                } catch (Exception ignored) {\n                }\n                try {\n                    mp.reset();\n                } catch (Exception ignored) {\n                }\n                try {\n                    mp.release();\n                } catch (Exception ignored) {\n                }\n            }\n            if (surface != null) {\n                try {\n                    surface.release();\n                } catch (Exception ignored) {\n                }\n            }\n            mThread.quitSafely();\n        });\n    }\n}\n'
    if not os.path.isfile(media_full) or open(media_full, encoding="utf-8").read() != media_src:
        open(media_full, "w", encoding="utf-8").write(media_src)
        print("[shamrock-settings] installed async MediaAnimationController", file=sys.stderr)
    replace_source(video_pref,
        """        if (mAnimationId != 0) {
            // Shamrock: avoid synchronous MediaPlayer binder call that ANRs Settings;
            // fall back to the static preview drawable.
            return;
        }""",
        """        if (mAnimationId != 0) {
            mAnimationController = new MediaAnimationController(mContext, mAnimationId);
            if (mVideo != null) {
                mAnimationController.attachView(mVideo, mPreviewImage, mPlayButton);
            }
        }""",
        "VideoPreference async animation controller")

    # Normalize PixelOS Hakkinda entries after legacy add blocks (idempotent).
    top_path = os.path.join(ROOT, top_xml)
    if os.path.isfile(top_path):
        td = open(top_path, encoding="utf-8").read()
        orig_td = td
        td = re.sub(r'\n    <Preference\n        android:key="top_level_rom_about".*?</Preference>', '', td, flags=re.S)
        anchor_match = re.search(
                r'(    <Preference\n        android:key="top_level_about_device".*?/>\n)',
                td, re.S)
        if anchor_match:
            pixel_row = "\n" + "\n".join([
                '    <Preference',
                '        android:key="top_level_rom_about"',
                '        android:title="@string/shamrock_rom_title"',
                '        android:summary="@string/shamrock_rom_summary"',
                '        android:icon="@drawable/ic_homepage_notification"',
                '        android:order="25">',
                '        <intent',
                '            android:action="android.intent.action.MAIN"',
                '            android:targetPackage="com.android.settings"',
                '            android:targetClass="com.android.settings.Settings$RomInfoActivity" />',
                '    </Preference>',
                '',
            ])
            td = td[:anchor_match.end(1)] + pixel_row + td[anchor_match.end(1):]
        if td != orig_td:
            open(top_path, "w", encoding="utf-8").write(td)
            print("[shamrock-settings] normalized top-level PixelOS Hakkinda row", file=sys.stderr)
    about_path = os.path.join(ROOT, about_xml)
    if os.path.isfile(about_path):
        ad = open(about_path, encoding="utf-8").read()
        ad2 = re.sub(r'\n    <Preference\n        android:key="rom_info".*?</Preference>\n', '\n', ad, flags=re.S)
        if ad2 != ad:
            open(about_path, "w", encoding="utf-8").write(ad2)
            print("[shamrock-settings] removed PixelOS Hakkinda from About phone", file=sys.stderr)

def install_video_previews():
    base = os.path.join(ROOT, "device/generalmobile/shamrock/patches/settings_assets/previews")
    dst = os.path.join(ROOT, "packages/apps/Settings/res/drawable-nodpi")
    if not os.path.isdir(base) or not os.path.isdir(dst):
        return
    for name in os.listdir(base):
        if not name.endswith(".png"):
            continue
        src = os.path.join(base, name)
        target = os.path.join(dst, name[:-4])
        data = open(src, "rb").read()
        if not os.path.isfile(target) or open(target, "rb").read() != data:
            open(target, "wb").write(data)
            print(f"[shamrock-settings] installed static preview {name[:-4]}", file=sys.stderr)


def apply_expressive_ui():
    install_video_previews()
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
        <item name="android:statusBarColor">@color/shamrock_settings_background</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>"""),
            ("""    <style name="Theme.Settings" parent="Theme.SettingsBase">
        <item name="android:windowBackground">@color/shamrock_settings_background</item>
        <item name="android:colorBackground">@color/shamrock_settings_background</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>""",
             """    <style name="Theme.Settings" parent="Theme.SettingsBase">
        <item name="android:windowBackground">@color/shamrock_settings_background</item>
        <item name="android:colorBackground">@color/shamrock_settings_background</item>
        <item name="android:statusBarColor">@color/shamrock_settings_background</item>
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
    patch_settings_dimens()
    patch_adapter()
    patch_toolbar_styles()
    patch_base_activity()
    patch_fragment_divider()
    patch_hide_subpage_menu()
    patch_text(
        "packages/apps/Settings/res/values/themes.xml",
        [('<item name="android:homeAsUpIndicator">@drawable/shamrock_toolbar_up</item>',
          '<item name="android:homeAsUpIndicator">@drawable/ic_arrow_back</item>')],
        "Android 16 circular toolbar back button",
    )
    patch_text(
        "packages/apps/Settings/src/com/android/settings/SettingsActivity.java",
        [("            actionBar.setDisplayShowTitleEnabled(true);",
          "            actionBar.setDisplayShowTitleEnabled(false); // Shamrock: large title in collapsible toolbar")],
        "SettingsActivity native actionbar title",
    )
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
    apply_poco_round2()
    return 0


if __name__ == "__main__":
    sys.exit(main())

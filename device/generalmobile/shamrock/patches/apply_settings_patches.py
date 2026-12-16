#!/usr/bin/env python3
"""Apply device-specific Settings patches to the local source tree.

The repository is restricted to device/, vendor/ and kernel/, so this patch
lives in device/ and is applied automatically from device.mk before Settings
is compiled.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))

SETTINGS_HOMEPAGE = "packages/apps/Settings/src/com/android/settings/homepage/SettingsHomepageActivity.java"
SOUND_SETTINGS_XML = "packages/apps/Settings/res/xml/sound_settings.xml"
APP_HEADER_CONTROLLER = "packages/apps/Settings/src/com/android/settings/applications/appinfo/AppHeaderViewPreferenceController.java"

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
    android:layout_marginStart="12dp"
    android:layout_marginEnd="12dp"
    android:layout_marginTop="4dp"
    android:layout_marginBottom="4dp"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:background="@drawable/shamrock_pref_card_bg"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:clipToPadding="false"
    android:focusable="true">

    <include layout="@layout/image_frame" />

    <RelativeLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:paddingTop="14dp"
        android:paddingBottom="14dp">

        <TextView
            android:id="@android:id/title"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:textAppearance="?android:attr/textAppearanceListItem"
            android:ellipsize="end" />

        <TextView
            android:id="@android:id/summary"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_below="@android:id/title"
            android:layout_alignStart="@android:id/title"
            android:textAppearance="?android:attr/textAppearanceListItemSecondary"
            android:textColor="?android:attr/textColorSecondary"
            android:maxLines="10"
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

CARD_BG = """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android"
    android:color="#33FFFFFF">
    <item>
        <shape android:shape="rectangle">
            <solid android:color="?android:attr/colorBackgroundFloating" />
            <corners android:radius="24dp" />
            <stroke android:width="1dp" android:color="#22FFFFFF" />
        </shape>
    </item>
</ripple>
"""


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


def apply_expressive_ui():
    base = os.path.join(ROOT, "packages/apps/Settings/res")
    if not os.path.isdir(base):
        print("[shamrock-settings] ERROR: Settings res directory missing", file=sys.stderr)
        return False
    layout = os.path.join(base, "layout/preference_material.xml")
    drawable = os.path.join(base, "drawable/shamrock_pref_card_bg.xml")
    os.makedirs(os.path.dirname(drawable), exist_ok=True)
    if not os.path.isfile(layout) or open(layout, encoding="utf-8").read() != PREF_LAYOUT:
        open(layout, "w", encoding="utf-8").write(PREF_LAYOUT)
        print("[shamrock-settings] installed Android 17 style preference card layout", file=sys.stderr)
    if not os.path.isfile(drawable) or open(drawable, encoding="utf-8").read() != CARD_BG:
        open(drawable, "w", encoding="utf-8").write(CARD_BG)
        print("[shamrock-settings] installed Android 17 style card background", file=sys.stderr)

    patch_text(
        "packages/apps/Settings/res/values/styles.xml",
        [
            (
                """    <style name="TextAppearance.CategoryTitle"
           parent="@*android:style/TextAppearance.DeviceDefault.Body2">
        <item name="android:textAllCaps">true</item>
        <item name="android:textSize">11sp</item>
        <!-- 0.8 Spacing, 0.8/11 = 0.072727273 -->
        <item name="android:letterSpacing">0.072727273</item>
    </style>""",
                """    <style name="TextAppearance.CategoryTitle"
           parent="@*android:style/TextAppearance.DeviceDefault.Body2">
        <item name="android:textAllCaps">false</item>
        <item name="android:textSize">14sp</item>
        <item name="android:fontFamily">sans-serif-medium</item>
        <item name="android:letterSpacing">0.01</item>
    </style>""",
            ),
            (
                """    <style name="SearchBarStyle">
        <item name="android:layout_margin">@dimen/search_bar_margin</item>
        <item name="cardCornerRadius">@*android:dimen/config_dialogCornerRadius</item>
        <item name="enforceMaterialTheme">true</item>
        <item name="cardElevation">3dp</item>
        <item name="shapeAppearance">@null</item>
    </style>""",
                """    <style name="SearchBarStyle">
        <item name="android:layout_margin">@dimen/search_bar_margin</item>
        <item name="cardCornerRadius">28dp</item>
        <item name="cardBackgroundColor">?android:attr/colorBackgroundFloating</item>
        <item name="enforceMaterialTheme">true</item>
        <item name="cardElevation">0dp</item>
        <item name="shapeAppearance">@null</item>
    </style>""",
            ),
        ],
        "Android 17 Settings search/category styles",
    )
    patch_text(
        "packages/apps/Settings/res/values/styles_preference.xml",
        [(
            """        <item name="preferenceCategoryTitleTextColor">?android:attr/textColorSecondary</item>""",
            """        <item name="preferenceCategoryTitleTextColor">?android:attr/colorAccent</item>""",
        )],
        "Settings category accent color",
    )
    patch_text(
        "vendor/aosp/overlay-pixel/common/packages/apps/Settings/res/values/dimens.xml",
        [
            ('<dimen name="search_bar_corner_radius">8.0dip</dimen>',
             '<dimen name="search_bar_corner_radius">28.0dip</dimen>'),
            ('<dimen name="search_bar_margin">8.0dip</dimen>',
             '<dimen name="search_bar_margin">12.0dip</dimen>'),
        ],
        "Android 17 Settings search bar dimensions",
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
    return 0


if __name__ == "__main__":
    sys.exit(main())

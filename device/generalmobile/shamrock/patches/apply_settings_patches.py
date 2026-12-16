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
    return 0


if __name__ == "__main__":
    sys.exit(main())

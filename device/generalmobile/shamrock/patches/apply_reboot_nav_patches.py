#!/usr/bin/env python3
"""Advanced reboot (developer option + power menu) and transparent gesture nav bar
and no overscroll glow.

Idempotent: every edit is skipped once its new text is already in the file.
Exits non-zero if an anchor is missing.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
SYSUI = "frameworks/base/packages/SystemUI"
SETTINGS = "packages/apps/Settings"
DIALOG = SYSUI + "/src/com/android/systemui/globalactions/GlobalActionsDialog.java"
DECOR = "frameworks/base/core/java/com/android/internal/policy/DecorView.java"
DEV_JAVA = SETTINGS + "/src/com/android/settings/development"
FAILED = []


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def write(path, data):
    full = os.path.join(ROOT, path)
    if os.path.isfile(full) and read(path) == data:
        return
    with open(full, "w", encoding="utf-8") as f:
        f.write(data)
    print(f"[shamrock-reboot-nav] updated {path}", file=sys.stderr)


def patch(path, old, new):
    data = read(path)
    if new in data:
        return
    if old not in data:
        FAILED.append(f"{path}: anchor not found: {old[:60]!r}")
        return
    write(path, data.replace(old, new, 1))


def add_strings(path, strings):
    data = read(path)
    add = "".join(f'    <string name="{k}">{v}</string>\n'
                  for k, v in strings if f'name="{k}"' not in data)
    if add:
        write(path, data.replace("</resources>", add + "</resources>"))


def vector(path_data):
    return ('<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="24dp" android:height="24dp"\n'
            '    android:viewportWidth="24" android:viewportHeight="24">\n'
            '    <path android:fillColor="#FFFFFFFF"\n'
            f'        android:pathData="{path_data}" />\n'
            '</vector>\n')


def patch_power_menu():
    write(SYSUI + "/res/drawable/ic_reboot_ui.xml", vector(
        "M2,18C2.2,13 5,9.6 8,8.4L6.2,5.3 7.1,4.8 9,8c2,-0.7 4,-0.7 6,0l1.9,-3.2 0.9,0.5 "
        "-1.8,3.1c3,1.2 5.8,4.6 6,9.6zM7,13a1.2,1.2 0,1 0,0.01 0zM17,13a1.2,1.2 0,1 0,0.01 0z"))
    write(SYSUI + "/res/drawable/ic_reboot_recovery.xml", vector(
        "M22.7,19l-9.1,-9.1c0.9,-2.3 0.4,-5 -1.5,-6.9 -2,-2 -5,-2.4 -7.4,-1.3L9,6 6,9 "
        "1.6,4.7C0.4,7.1 0.9,10.1 2.9,12.1c1.9,1.9 4.6,2.4 6.9,1.5l9.1,9.1c0.4,0.4 1,0.4 "
        "1.4,0l2.3,-2.3c0.5,-0.4 0.5,-1.1 0.1,-1.4z"))
    write(SYSUI + "/res/drawable/ic_reboot_bootloader.xml", vector(
        "M19,3H5C3.9,3 3,3.9 3,5v14c0,1.1 0.9,2 2,2h14c1.1,0 2,-0.9 2,-2V5c0,-1.1 "
        "-0.9,-2 -2,-2zM19,19H5V8h14zM10.5,17l-3.5,-3.5 1.4,-1.4 2.1,2.1 "
        "4.6,-4.6 1.4,1.4z"))

    add_strings(SYSUI + "/res/values/strings.xml", [
        ("global_action_reboot_more", "More"),
        ("global_action_reboot_system", "System"),
        ("global_action_reboot_ui", "System UI"),
        ("global_action_reboot_recovery", "Recovery"),
        ("global_action_reboot_bootloader", "Bootloader")])
    add_strings(SYSUI + "/res/values-tr/strings.xml", [
        ("global_action_reboot_more", "Daha fazla"),
        ("global_action_reboot_system", "Sistem"),
        ("global_action_reboot_ui", "Sistem arayüzü"),
        ("global_action_reboot_recovery", "Kurtarma modu"),
        ("global_action_reboot_bootloader", "Ön yükleyici")])

    patch(SYSUI + "/AndroidManifest.xml",
          '    <uses-permission android:name="android.permission.DEVICE_POWER" />\n',
          '    <uses-permission android:name="android.permission.DEVICE_POWER" />\n'
          '    <uses-permission android:name="android.permission.REBOOT" />\n'
          '    <uses-permission android:name="android.permission.RECOVERY" />\n')

    # Without the whitelist entries system_server aborts at boot.
    patch("frameworks/base/data/etc/com.android.systemui.xml",
          '<privapp-permissions package="com.android.systemui">\n',
          '<privapp-permissions package="com.android.systemui">\n'
          '        <permission name="android.permission.REBOOT"/>\n'
          '        <permission name="android.permission.RECOVERY"/>\n')

    patch(DIALOG,
          "    @VisibleForTesting\n"
          "    final class RestartAction extends SinglePressAction implements LongPressAction {\n"
          "        private RestartAction() {\n"
          "            super(R.drawable.ic_restart, R.string.global_action_restart);\n"
          "        }\n",
          "    private boolean isAdvancedRebootEnabled() {\n"
          "        return android.provider.Settings.Global.getInt(mContext.getContentResolver(),\n"
          "                \"advanced_reboot\", 0) == 1;\n"
          "    }\n"
          "\n"
          "    /** Replaces the main menu with the advanced reboot targets. */\n"
          "    private void showAdvancedReboot() {\n"
          "        mItems.clear();\n"
          "        mItems.add(new RebootTargetAction(R.drawable.ic_restart,\n"
          "                com.android.systemui.R.string.global_action_reboot_system,\n"
          "                () -> mWindowManagerFuncs.reboot(false)));\n"
          "        mItems.add(new RebootTargetAction(com.android.systemui.R.drawable.ic_reboot_ui,\n"
          "                com.android.systemui.R.string.global_action_reboot_ui,\n"
          "                // Delayed so system_server hears that the menu closed first.\n"
          "                () -> mHandler.postDelayed(\n"
          "                        () -> android.os.Process.killProcess(android.os.Process.myPid()), 500)));\n"
          "        mItems.add(new RebootTargetAction(\n"
          "                com.android.systemui.R.drawable.ic_reboot_recovery,\n"
          "                com.android.systemui.R.string.global_action_reboot_recovery,\n"
          "                () -> rebootTo(android.os.PowerManager.REBOOT_RECOVERY)));\n"
          "        mItems.add(new RebootTargetAction(\n"
          "                com.android.systemui.R.drawable.ic_reboot_bootloader,\n"
          "                com.android.systemui.R.string.global_action_reboot_bootloader,\n"
          "                () -> rebootTo(\"bootloader\")));\n"
          "        mAdapter.notifyDataSetChanged();\n"
          "        mDialog.mGlobalActionsLayout.updateList();\n"
          "    }\n"
          "\n"
          "    private void rebootTo(String reason) {\n"
          "        new Thread(() -> mContext.getSystemService(android.os.PowerManager.class)\n"
          "                .reboot(reason)).start();\n"
          "    }\n"
          "\n"
          "    private final class RebootTargetAction extends SinglePressAction {\n"
          "        private final Runnable mReboot;\n"
          "\n"
          "        private RebootTargetAction(int iconResId, int messageResId, Runnable reboot) {\n"
          "            super(iconResId, messageResId);\n"
          "            mReboot = reboot;\n"
          "        }\n"
          "\n"
          "        @Override\n"
          "        public boolean showDuringKeyguard() {\n"
          "            return true;\n"
          "        }\n"
          "\n"
          "        @Override\n"
          "        public boolean showBeforeProvisioning() {\n"
          "            return true;\n"
          "        }\n"
          "\n"
          "        @Override\n"
          "        public void onPress() {\n"
          "            mReboot.run();\n"
          "        }\n"
          "    }\n"
          "\n"
          "    @VisibleForTesting\n"
          "    final class RestartAction extends SinglePressAction implements LongPressAction {\n"
          "        private RestartAction() {\n"
          "            super(R.drawable.ic_restart, isAdvancedRebootEnabled()\n"
          "                    ? com.android.systemui.R.string.global_action_reboot_more\n"
          "                    : R.string.global_action_restart);\n"
          "        }\n"
          "\n"
          "        boolean opensAdvancedMenu() {\n"
          "            return isAdvancedRebootEnabled() && mItems.contains(this);\n"
          "        }\n")

    patch(DIALOG,
          "        public void onPress() {\n"
          "            mWindowManagerFuncs.reboot(false);\n"
          "        }\n",
          "        public void onPress() {\n"
          "            if (mDialog != null && opensAdvancedMenu()) {\n"
          "                showAdvancedReboot();\n"
          "            } else {\n"
          "                mWindowManagerFuncs.reboot(false);\n"
          "            }\n"
          "        }\n")

    patch(DIALOG,
          "                    if (!(item instanceof PowerOptionsAction)) {\n",
          "                    if (!(item instanceof PowerOptionsAction)\n"
          "                            && !(item instanceof RestartAction\n"
          "                                    && ((RestartAction) item).opensAdvancedMenu())) {\n")


def patch_developer_option():
    add_strings(SETTINGS + "/res/values/strings.xml", [
        ("enable_advanced_reboot", "Enable advanced reboot"),
        ("enable_advanced_reboot_summary", "Show recovery and bootloader in the power menu")])
    add_strings(SETTINGS + "/res/values-tr/strings.xml", [
        ("enable_advanced_reboot", "Gelişmiş yeniden başlatmayı etkinleştir"),
        ("enable_advanced_reboot_summary",
         "Güç menüsünde kurtarma modu ve ön yükleyici seçeneklerini göster")])

    patch(SETTINGS + "/res/xml/development_settings.xml",
          "        <Preference\n            android:key=\"bug_report_handler\"\n",
          "        <SwitchPreference\n"
          "            android:key=\"advanced_reboot\"\n"
          "            android:title=\"@string/enable_advanced_reboot\"\n"
          "            android:summary=\"@string/enable_advanced_reboot_summary\" />\n"
          "\n"
          "        <Preference\n            android:key=\"bug_report_handler\"\n")

    write(DEV_JAVA + "/AdvancedRebootPreferenceController.java", """package com.android.settings.development;

import android.content.Context;
import android.provider.Settings;

import androidx.preference.Preference;
import androidx.preference.SwitchPreference;

import com.android.settings.core.PreferenceControllerMixin;
import com.android.settingslib.development.DeveloperOptionsPreferenceController;

/** Developer switch for the advanced reboot entries in the power menu. Off by default. */
public class AdvancedRebootPreferenceController extends DeveloperOptionsPreferenceController
        implements Preference.OnPreferenceChangeListener, PreferenceControllerMixin {

    private static final String KEY = "advanced_reboot";

    public AdvancedRebootPreferenceController(Context context) {
        super(context);
    }

    @Override
    public String getPreferenceKey() {
        return KEY;
    }

    @Override
    public boolean onPreferenceChange(Preference preference, Object newValue) {
        Settings.Global.putInt(mContext.getContentResolver(), KEY, (Boolean) newValue ? 1 : 0);
        return true;
    }

    @Override
    public void updateState(Preference preference) {
        ((SwitchPreference) preference).setChecked(
                Settings.Global.getInt(mContext.getContentResolver(), KEY, 0) == 1);
    }

    @Override
    protected void onDeveloperOptionsSwitchDisabled() {
        super.onDeveloperOptionsSwitchDisabled();
        Settings.Global.putInt(mContext.getContentResolver(), KEY, 0);
        ((SwitchPreference) mPreference).setChecked(false);
    }
}
""")

    patch(DEV_JAVA + "/DevelopmentSettingsDashboardFragment.java",
          "        controllers.add(new BugReportPreferenceController(context));\n",
          "        controllers.add(new BugReportPreferenceController(context));\n"
          "        controllers.add(new AdvancedRebootPreferenceController(context));\n")


def patch_nav_bar():
    """Gesture navigation: ignore the bar and divider colors that apps ask for."""
    patch(DECOR,
          "    private int calculateNavigationBarColor() {\n",
          "    private boolean isGestureNavigation() {\n"
          "        // 2 == WindowManagerPolicyConstants.NAV_BAR_MODE_GESTURAL\n"
          "        // The keyboard keeps its own bar color, or the app shows through under it.\n"
          "        return mWindow.getAttributes().type\n"
          "                != android.view.WindowManager.LayoutParams.TYPE_INPUT_METHOD\n"
          "                && getContext().getResources().getInteger(\n"
          "                        R.integer.config_navBarInteractionMode) == 2;\n"
          "    }\n"
          "\n"
          "    // Chrome does not draw under the bar; its own color matches its bottom\n"
          "    // edge, transparency would show a second shade there.\n"
          "    private boolean keepsOwnBarColor() {\n"
          "        return \"com.android.chrome\".equals(getContext().getPackageName());\n"
          "    }\n"
          "\n"
          "    private int calculateNavigationBarColor() {\n"
          "        if (isGestureNavigation() && !keepsOwnBarColor()) {\n"
          "            return Color.TRANSPARENT;\n"
          "        }\n")
    patch(DECOR,
          "                    calculateNavigationBarColor(), mWindow.mNavigationBarDividerColor, navBarSize,\n",
          "                    calculateNavigationBarColor(),\n"
          "                    isGestureNavigation() ? Color.TRANSPARENT : mWindow.mNavigationBarDividerColor,\n"
          "                    navBarSize,\n")
    patch(DECOR,
          "            mDrawLegacyNavigationBarBackground = mNavigationColorViewState.visible\n",
          "            mDrawLegacyNavigationBarBackground = mNavigationColorViewState.visible\n"
          "                    && !isGestureNavigation()\n")


def patch_edge_effect():
    """No overscroll glow anywhere: keep the animation state, skip the drawing."""
    patch("frameworks/base/core/java/android/widget/EdgeEffect.java",
          "        canvas.drawCircle(centerX, centerY, mRadius, mPaint);\n",
          "        // shamrock: overscroll glow disabled, nothing is drawn.\n")


def patch_setup_day_night():
    """This setup wizard never answers isSuwDayNightEnabled, so it, Play and GMS
    draw their setup screens light on a night-only system. Answer yes."""
    patch("frameworks/base/core/java/android/content/ContentResolver.java",
          "        Objects.requireNonNull(method, \"method\");\n\n        try {\n"
          "            if (mWrapped != null) return mWrapped.call(authority, method, arg, extras);\n",
          "        Objects.requireNonNull(method, \"method\");\n\n"
          "        // shamrock: setup screens follow the system's night mode.\n"
          "        if (\"isSuwDayNightEnabled\".equals(method)\n"
          "                && \"com.google.android.setupwizard.partner\".equals(authority)) {\n"
          "            final Bundle dayNight = new Bundle();\n"
          "            dayNight.putBoolean(method, true);\n"
          "            return dayNight;\n"
          "        }\n\n        try {\n"
          "            if (mWrapped != null) return mWrapped.call(authority, method, arg, extras);\n")


def patch_shutdown_dialog():
    """AOSP titles every reboot to recovery "Factory data reset", including the power menu's."""
    patch(SYSUI + "/src/com/android/systemui/globalactions/GlobalActionsImpl.java",
          "        } else if (reason != null && reason.equals(PowerManager.REBOOT_RECOVERY)) {\n"
          "            return mContext.getString(R.string.reboot_to_reset_title);\n"
          "        } else {\n",
          "        } else {\n"
          "            // Shamrock: recovery is reachable from the power menu; no factory reset title.\n")


def patch_nav_bar_background():
    path = os.path.join(ROOT, "frameworks/base/core/java/com/android/internal/policy/DecorView.java")
    data = open(path, encoding="utf-8").read()
    old = '            mBackgroundInsets = Insets.of(mLastLeftInset, 0, mLastRightInset, mLastBottomInset);\n'
    new = '            // Shamrock: the gesture bar is forced transparent, so the window background\n            // has to reach under it; otherwise nothing is drawn there.\n            mBackgroundInsets = Insets.of(mLastLeftInset, 0, mLastRightInset,\n                    isGestureNavigation() && !keepsOwnBarColor() ? 0 : mLastBottomInset);\n'
    if new not in data and old in data:
        open(path, "w", encoding="utf-8").write(data.replace(old, new, 1))
        print("[shamrock] window background reaches under the gesture bar", file=sys.stderr)


def patch_no_setup_wizard():
    # The ROM boots as an already set up phone: AOSP Provision replaces the wizards.
    for path, names in (("vendor/gapps/config.mk", ("SetupWizardPrebuilt", "PixelSetupWizard")),
                        ("vendor/aosp/config/rro_overlays.mk", ("PixelSetupWizardAodOverlay",))):
        full = os.path.join(ROOT, path)
        data = open(full, encoding="utf-8").read()
        new = "".join(line for line in data.splitlines(True)
                      if line.strip().rstrip("\\").strip() not in names)
        if new != data:
            open(full, "w", encoding="utf-8").write(new)
            print("[shamrock] removed the setup wizard from " + path, file=sys.stderr)
    # SystemUI toggles the wizard's AOD overlay at start and crashes if it is not installed.
    full = os.path.join(ROOT, "frameworks/base/packages/SystemUI/src/com/android/systemui/statusbar/phone/StatusBar.java")
    data = open(full, encoding="utf-8").read()
    old = """        boolean aodAvailable = mContext.getResources().getBoolean(
                    com.android.internal.R.bool.config_dozeAlwaysOnDisplayAvailable);
        try{
            mOverlayManager.setEnabled("com.google.android.pixel.setupwizard.overlay.aod",
                aodAvailable, mLockscreenUserManager.getCurrentUserId());
        } catch (RemoteException ignored) {
        }
"""
    if old in data:
        open(full, "w", encoding="utf-8").write(data.replace(old, "", 1))
        print("[shamrock] SystemUI no longer toggles the wizard overlay", file=sys.stderr)


def main():
    patch_power_menu()
    patch_shutdown_dialog()
    patch_setup_day_night()
    patch_developer_option()
    patch_nav_bar()
    patch_edge_effect()
    for message in FAILED:
        print(f"[shamrock-reboot-nav] ERROR {message}", file=sys.stderr)
    return 1 if FAILED else 0




def patch_setup_theme():
    # The first-boot wizard shipped in the light theme; the Shamrock overlays style the dark one.
    path = "vendor/aosp/config/common.mk"
    try:
        src = open(path).read()
    except OSError:
        return
    old = "setupwizard.theme=glif_v3_light "
    if old in src:
        open(path, "w").write(src.replace(old, "setupwizard.theme=glif_v3 "))

patch_setup_theme()
patch_nav_bar_background()
patch_no_setup_wizard()


if __name__ == "__main__":
    sys.exit(main())

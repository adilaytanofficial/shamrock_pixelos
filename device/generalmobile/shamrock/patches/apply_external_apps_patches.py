#!/usr/bin/env python3
"""Style system apps that have Poco/AOSP source (EmergencyInfo, Bluetooth)."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))


def write(rel, content):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = open(path, "r", encoding="utf-8").read() if os.path.isfile(path) else None
    if old != content:
        open(path, "w", encoding="utf-8").write(content)
        print(f"[shamrock-apps] installed {rel}", file=sys.stderr)


def replace(rel, old, new, label):
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        print(f"[shamrock-apps] WARN missing {rel}", file=sys.stderr)
        return
    data = open(path, "r", encoding="utf-8").read()
    if new in data:
        return
    if old not in data:
        print(f"[shamrock-apps] WARN pattern missing {rel}: {label}", file=sys.stderr)
        return
    open(path, "w", encoding="utf-8").write(data.replace(old, new, 1))
    print(f"[shamrock-apps] patched {rel}: {label}", file=sys.stderr)


EMERGENCY = "packages/apps/EmergencyInfo/res"

BACK_CIRCLE = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="40dp"
    android:height="40dp"
    android:viewportWidth="40"
    android:viewportHeight="40">
    <path android:fillColor="#FF353535"
        android:pathData="M20,2A18,18 0,1 1,2 20,18 18,0 0,1 20,2z" />
    <group android:translateX="5" android:translateY="5" android:scaleX="1.25" android:scaleY="1.25">
        <path android:fillColor="#FFE2E2E2"
            android:pathData="M20,11H7.83l5.59,-5.59L12,4l-8,8 8,8 1.41,-1.41L7.83,13H20v-2z" />
    </group>
</vector>
"""

CARD_BG = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <solid android:color="#FF393939" />
    <corners android:radius="28dp" />
</shape>
"""

PREF_ROW = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginStart="16dp"
    android:layout_marginEnd="16dp"
    android:layout_marginTop="2dp"
    android:layout_marginBottom="2dp"
    android:minHeight="72dp"
    android:gravity="center_vertical"
    android:orientation="horizontal"
    android:background="@drawable/view_contact_divider"
    android:paddingStart="16dp"
    android:paddingEnd="16dp">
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
            android:ellipsize="end"
            android:textSize="17sp"
            android:fontFamily="google-sans"
            android:textColor="#FFE2E2E2" />
        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:maxLines="6"
            android:ellipsize="end"
            android:textSize="14sp"
            android:fontFamily="google-sans-text"
            android:textColor="#FFC6C6C6" />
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

CATEGORY_ROW = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/emergency_preference_category"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="16dp"
    android:orientation="vertical"
    android:paddingStart="24dp"
    android:paddingEnd="16dp"
    android:paddingTop="8dp"
    android:paddingBottom="4dp">
    <TextView
        android:id="@android:id/title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:singleLine="true"
        android:ellipsize="end"
        android:textSize="17sp"
        android:fontFamily="google-sans-medium"
        android:textColor="#FF9CC7FF" />
    <TextView
        android:id="@android:id/summary"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:singleLine="true"
        android:ellipsize="end"
        android:textSize="14sp"
        android:fontFamily="google-sans-text"
        android:textColor="#FFC6C6C6" />
</LinearLayout>
"""


EMERGENCY_CARD_BG = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android"
    android:shape="rectangle">
    <solid android:color="#FF393939" />
    <corners android:radius="28dp" />
</shape>
"""

EMERGENCY_FOOTER_CARD = """<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:paddingStart="16dp"
    android:paddingEnd="16dp"
    android:paddingTop="16dp"
    android:paddingBottom="24dp">
    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:background="@drawable/emergency_card_bg"
        android:orientation="horizontal"
        android:gravity="top"
        android:paddingStart="16dp"
        android:paddingEnd="16dp">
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
            android:textColor="#FFC6C6C6"
            android:ellipsize="marquee" />
    </LinearLayout>
</FrameLayout>
"""

EMERGENCY_COLORS = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="emergency_primary_dark">#FF1F1F1F</color>
    <color name="emergency_primary">#FF1F1F1F</color>
    <color name="emergency_contacts_text_color">#FFE2E2E2</color>
    <color name="emergency_accent">#FF8AB4F8</color>
    <color name="emergency_owner_text_color">#FFE2E2E2</color>
    <color name="tab_text_color">#FFE2E2E2</color>
    <color name="white_with_alpha">#B3E2E2E2</color>
    <color name="hint_text_color">#66C6C6C6</color>
    <color name="primary_dark_color">#FF1F1F1F</color>
    <color name="accent_color_light">#FF8AB4F8</color>
    <color name="accent_color_dark">#FF8AB4F8</color>
</resources>
"""


def patch_emergency_extras():
    styles = f"{EMERGENCY}/values/styles.xml"
    replace(styles,
        """        <item name="android:homeAsUpIndicator">@drawable/ic_local_hospital_24dp</item>
        <item name="colorPrimaryDark">#FF1F1F1F</item>""",
        """        <item name="android:homeAsUpIndicator">@drawable/ic_local_hospital_24dp</item>
        <item name="android:divider">@android:color/transparent</item>
        <item name="android:listDivider">@android:color/transparent</item>
        <item name="colorPrimaryDark">#FF1F1F1F</item>""",
        "EmergencyInfo hide dividers")
    replace(styles,
        """    <style name="ShamrockEmergencyPreference" parent="@style/Preference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>""",
        """    <style name="ShamrockEmergencyPreference" parent="@style/Preference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>
    <style name="ShamrockEmergencyDialogPreference" parent="@style/Preference.DialogPreference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>
    <style name="ShamrockEmergencyEditPreference" parent="@style/Preference.DialogPreference.EditTextPreference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>
    <style name="ShamrockEmergencyCategory" parent="@style/Preference.Category.Material">
        <item name="android:layout">@layout/preference_category_material_settings</item>
    </style>""",
        "EmergencyInfo dialog preferences Poco layout")
    replace(styles,
        """        <item name="preferenceStyle">@style/ShamrockEmergencyPreference</item>
        <item name="footerPreferenceStyle">@style/FooterPreference</item>""",
        """        <item name="preferenceStyle">@style/ShamrockEmergencyPreference</item>
        <item name="dialogPreferenceStyle">@style/ShamrockEmergencyDialogPreference</item>
        <item name="editTextPreferenceStyle">@style/ShamrockEmergencyEditPreference</item>
        <item name="preferenceCategoryStyle">@style/ShamrockEmergencyCategory</item>
        <item name="footerPreferenceStyle">@style/FooterPreference</item>""",
        "EmergencyInfo preference theme styles")


def patch_emergency():
    write(f"{EMERGENCY}/layout/preference_dialog_autocomplete_edittext.xml", PREF_ROW)
    write(f"{EMERGENCY}/drawable/view_contact_divider.xml", CARD_BG)
    write(f"{EMERGENCY}/drawable/ic_local_hospital_24dp.xml", BACK_CIRCLE)
    write(f"{EMERGENCY}/layout/preference_category_material_settings.xml", CATEGORY_ROW)
    write(f"{EMERGENCY}/values/colors.xml", EMERGENCY_COLORS)
    write(f"{EMERGENCY}/drawable/emergency_card_bg.xml", EMERGENCY_CARD_BG)
    write(f"{EMERGENCY}/layout/preference_footer_card.xml", EMERGENCY_FOOTER_CARD)
    styles = f"{EMERGENCY}/values/styles.xml"
    replace(styles,
        """    <style name="FooterPreference" parent="PreferenceTheme">
        <item name="android:layout">@layout/preference_footer</item>
        <item name="allowDividerAbove">true</item>
    </style>""",
        """    <style name="FooterPreference" parent="PreferenceTheme">
        <item name="android:layout">@layout/preference_footer_card</item>
        <item name="allowDividerAbove">true</item>
    </style>""",
        "EmergencyInfo footer info card layout")
    replace(styles,
        """    <style name="AppThemeEmergency" parent="Theme.AppCompat.Light.NoActionBar">
        <item name="android:preferenceCategoryStyle">@style/AppTheme.PreferenceCategoryStyle</item>
        <item name="colorPrimaryDark">@color/emergency_primary_dark</item>
        <item name="colorPrimary">@color/emergency_primary</item>
        <item name="textColorActionBar">@color/tab_text_color</item>
        <item name="tabIndicatorColor">@color/emergency_accent</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>
    </style>""",
        """    <style name="AppThemeEmergency" parent="Theme.AppCompat.NoActionBar">
        <item name="android:windowBackground">#FF1F1F1F</item>
        <item name="android:colorBackground">#FF1F1F1F</item>
        <item name="android:statusBarColor">#FF1F1F1F</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:textColorPrimary">#FFE2E2E2</item>
        <item name="android:textColorSecondary">#FFC6C6C6</item>
        <item name="android:colorAccent">#FF8AB4F8</item>
        <item name="android:preferenceCategoryStyle">@style/AppTheme.PreferenceCategoryStyle</item>
        <item name="colorPrimaryDark">#FF1F1F1F</item>
        <item name="colorPrimary">#FF1F1F1F</item>
        <item name="colorAccent">#FF8AB4F8</item>
        <item name="textColorActionBar">#FFE2E2E2</item>
        <item name="tabIndicatorColor">#FF8AB4F8</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>
    </style>""",
        "EmergencyInfo dark view theme")
    # Emergency edit screens: no list divider lines under add-info/add-contact rows.
    for frag, label in (
            ("packages/apps/EmergencyInfo/src/com/android/emergency/edit/EditInfoFragment.java",
             "EditInfoFragment"),
            ("packages/apps/EmergencyInfo/src/com/android/emergency/edit/EditMedicalInfoFragment.java",
             "EditMedicalInfoFragment")):
        old_cls = f"public class {label} extends PreferenceFragment {{"
        new_cls = f"""public class {label} extends PreferenceFragment {{
    @Override
    public android.view.View onCreateView(android.view.LayoutInflater inflater,
            android.view.ViewGroup container, android.os.Bundle savedInstanceState) {{
        android.view.View view = super.onCreateView(inflater, container, savedInstanceState);
        setDivider(null);
        return view;
    }}
"""
        replace(frag, old_cls, new_cls, f"{label} hide preference dividers")
    # View info: Poco circular back button navigation.
    replace("packages/apps/EmergencyInfo/src/com/android/emergency/view/ViewInfoActivity.java",
        """        setActionBar(toolbar);
        getActionBar().setDisplayHomeAsUpEnabled(true);""",
        """        setActionBar(toolbar);
        getActionBar().setDisplayHomeAsUpEnabled(true);
        toolbar.setNavigationIcon(getResources().getDrawable(R.drawable.ic_local_hospital_24dp));
        toolbar.setNavigationOnClickListener(v -> onBackPressed());""",
        "EmergencyInfo view info circular back button")
    # View info: no-info message as a Poco card.
    replace("packages/apps/EmergencyInfo/res/layout/view_activity_layout.xml",
        """        <LinearLayout
            android:id="@+id/no_info"
            android:layout_width="match_parent"
            android:layout_height="match_parent"
            android:layout_marginTop="72dp"
            android:layout_marginBottom="48dp"
            android:layout_marginEnd="104dp"
            android:layout_marginStart="72dp"
            android:orientation="vertical">""",
        """        <LinearLayout
            android:id="@+id/no_info"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="24dp"
            android:layout_marginBottom="24dp"
            android:layout_marginEnd="16dp"
            android:layout_marginStart="16dp"
            android:background="@drawable/emergency_card_bg"
            android:orientation="vertical"
            android:padding="24dp">""",
        "EmergencyInfo view no-info card")
    replace("packages/apps/EmergencyInfo/res/layout/custom_action_bar.xml",
        '''    android:popupTheme="@style/ThemeOverlay.AppCompat.Light"''',
        '''    android:popupTheme="@style/ThemeOverlay.AppCompat.Dark.ActionBar"''',
        "EmergencyInfo dark toolbar popup")
    styles = f"{EMERGENCY}/values/styles.xml"
    replace(styles,
        """    <style name="AppTheme" parent="@android:style/Theme.DeviceDefault.Settings">
        <item name="colorPrimaryDark">@color/primary_dark_color</item>
        <item name="tabIndicatorColor">@color/accent_color_dark</item>
        <item name="textColorActionBar">?android:attr/textColorPrimary</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>
    </style>""",
        """    <style name="AppTheme" parent="@android:style/Theme.DeviceDefault.Settings">
        <item name="android:windowBackground">#FF1F1F1F</item>
        <item name="android:colorBackground">#FF1F1F1F</item>
        <item name="android:statusBarColor">#FF1F1F1F</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:colorAccent">#FF8AB4F8</item>
        <item name="android:textColorPrimary">#FFE2E2E2</item>
        <item name="android:textColorSecondary">#FFC6C6C6</item>
        <item name="android:actionBarStyle">@style/ShamrockEmergencyActionBar</item>
        <item name="android:homeAsUpIndicator">@drawable/ic_local_hospital_24dp</item>
        <item name="android:divider">@android:color/transparent</item>
        <item name="android:listDivider">@android:color/transparent</item>
        <item name="colorPrimaryDark">#FF1F1F1F</item>
        <item name="tabIndicatorColor">#FF8AB4F8</item>
        <item name="textColorActionBar">#FFE2E2E2</item>
        <item name="preferenceTheme">@style/PreferenceTheme</item>
    </style>
    <style name="ShamrockEmergencyActionBar" parent="@android:style/Widget.DeviceDefault.ActionBar.Solid">
        <item name="android:background">#FF1F1F1F</item>
        <item name="android:homeAsUpIndicator">@drawable/ic_local_hospital_24dp</item>
        <item name="android:titleTextStyle">@style/ShamrockEmergencyActionBarTitle</item>
    </style>
    <style name="ShamrockEmergencyActionBarTitle" parent="@android:style/TextAppearance.Material.Widget.ActionBar.Title">
        <item name="android:textSize">22sp</item>
        <item name="android:fontFamily">google-sans-medium</item>
        <item name="android:textColor">#FFE2E2E2</item>
    </style>
    <style name="ShamrockEmergencyPreference" parent="@style/Preference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>
    <style name="ShamrockEmergencyDialogPreference" parent="@style/Preference.DialogPreference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>
    <style name="ShamrockEmergencyEditPreference" parent="@style/Preference.DialogPreference.EditTextPreference.Material">
        <item name="android:layout">@layout/preference_dialog_autocomplete_edittext</item>
    </style>
    <style name="ShamrockEmergencyCategory" parent="@style/Preference.Category.Material">
        <item name="android:layout">@layout/preference_category_material_settings</item>
    </style>""",
        "EmergencyInfo dark Poco action bar")
    replace(styles,
        """    <style name="PreferenceTheme" parent="@style/PreferenceThemeOverlay.SettingsBase">
        <!-- Parent path frameworks/support/SettingsLib/res/values/themes.xml -->
        <item name="footerPreferenceStyle">@style/FooterPreference</item>
    </style>""",
        """    <style name="PreferenceTheme" parent="@style/PreferenceThemeOverlay.SettingsBase">
        <!-- Parent path frameworks/support/SettingsLib/res/values/themes.xml -->
        <item name="preferenceStyle">@style/ShamrockEmergencyPreference</item>
        <item name="dialogPreferenceStyle">@style/ShamrockEmergencyDialogPreference</item>
        <item name="editTextPreferenceStyle">@style/ShamrockEmergencyEditPreference</item>
        <item name="preferenceCategoryStyle">@style/ShamrockEmergencyCategory</item>
        <item name="footerPreferenceStyle">@style/FooterPreference</item>
    </style>""",
        "EmergencyInfo Poco preference layout")


BT = "packages/apps/Bluetooth"

BT_THEME = """    <style name="Theme.ShamrockTransferHistory" parent="@android:style/Theme.DeviceDefault.Settings">
        <item name="android:windowBackground">#FF1F1F1F</item>
        <item name="android:colorBackground">#FF1F1F1F</item>
        <item name="android:statusBarColor">#FF1F1F1F</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
        <item name="android:colorAccent">#FF8AB4F8</item>
        <item name="android:textColorPrimary">#FFE2E2E2</item>
        <item name="android:textColorSecondary">#FFC6C6C6</item>
        <item name="android:actionBarStyle">@style/ShamrockTransferActionBar</item>
        <item name="android:divider">@android:color/transparent</item>
        <item name="android:listDivider">@android:color/transparent</item>
    </style>
    <style name="ShamrockTransferActionBar" parent="@android:style/Widget.DeviceDefault.ActionBar.Solid">
        <item name="android:background">#FF1F1F1F</item>
        <item name="android:titleTextStyle">@style/ShamrockTransferActionBarTitle</item>
        <item name="android:homeAsUpIndicator">@android:drawable/ic_media_previous</item>
    </style>
    <style name="ShamrockTransferActionBarTitle" parent="@android:style/TextAppearance.Material.Widget.ActionBar.Title">
        <item name="android:textSize">22sp</item>
        <item name="android:fontFamily">google-sans-medium</item>
        <item name="android:textColor">#FFE2E2E2</item>
    </style>
"""


def patch_bluetooth():
    manifest = "packages/apps/Bluetooth/AndroidManifest.xml"
    replace(manifest,
        """        <activity android:name=".opp.BluetoothOppTransferHistory"
                  android:process="@string/process"
                  android:label=""
                  android:excludeFromRecents="true"
                  android:configChanges="orientation|keyboardHidden"
                  android:enabled="@bool/profile_supported_opp"
                  android:theme="@android:style/Theme.DeviceDefault.Settings">""",
        """        <activity android:name=".opp.BluetoothOppTransferHistory"
                  android:process="@string/process"
                  android:label=""
                  android:excludeFromRecents="true"
                  android:configChanges="orientation|keyboardHidden"
                  android:enabled="@bool/profile_supported_opp"
                  android:theme="@style/Theme.ShamrockTransferHistory">""",
        "Bluetooth received-files dark theme")
    styles = "packages/apps/Bluetooth/res/values/styles.xml"
    replace(styles,
        """<resources>
""",
        """<resources>
""" + BT_THEME,
        "Bluetooth received-files Poco styles")
    history = "packages/apps/Bluetooth/src/com/android/bluetooth/opp/BluetoothOppTransferHistory.java"
    replace(history,
        """import android.view.View;
import android.widget.AdapterView;""",
        """import android.app.ActionBar;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.InsetDrawable;
import android.graphics.drawable.LayerDrawable;
import android.view.View;
import android.view.ViewStub;
import android.widget.AdapterView;
import android.widget.FrameLayout;""",
        "Bluetooth transfer history imports")
    replace(history,
        """        setContentView(R.layout.bluetooth_transfers_page);
        mListView = (ListView) findViewById(R.id.list);
        mListView.setEmptyView(findViewById(R.id.empty));""",
        """        setContentView(R.layout.bluetooth_transfers_page);
        final float density = getResources().getDisplayMetrics().density;
        getWindow().setStatusBarColor(0xFF1F1F1F);
        getWindow().setNavigationBarColor(Color.TRANSPARENT);
        final ActionBar actionBar = getActionBar();
        if (actionBar != null) {
            actionBar.setBackgroundDrawable(new ColorDrawable(0xFF1F1F1F));
            GradientDrawable circle = new GradientDrawable();
            circle.setShape(GradientDrawable.OVAL);
            circle.setColor(0xFF353535);
            int arrowRes = getResources().getIdentifier("ic_arrow_back", "drawable", "android");
            if (arrowRes == 0) arrowRes = android.R.drawable.ic_media_previous;
            Drawable arrow = getResources().getDrawable(arrowRes).mutate();
            arrow.setTint(0xFFE2E2E2);
            LayerDrawable back = new LayerDrawable(new Drawable[] { circle, arrow });
            back.setLayerInset(1, Math.round(11f * density), Math.round(11f * density),
                    Math.round(11f * density), Math.round(11f * density));
            actionBar.setHomeAsUpIndicator(back);
            actionBar.setElevation(0f);
        }
        mListView = (ListView) findViewById(R.id.list);
        mListView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        mListView.setVerticalScrollBarEnabled(false);
        mListView.setDivider(null);
        mListView.setDividerHeight(0);
        View emptyView = findViewById(R.id.empty);
        if (emptyView instanceof ViewStub) {
            emptyView = ((ViewStub) emptyView).inflate();
        }
        if (emptyView != null) {
            GradientDrawable emptyBg = new GradientDrawable();
            emptyBg.setShape(GradientDrawable.RECTANGLE);
            emptyBg.setColor(0xFF393939);
            emptyBg.setCornerRadius(28f * density);
            emptyView.setBackground(new InsetDrawable(emptyBg,
                    Math.round(16f * density), Math.round(16f * density),
                    Math.round(16f * density), Math.round(16f * density)));
            if (emptyView instanceof android.widget.TextView) {
                android.widget.TextView et = (android.widget.TextView) emptyView;
                et.setTextColor(0xFFC6C6C6);
                et.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);
                et.setTypeface(Typeface.create("google-sans", Typeface.NORMAL));
                et.setPadding(Math.round(24f * density), Math.round(24f * density),
                        Math.round(24f * density), Math.round(24f * density));
            }
        }
        mListView.setEmptyView(emptyView);""",
        "Bluetooth transfer history Poco toolbar and empty card")
    adapter = "packages/apps/Bluetooth/src/com/android/bluetooth/opp/BluetoothOppTransferAdapter.java"
    replace(adapter,
        """import android.database.Cursor;
import android.text.format.DateFormat;""",
        """import android.database.Cursor;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.InsetDrawable;
import android.graphics.Color;
import android.text.format.DateFormat;""",
        "Bluetooth transfer adapter imports")
    replace(adapter,
        """    public void bindView(View view, Context context, Cursor cursor) {
        Resources r = context.getResources();""",
        """    public void bindView(View view, Context context, Cursor cursor) {
        Resources r = context.getResources();
        final float density = r.getDisplayMetrics().density;
        GradientDrawable card = new GradientDrawable();
        card.setShape(GradientDrawable.RECTANGLE);
        card.setColor(0xFF393939);
        card.setCornerRadius(28f * density);
        view.setBackground(new InsetDrawable(card,
                Math.round(16f * density), Math.round(4f * density),
                Math.round(16f * density), Math.round(4f * density)));
        view.setPadding(Math.round(16f * density), Math.round(12f * density),
                Math.round(16f * density), Math.round(12f * density));""",
        "Bluetooth transfer list Poco cards")
    replace(adapter,
        """        tv.setText(title);
""",
        """        tv.setText(title);
        tv.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);
        tv.setTypeface(Typeface.create("google-sans", Typeface.NORMAL));
        tv.setTextColor(0xFFE2E2E2);
""",
        "Bluetooth transfer title styling")
    replace(adapter,
        """        tv.setText(deviceName);
""",
        """        tv.setText(deviceName);
        tv.setTextColor(0xFFC6C6C6);
""",
        "Bluetooth transfer device color")



BT_EMPTY_XML = '<?xml version="1.0" encoding="utf-8"?>\n<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"\n    android:layout_width="match_parent"\n    android:layout_height="match_parent">\n    <TextView\n        android:id="@+id/empty_message"\n        android:layout_width="wrap_content"\n        android:layout_height="wrap_content"\n        android:layout_gravity="center"\n        android:gravity="center"\n        android:padding="24dp"\n        android:text="@string/no_transfers"\n        android:textColor="#FFC6C6C6"\n        android:textSize="17sp"\n        android:fontFamily="google-sans" />\n</FrameLayout>\n'


def patch_bluetooth_extras():
    write("packages/apps/Bluetooth/res/layout/no_transfers.xml", BT_EMPTY_XML)
    history = "packages/apps/Bluetooth/src/com/android/bluetooth/opp/BluetoothOppTransferHistory.java"
    replace(history,
        """        setContentView(R.layout.bluetooth_transfers_page);
        final float density = getResources().getDisplayMetrics().density;
        getWindow().setStatusBarColor(0xFF1F1F1F);""",
        """        setContentView(R.layout.bluetooth_transfers_page);
        findViewById(android.R.id.content).setBackgroundColor(0xFF1F1F1F);
        final float density = getResources().getDisplayMetrics().density;
        getWindow().setStatusBarColor(0xFF1F1F1F);""",
        "Bluetooth transfer dark content background")
    replace(history,
        """            actionBar.setHomeAsUpIndicator(back);
            actionBar.setElevation(0f);""",
        """            actionBar.setHomeAsUpIndicator(back);
            actionBar.setDisplayHomeAsUpEnabled(true);
            actionBar.setElevation(0f);""",
        "Bluetooth transfer actionbar back button")
    replace(history,
        """        if (emptyView != null) {
            GradientDrawable emptyBg = new GradientDrawable();
            emptyBg.setShape(GradientDrawable.RECTANGLE);
            emptyBg.setColor(0xFF393939);
            emptyBg.setCornerRadius(28f * density);
            emptyView.setBackground(new InsetDrawable(emptyBg,
                    Math.round(16f * density), Math.round(16f * density),
                    Math.round(16f * density), Math.round(16f * density)));
            if (emptyView instanceof android.widget.TextView) {
                android.widget.TextView et = (android.widget.TextView) emptyView;
                et.setTextColor(0xFFC6C6C6);
                et.setTextSize(android.util.TypedValue.COMPLEX_UNIT_SP, 17f);
                et.setTypeface(Typeface.create("google-sans", Typeface.NORMAL));
                et.setPadding(Math.round(24f * density), Math.round(24f * density),
                        Math.round(24f * density), Math.round(24f * density));
            }
        }
        mListView.setEmptyView(emptyView);""",
        """        if (emptyView != null) {
            android.widget.TextView message = emptyView.findViewById(R.id.empty_message);
            if (message != null) {
                message.setBackground(null);
            }
        }
        mListView.setEmptyView(emptyView);""",
        "Bluetooth transfer flat empty message")
    replace(history,
        """        if (emptyView != null) {
            android.widget.TextView message = emptyView.findViewById(R.id.empty_message);
            if (message != null) {
                GradientDrawable emptyBg = new GradientDrawable();
                emptyBg.setShape(GradientDrawable.RECTANGLE);
                emptyBg.setColor(0xFF393939);
                emptyBg.setCornerRadius(28f * density);
                message.setBackground(emptyBg);
            }
        }
        mListView.setEmptyView(emptyView);""",
        """        if (emptyView != null) {
            android.widget.TextView message = emptyView.findViewById(R.id.empty_message);
            if (message != null) {
                message.setBackground(null);
            }
        }
        mListView.setEmptyView(emptyView);""",
        "Bluetooth transfer remove old empty card")
    replace(history,
        """        switch (item.getItemId()) {
            case R.id.transfer_menu_clear_all:""",
        """        if (item.getItemId() == android.R.id.home) {
            finish();
            return true;
        }
        switch (item.getItemId()) {
            case R.id.transfer_menu_clear_all:""",
        "Bluetooth transfer back navigation")

FOOTER = """<?xml version="1.0" encoding="utf-8"?>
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
        android:textColor="#FFC6C6C6"
        android:ellipsize="marquee" />
</LinearLayout>
"""


def main():
    patch_emergency()
    patch_emergency_extras()
    patch_bluetooth()
    patch_bluetooth_extras()
    write("frameworks/base/packages/SettingsLib/res/layout/preference_footer.xml", FOOTER)
    return 0


if __name__ == "__main__":
    sys.exit(main())

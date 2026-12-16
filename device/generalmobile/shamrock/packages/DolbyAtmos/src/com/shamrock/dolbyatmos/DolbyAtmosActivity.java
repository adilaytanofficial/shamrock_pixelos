package com.shamrock.dolbyatmos;

import android.app.Activity;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.view.Gravity;
import android.view.ViewGroup;
import android.widget.LinearLayout;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;

public class DolbyAtmosActivity extends Activity {
    private SharedPreferences mPrefs;
    private Switch mEnabled;
    private RadioGroup mProfiles;
    private SeekBar mBass;
    private SeekBar mSurround;
    private boolean mUpdating;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        mPrefs = DolbyAtmosService.prefs(this);
        setTitle(R.string.app_name);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        int pad = dp(20);
        root.setPadding(pad, pad, pad, pad);

        TextView subtitle = new TextView(this);
        subtitle.setText(R.string.subtitle);
        subtitle.setTextSize(14f);
        root.addView(subtitle);

        mEnabled = new Switch(this);
        mEnabled.setText(R.string.enabled_title);
        mEnabled.setTextSize(18f);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(20);
        root.addView(mEnabled, lp);

        TextView profileTitle = new TextView(this);
        profileTitle.setText(R.string.profile_title);
        profileTitle.setTextSize(16f);
        lp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(20);
        root.addView(profileTitle, lp);

        mProfiles = new RadioGroup(this);
        mProfiles.setOrientation(RadioGroup.HORIZONTAL);
        mProfiles.setGravity(Gravity.CENTER_VERTICAL);
        String[] profileNames = {
                getString(R.string.profile_dynamic),
                getString(R.string.profile_movie),
                getString(R.string.profile_music)
        };
        for (int i = 0; i < profileNames.length; i++) {
            RadioButton rb = new RadioButton(this);
            rb.setId(i + 1);
            rb.setText(profileNames[i]);
            mProfiles.addView(rb);
        }
        root.addView(mProfiles);

        root.addView(label(R.string.bass_title));
        mBass = new SeekBar(this);
        mBass.setMax(100);
        root.addView(mBass);

        root.addView(label(R.string.surround_title));
        mSurround = new SeekBar(this);
        mSurround.setMax(100);
        root.addView(mSurround);

        setContentView(root);

        mEnabled.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (mUpdating) return;
            mPrefs.edit().putBoolean(DolbyAtmosService.KEY_ENABLED, isChecked).apply();
            sendServiceIntent(new Intent(this, DolbyAtmosService.class)
                    .putExtra(DolbyAtmosService.KEY_ENABLED, isChecked));
        });
        mProfiles.setOnCheckedChangeListener((group, checkedId) -> {
            if (mUpdating || checkedId <= 0) return;
            int profile = checkedId - 1;
            mPrefs.edit().putInt(DolbyAtmosService.KEY_PROFILE, profile).apply();
            sendServiceIntent(new Intent(this, DolbyAtmosService.class)
                    .putExtra(DolbyAtmosService.KEY_PROFILE, profile));
        });
        mBass.setOnSeekBarChangeListener(new SimpleSeekListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                if (mUpdating || !fromUser) return;
                mPrefs.edit().putInt(DolbyAtmosService.KEY_BASS, progress).apply();
                sendServiceIntent(new Intent(DolbyAtmosActivity.this, DolbyAtmosService.class)
                        .putExtra(DolbyAtmosService.KEY_BASS, progress));
            }
        });
        mSurround.setOnSeekBarChangeListener(new SimpleSeekListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                if (mUpdating || !fromUser) return;
                mPrefs.edit().putInt(DolbyAtmosService.KEY_SURROUND, progress).apply();
                sendServiceIntent(new Intent(DolbyAtmosActivity.this, DolbyAtmosService.class)
                        .putExtra(DolbyAtmosService.KEY_SURROUND, progress));
            }
        });
        loadUi();
    }

    @Override
    protected void onResume() {
        super.onResume();
        loadUi();
    }

    private void loadUi() {
        mUpdating = true;
        mEnabled.setChecked(mPrefs.getBoolean(DolbyAtmosService.KEY_ENABLED, true));
        int profile = mPrefs.getInt(DolbyAtmosService.KEY_PROFILE, 0);
        mProfiles.check(profile + 1);
        mBass.setProgress(mPrefs.getInt(DolbyAtmosService.KEY_BASS, 60));
        mSurround.setProgress(mPrefs.getInt(DolbyAtmosService.KEY_SURROUND, 60));
        mUpdating = false;
    }

    private TextView label(int res) {
        TextView tv = new TextView(this);
        tv.setText(res);
        tv.setTextSize(16f);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(20);
        tv.setLayoutParams(lp);
        return tv;
    }

    private void sendServiceIntent(Intent i) {
        try {
            startService(i);
        } catch (Exception ignored) {
        }
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    private abstract static class SimpleSeekListener implements SeekBar.OnSeekBarChangeListener {
        @Override public void onStartTrackingTouch(SeekBar seekBar) {}
        @Override public void onStopTrackingTouch(SeekBar seekBar) {}
    }
}

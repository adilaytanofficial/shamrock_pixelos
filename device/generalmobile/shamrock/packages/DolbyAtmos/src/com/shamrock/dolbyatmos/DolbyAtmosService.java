package com.shamrock.dolbyatmos;

import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.media.audiofx.BassBoost;
import android.media.audiofx.Equalizer;
import android.media.audiofx.Virtualizer;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.util.Log;

public class DolbyAtmosService extends Service {
    private static final String TAG = "DolbyAtmos";
    static final String PREFS = "dolby_atmos";
    static final String KEY_ENABLED = "enabled";
    static final String KEY_PROFILE = "profile";
    static final String KEY_BASS = "bass";
    static final String KEY_SURROUND = "surround";
    static final String ACTION_REFRESH = "com.shamrock.dolbyatmos.REFRESH";
    static final String ACTION_TOGGLE = "com.shamrock.dolbyatmos.TOGGLE";

    private static final double[][] PROFILES = {
            {0.45, 0.20, 0.00, 0.18, 0.38},   // Dynamic
            {0.60, 0.28, 0.05, 0.15, 0.35},   // Movie
            {0.35, 0.15, 0.00, 0.16, 0.30}    // Music
    };
    private static final int[] PROFILE_BASS = {600, 720, 500};
    private static final int[] PROFILE_SURROUND = {520, 680, 460};

    private Equalizer mEqualizer;
    private BassBoost mBassBoost;
    private Virtualizer mVirtualizer;
    private final Handler mHandler = new Handler(Looper.getMainLooper());
    private int mRetryCount;
    private final Runnable mRetryRunnable = new Runnable() {
        @Override
        public void run() {
            if (mEqualizer == null && mBassBoost == null && mVirtualizer == null) {
                createEffects();
            }
            applyPreferences();
            if (mEqualizer == null && mBassBoost == null && mVirtualizer == null
                    && mRetryCount < 12) {
                mRetryCount++;
                mHandler.postDelayed(this, 5000);
            }
        }
    };

    static SharedPreferences prefs(Context context) {
        return context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    @Override
    public void onCreate() {
        super.onCreate();
        createEffects();
        applyPreferences();
        if (mEqualizer == null && mBassBoost == null && mVirtualizer == null) {
            mRetryCount = 0;
            mHandler.postDelayed(mRetryRunnable, 3000);
        }
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null) {
            String action = intent.getAction();
            SharedPreferences p = prefs(this);
            if (ACTION_TOGGLE.equals(action)) {
                p.edit().putBoolean(KEY_ENABLED, !p.getBoolean(KEY_ENABLED, true)).apply();
            } else if (intent.hasExtra(KEY_ENABLED)) {
                p.edit().putBoolean(KEY_ENABLED, intent.getBooleanExtra(KEY_ENABLED, true)).apply();
            }
            if (intent.hasExtra(KEY_PROFILE)) {
                p.edit().putInt(KEY_PROFILE, intent.getIntExtra(KEY_PROFILE, 0)).apply();
            }
            if (intent.hasExtra(KEY_BASS)) {
                p.edit().putInt(KEY_BASS, intent.getIntExtra(KEY_BASS, 60)).apply();
            }
            if (intent.hasExtra(KEY_SURROUND)) {
                p.edit().putInt(KEY_SURROUND, intent.getIntExtra(KEY_SURROUND, 60)).apply();
            }
        }
        if (mEqualizer == null && mBassBoost == null && mVirtualizer == null) {
            createEffects();
        }
        applyPreferences();
        if ((mEqualizer == null && mBassBoost == null && mVirtualizer == null)
                && mRetryCount < 12) {
            mHandler.removeCallbacks(mRetryRunnable);
            mRetryCount++;
            mHandler.postDelayed(mRetryRunnable, 5000);
        }
        return START_STICKY;
    }

    private void createEffects() {
        releaseEffects();
        try {
            mEqualizer = new Equalizer(0, 0);
        } catch (Throwable t) {
            Log.w(TAG, "Equalizer unavailable", t);
            mEqualizer = null;
        }
        try {
            mBassBoost = new BassBoost(0, 0);
        } catch (Throwable t) {
            Log.w(TAG, "BassBoost unavailable", t);
            mBassBoost = null;
        }
        try {
            mVirtualizer = new Virtualizer(0, 0);
        } catch (Throwable t) {
            Log.w(TAG, "Virtualizer unavailable", t);
            mVirtualizer = null;
        }
    }

    private void releaseEffects() {
        if (mEqualizer != null) { try { mEqualizer.release(); } catch (Throwable ignored) {} mEqualizer = null; }
        if (mBassBoost != null) { try { mBassBoost.release(); } catch (Throwable ignored) {} mBassBoost = null; }
        if (mVirtualizer != null) { try { mVirtualizer.release(); } catch (Throwable ignored) {} mVirtualizer = null; }
    }

    private static double curveAt(double[] curve, int band, int bands) {
        if (bands <= 1) return curve[0];
        double pos = (double) band * (curve.length - 1) / (bands - 1);
        int i = (int) Math.floor(pos);
        int j = Math.min(i + 1, curve.length - 1);
        double f = pos - i;
        return curve[i] * (1.0 - f) + curve[j] * f;
    }

    private void applyPreferences() {
        SharedPreferences p = prefs(this);
        boolean enabled = p.getBoolean(KEY_ENABLED, true);
        int profile = Math.max(0, Math.min(PROFILES.length - 1, p.getInt(KEY_PROFILE, 0)));
        int bass = Math.max(0, Math.min(100, p.getInt(KEY_BASS, 60)));
        int surround = Math.max(0, Math.min(100, p.getInt(KEY_SURROUND, 60)));
        double[] curve = PROFILES[profile];

        if (mEqualizer != null) {
            try {
                mEqualizer.setEnabled(false);
                short[] range = mEqualizer.getBandLevelRange();
                int bands = mEqualizer.getNumberOfBands();
                for (short b = 0; b < bands; b++) {
                    double c = curveAt(curve, b, bands);
                    int level = (int) Math.round((c >= 0 ? c * range[1] : c * -range[0]));
                    level = Math.max(range[0], Math.min(range[1], level));
                    mEqualizer.setBandLevel(b, (short) level);
                }
                mEqualizer.setEnabled(enabled);
            } catch (Throwable t) {
                Log.w(TAG, "Equalizer apply failed", t);
            }
        }
        if (mBassBoost != null) {
            try {
                mBassBoost.setEnabled(false);
                int strength = (int) ((PROFILE_BASS[profile] * (0.4 + 0.6 * bass / 100.0)));
                strength = Math.max(0, Math.min(1000, strength));
                if (mBassBoost.getStrengthSupported()) {
                    mBassBoost.setStrength((short) strength);
                }
                mBassBoost.setEnabled(enabled);
            } catch (Throwable t) {
                Log.w(TAG, "BassBoost apply failed", t);
            }
        }
        if (mVirtualizer != null) {
            try {
                mVirtualizer.setEnabled(false);
                int strength = (int) ((PROFILE_SURROUND[profile] * (0.4 + 0.6 * surround / 100.0)));
                strength = Math.max(0, Math.min(1000, strength));
                if (mVirtualizer.getStrengthSupported()) {
                    mVirtualizer.setStrength((short) strength);
                }
                mVirtualizer.setEnabled(enabled);
            } catch (Throwable t) {
                Log.w(TAG, "Virtualizer apply failed", t);
            }
        }
        Log.i(TAG, "Applied enabled=" + enabled + " profile=" + profile
                + " bass=" + bass + " surround=" + surround);
    }

    @Override
    public void onDestroy() {
        releaseEffects();
        super.onDestroy();
    }

    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }
}

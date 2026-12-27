/*
 * SPDX-License-Identifier: Apache-2.0
 */

package com.android.systemui.statusbar.phone;

import android.content.Context;
import android.os.Handler;
import android.os.HandlerThread;
import android.telephony.PhoneStateListener;
import android.telephony.ServiceState;
import android.telephony.SignalStrength;
import android.telephony.SubscriptionManager;
import android.telephony.TelephonyManager;
import android.telephony.ims.ImsMmTelManager;
import android.telephony.ims.feature.MmTelFeature;
import android.telephony.ims.stub.ImsRegistrationImplBase;

import com.android.systemui.dagger.qualifiers.Main;

import java.util.Collections;
import java.util.HashSet;
import java.util.Set;
import java.util.WeakHashMap;
import java.util.concurrent.Executor;

import javax.inject.Inject;

/**
 * Shamrock: tracks which subscriptions carry voice over LTE, so that each mobile signal icon can
 * draw its own VoLTE label.
 *
 * The state is queried, not subscribed: the vendor IMS service rebinds several times during boot
 * and a capability callback registered in that window is silently dropped.
 */
public class VolteIconController {
    private static final long POLL_MS = 30_000;
    private static final long SETTLE_MS = 2_000;

    /** Main thread only. */
    private static final Set<Integer> sVolteSubs = new HashSet<>();
    private static final Set<Runnable> sListeners =
            Collections.newSetFromMap(new WeakHashMap<Runnable, Boolean>());

    private final Context mContext;
    private final Executor mExecutor;
    private final Runnable mRefresh = this::refresh;
    private Handler mWorker;
    private boolean mPending;

    @Inject
    public VolteIconController(Context context, @Main Executor executor) {
        mContext = context;
        mExecutor = executor;
    }

    /** Main thread. The listener is held weakly. */
    public static void addListener(Runnable listener) {
        sListeners.add(listener);
    }

    /** Main thread. */
    public static boolean isVolte(int subId) {
        return sVolteSubs.contains(subId);
    }

    public void init() {
        HandlerThread thread = new HandlerThread("volte-icon");
        thread.start();
        mWorker = new Handler(thread.getLooper());
        mContext.getSystemService(TelephonyManager.class).listen(new PhoneStateListener() {
            @Override
            public void onServiceStateChanged(ServiceState state) {
                schedule();
            }

            @Override
            public void onSignalStrengthsChanged(SignalStrength strength) {
                schedule();
            }
        }, PhoneStateListener.LISTEN_SERVICE_STATE | PhoneStateListener.LISTEN_SIGNAL_STRENGTHS);
        mWorker.post(mRefresh);
    }

    /** Refreshes soon; events that arrive while one is pending are folded into it. */
    private synchronized void schedule() {
        if (mPending) {
            return;
        }
        mPending = true;
        mWorker.removeCallbacks(mRefresh);
        mWorker.postDelayed(mRefresh, SETTLE_MS);
    }

    private void refresh() {
        synchronized (this) {
            mPending = false;
        }
        final Set<Integer> volte = new HashSet<>();
        for (int slot = 0; slot < 2; slot++) {
            final int[] ids = SubscriptionManager.getSubId(slot);
            if (ids == null || ids.length == 0
                    || !SubscriptionManager.isValidSubscriptionId(ids[0])) {
                continue;
            }
            try {
                if (ImsMmTelManager.createForSubscriptionId(ids[0]).isAvailable(
                        MmTelFeature.MmTelCapabilities.CAPABILITY_TYPE_VOICE,
                        ImsRegistrationImplBase.REGISTRATION_TECH_LTE)) {
                    volte.add(ids[0]);
                }
            } catch (RuntimeException e) {
                // The IMS service is not up yet; the next poll asks again.
            }
        }
        mExecutor.execute(() -> {
            sVolteSubs.clear();
            sVolteSubs.addAll(volte);
            for (Runnable listener : new HashSet<>(sListeners)) {
                listener.run();
            }
        });
        mWorker.removeCallbacks(mRefresh);
        mWorker.postDelayed(mRefresh, POLL_MS);
    }
}

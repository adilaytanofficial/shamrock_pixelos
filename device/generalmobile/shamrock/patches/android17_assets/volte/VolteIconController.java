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

import com.android.systemui.R;
import com.android.systemui.dagger.qualifiers.Main;

import java.util.concurrent.Executor;

import javax.inject.Inject;

/**
 * Shamrock: status bar icon shown while voice calls go over LTE (VoLTE).
 *
 * The state is queried, not subscribed: the vendor IMS service rebinds several times during boot
 * and a capability callback registered in that window is silently dropped.
 */
public class VolteIconController {
    private static final long POLL_MS = 30_000;
    private static final long SETTLE_MS = 2_000;

    private final Context mContext;
    private final StatusBarIconController mIconController;
    private final Executor mExecutor;
    private final String mSlot;
    private final Runnable mRefresh = this::refresh;
    private Handler mWorker;
    private boolean mPending;

    @Inject
    public VolteIconController(Context context, StatusBarIconController iconController,
            @Main Executor executor) {
        mContext = context;
        mIconController = iconController;
        mExecutor = executor;
        // The CDMA roaming indicator slot is unused and sits next to the signal bars.
        mSlot = context.getResources().getString(
                com.android.internal.R.string.status_bar_cdma_eri);
    }

    public void init() {
        mIconController.setIcon(mSlot, R.drawable.stat_sys_volte, "VoLTE");
        mIconController.setIconVisibility(mSlot, false);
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
        boolean volte = false;
        final int subId = SubscriptionManager.getDefaultVoiceSubscriptionId();
        if (SubscriptionManager.isValidSubscriptionId(subId)) {
            try {
                volte = ImsMmTelManager.createForSubscriptionId(subId).isAvailable(
                        MmTelFeature.MmTelCapabilities.CAPABILITY_TYPE_VOICE,
                        ImsRegistrationImplBase.REGISTRATION_TECH_LTE);
            } catch (RuntimeException e) {
                // The IMS service is not up yet; the next poll asks again.
            }
        }
        final boolean visible = volte;
        mExecutor.execute(() -> mIconController.setIconVisibility(mSlot, visible));
        mWorker.removeCallbacks(mRefresh);
        mWorker.postDelayed(mRefresh, POLL_MS);
    }
}

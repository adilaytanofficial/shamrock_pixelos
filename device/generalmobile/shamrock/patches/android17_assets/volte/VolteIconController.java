/*
 * SPDX-License-Identifier: Apache-2.0
 */

package com.android.systemui.statusbar.phone;

import android.content.Context;
import android.os.Handler;
import android.telephony.SubscriptionManager;
import android.telephony.ims.ImsException;
import android.telephony.ims.ImsMmTelManager;
import android.telephony.ims.feature.MmTelFeature;
import android.util.Log;

import com.android.systemui.R;
import com.android.systemui.dagger.qualifiers.Main;

import java.util.concurrent.Executor;

import javax.inject.Inject;

/** Shamrock: status bar icon shown while voice calls go over LTE (VoLTE). */
public class VolteIconController {
    private static final String TAG = "VolteIconController";
    private static final long RETRY_MS = 10_000;

    private final Context mContext;
    private final StatusBarIconController mIconController;
    private final Executor mExecutor;
    private final Handler mHandler = new Handler();
    private final String mSlot;
    private final Runnable mRegister = this::register;

    private int mSubId = SubscriptionManager.INVALID_SUBSCRIPTION_ID;
    private ImsMmTelManager mManager;
    private ImsMmTelManager.CapabilityCallback mCallback;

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
        mContext.getSystemService(SubscriptionManager.class).addOnSubscriptionsChangedListener(
                mExecutor, new SubscriptionManager.OnSubscriptionsChangedListener() {
                    @Override
                    public void onSubscriptionsChanged() {
                        register();
                    }
                });
    }

    private void register() {
        mHandler.removeCallbacks(mRegister);
        final int subId = SubscriptionManager.getDefaultVoiceSubscriptionId();
        if (subId == mSubId && mCallback != null) {
            return;
        }
        unregister();
        if (!SubscriptionManager.isValidSubscriptionId(subId)) {
            return;
        }
        final ImsMmTelManager manager = ImsMmTelManager.createForSubscriptionId(subId);
        final ImsMmTelManager.CapabilityCallback callback =
                new ImsMmTelManager.CapabilityCallback() {
                    @Override
                    public void onCapabilitiesStatusChanged(
                            MmTelFeature.MmTelCapabilities capabilities) {
                        mIconController.setIconVisibility(mSlot, capabilities.isCapable(
                                MmTelFeature.MmTelCapabilities.CAPABILITY_TYPE_VOICE));
                    }
                };
        try {
            manager.registerMmTelCapabilityCallback(mExecutor, callback);
            mManager = manager;
            mCallback = callback;
            mSubId = subId;
        } catch (ImsException | RuntimeException e) {
            // The IMS service is not up yet.
            Log.w(TAG, "IMS callback not registered: " + e.getMessage());
            mHandler.postDelayed(mRegister, RETRY_MS);
        }
    }

    private void unregister() {
        mIconController.setIconVisibility(mSlot, false);
        if (mManager != null) {
            try {
                mManager.unregisterMmTelCapabilityCallback(mCallback);
            } catch (RuntimeException e) {
                Log.w(TAG, "IMS callback not unregistered: " + e.getMessage());
            }
        }
        mManager = null;
        mCallback = null;
        mSubId = SubscriptionManager.INVALID_SUBSCRIPTION_ID;
    }
}

/*
 * Copyright (C) 2019 The Android Open Source Project
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *      http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package com.android.settings.applications;

import android.content.Context;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.content.pm.UserInfo;
import android.os.UserHandle;
import android.os.UserManager;

import androidx.preference.Preference;

import com.android.settings.R;
import com.android.settings.core.BasePreferenceController;
import com.android.settingslib.utils.ThreadUtils;

import java.util.HashSet;
import java.util.Set;

/** Shamrock: the "All apps" row with the number of installed apps. */
public class AllAppsInfoPreferenceController extends BasePreferenceController {

    /** Last result, shown at once while a fresh count runs. */
    private static int sLastCount = -1;

    public AllAppsInfoPreferenceController(Context context, String key) {
        super(context, key);
    }

    @Override
    public int getAvailabilityStatus() {
        return AVAILABLE;
    }

    @Override
    public void updateState(Preference preference) {
        preference.setSummary(sLastCount < 0 ? " " : summary(sLastCount));
        ThreadUtils.postOnBackgroundThread(() -> {
            final int count = countInstalledApps();
            ThreadUtils.postOnMainThread(() -> {
                sLastCount = count;
                preference.setSummary(summary(count));
            });
        });
    }

    private CharSequence summary(int count) {
        return mContext.getString(R.string.apps_summary, count);
    }

    /** Same rule as InstalledAppCounter, without one launcher query per system app. */
    private int countInstalledApps() {
        final PackageManager pm = mContext.getPackageManager();
        final UserManager um = mContext.getSystemService(UserManager.class);
        final Intent launcher = new Intent(Intent.ACTION_MAIN)
                .addCategory(Intent.CATEGORY_LAUNCHER);
        int count = 0;
        for (UserInfo user : um.getProfiles(UserHandle.myUserId())) {
            final Set<String> launchable = new HashSet<>();
            for (ResolveInfo info : pm.queryIntentActivitiesAsUser(launcher,
                    PackageManager.GET_DISABLED_COMPONENTS
                            | PackageManager.MATCH_DIRECT_BOOT_AWARE
                            | PackageManager.MATCH_DIRECT_BOOT_UNAWARE,
                    user.id)) {
                launchable.add(info.activityInfo.packageName);
            }
            for (ApplicationInfo app : pm.getInstalledApplicationsAsUser(
                    PackageManager.GET_DISABLED_COMPONENTS
                            | PackageManager.GET_DISABLED_UNTIL_USED_COMPONENTS
                            | (user.isAdmin() ? PackageManager.MATCH_ANY_USER : 0),
                    user.id)) {
                if ((app.flags & ApplicationInfo.FLAG_UPDATED_SYSTEM_APP) != 0
                        || (app.flags & ApplicationInfo.FLAG_SYSTEM) == 0
                        || launchable.contains(app.packageName)) {
                    count++;
                }
            }
        }
        return count;
    }
}

#!/usr/bin/env python3
"""Apply the split-classloader linker namespace fix to the local framework tree.

Product/system apps with isolated splits (Chrome, Velvet, GMS, ...) load native
libraries from their APK paths. Android 11 creates lazy namespaces without any
permitted paths for split classloaders; this patch passes the base app's
bundled/permitted paths to split classloaders as well.

The repository is restricted to device/, vendor/ and kernel/, so this keep-out
patch lives in device/ and is applied automatically from device.mk before the
framework Java compile step.
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))


def patch_file(rel_path, replacements, required, label):
    path = os.path.join(ROOT, rel_path)
    if not os.path.isfile(path):
        print(f"[shamrock-fw] ERROR: missing {rel_path}", file=sys.stderr)
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        data = f.read()
    changed = False
    for old, new in replacements:
        if old in data:
            data = data.replace(old, new, 1)
            changed = True
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        print(f"[shamrock-fw] patched {label}", file=sys.stderr)
    for marker in required:
        if marker not in data:
            print(f"[shamrock-fw] ERROR: {label} missing expected marker: {marker}",
                  file=sys.stderr)
            sys.exit(1)


LOADED_APK = "frameworks/base/core/java/android/app/LoadedApk.java"
patch_file(
    LOADED_APK,
    [
        (
            "    private ClassLoader mDefaultClassLoader;\n"
            "    private final boolean mSecurityViolation;",
            "    private ClassLoader mDefaultClassLoader;\n"
            "    private boolean mIsBundledApp;\n"
            "    private String mLibrarySearchPath;\n"
            "    private String mLibraryPermittedPath;\n"
            "    private final boolean mSecurityViolation;",
        ),
        (
            "            mCachedClassLoaders[splitIdx] = ApplicationLoaders.getDefault().getClassLoader(\n"
            "                    mSplitAppDirs[splitIdx - 1], getTargetSdkVersion(), false, null, null, parent,\n"
            "                    mSplitClassLoaderNames[splitIdx - 1]);",
            "            mCachedClassLoaders[splitIdx] = ApplicationLoaders.getDefault().getClassLoader(\n"
            "                    mSplitAppDirs[splitIdx - 1], getTargetSdkVersion(), mIsBundledApp,\n"
            "                    mLibrarySearchPath, mLibraryPermittedPath, parent,\n"
            "                    mSplitClassLoaderNames[splitIdx - 1]);",
        ),
        (
            "        final String librarySearchPath = TextUtils.join(File.pathSeparator, libPaths);\n"
            "\n"
            "        if (mActivityThread != null) {",
            "        final String librarySearchPath = TextUtils.join(File.pathSeparator, libPaths);\n"
            "        mIsBundledApp = isBundledApp;\n"
            "        mLibrarySearchPath = librarySearchPath;\n"
            "        mLibraryPermittedPath = libraryPermittedPath;\n"
            "\n"
            "        if (mActivityThread != null) {",
        ),
    ],
    ["mIsBundledApp", "mLibraryPermittedPath", "mLibrarySearchPath"],
    "LoadedApk",
)

APP_LOADERS = "frameworks/base/core/java/android/app/ApplicationLoaders.java"
patch_file(
    APP_LOADERS,
    [
        (
            "            Trace.traceBegin(Trace.TRACE_TAG_ACTIVITY_MANAGER, zip);\n"
            "            ClassLoader loader = ClassLoaderFactory.createClassLoader(\n"
            "                    zip, null, parent, classLoaderName, sharedLibraries);\n"
            "            Trace.traceEnd(Trace.TRACE_TAG_ACTIVITY_MANAGER);\n"
            "            return loader;",
            "            Trace.traceBegin(Trace.TRACE_TAG_ACTIVITY_MANAGER, zip);\n"
            "            ClassLoader loader = ClassLoaderFactory.createClassLoader(\n"
            "                    zip, librarySearchPath, libraryPermittedPath, parent,\n"
            "                    targetSdkVersion, isBundled, classLoaderName, sharedLibraries);\n"
            "            Trace.traceEnd(Trace.TRACE_TAG_ACTIVITY_MANAGER);\n"
            "            return loader;",
        ),
    ],
    ["zip, librarySearchPath, libraryPermittedPath, parent,"],
    "ApplicationLoaders",
)


SETTINGS_PROVIDER = "frameworks/base/core/java/android/provider/Settings.java"
patch_file(
    SETTINGS_PROVIDER,
    [
        (
            "        public static final int SHOW_ROTATION_SUGGESTIONS_DEFAULT =\n"
            "                SHOW_ROTATION_SUGGESTIONS_ENABLED;",
            "        public static final int SHOW_ROTATION_SUGGESTIONS_DEFAULT =\n"
            "                SHOW_ROTATION_SUGGESTIONS_DISABLED;",
        ),
    ],
    ["public static final int SHOW_ROTATION_SUGGESTIONS_DEFAULT =\n"
     "                SHOW_ROTATION_SUGGESTIONS_DISABLED;"],
    "Settings rotation suggestion default",
)


# Sync updated prebuilt base APKs into vendor/gapps sources (item 12)
$(shell /bin/bash $(LOCAL_PATH)/prebuilt/updated_apps/prepare.sh)
# Keep the split-classloader linker namespace fix in the local framework tree
$(shell python3 $(LOCAL_PATH)/patches/apply_framework_patches.py)
# Remove the Settings homepage suggestion/contextual card area (item 12)
$(shell python3 $(LOCAL_PATH)/patches/apply_settings_patches.py)
$(shell python3 $(LOCAL_PATH)/patches/apply_audio_patches.py)
$(shell python3 $(LOCAL_PATH)/patches/apply_external_apps_patches.py)
# Android 17 variable Roboto system fonts
$(shell python3 $(LOCAL_PATH)/patches/apply_font_patches.py)
$(shell python3 $(LOCAL_PATH)/patches/apply_android17_patches.py)
$(shell python3 $(LOCAL_PATH)/patches/apply_reboot_nav_patches.py)
$(shell python3 $(LOCAL_PATH)/patches/apply_telephony_patches.py)
$(shell python3 $(LOCAL_PATH)/patches/apply_media_patches.py)

# Do not pull the old GApps GalleryGo APPS module via its Gallery2 override;
# the updated GalleryGo base is installed as a prebuilt ETC module instead.
PRODUCT_PACKAGES -= Gallery2
PRODUCT_PACKAGES -= Camera2

# Widevine (VNDK 27 protobuf lite) and DPM (strdup8to16/strndup16to8) compat shims
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/prebuilt/protobuf27/lib64/libwvprotobuf-lite.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libwvprotobuf-lite.so \
    $(LOCAL_PATH)/prebuilt/dpm/libdpmcompat.so:$(TARGET_COPY_OUT_PRODUCT)/lib64/libdpmcompat.so

# Native libraries for extractNativeLibs=true updated app prebuilts (GalleryGo / Recorder)
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/prebuilt/updated_apps/Gallery_com.google.android.apps.photosgo/extracted/lib/arm64/libnative.so:$(TARGET_COPY_OUT_PRODUCT)/app/GalleryGo/lib/arm64/libnative.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libAppDataSearch.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libAppDataSearch.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libandroidx.graphics.path.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libandroidx.graphics.path.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libc2pajni.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libc2pajni.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libdatastore_shared_counter.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libdatastore_shared_counter.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libdeepclu_jni.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libdeepclu_jni.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libicing.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libicing.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libnouns_extractor_jni.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libnouns_extractor_jni.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libpairipcore.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libpairipcore.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libresampler.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libresampler.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libsynonym_table_jni.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libsynonym_table_jni.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libtags_extractor_jni.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libtags_extractor_jni.so \
    $(LOCAL_PATH)/prebuilt/updated_apps/Recorder_com.google.android.apps.recorder/extracted/lib/arm64/libtensorflowlite_jni.so:$(TARGET_COPY_OUT_PRODUCT)/priv-app/RecorderPrebuilt/lib/arm64/libtensorflowlite_jni.so

# Screen density
PRODUCT_AAPT_PREF_CONFIG := xxhdpi
PRODUCT_AAPT_CONFIG := normal

# Boot animation
TARGET_SCREEN_HEIGHT := 1920
TARGET_SCREEN_WIDTH := 1080
TARGET_BOOT_ANIMATION_RES := 1080
TARGET_BOOTANIMATION_HALF_RES := true
TARGET_BOOTANIMATION_MULTITHREAD_DECODE := true
TARGET_BOOTANIMATION_PRELOAD := true
TARGET_BOOTANIMATION_TEXTURE_CACHE := true

# disable traced by default
PRODUCT_PROPERTY_OVERRIDES += \
     persist.traced.enable=false

# Keep native panel resolution 1080x1920 @ 320 dpi so splash and
# boot animation render 1:1 without being cropped/scaled.

# Use LineageOS NotoColorEmoji instead of AOSP emoji font
PRODUCT_PACKAGES -= NotoColorEmoji.ttf
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/prebuilt/fonts/NotoColorEmoji.ttf:$(TARGET_COPY_OUT_SYSTEM)/fonts/NotoColorEmoji.ttf

# Keep original PixelOS app icons, scaled to the LOS 88px icon size
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/prebuilt/etc/shamrock-icons.sql:$(TARGET_COPY_OUT_VENDOR)/etc/shamrock-icons.sql

# Debug: allow adb without RSA authorization (LOS parity)
PRODUCT_DEFAULT_PROPERTY_OVERRIDES += ro.adb.secure=0

PRODUCT_SYSTEM_SERVER_COMPILER_FILTER := speed-profile
PRODUCT_ALWAYS_PREOPT_EXTRACTED_APK := true

PRODUCT_USE_PROFILE_FOR_BOOT_IMAGE := true
PRODUCT_DEX_PREOPT_BOOT_IMAGE_PROFILE_LOCATION := frameworks/base/config/boot-image-profile.txt

PRODUCT_ART_TARGET_INCLUDE_DEBUG_BUILD := false
PRODUCT_MINIMIZE_JAVA_DEBUG_INFO := true
PRODUCT_DISABLE_SCUDO := true

PRODUCT_DEFAULT_DEV_CERTIFICATE := $(LOCAL_PATH)/keys/releasekey
PRODUCT_OTA_PUBLIC_KEYS := $(LOCAL_PATH)/keys/releasekey.x509.pem

# IRQ
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/msm_irqbalance.conf:$(TARGET_COPY_OUT_VENDOR)/etc/msm_irqbalance.conf \
    $(LOCAL_PATH)/configs/msm_irqbalance_little_big.conf:$(TARGET_COPY_OUT_VENDOR)/etc/msm_irqbalance_little_big.conf

# IRSC
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/sec_config:$(TARGET_COPY_OUT_VENDOR)/etc/sec_config

# Keylayout
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/keylayout/gpio-keys.kl:$(TARGET_COPY_OUT_VENDOR)/usr/keylayout/gpio-keys.kl \

# Overlays
DEVICE_PACKAGE_OVERLAYS += \
    $(LOCAL_PATH)/overlay

# RRO (Runtime Resource Overlay)
PRODUCT_ENFORCE_RRO_TARGETS := \
    framework-res

# Poco/Settings theme overlays for Google Settings Intelligence Rules,
# GMS Google Settings (Cross-device, Quick Share, Chromebook) and Android Auto (Gearhead)
# Android 11 rejects APKs in PRODUCT_COPY_FILES; modules are defined in Android.mk.
PRODUCT_PACKAGES += \
    ShamrockRulesOverlay \
    ShamrockGmsOverlay \
    ShamrockGearheadOverlay \
    ShamrockCameraLabelOverlay \
    ShamrockFilesLabelOverlay \
    ShamrockBackIconOverlay \
    ShamrockSetupWizardOverlay \
    ShamrockPixelSetupWizardOverlay \
    ShamrockSoundPickerOverlay \
    ShamrockCalculatorOverlay \
    ShamrockTelephonyOverlay \
    ShamrockIconsOverlay \
    ShamrockSettingsIconsOverlay \
    ShamrockSystemUIIconsOverlay \
    ShamrockWellbeingOverlay

#Soong
PRODUCT_BOARD_PLATFORM := msm8952
PRODUCT_USES_QCOM_HARDWARE := true

# Permissions
PRODUCT_COPY_FILES += \
    external/ant-wireless/antradio-library/com.dsi.ant.antradio_library.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/com.dsi.ant.antradio_library.xml \
    frameworks/native/data/etc/android.hardware.audio.low_latency.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.audio.low_latency.xml \
    frameworks/native/data/etc/android.hardware.audio.pro.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.audio.pro.xml \
    frameworks/native/data/etc/android.hardware.bluetooth.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.bluetooth.xml \
    frameworks/native/data/etc/android.hardware.bluetooth_le.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.bluetooth_le.xml \
    frameworks/native/data/etc/android.hardware.camera.flash-autofocus.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.camera.flash-autofocus.xml \
    frameworks/native/data/etc/android.hardware.camera.front.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.camera.front.xml \
    frameworks/native/data/etc/android.hardware.camera.full.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.camera.full.xml \
    frameworks/native/data/etc/android.hardware.camera.raw.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.camera.raw.xml \
    frameworks/native/data/etc/android.hardware.location.gps.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.location.gps.xml \
    frameworks/native/data/etc/android.hardware.sensor.light.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.light.xml \
    frameworks/native/data/etc/android.hardware.sensor.proximity.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.sensor.proximity.xml \
    frameworks/native/data/etc/android.hardware.telephony.cdma.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.telephony.cdma.xml \
    frameworks/native/data/etc/android.hardware.telephony.gsm.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.telephony.gsm.xml \
    frameworks/native/data/etc/android.hardware.telephony.ims.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.telephony.ims.xml \
    frameworks/native/data/etc/android.hardware.touchscreen.multitouch.jazzhand.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.touchscreen.multitouch.jazzhand.xml \
    frameworks/native/data/etc/android.hardware.usb.accessory.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.usb.accessory.xml \
    frameworks/native/data/etc/android.hardware.usb.host.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.usb.host.xml \
    frameworks/native/data/etc/android.hardware.vulkan.level-0.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.vulkan.level-0.xml \
    frameworks/native/data/etc/android.hardware.vulkan.version-1_0_3.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.vulkan.version-1_0_3.xml \
    frameworks/native/data/etc/android.hardware.wifi.direct.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.wifi.direct.xml \
    frameworks/native/data/etc/android.hardware.wifi.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.wifi.xml \
    frameworks/native/data/etc/android.software.sip.voip.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.software.sip.voip.xml \
    frameworks/native/data/etc/handheld_core_hardware.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/handheld_core_hardware.xml \

# ANT
PRODUCT_PACKAGES += \
    AntHalService \
    com.dsi.ant.antradio_library \
    libantradio

# Authsecret
PRODUCT_PACKAGES += \
	android.hardware.authsecret@1.0 \
	android.hardware.authsecret@1.0-service

# Audio
PRODUCT_PACKAGES += \
    android.hardware.audio@2.0-impl \
    android.hardware.audio@2.0-service \
    android.hardware.audio@5.0 \
    android.hardware.audio@5.0-impl \
    android.hardware.audio.common@5.0 \
    android.hardware.audio.common@5.0-util \
    android.hardware.audio.effect@5.0 \
    android.hardware.audio.effect@5.0-impl \
    android.hardware.soundtrigger@2.2-impl \
    android.hardware.soundtrigger@2.0-service.shamrock \
    audio.primary.msm8952 \
    audio.a2dp.default \
    audio.r_submix.default \
    audio.usb.default \
    libaudio-resampler \
    libqcomvisualizer \
    libqcomvoiceprocessing \
    libtinycompress \
    libtinyxml \
    tinymix

# Audio configuration
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/audio/audio_tuning_mixer.txt:$(TARGET_COPY_OUT_VENDOR)/etc/audio_tuning_mixer.txt \
    $(LOCAL_PATH)/configs/audio/mixer_paths_mtp.xml:$(TARGET_COPY_OUT_VENDOR)/etc/mixer_paths_mtp.xml \
    $(LOCAL_PATH)/configs/audio/audio_effects.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_effects.xml \
    $(LOCAL_PATH)/configs/audio/audio_policy.conf:$(TARGET_COPY_OUT_VENDOR)/etc/audio_policy.conf \
    $(LOCAL_PATH)/configs/audio/audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_policy_configuration.xml \
    $(LOCAL_PATH)/configs/audio/audio_output_policy.conf:$(TARGET_COPY_OUT_VENDOR)/etc/audio_output_policy.conf \
    $(LOCAL_PATH)/configs/audio/audio_platform_info.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_platform_info.xml \
    $(LOCAL_PATH)/configs/audio/audio_platform_info_extcodec.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_platform_info_extcodec.xml \
    $(LOCAL_PATH)/configs/audio/sound_trigger_mixer_paths.xml:$(TARGET_COPY_OUT_VENDOR)/etc/sound_trigger_mixer_paths.xml \
    $(LOCAL_PATH)/configs/audio/sound_trigger_platform_info.xml:$(TARGET_COPY_OUT_VENDOR)/etc/sound_trigger_platform_info.xml

# XML Audio configuration
PRODUCT_COPY_FILES += \
    frameworks/av/services/audiopolicy/config/a2dp_audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/a2dp_audio_policy_configuration.xml \
    frameworks/av/services/audiopolicy/config/audio_policy_volumes.xml:$(TARGET_COPY_OUT_VENDOR)/etc/audio_policy_volumes.xml \
    frameworks/av/services/audiopolicy/config/default_volume_tables.xml:$(TARGET_COPY_OUT_VENDOR)/etc/default_volume_tables.xml \
    frameworks/av/services/audiopolicy/config/r_submix_audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/r_submix_audio_policy_configuration.xml \
    frameworks/av/services/audiopolicy/config/usb_audio_policy_configuration.xml:$(TARGET_COPY_OUT_VENDOR)/etc/usb_audio_policy_configuration.xml

# Bluetooth
PRODUCT_PACKAGES += \
    libbt-vendor \
    libbthost_if

# Dolby Atmos control app/service
PRODUCT_PACKAGES += \
    DolbyAtmos

# Pixel Buds removed from ROM
PRODUCT_PACKAGES -= \
    MaestroPrebuilt

# Camera
PRODUCT_PACKAGES += \
    CameraGo \
    CameraGoIconOverlay \
    android.hardware.camera.common@1.0 \
    android.hardware.camera.provider@2.4-impl \
    android.hardware.camera.provider@2.4-service \
    android.hardware.camera.provider@2.5 \
    libmm-qcamera \
    libqomx_core

# Configstore
PRODUCT_PACKAGES += \
    android.hardware.configstore@1.1-service

# GNSS
PRODUCT_PACKAGES += \
    android.hardware.gnss@2.0-service

# Display
PRODUCT_PACKAGES += \
    android.hardware.graphics.allocator@2.0-impl \
    android.hardware.graphics.composer@2.1-impl \
    android.hardware.graphics.composer@2.1-service \
    android.hardware.graphics.mapper@2.0-impl-2.1 \
    android.hardware.memtrack@1.0-impl \
    android.hardware.memtrack@1.0-service \
    libbfqio \
    libtinyxml

# Display: validated 64-bit/32-bit QCOM display stack (LOS HWC + fixed gralloc,
# allocator/mapper impls and qdutils/memalloc/qdMetaData/qservice).
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/prebuilt/display/lib64/hw/gralloc.msm8952.so:$(TARGET_COPY_OUT_VENDOR)/lib64/hw/gralloc.msm8952.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/hw/hwcomposer.msm8952.so:$(TARGET_COPY_OUT_VENDOR)/lib64/hw/hwcomposer.msm8952.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/hw/memtrack.msm8952.so:$(TARGET_COPY_OUT_VENDOR)/lib64/hw/memtrack.msm8952.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/hw/android.hardware.graphics.allocator@2.0-impl.so:$(TARGET_COPY_OUT_VENDOR)/lib64/hw/android.hardware.graphics.allocator@2.0-impl.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/hw/android.hardware.graphics.mapper@2.0-impl-2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/hw/android.hardware.graphics.mapper@2.0-impl-2.1.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/libdisplayconfig.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libdisplayconfig.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/libhdmi.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhdmi.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/libmemalloc.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libmemalloc.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/liboverlay.so:$(TARGET_COPY_OUT_VENDOR)/lib64/liboverlay.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/libqdMetaData.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libqdMetaData.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/libqdutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libqdutils.so \
    $(LOCAL_PATH)/prebuilt/display/lib64/libqservice.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libqservice.so \
    $(LOCAL_PATH)/prebuilt/display/lib/hw/gralloc.msm8952.so:$(TARGET_COPY_OUT_VENDOR)/lib/hw/gralloc.msm8952.so \
    $(LOCAL_PATH)/prebuilt/display/lib/hw/hwcomposer.msm8952.so:$(TARGET_COPY_OUT_VENDOR)/lib/hw/hwcomposer.msm8952.so \
    $(LOCAL_PATH)/prebuilt/display/lib/hw/android.hardware.graphics.allocator@2.0-impl.so:$(TARGET_COPY_OUT_VENDOR)/lib/hw/android.hardware.graphics.allocator@2.0-impl.so \
    $(LOCAL_PATH)/prebuilt/display/lib/hw/android.hardware.graphics.mapper@2.0-impl-2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/hw/android.hardware.graphics.mapper@2.0-impl-2.1.so \
    $(LOCAL_PATH)/prebuilt/display/lib/libdisplayconfig.so:$(TARGET_COPY_OUT_VENDOR)/lib/libdisplayconfig.so \
    $(LOCAL_PATH)/prebuilt/display/lib/libhdmi.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhdmi.so \
    $(LOCAL_PATH)/prebuilt/display/lib/libmemalloc.so:$(TARGET_COPY_OUT_VENDOR)/lib/libmemalloc.so \
    $(LOCAL_PATH)/prebuilt/display/lib/liboverlay.so:$(TARGET_COPY_OUT_VENDOR)/lib/liboverlay.so \
    $(LOCAL_PATH)/prebuilt/display/lib/libqdMetaData.so:$(TARGET_COPY_OUT_VENDOR)/lib/libqdMetaData.so \
    $(LOCAL_PATH)/prebuilt/display/lib/libqdutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libqdutils.so \
    $(LOCAL_PATH)/prebuilt/display/lib/libqservice.so:$(TARGET_COPY_OUT_VENDOR)/lib/libqservice.so \
    $(LOCAL_PATH)/prebuilt/hal/bin/android.hardware.graphics.allocator@2.0-service:$(TARGET_COPY_OUT_VENDOR)/bin/hw/android.hardware.graphics.allocator@2.0-service \
    $(LOCAL_PATH)/prebuilt/etc/init/android.hardware.graphics.allocator@2.0-service.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/android.hardware.graphics.allocator@2.0-service.rc \
    $(LOCAL_PATH)/prebuilt/bin/shamrock-kmsg.sh:$(TARGET_COPY_OUT_VENDOR)/bin/shamrock-kmsg.sh \
    $(LOCAL_PATH)/prebuilt/etc/init/shamrock-kmsg.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/shamrock-kmsg.rc \
    $(LOCAL_PATH)/prebuilt/hal/lib64/libhwbinder.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhwbinder.so \
    $(LOCAL_PATH)/prebuilt/hal/lib64/libhidlbase.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhidlbase.so \
    $(LOCAL_PATH)/prebuilt/hal/lib64/libminijail.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libminijail.so \
    $(LOCAL_PATH)/prebuilt/hal/lib/libhwbinder.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhwbinder.so \
    $(LOCAL_PATH)/prebuilt/hal/lib/libhidlbase.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhidlbase.so \
    $(LOCAL_PATH)/prebuilt/hal/lib/libminijail.so:$(TARGET_COPY_OUT_VENDOR)/lib/libminijail.so \
    $(LOCAL_PATH)/prebuilt/bin/shamrock-warmup.sh:$(TARGET_COPY_OUT_VENDOR)/bin/shamrock-warmup.sh \
    $(LOCAL_PATH)/prebuilt/etc/init/shamrock-warmup.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/shamrock-warmup.rc \
    $(LOCAL_PATH)/prebuilt/hal/bin/wpa_supplicant:$(TARGET_COPY_OUT_VENDOR)/bin/hw/wpa_supplicant \
    $(LOCAL_PATH)/prebuilt/vendor/lib64/libbfqio.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libbfqio.so \
    $(LOCAL_PATH)/prebuilt/vendor/lib64/libscale.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libscale.so \
    $(LOCAL_PATH)/prebuilt/vendor/lib64/libsdmcore.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libsdmcore.so \
    $(LOCAL_PATH)/prebuilt/vendor/lib64/libgpustats.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libgpustats.so \
    $(LOCAL_PATH)/prebuilt/vendor/lib64/libsdm-disp-vndapis.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libsdm-disp-vndapis.so \
    $(LOCAL_PATH)/prebuilt/vendor/lib/libbfqio.so:$(TARGET_COPY_OUT_VENDOR)/lib/libbfqio.so

# DRM
PRODUCT_PACKAGES += \
    android.hardware.drm@1.0-impl \
    android.hardware.drm@1.0-service \
    android.hardware.drm@1.2-service.clearkey

# Fwk-detect
PRODUCT_PACKAGES += \
    libqti_vndfwk_detect \
    libqti_vndfwk_detect.vendor

# Gatekeeper HAL
PRODUCT_PACKAGES += \
    android.hardware.gatekeeper@1.0-impl \
    android.hardware.gatekeeper@1.0-service

# GPS
PRODUCT_PACKAGES += \
    libcurl

PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/gps/flp.conf:$(TARGET_COPY_OUT_VENDOR)/etc/flp.conf \
    $(LOCAL_PATH)/configs/gps/gps.conf:$(TARGET_COPY_OUT_VENDOR)/etc/gps.conf \
    $(LOCAL_PATH)/configs/gps/izat.conf:$(TARGET_COPY_OUT_VENDOR)/etc/izat.conf \
    $(LOCAL_PATH)/configs/gps/lowi.conf:$(TARGET_COPY_OUT_VENDOR)/etc/lowi.conf \
    $(LOCAL_PATH)/configs/gps/sap.conf:$(TARGET_COPY_OUT_VENDOR)/etc/sap.conf \
    $(LOCAL_PATH)/configs/gps/xtwifi.conf:$(TARGET_COPY_OUT_VENDOR)/etc/xtwifi.conf

# Health HAL
PRODUCT_PACKAGES += \
    android.hardware.health@2.0-impl \
    android.hardware.health@2.0-service

# Keymaster HAL
PRODUCT_PACKAGES += \
    android.hardware.keymaster@3.0-impl \
    android.hardware.keymaster@3.0-service

# Lights
PRODUCT_PACKAGES += \
    android.hardware.light@2.0-service.device

# HW crypto
PRODUCT_PACKAGES += \
    vendor.qti.hardware.cryptfshw@1.0-service-qti.qsee

# Media
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/media/media_codecs.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs.xml \
    $(LOCAL_PATH)/configs/media/media_codecs_performance.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_performance.xml \
    $(LOCAL_PATH)/configs/media/media_profiles_V1_0.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_profiles_V1_0.xml \
    frameworks/av/media/libstagefright/data/media_codecs_google_audio.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_google_audio.xml \
    frameworks/av/media/libstagefright/data/media_codecs_google_telephony.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_google_telephony.xml \
    frameworks/av/media/libstagefright/data/media_codecs_google_video.xml:$(TARGET_COPY_OUT_VENDOR)/etc/media_codecs_google_video.xml

# Netutils
PRODUCT_PACKAGES += \
    netutils-wrapper-1.0 \
    android.system.net.netd@1.0 \
    libandroid_net

# IPv6
PRODUCT_PACKAGES += \
    ebtables \
    ethertypes \
    libebtc

# OMX
PRODUCT_PACKAGES += \
    libc2dcolorconvert \
    libmm-omxcore \
    libOmxAacEnc \
    libOmxAmrEnc \
    libOmxCore \
    libOmxEvrcEnc \
    libOmxG711Enc \
    libOmxQcelp13Enc \
    libOmxSwVencHevc \
    libOmxVdec \
    libstagefrighthw

# Protobuf
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/protobuf/lib/libprotobuf-cpp-full-3.9.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/libprotobuf-cpp-full-3.9.1.so \
    $(LOCAL_PATH)/protobuf/lib64/libprotobuf-cpp-full-3.9.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libprotobuf-cpp-full-3.9.1.so \
    $(LOCAL_PATH)/protobuf/lib/libprotobuf-cpp-lite-3.9.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/libprotobuf-cpp-lite-3.9.1.so \
    $(LOCAL_PATH)/protobuf/lib64/libprotobuf-cpp-lite-3.9.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libprotobuf-cpp-lite-3.9.1.so

# HIDL
PRODUCT_PACKAGES += \
    android.hidl.base@1.0 \
    android.hidl.base@1.0_system \
    android.hidl.manager@1.0 \
    android.hidl.manager@1.0_system

# Power
PRODUCT_PACKAGES += \
    android.hardware.power@1.0-service \
    android.hardware.power@1.0-impl

# RenderScript
PRODUCT_PACKAGES += \
    android.hardware.renderscript@1.0-impl

# Sensors
PRODUCT_PACKAGES += \
    android.hardware.sensors@1.0-impl \
    libsensorndkbridge

# Sensor configs
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/sensors/hals.conf:$(TARGET_COPY_OUT_VENDOR)/etc/sensors/hals.conf \
    $(LOCAL_PATH)/configs/sensors/sensor_def_qcomdev.conf:$(TARGET_COPY_OUT_VENDOR)/etc/sensors/sensor_def_qcomdev.conf

# Seccomp
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/seccomp/configstore@1.1.policy:$(TARGET_COPY_OUT_VENDOR)/etc/seccomp_policy/configstore@1.1.policy \
    $(LOCAL_PATH)/configs/seccomp/mediacodec.policy:$(TARGET_COPY_OUT_VENDOR)/etc/seccomp_policy/mediacodec.policy \
    $(LOCAL_PATH)/configs/seccomp/mediaextractor.policy:$(TARGET_COPY_OUT_VENDOR)/etc/seccomp_policy/mediaextractor.policy \

# Thermal
PRODUCT_PACKAGES += \
    thermal.msm8952 \
    android.hardware.thermal@1.0-impl \
    android.hardware.thermal@1.0-service

PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/thermal-engine.conf:$(TARGET_COPY_OUT_VENDOR)/etc/thermal-engine.conf

# USB HAL
PRODUCT_PACKAGES += \
    android.hardware.usb@1.0-service.basic

# Vibrator HAL
PRODUCT_PACKAGES += \
    android.hardware.vibrator@1.0-impl \
    android.hardware.vibrator@1.0-service

# Whitelisted app
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/permissions/privapp-permissions-qti.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/permissions/privapp-permissions-qti.xml \
    $(LOCAL_PATH)/permissions/privapp-permissions-gms-location.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/permissions/privapp-permissions-gms-location.xml \
    $(LOCAL_PATH)/permissions/privapp-permissions-google-settings.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/permissions/privapp-permissions-google-settings.xml \
    $(LOCAL_PATH)/configs/qti_whitelist.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/sysconfig/qti_whitelist.xml

# TextClassifier smart selection model files
PRODUCT_PACKAGES += \
    textclassifier.bundle1

# Weaver
PRODUCT_PACKAGES += \
	android.hardware.weaver@1.0

# VNDK-SP:
PRODUCT_PACKAGES += \
    vndk-sp

# Disable Vulkan
PRODUCT_PROPERTY_OVERRIDES += \
    persist.graphics.vulkan.disable=true

# Disable rescue party
PRODUCT_PROPERTY_OVERRIDES += \
    persist.sys.disable_rescue=true



# Rootdir
PRODUCT_PACKAGES += \
    fstab.qcom \
    init.qcom.rc \
    init.target.rc \
    init.zram.rc \
    init.qcom.usb.rc \
    ueventd.qcom.rc

PRODUCT_PACKAGES += \
    init.qcom.sh \
    init.qcom.post_boot.sh

# Offline charger
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/rootdir/bin/charger:$(TARGET_COPY_OUT_SYSTEM)/bin/charger

# Radio Data Configs
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/data/dsi_config.xml:$(TARGET_COPY_OUT_VENDOR)/etc/data/dsi_config.xml \
    $(LOCAL_PATH)/configs/data/netmgr_config.xml:$(TARGET_COPY_OUT_VENDOR)/etc/data/netmgr_config.xml \
    $(LOCAL_PATH)/configs/data/qmi_config.xml:$(TARGET_COPY_OUT_VENDOR)/etc/data/qmi_config.xml

# RIL
PRODUCT_PACKAGES += \
    librmnetctl \
    libcnefeatureconfig \
    libxml2 \
    qti-telephony-hidl-wrapper \
    qti_telephony_hidl_wrapper.xml \
    qti-telephony-utils \
    qti_telephony_utils.xml \
    telephony-ext

PRODUCT_BOOT_JARS += \
    telephony-ext

# IMS
PRODUCT_PACKAGES += \
    ims-ext-common \
    ims_ext_common.xml

# Shims
PRODUCT_PACKAGES += \
    libbase_shim \
    libshim_imsvt \
    libshim_camera

# Wifi
PRODUCT_PACKAGES += \
    android.hardware.wifi@1.0-service \
    libcld80211 \
    libqsap_sdk \
    libQWiFiSoftApCfg \
    libwpa_client \
    hostapd \
    dhcpcd.conf \
    wificond \
    wpa_supplicant.conf

# Wifi Configs
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/wifi/hostapd.accept:$(TARGET_COPY_OUT_VENDOR)/etc/hostapd/hostapd.accept \
    $(LOCAL_PATH)/wifi/hostapd.deny:$(TARGET_COPY_OUT_VENDOR)/etc/hostapd/hostapd.deny \
    $(LOCAL_PATH)/wifi/hostapd_default.conf:$(TARGET_COPY_OUT_VENDOR)/etc/hostapd/hostapd_default.conf \
    $(LOCAL_PATH)/wifi/p2p_supplicant_overlay.conf:$(TARGET_COPY_OUT_VENDOR)/etc/wifi/p2p_supplicant_overlay.conf \
    $(LOCAL_PATH)/wifi/wpa_supplicant_overlay.conf:$(TARGET_COPY_OUT_VENDOR)/etc/wifi/wpa_supplicant_overlay.conf \
    $(LOCAL_PATH)/wifi/WCNSS_cfg.dat:$(TARGET_COPY_OUT_VENDOR)/firmware/wlan/prima/WCNSS_cfg.dat \
    $(LOCAL_PATH)/wifi/WCNSS_qcom_cfg.ini:$(TARGET_COPY_OUT_VENDOR)/etc/wifi/WCNSS_qcom_cfg.ini

# Wi-Fi Display
PRODUCT_PACKAGES += \
    libnl

PRODUCT_BOOT_JARS += \
    WfdCommon


# Build-time Wi-Fi firmware symlinks in vendor image (item 14)
PRODUCT_PACKAGES += wifi_symlinks

# Updated apps embedded into the ROM (item 12)
$(call inherit-product, $(LOCAL_PATH)/updated_apps_packages.mk)
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/permissions/default-permissions-shamrock.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/default-permissions/default-permissions-shamrock.xml \
    $(LOCAL_PATH)/permissions/privapp-permissions-shamrock-verifier.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/permissions/privapp-permissions-shamrock-verifier.xml \
    $(LOCAL_PATH)/permissions/privapp-permissions-shamrock-updated.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/permissions/privapp-permissions-shamrock-updated.xml

# VNDK 30 vendor libs baked in (item 14)
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.automotive.display@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.automotive.display@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.cameraservice.common@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.cameraservice.common@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.cameraservice.device@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.cameraservice.device@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.cameraservice.service@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.cameraservice.service@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.cameraservice.service@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.cameraservice.service@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.displayservice@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.displayservice@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.schedulerservice@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.schedulerservice@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.sensorservice@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.sensorservice@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.frameworks.stats@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.frameworks.stats@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.atrace@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.atrace@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.common@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.common@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.common@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.common@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.common@5.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.common@5.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.common@6.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.common@6.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.effect@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.effect@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.effect@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.effect@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.effect@5.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.effect@5.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio.effect@6.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio.effect@6.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio@5.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio@5.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.audio@6.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.audio@6.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.authsecret@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.authsecret@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.audiocontrol@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.audiocontrol@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.audiocontrol@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.audiocontrol@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.can@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.can@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.evs@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.evs@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.evs@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.evs@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.occupant_awareness-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.occupant_awareness-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.sv@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.sv@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.automotive.vehicle@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.automotive.vehicle@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.biometrics.face@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.biometrics.face@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.biometrics.fingerprint@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.biometrics.fingerprint@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.biometrics.fingerprint@2.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.biometrics.fingerprint@2.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.bluetooth.a2dp@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.bluetooth.a2dp@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.bluetooth.audio@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.bluetooth.audio@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.bluetooth@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.bluetooth@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.bluetooth@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.bluetooth@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.boot@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.boot@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.boot@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.boot@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.broadcastradio@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.broadcastradio@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.broadcastradio@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.broadcastradio@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.broadcastradio@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.broadcastradio@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.common@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.common@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.device@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.device@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.device@3.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.device@3.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.device@3.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.device@3.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.device@3.4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.device@3.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.device@3.5.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.device@3.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.device@3.6.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.device@3.6.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.metadata@3.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.metadata@3.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.metadata@3.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.metadata@3.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.metadata@3.4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.metadata@3.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.metadata@3.5.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.metadata@3.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.provider@2.4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.provider@2.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.provider@2.5.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.provider@2.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.camera.provider@2.6.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.camera.provider@2.6.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.cas.native@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.cas.native@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.cas@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.cas@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.cas@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.cas@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.cas@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.cas@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.common-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.common-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.configstore-utils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.configstore-utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.configstore@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.configstore@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.configstore@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.configstore@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.confirmationui-support-lib.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.confirmationui-support-lib.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.confirmationui@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.confirmationui@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.contexthub@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.contexthub@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.contexthub@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.contexthub@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.drm@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.drm@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.drm@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.drm@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.drm@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.drm@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.drm@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.drm@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.dumpstate@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.dumpstate@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.dumpstate@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.dumpstate@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.fastboot@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.fastboot@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gatekeeper@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gatekeeper@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss.measurement_corrections@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss.measurement_corrections@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss.measurement_corrections@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss.measurement_corrections@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss.visibility_control@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss.visibility_control@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.gnss@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.gnss@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.allocator@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.allocator@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.allocator@3.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.allocator@3.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.allocator@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.allocator@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.bufferqueue@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.bufferqueue@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.bufferqueue@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.bufferqueue@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.common-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.common-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.common@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.common@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.common@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.common@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.common@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.common@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.composer@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.composer@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.composer@2.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.composer@2.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.composer@2.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.composer@2.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.composer@2.4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.composer@2.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.mapper@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.mapper@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.mapper@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.mapper@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.mapper@3.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.mapper@3.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.graphics.mapper@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.graphics.mapper@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.health.storage@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.health.storage@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.health@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.health@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.health@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.health@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.health@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.health@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.identity-V2-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.identity-V2-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.input.classifier@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.input.classifier@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.input.common@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.input.common@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.ir@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.ir@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.keymaster-V2-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.keymaster-V2-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.keymaster@3.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.keymaster@3.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.keymaster@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.keymaster@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.keymaster@4.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.keymaster@4.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.light-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.light-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.light@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.light@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.media.bufferpool@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.media.bufferpool@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.media.bufferpool@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.media.bufferpool@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.media.c2@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.media.c2@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.media.c2@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.media.c2@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.media.omx@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.media.omx@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.media@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.media@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.memtrack@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.memtrack@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.neuralnetworks@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.neuralnetworks@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.neuralnetworks@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.neuralnetworks@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.neuralnetworks@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.neuralnetworks@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.neuralnetworks@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.neuralnetworks@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.nfc@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.nfc@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.nfc@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.nfc@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.nfc@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.nfc@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.oemlock@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.oemlock@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.power-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.power-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.power.stats@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.power.stats@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.power@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.power@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.power@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.power@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.power@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.power@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.power@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.power@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio.config@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio.config@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio.config@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio.config@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio.config@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio.config@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio.deprecated@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio.deprecated@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio@1.4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio@1.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.radio@1.5.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.radio@1.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.rebootescrow-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.rebootescrow-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.renderscript@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.renderscript@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.secure_element@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.secure_element@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.secure_element@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.secure_element@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.secure_element@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.secure_element@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.sensors@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.sensors@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.sensors@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.sensors@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.sensors@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.sensors@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.soundtrigger@2.0-core.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.soundtrigger@2.0-core.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.soundtrigger@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.soundtrigger@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.soundtrigger@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.soundtrigger@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.soundtrigger@2.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.soundtrigger@2.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.soundtrigger@2.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.soundtrigger@2.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.tetheroffload.config@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.tetheroffload.config@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.tetheroffload.control@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.tetheroffload.control@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.thermal@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.thermal@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.thermal@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.thermal@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.thermal@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.thermal@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.tv.cec@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.tv.cec@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.tv.cec@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.tv.cec@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.tv.input@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.tv.input@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.tv.tuner@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.tv.tuner@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.usb.gadget@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.usb.gadget@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.usb.gadget@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.usb.gadget@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.usb@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.usb@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.usb@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.usb@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.usb@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.usb@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.vibrator-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.vibrator-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.vibrator@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.vibrator@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.vibrator@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.vibrator@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.vibrator@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.vibrator@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.vibrator@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.vibrator@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.vr@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.vr@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.weaver@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.weaver@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.hostapd@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.hostapd@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.hostapd@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.hostapd@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.hostapd@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.hostapd@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.offload@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.offload@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.supplicant@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.supplicant@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.supplicant@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.supplicant@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.supplicant@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.supplicant@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi.supplicant@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi.supplicant@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hardware.wifi@1.4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hardware.wifi@1.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.allocator@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.allocator@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.memory.block@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.memory.block@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.memory.token@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.memory.token@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.memory@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.memory@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.safe_union@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.safe_union@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.token@1.0-utils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.token@1.0-utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.hidl.token@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.hidl.token@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.system.net.netd@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.system.net.netd@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.system.net.netd@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.system.net.netd@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.system.suspend@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.system.suspend@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/android.system.wifi.keystore@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/android.system.wifi.keystore@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libRSCpuRef.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libRSCpuRef.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libRSDriver.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libRSDriver.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libRS_internal.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libRS_internal.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libadf.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libadf.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libaudioroute.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libaudioroute.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libaudioutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libaudioutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libbacktrace.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libbacktrace.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libbase.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libbase.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libbcinfo.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libbcinfo.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libbinder.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libbinder.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libblas.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libblas.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libbufferqueueconverter.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libbufferqueueconverter.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libc++.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libc++.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcamera_metadata.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcamera_metadata.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcap.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcap.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libclang_rt.scudo-aarch64-android.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libclang_rt.scudo-aarch64-android.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libclang_rt.scudo_minimal-aarch64-android.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libclang_rt.scudo_minimal-aarch64-android.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libclang_rt.ubsan_standalone-aarch64-android.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libclang_rt.ubsan_standalone-aarch64-android.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcn-cbor.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcn-cbor.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcodec2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcodec2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcompiler_rt.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcompiler_rt.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcrypto.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcrypto.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcrypto_utils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcrypto_utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcurl.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcurl.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libcutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libcutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libdiskconfig.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libdiskconfig.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libdumpstateutil.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libdumpstateutil.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libevent.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libevent.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libexif.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libexif.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libexpat.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libexpat.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libfmq.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libfmq.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libgatekeeper.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libgatekeeper.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libgralloctypes.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libgralloctypes.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libgui.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libgui.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libhardware.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhardware.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libhardware_legacy.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhardware_legacy.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libhidlallocatorutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhidlallocatorutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libhidlmemory.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libhidlmemory.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libion.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libion.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libjpeg.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libjpeg.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libjsoncpp.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libjsoncpp.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libldacBT_abr.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libldacBT_abr.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libldacBT_enc.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libldacBT_enc.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/liblz4.so:$(TARGET_COPY_OUT_VENDOR)/lib64/liblz4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/liblzma.so:$(TARGET_COPY_OUT_VENDOR)/lib64/liblzma.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libmedia_helper.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libmedia_helper.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libmedia_omx.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libmedia_omx.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libmemtrack.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libmemtrack.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libmkbootimg_abi_check.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libmkbootimg_abi_check.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libnetutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libnetutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libnl.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libnl.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libpcre2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libpcre2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libpiex.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libpiex.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libpng.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libpng.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libpower.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libpower.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libprocessgroup.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libprocessgroup.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libprocinfo.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libprocinfo.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libradio_metadata.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libradio_metadata.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libspeexresampler.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libspeexresampler.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libsqlite.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libsqlite.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libssl.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libssl.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libstagefright_bufferpool@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libstagefright_bufferpool@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libstagefright_bufferqueue_helper.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libstagefright_bufferqueue_helper.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libstagefright_foundation.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libstagefright_foundation.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libstagefright_omx.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libstagefright_omx.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libstagefright_omx_utils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libstagefright_omx_utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libstagefright_xmlparser.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libstagefright_xmlparser.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libsysutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libsysutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libtinyalsa.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libtinyalsa.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libtinyxml2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libtinyxml2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libui.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libui.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libunwindstack.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libunwindstack.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libusbhost.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libusbhost.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libutils.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libutilscallstack.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libutilscallstack.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libwifi-system-iface.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libwifi-system-iface.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libxml2.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libxml2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libyuv.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libyuv.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libz.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libz.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib64/libziparchive.so:$(TARGET_COPY_OUT_VENDOR)/lib64/libziparchive.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.automotive.display@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.automotive.display@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.cameraservice.common@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.cameraservice.common@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.cameraservice.device@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.cameraservice.device@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.cameraservice.service@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.cameraservice.service@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.cameraservice.service@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.cameraservice.service@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.displayservice@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.displayservice@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.schedulerservice@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.schedulerservice@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.sensorservice@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.sensorservice@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.frameworks.stats@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.frameworks.stats@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.atrace@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.atrace@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.common@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.common@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.common@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.common@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.common@5.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.common@5.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.common@6.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.common@6.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.effect@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.effect@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.effect@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.effect@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.effect@5.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.effect@5.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio.effect@6.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio.effect@6.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio@5.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio@5.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.audio@6.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.audio@6.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.authsecret@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.authsecret@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.audiocontrol@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.audiocontrol@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.audiocontrol@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.audiocontrol@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.can@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.can@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.evs@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.evs@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.evs@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.evs@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.occupant_awareness-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.occupant_awareness-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.sv@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.sv@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.automotive.vehicle@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.automotive.vehicle@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.biometrics.face@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.biometrics.face@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.biometrics.fingerprint@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.biometrics.fingerprint@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.biometrics.fingerprint@2.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.biometrics.fingerprint@2.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.bluetooth.a2dp@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.bluetooth.a2dp@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.bluetooth.audio@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.bluetooth.audio@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.bluetooth@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.bluetooth@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.bluetooth@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.bluetooth@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.boot@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.boot@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.boot@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.boot@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.broadcastradio@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.broadcastradio@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.broadcastradio@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.broadcastradio@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.broadcastradio@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.broadcastradio@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.common@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.common@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.device@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.device@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.device@3.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.device@3.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.device@3.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.device@3.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.device@3.4.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.device@3.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.device@3.5.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.device@3.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.device@3.6.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.device@3.6.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.metadata@3.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.metadata@3.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.metadata@3.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.metadata@3.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.metadata@3.4.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.metadata@3.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.metadata@3.5.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.metadata@3.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.provider@2.4.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.provider@2.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.provider@2.5.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.provider@2.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.camera.provider@2.6.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.camera.provider@2.6.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.cas.native@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.cas.native@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.cas@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.cas@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.cas@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.cas@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.cas@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.cas@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.common-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.common-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.configstore-utils.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.configstore-utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.configstore@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.configstore@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.configstore@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.configstore@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.confirmationui-support-lib.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.confirmationui-support-lib.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.confirmationui@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.confirmationui@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.contexthub@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.contexthub@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.contexthub@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.contexthub@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.drm@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.drm@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.drm@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.drm@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.drm@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.drm@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.drm@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.drm@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.dumpstate@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.dumpstate@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.dumpstate@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.dumpstate@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.fastboot@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.fastboot@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gatekeeper@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gatekeeper@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss.measurement_corrections@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss.measurement_corrections@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss.measurement_corrections@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss.measurement_corrections@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss.visibility_control@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss.visibility_control@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.gnss@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.gnss@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.allocator@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.allocator@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.allocator@3.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.allocator@3.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.allocator@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.allocator@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.bufferqueue@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.bufferqueue@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.bufferqueue@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.bufferqueue@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.common-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.common-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.common@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.common@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.common@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.common@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.common@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.common@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.composer@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.composer@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.composer@2.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.composer@2.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.composer@2.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.composer@2.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.composer@2.4.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.composer@2.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.mapper@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.mapper@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.mapper@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.mapper@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.mapper@3.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.mapper@3.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.graphics.mapper@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.graphics.mapper@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.health.storage@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.health.storage@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.health@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.health@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.health@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.health@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.health@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.health@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.identity-V2-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.identity-V2-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.input.classifier@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.input.classifier@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.input.common@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.input.common@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.ir@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.ir@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.keymaster-V2-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.keymaster-V2-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.keymaster@3.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.keymaster@3.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.keymaster@4.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.keymaster@4.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.keymaster@4.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.keymaster@4.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.light-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.light-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.light@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.light@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.media.bufferpool@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.media.bufferpool@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.media.bufferpool@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.media.bufferpool@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.media.c2@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.media.c2@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.media.c2@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.media.c2@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.media.omx@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.media.omx@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.media@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.media@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.memtrack@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.memtrack@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.neuralnetworks@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.neuralnetworks@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.neuralnetworks@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.neuralnetworks@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.neuralnetworks@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.neuralnetworks@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.neuralnetworks@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.neuralnetworks@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.nfc@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.nfc@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.nfc@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.nfc@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.nfc@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.nfc@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.oemlock@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.oemlock@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.power-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.power-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.power.stats@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.power.stats@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.power@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.power@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.power@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.power@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.power@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.power@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.power@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.power@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio.config@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio.config@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio.config@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio.config@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio.config@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio.config@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio.deprecated@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio.deprecated@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio@1.4.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio@1.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.radio@1.5.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.radio@1.5.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.rebootescrow-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.rebootescrow-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.renderscript@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.renderscript@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.secure_element@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.secure_element@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.secure_element@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.secure_element@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.secure_element@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.secure_element@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.sensors@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.sensors@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.sensors@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.sensors@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.sensors@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.sensors@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.soundtrigger@2.0-core.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.soundtrigger@2.0-core.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.soundtrigger@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.soundtrigger@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.soundtrigger@2.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.soundtrigger@2.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.soundtrigger@2.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.soundtrigger@2.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.soundtrigger@2.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.soundtrigger@2.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.tetheroffload.config@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.tetheroffload.config@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.tetheroffload.control@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.tetheroffload.control@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.thermal@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.thermal@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.thermal@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.thermal@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.thermal@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.thermal@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.tv.cec@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.tv.cec@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.tv.cec@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.tv.cec@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.tv.input@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.tv.input@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.tv.tuner@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.tv.tuner@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.usb.gadget@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.usb.gadget@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.usb.gadget@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.usb.gadget@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.usb@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.usb@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.usb@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.usb@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.usb@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.usb@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.vibrator-V1-ndk_platform.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.vibrator-V1-ndk_platform.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.vibrator@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.vibrator@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.vibrator@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.vibrator@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.vibrator@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.vibrator@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.vibrator@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.vibrator@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.vr@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.vr@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.weaver@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.weaver@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.hostapd@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.hostapd@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.hostapd@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.hostapd@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.hostapd@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.hostapd@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.offload@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.offload@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.supplicant@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.supplicant@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.supplicant@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.supplicant@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.supplicant@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.supplicant@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi.supplicant@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi.supplicant@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi@1.2.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi@1.2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi@1.3.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi@1.3.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hardware.wifi@1.4.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hardware.wifi@1.4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.allocator@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.allocator@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.memory.block@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.memory.block@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.memory.token@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.memory.token@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.memory@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.memory@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.safe_union@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.safe_union@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.token@1.0-utils.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.token@1.0-utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.hidl.token@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.hidl.token@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.system.net.netd@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.system.net.netd@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.system.net.netd@1.1.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.system.net.netd@1.1.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.system.suspend@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.system.suspend@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/android.system.wifi.keystore@1.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/android.system.wifi.keystore@1.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libRSCpuRef.so:$(TARGET_COPY_OUT_VENDOR)/lib/libRSCpuRef.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libRSDriver.so:$(TARGET_COPY_OUT_VENDOR)/lib/libRSDriver.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libRS_internal.so:$(TARGET_COPY_OUT_VENDOR)/lib/libRS_internal.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libadf.so:$(TARGET_COPY_OUT_VENDOR)/lib/libadf.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libaudioroute.so:$(TARGET_COPY_OUT_VENDOR)/lib/libaudioroute.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libaudioutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libaudioutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libbacktrace.so:$(TARGET_COPY_OUT_VENDOR)/lib/libbacktrace.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libbase.so:$(TARGET_COPY_OUT_VENDOR)/lib/libbase.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libbcinfo.so:$(TARGET_COPY_OUT_VENDOR)/lib/libbcinfo.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libbinder.so:$(TARGET_COPY_OUT_VENDOR)/lib/libbinder.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libblas.so:$(TARGET_COPY_OUT_VENDOR)/lib/libblas.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libbufferqueueconverter.so:$(TARGET_COPY_OUT_VENDOR)/lib/libbufferqueueconverter.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libc++.so:$(TARGET_COPY_OUT_VENDOR)/lib/libc++.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcamera_metadata.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcamera_metadata.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcap.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcap.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libclang_rt.scudo-arm-android.so:$(TARGET_COPY_OUT_VENDOR)/lib/libclang_rt.scudo-arm-android.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libclang_rt.scudo_minimal-arm-android.so:$(TARGET_COPY_OUT_VENDOR)/lib/libclang_rt.scudo_minimal-arm-android.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libclang_rt.ubsan_standalone-arm-android.so:$(TARGET_COPY_OUT_VENDOR)/lib/libclang_rt.ubsan_standalone-arm-android.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcn-cbor.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcn-cbor.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcodec2.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcodec2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcompiler_rt.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcompiler_rt.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcrypto.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcrypto.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcrypto_utils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcrypto_utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcurl.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcurl.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libcutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libcutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libdiskconfig.so:$(TARGET_COPY_OUT_VENDOR)/lib/libdiskconfig.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libdumpstateutil.so:$(TARGET_COPY_OUT_VENDOR)/lib/libdumpstateutil.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libevent.so:$(TARGET_COPY_OUT_VENDOR)/lib/libevent.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libexif.so:$(TARGET_COPY_OUT_VENDOR)/lib/libexif.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libexpat.so:$(TARGET_COPY_OUT_VENDOR)/lib/libexpat.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libfmq.so:$(TARGET_COPY_OUT_VENDOR)/lib/libfmq.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libgatekeeper.so:$(TARGET_COPY_OUT_VENDOR)/lib/libgatekeeper.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libgralloctypes.so:$(TARGET_COPY_OUT_VENDOR)/lib/libgralloctypes.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libgui.so:$(TARGET_COPY_OUT_VENDOR)/lib/libgui.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libhardware.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhardware.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libhardware_legacy.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhardware_legacy.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libhidlallocatorutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhidlallocatorutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libhidlmemory.so:$(TARGET_COPY_OUT_VENDOR)/lib/libhidlmemory.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libion.so:$(TARGET_COPY_OUT_VENDOR)/lib/libion.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libjpeg.so:$(TARGET_COPY_OUT_VENDOR)/lib/libjpeg.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libjsoncpp.so:$(TARGET_COPY_OUT_VENDOR)/lib/libjsoncpp.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libldacBT_abr.so:$(TARGET_COPY_OUT_VENDOR)/lib/libldacBT_abr.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libldacBT_enc.so:$(TARGET_COPY_OUT_VENDOR)/lib/libldacBT_enc.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/liblz4.so:$(TARGET_COPY_OUT_VENDOR)/lib/liblz4.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/liblzma.so:$(TARGET_COPY_OUT_VENDOR)/lib/liblzma.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libmedia_helper.so:$(TARGET_COPY_OUT_VENDOR)/lib/libmedia_helper.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libmedia_omx.so:$(TARGET_COPY_OUT_VENDOR)/lib/libmedia_omx.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libmemtrack.so:$(TARGET_COPY_OUT_VENDOR)/lib/libmemtrack.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libmkbootimg_abi_check.so:$(TARGET_COPY_OUT_VENDOR)/lib/libmkbootimg_abi_check.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libnetutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libnetutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libnl.so:$(TARGET_COPY_OUT_VENDOR)/lib/libnl.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libpcre2.so:$(TARGET_COPY_OUT_VENDOR)/lib/libpcre2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libpiex.so:$(TARGET_COPY_OUT_VENDOR)/lib/libpiex.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libpng.so:$(TARGET_COPY_OUT_VENDOR)/lib/libpng.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libpower.so:$(TARGET_COPY_OUT_VENDOR)/lib/libpower.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libprocessgroup.so:$(TARGET_COPY_OUT_VENDOR)/lib/libprocessgroup.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libprocinfo.so:$(TARGET_COPY_OUT_VENDOR)/lib/libprocinfo.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libradio_metadata.so:$(TARGET_COPY_OUT_VENDOR)/lib/libradio_metadata.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libspeexresampler.so:$(TARGET_COPY_OUT_VENDOR)/lib/libspeexresampler.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libsqlite.so:$(TARGET_COPY_OUT_VENDOR)/lib/libsqlite.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libssl.so:$(TARGET_COPY_OUT_VENDOR)/lib/libssl.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libstagefright_bufferpool@2.0.so:$(TARGET_COPY_OUT_VENDOR)/lib/libstagefright_bufferpool@2.0.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libstagefright_bufferqueue_helper.so:$(TARGET_COPY_OUT_VENDOR)/lib/libstagefright_bufferqueue_helper.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libstagefright_foundation.so:$(TARGET_COPY_OUT_VENDOR)/lib/libstagefright_foundation.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libstagefright_omx.so:$(TARGET_COPY_OUT_VENDOR)/lib/libstagefright_omx.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libstagefright_omx_utils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libstagefright_omx_utils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libstagefright_xmlparser.so:$(TARGET_COPY_OUT_VENDOR)/lib/libstagefright_xmlparser.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libsysutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libsysutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libtinyalsa.so:$(TARGET_COPY_OUT_VENDOR)/lib/libtinyalsa.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libtinyxml2.so:$(TARGET_COPY_OUT_VENDOR)/lib/libtinyxml2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libui.so:$(TARGET_COPY_OUT_VENDOR)/lib/libui.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libunwindstack.so:$(TARGET_COPY_OUT_VENDOR)/lib/libunwindstack.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libusbhost.so:$(TARGET_COPY_OUT_VENDOR)/lib/libusbhost.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libutils.so:$(TARGET_COPY_OUT_VENDOR)/lib/libutils.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libutilscallstack.so:$(TARGET_COPY_OUT_VENDOR)/lib/libutilscallstack.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libwifi-system-iface.so:$(TARGET_COPY_OUT_VENDOR)/lib/libwifi-system-iface.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libxml2.so:$(TARGET_COPY_OUT_VENDOR)/lib/libxml2.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libyuv.so:$(TARGET_COPY_OUT_VENDOR)/lib/libyuv.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libz.so:$(TARGET_COPY_OUT_VENDOR)/lib/libz.so \
    $(LOCAL_PATH)/prebuilt/vndk/lib/libziparchive.so:$(TARGET_COPY_OUT_VENDOR)/lib/libziparchive.so

# Inherit vendor
$(call inherit-product, vendor/generalmobile/shamrock/shamrock-vendor.mk)

# WebView's 32-bit native library lives in TrichromeLibrary (Google sign-in needs it)
$(shell /bin/bash $(LOCAL_PATH)/prebuilt/trichrome/prepare.sh)
PRODUCT_PACKAGES += ShamrockTrichromeLibrary

# Hardware video codecs (Venus, 3.10 kernel)
PRODUCT_PACKAGES += \
    libOmxCore \
    libOmxVdec \
    libOmxVenc \
    libc2dcolorconvert \
    libstagefrighthw

# Digital Wellbeing without a launcher icon
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/configs/sysconfig/shamrock-component-overrides.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/sysconfig/shamrock-component-overrides.xml

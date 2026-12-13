LOCAL_PATH := $(call my-dir)

# Only the modules needed by the HWC2OnFBAdapter/gralloc path are built here.
display-hals := libgralloc libmemtrack libqdutils libqservice
display-hals += libgenlock libcopybit liboverlay libhdmi libexternal
display-hals += libhwcomposer

include $(call all-named-subdir-makefiles,$(display-hals))

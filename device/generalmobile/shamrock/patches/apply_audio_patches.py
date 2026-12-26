#!/usr/bin/env python3
"""Apply build-time compatibility fixes for the legacy msm8952 Audio HAL."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))


def patch_file(rel, replacements, label):
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        print(f"[shamrock-audio] WARN: missing {rel}", file=sys.stderr)
        return
    data = open(path, "r", encoding="utf-8", errors="replace").read()
    changed = False
    for old, new in replacements:
        if new in data:
            continue
        if old not in data:
            print(f"[shamrock-audio] WARN: pattern not found in {rel}: {label}",
                  file=sys.stderr)
            continue
        data = data.replace(old, new, 1)
        changed = True
    if changed:
        open(path, "w", encoding="utf-8").write(data)
        print(f"[shamrock-audio] patched {rel}: {label}", file=sys.stderr)


def main():
    platform = "hardware/qcom/audio/hal/msm8916/platform.c"
    patch_file(platform, [
        ("#include <stdlib.h>\n#include <dlfcn.h>\n",
         "#include <stdlib.h>\n#include <dlfcn.h>\n#include <pthread.h>\n#include <time.h>\n#include <unistd.h>\n"),
        ("    return key;\n\nint platform_set_effect_config_data(",
         "    return key;\n}\n\nint platform_set_effect_config_data("),
    ], "missing libc includes and closing brace")
    patch_file("hardware/qcom/audio/hal/voice_extn/voice_extn.c", [
        ("#include <sound/voice_params.h>",
         "#include <time.h>\n#include <sound/voice_params.h>"),
    ], "include time.h before kernel sound header")
    # No AIDL Power HAL on this device. getService() blocks while the HAL holds
    # adev->lock, which trips audioserver's TimeCheck and crash-loops audio.
    patch_file("hardware/qcom/audio/hal/audio_perf.cpp", [
        ("AServiceManager_getService(kInstance.c_str()));",
         "AServiceManager_checkService(kInstance.c_str()));"),
    ], "non-blocking AIDL Power HAL lookup")
    # Recorder apps take the FM tuner for an external microphone and select it,
    # which records silence. Honour that choice only for the FM tuner source.
    patch_file("frameworks/av/services/audiopolicy/managerdefault/AudioPolicyManager.cpp", [
        ("            mAvailableInputDevices.getDeviceFromId(*selectedDeviceId);\n",
         "            mAvailableInputDevices.getDeviceFromId(*selectedDeviceId);\n"
         "    // Shamrock: the FM tuner is not a microphone.\n"
         "    if (explicitRoutingDevice != nullptr &&\n"
         "            explicitRoutingDevice->type() == AUDIO_DEVICE_IN_FM_TUNER &&\n"
         "            attributes.source != AUDIO_SOURCE_FM_TUNER) {\n"
         "        explicitRoutingDevice = nullptr;\n"
         "        *selectedDeviceId = AUDIO_PORT_HANDLE_NONE;\n"
         "        requestedDeviceId = AUDIO_PORT_HANDLE_NONE;\n"
         "    }\n"),
    ], "ignore FM tuner as an explicit microphone choice")
    return 0


if __name__ == "__main__":
    sys.exit(main())

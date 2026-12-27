#!/usr/bin/env python3
"""Do not power the radio off when the RIL connects during a cold boot."""
import os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
PATH = os.path.join(ROOT, "frameworks/opt/telephony/src/java/com/android/internal/telephony/RadioIndication.java")

OLD = """        // Initial conditions
        mRil.setRadioPower(false, null);
"""
# qcril takes 5 s to answer this even though the radio is already off at cold boot, and the two
# SIM slots are served one after the other. Keep it for a phone process or rild restart later on.
NEW = """        // Initial conditions
        if (android.os.SystemProperties.getBoolean("sys.boot_completed", false)) {
            mRil.setRadioPower(false, null);
        }
"""

data = open(PATH).read()
if NEW not in data:
    if OLD not in data:
        print("[shamrock-telephony] RadioIndication.java: pattern not found", file=sys.stderr)
    else:
        open(PATH, "w").write(data.replace(OLD, NEW, 1))
        print("[shamrock-telephony] patched RadioIndication.java", file=sys.stderr)

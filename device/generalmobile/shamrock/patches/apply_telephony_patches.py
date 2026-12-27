#!/usr/bin/env python3
"""Do not power the radio off the first time the RIL of a SIM slot connects."""
import os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
PATH = os.path.join(ROOT, "frameworks/opt/telephony/src/java/com/android/internal/telephony/RadioIndication.java")

PRISTINE = """        // Initial conditions
        mRil.setRadioPower(false, null);
"""
OLD_PATCH = """        // Initial conditions
        if (android.os.SystemProperties.getBoolean("sys.boot_completed", false)) {
            mRil.setRadioPower(false, null);
        }
"""
# qcril takes 5 s to answer this even though the radio is already off at boot, and the two SIM
# slots are served one after the other. Keep it for a rild restart later on. The RIL connects
# after sys.boot_completed on this phone, so the boot property cannot tell the two cases apart.
NEW = """        // Initial conditions
        if (mShamrockRilConnectedBefore) {
            mRil.setRadioPower(false, null);
        }
        mShamrockRilConnectedBefore = true;
"""
SIGNATURE = "    public void rilConnected(int indicationType) {\n"
FIELD = "    private boolean mShamrockRilConnectedBefore;\n\n"

data = open(PATH).read()
if NEW not in data:
    found = OLD_PATCH if OLD_PATCH in data else PRISTINE
    if found not in data or SIGNATURE not in data:
        print("[shamrock-telephony] RadioIndication.java: pattern not found", file=sys.stderr)
    else:
        data = data.replace(found, NEW, 1).replace(SIGNATURE, FIELD + SIGNATURE, 1)
        open(PATH, "w").write(data)
        print("[shamrock-telephony] patched RadioIndication.java", file=sys.stderr)

# With one SIM inserted the modem reports an incoming SMS on the empty slot too (its
# acknowledge fails with MODEM_ERR), so the message was stored twice. A slot without a card
# cannot receive SMS: ignore the report.
SMS_OLD = """        SmsMessage sms = SmsMessage.newFromCMT(pduArray);
        if (mRil.mGsmSmsRegistrant != null) {
"""
SMS_NEW = """        // The empty slot has no subscription while the other one does.
        if (android.telephony.SubscriptionManager.getSubId(mRil.mPhoneId) == null
                && android.telephony.SubscriptionManager.getSubId(1 - mRil.mPhoneId) != null) {
            mRil.riljLog("shamrock: ignoring SMS reported on the empty slot");
            return;
        }

        SmsMessage sms = SmsMessage.newFromCMT(pduArray);
        if (mRil.mGsmSmsRegistrant != null) {
"""

data = open(PATH).read()
if SMS_NEW not in data:
    if data.count(SMS_OLD) != 1:
        print("[shamrock-telephony] RadioIndication.java: newSms pattern not found", file=sys.stderr)
    else:
        open(PATH, "w").write(data.replace(SMS_OLD, SMS_NEW, 1))
        print("[shamrock-telephony] patched RadioIndication.java newSms", file=sys.stderr)

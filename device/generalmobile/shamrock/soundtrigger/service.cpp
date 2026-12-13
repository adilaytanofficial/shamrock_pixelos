/*
 * Minimal binderized wrapper for the soundtrigger passthrough HAL.
 *
 * The framework's SoundTriggerMiddlewareService does a blocking
 * ISoundTriggerHw@2.0::getService() on the system_server main thread. The
 * device only ships the AOSP 2.2 passthrough implementation, so if no
 * binderized service is registered the boot hangs in hwservicemanager
 * retries. Register the passthrough implementation as a service.
 */

#include <android/hardware/soundtrigger/2.0/ISoundTriggerHw.h>
#include <hidl/LegacySupport.h>

using android::hardware::defaultPassthroughServiceImplementation;
using android::hardware::soundtrigger::V2_0::ISoundTriggerHw;

int main() {
    return defaultPassthroughServiceImplementation<ISoundTriggerHw>();
}

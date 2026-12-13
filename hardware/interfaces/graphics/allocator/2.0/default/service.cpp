/*
 * Copyright 2016 The Android Open Source Project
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

#define LOG_TAG "android.hardware.graphics.allocator@2.0-service"

#include <android/hardware/graphics/allocator/2.0/IAllocator.h>

#include <hardware/gralloc.h>
#include <hardware/hardware.h>
#include <log/log.h>
#include <hidl/LegacySupport.h>

#include <chrono>
#include <cstdarg>
#include <cstdio>
#include <fcntl.h>
#include <thread>
#include <unistd.h>

using android::hardware::defaultPassthroughServiceImplementation;
using android::hardware::graphics::allocator::V2_0::IAllocator;

// Early boot logs are lost because logd may not be ready when this service
// starts, so also write diagnostics to the kernel log (visible in dmesg).
static void klogf(const char* fmt, ...) {
    int fd = open("/dev/kmsg", O_WRONLY | O_CLOEXEC);
    if (fd < 0) return;
    char buf[256];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(buf, sizeof(buf), fmt, ap);
    va_end(ap);
    dprintf(fd, "shamrock-alloc: %s\n", buf);
    close(fd);
}

// The HWC2OnFBAdapter path allocates HW_FB buffers through this allocator
// process. Legacy qcom gralloc only creates the framebuffer handle when the
// fb device has been opened in this process (mapFrameBuffer is called from
// fb_device_open and gated on debug.gralloc.map_fb_memory). Open it here
// (and retry shortly, since the device node / property may not be ready yet).
static bool mapFramebufferOnce() {
    const hw_module_t* module = nullptr;
    int err = hw_get_module(GRALLOC_HARDWARE_MODULE_ID, &module);
    if (err != 0 || module == nullptr) {
        klogf("hw_get_module(gralloc) failed: %d", err);
        return false;
    }
    hw_device_t* device = nullptr;
    err = module->methods->open(module, GRALLOC_HARDWARE_FB0, &device);
    if (err != 0 || device == nullptr) {
        klogf("framebuffer open failed: %d (module %s)", err,
              module->id ? module->id : "?");
        return false;
    }
    klogf("framebuffer mapped (module %s)", module->id ? module->id : "?");
    return true;
}

int main() {
    if (!mapFramebufferOnce()) {
        std::thread([] {
            for (int i = 0; i < 60; i++) {
                std::this_thread::sleep_for(std::chrono::seconds(1));
                if (mapFramebufferOnce()) break;
            }
        }).detach();
    }
    return defaultPassthroughServiceImplementation<IAllocator>(4);
}

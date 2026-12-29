# Derleme ve kurulum

## Gereksinimler

- `repo`, `git`, `git-lfs`, `rsync`
- Python 2 (Android 11 derleme betikleri) ve Python 3
- Kamera uygulaması için `apktool`, `smali`, `baksmali`

## 1. Kaynağı indirme

PixelOS 11 (AOSP `android-11.0.0_r32` tabanlı):

```bash
mkdir ~/pixelos-11 && cd ~/pixelos-11
repo init -u https://github.com/PixelOS-and-Not-So-Pixel/manifest.git -b PixelOS
repo sync -c -j8 --no-clone-bundle --no-tags
```

## 2. Overlay'i uygulama

```bash
cd ~
git clone --depth 1 -b 11.0 https://github.com/adilaytanofficial/pixelos_shamrock.git
cd pixelos_shamrock
PIXELOS_DIR=~/pixelos-11 ./apply_overlay.sh
```

Betik cihaz, vendor ve kernel ağaçlarını kaynağın üzerine kopyalar. Arayüz ve sistem yamaları `device/generalmobile/shamrock/patches/` altındadır; derleme sırasında kendiliğinden uygulanır.

## 3. Kamera uygulaması

ROM derlemesinden önce üretilmelidir:

```bash
~/pixelos-11/device/generalmobile/shamrock/packages/ShamrockCamera/build.sh ~/pixelos-11
```

## 4. Kernel (isteğe bağlı)

Hazır kernel ağaçta bulunur. Yeniden derlemek için, overlay deposunun içinden:

```bash
./build_kernel.sh ~/pixelos-11
```

## 5. ROM

```bash
cd ~/pixelos-11
./build_shamrock.sh bacon 12
```

YouTube, YT Music ve Haritalar ilk açılışta kurulsun isterseniz:

```bash
SHAMROCK_EXTRA_APPS=all ./build_shamrock.sh bacon 12
```

Çıktı: `out/target/product/shamrock/PixelOS_shamrock-*.zip` · Kayıtlar: `out/shamrock-logs/`

## 6. Kurulum

Kilidi açık bootloader ve OrangeFox recovery gerekir. **Aşağıdaki komutlar telefondaki verileri siler; önce yedek alın.**

```bash
adb reboot recovery
adb wait-for-recovery
adb shell twrp wipe system
adb shell twrp wipe cache
adb shell twrp wipe dalvik
adb shell twrp wipe data
adb push ~/pixelos-11/out/target/product/shamrock/PixelOS_shamrock-*.zip /sdcard/rom.zip
adb shell twrp install /sdcard/rom.zip
adb reboot
```

İlk açılış birkaç dakika sürer.

## 7. Kurulumdan sonra kontrol

| Kontrol | Komut ya da işlem | Başarı ölçütü |
|---|---|---|
| Açılış | `adb shell getprop sys.boot_completed` | `1` |
| SELinux | `adb shell getenforce` | `Enforcing` |
| Çökme | `adb logcat -d -b crash` | çökme kaydı yok |
| Şebeke | arama yap, mobil veriyle gezin | ses iki yönlü, internet var |
| Wi-Fi | ağa bağlan | internet erişimi |
| Kamera | fotoğraf ve video çek | dosyalar kaydedilir |

> Bu adımlar sıfırdan indirilmiş bir kaynak ağacında henüz denenmedi.

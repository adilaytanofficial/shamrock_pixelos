# Donanım video çözücü: yarım kaldı (27 Aralık 2026)

Bu klasör **uygulanmış değil**; ağaç ve telefon eski hâlinde. Telefona hiçbir codec dosyası kurulmadı.

## Bulunanlar
- `media_codecs.xml` H.264, HEVC ve VP8 donanım çözücülerini zaten tanımlıyor; eksik olan kütüphaneler.
- `QCOM_SOONG_NAMESPACE` bilerek boş olduğu için video kaynakları derlemeye girmiyor.
- `hardware/qcom-caf/msm8996/media` 3.10 çekirdek için yeni; uygun olan `hardware/qcom/media` (msm8974 klasörü).
- O sürücü `device-tree.patch` içindeki değişikliklerle **derleniyor**, ama kütüphaneler `/system`'e kuruluyor.
- `vendor`'a taşımak için `apply_media_patches.py` `LOCAL_PROPRIETARY_MODULE` ekliyor. Kodlayıcı (`libOmxVenc`) libgui'ye bağlı olduğundan çıkarılıyor.

## Kaldığı yer
Vendor modülleri başlıkları göremiyor (`utils/Log.h`, `media/hardware/OMXPluginBase.h`, `pthread_mutex_lock`).
Betiğin başlık ekleyen son bölümü hiç eşleşmiyor: `(?m)^(?<!\n)` koşulu satır başında sağlanamaz.
Düzeltme: `(?<!\n)` kısmını kaldırmak (`EXTRA` kontrolü zaten tekrar eklemeyi önlüyor).

## Devam etmek için
1. `patch -p1 < patches/wip-hw-video/device-tree.patch` (ağaç kökünde)
2. `apply_media_patches.py` dosyasını `device/generalmobile/shamrock/patches/` içine kopyala ve regex'i düzelt.
3. `./build_shamrock.sh "libOmxVdec libstagefrighthw libOmxCore libc2dcolorconvert"`
4. Çıktıları telefonda `/vendor/lib{,64}` içine kur, `media.omx` servisini yeniden başlat, donanım çözücünün kullanıldığını doğrula.

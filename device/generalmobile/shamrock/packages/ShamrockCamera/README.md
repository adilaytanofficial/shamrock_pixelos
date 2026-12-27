# Kamera (com.shamrock.camera 1.0.0)

Camera Go 2.5.376972576 (stock `CameraGo.apk`) yeniden paketlenmiş hali. APK depoda tutulmaz.

`classes-dex.patch` (`baksmali` çıktısına uygulanır): çekim şablonu 4/5 -> PREVIEW, gece modu gizli, HDR düğmesi sürücünün `hdr` sahne moduna bağlı (`org/shamrock/Hdr`),
ön kamerada rötuş yerine flaş düğmesi, paket adından üretilen adresler.
`pack.py`: paket adı, sürüm, uygulama adı ve ikon. `build.sh [ağaç yolu]`: stok APK'ya yamayı uygular, derler, hizalar, platform anahtarıyla imzalar ve
`prebuilt/camera_go/ShamrockCamera.apk` olarak yazar.

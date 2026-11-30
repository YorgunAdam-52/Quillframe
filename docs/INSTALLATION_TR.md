# Kurulum — Windows

## Hazır taşınabilir ön sürüm (önerilen)

1. [Releases](https://github.com/YorgunAdam-52/Quillframe/releases) sayfasından Windows x64 Portable ZIP dosyasını indir; Source code arşivini seçme.
2. Quillframe klasörünün tamamını yazılabilir bir konuma çıkar.
3. `Quillframe.exe` dosyasını aç. Node.js, Python veya Git'i ayrıca kurman gerekmez.

Ön sürüm dijital olarak imzalanmamıştır. İstersen PowerShell'de `Get-FileHash -Algorithm SHA256 "zip-dosyasinin-yolu"` komutuyla dosya özetini hesaplayıp yayımlanan .sha256 dosyasıyla karşılaştır. Eşleşme, dosyanın yayımlanan özetle aynı olduğunu gösterir; yayımcı kimliğini veya zararlı yazılım bulunmadığını kanıtlamaz.

Uygulamanın bütün klasörlerini birlikte sakla. Açık kaynak dosyaları `resources/app/` altındadır. Kampanya verilerin `data/` klasöründe kalır; `bestiary_packs/` dahil bu klasörü yedekle, herkese açık depoya yükleme. Güncellemeden önce uygulamayı kapat, verileri yedekle, yeni sürümü ayrı klasöre çıkar ve yedeği oraya aktar. Yeni sürümü doğrulayana kadar eski kurulumu sakla.

## Kaynak kodundan hazırlama

Node.js LTS ve standart Python 3.10+ kur (PATH etkin). Kaynak kodunu indir veya klonla. `scripts/build_windows.bat` dosyasını çalıştır. Sonuç `READY_TO_SHARE/Quillframe/` klasöründe oluşturulur. `Quillframe.exe` dosyasını aç veya kaynak klasöründe `scripts/launch_windows.bat` kullan. İlk hazırlama internet gerektirir.

Hata olursa proje kökündeki `HAZIRLAMA_LOG.txt` dosyasını kontrol et. GitHub Actions otomatik paketleme ve testleri gerçekleştirir; gerçek masaüstü etkileşim testi henüz tamamlanmamıştır.

[English guide](INSTALLATION.md) · [Ana sayfa](index.html)

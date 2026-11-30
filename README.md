# Quillframe

**A local-first campaign and encounter workspace for tabletop RPG game masters.**

[English](#english) · [Türkçe](#türkçe) · [Project website](https://yorgunadam-52.github.io/Quillframe/) · [Report an issue](https://github.com/YorgunAdam-52/Quillframe/issues)

> **Publication in progress / Yayın hazırlığında:** This repository currently contains project documentation. The full v2.3.0 application source is not uploaded yet; downloading the repository at this stage will not install Quillframe. / Uygulamanın v2.3.0 kaynak kodu henüz yüklenmedi; şu an depoyu indirmek kurulum için yeterli değildir.

## English

Quillframe keeps campaign notes, linked maps, documents, character sheets, initiative, HP and dice in one desktop workspace. It uses Electron, a local Python service and SQLite. It does not require an AI provider or API key.

### Features
- Layered campaign graph with linked records and documents.
- Encounter tracker, initiative, negative HP and temporary HP.
- D&D Beyond and fillable PDF character import; separate Attacks and Actions tabs; custom actions and items.
- Physical dice with free grabbing, shaking, collisions, local sound effects, critical effects and customizable profiles.
- Turkish and English interface selection, saved independently of campaigns. Imported game content and notes retain their original language. Localization is still being expanded.
- Open-folder Windows distribution: no ASAR packaging of application source files.

### Universal Bestiary
- Optional SRD 2014 or SRD 2024 collection through Open5e, stored locally.
- Import authorized JSON files or a direct public HTTPS JSON URL. No site crawling or automatic commercial library downloads.
- Edit or remove custom packs. Back up `data/bestiary_packs/` separately from campaign backups.
- The SRD source is CC BY 4.0; see third-party notices. User-supplied content is not automatically licensed or redistributed.

### Getting started (Windows, after full source upload)
1. Install Node.js LTS and Python 3.10+ with PATH enabled.
2. Download or clone the complete source repository and extract it to a writable directory.
3. Run `QUILLFRAME_HAZIRLA.bat`.
4. Run `READY_TO_SHARE\Quillframe\Quillframe.exe`.

Back up your local data before updating. First preparation requires internet access. Online integrations depend on third-party availability and terms. Windows desktop testing and live SRD download verification remain outstanding.

## Türkçe

Quillframe, oyun yöneticilerinin kampanya notlarını, katmanlı haritalarını, belgelerini, karakterlerini ve karşılaşmalarını tek masaüstü çalışma alanında yönetmesini sağlayan yerel bir uygulamadır. Yapay zekâ hizmeti veya API anahtarı gerektirmez.

### Özellikler
- Katmanlı kampanya haritası ve bağlantılı belgeler.
- Karşılaşma, inisiyatif, negatif HP ve geçici HP takibi.
- D&D Beyond ve doldurulabilir PDF karakter aktarımı; özel eşya ve aksiyonlar, ayrı saldırı sekmesi.
- Fiziksel 3B zar, fareyle kavrama ve sallama, çarpışma sesleri ve Dice Studio.
- Türkçe ve İngilizce arayüz; içerikler özgün dillerinde kalır. Çeviriler geliştirilmektedir.
- Açık klasör yapısı ve yerel SQLite depolaması.

### Yaratık arşivi
Harici veri kaynakları bölümünden açık lisanslı SRD paketlerini veya kullanım hakkın olan JSON dosyalarını/doğrudan HTTPS JSON adreslerini aktarabilirsin. Otomatik ticari kitap indirme veya site taraması bulunmaz. `data/bestiary_packs/` klasörünü ayrıca yedekle.

### Windows kurulumu (kaynak kodu yüklendikten sonra)
1. Node.js LTS ve Python 3.10+ kur.
2. Tam kaynak kodunu indirip yazılabilir bir klasöre çıkar.
3. `QUILLFRAME_HAZIRLA.bat` dosyasını çalıştır.
4. `READY_TO_SHARE\Quillframe\Quillframe.exe` dosyasını aç.

Güncellemeden önce kişisel verilerini yedekle. İlk hazırlama için internet gerekir. Windows masaüstü ve canlı SRD indirme testleri henüz tamamlanmamıştır.

## License / Lisans

[MIT](LICENSE) for Quillframe's original source and documentation. Third-party runtimes, services, trademarks and game content retain their own licenses and rights. See [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt). Not affiliated with Wizards of the Coast, D&D Beyond or Open5e. No commercial rulebook content or personal campaign documents are bundled.

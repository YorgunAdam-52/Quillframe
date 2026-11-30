<p align="center">
  <img src="docs/assets/quillframe-mark.png" alt="Quillframe logo" width="120">
</p>

# Quillframe

[![Windows build](https://github.com/YorgunAdam-52/Quillframe/actions/workflows/windows-portable.yml/badge.svg)](https://github.com/YorgunAdam-52/Quillframe/actions/workflows/windows-portable.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-gold.svg)](LICENSE)

**[Download Windows v2.3.0 (preview)](https://github.com/YorgunAdam-52/Quillframe/releases/download/v2.3.0/Quillframe-v2.3.0-Windows-x64-Portable.zip)** · **[Windows Releases](https://github.com/YorgunAdam-52/Quillframe/releases)**

**[Windows v2.3.0 ön sürümünü indir](https://github.com/YorgunAdam-52/Quillframe/releases/download/v2.3.0/Quillframe-v2.3.0-Windows-x64-Portable.zip)**

[Installation](docs/INSTALLATION.md) · [Türkçe kurulum](docs/INSTALLATION_TR.md) · [Roadmap](docs/ROADMAP.md) · [Security](SECURITY.md) · [Test report](docs/TEST_REPORT.md)

**A local-first campaign and encounter workspace for tabletop RPG game masters.**

[English](#english) · [Türkçe](#türkçe) · [Project website](https://yorgunadam-52.github.io/Quillframe/)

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
- Open the Bestiary and expand External data sources. Download the SRD 2014 or SRD 2024 collection through Open5e (internet required once); the records are saved locally.
- Import authorized JSON files or a direct public HTTPS JSON URL, with a unique pack ID. Supported formats: creature array, `monster`, `monsters`, `creatures`, `results` or a single complete statblock; unresolved `_copy` entries and duplicate names are rejected. No site crawling or automatic commercial library downloads.
- Edit custom packs using the JSON editor; delete local packs when no longer needed. Imported packs are global, not included in campaign backups. Back up `data/bestiary_packs/` separately.
- The SRD source is CC BY 4.0, see notices. User-supplied content is not automatically licensed or redistributed.

### Windows portable preview
[Windows builds and releases](https://github.com/YorgunAdam-52/Quillframe/releases) · [Build status](https://github.com/YorgunAdam-52/Quillframe/actions/workflows/windows-portable.yml)

For Windows x64, download the portable ZIP (not the source ZIP), extract the entire folder, and run `Quillframe.exe`. Node.js and Python are bundled. The preview is unsigned; automated checks do not replace interactive Windows testing. Back up `data/` before upgrading.

### Getting started from source (Windows)
1. Install Node.js LTS and a standard Python 3.10+ installation with PATH enabled.
2. Download or clone this source repository. Extract it to a writable directory.
3. Run `scripts/build_windows.bat`. It downloads Electron/PDF.js and builds the visible runtime folder.
4. Run `READY_TO_SHARE\Quillframe\Quillframe.exe`.

Your local `data/` directory holds campaign data; back it up before replacing an installation. The first build requires internet access. The core workspace runs locally; online integrations need internet access and are subject to third-party availability and terms. Do not publish campaign data or personal character files.

### Languages and development
The language selector in the top bar saves the preference in the local SQLite metadata and reloads the interface. Translation catalog: `app/i18n/catalog.json` and generated `catalog.js`. Marked UI strings are translated by `runtime.js`; campaign data is not translated. New UI strings should be added to the catalog and explicitly localized at the rendering boundary. See `docs/LOCALIZATION.md`.

Run the synthetic regression tests with `node tests/core.test.cjs`, `node tests/character_import.test.cjs`, `node tests/dicephysics.test.cjs`, `node tests/studio_physics.test.cjs`, `node tests/diceui.test.cjs` and `python tests/backend_test.py`. Browser tests need Playwright and Chromium. Windows desktop testing is still required.

## Türkçe

Quillframe, oyun yöneticilerinin kampanya notlarını, katmanlı haritalarını, belgelerini, karakterlerini ve karşılaşmalarını tek masaüstü çalışma alanında yönetmesini sağlayan yerel bir uygulamadır. Yapay zekâ hizmeti veya API anahtarı gerektirmez.

### Özellikler
- Katmanlı kampanya haritası ve bağlantılı belgeler.
- Karşılaşma, inisiyatif, negatif HP ve geçici HP takibi.
- D&D Beyond ve doldurulabilir PDF karakter aktarımı; özel eşya ve aksiyonlar, ayrı saldırı sekmesi.
- Fiziksel 3B zar, fareyle kavrama ve sallama, çarpışma sesleri ve Dice Studio.
- Türkçe ve İngilizce arayüz seçimi; dil tercihi kampanyadan bağımsız saklanır. Kaynak kitap içerikleri ve oyuncu notları çevrilmez. Arayüz çevirileri geliştirilmeye devam etmektedir.
- Açık klasör yapısı: kaynak dosyaları ASAR içine paketlenmez.

### Yaratık arşivi
Harici veri kaynakları bölümünden SRD 2014/2024 paketini indir veya kullanım hakkın olan JSON dosyasını/doğrudan HTTPS JSON adresini aktar. Site taraması, hazır ticari kütüphane adresi ve otomatik ticari kitap indirme yoktur. Özel paketleri JSON editörüyle düzenleyebilirsin. Paketler kampanyadan bağımsızdır; `data/bestiary_packs/` klasörünü ayrıca yedekle.

### Hazır Windows ön sürümü
[Windows indirmeleri](https://github.com/YorgunAdam-52/Quillframe/releases) · [Derleme durumu](https://github.com/YorgunAdam-52/Quillframe/actions/workflows/windows-portable.yml)

Windows x64 portable ön sürüm ZIP dosyasını indir, klasörün tamamını çıkar ve `Quillframe.exe` dosyasını aç. Node.js ve Python pakete dahildir. Ön sürüm imzasızdır; otomatik testler etkileşimli Windows testinin yerini tutmaz. Güncellemeden önce `data/` klasörünü yedekle.

### Kaynaktan Windows kurulumu
1. Node.js LTS ve Python 3.10+ kurulu olmalı.
2. Kaynak kodunu indirip yazılabilir bir klasöre çıkar.
3. `scripts/build_windows.bat` dosyasını çalıştır.
4. `READY_TO_SHARE\Quillframe\Quillframe.exe` dosyasını aç.

Kampanyaların `data/` klasöründe kalır. Güncellemeden önce yedek al. İlk hazırlama için internet gerekir. Online entegrasyonlar üçüncü taraf servislerinin erişimine ve kullanım koşullarına tabidir.

### Lisans / License
MIT for Quillframe's original source and project documentation. Third-party runtimes, services, trademarks and game content retain their own licenses and rights. See [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt). Not affiliated with Wizards of the Coast, D&D Beyond, or Open5e. No commercial rulebook content or personal campaign documents are bundled.

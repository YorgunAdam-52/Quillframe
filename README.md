# Quillframe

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

### Getting started (Windows)
1. Install Node.js LTS and a standard Python 3.10+ installation with PATH enabled.
2. Download or clone this source repository. Extract it to a writable directory.
3. Run `QUILLFRAME_HAZIRLA.bat`. It downloads Electron/PDF.js and builds the visible runtime folder.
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

### Windows kurulumu
1. Node.js LTS ve Python 3.10+ kurulu olmalı.
2. Kaynak kodunu indirip yazılabilir bir klasöre çıkar.
3. `QUILLFRAME_HAZIRLA.bat` dosyasını çalıştır.
4. `READY_TO_SHARE\Quillframe\Quillframe.exe` dosyasını aç.

Kampanyaların `data/` klasöründe kalır. Güncellemeden önce yedek al. İlk hazırlama için internet gerekir. Online entegrasyonlar üçüncü taraf servislerinin erişimine ve kullanım koşullarına tabidir.

### Lisans / License
MIT for Quillframe's original source and project documentation. Third-party runtimes, services, trademarks and game content retain their own licenses and rights. See [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt). Not affiliated with Wizards of the Coast, D&D Beyond, or Open5e. No commercial rulebook content or personal campaign documents are bundled.

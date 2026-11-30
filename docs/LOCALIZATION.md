# Localization / Yerelleştirme

`app/i18n/catalog.json` is the editable dictionary (original UI literal → `tr` and `en`). `catalog.js` is generated from it; keep the original key order stable, since `<!--qfi:N-->` markers and `data-qfi-*` attributes refer to numeric key indices. New entries go at the end. Use `window.QFI?.t(label) ?? label` for dynamic UI labels and warnings. Never apply translation to user-entered content, imported rules, identifiers, roll formulas, item definitions, or stored status keys. Keep option values stable when translating labels.

`/api/app/language` stores the global preference in SQLite metadata; `index.html` is served with the correct language attribute. The language selector flushes unsaved campaign changes before reloading. If the save fails, the current language stays active.

Coverage is substantial but not complete: untranslated messages and mixed dynamic labels may remain. Please report screenshots and exact strings; include the screen, language and steps. Native OS dialogs and source material are outside the catalog.

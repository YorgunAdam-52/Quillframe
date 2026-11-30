from pathlib import Path
import json
p = Path(__file__).resolve().parents[1] / 'app' / 'i18n'
entries = json.loads((p/'catalog.json').read_text(encoding='utf-8'))
(p/'catalog.js').write_text('/* Generated from catalog.json; UI only. */\nwindow.QFI_CATALOG='+json.dumps(entries,ensure_ascii=False,separators=(',',':'))+';\nwindow.QFI_KEYS='+json.dumps(list(entries),ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')

"""Browser-only localization test, without network navigation or Electron."""
import re,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'app'
source=re.sub(r'<script\b[^>]*>.*?</script>','',(root/'index.html').read_text(),flags=re.S|re.I)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 for lang,expected,enc,attack,placeholder in [('en','Players','Encounter','Attacks','NPC, event, document, note...'),('tr','Oyuncular','Karşılaşma','Saldırılar','NPC, olay, belge, not...')]:
  page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(source.replace('<html lang="tr">',f'<html lang="{lang}">'))
  for f in ['i18n/catalog.js','i18n/runtime.js']:page.add_script_tag(content=(root/f).read_text())
  assert page.locator('[data-view="players"]').inner_text().strip()==expected
  assert page.locator('[data-view="encounter"]').inner_text().strip()==enc
  assert page.locator('#graphSearch').get_attribute('placeholder')==placeholder
  page.evaluate("""()=>{const box=document.createElement('div');box.innerHTML='<div class="player-tabs"><button>Attacks</button></div><div class="party-name">Kayıt</div><div class="feature-note">Saldırı</div>';document.body.append(box)}""")
  page.wait_for_timeout(50)
  assert page.locator('.player-tabs button').last.inner_text().strip()==attack
  assert page.locator('.party-name').last.inner_text()=='Kayıt'
  assert page.locator('.feature-note').last.inner_text()=='Saldırı'
  assert not errors,errors
  print('PASS',lang,'static UI, placeholder, dynamic tabs, untouched player name and feature text')
  page.close()
 b.close()

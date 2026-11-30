from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox']); page=b.new_page(viewport={'width':1400,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<html><body style="background:#26332a;color:white"><button id="under" style="position:absolute;left:20px;top:20px" onclick="window.clicks++">Underlying control</button><div id="other" style="position:absolute;left:30px;top:100px">Quillframe</div></body></html>')
 page.add_style_tag(content=(root/'app/combat.css').read_text())
 page.add_script_tag(content="""var state={diceAnimation:true,diceLog:[],party:[],encounter:[]},runtime={rollMode:'normal'},clicks=0;function getState(){return state}function setState(p){Object.assign(state,p)}function party(){return state.party}function encounter(){return state.encounter}function diceLog(){return state.diceLog}function renderParty(){}function renderEncounter(){}function renderLogInto(){}function esc(s){return s}function uid(){return Math.random().toString()}function signed(n){return n>=0?'+'+n:String(n)}function initSaved(){}""")
 for f in ['combat.js','dicephysics.js','dice3d.js']:page.add_script_tag(content=(root/'app'/f).read_text())
 page.evaluate("rollD20Named('DM','Test',3)")
 assert page.locator('.qf-dice-live').count()==1 and page.locator('[aria-modal=true]').count()==0
 assert page.evaluate("getComputedStyle(document.querySelector('.qf-dice-live')).pointerEvents")=='none'
 assert page.evaluate("document.querySelector('.qf-dice-live canvas').getContext('2d').getImageData(10,10,1,1).data[3]")==0
 page.locator('#under').click();assert page.evaluate('clicks')==1
 rect=page.locator('.qf-dice-hit').bounding_box();x=rect['x']+rect['width']/2;y=rect['y']+rect['height']/2
 page.mouse.move(x,y);page.mouse.down();page.mouse.move(x-100,y+80,steps=8);page.mouse.up()
 assert page.evaluate('state.diceLog.length')==0
 page.locator('#under').click();assert page.evaluate('clicks')==2
 page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000)
 assert page.evaluate('state.diceLog.length')==1
 page.locator('[data-throw]').click();page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000)
 assert page.evaluate('state.diceLog.length')==2
 page.wait_for_function("!document.querySelector('.qf-dice-live')",timeout=9000)
 assert not errors,errors
 print('PASS real Chromium isolated DOM: transparent canvas / underlying controls / pointer drag / repeat / auto clear / log')
 b.close()

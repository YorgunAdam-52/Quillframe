from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox']);page=b.new_page(viewport={'width':1400,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<html><body><button id="under" style="position:absolute;left:20px;top:20px" onclick="window.clicks++">Underlying control</button></body></html>')
 for f in ['style.css','combat.css']:page.add_style_tag(content=(root/'app'/f).read_text())
 page.add_script_tag(content="""var state={diceAnimation:true,diceLog:[],party:[],encounter:[]},runtime={rollMode:'normal'},clicks=0;function getState(){return state}function setState(p){Object.assign(state,p)}function party(){return state.party}function encounter(){return state.encounter}function diceLog(){return state.diceLog}function renderParty(){}function renderEncounter(){}function renderLogInto(){}function esc(s){return s}function uid(){return Math.random().toString()}function signed(n){return n>=0?'+'+n:String(n)}function initSaved(){}""")
 for f in ['combat.js','dicephysics.js','dice3d.js']:page.add_script_tag(content=(root/'app'/f).read_text())
 page.evaluate("rollD20Named('DM','Hold test',3)")
 assert page.evaluate("getComputedStyle(document.querySelector('.qf-dice-strip')).backgroundColor")=='rgb(17, 26, 23)'
 assert page.evaluate("getComputedStyle(document.querySelector('.qf-dice-live .result')).color")=='rgb(255, 241, 216)'
 page.locator('#under').click();assert page.evaluate('clicks')==1
 centroid='''()=>{const c=document.querySelector('.qf-dice-live canvas'),a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let sx=0,sy=0,n=0;for(let y=0;y<c.height;y+=3)for(let x=0;x<c.width;x+=3){const i=(y*c.width+x)*4;if(a[i+3]>180&&a[i]>65){sx+=x;sy+=y;n++}}return [sx/n,sy/n]}'''
 rect=page.locator('.qf-dice-hit').bounding_box();x=rect['x']+rect['width']/2;y=rect['y']+rect['height']/2
 page.mouse.move(x,y);page.mouse.down();page.mouse.move(120,180,steps=12)
 a=page.evaluate(centroid);assert a[0]<210 and a[1]<260,a
 before=page.locator('canvas').evaluate('(c)=>c.toDataURL()')
 page.mouse.move(1220,650,steps=15);a=page.evaluate(centroid);assert a[0]>1100 and a[1]>550,a
 page.mouse.move(120,180,steps=15);after=page.locator('canvas').evaluate('(c)=>c.toDataURL()');assert before!=after
 page.wait_for_timeout(750);assert page.evaluate('state.diceLog.length')==0;assert page.locator('.result').inner_text()=='Zar elinde'
 page.mouse.up();assert page.evaluate('state.diceLog.length')==0
 page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000)
 assert page.evaluate('state.diceLog.length')==1
 a=page.evaluate(centroid);assert a[0]<320,a
 # Re-grab a settled die, carry it to right side, then drop; no new modal.
 rect=page.locator('.qf-dice-hit').bounding_box();page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2);page.mouse.down();page.mouse.move(1300,220,steps=15);a=page.evaluate(centroid);assert a[0]>1150,a
 page.wait_for_timeout(350);assert page.evaluate('state.diceLog.length')==1;page.mouse.up()
 page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000);assert page.evaluate('state.diceLog.length')==2
 assert not errors,errors
 print('PASS hold / shake / cross viewport / no log until released and settled / stationary drop / re-grab / HUD contrast / background control')
 b.close()

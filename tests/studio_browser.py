from playwright.sync_api import sync_playwright
from pathlib import Path
import shutil, io, wave, struct, math
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']);page=b.new_page(viewport={'width':1400,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<html><body><div class="top-actions"></div><button id="under" style="position:absolute;left:20px;top:70px" onclick="window.clicks++">Underlying</button></body></html>')
 for f in ['style.css','combat.css']:page.add_style_tag(content=(root/'app'/f).read_text())
 page.add_script_tag(content="""var state={diceAnimation:true,diceLog:[],party:[{name:'Hero'}],encounter:[]},runtime={rollMode:'normal'},clicks=0;function getState(){return state}function setState(p){Object.assign(state,p)}function party(){return state.party}function encounter(){return state.encounter}function diceLog(){return state.diceLog}function renderParty(){}function renderEncounter(){}function renderLogInto(){}function esc(s){return s}function uid(){return Math.random().toString()}function signed(n){return n>=0?'+'+n:String(n)}function initSaved(){}window.soundCalls=[];const orig=AudioContext.prototype.createOscillator;AudioContext.prototype.createOscillator=function(){soundCalls.push('osc');return orig.call(this)};""")
 for f in ['combat.js','dicephysics.js','dice_assets/presets.js','dice_studio.js','dice3d.js']:page.add_script_tag(content=(root/'app'/f).read_text())
 page.evaluate("window.dispatchEvent(new Event('quill-datastore-status'))")
 page.locator('#qfDiceStudio').click();assert page.locator('[data-presets] option').count()==15
 page.locator('[data-presets]').select_option('oak');page.locator('[data-name]').fill('Red Oak');page.locator('[data-base]').fill('#81252f');page.locator('[data-ink]').fill('#ee625b');page.locator('[data-font]').select_option('Times New Roman');page.locator('[data-size]').fill('90');page.locator('[data-save]').click();assert page.evaluate("QFDiceStudio.get().baseColor")=='#81252f'
 page.locator('[data-actor]').fill('Hero');page.locator('[data-assign]').click();page.locator('[data-presets]').select_option('frozen');page.locator('[data-use]').click();assert page.evaluate("QFDiceStudio.get('Hero').material")=='wood';assert page.evaluate('QFDiceStudio.get().material')=='glass'
 assert page.locator('.qf-studio canvas').evaluate('(c)=>c.getContext("2d").getImageData(180,130,1,1).data[3]')>0
 page.locator('[data-test="impact"]').click();page.wait_for_function('soundCalls.length>0');page.locator('[data-test="crit"]').click();page.wait_for_timeout(100)
 stream=io.BytesIO()
 with wave.open(stream,'wb') as w:
  w.setparams((1,2,16000,0,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',int(3000*math.sin(i*.2))) for i in range(1600)))
 page.locator('[data-sound="fail"]').set_input_files({'name':'fail.wav','mimeType':'audio/wav','buffer':stream.getvalue()});page.wait_for_function("!!state.diceStudio.audio.custom.fail");assert page.locator('[data-soundname="fail"]').inner_text()=='fail.wav'
 page.locator('[data-close]').click();page.evaluate("rollD20Named('Hero','Attack',3)");assert page.locator('.qf-dice-live').count()==1;assert page.locator('.qf-studio').count()==0;page.locator('#under').click();assert page.evaluate('clicks')==1
 rect=page.locator('.qf-dice-hit').bounding_box();page.mouse.move(rect['x']+rect['width']/2,rect['y']+rect['height']/2);page.mouse.down();page.mouse.move(150,150,steps=10);page.mouse.move(1150,550,steps=12);page.wait_for_timeout(400);assert page.evaluate('state.diceLog.length')==0;page.mouse.up();page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000);assert page.evaluate('state.diceLog.length')==1
 page.locator('.qf-dice-live [data-close]').click();page.evaluate("window.dispatchEvent(new CustomEvent('qf-roll',{detail:{actor:'Hero',crit:true}}))");assert page.locator('.qf-critical.crit').count()>=1;page.evaluate("window.dispatchEvent(new CustomEvent('qf-roll',{detail:{actor:'Hero',fumble:true}}))");assert page.locator('.qf-critical.fail').count()>=1
 assert not errors,errors
 print('PASS Chromium Studio: preview, 15 presets, custom save, actor assignment, sound synthesis calls, WAV import, free grab, delayed log, critical UI')
 b.close()

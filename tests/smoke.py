"""Linux/Windows browser integration test; requires playwright and Chromium; no network calls."""
import os,sys,subprocess,tempfile,json,base64,shutil,time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    data=Path(tmp);cache=data/'cache';cache.mkdir();(cache/'index.json').write_text('{"XMM":"bestiary-xmm.json"}');(cache/'bestiary-xmm.json').write_text('{"monster":[{"name":"Test Goblin","source":"XMM","size":["S"],"type":"humanoid","cr":"1/4","hp":{"average":7},"ac":[12],"str":8,"dex":14,"con":10,"int":10,"wis":10,"cha":10}]}')
    token='smoke-test-token';proc=subprocess.Popen([sys.executable,'-u',str(ROOT/'backend/server.py'),'--data',str(data)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'QF_TOKEN':token},text=True)
    try:
        port=json.loads(proc.stdout.readline())['port'];url=f'http://127.0.0.1:{port}'
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox']);ctx=browser.new_context(extra_http_headers={'X-Quillframe-Token':token});page=ctx.new_page();errs=[];page.on('pageerror',lambda err:errs.append(str(err)));page.on('dialog',lambda d:d.accept());page.goto(url);page.wait_for_function("document.getElementById('serverStatus').textContent.includes('Open Folder hazır')",timeout=12000);page.wait_for_function("!!window.QFRC");page.evaluate('QFRC.close()');print('PASS startup / no UI init warning')
            page.evaluate("saveParty([{id:'p1',name:'Hero',hpMax:12,hpCurrent:3,tempHp:5,ac:15,abilities:{str:12,dex:12,con:12,int:10,wis:10,cha:10}}]);addPlayerEncounterById('p1')")
            page.locator('.combatant [data-dmg]').fill('7');page.locator('.combatant [data-act=dmg]').click();assert page.evaluate('encounter()[0].hpCurrent')==1 and page.evaluate('party()[0].tempHp')==0
            page.locator('.combatant [data-dmg]').fill('6');page.locator('.combatant [data-act=dmg]').click();assert page.evaluate('encounter()[0].hpCurrent')==-5 and page.evaluate('party()[0].hpCurrent')==-5
            page.locator('.combatant [data-act=temp]').click();page.locator('#tempEdit').fill('4');page.locator('#tempSave').click();assert page.evaluate('party()[0].tempHp')==4
            page.locator('.combatant [data-dmg]').fill('30');page.locator('.combatant [data-act=heal]').click();assert page.evaluate('encounter()[0].hpCurrent')==12 and page.evaluate('party()[0].tempHp')==4;print('PASS HP, temp, negative, healing, party sync')
            page.evaluate("setTimerMode('countdown');document.getElementById('countdownMinutes').value='0.05';document.getElementById('countdownMinutes').dispatchEvent(new Event('change'));timerStart()")
            page.wait_for_timeout(1250);assert page.locator('#encTimerDisplay').inner_text() in ('00:00:02','00:00:01');page.evaluate('timerPause()');t=page.locator('#encTimerDisplay').inner_text();page.wait_for_timeout(300);assert t==page.locator('#encTimerDisplay').inner_text();page.evaluate('timerStart()');page.wait_for_timeout(2600);assert page.locator('#encTimerDisplay').inner_text()=='00:00:00';assert not page.evaluate('timerState().running');print('PASS live timer, pause, expiry')
            page.evaluate("setRollMode('adv');rollD20Named('Hero','Test',2);rollFormulaNamed('Hero','Damage','2d6+3')");assert page.evaluate('diceLog().length')==2;assert page.evaluate('diceLog()[1].raw.length')==2;assert page.evaluate("parseFormula('2d6++')") is None
            page.locator('#qfDiceMode').click();page.locator('button[onclick="encQuickRoll(6)"]').click();assert page.locator('.qf-dice-live').count()==1;before=page.evaluate('diceLog().length');page.locator('[data-throw]').click();assert page.evaluate('diceLog().length')==before;page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000);assert page.evaluate('diceLog().length')==before+1;assert page.locator('.qf-dice-live .result').inner_text().startswith(str(page.evaluate('diceLog()[0].total'))+' •');page.locator('[data-throw]').click();page.wait_for_function("document.querySelector('[data-throw]')?.textContent==='Tekrar At'",timeout=25000);assert page.evaluate('diceLog().length')==before+2;page.locator('[data-close]').click();print('PASS animated + quick dice / unified log')
            page.evaluate("switchView('screen');setWorkspaceTab('documents')");page.locator('#workspaceDocUpload').set_input_files({'name':'test.txt','mimeType':'text/plain','buffer':b'Test document body'});page.wait_for_function("document.getElementById('documentList').textContent.includes('test.txt')");assert page.evaluate('runtime.documents.length')==1;print('PASS document upload and graph sync')
            page.evaluate('QuillDataStore.flushNow()');page.reload();page.wait_for_function("document.getElementById('serverStatus').textContent.includes('Open Folder hazır')");assert page.evaluate('party()[0].hpCurrent')==12;assert page.evaluate('diceLog().length')==4;print('PASS persistent state')
            print('JS_ERRORS',errs);assert not errs;browser.close()
        # Unauthorized caller rejected, backup and campaign routing tested through HTTP.
        import urllib.request,urllib.error
        try:urllib.request.urlopen(url+'/api/state');raise AssertionError('unauthenticated request accepted')
        except urllib.error.HTTPError as e:assert e.code==403
        def api(path,p=None):
            req=urllib.request.Request(url+path,headers={'X-Quillframe-Token':token,'Content-Type':'application/json'},data=None if p is None else json.dumps(p).encode());return json.load(urllib.request.urlopen(req))
        old=api('/api/state')['campaignId'];b=api('/api/backups/create',{});new=api('/api/campaigns/create',{'name':'Other'})['campaignId'];assert new!=old and api('/api/state')['state']=={};api('/api/backups/restore',{'file':b['file'],'mode':'new'});assert api('/api/documents/list')['documents'][0]['name']=='test.txt';print('PASS auth, campaign isolation, backup restore')
    finally:
        proc.stdin.close();proc.wait(timeout=10);print('PASS server shutdown on owner stdin EOF')

"""Integration test: browser uses real local backend through Playwright routing."""
import json, os, shutil, subprocess, sys, tempfile, urllib.request, urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
TOKEN='localization-test-only'
with tempfile.TemporaryDirectory() as d:
    data=Path(d); cache=data/'cache'; cache.mkdir(); (cache/'index.json').write_text('{"XMM":"bestiary-xmm.json"}'); (cache/'bestiary-xmm.json').write_text('{"monster":[]}')
    def start():
        proc=subprocess.Popen([sys.executable,'-u',str(ROOT/'backend/server.py'),'--data',d],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'QF_TOKEN':TOKEN},text=True)
        url='http://127.0.0.1:'+str(json.loads(proc.stdout.readline())['port'])
        return proc,url
    proc,url=start()
    def req(route,p=None):
        r=urllib.request.Request(url+route,headers={'X-Quillframe-Token':TOKEN,'Content-Type':'application/json'},data=json.dumps(p).encode() if p is not None else None)
        return json.load(urllib.request.urlopen(r,timeout=10))
    try:
        assert req('/api/app/language')['language']=='tr'
        cid=req('/api/state')['campaignId']
        # Data containing a word identical to a UI label must not be translated.
        req('/api/state/save',{'_campaignId':cid,'party':[{'id':'hero','name':'Kayıt','classLevel':'Fighter 4','hpMax':20,'hpCurrent':-3,'tempHp':4,'abilities':{'str':16},'actions':[{'name':'Saldırı','label':'Action','displayAsAttack':True,'toHit':5,'damage':'1d8+3','damageType':'Piercing'}]}]})
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=shutil.which('chromium') or None,args=['--no-sandbox']);page=browser.new_page(viewport={'width':1500,'height':950});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            def route(r):
                path=r.request.url.split('http://quillframe.test',1)[1]
                # PDF.js is installed only by Windows preparation; not needed by this test.
                if path.startswith('/vendor/'):
                    r.fulfill(status=200,content_type='text/javascript',body='export const GlobalWorkerOptions={};');return
                request=urllib.request.Request(url+path,headers={'X-Quillframe-Token':TOKEN,'Content-Type':'application/json'},data=r.request.post_data_buffer if r.request.method=='POST' else None)
                try:
                    with urllib.request.urlopen(request,timeout=8) as response:r.fulfill(status=response.status,body=response.read(),headers={'Content-Type':response.headers['Content-Type']})
                except urllib.error.HTTPError as e:r.fulfill(status=e.code,body=e.read(),content_type='application/json')
            page.route('http://quillframe.test/**',route)
            page.goto('http://quillframe.test/',wait_until='domcontentloaded');page.wait_for_function('window.QuillDataStore?.status()?.ready',timeout=12000)
            page.wait_for_timeout(500)
            assert page.locator('html').get_attribute('lang')=='tr'
            assert page.locator('[data-view="players"]').inner_text().strip()=='Oyuncular'
            # Check actual preference persists when switching, including after a reload.
            page.locator('#qfiLanguage').select_option('en');page.wait_for_function("document.documentElement.lang==='en' && window.QuillDataStore?.status()?.ready",timeout=12000)
            page.wait_for_timeout(400)
            assert req('/api/app/language')['language']=='en'
            assert page.locator('[data-view="players"]').inner_text().strip()=='Players'
            assert page.locator('[data-view="encounter"]').inner_text().strip()=='Encounter'
            assert page.locator('#graphSearch').get_attribute('placeholder')=='NPC, event, document, note...'
            page.evaluate("runtime.selectedPlayerId='hero'; renderPlayerDetail()")
            page.wait_for_timeout(100)
            assert page.locator('.party-name').filter(has_text='Kayıt').count()>0
            assert page.locator('.player-tabs button').filter(has_text='Attacks').count()>0
            assert page.evaluate("party()[0].name==='Kayıt' && party()[0].hpCurrent===-3 && party()[0].tempHp===4 && party()[0].actions[0].name==='Saldırı'")
            page.reload(wait_until='domcontentloaded');page.wait_for_function("document.documentElement.lang==='en' && window.QuillDataStore?.status()?.ready",timeout=12000)
            assert page.locator('#qfiLanguage').input_value()=='en'
            page.locator('#qfiLanguage').select_option('tr');page.wait_for_function("document.documentElement.lang==='tr' && window.QuillDataStore?.status()?.ready",timeout=12000)
            page.evaluate("runtime.selectedPlayerId='hero'; renderPlayerDetail()")
            page.wait_for_timeout(100)
            assert page.locator('.player-tabs button').filter(has_text='Saldırılar').count()>0
            assert page.evaluate("party()[0].actions[0].name==='Saldırı'")
            assert not errors, errors
            browser.close()
        req('/api/app/language',{'language':'en'});proc.stdin.close();proc.wait(timeout=10);proc,url=start();assert req('/api/app/language')['language']=='en';assert req('/api/state')['campaignId']==cid
        print('PASS two-language browser UI, character tabs, placeholder, unchanged names/actions/HP, reload, process restart')
    finally:
        if proc.poll() is None:proc.stdin.close();proc.wait(timeout=10)

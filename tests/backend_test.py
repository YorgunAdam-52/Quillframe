import base64,os,sys,json,sqlite3,tempfile,subprocess,urllib.request,urllib.error,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    p=Path(d);legacy=p/'old';legacy.mkdir();(legacy/'documents').mkdir();(legacy/'backups').mkdir();db=sqlite3.connect(legacy/'quillframe.db');db.executescript('CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT);CREATE TABLE campaigns(id TEXT PRIMARY KEY,name TEXT,state_json TEXT,created_at INTEGER,updated_at INTEGER);');db.execute('INSERT INTO campaigns VALUES(?,?,?,?,?)',('old1','Example Campaign',json.dumps({'party':[{'name':'Hero','hpCurrent':-3}],'aiProvider':'gemini'}),1,2));db.executemany('INSERT INTO meta VALUES(?,?)',[('current_campaign_id','old1'),('first_run_complete','1'),('ai_model_gemini','old')]);db.commit();db.close();(legacy/'documents'/'old1--abc__old.txt').write_text('Legacy file');data=p/'new';cache=data/'cache';cache.mkdir(parents=True);(cache/'index.json').write_text('{"XMM":"bestiary-xmm.json"}');(cache/'bestiary-xmm.json').write_text('{"monster":[{"name":"Test Goblin","source":"XMM","type":"humanoid","cr":"1/4"}]}');token='test';proc=subprocess.Popen([sys.executable,'-u',str(ROOT/'backend/server.py'),'--data',str(data),'--legacy',str(legacy)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'QF_TOKEN':token},text=True)
    try:
        url='http://127.0.0.1:'+str(json.loads(proc.stdout.readline())['port'])
        def api(route,p=None,auth=True):
            req=urllib.request.Request(url+route,headers={'X-Quillframe-Token':token if auth else '', 'Content-Type':'application/json'},data=None if p is None else json.dumps(p).encode());return json.load(urllib.request.urlopen(req,timeout=5))
        assert api('/api/state')['state']['party'][0]['hpCurrent']==-3;assert 'aiProvider' not in api('/api/state')['state'];assert api('/api/documents/list')['documents'][0]['name']=='old.txt';assert (legacy/'documents'/'old1--abc__old.txt').exists();print('PASS old SQLite migration (non-destructive) / old documents')
        try:api('/api/state',auth=False);raise AssertionError('unauthenticated')
        except urllib.error.HTTPError as e:assert e.code==403
        try:api('/api/ai/assist',{});raise AssertionError('AI endpoint exists')
        except urllib.error.HTTPError as e:assert e.code==400
        print('PASS authentication / no AI endpoint')
        assert api('/api/bestiary/index')['sources']=={} # legacy cache is never read
        creature={'name':'Test Creature','type':'humanoid','ac':[12],'hp':{'average':10},'str':10,'dex':10,'con':10,'int':10,'wis':10,'cha':10,'cr':'1/4'}
        try:api('/api/bestiary/import',{'code':'test','payload':[creature]});raise AssertionError('missing authorization')
        except urllib.error.HTTPError as e:assert e.code==400
        assert api('/api/bestiary/import',{'code':'test','payload':{'monster':[creature]},'authorized':True})['count']==1
        assert api('/api/bestiary/index')['sources']=={'test':'test'}
        assert api('/api/bestiary/source?source=test')['monster'][0]['name']=='Test Creature'
        assert api('/api/bestiary/search-all?q=creature')['results'][0]['source']=='test'
        api('/api/bestiary/delete',{'code':'test'});assert api('/api/bestiary/index')['sources']=={}
        print('PASS local Bestiary import / search / delete / rights confirmation / no old cache')
        doc=api('/api/documents/upload',{'name':'test.txt','data':base64.b64encode(b'Test document body').decode()})['document'];assert api('/api/documents/text?stored='+doc['stored'])['text']=='Test document body';old=api('/api/state')['campaignId'];api('/api/state/save',{'_campaignId':old,'graphLayers':{'root':{'nodes':[{'id':'a','documentStored':doc['stored']}],'edges':[]}},'party':[{'hpCurrent':-5,'tempHp':3}]});b=api('/api/backups/create',{});new=api('/api/campaigns/create',{'name':'Other'})['campaignId'];assert new!=old and api('/api/state')['state']=={};assert not api('/api/documents/list')['documents'];rest=api('/api/backups/restore',{'file':b['file'],'mode':'new'});st=api('/api/state')['state'];assert st['party'][0]['hpCurrent']==-5;assert st['graphLayers']['root']['nodes'][0]['documentStored'].startswith(rest['campaignId']+'--');assert len(api('/api/documents/list')['documents'])==2;print('PASS upload / state save / campaign isolation / .qframe restore and document links')
        req=urllib.request.Request(url+'/',headers={'X-Quillframe-Token':token});assert 'Quillframe' in urllib.request.urlopen(req).read().decode();print('PASS frontend static file delivery')
    finally:
        proc.stdin.close();proc.wait(timeout=10);assert proc.returncode==0;print('PASS backend shutdown on owner EOF')

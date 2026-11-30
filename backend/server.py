"""Quillframe Open Folder: local authenticated HTTP + SQLite, no AI endpoints."""
import argparse, base64, hmac, json, mimetypes, os, re, secrets, shutil, sqlite3, sys, threading, time, uuid, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, quote, unquote
from xml.etree import ElementTree as ET
import bestiary as net
import universal_bestiary as ub

APP=Path(__file__).resolve().parent.parent/'app'
VERSION='2.3.0'; LIMIT=25*1024*1024
lock=threading.RLock(); DATA=None; DB=None; TOKEN=''
def now(): return int(time.time()*1000)
def uid(): return uuid.uuid4().hex[:12]
def safe(s):
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', '_', str(s)).strip(' .')[:150] or 'document'
def state_clean(x):
    if not isinstance(x,dict): raise ValueError('Geçersiz kampanya verisi.')
    # Retain old AI-authored records as ordinary notes; discard integration settings only.
    x.pop('aiProvider',None)
    d=x.get('data')
    if isinstance(d,dict):
        for section in ('app','integrations','misc'):
            if isinstance(d.get(section),dict):
                for k in list(d[section]):
                    if k.lower().startswith(('aiprovider','apikey','gemini','openai','claude','ollama','ai_model','ai_default')): d[section].pop(k,None)
    return x
def raw(x): return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def meta(k,default=''):
    r=DB.execute('SELECT value FROM meta WHERE key=?',(k,)).fetchone(); return r[0] if r else default
def put(k,v): DB.execute('INSERT OR REPLACE INTO meta VALUES (?,?)',(k,str(v)))
def cid(): return meta('current_campaign_id')
def create(name,state=None):
    i=uid();t=now();DB.execute('INSERT INTO campaigns VALUES(?,?,?,?,?)',(i,name[:150],raw(state_clean(state or {})),t,t));return i
def require_campaign(i):
    if not DB.execute('SELECT 1 FROM campaigns WHERE id=?',(i,)).fetchone():raise ValueError('Kampanya bulunamadı.')
def folder():return DATA/'documents'
def docs(i=None):
    i=i or cid();return sorted([p for p in folder().glob(i+'--*') if p.is_file()],key=lambda p:p.stat().st_mtime,reverse=True)
def readtext(p,limit=65000):
    ext=p.suffix.lower()
    if ext in ('.txt','.md','.json','.csv','.html','.xml','.log'):
        return p.read_bytes()[:limit*4].decode('utf-8-sig','replace')[:limit], 'text'
    if ext=='.docx':
        with zipfile.ZipFile(p) as z:
            info=z.getinfo('word/document.xml')
            if info.file_size>20*1024*1024: raise ValueError('DOCX metni çok büyük.')
            root=ET.fromstring(z.read(info));ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
            return '\n'.join(''.join(t.text or '' for t in q.findall('.//w:t',ns)) for q in root.findall('.//w:p',ns))[:limit], 'docx'
    if ext=='.pdf': return '', 'pdf-viewer'
    return '', 'binary'
def docrow(p):
    stripped=p.name.split('--',1)[1]; parts=stripped.split('__',1);i=parts[0];name=parts[-1];st=p.stat();text='';method=''
    try:text,method=readtext(p,2400)
    except Exception: pass
    return dict(id=i,stored=p.name,name=name,size=st.st_size,modified=int(st.st_mtime*1000),url='/documents/'+quote(p.name),type=mimetypes.guess_type(name)[0] or 'application/octet-stream',textPreview=re.sub(r'\s+',' ',text)[:900],textChars=len(text),textMethod=method)
def docpath(s):
    if not isinstance(s,str) or Path(s).name!=s or '/' in s or '\\' in s or not s.startswith(cid()+'--'):raise ValueError('Belge aktif kampanyaya ait değil.')
    p=folder()/s
    if not p.is_file():raise ValueError('Belge bulunamadı.')
    return p
def rows():
    return [dict(id=i,name=n,createdAt=c,updatedAt=u,current=i==cid(),documents=len(docs(i))) for i,n,c,u in DB.execute('SELECT id,name,created_at,updated_at FROM campaigns ORDER BY updated_at DESC')]
def migrate_state_refs(x,old,new):
    if isinstance(x,dict):
        return {k:migrate_state_refs(v,old,new) for k,v in x.items()}
    if isinstance(x,list):return [migrate_state_refs(v,old,new) for v in x]
    if isinstance(x,str) and old and x.startswith(old+'--'):return new+x[len(old):]
    return x
def init(data,legacy=None):
    global DATA,DB
    DATA=Path(data).resolve();DATA.mkdir(parents=True,exist_ok=True)
    for d in ('documents','backups','cache'): (DATA/d).mkdir(exist_ok=True)
    net.CACHE=DATA/'cache'; db=DATA/'quillframe.db'
    if not db.exists() and legacy and (legacy/'quillframe.db').is_file():
        # SQLite backup API includes WAL data and leaves the old installation untouched.
        with sqlite3.connect((legacy/'quillframe.db').resolve().as_uri()+'?mode=ro',uri=True) as old, sqlite3.connect(db) as dest: old.backup(dest)
        for sub in ('documents','backups'):
            if (legacy/sub).is_dir(): shutil.copytree(legacy/sub, DATA/sub, dirs_exist_ok=True)
    DB=sqlite3.connect(db,check_same_thread=False);DB.execute('PRAGMA journal_mode=WAL')
    DB.executescript('CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);CREATE TABLE IF NOT EXISTS campaigns(id TEXT PRIMARY KEY,name TEXT NOT NULL,state_json TEXT NOT NULL,created_at INTEGER NOT NULL,updated_at INTEGER NOT NULL);')
    with DB:
        DB.execute("DELETE FROM meta WHERE key LIKE 'ai_%' OR key LIKE 'ollama_%'")
        if not DB.execute('SELECT 1 FROM campaigns').fetchone():put('current_campaign_id',create('Campaign'));put('first_run_complete','0')
        if not any(r[0]==cid() for r in DB.execute('SELECT id FROM campaigns')):put('current_campaign_id',DB.execute('SELECT id FROM campaigns LIMIT 1').fetchone()[0])
        for i,s in DB.execute('SELECT id,state_json FROM campaigns').fetchall():DB.execute('UPDATE campaigns SET state_json=? WHERE id=?',(raw(state_clean(json.loads(s))),i))
def backup():
    i=cid();n,s=DB.execute('SELECT name,state_json FROM campaigns WHERE id=?',(i,)).fetchone();t=now();p=DATA/'backups'/f'{safe(n)}__{i}__{t}.qframe'
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json',raw(dict(format='quillframe-backup',version=1,appVersion=VERSION,campaignId=i,campaignName=n,createdAt=t)))
        z.writestr('state.json',s)
        for f in docs(i):z.write(f,'documents/'+f.name.split('--',1)[1])
    return dict(file=p.name,path=str(p),size=p.stat().st_size,createdAt=t)
def restore(p):
    name=p.get('file','');path=DATA/'backups'/name
    if Path(name).name!=name or '/' in name or '\\' in name or not name.endswith('.qframe'):raise ValueError('Geçersiz yedek.')
    with zipfile.ZipFile(path) as z:
        if sum(x.file_size for x in z.infolist())>1024**3:raise ValueError('Yedek boyutu sınırı aşıldı.')
        m=json.loads(z.read('manifest.json'));s=state_clean(json.loads(z.read('state.json')))
        if m.get('format')!='quillframe-backup':raise ValueError('Geçersiz yedek biçimi.')
        files={}
        for f in z.infolist():
            if f.filename.startswith('documents/') and not f.is_dir():
                rel=f.filename[len('documents/'):]
                if safe(rel)!=rel or f.file_size>LIMIT:raise ValueError('Geçersiz belge adı veya boyutu.')
                files[rel]=z.read(f)
        if p.get('mode')=='replace':backup();i=cid()
        else:i=create(str(m.get('campaignName','Kampanya'))+' (Geri Yüklendi)')
        s=migrate_state_refs(s,m.get('campaignId'),i)
        for f in docs(i):f.unlink()
        for rel,blob in files.items():(folder()/(i+'--'+rel)).write_bytes(blob)
        DB.execute('UPDATE campaigns SET state_json=?,updated_at=? WHERE id=?',(raw(s),now(),i));put('current_campaign_id',i)
    return dict(campaignId=i)
def local_api(method,r,q,p):
    with lock, DB:
        i=cid()
        if r=='/api/app/language':
            if method=='GET':return dict(language=meta('ui_language','tr'))
            language=p.get('language')
            if language not in ('tr','en'):raise ValueError('Unsupported language.')
            put('ui_language',language);return dict(language=language)
        if r=='/api/health':return dict(version=VERSION,storage='sqlite-native',schemaVersion=11,desktop=True)
        if r=='/api/state':return dict(exists=True,state=json.loads(DB.execute('SELECT state_json FROM campaigns WHERE id=?',(i,)).fetchone()[0]),campaignId=i)
        if r=='/api/state/save':
            target=p.pop('_campaignId',None) or i;require_campaign(target);DB.execute('UPDATE campaigns SET state_json=?,updated_at=? WHERE id=?',(raw(state_clean(p)),now(),target));return dict(saved=True)
        if r in ('/api/state/reset','/api/reset/all'):
            if p.get('state',True):DB.execute('UPDATE campaigns SET state_json=?,updated_at=? WHERE id=?',('{}',now(),i))
            if r.endswith('/all') and p.get('documents',True):
                for f in docs():f.unlink()
            return {}
        if r in ('/api/app/status','/api/campaigns/list'):return dict(campaigns=rows(),currentCampaignId=i,firstRunComplete=meta('first_run_complete')=='1',version=VERSION)
        if r=='/api/app/complete-first-run':put('first_run_complete','1');return {}
        if r=='/api/campaigns/create':
            j=create(str(p.get('name') or 'Yeni Kampanya')); 
            if p.get('makeCurrent',True):put('current_campaign_id',j)
            return dict(campaignId=j)
        if r.startswith('/api/campaigns/'):
            j=p.get('id');require_campaign(j)
            if r.endswith('/open'):put('current_campaign_id',j)
            elif r.endswith('/rename'):DB.execute('UPDATE campaigns SET name=?,updated_at=? WHERE id=?',(str(p.get('name') or 'Kampanya')[:150],now(),j))
            elif r.endswith('/delete'):
                if len(rows())<=1:raise ValueError('Son kampanya silinemez.')
                DB.execute('DELETE FROM campaigns WHERE id=?',(j,))
                for f in docs(j):f.unlink()
                if j==i:put('current_campaign_id',rows()[0]['id'])
            else:raise ValueError('Bilinmeyen kampanya işlemi.')
            return {}
        if r=='/api/documents/list':return dict(documents=[docrow(f) for f in docs()])
        if r=='/api/documents/text':
            t,m=readtext(docpath(q.get('stored','')));return dict(text=t,chars=len(t),method=m)
        if r=='/api/documents/upload':
            n=safe(p.get('name','document'));b=base64.b64decode(p.get('data','').split(',')[-1],validate=True)
            if len(b)>LIMIT:raise ValueError('Dosya 25 MB sınırını aşıyor.')
            f=folder()/f'{i}--{uid()}__{n}';f.write_bytes(b);return dict(document=docrow(f))
        if r=='/api/documents/delete':docpath(p.get('stored')).unlink();return {}
        if r=='/api/backups/create':return backup()
        if r=='/api/backups/list':return dict(backups=[dict(file=f.name,path=str(f),size=f.stat().st_size,modified=int(f.stat().st_mtime*1000)) for f in sorted((DATA/'backups').glob('*.qframe'),key=lambda f:f.stat().st_mtime,reverse=True)])
        if r=='/api/backups/restore':return restore(p)
        raise ValueError('Bilinmeyen API yolu.')
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def respond(self,b,status=200,mime='application/json; charset=utf-8',download=None):
        if not isinstance(b,bytes):b=raw(b).encode()
        self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; worker-src 'self' blob:; object-src 'none'; frame-src 'self' blob:; base-uri 'none'; frame-ancestors 'self'")
        if download:self.send_header('Content-Disposition',"attachment; filename*=UTF-8''"+quote(download))
        self.end_headers();self.wfile.write(b)
    def handle_request(self,method):
        try:
            if not hmac.compare_digest(self.headers.get('X-Quillframe-Token',''),TOKEN):return self.respond(dict(ok=False,error='Yetkisiz istek.'),403)
            url=urlsplit(self.path);r=unquote(url.path);q={k:v[0] for k,v in parse_qs(url.query).items()};p={}
            if method=='POST':
                length=int(self.headers.get('Content-Length','0'))
                if length>80*1024*1024:return self.respond(dict(ok=False,error='İstek çok büyük.'),413)
                p=json.loads(self.rfile.read(length) or b'{}')
            if r.startswith('/api/bestiary/'):
                if r.endswith('/index') and method=='GET': result={'sources':ub.sources(DATA)}
                elif r.endswith('/source') and method=='GET':result=ub.load(DATA,q.get('source',''))
                elif r.endswith('/search-all') and method=='GET':result=ub.search(DATA,q.get('q',''))
                elif r.endswith('/import') and method=='POST':
                    if p.get('authorized') is not True:raise ValueError('Confirm your rights to import the data.')
                    code=ub.pack_code(p.get('code',''))
                    if code in ub.SRDS:raise ValueError('Reserved SRD pack ID.')
                    payload=ub.download(p['url']) if p.get('url') else p.get('payload')
                    result=ub.save(DATA,code,payload,p.get('label',''), 'User supplied',p.get('replace') is True)
                elif r.endswith('/srd') and method=='POST':result=ub.fetch_srd(DATA,p.get('code',''))
                elif r.endswith('/delete') and method=='POST':
                    (ub.dir_for(DATA)/(ub.pack_code(p.get('code',''))+'.json')).unlink();result={}
                else:raise ValueError('Unknown Bestiary operation.')
                return self.respond(dict(ok=True,**result))
            if r=='/api/ddb':
                if method!='GET':raise ValueError('Geçersiz yöntem.')
                j=net._extract_character_id(q.get('character',''))
                if not j:raise ValueError('Geçersiz karakter bağlantısı.')
                return self.respond(dict(ok=True,characterId=j,payload=json.loads(net._fetch(net.DDB_ENDPOINT.format(id=j)))))
            if r.startswith('/api/'):
                reads={'/api/health','/api/state','/api/app/status','/api/campaigns/list','/api/documents/list','/api/documents/text','/api/backups/list'}
                if r!='/api/app/language' and (r in reads)!=(method=='GET'):return self.respond(dict(ok=False,error='Geçersiz yöntem.'),405)
                # No AI routes or external provider calls exist in this backend.
                return self.respond(dict(ok=True,**local_api(method,r,q,p)))
            if method!='GET':raise ValueError('Geçersiz yöntem.')
            if r.startswith('/documents/'):
                with lock:f=docpath(r[len('/documents/'):]);b=f.read_bytes();name=f.name.split('__',1)[-1]
                mime=mimetypes.guess_type(name)[0] or 'application/octet-stream';inline=mime in ('application/pdf','image/png','image/jpeg','image/webp','image/gif','text/plain')
                return self.respond(b,mime=mime if inline else 'application/octet-stream',download=None if inline else name)
            f=(APP/(r.lstrip('/') or 'index.html')).resolve()
            if not f.is_relative_to(APP) or not f.is_file():return self.respond(dict(ok=False,error='Dosya bulunamadı.'),404)
            content=f.read_bytes()
            if f==APP/'index.html':
                with lock: language=meta('ui_language','tr')
                content=content.replace(b'<html lang="tr">',b'<html lang="en">' if language=='en' else b'<html lang="tr">',1)
            self.respond(content,mime='text/javascript; charset=utf-8' if f.suffix in ('.js','.mjs') else (mimetypes.guess_type(f.name)[0] or 'application/octet-stream'))
        except Exception as e:
            try:self.respond(dict(ok=False,error=str(e)),400)
            except (BrokenPipeError,ConnectionResetError):pass
    def do_GET(self):self.handle_request('GET')
    def do_POST(self):self.handle_request('POST')
class Server(ThreadingHTTPServer):daemon_threads=True
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--data',required=True);a.add_argument('--legacy');args=a.parse_args();TOKEN=os.environ.pop('QF_TOKEN','')
    if not TOKEN:sys.exit('Missing session token')
    init(args.data,Path(args.legacy) if args.legacy else None);srv=Server(('127.0.0.1',0),Handler)
    print(json.dumps({'port':srv.server_port}),flush=True)
    # stdin EOF means the owning desktop process has exited, including forced exit.
    def monitor():
        try:sys.stdin.buffer.read()
        finally:srv.shutdown()
    threading.Thread(target=monitor,daemon=True).start()
    try:srv.serve_forever(poll_interval=.2)
    finally:srv.server_close();DB.close()

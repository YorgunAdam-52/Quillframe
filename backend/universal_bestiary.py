"""User-authorized local creature packs; no commercial compendium endpoints."""
import json, re, os, urllib.request, urllib.parse, socket, ipaddress, threading
from pathlib import Path
from fractions import Fraction
LIMIT=25*1024*1024
LOCK=threading.RLock()
SRDS={'srd-2014':'SRD 5.1 (2014)','srd-2024':'SRD 2024 (Open5e)'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): raise ValueError('Redirects are not supported. Use the final authorized HTTPS JSON URL.')
def download(url):
    p=urllib.parse.urlsplit(url)
    if p.scheme!='https' or not p.hostname or p.username or p.password or p.port not in (None,443) or p.fragment: raise ValueError('A public HTTPS JSON URL is required.')
    if not all(ipaddress.ip_address(x[4][0]).is_global for x in socket.getaddrinfo(p.hostname,443,type=socket.SOCK_STREAM)): raise ValueError('Private network addresses are not allowed.')
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    with opener.open(urllib.request.Request(url,headers={'Accept':'application/json','User-Agent':'Quillframe/2.3.0'}),timeout=25) as r:
        b=r.read(LIMIT+1)
    if len(b)>LIMIT:raise ValueError('JSON exceeds 25 MB.')
    return json.loads(b)
def dice_tags(s):
    s=str(s or '')
    s=re.sub(r'([+-]\d+)\s+to hit',lambda m:'{@hit '+m[1]+'} to hit',s,flags=re.I)
    return re.sub(r'\((\d+d\d+(?:\s*[+-]\s*\d+)?)\)',lambda m:'({@damage '+m[1].replace(' ','')+'})',s,flags=re.I)
def norm_open(m):
    size=m.get('size') or {}; typ=m.get('type') or {}; scores=m.get('ability_scores') or {}; r=m.get('resistances_and_immunities') or {}; sp=m.get('speed') or {}
    out={'name':m['name'],'size':[{ 'tiny':'T','small':'S','medium':'M','large':'L','huge':'H','gargantuan':'G'}.get(str(size.get('key','')).lower(),size.get('name',''))], 'type':typ.get('name','creature'), 'alignment':m.get('alignment',''), 'ac':[m.get('armor_class')], 'hp':{'average':m.get('hit_points'),'formula':m.get('hit_dice')},'speed':{k:v for k,v in sp.items() if k in ('walk','fly','swim','climb','burrow')},'cr':str(Fraction(str(m.get('challenge_rating') or 0)).limit_denominator(8)), 'languages':(m.get('languages') or {}).get('as_string',''), 'save':{k[:3]:v for k,v in (m.get('saving_throws') or {}).items()}, 'skill':m.get('skill_bonuses') or {},'passive':m.get('passive_perception'), 'initiative':m.get('initiative_bonus'), 'source':(m.get('document') or {}).get('key','')}
    out.update({k[:3]:v for k,v in scores.items()})
    out['senses']=[f'{k} {m[k+"_range"]} ft.' for k in ('darkvision','blindsight','tremorsense','truesight') if m.get(k+'_range')];
    if out['passive'] is not None:out['senses'].append('Passive Perception '+str(out['passive']))
    for k,v in [('immune','damage_immunities'),('resist','damage_resistances'),('vulnerable','damage_vulnerabilities'),('conditionImmune','condition_immunities')]:
        if r.get(v+'_display'):out[k]=[r[v+'_display']]
    def entry(a):return {'name':a.get('name',''),'entries':[dice_tags(a.get('desc',''))]}
    out['trait']=[entry(a) for a in m.get('traits',[])]; groups={'ACTION':'action','BONUS_ACTION':'bonus','REACTION':'reaction','LEGENDARY_ACTION':'legendary','MYTHIC_ACTION':'mythic'}
    for a in sorted(m.get('actions',[]),key=lambda a:a.get('order_in_statblock') or 0):out.setdefault(groups.get(a.get('action_type'),'action'),[]).append(entry(a))
    return out
def normalize(payload,code):
    if isinstance(payload,dict):
        for key in ('monster','monsters','results','creatures'):
            if isinstance(payload.get(key),list):payload=payload[key];break
        else:
            if 'name' in payload:payload=[payload]
    if not isinstance(payload,list) or not payload or len(payload)>20000:raise ValueError('Expected a non-empty creature array (max 20,000).')
    rows=[];seen=set()
    for m in payload:
        if not isinstance(m,dict) or not isinstance(m.get('name'),str) or not m['name'].strip():raise ValueError('Each creature needs a name.')
        if m.get('_copy'):raise ValueError('Referenced _copy records must be resolved in the source before importing.')
        x=norm_open(m) if 'ability_scores' in m else dict(m)
        if not all(k in x for k in ('ac','hp','str','dex','con','int','wis','cha')):raise ValueError('Incomplete statblock: '+m['name'])
        if x['name'].casefold() in seen:raise ValueError('Duplicate creature name in pack: '+x['name'])
        seen.add(x['name'].casefold());x['originalSource']=x.get('originalSource',x.get('source',''));x['source']=code;rows.append(x)
    return rows
def dir_for(data):
    p=Path(data)/'bestiary_packs';p.mkdir(exist_ok=True);return p
def pack_code(s):
    s=str(s).strip();
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',s) or s.upper()=='ALL':raise ValueError('Pack ID: 1–64 letters, digits, hyphens or underscores.')
    return s
def save(data,code,payload,label='',origin='',replace=False):
    code=pack_code(code);rows=normalize(payload,code);p=dir_for(data)/(code+'.json')
    with LOCK:
        if p.exists() and not replace:raise ValueError('Pack already exists; enable Replace existing pack.')
        b=json.dumps({'label':str(label or code)[:150],'origin':origin,'monster':rows},ensure_ascii=False).encode()
        if len(b)>LIMIT:raise ValueError('Pack exceeds 25 MB.')
        tmp=p.with_suffix('.tmp');tmp.write_bytes(b);os.replace(tmp,p)
    return {'source':code,'count':len(rows)}
def load(data,code):
    return json.loads((dir_for(data)/(pack_code(code)+'.json')).read_text(encoding='utf-8'))
def sources(data):
    return {p.stem:json.loads(p.read_text(encoding='utf-8')).get('label',p.stem) for p in sorted(dir_for(data).glob('*.json'))}
def search(data,term):
    results=[];term=term.casefold()
    if len(term)<2:return {'results':[],'count':0}
    for code in sources(data):
        for m in load(data,code)['monster']:
            if term in m['name'].casefold():results.append({'name':m['name'],'source':code,'type':m.get('type',{}).get('type','creature') if isinstance(m.get('type'),dict) else m.get('type','creature'),'cr':m.get('cr',{}).get('cr','—') if isinstance(m.get('cr'),dict) else m.get('cr','—')})
    results.sort(key=lambda m:(not m['name'].casefold().startswith(term),m['name'].casefold(),m['source']));return {'results':results[:120],'count':len(results)}
def fetch_srd(data,code):
    if code not in SRDS:raise ValueError('Unknown SRD source.')
    rows=[]
    for page in range(1,101):
        url='https://api.open5e.com/v2/creatures/?'+urllib.parse.urlencode({'document__key__in':code,'limit':50,'page':page})
        p=download(url);r=p['results']
        if any((m.get('document') or {}).get('key')!=code for m in r):raise ValueError('Unexpected source; SRD import cancelled.')
        rows.extend(r)
        if not p.get('next'):break
    else:raise ValueError('Pagination limit reached.')
    return save(data,code,rows,SRDS[code],'Open5e / Wizards of the Coast / CC BY 4.0',True)

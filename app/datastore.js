/* Quillframe DataStore v10
 * Web transition backend: server JSON first, local cache fallback.
 * The UI talks only to this adapter. Tauri/SQLite can replace the backend later
 * without rewriting the campaign/encounter UI.
 */
(() => {
  const APP_VERSION = '2.3.0';
  const SCHEMA_VERSION = 11;
  const FORMAT = 'quillframe-campaign';
  const CACHE_KEY = 'quillframe_web_cache_v11';
  const MIGRATION_MARK = 'quillframe_migrated_v11';
  const LEGACY_KEYS = [
    'vakur_dm_screen_v08','vakur_dm_screen_v07','vakur_dm_screen_v06',
    'vakur_dm_screen_v05','vakur_dm_screen_v04','vakur_dm_screen_v03',
    'vakur_dm_screen_v02','vakur_dm_screen_v01'
  ];

  const APP_KEYS = new Set([
    'activeView','workspaceTab','rollMode','activeGraphId','freshStart','diceAnimation','diceStudio'
  ]);
  const INTEGRATION_KEYS = new Set([
    'bestiarySource'
  ]);
  const PLAY_KEYS = new Set([
    'party','encounter','init','encRound','turnId','encTimer','diceLog',
    'round','tension','threat'
  ]);
  const CAMPAIGN_KEYS = new Set([
    'graphLayers','graphLayerMeta','connectionGraph','crossGraphEdges',
    'workspaceNotes','workspaceLinks','attachmentOnlyDocs','pins',
    'campaignMigratedV6','campaignMigratedV8Legacy'
  ]);
  const SESSION_KEYS = new Set([
    'sessionName','day','time','place','previousSession','sessionGoal','sceneNotes',
    'nextSession','documentNotes','referenceNotes','clues','secrets','reminder'
  ]);

  let envelope = blankEnvelope();
  let ready = false;
  let campaignId = null;
  let backend = 'memory';
  let lastError = '';
  let flushTimer = null;
  let flushPromise = Promise.resolve();
  let dirty = false;
  let revision = 0;

  function blankSections(){
    return {app:{}, campaign:{}, play:{}, session:{}, integrations:{}, misc:{}};
  }
  function blankEnvelope(){
    const now = new Date().toISOString();
    return {format:FORMAT,schemaVersion:SCHEMA_VERSION,appVersion:APP_VERSION,createdAt:now,updatedAt:now,data:blankSections()};
  }
  function isObject(v){return !!v && typeof v === 'object' && !Array.isArray(v)}
  function safeParse(raw){try{return JSON.parse(raw)}catch{return null}}

  function sectionForKey(key){
    if(APP_KEYS.has(key)) return 'app';
    if(INTEGRATION_KEYS.has(key)) return 'integrations';
    if(PLAY_KEYS.has(key)) return 'play';
    if(CAMPAIGN_KEYS.has(key)) return 'campaign';
    if(SESSION_KEYS.has(key)) return 'session';
    return 'misc';
  }

  function flatToSections(flat){
    const out = blankSections();
    if(!isObject(flat)) return out;
    for(const [k,v] of Object.entries(flat)) out[sectionForKey(k)][k] = v;
    return out;
  }

  function sectionsToFlat(data){
    const d = isObject(data) ? data : {};
    return Object.assign({}, d.app||{}, d.campaign||{}, d.play||{}, d.session||{}, d.integrations||{}, d.misc||{});
  }

  function normalizeEnvelope(raw){
    if(isObject(raw) && raw.format === FORMAT && isObject(raw.data)){
      // v10+ envelope. Keep unknown sections in misc through flatten/normalize.
      const flat = sectionsToFlat(raw.data);
      const now = new Date().toISOString();
      return {
        format:FORMAT,
        schemaVersion:SCHEMA_VERSION,
        appVersion:APP_VERSION,
        createdAt:raw.createdAt||now,
        updatedAt:raw.updatedAt||now,
        data:flatToSections(flat)
      };
    }
    // Previous web backups were a flat state object.
    const now = new Date().toISOString();
    return {format:FORMAT,schemaVersion:SCHEMA_VERSION,appVersion:APP_VERSION,createdAt:now,updatedAt:now,data:flatToSections(isObject(raw)?raw:{})};
  }

  function readLocalCandidate(){
    const cache = safeParse(localStorage.getItem(CACHE_KEY)||'');
    if(cache) return {value:cache,source:'v11-cache'};
    const v10 = safeParse(localStorage.getItem('quillframe_web_cache_v10')||'');
    if(v10) return {value:v10,source:'v10-cache'};
    if(localStorage.getItem(MIGRATION_MARK)) return null;
    for(const key of LEGACY_KEYS){
      const parsed = safeParse(localStorage.getItem(key)||'');
      if(parsed && Object.keys(parsed).length) return {value:parsed,source:key};
    }
    return null;
  }

  async function fetchServerState(){
    if(window.QFNative?.available) return await window.QFNative.api('GET','/api/state');
    const r = await fetch((window.QF_API_BASE||'')+'/api/state',{cache:'no-store'});
    if(!r.ok) throw new Error(`State GET HTTP ${r.status}`);
    const j = await r.json();
    if(j.ok === false) throw new Error(j.error||'State okunamadı');
    return j;
  }

  function storeLocalMirror(){
    try{localStorage.setItem(CACHE_KEY,JSON.stringify(envelope))}catch(e){lastError=String(e)}
  }

  function clearLegacyKeys(){
    try{
      for(let i=localStorage.length-1;i>=0;i--){
        const k=localStorage.key(i);
        if(k && k.startsWith('vakur_dm_screen_v')) localStorage.removeItem(k);
      }
      localStorage.setItem(MIGRATION_MARK,String(Date.now()));
    }catch{}
  }

  async function init(){
    let serverReachable = false;
    let serverState = null;
    try{
      const res = await fetchServerState();
      serverReachable = true; campaignId=res.campaignId||null;
      if(res.exists && res.state) serverState = res.state;
    }catch(e){ lastError=String(e?.message||e); }

    const local = readLocalCandidate();
    let chosen = serverReachable ? (serverState||blankEnvelope()) : (local?.value||blankEnvelope());
    envelope = normalizeEnvelope(chosen);
    ready = true;
    backend = serverReachable ? (window.QFNative?.available?'sqlite-native':'server-json') : 'local-cache';
    storeLocalMirror();

    // First v10 launch: migrate the old browser state into the server-owned file.
    if(false){
      dirty = true; revision++;
      await flushNow();
      if(!lastError) clearLegacyKeys();
    }
    // Mark migration even for a fresh install so stale older keys can never resurrect later.
    if(!localStorage.getItem(MIGRATION_MARK)){
      try{localStorage.setItem(MIGRATION_MARK,String(Date.now()))}catch{}
    }
    notifyStatus();
    return getFlat();
  }

  function getFlat(){ return sectionsToFlat(envelope.data); }

  function patchFlat(patch){
    if(!isObject(patch)) return getFlat();
    for(const [k,v] of Object.entries(patch)){
      const section = sectionForKey(k);
      envelope.data[section][k] = v;
    }
    envelope.updatedAt = new Date().toISOString();
    envelope.appVersion = APP_VERSION;
    envelope.schemaVersion = SCHEMA_VERSION;
    dirty = true; revision++;
    storeLocalMirror();
    scheduleFlush();
    notifyStatus();
    return getFlat();
  }

  function replaceFlat(flat){
    const prevCreated = envelope.createdAt;
    envelope = normalizeEnvelope(flat);
    envelope.createdAt = prevCreated || envelope.createdAt;
    envelope.updatedAt = new Date().toISOString();
    dirty = true; revision++;
    storeLocalMirror();
    scheduleFlush();
    notifyStatus();
    return getFlat();
  }

  function replaceEnvelope(raw){
    envelope = normalizeEnvelope(raw);
    envelope.updatedAt = new Date().toISOString();
    dirty = true; revision++;
    storeLocalMirror();
    scheduleFlush();
    notifyStatus();
    return getFlat();
  }

  function scheduleFlush(){
    clearTimeout(flushTimer);
    flushTimer = setTimeout(()=>flushNow(),220);
  }

  async function flushNow(){
    clearTimeout(flushTimer);
    if(!dirty) return true;
    const payload = JSON.stringify({...envelope,_campaignId:campaignId});
    const payloadRevision = revision;
    flushPromise = flushPromise.then(async()=>{
      try{
        let j;
        if(window.QFNative?.available){
          j=await window.QFNative.api('POST','/api/state/save',JSON.parse(payload));
        }else{
          const r = await fetch((window.QF_API_BASE||'')+'/api/state/save',{
            method:'POST',headers:{'Content-Type':'application/json'},body:payload,cache:'no-store'
          });
          j = await r.json().catch(()=>({}));
          if(!r.ok || j.ok===false) throw new Error(j.error||`State save HTTP ${r.status}`);
        }
        backend=window.QFNative?.available?'sqlite-native':'server-json'; lastError=''; if(revision===payloadRevision)dirty=false; storeLocalMirror();
        notifyStatus();
        return true;
      }catch(e){
        backend='local-cache'; lastError=String(e?.message||e); storeLocalMirror(); notifyStatus();
        return false;
      }
    });
    return flushPromise;
  }

  function flushKeepalive(){
    if(!dirty) return;
    try{
      if(window.QFNative?.available) window.QFNative.api('POST','/api/state/save',{...envelope,_campaignId:campaignId}).catch(()=>{});
      else fetch((window.QF_API_BASE||'')+'/api/state/save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(envelope),keepalive:true});
    }catch{}
  }

  async function reset(){
    envelope = blankEnvelope();
    envelope.data.app.activeView='screen';
    envelope.data.app.workspaceTab='graph';
    dirty=true; revision++; storeLocalMirror(); clearLegacyKeys();
    try{
      if(window.QFNative?.available) await window.QFNative.api('POST','/api/state/reset',{});
      else await fetch((window.QF_API_BASE||'')+'/api/state/reset',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
      dirty=false;backend=window.QFNative?.available?'sqlite-native':'server-json';lastError=''
    }catch(e){backend='local-cache';lastError=String(e)}
    notifyStatus();
  }

  function exportEnvelope(){
    return JSON.parse(JSON.stringify(envelope));
  }

  async function importPayload(raw){
    replaceEnvelope(raw);
    await flushNow();
    clearLegacyKeys();
    return getFlat();
  }

  function status(){return {ready,backend,schemaVersion:SCHEMA_VERSION,appVersion:APP_VERSION,dirty,lastError}}
  function notifyStatus(){
    const detail=status();
    window.dispatchEvent(new CustomEvent('quill-datastore-status',{detail}));
  }

  // Desktop launcher explicitly awaits flushNow before closing.
  window.QuillDataStore = {init,getFlat,patchFlat,replaceFlat,replaceEnvelope,flushNow,reset,exportEnvelope,importPayload,status,clearLegacyKeys};
})();

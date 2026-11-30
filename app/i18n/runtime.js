/* UI localization only. Stored campaign records and imported rules are not translated. */
(()=>{
'use strict';
const lang=document.documentElement.lang==='en'?'en':'tr';
const catalog=window.QFI_CATALOG, keys=window.QFI_KEYS;
const locale=lang==='en'?'en-US':'tr-TR';
const t=value=>{if(typeof value!=='string')return value;let s=value.trim(),v=catalog[s]?.[lang];if(v!==undefined)return value.replace(s,v);if(lang==='en'){for(const prefix of Object.keys(catalog)){if(prefix.endsWith(': ')&&value.startsWith(prefix))return catalog[prefix].en+value.slice(prefix.length);}}return value;};
const marked=new WeakSet();
const safeControls='button, .btn, .qfrc-btn, .qfrc-tab, .player-tabs button, .workspace-tabs button, .tabs button';
// Generated status fields are UI-only. Do not scan character names, note bodies, document previews or inventory rows.
const statusSelector='#serverStatus,#dataStoreStatus,#bestStatus,#ddbMsg,#graphConnectStatus,#graphEmpty,#qfrcTitle,#qfrcClose,#qfrcHomeBtn,#qfrcSettingsBtn,#qfDiceMode,.dice-hint,.qf-dice-live .result,.qf-studio [data-message],#encRound,#encCount';
function statusText(s){if(lang==='en')return t(s).replace(/^Masaüstü bağlı/,'Desktop connected').replace(/^Open Folder hazır/,'Open Folder ready').replace(/^Veri •/,'Data •').replace(/ • Şema /,' • Schema ').replace(/ • kaydediliyor…/,' • saving…').replace(/Yerel Yedek/,'Local Backup').replace(/^(\d+) kaynak hazır/,'$1 sources ready').replace(/ yükleniyor$/,' loading').replace(/^Zarlar yuvarlanıyor • Grup /,'Dice rolling • Group ').replace(/^Kısmi arayüz hatası /,'Partial interface error ');return t(s).replace(/^ROUND (\d+)/,'TUR $1').replace(/^(\d+) combatant$/,'$1 savaşçı');}
function textMarker(node){if(marked.has(node))return;const match=/^qfi:(\d+)$/.exec(node.data);if(!match)return;const key=keys[Number(match[1])],next=node.nextSibling,parent=node.parentElement;if(!key||!next||next.nodeType!==3)return;marked.add(node);const source=next.data,translated=catalog[key]?.[lang];if(translated===undefined)return;if(parent?.tagName==='OPTION'&&!parent.hasAttribute('value'))parent.value=parent.value;next.data=source.replace(source.trim(),translated);}
function element(el){for(const a of ['title','placeholder','aria-label']){const key=keys[Number(el.getAttribute('data-qfi-'+a))];if(el.hasAttribute('data-qfi-'+a)&&key&&catalog[key]){const value=catalog[key][lang];if(el.getAttribute(a)!==value)el.setAttribute(a,value);}}
 // Only plain UI buttons with no child elements (generated controls); data labels are excluded by source marking elsewhere.
 if(el.matches(statusSelector)&&!el.children.length){const old=el.textContent,newText=statusText(old);if(old!==newText)el.textContent=newText;}
 if(el.matches(safeControls)&&!el.children.length&&!el.querySelector('[data-qfi-text]')){
  // Dynamic graph breadcrumb buttons, item links and presets may contain user names. Restrict unmarked fallback to known fixed controls.
  if(el.id==='qfDiceMode'||el.closest('.qf-dice-actions,.player-tabs,.qfrc-tabs,.log-controls,.qf-studio-row')||el.hasAttribute('data-view')||el.hasAttribute('data-ws')){const old=el.textContent,newText=t(old);if(old!==newText)el.textContent=newText;}
 }
}
function walk(node){if(node.nodeType===8){textMarker(node);return;}if(node.nodeType!==1&&node.nodeType!==9&&node.nodeType!==11)return; if(node.nodeType===1)element(node);const walker=document.createTreeWalker(node,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_COMMENT);let n;while((n=walker.nextNode())){if(n.nodeType===8)textMarker(n);else element(n);}}
window.QFI={language:lang,locale,t};
const alertOriginal=window.alert.bind(window),confirmOriginal=window.confirm.bind(window);
window.alert=message=>alertOriginal(t(String(message??'')));
window.confirm=message=>confirmOriginal(t(String(message??'')));
function init(){walk(document.body);const picker=document.getElementById('qfiLanguage');if(picker){picker.value=lang;picker.addEventListener('change',async()=>{const next=picker.value;if(next===lang)return;picker.disabled=true;try{if(window.QuillDataStore?.flushNow&&!(await window.QuillDataStore.flushNow()))throw Error('Veri kaydedilemedi. İşlem durduruldu.');await window.QFNative.api('POST','/api/app/language',{language:next});location.reload();}catch(err){picker.value=lang;picker.disabled=false;alertOriginal(t('Dil değiştirilemedi: ')+t(String(err.message||err)));}});}
 const observer=new MutationObserver(records=>{for(const r of records){if(r.type==='characterData'){const prev=r.target.previousSibling;if(prev?.nodeType===8)textMarker(prev);if(r.target.parentElement?.matches(statusSelector))element(r.target.parentElement);}else{for(const n of r.addedNodes)walk(n);if(r.target.nodeType===1&&r.target.matches(statusSelector+','+safeControls))element(r.target);}}});observer.observe(document.body,{subtree:true,childList:true,characterData:true});}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();

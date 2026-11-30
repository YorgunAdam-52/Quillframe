/* Quillframe v1.0.0 — Campaign Canvas polish */
(()=>{
  const esc=s=>String(s??'').replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[m]));
  let menu=null;
  function closeMenu(){menu?.remove();menu=null}
  function makeMenu(x,y,items){closeMenu();menu=document.createElement('div');menu.className='qf-context-menu';menu.innerHTML=items.map(i=>`<button class="${i.cls||''}" data-act="${esc(i.id)}">${window.QFI?.t(i.label)??i.label}</button>`).join('');document.body.appendChild(menu);const r=menu.getBoundingClientRect();menu.style.left=Math.max(6,Math.min(x,innerWidth-r.width-6))+'px';menu.style.top=Math.max(6,Math.min(y,innerHeight-r.height-6))+'px';for(const b of menu.querySelectorAll('button'))b.onclick=()=>{const it=items.find(i=>i.id===b.dataset.act);closeMenu();it?.run?.()};}
  function setupContextMenu(){const vp=document.getElementById('graphViewport');if(!vp||vp.dataset.qfContextReady)return;vp.dataset.qfContextReady='1';vp.addEventListener('contextmenu',e=>{e.preventDefault();const nodeEl=e.target.closest?.('.graph-node');if(nodeEl){const id=nodeEl.dataset.id;makeMenu(e.clientX,e.clientY,[
      {id:'read',label:'◉ Büyük Oku',cls:'accent',run:()=>window.openNodeReader?.(id)},
      {id:'edit',label:'✎ Detayları Düzenle',run:()=>{if(typeof runtime!=="undefined"){runtime.graphSelection={kind:'node',id};window.renderGraphInspector?.(true);window.renderGraph?.()} }},
      {id:'attach',label:'📎 Dosya / Görsel Ekle',run:()=>window.chooseNodeAttachmentFiles?.(id)},
      {id:'sub',label:'↳ Alt Harita Aç / Oluştur',run:()=>window.openNodeSubmap?.(id)},
      {id:'delete',label:'Sil',cls:'danger',run:()=>window.deleteGraphNode?.(id)}
    ])}else{makeMenu(e.clientX,e.clientY,[
      {id:'new',label:'+ Yeni Kayıt / Düğüm',cls:'accent',run:()=>window.createGraphNode?.()},
      {id:'file',label:'📎 Dosya / Görsel Ekle',run:()=>window.pickGraphFiles?.()},
      {id:'layout',label:'Otomatik Düzen',run:()=>window.autoLayoutGraph?.()},
      {id:'fit',label:'⌗ Haritaya Sığdır',run:()=>window.qfFitGraph?.()},
      {id:'full',label:'⛶ Tam Ekran',run:()=>window.toggleGraphFocus?.()}
    ])}});document.addEventListener('pointerdown',e=>{if(menu&&!menu.contains(e.target))closeMenu()});document.addEventListener('keydown',e=>{if(e.key==='Escape')closeMenu()})}

  window.qfFitGraph=function(){
    try{
      const vp=document.getElementById('graphViewport'),g=window.graphState?.();if(!vp||!g?.nodes?.length)return;
      const nodes=g.nodes;const xs=nodes.map(n=>Number(n.x)||0),ys=nodes.map(n=>Number(n.y)||0);let minX=Math.min(...xs),maxX=Math.max(...xs),minY=Math.min(...ys),maxY=Math.max(...ys);
      const pad=45,nodeW=190,nodeH=115,availW=Math.max(220,vp.clientWidth-pad*2-nodeW),availH=Math.max(180,vp.clientHeight-pad*2-nodeH);const spanX=Math.max(1,maxX-minX),spanY=Math.max(1,maxY-minY);
      if(nodes.length===1){nodes[0].x=Math.max(20,(vp.clientWidth-nodeW)/2);nodes[0].y=Math.max(20,(vp.clientHeight-nodeH)/2)}else{
        const scale=Math.min(1,availW/spanX,availH/spanY);const usedW=spanX*scale,usedH=spanY*scale,offX=Math.max(pad,(vp.clientWidth-usedW-nodeW)/2),offY=Math.max(pad,(vp.clientHeight-usedH-nodeH)/2);
        for(const n of nodes){n.x=offX+((Number(n.x)||0)-minX)*scale;n.y=offY+((Number(n.y)||0)-minY)*scale}
      }
      window.saveGraph?.(g,window.currentLayerId?.());window.renderGraph?.();
    }catch(e){console.error('fit graph',e)}
  };

  function addTooltip(){const vp=document.getElementById('graphViewport');if(vp)vp.title=window.QFI?.t('Sağ tık: hızlı işlemler • Çift tık: büyük okuma • Düğümü sürükle: konumlandır')??'Sağ tık: hızlı işlemler • Çift tık: büyük okuma • Düğümü sürükle: konumlandır'}
  function boot(){setupContextMenu();addTooltip()}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',()=>setTimeout(boot,700));else setTimeout(boot,700);
})();

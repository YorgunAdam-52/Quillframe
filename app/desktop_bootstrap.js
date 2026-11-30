// Desktop HTTP transport. The window process adds a private header only to this origin.
window.QF_DESKTOP=true;window.QF_DESKTOP_VERSION='2.3.0';window.QF_API_BASE='';
window.QFNative={available:true,async api(method,path,payload=null){const r=await fetch(path,{method,cache:'no-store',...(method==='POST'?{headers:{'Content-Type':'application/json'},body:JSON.stringify(payload||{})}:{})});const j=await r.json();if(!r.ok||j.ok===false)throw new Error(j.error||`HTTP ${r.status}`);return j;},fileUrl:p=>p};

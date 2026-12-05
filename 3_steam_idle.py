# BUILD: v2.6-rerender-after-cache-boot | DATE: 2026-12-05 23:48
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_idle_3_v26_rerenders_tab3_when_steam_sort_active_after_cache_boot_u8) — Re-renders tab 3 sort order immediately after /api/steam_revs_all finishes loading when Steam sort mode is selected

JS = r"""
let STM_FX={RUB:1,USD:92,KZT:0.19,EUR:100};
function updStmGauge(){
  const el=document.getElementById('stmLoad');if(!el)return;
  const hp=Math.max(0,185-STM_USED),pct=Math.round((hp/185)*100);
  el.style.cssText='position:relative;overflow:hidden;background:#141920;color:#fff;border:1px solid #2d3748;min-width:220px;padding:3px 10px;text-align:center;font-variant-numeric:tabular-nums;cursor:pointer;user-select:none';
  el.title='Запас запросов Steam: '+hp+'/185 (в кэше: '+STM_CACHE+'). >65: экран и фон | <=65: резерв под карточки Steam. Клик — обновить экран.';
  el.onclick=function(){REV_M.clear();IDLE_Q=[];schedRevVis();};
  let bc='#2f855a';
  if(STM_POP_ACT>0)bc='#2b6cb0';
  else if(hp<=20)bc='#9b2c2c';
  else if(hp<=65)bc='#c05621';
  const reg=hp<185?' <span style="color:#9ae6b4;font-size:10.5px">(+0.6/с)</span>':'';
  el.innerHTML='<span style="position:absolute;left:0;top:0;bottom:0;width:'+pct+'%;background:'+bc+';opacity:.78;transition:width .35s"></span><span style="position:relative;z-index:1;text-shadow:0 1px 2px #000">❤ Steam: '+hp+'/185'+reg+'</span>';
}
function syncStmLim(){
  const sl=String.fromCharCode(47);
  fetch(['','api','steam_lim'].join(sl)).then(r=>r.json()).then(d=>{if(d&&d.used!==undefined){STM_USED=d.used;updStmGauge();}}).catch(()=>{void 0;});
}
setTimeout(syncStmLim,150);setInterval(syncStmLim,5000);
setInterval(()=>{const sl=String.fromCharCode(47);fetch(['','api','ping'].join(sl)).catch(()=>{void 0;});},2000);
function sendBye(){
  const sl=String.fromCharCode(47),u=['','api','bye'].join(sl);
  if(navigator.sendBeacon)navigator.sendBeacon(u,'1');else fetch(u,{keepalive:true}).catch(()=>{void 0;});
}
window.addEventListener('pagehide',sendBye);window.addEventListener('beforeunload',sendBye);
function bootCachedRevs(){
  const sl=String.fromCharCode(47);
  fetch(['','api','steam_revs_all'].join(sl)).then(r=>r.json()).then(d=>{
    const mp=(d&&d.revs)?d.revs:(d||{});
    if(d&&d.fx)STM_FX=Object.assign(STM_FX,d.fx);
    if(mp&&typeof mp==='object'){
      Object.keys(mp).forEach(k=>{if(mp[k])REV_M.set(k,mp[k]);});
      STM_CACHE=REV_M.size;
    }
    REV_BOOT=true;updStmGauge();
    const s3=document.getElementById('s3');
    if(s3&&s3.value.startsWith('stm_')&&typeof render3==='function')render3(true);
    else{
      document.querySelectorAll('span[data-rq]').forEach(el=>{const nk=normStmK(el.dataset.rq);if(REV_M.has(nk)){REV_M.set(el.dataset.rq,REV_M.get(nk));el.innerHTML=fmtRevInline(REV_M.get(nk));}});
      document.querySelectorAll('button[data-sq]').forEach(b=>{const nk=normStmK(b.dataset.sq);if(REV_M.has(nk))paintStmBtn(b,REV_M.get(nk).ok===false);});
      schedRevVis();
    }
  }).catch(()=>{REV_BOOT=true;schedRevVis();});
}
setTimeout(bootCachedRevs,220);
let IDLE_Q=[],IDLE_B=false;
function fillIdlePool(){
  if(IDLE_Q.length||typeof RAW==='undefined'||!RAW.length)return;
  const seen=new Set(),top=RAW.filter(x=>isGameCat(x.folder_cat)).slice().sort((a,b)=>((b.seeds||0)-(a.seeds||0))||((b.downloads||0)-(a.downloads||0)));
  for(let i=0;i<top.length&&IDLE_Q.length<250;i++){const q=cleanStm(top[i].name||top[i].title);if(q&&!seen.has(q)&&!REV_M.has(normStmK(q))){seen.add(q);IDLE_Q.push(q);}}
}
async function pumpIdleBg(){
  if(!REV_BOOT||IDLE_B||document.getElementById('stm_pop_box')||REV_W>0||REV_Q.length>0||STM_USED>=30)return;
  fillIdlePool();
  while(IDLE_Q.length&&REV_M.has(normStmK(IDLE_Q[0])))IDLE_Q.shift();
  if(!IDLE_Q.length)return;
  IDLE_B=true;
  const q=IDLE_Q.shift(),cc=localStorage.getItem('rt_steam_cc')||'RU',sl=String.fromCharCode(47);
  try{
    const r=await fetch(['','api','steam_rev'].join(sl)+'?q='+encodeURIComponent(q)+'&cc='+encodeURIComponent(cc)+'&mode=idle');
    if(r.ok){const res=await r.json();if(res.lim&&res.lim.used!==undefined)STM_USED=res.lim.used;if(!res.cap){if(res.cached)STM_CACHE++;applyRevInline(q,res);}}
  }catch(e){void 0;}
  IDLE_B=false;updStmGauge();
}
setInterval(pumpIdleBg,2600);
"""

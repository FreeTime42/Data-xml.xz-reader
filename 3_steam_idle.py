# BUILD: v3.5-visible-row-rect-for-steam-queue | DATE: 2026-12-08 00:08
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_idle_3_v35_uses_row_rect_for_visible_steam_queue_u8) — Uses parent row bounding rect for schedRevVis and immediately triggers queue check

JS = r"""
let STM_FX={RUB:1,USD:92,KZT:0.19,EUR:100};
function isGameCat(c){
  const s=String(c||'').trim().toLowerCase();
  return s.startsWith('игры >')&&!s.includes('антологии и сборники');
}
function schedRevVis(){
  if(!REV_BOOT)return;
  if(REV_T)clearTimeout(REV_T);
  REV_T=setTimeout(()=>{
    if(document.getElementById('stm_pop_box')||STM_USED>=155)return;
    while(REV_Q.length){const old=REV_Q.pop();REV_IN.delete(old.nk);}
    const h=window.innerHeight||900,vis=[],near=[];
    document.querySelectorAll('span[data-rq]').forEach(el=>{
      const q=el.dataset.rq,nk=normStmK(q);
      if(!q||REV_M.has(q)||REV_M.has(nk)||REV_IN.has(nk))return;
      const host=el.closest('tr')||el;
      const rc=host.getBoundingClientRect();
      if(rc.bottom>=40&&rc.top<=h)vis.push({q:q,nk:nk,y:rc.top,vis:true});
      else if(rc.top>h&&rc.top<=h+500&&STM_USED<135)near.push({q:q,nk:nk,y:rc.top,vis:false});
    });
    vis.sort((a,b)=>a.y-b.y);
    near.sort((a,b)=>a.y-b.y);
    const list=vis.length?vis:near.slice(0,8);
    list.forEach(it=>{if(!REV_IN.has(it.nk)){REV_IN.add(it.nk);REV_Q.push(it);}});
    pumpRevQ();
  },75);
}
function showStmTip(el,html){
  let t=document.getElementById('stm_hover_tip');
  if(!t){t=document.createElement('div');t.id='stm_hover_tip';t.style.cssText='position:fixed;z-index:2000;background:#161b22;border:1px solid #4299e1;border-radius:8px;padding:9px 12px;max-width:320px;font-size:12px;line-height:1.45;color:#e2e8f0;box-shadow:0 8px 24px rgba(0,0,0,.75);pointer-events:none';document.body.appendChild(t);}
  t.innerHTML=html;t.style.display='block';
  const r=el.getBoundingClientRect(),w=t.offsetWidth||300;
  t.style.left=Math.max(8,Math.min(window.innerWidth-w-8,r.left+(r.width-w)/2))+'px';
  t.style.top=(r.bottom+7)+'px';
}
function hideStmTip(){const t=document.getElementById('stm_hover_tip');if(t)t.style.display='none';}
async function runStmPurge(kind){
  const sl=String.fromCharCode(47);
  try{
    await fetch(['','api','steam_purge'].join(sl)+'?kind='+encodeURIComponent(kind));
    for(const [k,v] of [...REV_M.entries()]){
      const ok=Boolean(v&&v.ok),pin=Boolean(v&&v.pinned);
      if(kind==='green'&&pin)REV_M.delete(k);
      else if(kind==='red'&&!ok&&!pin)REV_M.delete(k);
      else if(kind==='blue'&&ok&&!pin)REV_M.delete(k);
    }
    IDLE_Q=[];REV_Q.length=0;REV_IN.clear();
    syncStmLim();
    if(typeof render3==='function')render3(false);
    schedRevVis();
  }catch(e){void 0;}
}
function mountStmTools(){
  const el=document.getElementById('stmLoad');
  if(!el||document.getElementById('stm_upd_box'))return;
  const box=document.createElement('div');
  box.id='stm_upd_box';
  box.style.cssText='display:inline-flex;align-items:center;gap:3px;background:#141920;border:1px solid #2d3748;border-radius:6px;padding:2px 5px;flex-shrink:0';
  box.innerHTML='<span style="font-size:10px;color:#8f98a0;font-weight:700">Обн.:</span><button id="stm_rf_blue" class="btn" style="padding:2px 5px;font-size:10px;background:#1b2838;color:#66c0f4;border:1px solid #2a475e">Синие</button><button id="stm_rf_red" class="btn" style="padding:2px 5px;font-size:10px;background:#4a1c24;color:#feb2b2;border:1px solid #9b2c2c">Красные</button><button id="stm_rf_green" class="btn" style="padding:2px 5px;font-size:10px;background:#1c4532;color:#9ae6b4;border:1px solid #38a169">Зелёные</button>';
  el.after(box);
  const bB=document.getElementById('stm_rf_blue'),bR=document.getElementById('stm_rf_red'),bG=document.getElementById('stm_rf_green');
  if(bB){
    bB.onmouseenter=()=>showStmTip(bB,'<b style="color:#66c0f4">Обновить синие (автопоиск Steam)</b><br>Пройдёт по играм, которые автоматически нашлись в Steam, и обновит их оценки и число отзывов.<br><span style="color:#8f98a0">Ручные привязки (зелёные) не затрагивает. Тратит только свободный запас HP.</span>');
    bB.onmouseleave=hideStmTip;bB.onclick=()=>runStmPurge('blue');
  }
  if(bR){
    bR.onmouseenter=()=>showStmTip(bR,'<b style="color:#feb2b2">Обновить красные (не найдено в Steam)</b><br>Повторно проверит игры с красной кнопкой Steam, которые раньше не нашлись — вдруг игра вышла или сбойнула сеть.<br><span style="color:#8f98a0">Ручные привязки (зелёные) сохраняются.</span>');
    bR.onmouseleave=hideStmTip;bR.onclick=()=>runStmPurge('red');
  }
  if(bG){
    bG.onmouseenter=()=>showStmTip(bG,'<b style="color:#9ae6b4">Обновить зелёные (результат ручного поиска)</b><br>Зелёной кнопкой отмечены игры, которые вы привязали вручную через «Найти / Починить игру».<br>• <b>Нажатие сбросит все ручные привязки</b> и кэш этих игр.<br>• После сброса они снова станут обычными и пройдут стандартный автопоиск Steam.');
    bG.onmouseleave=hideStmTip;bG.onclick=()=>runStmPurge('green');
  }
}
function updStmGauge(){
  const el=document.getElementById('stmLoad'),pEl=document.getElementById('stm_pop_hp'),tEl=document.getElementById('stm_tbl_hp');
  if(!el&&!pEl&&!tEl)return;
  if(el)mountStmTools();
  const hp=Math.round(Math.max(15,200-STM_USED)),pct=Math.round(((hp-15)/185)*100);
  let bc='#2f855a';
  if(STM_POP_ACT>0)bc='#2b6cb0';
  else if(hp<=20)bc='#9b2c2c';
  else if(hp<=65)bc='#c05621';
  const reg=' <span style="color:#9ae6b4;font-size:10px">(+0.6/с)</span>';
  const barHtml='<span style="position:absolute;left:0;top:0;bottom:0;width:'+pct+'%;background:'+bc+';opacity:.78;transition:width .35s"></span><span style="position:relative;z-index:1;text-shadow:0 1px 2px #000">❤ Steam: '+hp+'/200'+reg+'</span>';
  const baseCss='position:relative;overflow:hidden;background:#141920;color:#fff;border:1px solid #2d3748;border-radius:6px;text-align:center;font-variant-numeric:tabular-nums;user-select:none;flex-shrink:0;display:inline-block;text-transform:none;letter-spacing:0;font-weight:600;';
  if(el){
    el.style.cssText=baseCss+'font-size:11.5px;min-width:170px;padding:3px 7px;cursor:help';
    if(!el.dataset.tip){
      el.dataset.tip='1';
      el.onmouseenter=()=>{const cur=Math.round(Math.max(15,200-STM_USED));showStmTip(el,'<b style="color:#68d391">Запас запросов к Steam ('+cur+' из 200, резерв 15)</b><br>Магазин Steam ограничивает число частых обращений, чтобы не блокировать доступ.<br>• <b>Полоска полная:</b> оценки и карточки грузятся свободно.<br>• <b>Полоска снизилась:</b> фон притормаживает и бережёт резерв для ваших кликов, а запас сам восстанавливается (+0.6/с).<br>• <b>Сохранено на диске:</b> '+STM_CACHE+' найденных игр открываются мгновенно и без расхода запаса.');};
      el.onmouseleave=hideStmTip;
    }
    el.innerHTML=barHtml;
  }
  if(pEl){
    pEl.style.cssText=baseCss+'font-size:12px;min-width:175px;padding:4px 8px;cursor:default';
    pEl.innerHTML=barHtml;
  }
  if(tEl){
    tEl.style.cssText=baseCss+'font-size:11px;min-width:168px;padding:2px 8px;line-height:1.35;cursor:default';
    tEl.innerHTML=barHtml;
  }
}
function syncStmLim(){
  const sl=String.fromCharCode(47);
  fetch(['','api','steam_lim'].join(sl)).then(r=>r.json()).then(d=>{
    if(d&&d.used!==undefined){
      STM_USED=d.used;
      if(d.saved!==undefined){const grown=d.saved>STM_CACHE;STM_CACHE=d.saved;if(grown&&REV_BOOT&&Date.now()-(window._stmLastSync||0)>20000){window._stmLastSync=Date.now();bootCachedRevs();}}
      updStmGauge();
    }
  }).catch(()=>{void 0;});
}
setTimeout(syncStmLim,150);setInterval(syncStmLim,2500);setInterval(()=>{if(STM_USED>0){STM_USED=Math.max(0,STM_USED-0.616);updStmGauge();}},1000);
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
      let okCnt=0;
      Object.keys(mp).forEach(k=>{if(mp[k]){REV_M.set(k,mp[k]);if(mp[k].ok)okCnt++;}});
      STM_CACHE=okCnt;
    }
    REV_BOOT=true;updStmGauge();
    const s3=document.getElementById('s3');
    if(s3&&s3.value.startsWith('stm_')&&typeof render3==='function')render3(true);
    else{
      document.querySelectorAll('span[data-rq]').forEach(el=>{const nk=normStmK(el.dataset.rq);if(REV_M.has(nk)){REV_M.set(el.dataset.rq,REV_M.get(nk));el.innerHTML=fmtRevInline(REV_M.get(nk));}});
      document.querySelectorAll('button[data-sq]').forEach(b=>{const nk=normStmK(b.dataset.sq);if(REV_M.has(nk)){const v=REV_M.get(nk);paintStmBtn(b,v.ok===false,Boolean(v.pinned),Boolean(v.ok));}});
      schedRevVis();
    }
  }).catch(()=>{REV_BOOT=true;schedRevVis();});
}
setTimeout(bootCachedRevs,220);
setInterval(()=>{if(REV_BOOT&&!REV_Q.length&&REV_W===0&&STM_USED<135)schedRevVis();},1800);
"""

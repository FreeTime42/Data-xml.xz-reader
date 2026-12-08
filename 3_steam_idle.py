# BUILD: v4.4-split-steam-idle-blocks | DATE: 2026-12-08 20:52
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_idle_3_v44_splits_into_core_and_tag_flt_blocks_u8) — Splits 3_steam_idle.py into core and tag_flt blocks (<4.7KB) so future patches fit comfortably

JS = (
# === BLOCK: core ===
r"""
let STM_FX={RUB:1,USD:92,KZT:0.19,EUR:100};
const _ROM_JS={ii:'2',iii:'3',iv:'4',v:'5',vi:'6',vii:'7',viii:'8',ix:'9',x:'10'};
const _ED_JS=/(?:[:\-–—.]\s*)?\b(hd edition|remastered|warmastered|enchanted edition|enchanted|definitive edition|game of the year|goty|complete edition|komplete edition|enhanced edition|director['’`´]?s\s*cut|directors\s*cut|anniversary edition|ultimate edition|gold edition|deluxe edition|legendary edition|special edition|royal edition|premium edition|collectors? edition|editors choice|prepare to die edition|prepare to die|campaign remastered|campaign|next\s*gen|uncensored|legacy|digital|premium|collectors?|ultimate|complete|komplete|definitive|deluxe|special|pack|gold|legendary|enhanced|icon|black|editon|edition|season\s*\d*)\b\s*$/i;
function normStmK(s){
  let t=String(s||'').trim();
  for(let i=0;i<3;i++){const nt=t.replace(_ED_JS,'').replace(/[\s:\-–—.]+$/,'');if(nt.length>=3&&nt!==t)t=nt;else break;}
  t=t.toLowerCase().replace(/['’`´]s\b/g,'s').replace(/\bthe\s*$/,'').trim();
  return t.replace(/[^a-zа-яё0-9]+/g,' ').trim().split(/\s+/).filter(Boolean).map(w=>_ROM_JS[w]||w).join(' ');
}
function isGameCat(c){const s=String(c||'').trim().toLowerCase();return s.startsWith('игры >')&&!s.includes('антологии и сборники')&&!s.includes('прочее для windows-игр');}
function cleanStm(raw){
  let s=String(raw||'').trim();
  while(s.startsWith('[')){const e=s.indexOf(']');if(e<0)break;s=s.slice(e+1).trim();}
  for(const sep of [' [P]',' [L]',' [RUS',' [ENG',' | ',' (19',' (20']){const p=s.indexOf(sep);if(p>0)s=s.slice(0,p);}
  s=s.replace(/[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+/g,' ').trim();
  const hasCyr=t=>/[а-яё]/i.test(t),hasLat=t=>/[a-z]{3,}/i.test(t);
  if(s.includes(': ')){const [L,R]=s.split(/:\s+/,2);if(hasCyr(L)&&!hasCyr(R)&&hasLat(R))s=R;else if(!hasCyr(L)&&!hasCyr(R)&&L.split(/\s+/).length>=3&&R.split(/\s+/).length>=3)s=L;else if(!hasCyr(L)&&!hasCyr(R))s=L+' '+R;}
  if(s.includes(' / ')){const parts=s.split(' / ').map(x=>x.trim()).filter(Boolean);s=parts.find(x=>!hasCyr(x)&&hasLat(x))||parts[0];}
  if(hasCyr(s)&&hasLat(s)){const latOnly=s.replace(/[а-яё«»„“]+/gi,' ').replace(/\s{2,}/g,' ').trim();if(latOnly.length>=4)s=latOnly;}
  return s.replace(/[()\[\]]+/g,' ').replace(/\bThe\s*$/i,'').replace(/\s{2,}/g,' ').trim();
}
function schedRevVis(){
  if(!REV_BOOT)return;if(REV_T)clearTimeout(REV_T);
  REV_T=setTimeout(()=>{
    if(document.getElementById('stm_pop_box')||STM_USED>=120)return;
    while(REV_Q.length){const old=REV_Q.pop();REV_IN.delete(old.nk);}
    const h=window.innerHeight||900,vis=[],near=[];
    document.querySelectorAll('span[data-rq]').forEach(el=>{
      const q=cleanStm(el.dataset.rq),nk=normStmK(q);
      if(!q||q.length<3||REV_M.has(q)||REV_M.has(nk)||REV_IN.has(nk))return;
      const rc=(el.closest('tr')||el).getBoundingClientRect();
      if(rc.bottom>=40&&rc.top<=h)vis.push({q:q,nk:nk,y:rc.top,vis:true});
      else if(rc.top>h&&rc.top<=h+400&&STM_USED<5)near.push({q:q,nk:nk,y:rc.top,vis:false});
    });
    vis.sort((a,b)=>a.y-b.y);near.sort((a,b)=>a.y-b.y);
    (vis.length?vis:near.slice(0,5)).forEach(it=>{if(!REV_IN.has(it.nk)){REV_IN.add(it.nk);REV_Q.push(it);}});
    pumpRevQ();
  },90);
}
function showStmTip(el,html){
  let t=document.getElementById('stm_hover_tip');
  if(!t){t=document.createElement('div');t.id='stm_hover_tip';t.style.cssText='position:fixed;z-index:2000;background:#161b22;border:1px solid #4299e1;border-radius:8px;padding:9px 12px;max-width:320px;font-size:12px;line-height:1.45;color:#e2e8f0;box-shadow:0 8px 24px rgba(0,0,0,.75);pointer-events:none';document.body.appendChild(t);}
  t.innerHTML=html;t.style.display='block';
  const r=el.getBoundingClientRect(),w=t.offsetWidth||300;
  t.style.left=Math.max(8,Math.min(window.innerWidth-w-8,r.left+(r.width-w)/2))+'px';t.style.top=(r.bottom+7)+'px';
}
function hideStmTip(){const t=document.getElementById('stm_hover_tip');if(t)t.style.display='none';}
async function runStmPurge(kind){
  const sl=String.fromCharCode(47);
  try{
    await fetch(['','api','steam_purge'].join(sl)+'?kind='+encodeURIComponent(kind));
    for(const [k,v] of [...REV_M.entries()]){const ok=Boolean(v&&v.ok),pin=Boolean(v&&v.pinned);if((kind==='green'&&pin)||(kind==='red'&&!ok&&!pin)||(kind==='blue'&&ok&&!pin))REV_M.delete(k);}
    IDLE_Q=[];REV_Q.length=0;REV_IN.clear();syncStmLim();if(typeof render3==='function')render3(false);schedRevVis();
  }catch(e){void 0;}
}
function mountStmTools(){
  const el=document.getElementById('stmLoad');if(!el||document.getElementById('stm_upd_box'))return;
  const box=document.createElement('div');box.id='stm_upd_box';box.style.cssText='display:inline-flex;align-items:center;gap:3px;background:#141920;border:1px solid #2d3748;border-radius:6px;padding:2px 5px;flex-shrink:0';
  box.innerHTML='<span style="font-size:10px;color:#8f98a0;font-weight:700">Обн.:</span><button id="stm_rf_blue" class="btn" style="padding:2px 5px;font-size:10px;background:#1b2838;color:#66c0f4;border:1px solid #2a475e">Синие</button><button id="stm_rf_red" class="btn" style="padding:2px 5px;font-size:10px;background:#4a1c24;color:#feb2b2;border:1px solid #9b2c2c">Красные</button><button id="stm_rf_green" class="btn" style="padding:2px 5px;font-size:10px;background:#1c4532;color:#9ae6b4;border:1px solid #38a169">Зелёные</button>';
  el.after(box);
  [['stm_rf_blue','blue','Сбросить синие'],['stm_rf_red','red','Повторно проверить красные'],['stm_rf_green','green','Сбросить ручные привязки']].forEach(([id,k,tip])=>{const b=document.getElementById(id);if(b){b.onmouseenter=()=>showStmTip(b,tip);b.onmouseleave=hideStmTip;b.onclick=()=>runStmPurge(k);}});
}
function updStmGauge(){
  const el=document.getElementById('stmLoad'),pEl=document.getElementById('stm_pop_hp'),tEl=document.getElementById('stm_tbl_hp');if(!el&&!pEl&&!tEl)return;if(el)mountStmTools();
  const hp=Math.round(Math.max(15,200-STM_USED)),pct=Math.round(((hp-15)/185)*100),bc=STM_POP_ACT>0?'#2b6cb0':(hp<=20?'#9b2c2c':(hp<=80?'#c05621':'#2f855a'));
  const barHtml='<span style="position:absolute;left:0;top:0;bottom:0;width:'+pct+'%;background:'+bc+';opacity:.78;transition:width .35s"></span><span style="position:relative;z-index:1;text-shadow:0 1px 2px #000">❤ Steam: '+hp+'/200 <span style="color:#9ae6b4;font-size:10px">(+0.6/с)</span></span>';
  const baseCss='position:relative;overflow:hidden;background:#141920;color:#fff;border:1px solid #2d3748;border-radius:6px;text-align:center;font-variant-numeric:tabular-nums;user-select:none;flex-shrink:0;display:inline-block;text-transform:none;letter-spacing:0;font-weight:600;';
  if(el){el.style.cssText=baseCss+'font-size:11.5px;min-width:170px;padding:3px 7px;cursor:help';el.innerHTML=barHtml;}
  if(pEl){pEl.style.cssText=baseCss+'font-size:12px;min-width:175px;padding:4px 8px';pEl.innerHTML=barHtml;}
  if(tEl){tEl.style.cssText=baseCss+'font-size:11px;min-width:168px;padding:2px 8px;line-height:1.35';tEl.innerHTML=barHtml;}
}
function syncStmLim(){
  const sl=String.fromCharCode(47);
  fetch(['','api','steam_lim'].join(sl)).then(r=>r.json()).then(d=>{if(d&&d.used!==undefined){STM_USED=d.used;if(d.saved!==undefined){const grown=d.saved>STM_CACHE;STM_CACHE=d.saved;if(grown&&REV_BOOT&&Date.now()-(window._stmLastSync||0)>20000){window._stmLastSync=Date.now();bootCachedRevs();}}updStmGauge();}}).catch(()=>{void 0;});
}
setTimeout(syncStmLim,150);setInterval(syncStmLim,2500);setInterval(()=>{if(STM_USED>0){STM_USED=Math.max(0,STM_USED-0.616);updStmGauge();}},1000);
setInterval(()=>{const sl=String.fromCharCode(47);fetch(['','api','ping'].join(sl)).catch(()=>{void 0;});},2000);
function sendBye(){const sl=String.fromCharCode(47),u=['','api','bye'].join(sl);if(navigator.sendBeacon)navigator.sendBeacon(u,'1');else fetch(u,{keepalive:true}).catch(()=>{void 0;});}
window.addEventListener('pagehide',sendBye);window.addEventListener('beforeunload',sendBye);
function bootCachedRevs(){
  const sl=String.fromCharCode(47);
  fetch(['','api','steam_revs_all'].join(sl)).then(r=>r.json()).then(d=>{
    const mp=(d&&d.revs)?d.revs:(d||{});if(d&&d.fx)STM_FX=Object.assign(STM_FX,d.fx);
    if(mp&&typeof mp==='object'){let okCnt=0;Object.keys(mp).forEach(k=>{if(mp[k]){REV_M.set(k,mp[k]);const nk=normStmK(k);if(nk)REV_M.set(nk,mp[k]);if(mp[k].ok)okCnt++;}});STM_CACHE=okCnt;}
    REV_BOOT=true;updStmGauge();if(typeof syncTagList3==='function')syncTagList3();
    const s3=document.getElementById('s3');
    if(s3&&s3.value.startsWith('stm_')&&typeof render3==='function')render3(true);
    else{
      document.querySelectorAll('span[data-rq]').forEach(el=>{const nk=normStmK(cleanStm(el.dataset.rq));if(REV_M.has(nk)){REV_M.set(el.dataset.rq,REV_M.get(nk));el.innerHTML=fmtRevInline(REV_M.get(nk));}});
      document.querySelectorAll('button[data-sq]').forEach(b=>{const nk=normStmK(cleanStm(b.dataset.sq));if(REV_M.has(nk)){const v=REV_M.get(nk);paintStmBtn(b,v.ok===false,Boolean(v.pinned),Boolean(v.ok));}});
      schedRevVis();
    }
  }).catch(()=>{REV_BOOT=true;schedRevVis();});
}
setTimeout(bootCachedRevs,220);setInterval(()=>{if(REV_BOOT&&!REV_Q.length&&REV_W===0&&STM_USED<5)schedRevVis();},900);
"""
# === END BLOCK: core ===
+
# === BLOCK: tag_flt ===
# BUILD: v4.11-real-force-refresh-visible-list | DATE: 2026-12-08 21:18
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_idle_3_v411_force_refreshes_visible_games_via_steam_main_u8) — Hides tooltip immediately and force-refreshes up to 30 filtered/visible games via /api/steam_main?force=1 so Steam cache and HP actually update

r"""
let STM_TAG_Q='',STM_TAGS_ALL=[],STM_TAG_ASC=false;
function setTagFlt3(val){
  STM_TAG_Q=String(val||'').trim();
  const inp=document.getElementById('stm_tag_inp'),clr=document.getElementById('stm_tag_clr');
  if(inp&&inp.value!==STM_TAG_Q)inp.value=STM_TAG_Q;
  if(clr)clr.style.display=STM_TAG_Q?'inline-block':'none';
  if(typeof render3==='function')render3(true);
}
function syncTagList3(){
  const cnt=new Map(),seen=new Set();
  const add=(t)=>{if(t)cnt.set(t,(cnt.get(t)||0)+1);};
  if(typeof GPS3!=='undefined'&&Array.isArray(GPS3)&&GPS3.length){
    GPS3.forEach(g=>{
      const sq=cleanStm(g.title),rv=REV_M.get(sq)||REV_M.get(normStmK(sq));
      const ts=(rv&&rv.ok&&Array.isArray(rv.tags)&&rv.tags.length)?rv.tags:((typeof _parseFldrChips3==='function')?_parseFldrChips3(g.folders).deep:[]);
      ts.forEach(add);
    });
  }else{
    REV_M.forEach((v,k)=>{
      if(!v||!v.ok||!Array.isArray(v.tags)||!v.tags.length)return;
      const uid=v.appid?('id:'+v.appid):('k:'+normStmK(k));
      if(seen.has(uid))return;seen.add(uid);
      v.tags.forEach(add);
    });
  }
  STM_TAGS_ALL=[...cnt.entries()].sort((a,b)=>STM_TAG_ASC?(a[1]-b[1]||a[0].localeCompare(b[0])):(b[1]-a[1]||a[0].localeCompare(b[0])));
}
function renderTagDd3(open){
  const inp=document.getElementById('stm_tag_inp');if(!inp)return;
  let dd=document.getElementById('stm_tag_dd');
  if(!open){if(dd)dd.style.display='none';return;}
  syncTagList3();
  const q=inp.value.trim().toLowerCase();
  const list=q?STM_TAGS_ALL.filter(([t])=>t.toLowerCase().includes(q)):STM_TAGS_ALL;
  if(!list.length){if(dd)dd.style.display='none';return;}
  if(!dd){
    dd=document.createElement('div');dd.id='stm_tag_dd';
    dd.style.cssText='position:fixed;z-index:2100;background:#161b22;border:1px solid #3b4454;border-radius:6px;max-height:540px;overflow-y:auto;box-shadow:0 8px 24px rgba(0,0,0,.8);font-size:12px;color:#e2e8f0';
    document.body.appendChild(dd);
    document.addEventListener('click',e=>{if(e.target!==inp&&!dd.contains(e.target))dd.style.display='none';});
  }
  const r=inp.getBoundingClientRect();
  dd.style.left=r.left+'px';dd.style.top=(r.bottom+3)+'px';dd.style.width=Math.max(210,r.width)+'px';
  const hd='<div style="position:sticky;top:0;z-index:1;display:flex;justify-content:space-between;align-items:center;padding:4px 9px;background:#1d222b;border-bottom:1px solid #303744;font-size:10.5px;color:#8f98a0"><span>Всего меток: <b>'+list.length+'</b></span><span id="tdd_srt" style="color:#63b3ed;cursor:pointer;font-weight:600">'+(STM_TAG_ASC?'Редкие ↑':'Частые ↓')+'</span></div>';
  const rows=list.map(([t,n])=>'<div class="tdd-it" data-v="'+esc(t)+'" style="display:flex;justify-content:space-between;gap:8px;padding:5px 9px;cursor:pointer;border-bottom:1px solid #21262d"><span>'+esc(t)+'</span><span style="color:#718096;font-size:10.5px">'+n+'</span></div>').join('');
  dd.innerHTML=hd+rows;
  const srt=document.getElementById('tdd_srt');
  if(srt)srt.onmousedown=e=>{e.preventDefault();e.stopPropagation();STM_TAG_ASC=!STM_TAG_ASC;renderTagDd3(true);};
  dd.querySelectorAll('.tdd-it').forEach(el=>{
    el.onmouseenter=()=>el.style.background='#242b38';
    el.onmouseleave=()=>el.style.background='';
    el.onmousedown=e=>{e.preventDefault();setTagFlt3(el.dataset.v);dd.style.display='none';};
  });
  dd.style.display='block';
}
async function runVisPurge3(){
  if(typeof hideStmTip==='function')hideStmTip();
  const sl=String.fromCharCode(47),qs=[],seen=new Set();
  const pushQ=raw=>{const q=cleanStm(raw),nk=normStmK(q);if(q&&nk&&!seen.has(nk)){seen.add(nk);const v=REV_M.get(q)||REV_M.get(nk);if(!v||!v.pinned){REV_M.delete(q);REV_M.delete(nk);qs.push(q);}}};
  document.querySelectorAll('span[data-rq]').forEach(el=>{const rc=(el.closest('tr')||el).getBoundingClientRect();if(rc.bottom>=40&&rc.top<=(window.innerHeight||900))pushQ(el.dataset.rq);});
  if(typeof GPS3!=='undefined'&&Array.isArray(GPS3))GPS3.forEach(g=>{if(qs.length<30&&isGameCat(g.folders))pushQ(g.title);});
  if(typeof render3==='function')render3(false);
  for(const q of qs.slice(0,30)){
    if(STM_USED>=180)break;
    try{const r=await fetch(['','api','steam_main'].join(sl)+'?force=1&cc=RU&q='+encodeURIComponent(q));const d=await r.json();if(d&&d.lim&&d.lim.used!==undefined){STM_USED=d.lim.used;updStmGauge();}}catch(e){void 0;}
  }
  bootCachedRevs();
}
function mountTagHdr3(){
  const ub=document.getElementById('stm_upd_box');
  if(ub&&!document.getElementById('stm_rf_vis')){
    const b=document.createElement('button');b.id='stm_rf_vis';b.className='btn';
    b.style.cssText='padding:2px 5px;font-size:10px;background:#443318;color:#fbd38d;border:1px solid #975a16';
    b.textContent='Видимые';b.onmouseenter=()=>showStmTip(b,'Перепроверить текущую выборку из поиска/фильтра');b.onmouseleave=hideStmTip;b.onclick=runVisPurge3;
    ub.appendChild(b);
  }
  const tb=document.getElementById('tb3'),tbl=tb&&tb.closest('table');
  if(!tbl||document.getElementById('stm_tag_box'))return;
  const th=tbl.querySelectorAll('th')[1];if(!th)return;
  if(!window._tagHooked3&&typeof buildGroups3==='function'){
    window._tagHooked3=true;
    const orig=buildGroups3;
    buildGroups3=function(...a){
      const gs=orig.apply(this,a);
      if(!STM_TAG_Q)return gs;
      const q=STM_TAG_Q.toLowerCase();
      return gs.filter(g=>{
        const sq=cleanStm(g.title),rv=REV_M.get(sq)||REV_M.get(normStmK(sq));
        const ts=(rv&&Array.isArray(rv.tags))?rv.tags:[];
        return ts.some(t=>t.toLowerCase().includes(q))||String(g.folders||'').toLowerCase().includes(q);
      });
    };
    tb.addEventListener('click',e=>{
      const ch=e.target.closest('.ftags-box span');
      if(!ch||ch.classList.contains('ftags-more'))return;
      e.stopPropagation();
      const tx=ch.textContent.trim();
      setTagFlt3(STM_TAG_Q.toLowerCase()===tx.toLowerCase()?'':tx);
    },true);
  }
  const w=document.createElement('div');w.id='stm_tag_box';
  w.style.cssText='display:flex;align-items:center;gap:6px;width:100%';
  w.innerHTML='<span>Метки</span><input id="stm_tag_inp" autocomplete="off" placeholder="Фильтр по тегу..." style="flex:1;min-width:90px;padding:2px 6px;font-size:11px;height:21px;background:#12151a;border:1px solid #374151;border-radius:4px;color:#e2e8f0"><button id="stm_tag_clr" class="btn bd" style="display:none;padding:1px 5px;font-size:10px;line-height:14px" title="Сбросить тег">×</button>';
  th.textContent='';th.appendChild(w);
  const inp=document.getElementById('stm_tag_inp'),clr=document.getElementById('stm_tag_clr');
  inp.onfocus=()=>renderTagDd3(true);
  inp.oninput=()=>{setTagFlt3(inp.value);renderTagDd3(true);};
  inp.onclick=e=>{e.stopPropagation();renderTagDd3(true);};
  clr.onclick=e=>{e.stopPropagation();setTagFlt3('');renderTagDd3(false);};
  syncTagList3();
}
setInterval(mountTagHdr3,900);
"""
# === END BLOCK: tag_flt ===
)

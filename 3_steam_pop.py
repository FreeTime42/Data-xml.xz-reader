# BUILD: v1.3-split-dual-steam-popup | DATE: 2026-12-05 17:08 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_pop_3_v13_splits_dual_layout_into_3_blocks_under_45kb_u8) — Splits dual Steam popup (Block 2 left + Block 1 right) into core, left, and right blocks (<4.5KB total)

JS = r"""
// === BLOCK: core ===
const REV_M=new Map(),REV_Q=[],REV_IN=new Set();
let REV_W=0,REV_T=null,REV_BOOT=false,STM_USED=0,STM_CACHE=0,STM_POP_ACT=0,CUR_POP_Q='';
const RX_DIG=new RegExp('^\\d+$'),RX_NRM=new RegExp('[^a-zа-яё0-9]+','g'),RX_SPC=new RegExp('\\s{2,}','g');
function isGameCat(c){return String(c||'').trim().toLowerCase().startsWith('игры >');}
function cleanStm(raw){
  let s=String(raw||'').trim();
  while(s.startsWith('[')){const e=s.indexOf(']');if(e<0)break;s=s.slice(e+1).trim();}
  for(const sep of [' [P]',' [L]',' [RUS',' [ENG',' | ',' / ',' (19',' (20']){
    const p=s.indexOf(sep);if(p>0)s=s.slice(0,p);
  }
  return s.replace(RX_SPC,' ').trim();
}
function normStmK(s){return String(s||'').toLowerCase().replace(RX_NRM,' ').trim();}
function paintStmBtn(btn,miss,pin){
  if(!btn)return;
  if(pin){btn.style.background='#1c4532';btn.style.color='#9ae6b4';btn.style.border='1px solid #38a169';btn.title='Привязано вручную через поиск Steam (нажмите, чтобы открыть карточку)';}
  else if(miss){btn.style.background='#4a1c24';btn.style.color='#feb2b2';btn.style.border='1px solid #9b2c2c';btn.title='Не найдено в Steam (нажмите, чтобы поискать вручную)';}
  else{btn.style.background='#1b2838';btn.style.color='#66c0f4';btn.style.border='1px solid #2a475e';btn.title='Открыть карточку игры в Steam';}
}
function applyRevInline(q,res){
  const nk=normStmK(q);REV_M.set(q,res);if(nk)REV_M.set(nk,res);
  const miss=!res||res.ok===false,pin=Boolean(res&&res.pinned);
  document.querySelectorAll('span[data-rq]').forEach(el=>{
    if(el.dataset.rq===q||(nk&&normStmK(el.dataset.rq)===nk))el.innerHTML=fmtRevInline(res);
  });
  document.querySelectorAll('button[data-sq]').forEach(b=>{
    if(b.dataset.sq===q||(nk&&normStmK(b.dataset.sq)===nk))paintStmBtn(b,miss,pin);
  });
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
      const rc=el.getBoundingClientRect();
      if(rc.bottom>=40&&rc.top<=h)vis.push({q:q,nk:nk,y:rc.top,vis:true});
      else if(rc.top>h&&rc.top<=h+400&&STM_USED<120)near.push({q:q,nk:nk,y:rc.top,vis:false});
    });
    vis.sort((a,b)=>a.y-b.y);
    near.sort((a,b)=>a.y-b.y);
    const list=vis.length?vis:near.slice(0,6);
    list.forEach(it=>{if(!REV_IN.has(it.nk)){REV_IN.add(it.nk);REV_Q.push(it);}});
    pumpRevQ();
  },75);
}
async function pumpRevQ(){
  while(REV_W<2&&REV_Q.length){
    const item=REV_Q.shift(),cap=item.vis?155:120;
    if(document.getElementById('stm_pop_box')||STM_USED>=cap){REV_IN.delete(item.nk);continue;}
    REV_W++;
    const cc=localStorage.getItem('rt_steam_cc')||'RU',sl=String.fromCharCode(47);
    try{
      const r=await fetch(['','api','steam_rev'].join(sl)+'?q='+encodeURIComponent(item.q)+'&cc='+encodeURIComponent(cc)+'&mode=vis');
      if(r.ok){
        const res=await r.json();
        if(res.lim&&res.lim.used!==undefined){STM_USED=res.lim.used;if(typeof updStmGauge==='function')updStmGauge();}
        if(!res.cap)applyRevInline(item.q,res);
      }
    }catch(e){void 0;}
    REV_IN.delete(item.nk);REV_W--;
  }
  if(!REV_Q.length&&REV_W===0&&STM_USED<120)schedRevVis();
}
function clsStmPop(){
  const o=document.getElementById('stm_pop_ov');if(o)o.remove();
  schedRevVis();
}
function togStmPick(){
  const p=document.getElementById('stm_pick_pnl');if(!p)return;
  p.style.display=p.style.display==='none'?'block':'none';
  if(p.style.display==='block')runStmPick();
}
async function runStmPick(){
  const inp=document.getElementById('stm_pick_q'),lst=document.getElementById('stm_pick_lst');
  if(!inp||!lst)return;
  const sq=inp.value.trim(),reg=localStorage.getItem('rt_steam_cc')||'RU',sl=String.fromCharCode(47);
  if(!sq)return;
  if(RX_DIG.test(sq)){openStmPop(CUR_POP_Q,reg,1,sq);return;}
  lst.innerHTML='<div style="color:#66c0f4;font-size:12px">⏳ Ищу варианты в Steam...</div>';
  try{
    const r=await(await fetch(['','api','steam_raw'].join(sl)+'?q='+encodeURIComponent(sq)+'&cc=US')).json();
    const rawItems=(r.ok&&r.raw)?(JSON.parse(r.raw).items||[]):[];
    const items=rawItems.filter(it=>(it.type||'app')==='app');
    if(!items.length){lst.innerHTML='<div style="color:#fc8181;font-size:12px">Ничего не найдено (уберите суффикс издания)</div>';return;}
    lst.innerHTML='';
    items.slice(0,8).forEach(it=>{
      const row=document.createElement('div');
      const pr=it.price?((it.price.final||0)===0?'Бесплатно':((it.price.final*0.01).toFixed(2)+' '+(it.price.currency||''))):'Без цены';
      row.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;padding:5px 8px;background:#101822;border:1px solid #2a475e;border-radius:5px;cursor:pointer;margin-bottom:4px';
      row.innerHTML='<div style="display:flex;align-items:center;gap:8px;min-width:0"><img src="'+esc(it.tiny_image||'')+'" style="width:64px;height:24px;object-fit:cover;border-radius:3px"><b style="color:#fff;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">'+esc(it.name)+'</b><span style="color:#8f98a0;font-size:11px;flex-shrink:0">ID:'+it.id+' • '+esc(pr)+'</span></div><span class="btn bg" style="padding:2px 8px;font-size:11px;flex-shrink:0">Выбрать</span>';
      row.onclick=()=>openStmPop(CUR_POP_Q,reg,1,String(it.id));
      lst.appendChild(row);
    });
  }catch(e){lst.innerHTML='<div style="color:#fc8181;font-size:12px">Ошибка поиска</div>';}
}
async function openStmPop(q,cc,force,pinId){
  if(!q)return;
  CUR_POP_Q=q;
  const reg=cc||localStorage.getItem('rt_steam_cc')||'RU',fr=force?1:0;
  try{localStorage.setItem('rt_steam_cc',reg);}catch(e){}
  let ov=document.getElementById('stm_pop_ov');
  if(!ov){
    ov=document.createElement('div');ov.id='stm_pop_ov';
    ov.style.cssText='position:fixed;inset:0;z-index:1000;background:rgba(0,0,0,.72);display:flex;align-items:center;justify-content:center;padding:16px';
    ov.onclick=ev=>{if(ev.target===ov)clsStmPop();};
    ov.innerHTML='<div id="stm_pop_box" style="background:#161b22;border:1px solid #303744;border-radius:10px;max-width:980px;width:100%;max-height:90vh;overflow:auto;padding:14px;box-shadow:0 12px 36px #000"></div>';
    document.body.appendChild(ov);
  }
  const box=document.getElementById('stm_pop_box');
  box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span style="color:#66c0f4">⏳ Загрузка карточки Steam: <b>'+esc(q)+'</b> ('+reg+')...</span><div style="display:flex;gap:6px;align-items:center"><span id="stm_pop_hp"></span><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div></div>';
  STM_POP_ACT++;if(typeof updStmGauge==='function')updStmGauge();
  const sl=String.fromCharCode(47);
  let res={ok:false,error:'Ошибка сети'};
  try{
    const u=['','api','steam_main'].join(sl)+'?q='+encodeURIComponent(q)+'&cc='+encodeURIComponent(reg)+(fr?'&force=1':'')+(pinId?'&pin_id='+encodeURIComponent(pinId):'');
    res=await(await fetch(u)).json();
  }catch(e){void 0;}
  STM_POP_ACT=Math.max(0,STM_POP_ACT-1);
  if(typeof syncStmLim==='function')syncStmLim();
  if(!document.getElementById('stm_pop_box'))return;
  const pickPnl='<div id="stm_pick_pnl" style="display:none;background:#0d1117;border:1px solid #2a475e;border-radius:6px;padding:8px;margin-bottom:10px"><div style="display:flex;gap:6px;margin-bottom:6px"><input id="stm_pick_q" value="'+esc(q)+'" placeholder="Название игры или AppID Steam..." style="flex:1"><button id="stm_pick_b" class="btn bb">Найти</button><button id="stm_none_b" class="btn bd" title="Отметить, что этой игры нет в Steam">🚫 Нет в Steam</button></div><div id="stm_pick_lst"></div></div>';
  const stTag=res.cached?' (из кэша)':' (из сети)';
  const topBar='<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;padding-bottom:6px;border-bottom:1px solid #2d3748"><span style="color:#66c0f4;font-weight:700;font-size:12px">'+(res.ok?'STEAM STORE • ID: '+res.data.steam_appid+(res.pinned?' (привязано вручную)':stTag):'Не найдено в Steam')+'</span><div style="display:flex;gap:6px;align-items:center"><button id="stm_ref_b" class="btn pn" title="Загрузить свежие данные из Steam">🔄 Обновить</button><button class="btn bb" onclick="togStmPick()">🔍 Найти / Починить игру</button><span id="stm_pop_hp"></span><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div></div>'+pickPnl;
  if(!res.ok){
    applyRevInline(q,{ok:false});
    box.innerHTML=topBar+'<div style="color:#94a3b8">'+esc(res.error||'Не найдено')+'</div>';
  }else{
    const allRv=res.reviews?res.reviews.all:null;
    applyRevInline(q,{ok:true,all:allRv,soon:Boolean(res.soon),pinned:Boolean(res.pinned)});
    box.innerHTML=topBar+'<div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">'+buildPopLeft(res)+buildPopRight(res)+'</div>';
  }
  if(typeof updStmGauge==='function')updStmGauge();
  const mi=document.getElementById('stm_pick_q'),mb=document.getElementById('stm_pick_b'),rb=document.getElementById('stm_ref_b'),nb=document.getElementById('stm_none_b');
  if(mi)mi.onkeydown=ev=>{if(ev.key==='Enter')runStmPick();};
  if(mb)mb.onclick=()=>runStmPick();
  if(rb)rb.onclick=()=>openStmPop(q,reg,1);
  if(nb)nb.onclick=()=>{applyRevInline(q,{ok:false});clsStmPop();};
}
window.addEventListener('scroll',()=>{schedRevVis();if(typeof checkScroll3==='function')checkScroll3();},{passive:true});
// === END BLOCK: core ===

// === BLOCK: left ===
function gradColor(val,maxV,midV){
  const v=Math.max(0,Math.min(maxV,Number(val)||0)),mid=midV||(maxV/2);
  if(v<=mid){const t=v/mid;return 'rgb(255,'+Math.round(75+100*t)+','+Math.round(75-25*t)+')';}
  const t=(v-mid)/(maxV-mid);
  return 'rgb('+Math.round(255-175*t)+','+Math.round(175+60*t)+','+Math.round(50+60*t)+')';
}
function fmtRevInline(v){
  if(!v||!v.ok)return '';
  if(!v.all||!v.all.total){
    if(v.soon)return '<div style="text-align:right;line-height:1.18;margin-right:4px;cursor:pointer;color:#63b3ed;font-size:10px;font-weight:600;white-space:nowrap" title="Игра ещё не вышла в Steam">Скоро в Steam</div>';
    return '<div style="text-align:right;line-height:1.18;margin-right:4px;cursor:pointer;color:#718096;font-size:10px;white-space:nowrap" title="Есть в Steam (0 обзоров)">Нет отзывов</div>';
  }
  const p=Number(v.all.pct)||0,tot=Number(v.all.total)||0;
  const cPct=p?gradColor(p,100,50):'#66c0f4',cCnt=gradColor(tot,10000,2500);
  const d=esc(v.all.desc||'Отзывы Steam');
  const pHtml=p?'<span style="color:'+cPct+';font-weight:700">'+p+'%</span> <span style="color:#556772">•</span> ':'';
  const cHtml='<span style="color:'+cCnt+';font-weight:600">'+tot.toLocaleString()+' отз.</span>';
  return '<div style="text-align:right;line-height:1.18;margin-right:4px;cursor:pointer" title="Открыть карточку Steam"><div style="color:'+cPct+';font-size:11px;font-weight:700;white-space:nowrap">'+d+'</div><div style="font-size:10px;white-space:nowrap">'+pHtml+cHtml+'</div></div>';
}
function popPrice(d,fx){
  if(d.is_free)return '<span style="color:#a4d007;font-weight:700;font-size:14px">Бесплатно</span>';
  const p=d.price_overview;if(!p)return '<span style="color:#8f98a0">Цена не указана</span>';
  const r=Number((fx&&fx[p.currency])||0),rub=r>0?' <span style="color:#90cdf4;font-size:12px">(~'+Math.round((p.final/100)*r).toLocaleString()+' ₽)</span>':'';
  const dsc=p.discount_percent>0?'<span style="background:#4c6b22;color:#beee11;padding:2px 6px;border-radius:3px;font-weight:700;margin-right:6px">-'+p.discount_percent+'%</span>':'';
  return dsc+'<span style="color:#fff;font-weight:700;font-size:14px">'+esc(p.final_formatted)+'</span>'+rub;
}
function popRev(r){
  if(!r||!r.total)return '<span style="color:#8f98a0">Нет обзоров</span>';
  const c=r.pct>=70?'#66c0f4':(r.pct>=40?'#a89258':'#c35c2c');
  return '<b style="color:'+c+'">'+esc(r.desc)+'</b> <span style="color:#8f98a0">('+(r.pct?r.pct+'% из ':'')+Number(r.total).toLocaleString()+')</span>';
}
function fixPopImg(img){
  if(img.dataset.full&&img.src!==img.dataset.full){img.src=img.dataset.full;img.dataset.full='';return;}
  const g=img.closest('.stm-ss-grid');
  if(g){
    const nxt=g.querySelector('a[data-spare="1"]');
    if(nxt){nxt.removeAttribute('data-spare');nxt.style.display='block';img.parentElement.remove();return;}
  }
  img.parentElement.style.display='none';
}
function buildPopLeft(res){
  const d=res.data,id=d.steam_appid,sl=String.fromCharCode(47);
  const hero=['https:','','shared'+'.'+'fastly'+'.'+'steamstatic'+'.'+'com','store_item_assets','steam','apps',id,'library_hero.jpg'].join(sl);
  const bg=d.background_raw||d.background||d.header_image||hero;
  const gens=(d.genres||[]).map(g=>g.description).filter(Boolean).join(', ')||'—';
  const allSs=(d.screenshots||[]).slice(0,10);
  const ss=allSs.map((s,idx)=>{
    const sp=idx>=4?' data-spare="1" style="display:none"':' style="display:block"';
    return '<a href="'+esc(s.path_full)+'" target="_blank"'+sp+'><img src="'+esc(s.path_thumbnail)+'" data-full="'+esc(s.path_full)+'" onerror="fixPopImg(this)" style="width:100%;height:112px;object-fit:cover;border-radius:4px;border:1px solid #2a475e;display:block"></a>';
  }).join('');
  return '<div style="flex:1;min-width:340px;background:#101822;border:1px solid #2a475e;border-radius:6px;overflow:hidden"><div style="position:relative;height:190px;background:#0b1016"><img src="'+esc(bg)+'" onerror="this.remove()" style="width:100%;height:100%;object-fit:cover;opacity:.88"><div style="position:absolute;inset:0;background:linear-gradient(to top,#101822 8%,transparent 65%)"></div><div style="position:absolute;left:14px;right:14px;bottom:10px"><div style="font-size:21px;font-weight:700;color:#fff;text-shadow:0 2px 6px #000">'+esc(d.name)+'</div><div style="font-size:12px;color:#8ab4f8;margin-top:2px">'+esc(gens)+'</div></div></div><div style="padding:10px 12px"><div style="color:#8f98a0;font-size:11px;margin-bottom:6px">Скриншоты из Steam (клик — открыть оригинал):</div><div class="stm-ss-grid" style="display:grid;grid-template-columns:repeat(2,1fr);gap:6px">'+(ss||'<span style="color:#718096">Нет скриншотов</span>')+'</div></div></div>';
}
// === END BLOCK: left ===

// === BLOCK: right ===
function buildPopRight(res){
  const d=res.data,rv=res.reviews||{},id=d.steam_appid,sl=String.fromCharCode(47);
  const sUrl=['https:','','store'+'.'+'steampowered'+'.'+'com','app',id,''].join(sl),dbUrl=['https:','','steamdb'+'.'+'info','app',id,''].join(sl);
  const tags=(res.tags||[]).slice(0,8).map(t=>'<span style="background:#192838;color:#67c1f5;padding:2px 7px;border-radius:3px;font-size:11.5px">'+esc(t)+'</span>').join('');
  const dt=(d.release_date&&d.release_date.date)||'—',devs=(d.developers||[]).join(', ')||'—',pubs=(d.publishers||[]).join(', ')||'—';
  const hdr=d.header_image?'<img src="'+esc(d.header_image)+'" style="width:100%;display:block">':'';
  return '<div style="width:360px;max-width:100%;flex-shrink:0;background:#101822;border:1px solid #2a475e;border-radius:6px;overflow:hidden">'+hdr+'<div style="padding:12px"><div style="color:#c6d4df;font-size:12.5px;line-height:1.42;margin-bottom:10px">'+esc(d.short_description||'')+'</div><div style="display:grid;grid-template-columns:138px 1fr;gap:4px 8px;font-size:11.5px;margin-bottom:10px"><span style="color:#556772">ВСЕ ОБЗОРЫ:</span><span>'+popRev(rv.all)+'</span><span style="color:#556772">ДАТА ВЫХОДА:</span><span style="color:#8f98a0">'+esc(dt)+'</span><span style="color:#556772">РАЗРАБОТЧИК:</span><span style="color:#66c0f4">'+esc(devs)+'</span><span style="color:#556772">ИЗДАТЕЛЬ:</span><span style="color:#66c0f4">'+esc(pubs)+'</span></div><div style="color:#556772;font-size:11px;margin-bottom:5px">Популярные пользовательские метки:</div><div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:12px">'+tags+'</div><div style="display:flex;align-items:center;justify-content:space-between;background:#17212e;padding:8px 10px;border-radius:5px;border:1px solid #2a475e"><div>'+popPrice(d,res.fx)+'</div><div style="display:flex;gap:5px"><a class="btn bg" href="'+sUrl+'" target="_blank">Купить в Steam</a><a class="btn pn" href="'+dbUrl+'" target="_blank">SteamDB</a></div></div></div></div>';
}
// === END BLOCK: right ===
"""

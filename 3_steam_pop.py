# BUILD: v1.3-split-dual-steam-popup | DATE: 2026-12-05 17:08 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_pop_3_v13_splits_dual_layout_into_3_blocks_under_45kb_u8) — Splits dual Steam popup (Block 2 left + Block 1 right) into core, left, and right blocks (<4.5KB total)

JS = r"""
// === BLOCK: core ===
const RX_BR_S=new RegExp('\\[[^\\]]*\\]','g'),RX_YR_S=new RegExp('\\((?:19|20)\\d{2}.*$');
function isGameCat(c){return /(^|>|\s)(игры|игр|games?)(\s|>|$)/i.test(String(c||''));}
function cleanStm(s){
  let t=String(s||'');
  while(t.length&&!/[A-Za-zА-Яа-яЁё0-9]/.test(t[0]))t=t.slice(1);
  return t.replace(RX_BR_S,' ').replace(RX_YR_S,'').replace(/\s+/g,' ').trim();
}
function normStmK(s){return cleanStm(s).toLowerCase().replace(/[^a-zа-яё0-9]+/g,' ').trim();}
function mkStmBtn(t){
  return '<button class="btn" style="padding:1px 6px;font-size:10.5px;background:#1b2838;color:#66c0f4;border:1px solid #2a475e;flex-shrink:0" data-sq="'+esc(t)+'" onclick="event.stopPropagation();openStmPop(this.dataset.sq)">Steam</button>';
}
function mkActPair(cp,st,cat){
  const sb=(cat!==undefined&&!isGameCat(cat))?'':mkStmBtn(st);
  return '<div style="display:flex;gap:4px;align-items:center;flex-shrink:0">'+sb+mkCp(cp)+'</div>';
}
const REV_M=new Map();let REV_Q=[],REV_W=0,REV_T=null,STM_CACHE=0,STM_POP_ACT=0,STM_USED=0,REV_BOOT=false;
function getStmPace(){
  const u=STM_USED;
  if(u>=120)return [u,0,5000];
  if(u>=105)return [u,1,1500];
  if(u>=60)return [u,1,650+Math.round((u-60)*18)];
  return [u,1,420];
}
function clsStmPop(){const d=document.getElementById('stm_pop_box');if(d){d.remove();STM_POP_ACT=0;updStmGauge();schedRevVis();}}
function mkStmPopBox(){
  const d0=document.getElementById('stm_pop_box');if(d0)d0.remove();
  const d=document.createElement('div');d.id='stm_pop_box';
  d.style.cssText='position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:1005;background:#161b22;border:1px solid #4a5568;border-radius:8px;padding:14px;width:1060px;max-width:96vw;max-height:90vh;overflow:auto;box-shadow:0 12px 36px #000';
  d.onclick=function(e){e.stopPropagation();};document.body.appendChild(d);return d;
}
document.addEventListener('click',clsStmPop);
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&document.getElementById('stm_pop_box')){e.preventDefault();clsStmPop();}});
function paintStmBtn(btn,miss){
  btn.style.background=miss?'#3b181e':'#1b2838';
  btn.style.color=miss?'#fc8181':'#66c0f4';
  btn.style.borderColor=miss?'#9b2c2c':'#2a475e';
  btn.title=miss?'Не найдено в Steam':'Карточка Steam со скриншотами';
}
function applyRevInline(q,res){
  const nk=normStmK(q);
  REV_M.set(q,res);REV_M.set(nk,res);
  const h=fmtRevInline(res),miss=Boolean(res&&res.ok===false);
  document.querySelectorAll('span[data-rq]').forEach(function(el){if(el.dataset.rq===q||normStmK(el.dataset.rq)===nk)el.innerHTML=h;});
  document.querySelectorAll('button[data-sq]').forEach(function(b){if(b.dataset.sq===q||normStmK(b.dataset.sq)===nk)paintStmBtn(b,miss);});
}
async function pumpRevVis(){
  if(!REV_BOOT||document.getElementById('stm_pop_box')||!REV_Q.length){updStmGauge();return;}
  const p=getStmPace();
  if(p[1]===0){setTimeout(pumpRevVis,p[2]);return;}
  if(REV_W>=p[1])return;
  REV_W++;const q=REV_Q.shift(),nk=normStmK(q);updStmGauge();
  let wasNet=false;
  if(REV_M.has(nk)){applyRevInline(q,REV_M.get(nk));}
  else{
    try{
      const cc=localStorage.getItem('rt_steam_cc')||'RU',sl=String.fromCharCode(47);
      const r=await fetch(['','api','steam_rev'].join(sl)+'?q='+encodeURIComponent(q)+'&cc='+encodeURIComponent(cc)+'&mode=vis');
      if(r.ok){
        const res=await r.json();
        if(res.lim&&res.lim.used!==undefined)STM_USED=res.lim.used;
        if(!res.cap){if(res.cached)STM_CACHE++;else wasNet=true;applyRevInline(q,res);}
      }
    }catch(e){void 0;}
  }
  REV_W--;updStmGauge();
  if(REV_Q.length&&!document.getElementById('stm_pop_box')){setTimeout(pumpRevVis,wasNet?getStmPace()[2]:25);}
}
function schedRevVis(){
  clearTimeout(REV_T);
  REV_T=setTimeout(function(){
    if(!REV_BOOT||document.getElementById('stm_pop_box'))return;
    const h=window.innerHeight||800,want=[];
    document.querySelectorAll('button[data-sq]').forEach(function(b){
      if(!b.offsetParent)return;
      const nk=normStmK(b.dataset.sq);
      if(REV_M.has(nk))paintStmBtn(b,REV_M.get(nk).ok===false);
    });
    document.querySelectorAll('span[data-rq]').forEach(function(el){
      if(!el.offsetParent)return;
      const q=el.dataset.rq;if(!q)return;
      const nk=normStmK(q);
      if(REV_M.has(q)||REV_M.has(nk)){if(!el.innerHTML)el.innerHTML=fmtRevInline(REV_M.get(q)||REV_M.get(nk));return;}
      const r=el.getBoundingClientRect();
      if(r.bottom>0&&r.top<h&&!want.includes(q))want.push(q);
    });
    REV_Q=want;updStmGauge();pumpRevVis();
  },300);
}
document.addEventListener('scroll',schedRevVis,{capture:true,passive:true});
// === END BLOCK: core ===

// === BLOCK: left ===
function gradColor(val,maxV,midV){
  const v=Math.max(0,Math.min(maxV,Number(val)||0)),mid=midV||(maxV/2);
  if(v<=mid){const t=v/mid;return 'rgb(255,'+Math.round(75+100*t)+','+Math.round(75-25*t)+')';}
  const t=(v-mid)/(maxV-mid);
  return 'rgb('+Math.round(255-175*t)+','+Math.round(175+60*t)+','+Math.round(50+60*t)+')';
}
function fmtRevInline(v){
  if(!v||!v.ok||!v.all||!v.all.total)return '';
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
  return '<div style="flex:1;min-width:340px;background:#101822;border:1px solid #2a475e;border-radius:6px;overflow:hidden"><div style="position:relative;height:190px;background:#0b1016"><img src="'+esc(bg)+'" onerror="this.style.display=\'none\'" style="width:100%;height:100%;object-fit:cover;opacity:.88"><div style="position:absolute;inset:0;background:linear-gradient(to top,#101822 8%,transparent 65%)"></div><div style="position:absolute;left:14px;right:14px;bottom:10px"><div style="font-size:21px;font-weight:700;color:#fff;text-shadow:0 2px 6px #000">'+esc(d.name)+'</div><div style="font-size:12px;color:#8ab4f8;margin-top:2px">'+esc(gens)+'</div></div></div><div style="padding:10px 12px"><div style="color:#8f98a0;font-size:11px;margin-bottom:6px">Скриншоты из Steam (клик — открыть оригинал):</div><div class="stm-ss-grid" style="display:grid;grid-template-columns:repeat(2,1fr);gap:6px">'+(ss||'<span style="color:#718096">Нет скриншотов</span>')+'</div></div></div>';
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
async function openStmPop(rawTitle){
  const q=cleanStm(rawTitle),cc=localStorage.getItem('rt_steam_cc')||'RU',box=mkStmPopBox(),sl=String.fromCharCode(47);
  STM_POP_ACT++;updStmGauge();
  box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #2d3748"><span style="color:#66c0f4;font-weight:700">Steam: '+esc(q)+'</span><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div><div style="color:#90cdf4;padding:16px">⏳ Обновляю карточку и глобальные отзывы из Steam ('+cc+')...</div>';
  let res={ok:false,error:'Ошибка сети'};
  try{
    res=await(await fetch(['','api','steam_main'].join(sl)+'?q='+encodeURIComponent(q)+'&cc='+encodeURIComponent(cc)+'&force=1')).json();
  }catch(e){void 0;}
  STM_POP_ACT=Math.max(0,STM_POP_ACT-1);updStmGauge();
  if(!document.getElementById('stm_pop_box'))return;
  if(!res.ok){
    applyRevInline(q,{ok:false});
    box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b style="color:#fc8181">Не найдено в Steam</b><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div><div style="color:#94a3b8">'+esc(res.error||'Не найдено')+'</div>';
    return;
  }
  const allRv=res.reviews?res.reviews.all:null;
  applyRevInline(q,{ok:true,all:allRv});
  const hdTxt='STEAM STORE • ID: '+res.data.steam_appid+' (обновлено)';
  box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding-bottom:6px;border-bottom:1px solid #2d3748"><span style="color:#66c0f4;font-weight:700;font-size:12px">'+hdTxt+'</span><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div><div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">'+buildPopLeft(res)+buildPopRight(res)+'</div>';
}
// === END BLOCK: right ===
"""

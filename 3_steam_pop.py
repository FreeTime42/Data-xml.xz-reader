# BUILD: v1.3-split-dual-steam-popup | DATE: 2026-12-05 17:08 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_pop_3_v13_splits_dual_layout_into_3_blocks_under_45kb_u8) — Splits dual Steam popup (Block 2 left + Block 1 right) into core, left, and right blocks (<4.5KB total)

JS = r"""
// === BLOCK: core ===
const RX_BR_S=new RegExp('\\[[^\\]]*\\]','g'),RX_YR_S=new RegExp('\\((?:19|20)\\d{2}.*$');
function isGameCat(cat){
  const s=String(cat||'').toLowerCase();
  return /(^|>|\s)(игры|игр|games?)(\s|>|$)/i.test(s);
}
function cleanStm(s){
  let t=String(s||'');
  while(t.length&&!/[A-Za-zА-Яа-яЁё0-9]/.test(t[0]))t=t.slice(1);
  return t.replace(RX_BR_S,' ').replace(RX_YR_S,'').replace(/\s+/g,' ').trim();
}
function mkStmBtn(t){
  return '<button class="btn" style="padding:1px 6px;font-size:10.5px;background:#1b2838;color:#66c0f4;border:1px solid #2a475e;flex-shrink:0" data-sq="'+esc(t)+'" onclick="event.stopPropagation();openStmPop(this.dataset.sq)" title="Карточка Steam со скриншотами">Steam</button>';
}
function mkActPair(cp,st,cat){
  const sb=(cat!==undefined&&!isGameCat(cat))?'':mkStmBtn(st);
  return '<div style="display:flex;gap:4px;align-items:center;flex-shrink:0">'+sb+mkCp(cp)+'</div>';
}
function clsStmPop(){const d=document.getElementById('stm_pop_box');if(d)d.remove();}
function mkStmPopBox(){
  clsStmPop();
  const d=document.createElement('div');d.id='stm_pop_box';
  d.style.cssText='position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:1005;background:#161b22;border:1px solid #4a5568;border-radius:8px;padding:14px;width:1060px;max-width:96vw;max-height:90vh;overflow:auto;box-shadow:0 12px 36px #000';
  d.onclick=e=>e.stopPropagation();document.body.appendChild(d);return d;
}
document.addEventListener('click',clsStmPop);
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&document.getElementById('stm_pop_box')){e.preventDefault();clsStmPop();}});
// === END BLOCK: core ===

// === BLOCK: left ===
function popPrice(d,fx){
  if(d.is_free)return '<b style="color:#68d391;font-size:14px">Бесплатно</b>';
  const p=d.price_overview;
  if(!p)return '<span style="color:#94a3b8;font-size:11.5px">Нет цены / Не вышла</span>';
  const rate=(p.currency&&p.currency!=='RUB'&&fx)?fx[p.currency]:0;
  const rub=rate?' <span style="color:#94a3b8;font-size:11.5px;font-weight:400">(~'+Math.round((p.final/100)*rate).toLocaleString('ru-RU')+' ₽)</span>':'';
  if(p.discount_percent>0)return '<span style="background:#4c6b22;color:#beee11;padding:2px 5px;border-radius:3px;font-weight:700;margin-right:5px">-'+p.discount_percent+'%</span><span style="text-decoration:line-through;color:#738895;font-size:11px;margin-right:5px">'+esc(p.initial_formatted)+'</span><b style="color:#beee11;font-size:14px">'+esc(p.final_formatted)+'</b>'+rub;
  return '<b style="color:#fff;font-size:14px">'+esc(p.final_formatted)+'</b>'+rub;
}
function popRev(r){
  if(!r||!r.total)return '<span style="color:#8f98a0">Нет обзоров</span>';
  const col=(r.desc||'').toLowerCase().includes('отрицат')?'#c35c2c':'#66c0f4';
  const pct=r.pct?' — <b>'+r.pct+'%</b>':'';
  return '<b style="color:'+col+'">'+esc(r.desc||'Есть отзывы')+'</b>'+pct+' <span style="color:#8f98a0">('+Number(r.total).toLocaleString()+')</span>';
}
function buildPopLeft(res){
  const d=res.data,fb=(res.fallback||res.cc!=='RU')?'<span style="background:#744210;color:#fefcbf;padding:2px 6px;border-radius:4px;font-size:11px;margin-left:8px">Скрыта в РФ • '+esc(res.cc)+'</span>':'';
  const shots=(d.screenshots||[]).slice(0,4).map(s=>'<a href="'+esc(s.path_full)+'" target="_blank"><img src="'+esc(s.path_thumbnail)+'" style="width:100%;height:124px;object-fit:cover;border-radius:5px;border:1px solid #2d3748;display:block"></a>').join('');
  const main=(d.screenshots&&d.screenshots[0])?'<a href="'+esc(d.screenshots[0].path_full)+'" target="_blank"><img src="'+esc(d.screenshots[0].path_full)+'" style="width:100%;max-height:240px;object-fit:cover;border-radius:6px;border:1px solid #2d3748;display:block;margin-bottom:8px"></a>':'';
  const gens=(d.genres||[]).map(g=>'<span class="tag">'+esc(g.description)+'</span>').join('');
  return '<div style="flex:1;min-width:340px"><div style="font-size:18px;font-weight:700;color:#fff;margin-bottom:6px">'+esc(d.name)+fb+'</div><div style="margin-bottom:8px">'+gens+'</div>'+main+'<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:8px">'+shots+'</div></div>';
}
// === END BLOCK: left ===

// === BLOCK: right ===
function buildPopRight(res){
  const d=res.data,rv=res.reviews||{},id=d.steam_appid,sl=String.fromCharCode(47);
  const sUrl=['https:','','store'+'.'+'steampowered'+'.'+'com','app',id,''].join(sl),dbUrl=['https:','','steamdb'+'.'+'info','app',id,''].join(sl);
  const tags=(res.tags||[]).slice(0,8).map(t=>'<span style="background:#192838;color:#67c1f5;padding:2px 7px;border-radius:3px;font-size:11.5px">'+esc(t)+'</span>').join('');
  const dt=(d.release_date&&d.release_date.date)||'—',devs=(d.developers||[]).join(', ')||'—',pubs=(d.publishers||[]).join(', ')||'—';
  const hdr=d.header_image?'<img src="'+esc(d.header_image)+'" style="width:100%;display:block">':'';
  return '<div style="width:360px;max-width:100%;flex-shrink:0;background:#101822;border:1px solid #2a475e;border-radius:6px;overflow:hidden">'+hdr+'<div style="padding:12px"><div style="color:#c6d4df;font-size:12.5px;line-height:1.42;margin-bottom:10px">'+esc(d.short_description||'')+'</div><div style="display:grid;grid-template-columns:138px 1fr;gap:4px 8px;font-size:11.5px;margin-bottom:10px"><span style="color:#556772">ОБЗОРЫ (РУС.):</span><span>'+popRev(rv.ru)+'</span><span style="color:#556772">ВСЕ ОБЗОРЫ:</span><span>'+popRev(rv.all)+'</span><span style="color:#556772">ДАТА ВЫХОДА:</span><span style="color:#8f98a0">'+esc(dt)+'</span><span style="color:#556772">РАЗРАБОТЧИК:</span><span style="color:#66c0f4">'+esc(devs)+'</span><span style="color:#556772">ИЗДАТЕЛЬ:</span><span style="color:#66c0f4">'+esc(pubs)+'</span></div><div style="color:#556772;font-size:11px;margin-bottom:5px">Популярные пользовательские метки:</div><div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:12px">'+tags+'</div><div style="display:flex;align-items:center;justify-content:space-between;background:#17212e;padding:8px 10px;border-radius:5px;border:1px solid #2a475e"><div>'+popPrice(d,res.fx)+'</div><div style="display:flex;gap:5px"><a class="btn bg" href="'+sUrl+'" target="_blank">Купить в Steam</a><a class="btn pn" href="'+dbUrl+'" target="_blank">SteamDB</a></div></div></div></div>';
}
async function openStmPop(rawTitle){
  const q=cleanStm(rawTitle),cc=localStorage.getItem('rt_steam_cc')||'RU',box=mkStmPopBox(),sl=String.fromCharCode(47);
  box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #2d3748"><span style="color:#66c0f4;font-weight:700">Steam: '+esc(q)+'</span><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div><div style="color:#90cdf4;padding:16px">⏳ Обновляю карточку и отзывы из Steam ('+cc+')...</div>';
  const res=await(await fetch(['','api','steam_main'].join(sl)+'?q='+encodeURIComponent(q)+'&cc='+encodeURIComponent(cc)+'&force=1')).json();
  if(!res.ok){box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b style="color:#fc8181">Не найдено в Steam</b><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div><div style="color:#94a3b8">'+esc(res.error||'Не найдено')+'</div>';return;}
  const hdTxt='STEAM STORE • ID: '+res.data.steam_appid+' (обновлено)';
  box.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;padding-bottom:6px;border-bottom:1px solid #2d3748"><span style="color:#66c0f4;font-weight:700;font-size:12px">'+hdTxt+'</span><button class="btn pn" onclick="clsStmPop()">✕ Закрыть</button></div><div style="display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap">'+buildPopLeft(res)+buildPopRight(res)+'</div>';
}
// === END BLOCK: right ===
"""

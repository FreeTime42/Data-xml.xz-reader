# BUILD: v2.0-four-showcase-pages | DATE: 2026-12-05 17:10 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab4_3_v20_renders_4_switchable_steam_card_layouts_u8) — Fetches single main game via /api/steam_main and lets user cycle through 4 distinct product card page templates

HTML = (
# === BLOCK: html ===
r"""
<div id="v4" style="display:none">
  <div class="panel" style="margin-bottom:10px">
    <div class="bar" style="margin:0">
      <input id="q4" placeholder="Название игры для Steam (выберет главную без DLC)..." onkeydown="if(event.key==='Enter')runSteam4()">
      <select id="cc4" style="flex:0;min-width:auto" onchange="if(document.getElementById('q4').value.trim())runSteam4()">
        <option value="RU">RU (РФ)</option>
        <option value="US">US (США)</option>
        <option value="KZ">KZ (Казахстан)</option>
      </select>
      <button class="btn bb" onclick="runSteam4()">Найти игру</button>
      <button class="btn pn" onclick="togRaw4()">Сырой JSON</button>
      <span id="st4" class="stat">Введите запрос</span>
    </div>
    <div id="h4" style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:6px"></div>
  </div>
  <div id="pgBar4" class="panel" style="display:none;margin-bottom:10px;padding:7px 12px">
    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap">
      <div style="display:flex;align-items:center;gap:5px;flex-wrap:wrap">
        <button class="btn pn" onclick="stepPg4(-1)" title="Предыдущий вариант">◀</button>
        <button id="pgb1" class="btn bb" onclick="setPg4(1)">Страница 1: Блок Steam</button>
        <button id="pgb2" class="btn pn" onclick="setPg4(2)">Страница 2: Витрина + Скрины</button>
        <button id="pgb3" class="btn pn" onclick="setPg4(3)">Страница 3: Плашка для Info</button>
        <button id="pgb4" class="btn pn" onclick="setPg4(4)">Страница 4: Баннер</button>
        <button class="btn pn" onclick="stepPg4(1)" title="Следующий вариант">▶</button>
      </div>
      <span id="pgHint4" class="stat">Листайте варианты кнопками ◀ ▶</span>
    </div>
  </div>
  <div id="show4" style="margin-bottom:10px"></div>
  <div id="rawBox4" class="panel" style="display:none">
    <div style="font-size:12px;color:#94a3b8;margin-bottom:6px">Сырой ответ сервера:</div>
    <pre id="out4" style="margin:0;white-space:pre-wrap;word-break:break-word;font-size:12px;color:#e2e8f0;background:#12161d;padding:10px;border-radius:6px;max-height:50vh;overflow:auto"></pre>
  </div>
</div>
"""
# === END BLOCK: html ===
)

JS = r"""
// === BLOCK: hist ===
const ST_HIST_K='rt_steam_hist3';
let CUR_GAME4=null,CUR_PG4=1;
function getHist4(){try{const a=JSON.parse(localStorage.getItem(ST_HIST_K)||'[]');return Array.isArray(a)?a.slice(0,3):[];}catch(e){return [];}}
function renderHist4(){
  const box=document.getElementById('h4');if(!box)return;
  const arr=getHist4();box.innerHTML='';if(!arr.length)return;
  const lbl=document.createElement('span');lbl.className='stat';lbl.textContent='Последние 3:';box.appendChild(lbl);
  arr.forEach(q=>{const b=document.createElement('button');b.className='btn pn';b.style.cssText='padding:2px 8px;font-size:11px';b.textContent=q;b.onclick=()=>runSteam4(q);box.appendChild(b);});
}
function pushHist4(q){
  const arr=[q,...getHist4().filter(x=>x.toLowerCase()!==q.toLowerCase())].slice(0,3);
  try{localStorage.setItem(ST_HIST_K,JSON.stringify(arr));}catch(e){}
  renderHist4();
}
function togRaw4(){const b=document.getElementById('rawBox4');b.style.display=b.style.display==='none'?'block':'none';}
function setPg4(n){
  CUR_PG4=n;
  [1,2,3,4].forEach(i=>{const b=document.getElementById('pgb'+i);if(b)b.className='btn '+(i===n?'bb':'pn');});
  renderShowcase4();
}
function stepPg4(d){let n=CUR_PG4+d;if(n<1)n=4;if(n>4)n=1;setPg4(n);}
function priceHtml4(d){
  if(d.is_free)return '<b style="color:#68d391;font-size:15px">Бесплатно</b>';
  const p=d.price_overview;
  if(!p)return '<span style="color:#94a3b8;font-size:12px">Цена не указана / Не вышла</span>';
  if(p.discount_percent>0)return '<span style="background:#4c6b22;color:#beee11;padding:2px 6px;border-radius:3px;font-weight:700;margin-right:6px">-'+p.discount_percent+'%</span><span style="text-decoration:line-through;color:#738895;font-size:12px;margin-right:6px">'+esc(p.initial_formatted)+'</span><b style="color:#beee11;font-size:15px">'+esc(p.final_formatted)+'</b>';
  return '<b style="color:#fff;font-size:15px">'+esc(p.final_formatted)+'</b>';
}
function revLine4(r){
  if(!r||!r.total)return '<span style="color:#8f98a0">Нет обзоров</span>';
  const bad=(r.desc||'').toLowerCase().includes('отрицат');
  const col=bad?'#c35c2c':'#66c0f4';
  return '<b style="color:'+col+'">'+esc(r.desc||'Есть отзывы')+'</b> <span style="color:#8f98a0">('+Number(r.total).toLocaleString()+')</span>';
}
// === END BLOCK: hist ===

// === BLOCK: tpl_12 ===
function links4(id){
  const sDom='store'+'.'+'steampowered'+'.'+'com',dbDom='steamdb'+'.'+'info';
  return {s:['https:','',sDom,'app',id,''].join('/'),db:['https:','',dbDom,'app',id,''].join('/')};
}
function buildPage1(res){
  const d=res.data,rv=res.reviews||{},u=links4(d.steam_appid);
  const fb=(res.fallback||res.cc!=='RU')?'<span style="background:#744210;color:#fefcbf;padding:2px 6px;border-radius:4px;font-size:11px;margin-left:8px">Скрыта в РФ • '+esc(res.cc)+'</span>':'';
  const tags=(res.tags||[]).map(t=>'<span style="background:#192838;color:#67c1f5;padding:3px 8px;border-radius:3px;font-size:12px">'+esc(t)+'</span>').join('');
  const dt=(d.release_date&&d.release_date.date)||'—',devs=(d.developers||[]).join(', ')||'—',pubs=(d.publishers||[]).join(', ')||'—';
  const hdr=d.header_image?'<img src="'+esc(d.header_image)+'" style="width:100%;display:block;border-radius:4px 4px 0 0">':'';
  return '<div style="max-width:460px;margin:0 auto;background:#101822;border:1px solid #2a475e;border-radius:6px;overflow:hidden;box-shadow:0 8px 24px rgba(0,0,0,.5)">'+hdr+'<div style="padding:14px"><div style="font-size:18px;font-weight:700;color:#fff;margin-bottom:8px">'+esc(d.name)+fb+'</div><div style="color:#c6d4df;font-size:13px;line-height:1.45;margin-bottom:12px">'+esc(d.short_description||'')+'</div><div style="display:grid;grid-template-columns:155px 1fr;gap:5px 10px;font-size:12px;margin-bottom:12px"><span style="color:#556772">ОБЗОРЫ (РУССКИЙ):</span><span>'+revLine4(rv.ru)+'</span><span style="color:#556772">ВСЕ ОБЗОРЫ:</span><span>'+revLine4(rv.all)+'</span><span style="color:#556772">ДАТА ВЫХОДА:</span><span style="color:#8f98a0">'+esc(dt)+'</span><span style="color:#556772">РАЗРАБОТЧИК:</span><span style="color:#66c0f4">'+esc(devs)+'</span><span style="color:#556772">ИЗДАТЕЛЬ:</span><span style="color:#66c0f4">'+esc(pubs)+'</span></div><div style="color:#556772;font-size:12px;margin-bottom:6px">Популярные пользовательские метки для этого продукта:</div><div style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:14px">'+tags+'</div><div style="display:flex;align-items:center;justify-content:space-between;background:#17212e;padding:9px 12px;border-radius:5px;border:1px solid #2a475e"><div>'+priceHtml4(d)+'</div><div style="display:flex;gap:6px"><a class="btn bg" href="'+u.s+'" target="_blank">В Steam</a><a class="btn pn" href="'+u.db+'" target="_blank">SteamDB</a></div></div></div></div>';
}
function buildPage2(res){
  const d=res.data,rv=res.reviews||{},u=links4(d.steam_appid);
  const fb=(res.fallback||res.cc!=='RU')?'<span class="pill" style="background:#744210;color:#fefcbf;margin-left:8px">Скрыта в РФ • '+esc(res.cc)+'</span>':'';
  const tags=(res.tags||[]).slice(0,6).map(t=>'<span class="tag">'+esc(t)+'</span>').join('');
  const shots=(d.screenshots||[]).slice(0,4).map(s=>'<a href="'+esc(s.path_full)+'" target="_blank"><img src="'+esc(s.path_thumbnail)+'" style="width:100%;height:105px;object-fit:cover;border-radius:6px;border:1px solid #2d3748"></a>').join('');
  const hdr=d.header_image?'<img src="'+esc(d.header_image)+'" style="width:320px;max-width:100%;border-radius:6px">':'';
  return '<div class="panel" style="border-color:#2b6cb0"><div style="display:flex;gap:16px;flex-wrap:wrap;align-items:flex-start">'+hdr+'<div style="flex:1;min-width:260px"><div style="font-size:19px;font-weight:700;color:#fff">'+esc(d.name)+fb+'</div><div style="color:#94a3b8;font-size:12px;margin:4px 0">Отзывы: '+revLine4(rv.ru||rv.all)+' • Выход: <b>'+esc((d.release_date&&d.release_date.date)||'')+'</b></div><div style="margin:6px 0 10px">'+tags+'</div><div style="color:#e2e8f0;line-height:1.45;margin-bottom:12px">'+esc(d.short_description||'')+'</div><div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">'+priceHtml4(d)+'<a class="btn bg" href="'+u.s+'" target="_blank">Купить в Steam</a><a class="btn pn" href="'+u.db+'" target="_blank">SteamDB</a></div></div></div><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:8px;margin-top:12px;padding-top:10px;border-top:1px solid #2a303c">'+shots+'</div></div>';
}
// === END BLOCK: tpl_12 ===

// === BLOCK: tpl_34 ===
function buildPage3(res){
  const d=res.data,rv=res.reviews||{},u=links4(d.steam_appid);
  const fb=(res.fallback||res.cc!=='RU')?'<span style="background:#744210;color:#fefcbf;padding:1px 6px;border-radius:4px;font-size:11px;margin-left:6px">Скрыта в РФ ('+esc(res.cc)+')</span>':'';
  const hdr=d.header_image?'<img src="'+esc(d.header_image)+'" style="width:184px;height:69px;object-fit:cover;border-radius:5px;flex-shrink:0">':'';
  return '<div style="max-width:860px;margin:0 auto;background:#16202d;border:1px solid #2a475e;border-radius:8px;padding:10px 14px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">'+hdr+'<div style="flex:1;min-width:220px"><div style="font-size:15px;font-weight:700;color:#fff">'+esc(d.name)+fb+'</div><div style="font-size:12px;color:#8f98a0;margin-top:3px">'+revLine4(rv.ru||rv.all)+' • '+esc((d.developers||[]).join(', '))+'</div></div><div style="display:flex;align-items:center;gap:10px">'+priceHtml4(d)+'<a class="btn bg" href="'+u.s+'" target="_blank">Поддержать в Steam</a></div></div>';
}
function buildPage4(res){
  const d=res.data,rv=res.reviews||{},u=links4(d.steam_appid);
  const bg=(d.screenshots&&d.screenshots[0])?d.screenshots[0].path_full:(d.background||'');
  const mc=d.metacritic?'<span style="background:#66cc33;color:#000;font-weight:800;padding:2px 7px;border-radius:4px;font-size:12px;margin-left:8px">MC '+d.metacritic.score+'</span>':'';
  const tags=(res.tags||[]).slice(0,5).map(t=>'<span style="background:rgba(25,40,56,.9);color:#67c1f5;padding:3px 8px;border-radius:4px;font-size:11.5px">'+esc(t)+'</span>').join('');
  return '<div style="position:relative;border-radius:10px;overflow:hidden;border:1px solid #3b4454;background:#10151c"><div style="position:absolute;inset:0;background-image:url(\''+esc(bg)+'\');background-size:cover;background-position:center;opacity:.22"></div><div style="position:relative;padding:20px;display:flex;gap:18px;align-items:center;flex-wrap:wrap"><div style="flex:1;min-width:260px"><div style="font-size:22px;font-weight:800;color:#fff">'+esc(d.name)+mc+'</div><div style="margin:6px 0;font-size:13px">'+revLine4(rv.ru||rv.all)+'</div><div style="display:flex;gap:5px;flex-wrap:wrap;margin:8px 0">'+tags+'</div><div style="color:#cbd5e1;font-size:13px;line-height:1.45;max-width:640px">'+esc(d.short_description||'')+'</div></div><div style="background:rgba(16,24,34,.92);border:1px solid #2a475e;padding:14px 18px;border-radius:8px;text-align:right;min-width:200px"><div style="margin-bottom:10px">'+priceHtml4(d)+'</div><a class="btn bg" style="padding:7px 14px;font-size:13px" href="'+u.s+'" target="_blank">Купить в Steam</a></div></div></div>';
}
function renderShowcase4(){
  const box=document.getElementById('show4');if(!box||!CUR_GAME4)return;
  if(CUR_PG4===1)box.innerHTML=buildPage1(CUR_GAME4);
  else if(CUR_PG4===2)box.innerHTML=buildPage2(CUR_GAME4);
  else if(CUR_PG4===3)box.innerHTML=buildPage3(CUR_GAME4);
  else box.innerHTML=buildPage4(CUR_GAME4);
}
function initTab4(){
  renderHist4();
  const inp=document.getElementById('q4'),ccEl=document.getElementById('cc4');
  try{const sc=localStorage.getItem('rt_steam_cc');if(sc&&ccEl)ccEl.value=sc;}catch(e){}
  const hist=getHist4();
  if(inp&&!inp.value.trim()&&hist.length)inp.value=hist[0];
  if(inp)inp.focus();
}
async function runSteam4(preset){
  const inp=document.getElementById('q4'),cc=document.getElementById('cc4').value;
  const q=(preset!==undefined?preset:inp.value).trim();if(!q)return;
  inp.value=q;pushHist4(q);
  try{localStorage.setItem('rt_steam_cc',cc);}catch(e){}
  const st=document.getElementById('st4'),out=document.getElementById('out4'),box=document.getElementById('show4');
  st.textContent='Ищу главную игру в Steam ('+cc+')...';
  box.innerHTML='<div class="panel" style="color:#90cdf4">⏳ Загружаю данные игры, отзывы и метки...</div>';
  const apiUrl=['','api','steam_main'].join('/')+'?q='+encodeURIComponent(q)+'&cc='+encodeURIComponent(cc);
  const d=await(await fetch(apiUrl)).json();
  out.textContent=JSON.stringify(d,null,2);
  if(d.ok){
    CUR_GAME4=d;
    document.getElementById('pgBar4').style.display='block';
    renderShowcase4();
    st.textContent='Найдена: '+d.data.name+' • '+(d.cached?'из кэша':(d.ms+' мс'));
  }else{
    document.getElementById('pgBar4').style.display='none';
    box.innerHTML='<div class="panel" style="color:#fc8181">'+esc(d.error||'Не найдено')+'</div>';
    st.textContent='Ошибка';
  }
}
// === END BLOCK: tpl_34 ===
"""

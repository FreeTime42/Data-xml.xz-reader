# -*- coding: utf-8 -*-
# TARGET: 3_ui_js.py
# BUILD: v1.8-flat-blocks-safe-html | DATE: 2026-12-04 23:48 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_js_3_v18_unwraps_nested_blocks_and_fixes_syntax_u8) — Flat sequential blocks (<4.9KB each) with HTML escaping

JS = r"""
window.onerror=(m,u,l)=>{document.getElementById('st').textContent='Ошибка JS: '+m;fetch('/api/js_err',{method:'POST',body:JSON.stringify({msg:m+' (стр.'+l+')'})});};
// === BLOCK: helpers ===
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let RAW=[],spath=[],sel=new Map(),curCats=[],wasBusy=false;
const norm=s=>s.replace(/^(?:\[[^\]]+\]\s*)+/,'').toLowerCase().replace(/[^a-zа-яё0-9]+/gi,' ').trim();
const fmtMb=m=>m>=1024?(m/1024).toFixed(2)+' GB':m.toFixed(1)+' MB';
const getTags=ft=>(ft.match(/\[\s*(?:Опрос|Некондиционная раздача|В разработке|Демоверсия|Recomp|VR Only|VR Supported|Mod)\s*\]/gi)||[]).map(t=>t.slice(1,-1).trim());
const moveJunkEnd=ft=>{
  let s=ft.replace(/^(?:[»√*!?#TТ]\s*·\s*|[^A-Za-zА-Яа-яЁё0-9\[(]+)+/,'').trim(),junk=[];
  s=s.replace(/^(?:\[([^\]]+)\]\s*)+/,m=>{(m.match(/\[([^\]]+)\]/g)||[]).forEach(t=>junk.push('['+t.slice(1,-1).trim()+']'));return '';}).trim();
  return junk.length?`${esc(s)} ${esc(junk.join(' '))}`:esc(s);
};
const mkBtns=it=>{
  const iu=`/slide?hash=${encodeURIComponent(it.hash||'')}&forum=${encodeURIComponent(it.db_forum||it.folder_cat||'')}&title=${encodeURIComponent(it.db_title||it.full_title)}`;
  if(it.hash){
    const c=it.info_ready?'bg':'bb',tip=it.info_ready?'Зелёный: БД + описание Info загружены':'Синий: есть в БД (Magnet), но Info раздела ещё не загружен';
    return `<div class="acts" onclick="event.stopPropagation()"><a class="btn ${c}" href="${iu}" target="_blank" title="${tip}">Info</a><a class="btn bm" href="magnet:?xt=urn:btih:${it.hash}&tr=http://retracker.local">Magnet</a></div>`;
  }
  return `<div class="acts" onclick="event.stopPropagation()"><a class="btn bstub" href="${iu}" target="_blank" title="Нейтральный: только живой форум (нет в XML-базе)">Info</a><span class="btn bstub">Нет Magnet</span></div>`;
};
function sw(n){
  [1,2,3].forEach(i=>{
    document.getElementById('v'+i).style.display=n===i?'block':'none';
    document.getElementById('t'+i).className='tab'+(n===i?' act':'');
  });
  if(n===2){pollXml();if(!curCats.length)loadCats();}
}
// === END BLOCK: helpers ===

// === BLOCK: branches ===
let WIN_START=0,TOTAL_GRP=0,LOCK=false,SEL_CAT='',C_PATH=[];
const W_SIZE=500,W_STEP=250;
function pickCat(v){
  SEL_CAT=v;const b=document.getElementById('cbtn');
  b.textContent=(v||'Все разделы')+' ▾';b.className='cbtn'+(v?' act':'');
  document.getElementById('cmenu').classList.remove('open');render(true);
}
function togCMenu(e){e.stopPropagation();const m=document.getElementById('cmenu');m.classList.toggle('open');if(m.classList.contains('open'))renderCMenu();}
document.addEventListener('click',()=>document.getElementById('cmenu')?.classList.remove('open'));
function renderCMenu(){
  const m=document.getElementById('cmenu'),d=C_PATH.length,cnt=new Map(),hasSub=new Set();
  RAW.forEach(x=>{
    const ps=(x.folder_cat||'').split(' > ').map(s=>s.trim()).filter(Boolean);
    if(ps.slice(0,d).join('\x00')===C_PATH.join('\x00')&&ps.length>d){
      const k=ps[d];cnt.set(k,(cnt.get(k)||0)+1);if(ps.length>d+1)hasSub.add(k);
    }
  });
  m.innerHTML='';const hd=document.createElement('div');hd.className='chd';
  if(d){
    const curFull=C_PATH.join(' > ');
    hd.innerHTML=`<span>${esc(curFull)}</span><span class="csel" id="cmAll">✓ Выбрать «${esc(C_PATH[d-1])}»</span>`;
    m.appendChild(hd);hd.querySelector('#cmAll').onclick=()=>pickCat(curFull);
  }else{
    hd.innerHTML='<span>Разделы базы</span><span class="csel" id="cmRoot">✓ Все разделы</span>';
    m.appendChild(hd);hd.querySelector('#cmRoot').onclick=()=>pickCat('');
  }
  [...cnt.entries()].sort((a,b)=>b[1]-a[1]).forEach(([name,c])=>{
    const full=[...C_PATH,name].join(' > '),row=document.createElement('div');row.className='crow';
    row.innerHTML=`${d?'<span class="cnav" id="bBk">◂</span>':''}<div class="cname"><span>${esc(name)}</span><span style="color:#8ab4f8">${c.toLocaleString()}</span></div>${hasSub.has(name)?'<span class="cnav" id="bFw">▸</span>':''}`;
    row.querySelector('.cname').onclick=()=>pickCat(full);
    if(d)row.querySelector('#bBk').onclick=()=>{C_PATH.pop();renderCMenu();};
    if(hasSub.has(name))row.querySelector('#bFw').onclick=()=>{C_PATH.push(name);renderCMenu();};
    m.appendChild(row);
  });
}
function loadMain(){
  document.getElementById('st').textContent='Загрузка базы...';
  fetch('/api/data').then(r=>r.json()).then(d=>{
    const seen=new Set();
    RAW=(d.items||[]).filter(x=>{const k=x.full_title+'|'+x.size;return seen.has(k)?false:(seen.add(k),true);});
    const ts=d.updated_at?`Форум обновлён: ${d.updated_at} • `:'';
    const matched=RAW.filter(x=>x.hash).length.toLocaleString();
    document.getElementById('dbBadge').textContent=ts+(d.has_db?`В архиве SQLite: ${matched} совп.`:'Архив SQLite не собран');
    render(true);
  }).catch(e=>{document.getElementById('st').textContent='Ошибка: '+e;fetch('/api/js_err',{method:'POST',body:JSON.stringify({msg:'fetch /api/data: '+e})});});
}
// === END BLOCK: branches ===

// === BLOCK: render_tbl ===
function render(resetWin,focusIdx){
  if(resetWin!==false)WIN_START=0;
  const qw=document.getElementById('q').value.toLowerCase().replace(/['’`]/g,'').split(/\s+/).filter(Boolean);
  const sk=document.getElementById('sort').value,dir=+document.getElementById('dir').value;
  const cmp=(a,b)=>sk==='name'?(a.title||a.full_title).localeCompare(b.title||b.full_title)*dir:((a[sk]-b[sk])*dir)||((b.seeds-a.seeds)*dir);
  const filt=RAW.filter(x=>{
    if(SEL_CAT&&x.folder_cat!==SEL_CAT&&!x.folder_cat.startsWith(SEL_CAT+' > '))return false;
    return !qw.length||qw.every(w=>(x.full_title+' '+x.folder_cat+' '+(x.author||'')).toLowerCase().replace(/['’`]/g,'').includes(w));
  });
  const map=new Map();
  filt.forEach(x=>((x.branches&&x.branches.length)?x.branches:[x.name]).forEach(b=>{
    const cleanT=b.replace(/^(?:\[[^\]]+\]\s*)+/,'').trim()||b,k=norm(cleanT);
    if(!k)return;if(!map.has(k))map.set(k,{title:cleanT,items:[],tags:new Set()});
    const g=map.get(k);g.items.push(x);getTags(x.full_title).forEach(t=>g.tags.add(t));
  }));
  const groups=[...map.values()].map(g=>{
    g.items.sort(cmp);g.seeds=Math.max(...g.items.map(i=>i.seeds));g.leeches=Math.max(...g.items.map(i=>i.leeches));
    g.downloads=g.items.reduce((s,i)=>s+i.downloads,0);g.size_mb=Math.max(...g.items.map(i=>i.size_mb));
    g.min_mb=Math.min(...g.items.map(i=>i.size_mb));g.folders=[...new Set(g.items.map(i=>i.folder_cat))].join(', ');
    return g;
  });
  groups.sort(cmp);TOTAL_GRP=groups.length;
  if(WIN_START>=TOTAL_GRP)WIN_START=Math.max(0,TOTAL_GRP-W_SIZE);
  const shown=groups.slice(WIN_START,WIN_START+W_SIZE);
  document.getElementById('st').textContent=TOTAL_GRP?`${WIN_START+1}–${WIN_START+shown.length} из ${TOTAL_GRP} веток`:'0 веток';
  const tb=document.getElementById('tb');tb.innerHTML='';
  const navSt='text-align:center;padding:8px;background:#181c22;color:#8ab4f8;font-size:12px;cursor:pointer';
  if(WIN_START>0){
    const trTop=document.createElement('tr'),stepUp=Math.min(W_STEP,WIN_START);
    trTop.innerHTML=`<td colspan="7" style="${navSt}">↑ Показать предыдущие ${stepUp}</td>`;
    trTop.onclick=()=>{WIN_START=Math.max(0,WIN_START-W_STEP);render(false,stepUp);};tb.appendChild(trTop);
  }
  const rowEls=[];
  shown.forEach(g=>{
    const tr=document.createElement('tr');tr.className='grp';
    const multi=g.items.length>1,sz=multi&&g.min_mb!==g.size_mb?`${fmtMb(g.min_mb)} — ${fmtMb(g.size_mb)}`:g.items[0].size;
    const dlCell=g.downloads>0?`<td class="num dl">${g.downloads.toLocaleString()}</td>`:'<td class="num" style="color:#4a5568">—</td>';
    tr.innerHTML=`<td><span class="ico">${multi?'▸':''}</span><b>${esc(g.title)}</b>${multi?`<span class="badge">${g.items.length} вар.</span>`:''}${[...g.tags].map(t=>`<span class="tag">${esc(t)}</span>`).join('')}</td><td class="fldr">${esc(g.folders)}</td><td class="num">${sz}</td><td class="num s">${g.seeds}</td><td class="num l">${g.leeches}</td>${dlCell}<td>${multi?'':mkBtns(g.items[0])}</td>`;
    tb.appendChild(tr);rowEls.push(tr);
    let subs=null;
    tr.onclick=()=>{
      if(!subs){
        subs=g.items.map(it=>{
          const sr=document.createElement('tr');sr.className='sub open';
          const au=it.author?`<div style="color:#b794f4;font-size:11px;margin-top:2px">Автор: ${esc(it.author)}</div>`:'';
          const subDl=it.downloads>0?`<td class="num dl">${it.downloads.toLocaleString()}</td>`:'<td class="num" style="color:#4a5568">—</td>';
          sr.innerHTML=`<td style="padding-left:24px">${it.is_pack?'<span class="pack">СБОРНИК</span>':''}${moveJunkEnd(it.full_title)}</td><td class="fldr">${esc(it.folder_cat)}${au}</td><td class="num">${it.size}</td><td class="num s">${it.seeds}</td><td class="num l">${it.leeches}</td>${subDl}<td>${mkBtns(it)}</td>`;
          return sr;
        });
        subs.slice().reverse().forEach(sr=>tr.after(sr));
      }else subs.forEach(s=>s.classList.toggle('open'));
    };
  });
  const rem=TOTAL_GRP-(WIN_START+shown.length);
  if(rem>0){
    const mr=document.createElement('tr'),stepDn=Math.min(W_STEP,rem);
    mr.innerHTML=`<td colspan="7" style="${navSt}">↓ Показать ещё +${stepDn}</td>`;
    mr.onclick=()=>{const shift=Math.min(W_STEP,rem);WIN_START+=shift;render(false,shown.length-shift);};tb.appendChild(mr);
  }
  if(typeof focusIdx==='number'&&rowEls[focusIdx])rowEls[focusIdx].scrollIntoView({block:'start'});
}
window.addEventListener('scroll',()=>{
  if(LOCK||document.getElementById('v1').style.display==='none')return;
  const rem=TOTAL_GRP-(WIN_START+W_SIZE),st=window.scrollY||document.documentElement.scrollTop,sh=Math.max(document.body.scrollHeight,document.documentElement.scrollHeight);
  if(rem>0&&window.innerHeight+st>=sh-80){LOCK=true;const shift=Math.min(W_STEP,rem);WIN_START+=shift;render(false,W_SIZE-shift);setTimeout(()=>{LOCK=false;},350);}
  else if(WIN_START>0&&st<=15){LOCK=true;const stepUp=Math.min(W_STEP,WIN_START);WIN_START-=stepUp;render(false,stepUp);setTimeout(()=>{LOCK=false;},350);}
});
// === END BLOCK: render_tbl ===

// === BLOCK: xml_api ===
function updSelCnt(){
  let tot=0;sel.forEach(v=>{if(v.cnt)tot+=v.cnt;});
  document.getElementById('sc').textContent=sel.size?`${sel.size} разд. / ${tot.toLocaleString()} шт.`:'0';
}
async function pollXml(){
  const d=await(await fetch('/api/xml_st')).json();
  const dbP=d.has_db?`<span class="pill pn" style="color:#90cdf4">SQLite БД: ${esc(d.db)}</span>`:`<span class="pill pn">SQLite БД: не собрана</span>`;
  const infP=d.ac>0?`<span class="pill pg">Загружено Info: ${d.ac} разд.</span>`:`<span class="pill pn">Загружено Info: 0 разд.</span>`;
  document.getElementById('xst').innerHTML=`<span>Архив: <b>${esc(d.arc)}</b></span>${dbP}${infP}`;
  document.getElementById('xpf').style.width=d.pct+'%';
  const xm=document.getElementById('xmsg');xm.textContent=d.msg;xm.style.color=d.err?'#fc8181':'';
  document.getElementById('xb1').disabled=d.busy||!d.has_arc;document.getElementById('xb2').disabled=d.busy||!d.has_arc;
  if(d.busy){wasBusy=true;setTimeout(pollXml,800);}else if(wasBusy){wasBusy=false;loadCats();loadMain();}
}
async function runXml(mode,onlySel){
  const t=onlySel?[...sel.values()].map(v=>v.path||v):[];
  if(onlySel&&!t.length)return alert('Сначала отметьте нужные разделы галочками!');
  await fetch('/api/xml_run',{method:'POST',body:JSON.stringify({mode,targets:t})});pollXml();
}
async function rstXml(){
  if(!confirm('Остановить обработку и очистить .db + Info-архивы?'))return;
  await fetch('/api/xml_reset',{method:'POST'});pollXml();loadCats();loadMain();
}
function togCat(k,f,cnt){sel.has(k)?sel.delete(k):sel.set(k,{path:f,cnt:cnt||0});updSelCnt();renderCats(true);}
function selAllCats(){curCats.forEach(it=>{const f=[...spath,it.name];sel.set(JSON.stringify(f),{path:f,cnt:it.count});});updSelCnt();renderCats(true);}
function renderCats(hasDb){
  document.getElementById('bk').style.display=spath.length?'inline-block':'none';
  const title=spath.length?esc(spath.join(' > ')):'Разделы в SQLite';
  const leg=`<span style="color:#4a5568">|</span><span style="font-size:11px;color:#68d391">● БД + Info</span><span style="font-size:11px;color:#63b3ed">● Частично Info</span><span style="font-size:11px;color:#a0aec0">● Только БД</span>`;
  document.getElementById('crumb').innerHTML=`<b>${title}</b>${leg}`;
  const b=document.getElementById('cats');b.innerHTML=hasDb?'':'<div class="fldr">Нажмите «1. Обновить БД поиска (быстро)», чтобы загрузить разделы.</div>';
  curCats.forEach(it=>{
    const f=[...spath,it.name],k=JSON.stringify(f),e=document.createElement('div');
    const cls=(it.st==='full'?' ok':(it.st==='part'?' part':''))+(sel.has(k)?' sel':''),ico=it.st==='full'?'✓':(it.st==='part'?'◐':'+');
    e.className='cat'+cls;
    e.innerHTML=`<input type="checkbox" ${sel.has(k)?'checked':''}><div class="cl"><span>${ico} ${esc(it.name)}</span><span>${it.count.toLocaleString()}</span></div>`;
    e.querySelector('input').onchange=()=>togCat(k,f,it.count);
    e.querySelector('.cl').onclick=()=>{spath.push(it.name);loadCats();};
    b.appendChild(e);
  });
}
async function loadCats(){
  document.getElementById('cats').innerHTML='<div class="fldr">⏳ Загрузка разделов из SQLite (первый раз занимает 2–4 сек)...</div>';
  const d=await(await fetch('/api/cats?path='+encodeURIComponent(JSON.stringify(spath)))).json();
  curCats=d.items||[];renderCats(d.has_db);
}
async function doSearch(){
  const q=document.getElementById('sq').value.trim();if(!q)return;
  document.getElementById('sst').textContent='Поиск в SQLite...';
  const d=await(await fetch(`/api/search?q=${encodeURIComponent(q)}&path=${encodeURIComponent(JSON.stringify(spath))}`)).json();
  document.getElementById('sst').textContent=`Найдено: ${d.rows.length} за ${d.ms} мс`;
  const b=document.getElementById('sres');b.innerHTML='';
  d.rows.forEach(x=>{
    const div=document.createElement('div');div.className='sitem';
    const iu=`/slide?hash=${encodeURIComponent(x.hash)}&forum=${encodeURIComponent(x.forum)}&title=${encodeURIComponent(x.title)}`,c=x.info_ready?'bg':'bb';
    div.innerHTML=`<div><b>${esc(x.title)}</b><div class="fldr">${esc(x.size)} - ${esc(x.forum)}</div></div><div class="acts"><a class="btn ${c}" href="${iu}" target="_blank">Info</a><a class="btn bm" href="magnet:?xt=urn:btih:${x.hash}&tr=http://retracker.local">Magnet</a></div>`;
    b.appendChild(div);
  });
}
// === END BLOCK: xml_api ===
['q','sort','dir'].forEach(id=>document.getElementById(id)?.addEventListener('input',()=>render(true)));
loadMain();
"""

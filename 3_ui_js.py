# BUILD: v1.9-split-col-res-and-copy-btn | DATE: 2026-12-05 15:58 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_js_3_v19_splits_col_res_and_adds_copy_buttons_u8) — Splits col_res from helpers so every block is <4.3KB and adds copy buttons to tab 1

JS = r"""
// === BLOCK: helpers ===
const _Q39=String.fromCharCode(39);
const esc=s=>String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').split(_Q39).join('');
let RAW=[],spath=[],sel=new Map(),curCats=[],wasBusy=false;
const norm=s=>s.replace(/^(?:\[[^\]]+\]\s*)+/,'').toLowerCase().replace(/[^a-zа-яё0-9]+/gi,' ').trim();
const fmtMb=m=>m>=1024?(m/1024).toFixed(2)+' GB':m.toFixed(1)+' MB';
const getTags=ft=>(ft.match(/\[\s*(?:Опрос|Некондиционная раздача|В разработке|Демоверсия|Recomp|VR Only|VR Supported|Mod)\s*\]/gi)||[]).map(t=>t.slice(1,-1).trim());
function moveJunkEnd(ft){
  let s=ft.trim(),junk=[];
  while(s.startsWith('[')){const e=s.indexOf(']');if(e<0)break;junk.push(s.slice(0,e+1).trim());s=s.slice(e+1).trim();}
  return junk.length?(esc(s)+' '+esc(junk.join(' '))):esc(s);
}
function cpRow(btn){
  const t=btn.dataset.cp||'';
  if(navigator.clipboard)navigator.clipboard.writeText(t).catch(function(){});
  else{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();}
  btn.textContent='✓';btn.style.background='#2f855a';btn.style.color='#fff';
  setTimeout(function(){btn.textContent='⧉';btn.style.background='';btn.style.color='';},900);
}
const mkCp=t=>'<button class="btn pn" style="padding:1px 5px;font-size:11px;margin-left:6px;flex-shrink:0" data-cp="'+esc(t)+'" onclick="event.stopPropagation();cpRow(this)" title="Скопировать">⧉</button>';
function mkActPair(cpTxt,stmQ,cat){
  const sq=typeof cleanStm==='function'?cleanStm(stmQ):stmQ;
  const nk=typeof normStmK==='function'?normStmK(sq):sq;
  const cached=typeof REV_M!=='undefined'&&(REV_M.get(sq)||REV_M.get(nk));
  const noStm=cached&&cached.ok===false;
  const st=noStm?'background:#4a1c24;color:#feb2b2;border:1px solid #9b2c2c':'background:#1b2838;color:#66c0f4;border:1px solid #2a475e';
  const ttl=noStm?'Не найдено в Steam (нажмите для ручного поиска)':'Открыть в Steam';
  return '<div class="acts" onclick="event.stopPropagation()">'+mkCp(cpTxt)+'<button class="btn" style="padding:1px 6px;font-size:10.5px;'+st+'" data-sq="'+esc(sq)+'" data-cat="'+esc(cat||'')+'" onclick="event.stopPropagation();openStmPop(this.dataset.sq,this.dataset.cat)" title="'+ttl+'">Steam</button></div>';
}
function clsInfoPop(){
  const o=document.getElementById('info_pop_ov');
  if(o)o.remove();
}
function openInfoPop(iu){
  let ov=document.getElementById('info_pop_ov');
  if(!ov){
    ov=document.createElement('div');
    ov.id='info_pop_ov';
    ov.style.cssText='position:fixed;inset:0;background:rgba(0,0,0,.72);z-index:9999;display:flex;align-items:center;justify-content:center;padding:18px';
    ov.onclick=function(e){if(e.target===ov)clsInfoPop();};
    ov.innerHTML='<div style="width:min(1180px,96vw);height:90vh;background:#0d1117;border:1px solid #30363d;border-radius:10px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 16px 48px rgba(0,0,0,.6)"><div style="display:flex;align-items:center;justify-content:space-between;padding:8px 12px;background:#161b22;border-bottom:1px solid #30363d"><span style="font-weight:600;color:#e6edf3;font-size:13px">Карточка раздачи (Info)</span><div style="display:flex;gap:6px"><a id="info_pop_ext" class="btn bb" target="_blank" style="padding:3px 9px;font-size:11.5px">↗ В новой вкладке</a><button class="btn pn" onclick="clsInfoPop()">✕ Закрыть</button></div></div><iframe id="info_pop_fr" style="flex:1;width:100%;border:0;background:#0d1117"></iframe></div>';
    document.body.appendChild(ov);
  }
  const fr=document.getElementById('info_pop_fr'),ext=document.getElementById('info_pop_ext');
  if(fr)fr.src=iu;
  if(ext)ext.href=iu;
}
function mkInfoLinks(it){
  const sl=String.fromCharCode(47);
  const iu=sl+'slide?hash='+encodeURIComponent(it.hash||'')+'&forum='+encodeURIComponent(it.db_forum||it.folder_cat||'')+'&title='+encodeURIComponent(it.db_title||it.full_title);
  const c=it.hash?(it.info_ready?'bg':'bb'):'bstub';
  const tip=it.hash?(it.info_ready?'Зелёный: БД + описание Info загружены':'Синий: есть в БД (Magnet), но Info раздела ещё не загружен'):'Нейтральный: только живой форум (нет в XML-базе)';
  const tid=String(it.topic_id||it.id||'').replace(/\D+/g,'');
  const tu=tid?('https:'+sl+sl+'rutracker'+'.'+'org'+sl+'forum'+sl+'viewtopic.php?t='+tid):'';
  const lnk=tu?('<a class="btn pn" style="padding:1px 5px;font-size:10.5px" href="'+tu+'" target="_blank" onclick="event.stopPropagation()" title="Открыть тему на форуме RuTracker">🔗</a>'):'';
  return '<button class="btn '+c+'" style="padding:1px 6px;font-size:10.5px" data-iu="'+esc(iu)+'" onclick="event.stopPropagation();openInfoPop(this.dataset.iu)" title="'+tip+'">Info</button>'+lnk;
}
function mkBtns(it){
  if(it.hash)return '<div class="acts" onclick="event.stopPropagation()"><a class="btn bm" href="magnet:?xt=urn:btih:'+it.hash+'&tr=http://retracker.local">Magnet</a></div>';
  return '<div class="acts" onclick="event.stopPropagation()"><span class="btn bstub">Нет Magnet</span></div>';
}
function sw(n){
  [1,2,3,4,5].forEach(function(i){
    const v=document.getElementById('v'+i),t=document.getElementById('t'+i);
    if(v)v.style.display=n===i?'block':'none';
    if(t)t.className='tab'+(n===i?' act':'');
  });
  if(n===2){
    if(typeof pollXml==='function')pollXml();
    if(!curCats.length&&typeof loadCats==='function')loadCats();
  }
  if(n===3)render3(false);
}
// === END BLOCK: helpers ===

// === BLOCK: col_res ===
function initColResize(){
  const isFixed=h=>{const t=(h.textContent||'').trim();return /^(Размер|Сиды|Скачано|Действия)/.test(t);};
  const minW=h=>{const t=(h.textContent||'').trim();if(t.startsWith('Игра'))return 180;if(t.startsWith('Раздел')||t.startsWith('Метки')||t.startsWith('Статус'))return 120;return 60;};
  document.querySelectorAll('table').forEach((tbl,ti)=>{
    const ths=[...tbl.querySelectorAll('thead th')],sk='rt_cols_v7_'+ti;
    try{localStorage.removeItem('rt_cols_v6_'+ti);}catch(e){}
    if(ti===0&&ths.length>=3){
      ths[0].style.width='auto';
      ths[1].style.width='20%';
      ths[2].style.width='16%';
    }
    try{const sv=JSON.parse(localStorage.getItem(sk)||'null');if(sv&&sv.length===ths.length)ths.forEach((h,i)=>{if(sv[i]&&!isFixed(h))h.style.width=sv[i];});}catch(e){}
    ths.forEach((th,idx)=>{
      const nxt=ths[idx+1];
      if(!nxt||isFixed(th)||isFixed(nxt)||th.querySelector('.col-res'))return;
      const g=document.createElement('span');g.className='col-res';g.title='Тяните границу (двойной клик — сброс)';
      g.ondblclick=e=>{e.stopPropagation();localStorage.removeItem(sk);location.reload();};
      g.onmousedown=e=>{
        e.preventDefault();e.stopPropagation();g.classList.add('act');
        const tw=tbl.getBoundingClientRect().width;
        ths.forEach(h=>{if(!isFixed(h))h.style.width=(h.getBoundingClientRect().width/tw*100).toFixed(3)+'%';});
        const sx=e.clientX,m1=minW(th),m2=minW(nxt);
        const w1=th.getBoundingClientRect().width,w2=nxt.getBoundingClientRect().width,sum=w1+w2;
        const gd=document.createElement('div');gd.className='col-guide';gd.style.left=sx+'px';document.body.appendChild(gd);
        const mv=ev=>{
          const dx=Math.max(m1-w1,Math.min(w2-m2,ev.clientX-sx));
          gd.style.left=(sx+dx)+'px';
          th.style.width=((w1+dx)/tw*100).toFixed(3)+'%';
          nxt.style.width=((sum-w1-dx)/tw*100).toFixed(3)+'%';
        };
        const up=()=>{gd.remove();g.classList.remove('act');document.removeEventListener('mousemove',mv);document.removeEventListener('mouseup',up);try{localStorage.setItem(sk,JSON.stringify(ths.map(h=>h.style.width)));}catch(e){}};
        document.addEventListener('mousemove',mv);document.addEventListener('mouseup',up);
      };
      th.appendChild(g);
    });
  });
}
// === END BLOCK: col_res ===

// === BLOCK: branches ===
let WIN_START=0,TOTAL_GRP=0,LOCK=false,SEL_CAT='',C_PATH=[];
const W_SIZE=500,W_STEP=250;
function pickCat(v){
  SEL_CAT=v;const b=document.getElementById('cbtn');
  if(b){b.textContent=(v||'Все разделы')+' ▾';b.className='cbtn'+(v?' act':'');}
  document.getElementById('cmenu')?.classList.remove('open');render(true);
}
function togCMenu(e){e.stopPropagation();const m=document.getElementById('cmenu');if(m){m.classList.toggle('open');if(m.classList.contains('open'))renderCMenu();}}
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
    hd.innerHTML='<span>'+esc(curFull)+'</span><span class="csel" id="cmAll">✓ Выбрать «'+esc(C_PATH[d-1])+'»</span>';
    m.appendChild(hd);hd.querySelector('#cmAll').onclick=()=>pickCat(curFull);
  }else{
    hd.innerHTML='<span>Разделы базы</span><span class="csel" id="cmRoot">✓ Все разделы</span>';
    m.appendChild(hd);hd.querySelector('#cmRoot').onclick=()=>pickCat('');
  }
  [...cnt.entries()].sort((a,b)=>b[1]-a[1]).forEach(([name,c])=>{
    const full=[...C_PATH,name].join(' > '),row=document.createElement('div');row.className='crow';
    row.innerHTML=(d?'<span class="cnav" id="bBk">◂</span>':'')+'<div class="cname"><span>'+esc(name)+'</span><span style="color:#8ab4f8">'+c.toLocaleString()+'</span></div>'+(hasSub.has(name)?'<span class="cnav" id="bFw">▸</span>':'');
    row.querySelector('.cname').onclick=()=>pickCat(full);
    if(d)row.querySelector('#bBk').onclick=()=>{C_PATH.pop();renderCMenu();};
    if(hasSub.has(name))row.querySelector('#bFw').onclick=()=>{C_PATH.push(name);renderCMenu();};
    m.appendChild(row);
  });
}
function loadMain(){
  const hm=location.hash.match(/tab=([12345])/);
  if(hm&&+hm[1]!==3)sw(+hm[1]);
  const stEl=document.getElementById('st');
  if(stEl)stEl.textContent='Загрузка базы...';
  const sl=String.fromCharCode(47);
  fetch(['','api','data'].join(sl)).then(r=>r.json()).then(d=>{
    const seen=new Set();
    RAW=(d.items||[]).filter(x=>{const k=x.full_title+'|'+x.size;return seen.has(k)?false:(seen.add(k),true);});
    if(document.getElementById('v3')?.style.display!=='none'&&typeof initTab3==='function')initTab3();
    if(document.getElementById('v4')?.style.display!=='none'&&typeof initTab4==='function')initTab4();
    try{render(true);}catch(err){void 0;}
  }).catch(e=>{
    if(stEl)stEl.textContent='Ошибка: '+e;
    fetch(['','api','js_err'].join(sl),{method:'POST',body:JSON.stringify({msg:'fetch /api/data: '+e})});
  });
}
// === END BLOCK: branches ===

// === BLOCK: render_tbl ===
let LIM1=300;
const APOS_RX=new RegExp("['’`]",'g');
function render(rst){
  if(rst)LIM1=300;
  const qw=(document.getElementById('q')?.value||'').toLowerCase().replace(APOS_RX,'').split(' ').filter(Boolean);
  const filt=RAW.filter(x=>{
    if(SEL_CAT&&x.folder_cat!==SEL_CAT&&!x.folder_cat.startsWith(SEL_CAT+' > '))return false;
    const hay=(x.full_title+' '+x.folder_cat+' '+(x.author||'')).toLowerCase().replace(APOS_RX,'');
    return !qw.length||qw.every(w=>hay.includes(w));
  });
  const sk=document.getElementById('sort')?.value||'seeds',dr=+(document.getElementById('dir')?.value||-1);
  const cmp=(a,b)=>dr*(sk==='name'?(b.title||b.full_title).localeCompare(a.title||a.full_title):(a[sk]-b[sk]));
  const map=new Map();
  filt.forEach(x=>{
    const bs=(x.branches&&x.branches.length)?x.branches:[x.name];
    bs.forEach(b=>{const k=norm(b);if(k){if(!map.has(k))map.set(k,{key:k,title:b,items:[]});map.get(k).items.push(x);}});
  });
  const grps=[...map.values()].map(g=>{
    g.items.sort(cmp);g.seeds=Math.max(...g.items.map(i=>i.seeds));g.leech=Math.max(...g.items.map(i=>i.leeches||0));
    g.downloads=g.items.reduce((s,i)=>s+i.downloads,0);g.min_mb=Math.min(...g.items.map(i=>i.size_mb));
    g.max_mb=Math.max(...g.items.map(i=>i.size_mb));g.folders=[...new Set(g.items.map(i=>i.folder_cat))].join(', ');return g;
  }).sort(cmp);
  renderTbl(grps,filt.length);
}
function renderTbl(grps,tot){
  const tb=document.getElementById('tb');tb.innerHTML='';
  const shown=grps.slice(0,LIM1);
  const stEl=document.getElementById('st');if(stEl)stEl.textContent='Веток: '+grps.length+' (раздач: '+tot+')';
  shown.forEach(g=>{
    const tr=document.createElement('tr');tr.className='grp';
    const multi=g.items.length>1,it0=g.items[0];
    const szTxt=multi&&g.min_mb!==g.max_mb?fmtMb(g.min_mb)+' — '+fmtMb(g.max_mb):it0.size;
    const tgs=[...new Set(g.items.flatMap(i=>getTags(i.full_title)))].map(t=>'<span class="tag">'+esc(t)+'</span>').join('');
    const pk=it0.is_pack?'<span class="pack">СБОРНИК</span>':'';
    const tMain=multi?'<div><span class="ico">▸</span><b>'+esc(g.title)+'</b><span class="badge">'+g.items.length+' вар.</span>'+tgs+'</div>':'<div><b>'+esc(g.title)+'</b>'+tgs+'<div style="font-size:11.5px;color:#94a3b8">'+pk+moveJunkEnd(it0.full_title)+'</div></div>';
    const tCell='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px">'+tMain+mkActPair(multi?g.title:it0.full_title,g.title,g.folders)+'</div>';
    tr.innerHTML='<td>'+tCell+'</td><td class="fldr" title="'+esc(g.folders)+'">'+esc(g.folders)+'</td><td class="num">'+szTxt+'</td><td class="num s">'+g.seeds+'</td><td class="num">'+(g.leech||0)+'</td><td class="num dl">'+g.downloads.toLocaleString()+'</td><td>'+(multi?'':mkBtns(it0))+'</td>';
    tb.appendChild(tr);
    if(multi){
      let open=false,subs=null;
      tr.onclick=()=>{
        open=!open;tr.style.background=open?'#1c2430':'';tr.firstChild.style.boxShadow=open?'inset 3px 0 0 #3182ce':'';
        const ic=tr.querySelector('.ico');if(ic)ic.textContent=open?'▾':'▸';
        if(open&&!subs){
          subs=g.items.map(it=>{
            const sr=document.createElement('tr');sr.className='sub open';sr.style.background='#12161d';
            const ipk=it.is_pack?'<span class="pack">СБОРНИК</span>':'';
            const subTit='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px"><div>'+ipk+moveJunkEnd(it.full_title)+'</div>'+mkCp(it.full_title)+'</div>';
            sr.innerHTML='<td style="padding-left:24px">'+subTit+'</td><td class="fldr" title="'+esc(it.folder_cat)+'">'+esc(it.folder_cat)+'</td><td class="num">'+it.size+'</td><td class="num s">'+it.seeds+'</td><td class="num">'+(it.leeches??0)+'</td><td class="num dl">'+it.downloads.toLocaleString()+'</td><td>'+mkBtns(it)+'</td>';
            return sr;
          });
          subs.slice().reverse().forEach(sr=>tr.after(sr));
        }else if(subs){subs.forEach(sr=>{sr.classList.toggle('open',open);sr.style.display=open?'table-row':'none';});}
      };
    }else{tr.firstChild.style.boxShadow='inset 3px 0 0 #2d3748';}
  });
  if(grps.length>shown.length){
    const mr=document.createElement('tr');
    mr.innerHTML='<td colspan="7" style="text-align:center;padding:8px;background:#181c22;color:#8ab4f8;cursor:pointer">↓ Показать ещё +300 (осталось '+(grps.length-shown.length)+')</td>';
    mr.onclick=()=>{LIM1+=300;renderTbl(grps,tot);};
    tb.appendChild(mr);
  }
}
// === END BLOCK: render_tbl ===

// === BLOCK: xml_api ===
let xmlT0=0,xmlPollT=null;
async function fetchJsonProg(url,onProg){
  const t0=Date.now(),r=await fetch(url);
  if(!r.body)return await r.json();
  const rd=r.body.getReader(),dec=new TextDecoder();
  let txt='',got=0;
  while(true){
    const ch=await rd.read();
    if(ch.done)break;
    got+=ch.value.length;
    txt+=dec.decode(ch.value,{stream:true});
    if(onProg)onProg(got,((Date.now()-t0)/1000).toFixed(1));
  }
  txt+=dec.decode();
  return JSON.parse(txt);
}
function updSelCnt(){let t=0;sel.forEach(v=>{if(v.cnt)t+=v.cnt;});document.getElementById('sc').textContent=sel.size?(sel.size+' разд. / '+t.toLocaleString()+' шт.'):'0';}
async function pollXml(){
  if(xmlPollT){clearTimeout(xmlPollT);xmlPollT=null;}
  try{
    const d=await(await fetch('/api/xml_st')).json();
    const dbP=d.has_db?('<span class="pill pn" style="color:#90cdf4">SQLite: '+esc(d.db)+'</span>'):'<span class="pill pn">SQLite: нет</span>';
    const infP=d.ac>0?('<span class="pill pg">Info: '+d.ac+' разд.</span>'):'<span class="pill pn">Info: 0 разд.</span>';
    document.getElementById('xst').innerHTML='<span>Архив: <b>'+esc(d.arc)+'</b></span>'+dbP+infP;
    document.getElementById('xpf').style.width=(d.busy?Math.max(2,d.pct):d.pct)+'%';
    const xm=document.getElementById('xmsg');
    if(d.busy){
      if(!xmlT0)xmlT0=Date.now();
      xm.textContent='['+d.pct+'% | '+((Date.now()-xmlT0)/1000).toFixed(1)+' с] '+d.msg;
      wasBusy=true;
      xmlPollT=setTimeout(pollXml,700);
    }else{
      xmlT0=0;xm.textContent=d.msg;
      if(wasBusy){wasBusy=false;loadCats();loadMain();}
    }
    xm.style.color=d.err?'#fc8181':'';
    document.getElementById('xb1').disabled=d.busy||!d.has_arc;document.getElementById('xb2').disabled=d.busy||!d.has_arc;
  }catch(e){
    const xm=document.getElementById('xmsg');if(xm)xm.textContent='Ошибка статуса XML: '+e;
  }
}
async function runXml(mode,onlySel){
  const t=onlySel?[...sel.values()].map(v=>v.path||v):[];
  if(onlySel&&!t.length)return alert('Отметьте нужные разделы!');
  xmlT0=Date.now();
  await fetch('/api/xml_run',{method:'POST',body:JSON.stringify({mode,targets:t})});
  pollXml();
}
async function rstXml(){if(confirm('Остановить и очистить .db + Info?')){await fetch('/api/xml_reset',{method:'POST'});pollXml();loadCats();loadMain();}}
function togCat(k,f,cnt){sel.has(k)?sel.delete(k):sel.set(k,{path:f,cnt:cnt||0});updSelCnt();renderCats(true);}
function selAllCats(){curCats.forEach(it=>{const f=[...spath,it.name];sel.set(JSON.stringify(f),{path:f,cnt:it.count});});updSelCnt();renderCats(true);}
function renderCats(hasDb,stTxt){
  document.getElementById('bk').style.display=spath.length?'inline-block':'none';
  const leg='<span style="color:#4a5568">|</span><span style="font-size:11px;color:#68d391">● БД+Info</span><span style="font-size:11px;color:#63b3ed">● Частично</span><span style="font-size:11px;color:#a0aec0">● Только БД</span>'+(stTxt?('<span class="pill pn" style="font-size:11px">'+stTxt+'</span>'):'');
  document.getElementById('crumb').innerHTML='<b>'+(spath.length?esc(spath.join(' > ')):'Разделы в SQLite')+'</b>'+leg;
  const b=document.getElementById('cats');b.innerHTML=hasDb?'':'<div class="fldr">Нажмите «1. Обновить БД поиска (быстро)».</div>';
  curCats.forEach(it=>{
    const f=[...spath,it.name],k=JSON.stringify(f),e=document.createElement('div');
    e.className='cat'+(it.st==='full'?' ok':(it.st==='part'?' part':''))+(sel.has(k)?' sel':'');
    e.innerHTML='<input type="checkbox" '+(sel.has(k)?'checked':'')+'><div class="cl"><span>'+(it.st==='full'?'✓':(it.st==='part'?'◐':'+'))+' '+esc(it.name)+'</span><span>'+it.count.toLocaleString()+'</span></div>';
    e.querySelector('input').onchange=()=>togCat(k,f,it.count);
    e.querySelector('.cl').onclick=()=>{spath.push(it.name);loadCats();};
    b.appendChild(e);
  });
}
async function loadCats(){
  const box=document.getElementById('cats');
  try{
    const d=await fetchJsonProg('/api/cats?path='+encodeURIComponent(JSON.stringify(spath)),(b,sec)=>{
      const kb=(b/1024).toFixed(1),pct=b>0?90:Math.min(85,Math.round(sec*18));
      box.innerHTML='<div style="grid-column:1/-1;padding:8px"><div class="fldr" style="margin-bottom:6px">⏳ Загрузка SQLite: <b>'+kb+' КБ</b> • <b>'+sec+' с</b>...</div><div class="pbar"><div class="pf" style="width:'+pct+'%"></div></div></div>';
    });
    curCats=d.items||[];renderCats(d.has_db,(JSON.stringify(d).length/1024).toFixed(1)+' КБ');
  }catch(e){
    if(box)box.innerHTML='<div class="fldr" style="color:#fc8181">Ошибка загрузки SQLite: '+esc(e)+'</div>';
  }
}
async function doSearch(){
  const q=document.getElementById('sq').value.trim();if(!q)return;
  const st=document.getElementById('sst');
  const d=await fetchJsonProg('/api/search?q='+encodeURIComponent(q)+'&path='+encodeURIComponent(JSON.stringify(spath)),(b,sec)=>{st.textContent='Поиск: '+(b/1024).toFixed(1)+' КБ • '+sec+' с...';});
  st.textContent='Найдено: '+d.rows.length+' ('+(JSON.stringify(d).length/1024).toFixed(1)+' КБ за '+d.ms+' мс)';
  const b=document.getElementById('sres');b.innerHTML='';
  d.rows.forEach(x=>{
    const div=document.createElement('div');div.className='sitem';
    const iu='/slide?hash='+encodeURIComponent(x.hash)+'&forum='+encodeURIComponent(x.forum)+'&title='+encodeURIComponent(x.title),c=x.info_ready?'bg':'bb';
    div.innerHTML='<div><b>'+esc(x.title)+'</b><div class="fldr">'+esc(x.size)+' - '+esc(x.forum)+'</div></div><div class="acts"><button class="btn '+c+'" data-iu="'+esc(iu)+'" onclick="openInfoPop(this.dataset.iu)">Info</button><a class="btn bm" href="magnet:?xt=urn:btih:'+x.hash+'&tr=http://retracker.local">Magnet</a></div>';
    b.appendChild(div);
  });
}
setTimeout(pollXml,300);
// === END BLOCK: xml_api ===
"""

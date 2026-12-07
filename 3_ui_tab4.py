# BUILD: v5.5-cats-root-snapshot-tabs45 | DATE: 2026-12-07 22:52
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab4_3_v55_adds_instant_root_cats_snapshot_for_tabs45_u8) — Preloads and caches root SQLite categories snapshot so tabs 4 and 5 render immediately

HTML = (
# === BLOCK: html ===
r"""
<div id="v4" style="display:none">
  <div class="panel" style="margin-bottom:12px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #2a2e35">
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
        <button id="sbk" class="btn bb" style="display:none" onclick="stepSearchTree(-1)">◂ Назад</button>
        <div id="scrumb" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-size:13px">Разделы в SQLite</div>
      </div>
      <span id="stree_st" class="pill pn" style="font-size:11.5px">Загрузка...</span>
    </div>
    <div id="scats" class="cats"></div>
  </div>
  <div class="panel">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px">
      <b style="font-size:13.5px;color:#e6edf3">Поиск по базе SQLite</b>
      <span id="sscope" class="pill pn" style="font-size:11.5px">Область: вся база SQLite</span>
    </div>
    <div class="bar" style="margin-bottom:8px">
      <input id="sq" placeholder="Введите название для поиска в выбранном разделе или по всей базе..." onkeydown="if(event.key==='Enter')runTab4Search()">
      <button class="btn bb" onclick="runTab4Search()">Найти</button>
      <span id="sst" class="stat"></span>
    </div>
    <div id="sres"></div>
  </div>
</div>
"""
# === END BLOCK: html ===
)

JS = r"""
// === BLOCK: main ===
let sTreePath=[];

function _getCatsSnap(){
  try{
    const raw=localStorage.getItem('rt_cats_root_snap');
    return raw?JSON.parse(raw):null;
  }catch(e){return null;}
}

function _saveCatsSnap(d){
  try{
    if(d&&d.has_db&&Array.isArray(d.items)&&d.items.length)localStorage.setItem('rt_cats_root_snap',JSON.stringify(d));
    else if(d&&!d.has_db)localStorage.removeItem('rt_cats_root_snap');
  }catch(e){void 0;}
}

function stepSearchTree(idx){
  if(idx<0)sTreePath.pop();
  else sTreePath=sTreePath.slice(0,idx);
  loadSearchTree();
}

function renderSearchTreeCrumbs(){
  const bk=document.getElementById('sbk'),cr=document.getElementById('scrumb'),sc=document.getElementById('sscope');
  if(bk)bk.style.display=sTreePath.length?'inline-block':'none';
  if(sc)sc.textContent=sTreePath.length?('Раздел: '+sTreePath.join(' > ')):'Область: вся база SQLite';
  if(!cr)return;
  if(!sTreePath.length){cr.innerHTML='<b>Базовые разделы SQLite</b>';return;}
  let h='<span style="cursor:pointer;color:#63b3ed" onclick="stepSearchTree(0)">Все разделы</span>';
  sTreePath.forEach(function(seg,i){
    const last=(i===sTreePath.length-1);
    h+=' <span style="color:#4a5568">›</span> ';
    h+=last?('<b>'+esc(seg)+'</b>'):('<span style="cursor:pointer;color:#63b3ed" onclick="stepSearchTree('+(i+1)+')">'+esc(seg)+'</span>');
  });
  cr.innerHTML=h;
}

function renderSearchTree(items,hasDb){
  renderSearchTreeCrumbs();
  const box=document.getElementById('scats');
  if(!box)return;
  box.innerHTML='';
  if(!hasDb){box.innerHTML='<div class="fldr">База SQLite не собрана.</div>';return;}
  if(!items.length){box.innerHTML='<div class="fldr">Конечный раздел (подразделов больше нет).</div>';return;}
  items.forEach(function(it){
    const e=document.createElement('div');
    e.className='cat';
    e.innerHTML='<div class="cl"><span>'+esc(it.name)+'</span><span>'+it.count.toLocaleString()+'</span></div>';
    e.onclick=function(){sTreePath.push(it.name);loadSearchTree();};
    box.appendChild(e);
  });
}

async function loadSearchTree(){
  const box=document.getElementById('scats'),st=document.getElementById('stree_st');
  if(!box)return;
  if(!sTreePath.length){
    const snap=_getCatsSnap();
    if(snap&&snap.items){
      renderSearchTree(snap.items,snap.has_db);
      if(st)st.textContent='Разделов: '+snap.items.length+' • слепок';
    }
  }
  try{
    const d=await fetchJsonProg('/api/cats?path='+encodeURIComponent(JSON.stringify(sTreePath)),function(b,sec){
      if(st&&box.children.length===0)st.textContent='Загрузка: '+(b/1024).toFixed(1)+' КБ • '+sec+' с';
    });
    const items=d.items||[];
    if(!sTreePath.length)_saveCatsSnap(d);
    if(st)st.textContent='Разделов: '+items.length+' • '+(JSON.stringify(d).length/1024).toFixed(1)+' КБ';
    renderSearchTree(items,d.has_db);
  }catch(e){
    if(st&&box.children.length===0)st.textContent='Ошибка';
    if(box.children.length===0)box.innerHTML='<div class="fldr" style="color:#fc8181">Ошибка загрузки разделов: '+esc(e)+'</div>';
  }
}

function initTab4(){
  loadSearchTree();
}

async function runTab4Search(){
  const inp=document.getElementById('sq'),st=document.getElementById('sst'),box=document.getElementById('sres');
  if(!inp||!box)return;
  const q=inp.value.trim();
  if(!q)return;
  try{
    const url='/api/search?q='+encodeURIComponent(q)+'&path='+encodeURIComponent(JSON.stringify(sTreePath));
    const d=await fetchJsonProg(url,function(b,sec){
      if(st)st.textContent='Поиск: '+(b/1024).toFixed(1)+' КБ • '+sec+' с...';
    });
    const srcTag=d.src?(' ['+d.src+']'):'';
    const vol=d.read_txt||((JSON.stringify(d).length/1024).toFixed(1)+' КБ');
    if(st)st.textContent='Найдено: '+d.rows.length+srcTag+' • прочитано: '+vol+' за '+d.ms+' мс';
    box.innerHTML='';
    d.rows.forEach(function(x){
      const div=document.createElement('div');
      div.className='sitem';
      const iu='/slide?hash='+encodeURIComponent(x.hash)+'&forum='+encodeURIComponent(x.forum)+'&title='+encodeURIComponent(x.title);
      const c=x.info_ready?'bg':'bb';
      div.innerHTML='<div><b>'+esc(x.title)+'</b><div class="fldr">'+esc(x.size)+' - '+esc(x.forum)+'</div></div><div class="acts"><button class="btn '+c+'" data-iu="'+esc(iu)+'" onclick="openInfoPop(this.dataset.iu)">Info</button><a class="btn bm" href="magnet:?xt=urn:btih:'+x.hash+'&tr=http://retracker.local">Magnet</a></div>';
      box.appendChild(div);
    });
  }catch(e){
    if(st)st.textContent='Ошибка поиска';
    box.innerHTML='<div class="fldr" style="color:#fc8181">Ошибка поиска: '+esc(e)+'</div>';
  }
}

function _bootCatsSnap(){
  const snap=_getCatsSnap();
  if(snap&&snap.items){
    renderSearchTree(snap.items,snap.has_db);
    if(typeof renderCats==='function'&&(!curCats||!curCats.length)){curCats=snap.items;renderCats(snap.has_db,'слепок');}
  }
  fetch('/api/cats?path=%5B%5D').then(r=>r.json()).then(function(d){
    _saveCatsSnap(d);
    if(!sTreePath.length)renderSearchTree(d.items||[],d.has_db);
    if(!spath.length&&typeof renderCats==='function'){curCats=d.items||[];renderCats(d.has_db,(JSON.stringify(d).length/1024).toFixed(1)+' КБ');}
  }).catch(function(){void 0;});
}

document.addEventListener('click',function(e){if(e.target&&e.target.id==='t4')loadSearchTree();});
setTimeout(_bootCatsSnap,120);
// === END BLOCK: main ===
"""

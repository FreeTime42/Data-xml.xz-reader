# BUILD: v2.6-split-render-blocks | DATE: 2026-12-05 10:56 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_3_v26_splits_render_into_helpers_tbl_and_render_u8) — Splits render block into helpers_tbl (<2KB) and render (<3.5KB) while preserving 1/N open branch state

HTML = (
# === BLOCK: html ===
r"""
<div id="v3" style="display:none">
  <div class="panel" style="margin-bottom:10px">
    <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px">
      <button id="m3_show" class="btn bb" onclick="setM3('show')">Показано (<span id="c3_show">0</span>)</button>
      <button id="m3_hid" class="btn pn" onclick="setM3('hid')">Скрыто (<span id="c3_hid">0</span>)</button>
      <button id="m3_tag" class="btn pn" onclick="setM3('tag')">Мой список (<span id="c3_tag">0</span>)</button>
      <span style="color:#4a5568">|</span>
      <div id="t3_bar" style="display:flex;gap:5px;align-items:center;flex-wrap:wrap"></div>
      <button class="btn bg" style="margin-left:auto" onclick="addTag3()">+ Тег</button>
    </div>
    <div class="bar" style="margin:0">
      <input id="q3" placeholder="Поиск во вкладке Сортировка..." oninput="render3(true)">
      <select id="s3" onchange="render3(true)">
        <option value="seeds">По сидам</option>
        <option value="downloads">По скачиваниям</option>
        <option value="size_mb">По размеру</option>
        <option value="name">По названию</option>
      </select>
      <span id="st3" class="stat">Загрузка...</span>
    </div>
  </div>
  <div class="wrap">
    <table>
      <thead>
        <tr>
          <th style="width:32%">Игра / Ветка</th>
          <th style="width:17%">Раздел</th>
          <th style="width:15%">Статус</th>
          <th class="num" style="width:9%">Размер</th>
          <th class="num" style="width:5%">Сиды</th>
          <th class="num" style="width:8%">Скачано</th>
          <th style="text-align:right;width:14%">Действия</th>
        </tr>
      </thead>
      <tbody id="tb3"></tbody>
    </table>
  </div>
</div>
"""
# === END BLOCK: html ===
)

JS = r"""
// === BLOCK: tags ===
let MRK={tags:[],hidden:[],item_tags:{}},M3='show',TF3='',POP3=null,DLG3=null,OPEN3=new Set();
const key3=it=>it.full_title+'|'+it.size;
const showTagName3=n=>(n&&n.trim())?esc(n):'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;';
async function initTab3(){if(!MRK.tags.length)MRK=await(await fetch('/api/marks')).json();renderTagBar3();render3(true);}
const saveMarks3=()=>fetch('/api/marks',{method:'POST',body:JSON.stringify(MRK)});
function setM3(m){M3=m;['show','hid','tag'].forEach(x=>document.getElementById('m3_'+x).className='btn '+(x===m?'bb':'pn'));render3(true);}
function renderTagBar3(){
  const b=document.getElementById('t3_bar');b.innerHTML='';
  MRK.tags.forEach(t=>{
    const w=document.createElement('span'),l=document.createElement('span'),e=document.createElement('span');
    w.style.cssText='background:'+t.color+';color:#fff;padding:2px 7px;border-radius:10px;font-size:11px;display:inline-flex;align-items:center;gap:5px;opacity:'+(TF3&&TF3!==t.id?0.45:1)+';border:'+(TF3===t.id?'2px solid #fff':'1px solid transparent');
    l.style.cursor='pointer';l.innerHTML=showTagName3(t.name);l.title='Фильтр по тегу';
    l.onclick=()=>{TF3=TF3===t.id?'':t.id;renderTagBar3();render3(true);};
    e.textContent='✎';e.title='Переименовать или сменить цвет';
    e.style.cssText='cursor:pointer;padding-left:4px;border-left:1px solid rgba(255,255,255,.35)';
    e.onclick=ev=>{ev.stopPropagation();openTagDlg3(t.id);};
    w.append(l,e);b.appendChild(w);
  });
}
function togHide3(k){const i=MRK.hidden.indexOf(k);i>=0?MRK.hidden.splice(i,1):MRK.hidden.push(k);saveMarks3();render3(false);}
function unhideGrp3(raw){const ks=JSON.parse(raw||'[]');MRK.hidden=MRK.hidden.filter(k=>!ks.includes(k));saveMarks3();render3(false);}
function togItemTag3(k,tid){const a=MRK.item_tags[k]||[],i=a.indexOf(tid);i>=0?a.splice(i,1):a.push(tid);a.length?MRK.item_tags[k]=a:delete MRK.item_tags[k];saveMarks3();render3(false);}
function badgesHtml3(tids,kA){
  const act=kA?'data-k="'+kA+'" onclick="openTagPop3(event,this.dataset.k)" title="Нажмите, чтобы изменить или снять тег"':'title="Тег присвоен сборке внутри ветки"';
  return tids.map(id=>MRK.tags.find(t=>t.id===id)).filter(Boolean).map(t=>'<div '+act+' style="background:'+t.color+';color:#fff;font-size:10px;padding:1px 6px;border-radius:3px;margin-bottom:2px;cursor:pointer">'+showTagName3(t.name)+'</div>').join('');
}
function openTagPop3(e,k){
  e.stopPropagation();if(POP3)POP3.remove();
  const d=document.createElement('div');
  d.style.cssText='position:fixed;z-index:999;background:#1c1f24;border:1px solid #4a5568;border-radius:6px;padding:6px;min-width:150px;box-shadow:0 4px 12px #000';
  d.style.left=Math.min(e.clientX,window.innerWidth-170)+'px';d.style.top=Math.min(e.clientY,window.innerHeight-190)+'px';
  MRK.tags.forEach(t=>{
    const on=(MRK.item_tags[k]||[]).includes(t.id),r=document.createElement('div');
    r.style.cssText='padding:4px 6px;font-size:12px;cursor:pointer;display:flex;align-items:center;gap:6px;border-radius:4px';
    r.onmouseover=()=>r.style.background='#2d3748';r.onmouseout=()=>r.style.background='';
    r.innerHTML='<span>'+(on?'✓':'○')+'</span><span style="background:'+t.color+';width:10px;height:10px;border-radius:2px"></span><span>'+showTagName3(t.name)+'</span>';
    r.onclick=ev=>{ev.stopPropagation();togItemTag3(k,t.id);d.remove();POP3=null;};
    d.appendChild(r);
  });
  document.body.appendChild(d);POP3=d;
}
document.addEventListener('click',()=>{if(POP3){POP3.remove();POP3=null;}if(DLG3){DLG3.remove();DLG3=null;}});
// === END BLOCK: tags ===

// === BLOCK: tag_dlg ===
const COLS3=['#2f855a','#2b6cb0','#805ad5','#c05621','#c53030','#2c7a7b','#b7791f','#4a5568'];
function openTagDlg3(tid){
  if(DLG3)DLG3.remove();
  const ex=tid?MRK.tags.find(x=>x.id===tid):null;
  let sc=ex?ex.color:COLS3[MRK.tags.length%COLS3.length];
  const d=document.createElement('div');
  d.style.cssText='position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:1000;background:#1c1f24;border:1px solid #4a5568;border-radius:8px;padding:14px;width:260px;box-shadow:0 8px 24px #000';
  d.onclick=e=>e.stopPropagation();
  d.innerHTML='<b>'+(ex?'Изменить тег':'Новый тег')+'</b><input id="tn3" placeholder="Название (пусто = полоска)" style="width:100%;box-sizing:border-box;margin:8px 0"><div id="tc3" style="display:flex;gap:6px;margin-bottom:10px"></div><div style="display:flex;gap:6px;justify-content:flex-end">'+(ex?'<button id="td3" class="btn bd" style="margin-right:auto">Удалить</button>':'')+'<button id="tc_no" class="btn pn">Отмена</button><button id="tc_ok" class="btn bg">OK</button></div>';
  d.querySelector('#tn3').value=ex?ex.name.trim():'';
  const box=d.querySelector('#tc3'),draw=()=>{box.innerHTML='';COLS3.forEach(c=>{const s=document.createElement('span');s.style.cssText='width:24px;height:24px;border-radius:5px;background:'+c+';cursor:pointer;border:'+(sc===c?'2px solid #fff':'1px solid #2d3748');s.onclick=()=>{sc=c;draw();};box.appendChild(s);});};
  draw();d.querySelector('#tc_no').onclick=()=>{d.remove();DLG3=null;};
  if(ex)d.querySelector('#td3').onclick=()=>{MRK.tags=MRK.tags.filter(x=>x.id!==tid);Object.keys(MRK.item_tags).forEach(k=>{MRK.item_tags[k]=MRK.item_tags[k].filter(x=>x!==tid);if(!MRK.item_tags[k].length)delete MRK.item_tags[k];});if(TF3===tid)TF3='';saveMarks3();renderTagBar3();render3(false);d.remove();DLG3=null;};
  d.querySelector('#tc_ok').onclick=()=>{const r=d.querySelector('#tn3').value.trim(),nm=r?r.slice(0,24):'     ';if(ex){ex.name=nm;ex.color=sc;}else MRK.tags.push({id:'t'+Date.now(),name:nm,color:sc});saveMarks3();renderTagBar3();render3(false);d.remove();DLG3=null;};
  document.body.appendChild(d);DLG3=d;d.querySelector('#tn3').focus();
}
const addTag3=()=>openTagDlg3(null);
// === END BLOCK: tag_dlg ===

// === BLOCK: helpers_tbl ===
function stCell3(tids,rawK,multi,st,allKs){
  let act='';
  if(!multi){
    const isH=MRK.hidden.includes(rawK);
    act='<button class="btn '+(isH?'bg':'bd')+'" style="padding:2px 7px;font-size:11px" data-k="'+esc(rawK)+'" onclick="'+(st?'event.stopPropagation();':'')+'togHide3(this.dataset.k)">'+(isH?'Вернуть':'Скрыть')+'</button>';
  }else if(M3==='hid'||((allKs||[]).length&&allKs.every(x=>MRK.hidden.includes(x)))){
    act='<button class="btn bg" style="padding:2px 7px;font-size:11px" data-ks="'+esc(JSON.stringify(allKs||[]))+'" onclick="event.stopPropagation();unhideGrp3(this.dataset.ks)">Вернуть все</button>';
  }
  let pls=multi?'':'<span style="color:#63b3ed;cursor:pointer;font-weight:700;font-size:14px" data-k="'+esc(rawK)+'" onclick="openTagPop3(event,this.dataset.k)">+</span>';
  return '<div style="display:flex;align-items:flex-start;width:100%"><div style="width:65%;min-width:0;padding-right:6px">'+badgesHtml3(tids,multi?'':esc(rawK))+pls+'</div><div style="width:35%;text-align:right">'+act+'</div></div>';
}
function mkSub3(it){
  const sr=document.createElement('tr'),rk=key3(it),au=it.author?'<div style="color:#b794f4;font-size:11px">Автор: '+esc(it.author)+'</div>':'';
  sr.className='sub open';sr.style.display='table-row';sr.style.background='#12161d';
  sr.innerHTML='<td style="padding-left:22px;box-shadow:inset 3px 0 0 #3182ce;color:#e2e8f0">'+(it.is_pack?'<span class="pack">СБОРНИК</span>':'')+moveJunkEnd(it.full_title)+'</td><td class="fldr">'+esc(it.folder_cat)+au+'</td><td>'+stCell3(MRK.item_tags[rk]||[],rk,false,false)+'</td><td class="num">'+it.size+'</td><td class="num s">'+it.seeds+'</td><td class="num dl">'+it.downloads.toLocaleString()+'</td><td>'+mkBtns(it)+'</td>';
  return sr;
}
function setGrpStyle3(tr,open){
  tr.style.background=open?'#1c2430':'';tr.firstChild.style.boxShadow=open?'inset 3px 0 0 #3182ce':'';
  const ic=tr.querySelector('.ico');if(ic)ic.textContent=open?'▾':'▸';
}
// === END BLOCK: helpers_tbl ===

// === BLOCK: render ===
let LIM3=300,ORD3=new Map();
function render3(rst){
  if(rst){LIM3=300;ORD3.clear();}
  const sy=rst?0:window.scrollY,hSet=new Set(MRK.hidden),qw=document.getElementById('q3').value.toLowerCase().split(' ').filter(Boolean);
  let cShow=0,cHid=0,cTag=0;const totMap=new Map();
  RAW.forEach(function(x){
    ((x.branches&&x.branches.length)?x.branches:[x.name]).forEach(function(b){
      const k=norm(b);if(k)totMap.set(k,(totMap.get(k)||0)+1);
    });
  });
  const filt=RAW.filter(function(x){
    const k=key3(x),isH=hSet.has(k),hasT=(MRK.item_tags[k]||[]).length>0;
    if(isH)cHid++;else cShow++;if(hasT)cTag++;
    if((M3==='show'&&isH)||(M3==='hid'&&!isH)||(M3==='tag'&&!hasT)||(TF3&&!(MRK.item_tags[k]||[]).includes(TF3)))return false;
    return !qw.length||qw.every(function(w){return (x.full_title+' '+x.folder_cat+' '+(x.author||'')).toLowerCase().includes(w);});
  });
  document.getElementById('c3_show').textContent=cShow;document.getElementById('c3_hid').textContent=cHid;document.getElementById('c3_tag').textContent=cTag;
  const sk=document.getElementById('s3').value,cmp=function(a,b){return sk==='name'?(a.title||a.full_title).localeCompare(b.title||b.full_title):(b[sk]-a[sk]);};
  const map=new Map();
  filt.forEach(function(x){
    ((x.branches&&x.branches.length)?x.branches:[x.name]).forEach(function(b){
      const k=norm(b);if(k){if(!map.has(k))map.set(k,{key:k,title:b,items:[]});map.get(k).items.push(x);}
    });
  });
  const grps=[...map.values()].map(function(g){
    g.items.sort(cmp);g.seeds=Math.max(...g.items.map(function(i){return i.seeds;}));g.downloads=g.items.reduce(function(s,i){return s+i.downloads;},0);
    g.size_mb=Math.max(...g.items.map(function(i){return i.size_mb;}));g.folders=[...new Set(g.items.map(function(i){return i.folder_cat;}))].join(', ');return g;
  });
  if(!ORD3.size){grps.sort(cmp);grps.forEach(function(g,idx){ORD3.set(g.key,idx);});}
  else{grps.sort(function(a,b){return (ORD3.has(a.key)?ORD3.get(a.key):999999)-(ORD3.has(b.key)?ORD3.get(b.key):999999);});}
  document.getElementById('st3').textContent='Веток: '+grps.length+' (сборок: '+filt.length+')';
  const tb=document.getElementById('tb3');tb.innerHTML='';
  const shown=grps.slice(0,LIM3);
  shown.forEach(function(g){
    const tr=document.createElement('tr');tr.className='grp';
    const tot=totMap.get(g.key)||g.items.length,ok=M3+':'+g.key,multi=tot>1||OPEN3.has(ok),isOpen=multi&&OPEN3.has(ok);
    const inh=[...new Set(g.items.flatMap(function(i){return MRK.item_tags[key3(i)]||[];}))],it0=g.items[0],rk0=key3(it0);
    const bdg=g.items.length<tot?(g.items.length+' / '+tot+' вар.'):(g.items.length+' вар.');
    const au0=!multi&&it0.author?'<div style="color:#b794f4;font-size:11px">Автор: '+esc(it0.author)+'</div>':'';
    const tCell=multi?'<span class="ico">'+(isOpen?'▾':'▸')+'</span><b style="color:#fff">'+esc(g.title)+'</b><span class="badge">'+bdg+'</span>':'<b style="color:#e2e8f0">'+esc(g.title)+'</b><div style="font-size:11.5px;color:#94a3b8">'+(it0.is_pack?'<span class="pack">СБОРНИК</span>':'')+moveJunkEnd(it0.full_title)+'</div>';
    tr.innerHTML='<td>'+tCell+'</td><td class="fldr">'+esc(g.folders)+au0+'</td><td>'+stCell3(inh,rk0,multi,true,g.items.map(key3))+'</td><td class="num">'+it0.size+'</td><td class="num s">'+g.seeds+'</td><td class="num dl">'+g.downloads.toLocaleString()+'</td><td>'+(multi?'':mkBtns(it0))+'</td>';
    if(multi)setGrpStyle3(tr,isOpen);else tr.firstChild.style.boxShadow='inset 3px 0 0 #2d3748';
    tb.appendChild(tr);
    let subs=isOpen?g.items.map(mkSub3):null;
    if(subs)subs.forEach(function(sr){tb.appendChild(sr);});
    tr.onclick=function(){
      if(!multi)return;
      if(OPEN3.has(ok)){OPEN3.delete(ok);setGrpStyle3(tr,false);if(subs)subs.forEach(function(s){s.classList.remove('open');s.style.display='none';});}
      else{OPEN3.add(ok);setGrpStyle3(tr,true);if(!subs){subs=g.items.map(mkSub3);subs.slice().reverse().forEach(function(sr){tr.after(sr);});}else subs.forEach(function(s){s.classList.add('open');s.style.display='table-row';});}
    };
  });
  if(grps.length>shown.length){
    const mr=document.createElement('tr');
    mr.innerHTML='<td colspan="7" style="text-align:center;padding:8px;background:#181c22;color:#8ab4f8;cursor:pointer">↓ Показать ещё +300 (осталось '+(grps.length-shown.length)+')</td>';
    mr.onclick=function(){LIM3+=300;render3(false);};
    tb.appendChild(mr);
  }
  window.scrollTo(0,sy);
}
// === END BLOCK: render ===
"""

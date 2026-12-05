# BUILD: v2.7-split-save-and-tag-dialogs | DATE: 2026-12-05 14:45 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_3_v27_separates_save_dlg_from_tag_dlg_u8) — Splits tag_dlg (<2KB) and save_dlg (<2.3KB) into independent blocks

HTML = (
# === BLOCK: html ===
r"""
<div id="v3" style="display:none">
  <div class="panel" style="margin-bottom:10px">
    <div style="display:flex;gap:8px;align-items:center;justify-content:space-between;margin-bottom:8px">
      <div style="display:flex;gap:8px;align-items:center;min-width:0;flex-wrap:wrap">
        <div style="display:flex;gap:5px;align-items:center;flex-shrink:0">
          <button id="m3_show" class="btn bb" onclick="setM3('show')">Показано (<span id="c3_show">0</span>)</button>
          <button id="m3_hid" class="btn pn" onclick="setM3('hid')">Скрыто (<span id="c3_hid">0</span>)</button>
          <button id="m3_tag" class="btn pn" onclick="setM3('tag')">Мой список (<span id="c3_tag">0</span>)</button>
        </div>
        <span style="color:#4a5568">|</span>
        <div id="t3_bar" style="display:grid;grid-template-columns:repeat(3,minmax(82px,118px));gap:4px;align-items:center"></div>
      </div>
      <div style="display:flex;gap:6px;align-items:center;flex-shrink:0;white-space:nowrap">
        <div id="stm_tag3" onclick="togStmOnly3()" title="Показать только игры, найденные в Steam" style="background:#1b2838;color:#66c0f4;padding:3px 9px;border-radius:6px;font-size:11.5px;font-weight:700;cursor:pointer;border:1px solid #2a475e;opacity:.78;user-select:none">Steam</div>
        <button class="btn bb" onclick="event.stopPropagation();openSaveDlg3()">Сохранить</button>
        <button class="btn bd" onclick="event.stopPropagation();openLoadDlg3()">Загрузить</button>
        <button id="b_add_t3" class="btn bg" onclick="event.stopPropagation();addTag3(this)">+ Тег</button>
      </div>
    </div>
    <div class="bar" style="margin:0">
      <input id="q3" placeholder="Поиск во вкладке Сортировка..." oninput="render3(true)">
      <select id="s3" onchange="render3(true)">
        <option value="seeds">По сидам</option>
        <option value="downloads">По скачиваниям</option>
        <option value="stm_pct">По оценке Steam (%)</option>
        <option value="stm_cnt">По отзывам Steam</option>
        <option value="size_mb">По размеру</option>
        <option value="name">По названию</option>
      </select>
      <button id="sum_btn3" class="btn" onclick="togSumAll3()" title="Считать общее Σ: нажать, чтобы складывать Сиды и Размер по всем раздачам ветки" style="width:30px;height:30px;padding:0;display:inline-flex;align-items:center;justify-content:center;font-size:15px;font-weight:700;background:#181c22;color:#8b95a5;border:1px solid #303744">Σ</button>
      <span id="st3" class="stat">Загрузка...</span>
    </div>
  </div>
  <div class="wrap">
    <table>
      <thead>
        <tr>
          <th style="width:39%">Игра / Ветка</th>
          <th style="width:16%">Раздел</th>
          <th style="width:14%">Статус</th>
          <th class="num" style="width:7%">Размер</th>
          <th class="num" style="width:6%">Сиды</th>
          <th class="num" style="width:7%">Скачано</th>
          <th style="text-align:right;width:11%">Действия</th>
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
let MRK={tags:[],hidden:[],item_tags:{}},M3='show',TF3='',STM_ONLY3=false,SUM_ALL3=false,POP3=null,DLG3=null,OPEN3=new Set();
const MAX_TAGS3=6,key3=it=>it.full_title+'|'+it.size,sl3=()=>String.fromCharCode(47);
const fmtTag3=(n,l)=>{const s=(n||'').trim();return !s?'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;':esc(s.length>l?s.slice(0,l)+'..':s);};
const fmtSz3=m=>m>=1024?(m/1024).toFixed(2)+' GB':Math.round(m)+' MB';
function getStmStat3(t,c){
  if(!isGameCat(c)||typeof REV_M==='undefined')return [-1,-1];
  const sq=cleanStm(t),nk=normStmK(sq),v=REV_M.get(sq)||REV_M.get(nk);
  return (v&&v.ok&&v.all&&v.all.total)?[Number(v.all.pct)||0,Number(v.all.total)||0]:[-1,-1];
}
function paintSumBtn3(){
  const b=document.getElementById('sum_btn3');
  if(b){b.style.background=SUM_ALL3?'#1e3a5f':'#181c22';b.style.color=SUM_ALL3?'#fff':'#8b95a5';b.style.borderColor=SUM_ALL3?'#4299e1':'#303744';b.style.boxShadow=SUM_ALL3?'0 0 8px rgba(66,153,225,.55)':'none';}
}
function togSumAll3(){
  SUM_ALL3=!SUM_ALL3;
  try{localStorage.setItem('rt_sum3',SUM_ALL3?'1':'0');}catch(e){}
  paintSumBtn3();render3(true);
}
function togStmOnly3(){
  STM_ONLY3=!STM_ONLY3;const e=document.getElementById('stm_tag3');
  if(e){e.style.border=STM_ONLY3?'2px solid #fff':'1px solid #2a475e';e.style.opacity=STM_ONLY3?'1':'0.78';e.style.color=STM_ONLY3?'#fff':'#66c0f4';}
  render3(true);
}
async function initTab3(){
  const sel=document.getElementById('s3');
  if(sel){
    try{const sv=localStorage.getItem('rt_sort3');if(sv&&[...sel.options].some(o=>o.value===sv))sel.value=sv;}catch(e){}
    if(!sel.dataset.mem){sel.dataset.mem='1';sel.addEventListener('change',()=>{try{localStorage.setItem('rt_sort3',sel.value);}catch(e){}});}
  }
  try{SUM_ALL3=localStorage.getItem('rt_sum3')==='1';}catch(e){}
  paintSumBtn3();
  if(!MRK.tags.length)MRK=await(await fetch(['','api','marks'].join(sl3()))).json();
  MRK.tags=MRK.tags.slice(0,MAX_TAGS3);renderTagBar3();render3(true);
}
const saveMarks3=()=>fetch(['','api','marks'].join(sl3()),{method:'POST',body:JSON.stringify(MRK)});
function setM3(m){M3=m;['show','hid','tag'].forEach(x=>document.getElementById('m3_'+x).className='btn '+(x===m?'bb':'pn'));render3(true);}
function renderTagBar3(){
  const b=document.getElementById('t3_bar'),ab=document.getElementById('b_add_t3');
  b.innerHTML='';MRK.tags=MRK.tags.slice(0,MAX_TAGS3);
  if(ab)ab.style.display=MRK.tags.length>=MAX_TAGS3?'none':'inline-block';
  MRK.tags.forEach((t,i)=>{
    const w=document.createElement('div'),l=document.createElement('span'),e=document.createElement('span');
    w.draggable=true;
    w.style.cssText='background:'+t.color+';color:#fff;padding:2px 6px;border-radius:6px;font-size:11px;display:flex;align-items:center;justify-content:space-between;gap:4px;box-sizing:border-box;opacity:'+(TF3&&TF3!==t.id?0.45:1)+';border:'+(TF3===t.id?'2px solid #fff':'1px solid rgba(255,255,255,.15)');
    w.ondragstart=ev=>{ev.dataTransfer.setData('text/plain',i);w.style.opacity='0.4';};
    w.ondragend=()=>{w.style.opacity=TF3&&TF3!==t.id?'0.45':'1';};
    w.ondragover=ev=>ev.preventDefault();
    w.ondrop=ev=>{ev.preventDefault();const f=+ev.dataTransfer.getData('text/plain');if(!isNaN(f)&&f!==i){const m=MRK.tags.splice(f,1)[0];MRK.tags.splice(i,0,m);saveMarks3();renderTagBar3();render3(false);}};
    l.style.cssText='cursor:grab;white-space:nowrap;flex:1';l.innerHTML=fmtTag3(t.name,12);
    l.onclick=()=>{TF3=TF3===t.id?'':t.id;renderTagBar3();render3(true);};
    e.textContent='✎';e.style.cssText='cursor:pointer;padding-left:4px;border-left:1px solid rgba(255,255,255,.35);flex-shrink:0';
    e.onclick=ev=>{ev.stopPropagation();openTagDlg3(t.id,ev.currentTarget);};
    w.append(l,e);b.appendChild(w);
  });
}
function togHide3(k){const i=MRK.hidden.indexOf(k);i>=0?MRK.hidden.splice(i,1):MRK.hidden.push(k);saveMarks3();render3(false);}
function unhideGrp3(r){const ks=JSON.parse(r||'[]');MRK.hidden=MRK.hidden.filter(k=>!ks.includes(k));saveMarks3();render3(false);}
function togItemTag3(k,id){const a=MRK.item_tags[k]||[],i=a.indexOf(id);i>=0?a.splice(i,1):a.push(id);a.length?MRK.item_tags[k]=a:delete MRK.item_tags[k];saveMarks3();render3(false);}
function badgesHtml3(tids,kA){
  const list=MRK.tags.filter(t=>tids.includes(t.id)).sort((a,b)=>(a.name.trim()?0:1)-(b.name.trim()?0:1));
  if(!list.length)return '';
  const two=list.length>3,lim=two?7:18,grid=two?'grid-template-columns:repeat(2,minmax(0,1fr));grid-template-rows:repeat(3,auto);grid-auto-flow:column':'grid-template-columns:1fr';
  return '<div style="display:grid;'+grid+';gap:2px;margin-bottom:2px">'+list.map(t=>'<div '+(kA?'data-k="'+kA+'" onclick="openTagPop3(event,this.dataset.k)"':'')+' style="background:'+t.color+';color:#fff;font-size:9.5px;padding:1px 4px;border-radius:3px;cursor:pointer;white-space:nowrap">'+fmtTag3(t.name,lim)+'</div>').join('')+'</div>';
}
function openTagPop3(e,k){
  e.stopPropagation();if(POP3)POP3.remove();
  const d=document.createElement('div');
  d.style.cssText='position:fixed;z-index:999;background:#1c1f24;border:1px solid #4a5568;border-radius:6px;padding:6px;min-width:150px;box-shadow:0 4px 12px #000;left:'+Math.min(e.clientX,window.innerWidth-170)+'px;top:'+Math.min(e.clientY,window.innerHeight-190)+'px';
  MRK.tags.forEach(t=>{
    const on=(MRK.item_tags[k]||[]).includes(t.id),r=document.createElement('div');
    r.style.cssText='display:flex;align-items:center;gap:6px;padding:4px 6px;border-radius:4px;cursor:pointer;font-size:12px;color:#fff;background:'+(on?'#2d3748':'transparent');
    r.innerHTML='<span style="width:10px;height:10px;border-radius:2px;background:'+t.color+'"></span><span style="flex:1">'+fmtTag3(t.name,16)+'</span><span>'+(on?'✓':'')+'</span>';
    r.onclick=()=>{togItemTag3(k,t.id);openTagPop3(e,k);};
    d.appendChild(r);
  });
  document.body.appendChild(d);POP3=d;
}
document.addEventListener('click',()=>{if(POP3){POP3.remove();POP3=null;}});
// === END BLOCK: tags ===

// === BLOCK: tag_dlg ===
const COLS3=['#2f855a','#2b6cb0','#805ad5','#c05621','#c53030','#2c7a7b','#b7791f','#4a5568'];
function mkBox3(w,el){
  if(DLG3)DLG3.remove();
  const d=document.createElement('div');
  let pos='top:50%;left:50%;transform:translate(-50%,-50%);';
  if(el){
    const r=el.getBoundingClientRect();
    const lx=Math.max(12,Math.min(r.left,window.innerWidth-w-16));
    const ty=Math.max(12,Math.min(r.bottom+6,window.innerHeight-175));
    pos='top:'+Math.round(ty)+'px;left:'+Math.round(lx)+'px;';
  }
  d.style.cssText='position:fixed;'+pos+'z-index:1000;background:#1c1f24;border:1px solid #4a5568;border-radius:8px;padding:14px;width:'+w+'px;max-width:92vw;box-shadow:0 8px 24px #000';
  d.onclick=e=>e.stopPropagation();document.body.appendChild(d);DLG3=d;return d;
}
function moveTag3(tid,dir){
  const i=MRK.tags.findIndex(x=>x.id===tid),ni=i+dir;
  if(i<0||ni<0||ni>=MRK.tags.length)return;
  const t=MRK.tags[i];MRK.tags[i]=MRK.tags[ni];MRK.tags[ni]=t;
  saveMarks3();renderTagBar3();render3(false);
}
function openTagDlg3(tid,el){
  const ex=tid?MRK.tags.find(x=>x.id===tid):null;
  if(!ex&&MRK.tags.length>=MAX_TAGS3)return;
  let sc=ex?ex.color:COLS3[MRK.tags.length%COLS3.length];
  const d=mkBox3(270,el||document.getElementById('t3_bar'));
  const exBtns=ex?'<button id="td3" class="btn bd">Удалить</button><button id="tl3" class="btn pn" title="Сдвинуть левее">◀</button><button id="tr3" class="btn pn" title="Сдвинуть правее" style="margin-right:auto">▶</button>':'';
  d.innerHTML='<b>'+(ex?'Изменить тег':'Новый тег ('+(MRK.tags.length+1)+'/'+MAX_TAGS3+')')+'</b><input id="tn3" placeholder="Название (пусто = полоска)" style="width:100%;box-sizing:border-box;margin:8px 0"><div id="tc3" style="display:flex;gap:6px;margin-bottom:10px"></div><div style="display:flex;gap:4px;justify-content:flex-end">'+exBtns+'<button id="tc_no" class="btn pn">Отмена</button><button id="tc_ok" class="btn bg">OK</button></div>';
  d.querySelector('#tn3').value=ex?ex.name.trim():'';
  const box=d.querySelector('#tc3'),draw=()=>{box.innerHTML='';COLS3.forEach(c=>{const s=document.createElement('span');s.style.cssText='width:24px;height:24px;border-radius:5px;background:'+c+';cursor:pointer;border:'+(sc===c?'2px solid #fff':'1px solid #2d3748');s.onclick=()=>{sc=c;draw();};box.appendChild(s);});};
  draw();d.querySelector('#tc_no').onclick=()=>{d.remove();DLG3=null;};
  if(ex){
    d.querySelector('#td3').onclick=()=>{MRK.tags=MRK.tags.filter(x=>x.id!==tid);Object.keys(MRK.item_tags).forEach(k=>{MRK.item_tags[k]=MRK.item_tags[k].filter(x=>x!==tid);if(!MRK.item_tags[k].length)delete MRK.item_tags[k];});if(TF3===tid)TF3='';saveMarks3();renderTagBar3();render3(false);d.remove();DLG3=null;};
    d.querySelector('#tl3').onclick=()=>moveTag3(tid,-1);
    d.querySelector('#tr3').onclick=()=>moveTag3(tid,1);
  }
  d.querySelector('#tc_ok').onclick=()=>{const r=d.querySelector('#tn3').value.trim(),nm=r?r.slice(0,24):'     ';if(ex){ex.name=nm;ex.color=sc;}else if(MRK.tags.length<MAX_TAGS3)MRK.tags.push({id:'t'+Date.now(),name:nm,color:sc});saveMarks3();renderTagBar3();render3(false);d.remove();DLG3=null;};
  d.querySelector('#tn3').focus();
}
const addTag3=el=>openTagDlg3(null,el);
// === END BLOCK: tag_dlg ===

// === BLOCK: save_dlg ===
async function openSaveDlg3(){
  const d=mkBox3(330),dt=new Date().toISOString().slice(0,10);
  d.innerHTML='<b>Сохранить (local_data/saves/)</b><input id="sn3" value="Список_'+dt+'" style="width:100%;box-sizing:border-box;margin:8px 0"><div id="sl3" style="max-height:140px;overflow:auto;margin-bottom:10px;font-size:12px"></div><div style="display:flex;gap:6px;justify-content:flex-end"><button id="sc_no" class="btn pn">Отмена</button><button id="sc_ok" class="btn bg">Сохранить</button></div>';
  d.querySelector('#sc_no').onclick=()=>{d.remove();DLG3=null;};
  d.querySelector('#sc_ok').onclick=async()=>{
    const nm=d.querySelector('#sn3').value.trim();if(!nm)return;
    const r=await(await fetch('/api/saves',{method:'POST',body:JSON.stringify({action:'save',name:nm,data:MRK})})).json();
    d.remove();DLG3=null;if(r.ok)alert('Сохранено: local_data/saves/'+r.file);
  };
  const res=await(await fetch('/api/saves')).json(),box=d.querySelector('#sl3');
  (res.items||[]).forEach(it=>{
    const row=document.createElement('div');row.style.cssText='padding:4px 6px;cursor:pointer;border-bottom:1px solid #2d3748;display:flex;justify-content:space-between';
    row.innerHTML='<span>'+esc(it.name)+'</span><span style="color:#94a3b8">'+esc(it.mtime)+'</span>';
    row.onclick=()=>{d.querySelector('#sn3').value=it.name;};box.appendChild(row);
  });
}
async function openLoadDlg3(){
  const d=mkBox3(430);
  d.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b>Загрузить</b><button id="sb3" class="btn bb">Файл...</button><input id="sf3" type="file" accept=".json" style="display:none"></div><div id="ll3" style="max-height:220px;overflow:auto;margin-bottom:10px;font-size:12px">Загрузка...</div><div style="text-align:right"><button id="lc_no" class="btn pn">Закрыть</button></div>';
  d.querySelector('#lc_no').onclick=()=>{d.remove();DLG3=null;};
  d.querySelector('#sb3').onclick=()=>d.querySelector('#sf3').click();
  d.querySelector('#sf3').onchange=ev=>{const f=ev.target.files[0];if(!f)return;const fr=new FileReader();fr.onload=async()=>{const r=await(await fetch('/api/saves',{method:'POST',body:JSON.stringify({action:'import',raw:JSON.parse(fr.result)})})).json();if(r.ok){MRK=r.marks;TF3='';renderTagBar3();render3(true);d.remove();DLG3=null;}};fr.readAsText(f);};
  const res=await(await fetch('/api/saves')).json(),box=d.querySelector('#ll3');box.innerHTML='';
  if(!(res.items||[]).length)box.innerHTML='<div style="color:#94a3b8;padding:8px">В local_data/saves/ пусто.</div>';
  (res.items||[]).forEach(it=>{
    const row=document.createElement('div');row.style.cssText='padding:7px 6px;border-bottom:1px solid #2d3748;display:flex;align-items:center;gap:16px';
    row.innerHTML='<div style="flex:1;min-width:0"><b>'+esc(it.name)+'</b><div style="color:#94a3b8;font-size:11px">'+esc(it.mtime)+' • скрыто: '+it.hidden_cnt+', тегов: '+it.tagged_cnt+'</div></div><button class="btn bg" style="padding:5px 14px;font-size:12px;font-weight:600">Загрузить</button><button class="btn bd" style="width:26px;height:26px;padding:0;display:inline-flex;align-items:center;justify-content:center;flex-shrink:0" title="Удалить сохранение">✕</button>';
    const btns=row.querySelectorAll('button');
    btns[0].onclick=async()=>{const r=await(await fetch('/api/saves',{method:'POST',body:JSON.stringify({action:'load',name:it.name})})).json();if(r.ok){MRK=r.marks;TF3='';renderTagBar3();render3(true);d.remove();DLG3=null;}};
    btns[1].onclick=async()=>{if(confirm('Удалить '+it.file+'?')){await fetch('/api/saves',{method:'POST',body:JSON.stringify({action:'delete',name:it.name})});openLoadDlg3();}};
    box.appendChild(row);
  });
}
// === END BLOCK: save_dlg ===

// === BLOCK: helpers_tbl ===
function cpBtn3(txt,tip){
  return '<button class="btn pn" style="padding:1px 6px;font-size:11px;line-height:1.3;flex-shrink:0" data-cp="'+esc(txt)+'" onclick="event.stopPropagation();doCopy3(this)" title="'+esc(tip||'Скопировать')+'">⧉</button>';
}
function actPair3(cpTxt,stmQ,tip,cat){
  const sq=cleanStm(stmQ);
  const nk=typeof normStmK==='function'?normStmK(sq):sq;
  const cached=typeof REV_M!=='undefined'&&(REV_M.get(sq)||REV_M.get(nk));
  const noStm=cached&&cached.ok===false;
  const st=noStm?'background:#4a1c24;color:#feb2b2;border:1px solid #9b2c2c':'background:#1b2838;color:#66c0f4;border:1px solid #2a475e';
  const ttl=noStm?'Не найдено в Steam (нажмите, чтобы поискать вручную)':'Открыть карточку игры в Steam';
  const sb=isGameCat(cat)?'<button class="btn" style="padding:1px 6px;font-size:10.5px;line-height:1.3;flex-shrink:0;'+st+'" data-sq="'+esc(sq)+'" onclick="event.stopPropagation();openStmPop(this.dataset.sq)" title="'+ttl+'">Steam</button>':'';
  return sb+cpBtn3(cpTxt,tip);
}
function doCopy3(btn){
  const t=btn.dataset.cp||'';
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(t);
  }else{
    const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();
  }
  btn.textContent='✓';btn.style.background='#2f855a';btn.style.color='#fff';
  setTimeout(function(){btn.textContent='⧉';btn.style.background='';btn.style.color='';},900);
}
function stCell3(tids,rawK,multi,st,allKs){
  let act='';
  if(!multi){
    const isH=MRK.hidden.includes(rawK);
    act='<button class="btn '+(isH?'bg':'bd')+'" style="padding:2px 7px;font-size:11px" data-k="'+esc(rawK)+'" onclick="'+(st?'event.stopPropagation();':'')+'togHide3(this.dataset.k)">'+(isH?'Вернуть':'Скрыть')+'</button>';
  }else if(M3==='hid'||((allKs||[]).length&&allKs.every(function(x){return MRK.hidden.includes(x);}))){
    act='<button class="btn bg" style="padding:2px 7px;font-size:11px" data-ks="'+esc(JSON.stringify(allKs||[]))+'" onclick="event.stopPropagation();unhideGrp3(this.dataset.ks)">Вернуть все</button>';
  }
  const cnt=tids.filter(function(id){return MRK.tags.some(function(t){return t.id===id;});}).length,toRight=!multi&&cnt>=3;
  const pls=multi?'':'<span style="color:#63b3ed;cursor:pointer;font-weight:700;font-size:14px;line-height:1;padding:2px 6px" data-k="'+esc(rawK)+'" onclick="openTagPop3(event,this.dataset.k)" title="Добавить или изменить тег">+</span>';
  const left='<div style="flex:1;min-width:0;display:flex;flex-wrap:wrap;gap:4px;align-items:center;overflow:hidden">'+badgesHtml3(tids,multi?'':esc(rawK))+(toRight?'':pls)+'</div>';
  const right='<div style="flex-shrink:0;display:flex;flex-direction:column;align-items:flex-end;gap:4px">'+act+(toRight?pls:'')+'</div>';
  return '<div style="display:flex;align-items:center;justify-content:space-between;gap:8px;width:100%">'+left+right+'</div>';
}
function addonKind3(it){
  const f=(it.folder_cat||'')+' '+(it.full_title||'');
  if(/русификатор/i.test(f))return 1;
  if(/модификац|моды|сборка\s+модов/i.test(f))return 2;
  if(/руководств|патч|дополнен/i.test(f))return 3;
  return 0;
}
function mkSub3(it){
  const sr=document.createElement('tr'),rk=key3(it),au=it.author?'<div style="color:#b794f4;font-size:11px">Автор: '+esc(it.author)+'</div>':'';
  sr.className='sub open';sr.style.display='table-row';sr.style.background='#12161d';
  const kd=addonKind3(it);
  const kdBdg=kd===1?'<span class="pack" style="background:#2b6cb0;color:#ebf8ff">РУС</span>':(kd===2?'<span class="pack" style="background:#553c9a;color:#e9d8fd">МОД</span>':(kd===3?'<span class="pack" style="background:#2c7a7b;color:#e6fffa">ГАЙД</span>':''));
  const pk=it.is_pack?'<span class="pack">СБОРНИК</span>':'';
  const tit='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px"><div>'+kdBdg+pk+moveJunkEnd(it.full_title)+'</div>'+cpBtn3(it.full_title,'Скопировать название')+'</div>';
  sr.innerHTML='<td style="padding-left:22px;box-shadow:inset 3px 0 0 #3182ce;color:#e2e8f0">'+tit+'</td><td class="fldr" title="'+esc(it.folder_cat)+'">'+esc(it.folder_cat)+au+'</td><td>'+stCell3(MRK.item_tags[rk]||[],rk,false,false)+'</td><td class="num">'+it.size+'</td><td class="num s">'+it.seeds+'</td><td class="num dl">'+it.downloads.toLocaleString()+'</td><td>'+mkBtns(it)+'</td>';
  return sr;
}
function setGrpStyle3(tr,open){
  tr.style.background=open?'#1c2430':'';tr.firstChild.style.boxShadow=open?'inset 3px 0 0 #3182ce':'';
  const ic=tr.querySelector('.ico');if(ic)ic.textContent=open?'▾':'▸';
}
// === END BLOCK: helpers_tbl ===

// === BLOCK: render ===
let LIM3=300,ORD3=new Map(),OPEN_UI3=new Map();
const _RM3={x:'10',ix:'9',viii:'8',vii:'7',vi:'6',v:'5',iv:'4',iii:'3',ii:'2'};
function normNumStr3(s){return String(s||'').toLowerCase().replace(/\b(viii|vii|vi|iv|iii|ii|ix|x|v)\b/g,m=>_RM3[m]||m);}
function normKey3(s){return norm(normNumStr3(s));}
function render3(rst){
  if(rst){LIM3=300;ORD3.clear();OPEN3.clear();}
  OPEN_UI3.clear();
  const $3=id=>document.getElementById(id),sy=rst?0:window.scrollY,hSet=new Set(MRK.hidden);
  const qw=normNumStr3($3('q3').value).split(' ').filter(Boolean);
  let cS=0,cH=0,cT=0;const tM=new Map();
  RAW.forEach(x=>{const bs=(x.branches&&x.branches.length)?x.branches:[x.name];bs.forEach(b=>{const k=normKey3(b);if(k)tM.set(k,(tM.get(k)||0)+1);});});
  const flt=RAW.filter(x=>{
    const k=key3(x),isH=hSet.has(k),hasT=(MRK.item_tags[k]||[]).length>0;
    if(isH)cH++;else cS++;
    if(hasT)cT++;
    if((M3==='show'&&isH)||(M3==='hid'&&!isH)||(M3==='tag'&&!hasT)||(TF3&&!(MRK.item_tags[k]||[]).includes(TF3)))return false;
    if(STM_ONLY3&&getStmStat3(x.name||x.title,x.folder_cat)[0]<0)return false;
    const hay=normNumStr3(x.full_title+' '+(x.branches||[]).join(' ')+' '+x.folder_cat+' '+(x.author||''));
    return !qw.length||qw.every(w=>hay.includes(w));
  });
  $3('c3_show').textContent=cS;$3('c3_hid').textContent=cH;$3('c3_tag').textContent=cT;
  const sk=$3('s3').value,isStm=sk.startsWith('stm_');
  const iCmp=(a,b)=>(addonKind3(a)-addonKind3(b))||(sk==='name'?(a.title||a.full_title).localeCompare(b.title||b.full_title):(isStm?(b.seeds-a.seeds):(b[sk]-a[sk])));
  const map=new Map();
  flt.forEach(x=>{const bs=(x.branches&&x.branches.length)?x.branches:[x.name];bs.forEach(b=>{const k=normKey3(b);if(k){if(!map.has(k))map.set(k,{key:k,title:b,items:[]});const g=map.get(k);if(!addonKind3(x)&&/[IVX]{2,}/.test(b))g.title=b;g.items.push(x);}});});
  const gps=[...map.values()].map(g=>{
    g.items.sort(iCmp);
    const mainIts=g.items.filter(i=>!addonKind3(i)),baseIts=mainIts.length?mainIts:g.items;
    g.seeds=SUM_ALL3?baseIts.reduce((s,i)=>s+i.seeds,0):Math.max(...baseIts.map(i=>i.seeds));
    g.downloads=baseIts.reduce((s,i)=>s+i.downloads,0);
    g.size_mb=SUM_ALL3?baseIts.reduce((s,i)=>s+i.size_mb,0):Math.max(...baseIts.map(i=>i.size_mb));
    g.folders=[...new Set(baseIts.map(i=>i.folder_cat))].join(', ');
    g.addCnt=g.items.length-mainIts.length;
    const st=getStmStat3(g.title,g.folders);g.stm_pct=st[0];g.stm_cnt=st[1];return g;
  });
  const gCmp=(a,b)=>{
    if(sk==='stm_pct')return (b.stm_pct-a.stm_pct)||(b.stm_cnt-a.stm_cnt)||(b.seeds-a.seeds);
    if(sk==='stm_cnt')return (b.stm_cnt-a.stm_cnt)||(b.stm_pct-a.stm_pct)||(b.seeds-a.seeds);
    return iCmp(a,b);
  };
  if(!ORD3.size){gps.sort(gCmp);gps.forEach((g,i)=>ORD3.set(g.key,i));}
  else{gps.sort((a,b)=>(ORD3.has(a.key)?ORD3.get(a.key):999999)-(ORD3.has(b.key)?ORD3.get(b.key):999999));}
  $3('st3').textContent='Веток: '+gps.length+' (сборок: '+flt.length+')';
  const tb=$3('tb3');tb.innerHTML='';
  const shw=gps.slice(0,LIM3);
  shw.forEach(g=>{
    const tr=document.createElement('tr');tr.className='grp';tr.style.cursor='pointer';
    const tot=tM.get(g.key)||g.items.length,ok=M3+':'+g.key,mlt=tot>1,opn=OPEN3.has(ok);
    const inh=[...new Set(g.items.flatMap(i=>MRK.item_tags[key3(i)]||[]))],it0=g.items[0],rk0=key3(it0);
    const mainCnt=g.items.length-g.addCnt,addTxt=g.addCnt>0?' + '+g.addCnt+' доп.':'';
    const bdg=g.items.length<tot?(mainCnt+' из '+tot+' вар.'+addTxt):(mainCnt+' вар.'+addTxt);
    const pk0=!mlt&&it0.is_pack?'<span class="pack">СБОРНИК</span>':'';
    const tMain=mlt?'<div class="gbox"><span class="ico">'+(opn?'▾':'▸')+'</span><b style="color:#fff">'+esc(g.title)+'</b><span class="badge">'+bdg+'</span></div>':'<div class="gbox"><span class="ico">'+(opn?'▾':'▸')+'</span>'+pk0+'<b style="color:#e2e8f0">'+esc(g.title)+'</b></div>';
    const sq=cleanStm(g.title),rvObj=REV_M.get(sq)||REV_M.get(normStmK(sq));
    const rvSlot=isGameCat(g.folders)?'<span data-rq="'+esc(sq)+'" onclick="event.stopPropagation();openStmPop(this.dataset.rq)">'+(rvObj?fmtRevInline(rvObj):'')+'</span>':'';
    const acts='<div style="display:flex;align-items:flex-start;gap:4px;flex-shrink:0">'+rvSlot+actPair3(mlt?g.title:it0.full_title,g.title,'Копировать',g.folders)+'</div>';
    const szTxt=(SUM_ALL3&&mainCnt>1)?fmtSz3(g.size_mb):it0.size;
    tr.innerHTML='<td><div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'+tMain+acts+'</div></td><td class="fldr" title="'+esc(g.folders)+'">'+esc(g.folders)+'</td><td>'+stCell3(inh,rk0,mlt,true,g.items.map(key3))+'</td><td class="num">'+szTxt+'</td><td class="num s">'+g.seeds+'</td><td class="num dl">'+g.downloads.toLocaleString()+'</td><td>'+(mlt?'':mkBtns(it0))+'</td>';
    setGrpStyle3(tr,opn);
    tb.appendChild(tr);
    let sb=opn?g.items.map(mkSub3):null;
    if(sb)sb.forEach(sr=>tb.appendChild(sr));
    if(opn)OPEN_UI3.set(ok,{tr:tr,sb:sb});
    tr.onclick=()=>{
      if(OPEN3.has(ok)){
        OPEN3.delete(ok);OPEN_UI3.delete(ok);setGrpStyle3(tr,false);
        if(sb)sb.forEach(s=>{s.className='sub';s.style.display='none';});
      }else{
        while(OPEN3.size>=3){
          const fk=[...OPEN3][0];OPEN3.delete(fk);const ou=OPEN_UI3.get(fk);
          if(ou){setGrpStyle3(ou.tr,false);if(ou.sb)ou.sb.forEach(s=>{s.className='sub';s.style.display='none';});OPEN_UI3.delete(fk);}
        }
        OPEN3.add(ok);setGrpStyle3(tr,true);
        if(!sb){sb=g.items.map(mkSub3);sb.slice().reverse().forEach(sr=>tr.after(sr));}
        else sb.forEach(s=>{s.className='sub open';s.style.display='table-row';});
        OPEN_UI3.set(ok,{tr:tr,sb:sb});
      }
    };
  });
  if(gps.length>shw.length){
    const mr=document.createElement('tr');
    mr.innerHTML='<td colspan="7" style="text-align:center;padding:8px;background:#181c22;color:#8ab4f8;cursor:pointer">↓ Показать ещё +300 (осталось '+(gps.length-shw.length)+')</td>';
    mr.onclick=()=>{LIM3+=300;render3(false);};
    tb.appendChild(mr);
  }
  window.scrollTo(0,sy);schedRevVis();
}
// === END BLOCK: render ===
"""

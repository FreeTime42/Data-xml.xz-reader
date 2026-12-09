# BUILD: v2.7-split-save-and-tag-dialogs | DATE: 2026-12-05 14:45 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_3_v27_separates_save_dlg_from_tag_dlg_u8) — Splits tag_dlg (<2KB) and save_dlg (<2.3KB) into independent blocks

HTML = (
# === BLOCK: html ===
# BUILD: v2.8-remove-duplicate-add-tag-btn | DATE: 2026-12-09 12:08
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_3_v28_hides_duplicate_add_tag_button_u8) — Replaces visible + Тег button next to Сохранить/Загрузить with a hidden anchor so existing + buttons handle tag creation

# === BLOCK: html ===
r"""
<div id="v3" style="display:none">
  <div class="bar">
    <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;width:100%">
      <button id="m3_show" class="btn bb" onclick="setM3('show')">Показано (<span id="c3_show">0</span>)</button>
      <button id="m3_hid" class="btn pn" onclick="setM3('hid')">Скрыто (<span id="c3_hid">0</span>)</button>
      <button id="m3_tag" class="btn pn" onclick="setM3('tag')">Мой список (<span id="c3_tag">0</span>)</button>
      <div id="t3_bar" style="display:inline-flex;gap:5px;flex-wrap:wrap;align-items:center"></div>
      <button class="btn pn" onclick="openTagPop3(event,'')" title="Создать новый тег" style="padding:3px 8px;color:#fc8181;font-weight:700">+</button>
      <button class="btn pn" onclick="openTagPop3(event,'')" title="Создать новый тег" style="padding:3px 8px;color:#fc8181;font-weight:700">+</button>
      <div style="margin-left:auto;display:flex;gap:6px;align-items:center">
        <button class="btn bb" onclick="openSaveDlg3()">Сохранить</button>
        <button class="btn bd" onclick="openLoadDlg3()">Загрузить</button>
        <span id="b_add_t3" style="display:none!important"></span>
      </div>
    </div>
      </div>
  <style>#v3 thead th{top:46px;z-index:12}#b_add_t3{display:none!important}#v3 button[data-sq]{background:#181c22;color:#718096;border:1px solid #2d3748}#v3 td:has(span[data-rq]:not(:empty)) button[data-sq]{background:#1b4d89!important;color:#fff!important;border-color:#4299e1!important}#v3 td:has(span[data-rq] [style*="fc8181"]) button[data-sq],#v3 button[data-sq][style*="4a1c24"]{background:#4a1c24!important;color:#feb2b2!important;border-color:#9b2c2c!important}</style>
    <div id="srch3_bar" style="position:sticky;top:0;z-index:15;background:#0f1115;padding:7px 0;height:46px;box-sizing:border-box;margin:0;border-bottom:1px solid #232934;display:flex;gap:8px;align-items:center;width:100%">
      <input id="q3" placeholder="Поиск во вкладке Сортировка..." oninput="render3(true)" style="flex:1">
      <select id="s3" onchange="onSelSort3(this.value)">
        <option value="seeds">По сидам</option>
        <option value="downloads">По скачиваниям</option>
        <option value="stm_pct">По оценке Steam (%)</option>
        <option value="stm_cnt">По отзывам Steam</option>
        <option value="size_mb">По размеру</option>
        <option value="name">По названию</option>
      </select>
      <span id="st3" class="stat">Загрузка...</span>
    </div>
  <div class="wrap">
    <table>
      <thead>
        <tr>
          <th style="width:auto">Игра / Ветка</th>
          <th style="width:13%">Раздел</th>
          <th style="width:22%"><div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><span>Статус</span><span id="stm_tbl_hp"></span></div></th>
          <th onclick="togColSort3('size_mb')" title="Сортировать по размеру (повторный клик — развернуть)" style="width:102px;white-space:nowrap;text-align:right;cursor:pointer;user-select:none;padding:8px 8px 8px 6px"><div style="position:relative;padding-left:20px"><button id="sum_sz3" class="btn" onclick="event.stopPropagation();togSumCol3('sz')" title="Суммировать Размер всех основных сборок ветки" style="position:absolute;left:0;top:50%;transform:translateY(-50%);z-index:2;width:17px;height:17px;padding:0;font-size:10.5px;font-weight:700;line-height:1">Σ</button><span id="lbl_sz3">Размер</span></div></th>
          <th onclick="togColSort3('seeds')" title="Сортировать по сидам (повторный клик — развернуть)" style="width:86px;white-space:nowrap;text-align:right;cursor:pointer;user-select:none;padding:8px 8px 8px 6px"><div style="position:relative;padding-left:20px"><button id="sum_sd3" class="btn" onclick="event.stopPropagation();togSumCol3('sd')" title="Суммировать Сиды всех основных сборок ветки" style="position:absolute;left:0;top:50%;transform:translateY(-50%);z-index:2;width:17px;height:17px;padding:0;font-size:10.5px;font-weight:700;line-height:1">Σ</button><span id="lbl_sd3">Сиды</span></div></th>
          <th onclick="togColSort3('downloads')" title="Сортировать по скачиваниям (повторный клик — развернуть)" style="width:106px;white-space:nowrap;text-align:right;cursor:pointer;user-select:none;padding:8px 10px 8px 6px"><div style="position:relative;padding-left:20px"><button id="sum_dl3" class="btn" onclick="event.stopPropagation();togSumCol3('dl')" title="Суммировать Скачано всех основных сборок ветки" style="position:absolute;left:0;top:50%;transform:translateY(-50%);z-index:2;width:17px;height:17px;padding:0;font-size:10.5px;font-weight:700;line-height:1">Σ</button><span id="lbl_dl3">Скачано</span></div></th>
        </tr>
      </thead>
      <tbody id="tb3"></tbody>
    </table>
  </div>
  <button id="jmp3_top" class="btn pn" onclick="jumpWin3('top')" title="В самое начало списка" onmouseenter="this.style.opacity=1" onmouseleave="this.style.opacity=.72" style="position:fixed;right:16px;top:96px;opacity:.72;transition:opacity .15s;z-index:950;width:28px;height:26px;padding:0;font-size:13px;font-weight:700;box-shadow:0 3px 10px rgba(0,0,0,.45)">⤒</button>
  <button id="jmp3_bot" class="btn pn" onclick="jumpWin3('bot')" title="В самый конец списка" onmouseenter="this.style.opacity=1" onmouseleave="this.style.opacity=.72" style="position:fixed;right:16px;bottom:16px;opacity:.72;transition:opacity .15s;z-index:950;width:28px;height:26px;padding:0;font-size:13px;font-weight:700;box-shadow:0 3px 10px rgba(0,0,0,.45)">⤓</button>
</div>
"""
# === END BLOCK: html ===
# === END BLOCK: html ===
)

JS = r"""
// === BLOCK: tags ===
let MRK={tags:[],hidden:[],item_tags:{}},M3='show',TF3='',STM_ONLY3='',SUM_SZ3=false,SUM_SD3=false,SUM_DL3=false,POP3=null,DLG3=null,OPEN3=new Set();
const MAX_TAGS3=6,key3=it=>it.full_title+'|'+it.size,sl3=()=>String.fromCharCode(47);
const fmtTag3=(n,l)=>{const s=(n||'').trim();return !s?'&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;':esc(s.length>l?s.slice(0,l)+'..':s);};
const fmtSz3=m=>m>=1024?(m/1024).toFixed(2)+' GB':Math.round(m)+' MB';
function getStmStat3(t,c){
  if(!isGameCat(c)||typeof REV_M==='undefined')return [-1,-1];
  const sq=cleanStm(t),nk=normStmK(sq),v=REV_M.get(sq)||REV_M.get(nk);
  return (v&&v.ok&&v.all&&v.all.total)?[Number(v.all.pct)||0,Number(v.all.total)||0]:[-1,-1];
}
function paintSumBtn3(){
  [['sum_sz3',SUM_SZ3],['sum_sd3',SUM_SD3],['sum_dl3',SUM_DL3]].forEach(([id,on])=>{
    const b=document.getElementById(id);
    if(b){b.style.background=on?'#1e3a5f':'#181c22';b.style.color=on?'#fff':'#8b95a5';b.style.border='1px solid '+(on?'#4299e1':'#303744');b.style.boxShadow=on?'0 0 6px rgba(66,153,225,.55)':'none';}
  });
}
function togSumCol3(col){
  if(col==='sz'){SUM_SZ3=!SUM_SZ3;try{localStorage.setItem('rt_sum_sz3',SUM_SZ3?'1':'0');}catch(e){}}
  if(col==='sd'){SUM_SD3=!SUM_SD3;try{localStorage.setItem('rt_sum_sd3',SUM_SD3?'1':'0');}catch(e){}}
  if(col==='dl'){SUM_DL3=!SUM_DL3;try{localStorage.setItem('rt_sum_dl3',SUM_DL3?'1':'0');}catch(e){}}
  paintSumBtn3();render3(true);
}
function passStmFlt3(t,c){
  if(!STM_ONLY3)return true;
  if(!isGameCat(c)||typeof REV_M==='undefined')return false;
  const sq=cleanStm(t),nk=normStmK(sq),v=REV_M.get(sq)||REV_M.get(nk);
  if(STM_ONLY3==='red')return Boolean(v&&v.ok===false);
  if(STM_ONLY3==='blu')return Boolean(v&&v.ok===true);
  return !v;
}
function togStmOnly3(m){
  STM_ONLY3=(STM_ONLY3===m)?'':(m||'');
  [['red','stm_f_red3','#9b2c2c'],['unk','stm_f_unk3','#2a475e'],['blu','stm_f_blu3','#4299e1']].forEach(([k,id,bc])=>{
    const e=document.getElementById(id),on=STM_ONLY3===k;
    if(e){e.style.outline=on?'2px solid #fff':'none';e.style.outlineOffset='-1px';e.style.boxShadow=on?'0 0 8px rgba(255,255,255,.45)':'none';}
  });
  render3(true);
}
async function initTab3(){
  const sel=document.getElementById('s3');
  if(sel){
    try{const sv=localStorage.getItem('rt_sort3');if(sv&&[...sel.options].some(o=>o.value===sv))sel.value=sv;}catch(e){}
    if(!sel.dataset.mem){sel.dataset.mem='1';sel.addEventListener('change',()=>{try{localStorage.setItem('rt_sort3',sel.value);}catch(e){}});}
  }
  try{
    SUM_SZ3=localStorage.getItem('rt_sum_sz3')==='1';
    SUM_SD3=localStorage.getItem('rt_sum_sd3')==='1';
    SUM_DL3=localStorage.getItem('rt_sum_dl3')==='1';
  }catch(e){}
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
function badgesHtml3(tids,rk){
  return tids.map(id=>{const t=MRK.tags.find(x=>x.id===id);if(!t)return '';const x=rk?'<span style="margin-left:auto;padding-left:5px;cursor:pointer;opacity:.85;flex-shrink:0" data-k="'+rk+'" data-id="'+id+'" onclick="event.stopPropagation();togItemTag3(this.dataset.k,this.dataset.id)">×</span>':'';return '<span style="background:'+t.color+';color:#fff;padding:1px 6px;border-radius:4px;font-size:10.5px;display:flex;align-items:center;justify-content:space-between;width:100%;box-sizing:border-box;overflow:hidden"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+fmtTag3(t.name,8)+'</span>'+x+'</span>';}).join('');
}
// === END BLOCK: tags ===

// === BLOCK: tag_dlg ===
const COLS3=['#2f855a','#2b6cb0','#805ad5','#c05621','#c53030','#2c7a7b','#b7791f','#4a5568'];
function mkBox3(w,el){
  if(DLG3)DLG3.remove();
  if(POP3){POP3.remove();POP3=null;}
  const d=document.createElement('div');
  let pos='top:50%;left:50%;transform:translate(-50%,-50%);';
  if(el){
    const r=el.getBoundingClientRect();
    const lx=Math.max(12,Math.min(r.left,window.innerWidth-w-16));
    const ty=Math.max(12,Math.min(r.bottom+6,window.innerHeight-210));
    pos='top:'+Math.round(ty)+'px;left:'+Math.round(lx)+'px;';
  }
  d.style.cssText='position:fixed;'+pos+'z-index:1000;background:#1c1f24;border:1px solid #4a5568;border-radius:8px;padding:12px;width:'+w+'px;max-width:92vw;box-shadow:0 8px 24px #000';
  d.onclick=e=>e.stopPropagation();document.body.appendChild(d);DLG3=d;
  const closeOut=e=>{if(!document.body.contains(d)){document.removeEventListener('pointerdown',closeOut,true);return;}if(!d.contains(e.target)){d.remove();if(DLG3===d)DLG3=null;document.removeEventListener('pointerdown',closeOut,true);}};
  setTimeout(()=>document.addEventListener('pointerdown',closeOut,true),0);
  return d;
}
function openTagPop3(ev,rk){
  if(ev)ev.stopPropagation();
  const el=ev&&ev.currentTarget?ev.currentTarget:null;
  if(!rk){openTagDlg3(null,el);return;}
  const d=mkBox3(220,el);
  const renderList=()=>{
    const cur=MRK.item_tags[rk]||[];
    d.innerHTML='<div style="font-size:11.5px;color:#94a3b8;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center"><b>Теги раздачи</b><span id="tp_x" style="cursor:pointer;padding:0 4px">✕</span></div><div id="tp_ls" style="display:flex;flex-direction:column;gap:4px"></div>';
    d.querySelector('#tp_x').onclick=()=>{d.remove();DLG3=null;};
    const box=d.querySelector('#tp_ls');
    MRK.tags.forEach(t=>{
      const on=cur.includes(t.id),row=document.createElement('div');
      row.style.cssText='display:flex;align-items:center;gap:6px;padding:4px 7px;border-radius:5px;cursor:pointer;background:'+(on?'#2a3342':'#141820')+';border:1px solid '+(on?'#63b3ed':'#2d3748');
      row.innerHTML='<span style="width:12px;height:12px;border-radius:3px;background:'+t.color+';flex-shrink:0"></span><span style="flex:1;font-size:12px;color:#fff">'+fmtTag3(t.name,16)+'</span><b style="color:#68d391;font-size:12px">'+(on?'✓':'')+'</b>';
      row.onclick=()=>{togItemTag3(rk,t.id);renderList();};
      box.appendChild(row);
    });
    if(MRK.tags.length<MAX_TAGS3){
      const nb=document.createElement('button');nb.className='btn bg';nb.style.cssText='margin-top:4px;font-size:11px;padding:3px 8px';nb.textContent='+ Создать тег';
      nb.onclick=()=>openTagDlg3(null,el);box.appendChild(nb);
    }
  };
  renderList();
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
  const n=new Date(),p=v=>String(v).padStart(2,'0');
  const dt=n.getFullYear()+'-'+p(n.getMonth()+1)+'-'+p(n.getDate())+'_'+p(n.getHours())+'-'+p(n.getMinutes());
  const d=mkBox3(330);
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
// === BLOCK: helpers_tbl_actions ===
// EXPORTS: cpBtn3, actPair3, rowLinks3, cpRow3, addonKind3, moveJunkEnd, isMmo3
function cpBtn3(txt,tip){
  return '<button class="btn pn" style="padding:1px 5px;font-size:11px;flex-shrink:0" data-cp="'+esc(txt)+'" onclick="event.stopPropagation();cpRow3(this)" title="'+esc(tip||'Скопировать')+'">⧉</button>';
}
function isGameCat(c){
  const s=String(c||'').trim().toLowerCase();
  return s.startsWith('игры >')&&!s.includes('антологии и сборники')&&!s.includes('прочее для windows-игр');
}
function cleanStm(raw){
  let s=String(raw||'').trim();
  while(s.startsWith('[')){const e=s.indexOf(']');if(e<0)break;s=s.slice(e+1).trim();}
  for(const sep of [' [P]',' [L]',' [RUS',' [ENG',' | ',' (19',' (20']){
    const p=s.indexOf(sep);if(p>0)s=s.slice(0,p);
  }
  const hasCyr=t=>/[а-яё]/i.test(t),hasLat=t=>/[a-z]{3,}/i.test(t);
  if(s.includes(' / ')){
    const parts=s.split(' / ').map(x=>x.trim()).filter(Boolean);
    s=parts.find(x=>!hasCyr(x)&&!/[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/.test(x)&&hasLat(x))||parts[0];
  }
  s=s.replace(/[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af®™©！，。]+/g,' ').trim();
  s=s.replace(/^Антология:\s*/i,'').replace(/^Half\s*Life:\s*(Episode\s+(?:One|Two))/i,'Half Life 2 $1');
  if(s.includes(': ')){
    const [L,R]=s.split(/:\s+/,2);
    if(hasCyr(L)&&!hasCyr(R)&&hasLat(R))s=R;
    else if(!hasCyr(L)&&!hasCyr(R)&&L.split(/\s+/).length>=3&&R.split(/\s+/).length>=3)s=L;
    else if(!hasCyr(L)&&!hasCyr(R))s=L+' '+R;
  }
  if(hasCyr(s)&&hasLat(s)){
    const latOnly=s.replace(/[а-яё«»„“]+/gi,' ').replace(/\s{2,}/g,' ').trim();
    if(latOnly.length>=4)s=latOnly;
  }
  return s.replace(/[()\[\].]+/g,' ').replace(/\bThe\s*$/i,'').replace(/\s{2,}/g,' ').trim();
}
function actPair3(cpTxt,stmQ,tip,cat){
  const sq=cleanStm(stmQ),nk=normStmK(sq);
  const cached=REV_M.get(sq)||REV_M.get(nk);
  const inQ=typeof REV_IN!=='undefined'&&(REV_IN.has(sq)||REV_IN.has(nk));
  const noStm=cached&&cached.ok===false,lit=(cached&&cached.ok)||inQ;
  const st=noStm?'background:#4a1c24;color:#feb2b2;border:1px solid #9b2c2c':(lit?'background:#1b4d89;color:#fff;border:1px solid #4299e1':'background:#181c22;color:#718096;border:1px solid #2d3748');
  const sb=isGameCat(cat)?'<button class="btn" style="padding:1px 5px;font-size:10.5px;flex-shrink:0;'+st+'" data-sq="'+esc(sq)+'" onclick="event.stopPropagation();openStmPop(this.dataset.sq)">Steam</button>':'';
  return sb+cpBtn3(cpTxt,tip);
}
function rowLinks3(it){
  const mg=it.hash?('<a class="btn bm" style="padding:1px 6px;font-size:10.5px" href="magnet:?xt=urn:btih:'+it.hash+'&tr=http://retracker.local" onclick="event.stopPropagation()">Magnet</a>'):'<span class="btn bstub" style="padding:1px 5px;font-size:10.5px">Нет Magnet</span>';
  return mkInfoLinks(it)+mg;
}
function cpRow3(btn){
  const t=btn.dataset.cp||'';
  if(navigator.clipboard)navigator.clipboard.writeText(t).catch(function(){});
  else{
    const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();
  }
  btn.textContent='✓';btn.style.background='#2f855a';btn.style.color='#fff';
  setTimeout(function(){btn.textContent='⧉';btn.style.background='';btn.style.color='';},900);
}
function addonKind3(it){
  const f=((it.folder_cat||'')+' '+(it.full_title||'')).toLowerCase();
  if(f.includes('русификатор'))return 1;
  if(/(?:\bvr\b|\[vr\]|\(vr\))/.test(f))return 4;
  if(/модификац|\bмод(?:ы|пак)?\b|дополнен|карты|скины|сценарии|столы|треков\s+для/.test(f))return 2;
  if(/руководств|\bгайд/.test(f))return 3;
  return 0;
}
function isMmo3(it){
  const f=((it.folder_cat||'')+' '+(it.full_title||'')).toLowerCase();
  if(f.includes('peggle'))return false;
  return /(?:\bmmorpg\b|\bmmo\b|\[mmo\]|\(mmo\)|онлайн-игр|онлайн игр|сервер\s+аллод|world\s+of\s+warcraft|lineage\s*ii|genshin\s+impact|honkai:\s*star\s+rail)/.test(f);
}
function moveJunkEnd(ft){
  let s=String(ft||'').trim(),front=[],junk=[];
  const okLang=t=>/^(?:RUS|ENG)$/i.test(t);
  const specRx=/^(?:JPN|JAP|CHN|CHI|KOR|ZHS|ZHT|SPA|FRA|GER|ITA|POL|UKR|MULTI\d*|Японский|Китайский|Корейский|Eroge|Visual\s*Novel|VN|Doujin|Galge|Nukige|Otome|Bishoujo|Hentai|Uncensored|Decensored|Mosaic|Ren'?Py|RPG\s*Maker|KiriKiri|NScripter|DLsite|Fanza|DMM|RJ\d+)$/i;
  while(s.startsWith('[')){
    const e=s.indexOf(']');if(e<0)break;
    const raw=s.slice(1,e).trim();s=s.slice(e+1).trim();
    const parts=raw.split(/\s*[\/,+]\s*/).map(x=>x.trim()).filter(Boolean);
    if(parts.length&&parts.some(okLang)){
      const keep=parts.filter(okLang),drop=parts.filter(x=>!okLang(x));
      if(keep.length)front.push('['+keep.join(' / ')+']');
      if(drop.length)junk.push('['+drop.join(' / ')+']');
    }else junk.push('['+raw+']');
  }
  s=s.replace(/\[([^\]]+)\]/g,(m,inner)=>{
    const parts=inner.split(/\s*[\/,+]\s*/).map(x=>x.trim()).filter(Boolean);
    if(parts.length&&parts.some(okLang)){
      const keep=parts.filter(okLang),drop=parts.filter(x=>!okLang(x));
      if(drop.length)junk.push('['+drop.join(' / ')+']');
      return keep.length?('['+keep.join(' / ')+']'):'';
    }
    if(parts.length&&parts.every(x=>specRx.test(x))){junk.push('['+inner.trim()+']');return '';}
    return m;
  });
  s=s.replace(/\(([^)]+)\)/g,(m,inner)=>{
    const parts=inner.split(/\s*[\/,+]\s*/).map(x=>x.trim()).filter(Boolean);
    if(parts.length&&parts.every(x=>specRx.test(x))){junk.push('('+inner.trim()+')');return '';}
    return m;
  });
  s=s.replace(/\s{2,}/g,' ').trim();
  const head=front.length?(front.join(' ')+' '+s):s;
  return junk.length?(esc(head)+' '+esc(junk.join(' '))):esc(head);
}
// === END BLOCK: helpers_tbl_actions ===

// === BLOCK: helpers_tbl_status ===
// EXPORTS: stCell3, setGrpStyle3, mkSub3, stmCell3
function stmCell3(){return '';}
function stCell3(tids,rawK,multi,st,allKs){
  let act='';
  if(!st){
    const isH=MRK.hidden.includes(rawK);
    act='<button class="btn '+(isH?'bg':'bd')+'" style="padding:1px 6px;font-size:10.5px" data-k="'+esc(rawK)+'" onclick="event.stopPropagation();togHide3(this.dataset.k)">'+(isH?'Вернуть':'Скрыть')+'</button>';
  }else if(M3==='hid'||((allKs||[]).length&&allKs.every(function(x){return MRK.hidden.includes(x);}))){
    act='<button class="btn bg" style="padding:1px 6px;font-size:10.5px" data-ks="'+esc(JSON.stringify(allKs||[]))+'" onclick="event.stopPropagation();unhideGrp3(this.dataset.ks)">'+(multi?'Вернуть все':'Вернуть')+'</button>';
  }
  const pls=st?'':'<span style="color:#63b3ed;cursor:pointer;font-weight:700;font-size:12px;line-height:1;padding:0 5px;display:inline-flex;align-items:center;justify-content:center;border:1px dashed #2d3748;border-radius:4px" data-k="'+esc(rawK)+'" onclick="event.stopPropagation();openTagPop3(event,this.dataset.k)" title="Добавить или изменить тег">+</span>';
  const hasTags=(tids&&tids.length)||!st;
  const tagBox=hasTags?'<div style="display:flex;flex-wrap:wrap;gap:2px 3px;align-items:center">'+badgesHtml3(tids,st?'':esc(rawK))+pls+'</div>':'';
  const left='<div class="st-left" style="display:flex;align-items:center;gap:4px;flex-wrap:wrap;min-width:0;flex:1">'+tagBox+'</div>';
  const right='<div class="st-right" style="margin-left:auto;flex-shrink:0;display:flex;align-items:center;justify-content:flex-end;gap:5px">'+act+'</div>';
  return '<div style="display:flex;align-items:center;gap:4px;width:100%">'+left+right+'</div>';
}
function setGrpStyle3(tr,opn){
  const ic=tr.querySelector('.ico');
  if(ic)ic.textContent=opn?'▾':'▸';
  tr.style.background=opn?'#1b2432':'';
}
function mkSub3(it){
  const sr=document.createElement('tr'),rk=key3(it),au=it.author?'<div style="color:#b794f4;font-size:11px">Автор: '+esc(it.author)+'</div>':'';
  sr.className='sub open';sr.style.display='table-row';sr.style.background='#12161d';
  const kd=addonKind3(it);
  const kdBdg=kd===1?'<span class="pack" style="background:#2b6cb0;color:#ebf8ff;margin-right:0">РУС</span>':(kd===2?'<span class="pack" style="background:#553c9a;color:#e9d8fd;margin-right:0">МОД</span>':(kd===3?'<span class="pack" style="background:#2c7a7b;color:#e6fffa;margin-right:0">ГАЙД</span>':(kd===4?'<span class="pack" style="background:#0987a0;color:#e6fffa;margin-right:0">VR</span>':'')));
  const mmoBdg=(typeof isMmo3==='function'&&isMmo3(it))?'<span class="pack" style="background:#702459;color:#fed7e2;margin-right:0">MMO</span>':'';
  const pk=it.is_pack?'<span class="pack" style="margin-right:0">СБОРНИК</span>':'';
  const rBtns='<div style="display:flex;align-items:center;gap:4px;flex-shrink:0">'+mmoBdg+kdBdg+pk+rowLinks3(it)+cpBtn3(it.full_title,'Скопировать название')+'</div>';
  const tit='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px"><div>'+moveJunkEnd(it.full_title)+'</div>'+rBtns+'</div>';
  sr.innerHTML='<td style="padding:2px 6px 2px 22px;box-shadow:inset 3px 0 0 #3182ce;color:#e2e8f0">'+tit+'</td><td class="fldr" style="padding-top:2px;padding-bottom:2px" title="'+esc(it.folder_cat)+'">'+esc(it.folder_cat)+au+'</td><td style="padding-top:2px;padding-bottom:2px">'+stCell3(MRK.item_tags[rk]||[],rk,false,false)+'</td><td class="num" style="padding-top:2px;padding-bottom:2px">'+it.size+'</td><td class="num s" style="padding-top:2px;padding-bottom:2px">'+it.seeds+'</td><td class="num dl" style="padding-top:2px;padding-bottom:2px">'+it.downloads.toLocaleString()+'</td>';
  return sr;
}
function _parseFldrChips3(raw){
  const paths=String(raw||'').split(',').map(x=>x.trim()).filter(Boolean);
  const deep=[],plat=[];
  paths.forEach(p=>{
    const segs=p.split('>').map(x=>x.trim()).filter(Boolean);
    if(segs.length>=2&&!plat.includes(segs[1]))plat.push(segs[1]);
    let leaf=segs[segs.length-1]||'';
    const pm=leaf.match(/\(([^)]+)\)/);
    if(pm)leaf=pm[1].trim();
    if(leaf&&!deep.includes(leaf))deep.push(leaf);
  });
  return {deep,plat};
}
function _renderFldrTags3(td,sq){
  td.style.whiteSpace='normal';
  if(!td.dataset.rawCat){td.dataset.rawCat=td.getAttribute('title')||td.textContent||'';td.removeAttribute('title');}
  const rawCat=td.dataset.rawCat;
  const rv=sq?(REV_M.get(sq)||REV_M.get(normStmK(sq))):null;
  const stmTags=(rv&&Array.isArray(rv.tags))?rv.tags:[];
  const sig=(stmTags.length?'S:'+stmTags.join('|'):'F:'+rawCat);
  if(td.dataset.tgSig===sig)return;
  td.dataset.tgSig=sig;
  td.textContent='';
  const box=document.createElement('div');
  box.className='ftags-box';
  box.style.cssText='position:relative;display:flex;flex-wrap:wrap;gap:2px 3px;max-height:27px;overflow:hidden;padding-right:15px;align-items:center';
  td.appendChild(box);
  const mkChip=(txt,isStm)=>'<span style="background:'+(isStm?'#1a293a':'#1e2430')+';color:'+(isStm?'#66c0f4':'#cbd5e0')+';border:1px solid '+(isStm?'#2a475e':'#374151')+';border-radius:3px;padding:0 4px;font-size:9.5px;line-height:11px;white-space:nowrap">'+esc(txt)+'</span>';
  if(stmTags.length){
    box.innerHTML=stmTags.map(t=>mkChip(t,true)).join('');
    box.onmouseenter=()=>{if(typeof showStmTip==='function')showStmTip(box,'<b style="color:#66c0f4">Метки Steam:</b><br>'+stmTags.map(esc).join(', ')+'<div style="margin-top:5px;padding-top:4px;border-top:1px solid #2d3748;color:#8b95a5;font-size:11px">'+esc(rawCat)+'</div>');};
  }else{
    const {deep,plat}=_parseFldrChips3(rawCat);
    box.innerHTML=deep.map(t=>mkChip(t,false)).join('');
    if(plat.length){
      const extra=document.createElement('span');
      extra.innerHTML=mkChip(plat[0],false);
      const chipEl=extra.firstChild;
      box.appendChild(chipEl);
      if(box.scrollHeight>box.clientHeight+1)chipEl.remove();
    }
    box.onmouseenter=()=>{if(typeof showStmTip==='function')showStmTip(box,'<b style="color:#e2e8f0">Раздел трекера:</b><br>'+esc(rawCat));};
  }
  box.onmouseleave=()=>{if(typeof hideStmTip==='function')hideStmTip();};
  requestAnimationFrame(()=>{
    if(box.scrollHeight>box.clientHeight+1&&!box.querySelector('.ftags-more')){
      const d=document.createElement('span');
      d.className='ftags-more';
      d.textContent='...';
      d.style.cssText='position:absolute;right:0;bottom:0;background:#1a293a;color:#90cdf4;border:1px solid #2a475e;border-radius:3px;padding:0 3px;font-size:9.5px;line-height:11px;font-weight:700';
      box.appendChild(d);
    }
  });
}
function _moveStmToStatusCol3(){
  const tb=document.getElementById('tb3');
  if(!tb)return;
  const tbl=tb.closest('table');
  if(tbl){
    const ths=tbl.querySelectorAll('th'),hp=tbl.querySelector('#stm_tbl_hp');
    if(ths[0]&&hp&&!ths[0].contains(hp)){
      const res=ths[0].querySelector('.col-res');
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;padding-right:6px';
      const lbl=document.createElement('span');lbl.textContent='Игра / Ветка';
      wrap.append(lbl,hp);
      ths[0].textContent='';ths[0].appendChild(wrap);
      if(res)ths[0].appendChild(res);
    }
    ths.forEach(th=>{
      const tx=th.textContent.trim();
      if(tx==='Раздел')th.textContent='Метки';
      if(tx.startsWith('Статус')){
        const fl=th.querySelector('div');
        if(fl){fl.style.justifyContent='flex-end';fl.style.gap='8px';}
        else th.style.textAlign='right';
      }
    });
  }
  tb.querySelectorAll('tr.grp').forEach(tr=>{
    const tds=tr.children;
    if(tds.length<3)return;
    for(let i=0;i<tds.length;i++){tds[i].style.paddingTop='2px';tds[i].style.paddingBottom='2px';}
    const cp=tds[0].querySelector('button[data-cp]');
    const pk=tds[0].querySelector('.gbox .pack');
    if(pk&&cp){pk.style.marginRight='0';cp.before(pk);}
    if(cp&&!tds[0].querySelector('.mmo-bdg')){
      const gi=Number(tr.dataset.gi),g=(typeof GPS3!=='undefined'&&GPS3[gi])||null;
      const hasMmo=g?g.items.some(isMmo3):isMmo3({folder_cat:tds[1].title||tds[1].textContent,full_title:tds[0].textContent});
      if(hasMmo){
        const sp=document.createElement('span');
        sp.className='pack mmo-bdg';
        sp.style.cssText='background:#702459;color:#fed7e2;margin-right:0';
        sp.textContent='MMO';
        cp.before(sp);
      }
    }
    const rq=tds[0].querySelector('span[data-rq]')||tds[2].querySelector('span[data-rq]');
    _renderFldrTags3(tds[1],rq?rq.dataset.rq:'');
    const btn=tds[0].querySelector('button[data-sq]');
    if(!btn)return;
    const dst=tds[2].querySelector('.st-right')||tds[2];
    if(rq)dst.prepend(rq);
    if(rq)rq.after(btn);else dst.prepend(btn);
  });
}
setTimeout(()=>{
  const tb=document.getElementById('tb3');
  if(tb)new MutationObserver(_moveStmToStatusCol3).observe(tb,{childList:true});
  _moveStmToStatusCol3();
  setInterval(_moveStmToStatusCol3,900);
},80);
// === END BLOCK: helpers_tbl_status ===

// === BLOCK: render ===
let ORD3=new Map(),OPEN_UI3=new Map(),GPS3=[],TM3=new Map(),WS3=0,WE3=0,SCR_T3=null,SDIR3=-1;
const _RM3={x:'10',ix:'9',viii:'8',vii:'7',vi:'6',v:'5',iv:'4',iii:'3',ii:'2'};
const RX_RM3=new RegExp('\\b(viii|vii|vi|iv|iii|ii|ix|x|v)\\b','g'),RX_IVX3=new RegExp('[IVX]{2,}');
const normNumStr3=s=>String(s||'').toLowerCase().replace(RX_RM3,m=>_RM3[m]||m);
const baseBr3=b=>String(b||'').split(' | ')[0].split(' / ')[0].trim();
const normKey3=s=>norm(normNumStr3(baseBr3(s)));
function paintColHdr3(){
  const sk=(document.getElementById('s3')||{}).value||'seeds';
  [['lbl_sz3','size_mb','Размер'],['lbl_sd3','seeds','Сиды'],['lbl_dl3','downloads','Скачано']].forEach(([id,col,txt])=>{
    const el=document.getElementById(id);
    if(!el)return;
    const act=sk===col;
    el.style.color=act?'#63b3ed':'';
    el.textContent=act?(txt+(SDIR3>0?' ▲':' ▼')):txt;
  });
}
function onSelSort3(v){
  SDIR3=-1;
  try{localStorage.setItem('rt_sort3',v);localStorage.setItem('rt_sdir3','-1');}catch(e){}
  render3(true);
}
function togColSort3(col){
  const sel=document.getElementById('s3');
  if(!sel)return;
  if(sel.value===col)SDIR3=SDIR3<0?1:-1;
  else{sel.value=col;SDIR3=-1;}
  try{localStorage.setItem('rt_sort3',sel.value);localStorage.setItem('rt_sdir3',String(SDIR3));}catch(e){}
  render3(true);
}
function ak3(it){
  const f=((it.folder_cat||'')+' '+(it.full_title||'')).toLowerCase();
  if(f.includes('русификатор'))return 1;
  if(f.includes('модификац')||f.includes('моды'))return 2;
  if(f.includes('руководств')||f.includes('патч'))return 3;
  return 0;
}
function makeTr3(g,ix){
  const tr=document.createElement('tr');
  tr.className='grp';tr.dataset.gi=ix;tr.style.cursor='pointer';
  const tot=TM3.get(g.key)||g.items.length,ok=M3+':'+g.key,mlt=tot>1,opn=OPEN3.has(ok);
  const inh=[...new Set(g.items.flatMap(i=>MRK.item_tags[key3(i)]||[]))],it0=g.items[0],rk0=key3(it0);
  const mc=g.items.length-g.addCnt,at=g.addCnt>0?' + '+g.addCnt+' доп.':'';
  const bdg=g.items.length<tot?(mc+' из '+tot+' вар.'+at):(mc+' вар.'+at);
  const pk0=!mlt&&it0.is_pack?'<span class="pack">СБОРНИК</span>':'';
  const tMain=mlt?'<div class="gbox"><span class="ico">'+(opn?'▾':'▸')+'</span><b style="color:#fff">'+esc(g.title)+'</b><span class="badge">'+bdg+'</span></div>':'<div class="gbox"><span class="ico">'+(opn?'▾':'▸')+'</span>'+pk0+'<b style="color:#e2e8f0">'+esc(g.title)+'</b></div>';
  const sq=cleanStm(g.title),rv=REV_M.get(sq)||REV_M.get(normStmK(sq));
  const rs=isGameCat(g.folders)?'<span data-rq="'+esc(sq)+'" onclick="event.stopPropagation();openStmPop(this.dataset.rq)">'+(rv?fmtRevInline(rv):'')+'</span>':'';
  const acts='<div style="display:flex;align-items:center;gap:4px;flex-shrink:0">'+rs+actPair3(mlt?g.title:it0.full_title,g.title,'Копировать',g.folders)+'</div>';
  tr.innerHTML='<td><div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'+tMain+acts+'</div></td><td class="fldr" title="'+esc(g.folders)+'">'+esc(g.folders)+'</td><td>'+stCell3(inh,rk0,mlt,true,g.items.map(key3))+'</td><td class="num">'+((SUM_SZ3&&mc>1)?fmtSz3(g.size_mb):it0.size)+'</td><td class="num s">'+g.seeds+'</td><td class="num dl">'+g.downloads.toLocaleString()+'</td>';
  setGrpStyle3(tr,opn);
  let sb=opn?g.items.map(mkSub3):null;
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
  return {tr:tr,sb:sb};
}
function paintWin3(s,e,keepPos){
  const tb=document.getElementById('tb3');
  if(!tb)return;
  let ai=-1,at=0;
  if(keepPos){
    for(const r of tb.querySelectorAll('tr.grp')){
      const rc=r.getBoundingClientRect();
      if(rc.bottom>80){ai=Number(r.dataset.gi);at=rc.top;break;}
    }
  }
  WS3=Math.max(0,s);WE3=Math.min(GPS3.length,e);OPEN_UI3.clear();
  const fg=document.createDocumentFragment();
  if(WS3>0){
    const topR=document.createElement('tr');
    topR.innerHTML='<td colspan="6" style="text-align:center;padding:7px;background:#1a222d;color:#63b3ed;font-size:12px;border-bottom:1px solid #2d3748;cursor:pointer">▲ Сверху осталось: <b>'+WS3.toLocaleString()+'</b> веток (подгружается при прокрутке вверх или нажмите сюда)</td>';
    topR.onclick=()=>{const ns=Math.max(0,WS3-100);paintWin3(ns,Math.min(GPS3.length,ns+480),true);};
    fg.appendChild(topR);
  }
  for(let i=WS3;i<WE3;i++){
    const o=makeTr3(GPS3[i],i);
    fg.appendChild(o.tr);
    if(o.sb)o.sb.forEach(sr=>fg.appendChild(sr));
  }
  const leftDn=GPS3.length-WE3;
  if(leftDn>0){
    const botR=document.createElement('tr');
    botR.innerHTML='<td colspan="6" style="text-align:center;padding:7px;background:#1a222d;color:#63b3ed;font-size:12px;border-top:1px solid #2d3748;cursor:pointer">↓ Показано <b>'+(WS3+1).toLocaleString()+'–'+WE3.toLocaleString()+'</b> из '+GPS3.length.toLocaleString()+' • Внизу осталось: <b>'+leftDn.toLocaleString()+'</b> веток</td>';
    botR.onclick=()=>{const ne=Math.min(GPS3.length,WE3+100);paintWin3(Math.max(0,ne-480),ne,true);};
    fg.appendChild(botR);
  }
  tb.innerHTML='';tb.appendChild(fg);
  if(keepPos&&ai>=WS3&&ai<WE3){
    const nr=tb.querySelector('tr.grp[data-gi="'+ai+'"]');
    if(nr)window.scrollBy(0,nr.getBoundingClientRect().top-at);
  }
  schedRevVis();
}
function jumpWin3(dir){
  if(!GPS3.length)return;
  OPEN3.clear();
  if(dir==='top'){paintWin3(0,Math.min(GPS3.length,300),false);window.scrollTo(0,0);return;}
  if(dir==='bot'){const s=Math.max(0,GPS3.length-300);paintWin3(s,GPS3.length,false);window.scrollTo(0,document.body.scrollHeight);return;}
  const ns=Math.max(0,Math.min(Math.max(0,GPS3.length-300),WS3+Number(dir||0)));
  paintWin3(ns,Math.min(GPS3.length,ns+350),false);
  window.scrollTo(0,110);
}
function checkScroll3(now){
  const v3=document.getElementById('v3'),tb=document.getElementById('tb3');
  if(!v3||v3.style.display==='none'||!tb||!GPS3.length||OPEN3.size)return;
  if(!now){if(!SCR_T3)SCR_T3=setTimeout(()=>{SCR_T3=null;checkScroll3(true);},90);return;}
  let vi=-1;
  for(const r of tb.querySelectorAll('tr.grp')){
    if(r.getBoundingClientRect().bottom>120){vi=Number(r.dataset.gi);break;}
  }
  if(vi<0)return;
  if(WE3<GPS3.length&&WE3-vi<130){
    const ne=Math.min(GPS3.length,WE3+100);
    paintWin3(Math.max(0,ne-480),ne,true);
  }else if(WS3>0&&vi-WS3<130){
    const ns=Math.max(0,WS3-100);
    paintWin3(ns,Math.min(GPS3.length,ns+480),true);
  }
}
function filterItems3(qw){
  const hSet=new Set(MRK.hidden);
  let cS=0,cH=0,cT=0;TM3=new Map();
  RAW.forEach(x=>{
    const bs=(x.branches&&x.branches.length)?x.branches:[x.name],seenK=new Set();
    bs.forEach(b=>{const k=normKey3(b);if(k&&!seenK.has(k)){seenK.add(k);TM3.set(k,(TM3.get(k)||0)+1);}});
  });
  const flt=RAW.filter(x=>{
    const k=key3(x),isH=hSet.has(k),hasT=(MRK.item_tags[k]||[]).length>0;
    if(isH)cH++;else cS++;
    if(hasT)cT++;
    if((M3==='show'&&isH)||(M3==='hid'&&!isH)||(M3==='tag'&&!hasT)||(TF3&&!(MRK.item_tags[k]||[]).includes(TF3)))return false;
    const hay=normNumStr3(x.full_title+' '+(x.branches||[]).join(' ')+' '+x.folder_cat+' '+(x.author||''));
    return !qw.length||qw.every(w=>hay.includes(w));
  });
  return {flt:flt,cS:cS,cH:cH,cT:cT};
}
function buildGroups3(flt,sk,iCmp){
  const map=new Map();
  flt.forEach(x=>{
    const bs=(x.branches&&x.branches.length)?x.branches:[x.name],seenK=new Set();
    bs.forEach(b=>{
      const bt=baseBr3(b),k=normKey3(bt);
      if(k&&!seenK.has(k)){
        seenK.add(k);
        if(!map.has(k))map.set(k,{key:k,title:bt,items:[]});
        const g=map.get(k);
        if(!ak3(x)&&RX_IVX3.test(bt))g.title=bt;
        g.items.push(x);
      }
    });
  });
  return [...map.values()].map(g=>{
    g.items.sort(iCmp);
    const mi=g.items.filter(i=>!ak3(i)),bi=mi.length?mi:g.items;
    g.seeds=SUM_SD3?bi.reduce((s,i)=>s+i.seeds,0):(sk==='seeds'&&SDIR3>0?Math.min(...bi.map(i=>i.seeds)):Math.max(...bi.map(i=>i.seeds)));
    g.downloads=SUM_DL3?bi.reduce((s,i)=>s+i.downloads,0):(bi[0]?.downloads||0);
    g.size_mb=SUM_SZ3?bi.reduce((s,i)=>s+i.size_mb,0):(sk==='size_mb'&&SDIR3>0?Math.min(...bi.map(i=>i.size_mb)):Math.max(...bi.map(i=>i.size_mb)));
    g.folders=[...new Set(bi.map(i=>i.folder_cat))].join(', ');
    g.addCnt=g.items.length-mi.length;
    const st=getStmStat3(g.title,g.folders);g.stm_pct=st[0];g.stm_cnt=st[1];
    return g;
  }).filter(g=>!STM_ONLY3||passStmFlt3(g.title,g.folders));
}
function render3(rst){
  if(rst){ORD3.clear();OPEN3.clear();WS3=0;WE3=300;}
  const $3=id=>document.getElementById(id),sy=rst?0:window.scrollY;
  if(!ORD3.size){try{const sd=Number(localStorage.getItem('rt_sdir3'));if(sd===1||sd===-1)SDIR3=sd;}catch(e){}}
  paintColHdr3();
  const qw=normNumStr3($3('q3').value).split(' ').filter(Boolean);
  const res=filterItems3(qw);
  $3('c3_show').textContent=res.cS;$3('c3_hid').textContent=res.cH;$3('c3_tag').textContent=res.cT;
  const sk=$3('s3').value,isStm=sk.startsWith('stm_');
  const iCmp=(a,b)=>(ak3(a)-ak3(b))||(sk==='name'?(a.title||a.full_title).localeCompare(b.title||b.full_title):(isStm?(b.seeds-a.seeds):((a[sk]-b[sk])*SDIR3)));
  GPS3=buildGroups3(res.flt,sk,iCmp);
  const gCmp=(a,b)=>(sk==='stm_pct')?((b.stm_pct-a.stm_pct)||(b.stm_cnt-a.stm_cnt)||(b.seeds-a.seeds)):((sk==='stm_cnt')?((b.stm_cnt-a.stm_cnt)||(b.stm_pct-a.stm_pct)||(b.seeds-a.seeds)):iCmp(a,b));
  if(!ORD3.size){GPS3.sort(gCmp);GPS3.forEach((g,i)=>ORD3.set(g.key,i));}
  else{GPS3.sort((a,b)=>(ORD3.has(a.key)?ORD3.get(a.key):999999)-(ORD3.has(b.key)?ORD3.get(b.key):999999));}
  $3('st3').textContent='Веток: '+GPS3.length+' (сборок: '+res.flt.length+')';
  paintWin3(WS3,Math.max(WS3+300,WE3),false);
  if(rst)window.scrollTo(0,0);else window.scrollTo(0,sy);
}
// === END BLOCK: render ===
"""

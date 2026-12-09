# BUILD: v1.1-add-chain-and-provides-markers | DATE: 2026-12-09 15:55
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_1_3_v11_adds_chain_and_provides_headers_u8) — Adds CHAIN (2/6: 3_ui_tab3_0.py <-> 3_ui_tab3_2.py) and PROVIDES markers to 3_ui_tab3_1.py
# CHAIN: 3_ui_tab3.py [2/6] | PREV: 3_ui_tab3_0.py | NEXT: 3_ui_tab3_2.py
# REQUIRES: MRK, TF3, MAX_TAGS3, fmtTag3, togItemTag3, saveMarks3, renderTagBar3, render3, esc | PROVIDES: mkBox3, openTagPop3, moveTag3, openTagDlg3, addTag3, openSaveDlg3, openLoadDlg3

JS_PART = r"""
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
"""

# BUILD: v1.3-add-chain-and-provides-markers | DATE: 2026-12-09 15:54
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_0_3_v13_adds_chain_and_provides_headers_u8) — Adds CHAIN (1/6 -> 3_ui_tab3_1.py) and PROVIDES markers to 3_ui_tab3_0.py
# CHAIN: 3_ui_tab3.py [1/6] | PREV: none | NEXT: 3_ui_tab3_1.py
# REQUIRES: isGameCat, cleanStm, normStmK, REV_M, esc, render3 | PROVIDES: MRK, M3, TF3, OPEN3, key3, initTab3, renderTagBar3, badgesHtml3, togHide3, unhideGrp3, togItemTag3, setM3, togSumCol3, togStmOnly3

JS_PART = r"""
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
"""

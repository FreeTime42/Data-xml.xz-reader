# BUILD: v1.7-show-pack-badge-on-multi-variant-branch | DATE: 2026-12-11 12:59
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_4_3_v17_pack_badge_multi_branch_u8) — Renders СБОРНИК badge on branch rows whenever it0.is_pack is true (including multi-variant Hidden Object series)
# CHAIN: 3_ui_tab3.py [5/6] | PREV: 3_ui_tab3_3.py | NEXT: 3_ui_tab3_5.py
# REQUIRES: MRK, M3, OPEN3, key3, isGameCat, cleanStm, normStmK, REV_M, fmtRevInline, actPair3, stCell3, SUM_SZ3, fmtSz3, setGrpStyle3, mkSub3, addonKind3, esc, norm, render3 | PROVIDES: ORD3, OPEN_UI3, GPS3, TM3, WS3, WE3, SCR_T3, SDIR3, RX_IVX3, normNumStr3, baseBr3, normKey3, paintColHdr3, onSelSort3, togColSort3, ak3, makeTr3

JS_PART = r"""
let ORD3=new Map(),OPEN_UI3=new Map(),GPS3=[],TM3=new Map(),WS3=0,WE3=0,SCR_T3=null,SDIR3=-1;
const _RM3={x:'10',ix:'9',viii:'8',vii:'7',vi:'6',v:'5',iv:'4',iii:'3',ii:'2'};
const RX_RM3=new RegExp('\\b(viii|vii|vi|iv|iii|ii|ix|x|v)\\b','g'),RX_IVX3=new RegExp('[IVX]{2,}');
const normNumStr3=s=>String(s||'').toLowerCase().replace(RX_RM3,m=>_RM3[m]||m);
const baseBr3=b=>String(b||'').split(' | ')[0].split(' / ')[0].trim();
const normKey3=s=>norm(normNumStr3(baseBr3(s)));
const isMiscCat3=c=>{const s=String(c||'').toLowerCase();return s.includes('прочее для windows-игр')||s.includes('моды, дополнения');};
function statusTagsBdg3(it){
  const t=String((it&&it.full_title)||'');let h='';
  if(/\[\s*(?:Некондиционная\s+раздача)\s*\]/i.test(t))h+='<span class="pack" style="background:#742a2a;color:#fed7d7;border:1px solid #c53030">НЕК.Р.</span>';
  if(/\[\s*(?:Демоверсия|Demo)\s*\]/i.test(t))h+='<span class="pack" style="background:#234e52;color:#b2f5ea;border:1px solid #319795">ДЕМО</span>';
  if(/\[\s*(?:В\s+разработке|Early\s+Access|Ранний\s+доступ)\s*\]/i.test(t))h+='<span class="pack" style="background:#744210;color:#fefcbf;border:1px solid #b7791f">В РАЗРАБОТКЕ</span>';
  return h;
}
function paintColHdr3(){
  const sk=(document.getElementById('s3')||{}).value||'seeds';
  [['lbl_sz3','size_mb','Размер'],['lbl_sd3','seeds','Сиды'],['lbl_dl3','downloads','Скачано']].forEach(([id,col,txt])=>{
    const el=document.getElementById(id);if(!el)return;
    const act=sk===col;el.style.color=act?'#63b3ed':'';el.textContent=act?(txt+(SDIR3>0?' ▲':' ▼')):txt;
  });
}
function onSelSort3(v){SDIR3=-1;try{localStorage.setItem('rt_sort3',v);localStorage.setItem('rt_sdir3','-1');}catch(e){}render3(true);}
function togColSort3(col){
  const sel=document.getElementById('s3');if(!sel)return;
  if(sel.value===col)SDIR3=SDIR3<0?1:-1;else{sel.value=col;SDIR3=-1;}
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
function singleKindBdg3(it){
  const kd=typeof addonKind3==='function'?addonKind3(it):0;
  if(kd===1)return '<span class="pack" style="background:#2b6cb0;color:#ebf8ff">РУС</span>';
  if(kd===2)return '<span class="pack" style="background:#553c9a;color:#e9d8fd">МОД</span>';
  if(kd===3)return '<span class="pack" style="background:#2c7a7b;color:#e6fffa">ГАЙД</span>';
  if(kd===4)return '<span class="pack" style="background:#0987a0;color:#e6fffa">VR</span>';
  if(isMiscCat3(it.folder_cat))return '<span class="pack" style="background:#553c9a;color:#e9d8fd">МОД</span>';
  return '';
}
function makeTr3(g,ix){
  const tr=document.createElement('tr');tr.className='grp';tr.dataset.gi=ix;tr.style.cursor='pointer';
  const tot=TM3.get(g.key)||g.items.length,ok=M3+':'+g.key,mlt=tot>1,opn=OPEN3.has(ok);
  const inh=[...new Set(g.items.flatMap(i=>MRK.item_tags[key3(i)]||[]))],it0=g.items[0],rk0=key3(it0);
  const mc=g.items.length-g.addCnt,at=g.addCnt>0?' + '+g.addCnt+' доп.':'';
  const bdg=g.items.length<tot?(mc+' из '+tot+' вар.'+at):(mc+' вар.'+at);
  const isAd=mc===0&&g.addCnt>0;
  const stBdg=!mlt?statusTagsBdg3(it0):'';
  const kd0=!mlt?singleKindBdg3(it0):'';
  const allPk=it0.is_pack&&g.items.every(x=>x.is_pack);
  const pk0=(isAd?'<span class="pack" style="background:#553c9a;color:#e9d8fd">АДДОН</span>':(allPk?'<span class="pack">СБОРНИК</span>':''))+kd0+stBdg;
  const tMain=mlt?'<div class="gbox"><span class="ico">'+(opn?'▾':'▸')+'</span>'+pk0+'<b style="color:#fff">'+esc(g.title)+'</b><span class="badge">'+bdg+'</span></div>':'<div class="gbox"><span class="ico">'+(opn?'▾':'▸')+'</span>'+pk0+'<b style="color:#e2e8f0">'+esc(g.title)+'</b></div>';
  const sq=cleanStm(g.title),rv=REV_M.get(sq)||REV_M.get(normStmK(sq));
  const rs=isGameCat(g.folders)?'<span data-rq="'+esc(sq)+'" onclick="event.stopPropagation();openStmPop(this.dataset.rq)">'+(rv?fmtRevInline(rv):'')+'</span>':'';
  const acts='<div style="display:flex;align-items:center;gap:4px;flex-shrink:0">'+rs+actPair3(mlt?g.title:it0.full_title,g.title,'Копировать',g.folders)+'</div>';
  tr.innerHTML='<td><div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'+tMain+acts+'</div></td><td class="fldr" title="'+esc(g.folders)+'">'+esc(g.folders)+'</td><td>'+stCell3(inh,rk0,mlt,true,g.items.map(key3))+'</td><td class="num">'+((SUM_SZ3&&mc>1)?fmtSz3(g.size_mb):it0.size)+'</td><td class="num s">'+g.seeds+'</td><td class="num dl">'+g.downloads.toLocaleString()+'</td>';
  setGrpStyle3(tr,opn);
  let sb=opn?g.items.map(mkSub3):null;if(opn)OPEN_UI3.set(ok,{tr:tr,sb:sb});
  tr.onclick=()=>{
    if(OPEN3.has(ok)){OPEN3.delete(ok);OPEN_UI3.delete(ok);setGrpStyle3(tr,false);if(sb)sb.forEach(s=>{s.className='sub';s.style.display='none';});}
    else{
      while(OPEN3.size>=3){const fk=[...OPEN3][0];OPEN3.delete(fk);const ou=OPEN_UI3.get(fk);if(ou){setGrpStyle3(ou.tr,false);if(ou.sb)ou.sb.forEach(s=>{s.className='sub';s.style.display='none';});OPEN_UI3.delete(fk);}}
      OPEN3.add(ok);setGrpStyle3(tr,true);
      if(!sb){sb=g.items.map(mkSub3);sb.slice().reverse().forEach(sr=>tr.after(sr));}else sb.forEach(s=>{s.className='sub open';s.style.display='table-row';});
      OPEN_UI3.set(ok,{tr:tr,sb:sb});
    }
  };
  return {tr:tr,sb:sb};
}
"""

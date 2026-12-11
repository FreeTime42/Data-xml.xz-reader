# BUILD: v2.0-standard-core-branch-grouping | DATE: 2026-12-11 12:25
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_5_3_v20_standard_core_branch_grouping_u8) — Groups releases by normalized game core key (unifying Roman+Arabic numerals like II (2) and bilingual slashes) while preserving editions as separate branches
# CHAIN: 3_ui_tab3.py [6/6] | PREV: 3_ui_tab3_4.py | NEXT: none
# REQUIRES: ORD3, OPEN_UI3, GPS3, TM3, WS3, WE3, SCR_T3, SDIR3, RX_IVX3, normNumStr3, baseBr3, normKey3, paintColHdr3, ak3, makeTr3, MRK, M3, TF3, OPEN3, key3, SUM_SD3, SUM_DL3, SUM_SZ3, getStmStat3, STM_ONLY3, passStmFlt3, RAW, schedRevVis, isGameCat, cleanStm, normStmK, REV_M | PROVIDES: paintWin3, jumpWin3, checkScroll3, filterItems3, buildGroups3, render3

JS_PART = r"""
let _BGQ_T3=null,_BGQ_SIG3='';
const coreKey3=s=>{
  let t=baseBr3(s).replace(/['\u2019`]/g,'');
  t=t.replace(/\b(X|IX|VIII|VII|VI|V|IV|III|II)\s*\(\d+\)/gi,'$1');
  return normKey3(t);
};
function syncBgQueue3(sk){
  if(_BGQ_T3)clearTimeout(_BGQ_T3);
  _BGQ_T3=setTimeout(()=>{
    const cand=[];
    for(const g of GPS3){
      if(!isGameCat(g.folders))continue;
      const sq=cleanStm(g.title),nk=normStmK(sq);
      if(!sq||!nk)continue;
      if(typeof REV_M!=='undefined'&&(REV_M.has(sq)||REV_M.has(nk)))continue;
      cand.push(g.title);
      if(cand.length>=15)break;
    }
    const sig=sk+':'+SDIR3+':'+cand.length+':'+(cand[0]||'')+':'+(cand[cand.length-1]||'');
    if(sig===_BGQ_SIG3)return;
    _BGQ_SIG3=sig;
    const u=['','api','steam_bg_q'].join(String.fromCharCode(47));
    fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:cand,sort_by:sk,sort_dir:SDIR3})}).catch(()=>{});
  },450);
}
function paintWin3(s,e,keepPos){
  const tb=document.getElementById('tb3');if(!tb)return;
  let ai=-1,at=0;
  if(keepPos)for(const r of tb.querySelectorAll('tr.grp')){const rc=r.getBoundingClientRect();if(rc.bottom>80){ai=Number(r.dataset.gi);at=rc.top;break;}}
  WS3=Math.max(0,s);WE3=Math.min(GPS3.length,e);OPEN_UI3.clear();
  const fg=document.createDocumentFragment();
  if(WS3>0){const topR=document.createElement('tr');topR.innerHTML='<td colspan="6" style="text-align:center;padding:6px;background:#1a222d;color:#63b3ed;font-size:12px;cursor:pointer">▲ Сверху: <b>'+WS3+'</b></td>';topR.onclick=()=>{const ns=Math.max(0,WS3-100);paintWin3(ns,Math.min(GPS3.length,ns+480),true);};fg.appendChild(topR);}
  for(let i=WS3;i<WE3;i++){const o=makeTr3(GPS3[i],i);fg.appendChild(o.tr);if(o.sb)o.sb.forEach(sr=>fg.appendChild(sr));}
  const leftDn=GPS3.length-WE3;
  if(leftDn>0){const botR=document.createElement('tr');botR.innerHTML='<td colspan="6" style="text-align:center;padding:6px;background:#1a222d;color:#63b3ed;font-size:12px;cursor:pointer">↓ <b>'+(WS3+1)+'–'+WE3+'</b> / '+GPS3.length+' • Внизу: <b>'+leftDn+'</b></td>';botR.onclick=()=>{const ne=Math.min(GPS3.length,WE3+100);paintWin3(Math.max(0,ne-480),ne,true);};fg.appendChild(botR);}
  tb.innerHTML='';tb.appendChild(fg);
  if(keepPos&&ai>=WS3&&ai<WE3){const nr=tb.querySelector('tr.grp[data-gi="'+ai+'"]');if(nr)window.scrollBy(0,nr.getBoundingClientRect().top-at);}
  schedRevVis();
}
function jumpWin3(dir){
  if(!GPS3.length)return;OPEN3.clear();
  if(dir==='top'){paintWin3(0,Math.min(GPS3.length,300),false);window.scrollTo(0,0);return;}
  if(dir==='bot'){const s=Math.max(0,GPS3.length-300);paintWin3(s,GPS3.length,false);window.scrollTo(0,document.body.scrollHeight);return;}
  const ns=Math.max(0,Math.min(Math.max(0,GPS3.length-300),WS3+Number(dir||0)));paintWin3(ns,Math.min(GPS3.length,ns+350),false);window.scrollTo(0,110);
}
function checkScroll3(now){
  const v3=document.getElementById('v3'),tb=document.getElementById('tb3');
  if(!v3||v3.style.display==='none'||!tb||!GPS3.length||OPEN3.size)return;
  if(!now){if(!SCR_T3)SCR_T3=setTimeout(()=>{SCR_T3=null;checkScroll3(true);},90);return;}
  let vi=-1;for(const r of tb.querySelectorAll('tr.grp'))if(r.getBoundingClientRect().bottom>120){vi=Number(r.dataset.gi);break;}
  if(vi<0)return;
  if(WE3<GPS3.length&&WE3-vi<130){const ne=Math.min(GPS3.length,WE3+100);paintWin3(Math.max(0,ne-480),ne,true);}
  else if(WS3>0&&vi-WS3<130){const ns=Math.max(0,WS3-100);paintWin3(ns,Math.min(GPS3.length,ns+480),true);}
}
function filterItems3(qw){
  const hSet=new Set(MRK.hidden);let cS=0,cH=0,cT=0;TM3=new Map();
  RAW.forEach(x=>{
    const bt=(x.branches&&x.branches[0])||x.name||x.full_title;
    const gk=coreKey3(bt)||key3(x);
    TM3.set(gk,(TM3.get(gk)||0)+1);
  });
  const flt=RAW.filter(x=>{
    const k=key3(x),isH=hSet.has(k),hasT=(MRK.item_tags[k]||[]).length>0;
    if(isH)cH++;else cS++;if(hasT)cT++;
    if((M3==='show'&&isH)||(M3==='hid'&&!isH)||(M3==='tag'&&!hasT)||(TF3&&!(MRK.item_tags[k]||[]).includes(TF3)))return false;
    const hay=normNumStr3(x.full_title+' '+(x.branches||[]).join(' ')+' '+x.folder_cat+' '+(x.author||''));
    return !qw.length||qw.every(w=>hay.includes(w));
  });
  return {flt:flt,cS:cS,cH:cH,cT:cT};
}
function buildGroups3(flt,sk,iCmp){
  const mp=new Map();
  for(const x of flt){
    const bt=(x.branches&&x.branches[0])||x.name||x.full_title;
    const gk=coreKey3(bt)||key3(x);
    let g=mp.get(gk);
    if(!g){g={key:gk,title:bt,items:[],seeds:0,downloads:0,size_mb:0,folders:new Set(),addCnt:0,stm_pct:-1,stm_cnt:-1};mp.set(gk,g);}
    g.items.push(x);
    g.seeds+=Number(x.seeds)||0;
    g.downloads+=Number(x.downloads)||0;
    g.size_mb+=Number(x.size_mb)||0;
    if(x.folder_cat)g.folders.add(x.folder_cat);
  }
  const out=[];
  for(const g of mp.values()){
    g.items.sort(iCmp);
    const best=(g.items.find(x=>!x.is_pack&&!/\[\s*(?:Некондиционная|Демоверсия|Demo|В\s+разработке)/i.test(x.full_title||''))||g.items[0]);
    g.title=(best.branches&&best.branches[0])||best.name||g.title;
    g.folders=[...g.folders].join(', ');
    const st=getStmStat3(g.title,g.folders);
    g.stm_pct=st[0];g.stm_cnt=st[1];
    if(!STM_ONLY3||passStmFlt3(g.title,g.folders))out.push(g);
  }
  return out;
}
function render3(rst){
  if(rst){ORD3.clear();OPEN3.clear();WS3=0;WE3=300;}
  const $3=id=>document.getElementById(id),sy=rst?0:window.scrollY;
  if(!ORD3.size){try{const sd=Number(localStorage.getItem('rt_sdir3'));if(sd===1||sd===-1)SDIR3=sd;}catch(e){}}
  paintColHdr3();
  const qw=normNumStr3($3('q3').value).split(' ').filter(Boolean),res=filterItems3(qw);
  $3('c3_show').textContent=res.cS;$3('c3_hid').textContent=res.cH;$3('c3_tag').textContent=res.cT;
  const sk=$3('s3').value,isStm=sk.startsWith('stm_');
  const iCmp=(a,b)=>(ak3(a)-ak3(b))||(sk==='name'?(a.title||a.full_title).localeCompare(b.title||b.full_title):(isStm?(b.seeds-a.seeds):((a[sk]-b[sk])*SDIR3)));
  GPS3=buildGroups3(res.flt,sk,iCmp);
  const gCmp=(a,b)=>(sk==='stm_pct')?((b.stm_pct-a.stm_pct)||(b.stm_cnt-a.stm_cnt)||(b.seeds-a.seeds)):((sk==='stm_cnt')?((b.stm_cnt-a.stm_cnt)||(b.stm_pct-a.stm_pct)||(b.seeds-a.seeds)):iCmp(a,b));
  if(!ORD3.size){GPS3.sort(gCmp);GPS3.forEach((g,i)=>ORD3.set(g.key,i));}
  else{GPS3.sort((a,b)=>(ORD3.has(a.key)?ORD3.get(a.key):999999)-(ORD3.has(b.key)?ORD3.get(b.key):999999));}
  $3('st3').textContent='Веток: '+GPS3.length+' (сборок: '+res.flt.length+')';
  paintWin3(WS3,Math.max(WS3+300,WE3),false);
  syncBgQueue3(sk);
  if(rst)window.scrollTo(0,0);else window.scrollTo(0,sy);
}
"""

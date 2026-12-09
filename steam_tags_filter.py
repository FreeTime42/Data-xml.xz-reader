# BUILD: v1.2-split-dict-and-ui-blocks | DATE: 2026-12-09 23:35
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_tags_filter_v12_splits_into_dict_and_ui_blocks_u8) — Splits steam_tags_filter.py into dict and ui blocks so each block patch stays strictly under 4.5 KB

JS = (
# === BLOCK: dict ===
r"""
let STM_TAG_Q='',STM_TAGS_ALL=[],STM_TAG_ASC=false;
const _SKIP_FLDR=new Set(['для некондиционных раздач','новинки','игры для windows','антологии и сборники игр']);
const _CANON_TAG={
  'аркада':'Аркады','аркады':'Аркады',
  'симулятор':'Симуляторы','симуляторы':'Симуляторы',
  'приключение':'Приключения и квесты','приключения и квесты':'Приключения и квесты',
  'ролевая игра':'Ролевые игры','ролевые игры':'Ролевые игры',
  'визуальная новелла':'Визуальные новеллы','визуальные новеллы':'Визуальные новеллы',
  'головоломка':'Логические игры','логические игры':'Логические игры',
  'экшен':'Экшены','экшены':'Экшены',
  'стратегия':'Стратегии','стратегии':'Стратегии',
  'хоррор':'Хорроры','хорроры':'Хорроры',
  'пошаговая стратегия':'Пошаговые стратегии','пошаговые стратегии':'Пошаговые стратегии',
  'файтинг':'Файтинги','файтинги':'Файтинги'
};
const _TAG_EQ={
  'аркады':['аркада','аркады'],
  'симуляторы':['симулятор','симуляторы'],
  'приключения и квесты':['приключение','приключения и квесты'],
  'ролевые игры':['ролевая игра','ролевые игры'],
  'визуальные новеллы':['визуальная новелла','визуальные новеллы'],
  'логические игры':['головоломка','логические игры'],
  'экшены':['экшен','экшены','экшены от первого лица','экшены от третьего лица'],
  'стратегии':['стратегия','стратегии','стратегии в реальном времени','пошаговые стратегии'],
  'хорроры':['хоррор','хорроры'],
  'пошаговые стратегии':['пошаговая стратегия','пошаговые стратегии'],
  'файтинги':['файтинг','файтинги']
};
function _canonTag3(raw){
  const s=String(raw||'').trim();
  if(!s)return '';
  const k=s.toLowerCase();
  if(_SKIP_FLDR.has(k))return '';
  return _CANON_TAG[k]||s;
}
function _tagForms3(q){
  const c=_canonTag3(q).toLowerCase(),k=String(q||'').trim().toLowerCase();
  return _TAG_EQ[c]||_TAG_EQ[k]||[k];
}
"""
# === END BLOCK: dict ===
+
# === BLOCK: ui ===
# BUILD: v1.3-unified-tag-counts-and-filter-ui | DATE: 2026-12-09 23:38
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_tags_filter_v13_implements_unified_ui_block_u8) — Implements unified unique-game tag counting across RAW/REV_M and equivalent filtering in steam_tags_filter.py ui block

r"""
function setTagFlt3(val){
  STM_TAG_Q=String(val||'').trim();
  const inp=document.getElementById('stm_tag_inp'),clr=document.getElementById('stm_tag_clr');
  if(inp&&inp.value!==STM_TAG_Q)inp.value=STM_TAG_Q;
  if(clr)clr.style.display=STM_TAG_Q?'inline-block':'none';
  if(typeof render3==='function')render3(true);
}
function syncTagList3(){
  const mp=new Map(),seen=new Set();
  const add=(raw,isStm)=>{
    const t=_canonTag3(raw);if(!t)return;
    const cur=mp.get(t)||{t,n:0,stm:false};
    cur.n++;if(isStm)cur.stm=true;
    mp.set(t,cur);
  };
  if(typeof RAW!=='undefined'&&Array.isArray(RAW)&&RAW.length){
    const brTags=new Map();
    for(let i=0;i<RAW.length;i++){
      const it=RAW[i];
      if(typeof isGameCat==='function'&&!isGameCat(it.folder_cat||''))continue;
      const brs=(Array.isArray(it.branches)&&it.branches.length)?it.branches:[it.title||''];
      for(let j=0;j<brs.length;j++){
        const br=String(brs[j]||'').trim();if(!br)continue;
        const bk=br.toLowerCase();
        let st=brTags.get(bk);if(!st){st=new Set();brTags.set(bk,st);}
        const sq=cleanStm(br),rv=REV_M.get(sq)||REV_M.get(normStmK(sq));
        if(rv&&rv.ok&&Array.isArray(rv.tags)&&rv.tags.length){
          rv.tags.forEach(t=>{const c=_canonTag3(t);if(c)st.add('S:'+c);});
        }else if(typeof _parseFldrChips3==='function'){
          _parseFldrChips3(it.folder_cat).deep.forEach(t=>{const c=_canonTag3(t);if(c)st.add('F:'+c);});
        }
      }
    }
    brTags.forEach(st=>{
      const perGame=new Map();
      st.forEach(x=>{const isS=x.startsWith('S:'),nm=x.slice(2);perGame.set(nm,(perGame.get(nm)||false)||isS);});
      perGame.forEach((isS,nm)=>add(nm,isS));
    });
  }else{
    REV_M.forEach((v,k)=>{
      if(!v||!v.ok||!Array.isArray(v.tags)||!v.tags.length)return;
      const uid=v.appid?('id:'+v.appid):('k:'+normStmK(k));
      if(seen.has(uid))return;seen.add(uid);
      v.tags.forEach(t=>add(t,true));
    });
  }
  STM_TAGS_ALL=[...mp.values()].sort((a,b)=>STM_TAG_ASC?(a.n-b.n||a.t.localeCompare(b.t)):(b.n-a.n||a.t.localeCompare(b.t)));
}
function renderTagDd3(open){
  const inp=document.getElementById('stm_tag_inp');if(!inp)return;
  let dd=document.getElementById('stm_tag_dd');
  if(!open){if(dd)dd.style.display='none';return;}
  syncTagList3();
  const q=inp.value.trim().toLowerCase();
  const list=q?STM_TAGS_ALL.filter(x=>x.t.toLowerCase().includes(q)):STM_TAGS_ALL;
  if(!list.length){if(dd)dd.style.display='none';return;}
  if(!dd){
    dd=document.createElement('div');dd.id='stm_tag_dd';
    dd.style.cssText='position:fixed;z-index:2100;background:#161b22;border:1px solid #3b4454;border-radius:6px;max-height:540px;overflow-y:auto;box-shadow:0 8px 24px rgba(0,0,0,.8);font-size:12px;color:#e2e8f0';
    document.body.appendChild(dd);
    document.addEventListener('click',e=>{if(e.target!==inp&&!dd.contains(e.target))dd.style.display='none';});
  }
  const r=inp.getBoundingClientRect();
  dd.style.left=r.left+'px';dd.style.top=(r.bottom+3)+'px';dd.style.width=Math.max(220,r.width)+'px';
  const hd='<div style="position:sticky;top:0;z-index:1;display:flex;justify-content:space-between;align-items:center;padding:4px 9px;background:#1d222b;border-bottom:1px solid #303744;font-size:10.5px;color:#8f98a0"><span>Меток: <b>'+list.length+'</b></span><span id="tdd_srt" style="color:#63b3ed;cursor:pointer;font-weight:600">'+(STM_TAG_ASC?'Редкие ↑':'Частые ↓')+'</span></div>';
  const rows=list.map(x=>'<div class="tdd-it" data-v="'+esc(x.t)+'" style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:5px 9px;cursor:pointer;border-bottom:1px solid #21262d"><span style="color:'+(x.stm?'#66c0f4':'#cbd5e0')+'">'+esc(x.t)+'</span><span style="color:#718096;font-size:10.5px">'+x.n+'</span></div>').join('');
  dd.innerHTML=hd+rows;
  const srt=document.getElementById('tdd_srt');
  if(srt)srt.onmousedown=e=>{e.preventDefault();e.stopPropagation();STM_TAG_ASC=!STM_TAG_ASC;renderTagDd3(true);};
  dd.querySelectorAll('.tdd-it').forEach(el=>{
    el.onmouseenter=()=>el.style.background='#242b38';
    el.onmouseleave=()=>el.style.background='';
    el.onmousedown=e=>{e.preventDefault();setTagFlt3(el.dataset.v);dd.style.display='none';};
  });
  dd.style.display='block';
}
function mountTagHdr3(){
  const tb=document.getElementById('tb3'),tbl=tb&&tb.closest('table');
  if(!tbl||document.getElementById('stm_tag_box'))return;
  const th=tbl.querySelectorAll('th')[1];if(!th)return;
  if(!window._tagHooked3&&typeof buildGroups3==='function'){
    window._tagHooked3=true;
    const orig=buildGroups3;
    buildGroups3=function(...a){
      const gs=orig.apply(this,a);
      if(!STM_TAG_Q)return gs;
      const forms=_tagForms3(STM_TAG_Q);
      return gs.filter(g=>{
        const sq=cleanStm(g.title),rv=REV_M.get(sq)||REV_M.get(normStmK(sq));
        const ts=(rv&&rv.ok&&Array.isArray(rv.tags))?rv.tags.map(x=>x.toLowerCase()):[];
        if(ts.length)return ts.some(t=>forms.some(f=>t===f||t.includes(f)));
        const fs=(typeof _parseFldrChips3==='function')?_parseFldrChips3(g.folders).deep.map(x=>x.toLowerCase()):[];
        return fs.some(t=>forms.some(f=>t===f||t.includes(f)));
      });
    };
    tb.addEventListener('click',e=>{
      const ch=e.target.closest('.ftags-box span');
      if(!ch||ch.classList.contains('ftags-more'))return;
      e.stopPropagation();
      const tx=ch.textContent.trim();
      setTagFlt3(STM_TAG_Q.toLowerCase()===tx.toLowerCase()?'':tx);
    },true);
  }
  const w=document.createElement('div');w.id='stm_tag_box';
  w.style.cssText='display:flex;align-items:center;gap:6px;width:100%';
  w.innerHTML='<span>Метки</span><input id="stm_tag_inp" autocomplete="off" placeholder="Фильтр по тегу..." style="flex:1;min-width:90px;padding:2px 6px;font-size:11px;height:21px;background:#12151a;border:1px solid #374151;border-radius:4px;color:#e2e8f0"><button id="stm_tag_clr" class="btn bd" style="display:none;padding:1px 5px;font-size:10px;line-height:14px" title="Сбросить тег">×</button>';
  th.textContent='';th.appendChild(w);
  const inp=document.getElementById('stm_tag_inp'),clr=document.getElementById('stm_tag_clr');
  inp.onfocus=()=>renderTagDd3(true);
  inp.oninput=()=>{setTagFlt3(inp.value);renderTagDd3(true);};
  inp.onclick=e=>{e.stopPropagation();renderTagDd3(true);};
  clr.onclick=e=>{e.stopPropagation();setTagFlt3('');renderTagDd3(false);};
  syncTagList3();
}
setInterval(mountTagHdr3,900);
"""
# === END BLOCK: ui ===
)

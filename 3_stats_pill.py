# BUILD: v2.9-compact-stats-pill-and-keyup-search | DATE: 2026-12-09 10:26
# ENCODING: UTF-8 (no BOM)
# CODE: (stats_pill_3_v29_compact_keyup_search_and_history_u8) — Compact 3_stats_pill.py (<5.5KB) with keyup-triggered search, action-only search history, name sort, and tri-color counter

JS = r"""
(function(){
  let _POOL=null,_RAW_LEN=0,_LAST_SIG='',_NM_DIR=1,_SRCH_TM=null,_KEY_DOWN=false;
  const HKEY='rt_q3_hist';
  const getHist=()=>{try{const a=JSON.parse(localStorage.getItem(HKEY)||'[]');return Array.isArray(a)?a:[];}catch(e){return [];}};
  function saveHist(val){
    const s=String(val||'').trim();if(s.length<2)return;
    const prev=getHist().filter(x=>x.toLowerCase()!==s.toLowerCase()&&!s.toLowerCase().startsWith(x.toLowerCase()));
    try{localStorage.setItem(HKEY,JSON.stringify([s,...prev].slice(0,20)));}catch(e){}
  }
  function schedSearch(ms){clearTimeout(_SRCH_TM);_SRCH_TM=setTimeout(()=>{if(!_KEY_DOWN&&typeof render3==='function')render3(true);},ms);}
  function showQHist(open){
    const inp=document.getElementById('q3');if(!inp)return;
    let dd=document.getElementById('q3_hist_dd');
    if(!open){if(dd)dd.style.display='none';return;}
    const f=inp.value.trim().toLowerCase(),list=getHist().filter(x=>!f||x.toLowerCase().includes(f));
    if(!list.length){if(dd)dd.style.display='none';return;}
    if(!dd){
      dd=document.createElement('div');dd.id='q3_hist_dd';
      dd.style.cssText='position:fixed;z-index:2150;background:#161b22;border:1px solid #3b4454;border-radius:6px;max-height:360px;overflow-y:auto;box-shadow:0 8px 24px rgba(0,0,0,.85);font-size:12px;color:#e2e8f0';
      document.body.appendChild(dd);
      document.addEventListener('click',e=>{if(e.target!==inp&&!dd.contains(e.target))dd.style.display='none';});
    }
    const r=inp.getBoundingClientRect();
    dd.style.left=r.left+'px';dd.style.top=(r.bottom+3)+'px';dd.style.width=r.width+'px';
    const hd='<div style="position:sticky;top:0;z-index:1;display:flex;justify-content:space-between;padding:4px 10px;background:#1d222b;border-bottom:1px solid #303744;font-size:10.5px;color:#8f98a0"><span>История поиска ('+list.length+')</span><span id="q3_h_clr" style="color:#feb2b2;cursor:pointer">Очистить</span></div>';
    dd.innerHTML=hd+list.map(t=>'<div class="qh-it" data-v="'+esc(t)+'" style="display:flex;justify-content:space-between;gap:8px;padding:5px 10px;cursor:pointer;border-bottom:1px solid #21262d"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+esc(t)+'</span><span class="qh-del" data-v="'+esc(t)+'" style="color:#718096;padding:0 5px;font-weight:700">×</span></div>').join('');
    const clr=document.getElementById('q3_h_clr');
    if(clr)clr.onmousedown=e=>{e.preventDefault();e.stopPropagation();try{localStorage.removeItem(HKEY);}catch(ex){}dd.style.display='none';};
    dd.querySelectorAll('.qh-it').forEach(el=>{
      el.onmouseenter=()=>el.style.background='#242b38';el.onmouseleave=()=>el.style.background='';
      el.onmousedown=e=>{
        e.preventDefault();
        if(e.target.classList.contains('qh-del')){try{localStorage.setItem(HKEY,JSON.stringify(getHist().filter(x=>x!==e.target.dataset.v)));}catch(ex){}showQHist(true);return;}
        inp.value=el.dataset.v;saveHist(inp.value);dd.style.display='none';if(typeof render3==='function')render3(true);
      };
    });
    dd.style.display='block';
  }
  function bindQHist(){
    const inp=document.getElementById('q3');if(!inp||inp.dataset.qHist)return;
    inp.dataset.qHist='1';inp.removeAttribute('oninput');inp.oninput=null;inp.setAttribute('autocomplete','off');
    inp.addEventListener('focus',()=>showQHist(true));
    inp.addEventListener('click',()=>showQHist(true));
    inp.addEventListener('input',()=>{if(!_KEY_DOWN)schedSearch(220);showQHist(true);});
    inp.addEventListener('paste',()=>setTimeout(()=>{_KEY_DOWN=false;clearTimeout(_SRCH_TM);saveHist(inp.value);showQHist(false);if(typeof render3==='function')render3(true);},30));
    inp.addEventListener('blur',()=>{_KEY_DOWN=false;saveHist(inp.value);setTimeout(()=>showQHist(false),120);});
    inp.addEventListener('keydown',e=>{
      if(e.key==='Enter'){_KEY_DOWN=false;clearTimeout(_SRCH_TM);saveHist(inp.value);showQHist(false);if(typeof render3==='function')render3(true);return;}
      if(e.key==='Escape'){_KEY_DOWN=false;showQHist(false);return;}
      if(!e.ctrlKey&&!e.altKey&&!e.metaKey){_KEY_DOWN=true;clearTimeout(_SRCH_TM);}
    });
    inp.addEventListener('keyup',()=>{_KEY_DOWN=false;schedSearch(160);});
  }
  function getPool(){
    if(typeof RAW==='undefined'||!Array.isArray(RAW)||!RAW.length)return null;
    if(_POOL&&_RAW_LEN===RAW.length)return _POOL;
    _RAW_LEN=RAW.length;
    const seen=new Set(),out=[];
    for(let i=0;i<RAW.length;i++){
      const it=RAW[i];if(typeof isGameCat==='function'&&!isGameCat(it.folder_cat||''))continue;
      const rawT=(it.branches&&it.branches[0])||it.name||it.title||'';
      const q=typeof cleanStm==='function'?cleanStm(rawT):rawT,nk=typeof normStmK==='function'?normStmK(q):q.toLowerCase();
      if(!nk||nk.length<2||seen.has(nk))continue;
      seen.add(nk);out.push({q:q,nk:nk});
    }
    return (_POOL=out);
  }
  function calcTri(){
    const pool=getPool();if(!pool||typeof REV_M==='undefined')return null;
    let blu=0,red=0,unk=0;
    for(let i=0;i<pool.length;i++){const x=pool[i],rv=REV_M.get(x.q)||REV_M.get(x.nk);if(!rv)unk++;else if(rv.ok)blu++;else red++;}
    return {blu:blu,red:red,unk:unk,tot:pool.length};
  }
  const scriptRank=s=>{const m=String(s||'').match(/[A-Za-zА-Яа-яЁё0-9\u00C0-\u024F\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0530-\u058f\u0600-\u06ff]/);return (!m||!/[A-Za-zА-Яа-яЁё0-9\u00C0-\u024F]/.test(m[0]))?1:0;};
  const sortKey=s=>String(s||'').replace(/^[^A-Za-zА-Яа-яЁё0-9\u00C0-\u024F]+/,'').trim()||String(s||'');
  function syncNameHdr(){
    if(!window._nmSortHooked&&typeof buildGroups3==='function'){
      window._nmSortHooked=true;const orig=buildGroups3;
      buildGroups3=function(flt,sk,iCmp){
        const gs=orig.apply(this,arguments);
        if(sk==='name'){
          gs.sort((a,b)=>{const sa=String(a.title||''),sb=String(b.title||''),ra=scriptRank(sa),rb=scriptRank(sb);return ra!==rb?(ra-rb):sortKey(sa).localeCompare(sortKey(sb),'ru',{sensitivity:'base'})*_NM_DIR;});
          if(typeof ORD3!=='undefined'){ORD3.clear();gs.forEach((g,i)=>ORD3.set(g.key,i));}
        }
        return gs;
      };
    }
    const tb=document.getElementById('tb3'),tbl=tb&&tb.closest('table'),th0=tbl&&tbl.querySelector('thead th');if(!th0)return;
    if(!th0.dataset.nmSrt){
      th0.dataset.nmSrt='1';th0.style.cursor='pointer';th0.style.userSelect='none';th0.title='Сортировать по названию (А–Я / Я–А)';
      th0.addEventListener('click',e=>{
        if(e.target.closest('#stm_tri_cnt,#stm_tbl_hp,.col-res'))return;
        const sel=document.getElementById('s3');
        if(sel&&sel.value==='name')_NM_DIR=-_NM_DIR;else{_NM_DIR=1;if(sel)sel.value='name';}
        if(typeof SDIR3!=='undefined')SDIR3=_NM_DIR;if(typeof render3==='function')render3(true);syncNameHdr();
      });
    }
    const sel=document.getElementById('s3'),isNm=sel&&sel.value==='name',lbl=th0.querySelector('span');
    if(lbl&&lbl.textContent.startsWith('Игра / Ветка')){
      const want='Игра / Ветка'+(isNm?(_NM_DIR>0?' ▴':' ▾'):'');
      if(lbl.textContent!==want)lbl.textContent=want;
      lbl.style.color=isNm?'#63b3ed':'';
    }
  }
  function mountTriPill(){
    bindQHist();syncNameHdr();
    const old=document.getElementById('stm_db_cnt');if(old)old.remove();
    const addBtn=document.getElementById('b_add_t3'),host=addBtn&&addBtn.parentElement,bar=host&&host.parentElement;if(!host||!bar)return;
    host.style.cssText='margin-left:auto;display:flex;gap:6px;align-items:center;padding-right:10px;border-right:1px solid #2d3748';
    const st=calcTri();if(!st)return;
    let box=document.getElementById('stm_tri_cnt');
    if(!box){
      box=document.createElement('div');box.id='stm_tri_cnt';
      box.style.cssText='margin-left:4px;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:3px 10px;font-size:11.5px;background:#141920;border:1px solid #2d3748;border-radius:6px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums;user-select:none;box-sizing:border-box';
      box.innerHTML='<span id="tri_b" style="color:#63b3ed">0</span><span style="color:#4a5568">/</span><span id="tri_r" style="color:#feb2b2">0</span><span style="color:#4a5568">/</span><span id="tri_u" style="color:#8f98a0">0</span>';
      box.onclick=e=>e.stopPropagation();box.onmouseleave=()=>{if(typeof hideStmTip==='function')hideStmTip();};
    }
    if(box.parentElement!==bar)bar.appendChild(box);
    const ub=document.getElementById('stm_upd_box');if(ub){const uw=ub.getBoundingClientRect().width;if(uw>100)box.style.width=Math.round(uw)+'px';}
    const sig=st.blu+'|'+st.red+'|'+st.unk;
    if(_LAST_SIG!==sig){_LAST_SIG=sig;document.getElementById('tri_b').textContent=st.blu.toLocaleString('ru-RU');document.getElementById('tri_r').textContent=st.red.toLocaleString('ru-RU');document.getElementById('tri_u').textContent=st.unk.toLocaleString('ru-RU');}
    box.onmouseenter=()=>{if(typeof showStmTip==='function')showStmTip(box,'<b style="color:#e2e8f0">Уникальных игровых веток: '+st.tot.toLocaleString('ru-RU')+'</b><br>• <b style="color:#63b3ed">'+st.blu.toLocaleString('ru-RU')+'</b> — найдено в Steam<br>• <b style="color:#feb2b2">'+st.red.toLocaleString('ru-RU')+'</b> — не найдено в Steam<br>• <b style="color:#8f98a0">'+st.unk.toLocaleString('ru-RU')+'</b> — ждут проверки');};
  }
  setInterval(mountTriPill,1000);
})();
"""

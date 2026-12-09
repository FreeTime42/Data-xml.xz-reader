# BUILD: v2.0-pixel-align-vertical-dividers | DATE: 2026-12-09 09:32
# ENCODING: UTF-8 (no BOM)
# CODE: (stats_pill_3_v20_pixel_aligns_vertical_divider_with_upd_box_u8) — Matches #stm_tri_cnt width to #stm_upd_box width so top and bottom vertical divider lines align seamlessly

JS = r"""
(function(){
  let _POOL=null,_RAW_LEN=0,_LAST_SIG='',_NM_DIR=1;
  function getPool(){
    if(typeof RAW==='undefined'||!Array.isArray(RAW)||!RAW.length)return null;
    if(_POOL&&_RAW_LEN===RAW.length)return _POOL;
    _RAW_LEN=RAW.length;
    const seen=new Set(),out=[];
    for(let i=0;i<RAW.length;i++){
      const it=RAW[i];
      if(typeof isGameCat==='function'&&!isGameCat(it.folder_cat||''))continue;
      const rawT=(it.branches&&it.branches[0])||it.name||it.title||'';
      const q=typeof cleanStm==='function'?cleanStm(rawT):rawT;
      const nk=typeof normStmK==='function'?normStmK(q):q.toLowerCase();
      if(!nk||nk.length<2||seen.has(nk))continue;
      seen.add(nk);
      out.push({q:q,nk:nk});
    }
    _POOL=out;
    return _POOL;
  }
  function calcTri(){
    const pool=getPool();
    if(!pool||typeof REV_M==='undefined')return null;
    let blu=0,red=0,unk=0;
    for(let i=0;i<pool.length;i++){
      const x=pool[i],rv=REV_M.get(x.q)||REV_M.get(x.nk);
      if(!rv)unk++;
      else if(rv.ok)blu++;
      else red++;
    }
    return {blu:blu,red:red,unk:unk,tot:pool.length};
  }
  function scriptRank(s){
    const m=String(s||'').match(/[A-Za-zА-Яа-яЁё0-9\u00C0-\u024F\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\u0530-\u058f\u0600-\u06ff]/);
    if(!m)return 1;
    return /[A-Za-zА-Яа-яЁё0-9\u00C0-\u024F]/.test(m[0])?0:1;
  }
  const sortKey=s=>String(s||'').replace(/^[^A-Za-zА-Яа-яЁё0-9\u00C0-\u024F]+/,'').trim()||String(s||'');
  function hookNameSort(){
    if(window._nmSortHooked||typeof buildGroups3!=='function')return;
    window._nmSortHooked=true;
    const orig=buildGroups3;
    buildGroups3=function(flt,sk,iCmp){
      const gs=orig.apply(this,arguments);
      if(sk==='name'){
        gs.sort((a,b)=>{
          const sa=String(a.title||''),sb=String(b.title||'');
          const ra=scriptRank(sa),rb=scriptRank(sb);
          if(ra!==rb)return ra-rb;
          return sortKey(sa).localeCompare(sortKey(sb),'ru',{sensitivity:'base'})*_NM_DIR;
        });
        if(typeof ORD3!=='undefined'){ORD3.clear();gs.forEach((g,i)=>ORD3.set(g.key,i));}
      }
      return gs;
    };
  }
  function syncNameHdr(){
    hookNameSort();
    const tb=document.getElementById('tb3'),tbl=tb&&tb.closest('table');if(!tbl)return;
    const th0=tbl.querySelector('thead th');if(!th0)return;
    if(!th0.dataset.nmSrt){
      th0.dataset.nmSrt='1';
      th0.style.cursor='pointer';
      th0.style.userSelect='none';
      th0.title='Сортировать по названию (А–Я / Я–А)';
      th0.addEventListener('click',e=>{
        if(e.target.closest('#stm_tri_cnt,#stm_tbl_hp,.col-res'))return;
        const sel=document.getElementById('s3');
        if(sel&&sel.value==='name'){_NM_DIR=-_NM_DIR;}
        else{_NM_DIR=1;if(sel)sel.value='name';}
        if(typeof SDIR3!=='undefined')SDIR3=_NM_DIR;
        if(typeof render3==='function')render3(true);
        syncNameHdr();
      });
    }
    const sel=document.getElementById('s3'),isNm=sel&&sel.value==='name';
    const dir=_NM_DIR>0?' ▴':' ▾';
    const lbl=th0.querySelector('span');
    if(lbl&&lbl.textContent.startsWith('Игра / Ветка')){
      const want='Игра / Ветка'+(isNm?dir:'');
      if(lbl.textContent!==want)lbl.textContent=want;
      lbl.style.color=isNm?'#63b3ed':'';
    }
  }
  function mountTriPill(){
    syncNameHdr();
    const old=document.getElementById('stm_db_cnt');if(old)old.remove();
    const addBtn=document.getElementById('b_add_t3');
    const host=addBtn&&addBtn.parentElement,bar=host&&host.parentElement;
    if(!host||!bar)return;
    host.style.cssText='margin-left:auto;display:flex;gap:6px;align-items:center;padding-right:10px;border-right:1px solid #2d3748';
    const st=calcTri();if(!st)return;
    let box=document.getElementById('stm_tri_cnt');
    if(!box){
      box=document.createElement('div');box.id='stm_tri_cnt';
      box.style.cssText='margin-left:4px;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:3px 10px;font-size:11.5px;background:#141920;border:1px solid #2d3748;border-radius:6px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums;user-select:none;box-sizing:border-box';
      box.innerHTML='<span id="tri_b" style="color:#63b3ed">0</span><span style="color:#4a5568">/</span><span id="tri_r" style="color:#feb2b2">0</span><span style="color:#4a5568">/</span><span id="tri_u" style="color:#8f98a0">0</span>';
      box.onclick=e=>e.stopPropagation();
      box.onmouseleave=()=>{if(typeof hideStmTip==='function')hideStmTip();};
    }
    if(box.parentElement!==bar)bar.appendChild(box);
    const ub=document.getElementById('stm_upd_box');
    if(ub){
      const uw=ub.getBoundingClientRect().width;
      if(uw>100)box.style.width=Math.round(uw)+'px';
    }
    const sig=st.blu+'|'+st.red+'|'+st.unk;
    if(_LAST_SIG!==sig){
      _LAST_SIG=sig;
      document.getElementById('tri_b').textContent=st.blu.toLocaleString('ru-RU');
      document.getElementById('tri_r').textContent=st.red.toLocaleString('ru-RU');
      document.getElementById('tri_u').textContent=st.unk.toLocaleString('ru-RU');
    }
    box.onmouseenter=()=>{
      if(typeof showStmTip!=='function')return;
      const h='<b style="color:#e2e8f0">Уникальных игровых веток: '+st.tot.toLocaleString('ru-RU')+'</b><br>'
        +'• <b style="color:#63b3ed">'+st.blu.toLocaleString('ru-RU')+'</b> — найдено в Steam<br>'
        +'• <b style="color:#feb2b2">'+st.red.toLocaleString('ru-RU')+'</b> — не найдено в Steam<br>'
        +'• <b style="color:#8f98a0">'+st.unk.toLocaleString('ru-RU')+'</b> — ждут проверки';
      showStmTip(box,h);
    };
  }
  setInterval(mountTriPill,1000);
})();
"""

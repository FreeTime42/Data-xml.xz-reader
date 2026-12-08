# BUILD: v1.0-exact-tri-color-stats-pill | DATE: 2026-12-08 22:55
# ENCODING: UTF-8 (no BOM)
# CODE: (stats_pill_3_v10_renders_blue_red_gray_counts_every_1s_u8) — Standalone module computing unique game branch counts (blue/red/gray) from RAW + REV_M every 1000ms

JS = r"""
(function(){
  let _POOL=null,_RAW_LEN=0,_LAST_SIG='';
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
      out.push({q:q,nk:nk,t:rawT});
    }
    _POOL=out;
    return _POOL;
  }
  function calcTri(){
    const pool=getPool();
    if(!pool||typeof REV_M==='undefined')return null;
    let blu=0,red=0,unk=0;
    const rec=[];
    for(let i=0;i<pool.length;i++){
      const x=pool[i],rv=REV_M.get(x.q)||REV_M.get(x.nk);
      if(!rv){unk++;continue;}
      if(rv.ok){
        blu++;
        if(rec.length<6)rec.push({q:x.q,pct:rv.all&&rv.all.pct});
      }else{
        red++;
      }
    }
    return {blu:blu,red:red,unk:unk,tot:pool.length,rec:rec};
  }
  function mountTriPill(){
    const hp=document.getElementById('stm_tbl_hp');if(!hp)return;
    const old=document.getElementById('stm_db_cnt');if(old)old.remove();
    const st=calcTri();if(!st)return;
    let box=document.getElementById('stm_tri_cnt');
    if(!box){
      box=document.createElement('div');box.id='stm_tri_cnt';
      box.style.cssText='margin-left:auto;margin-right:6px;display:inline-flex;align-items:center;gap:4px;padding:2px 8px;font-size:11px;background:#141920;border:1px solid #2d3748;border-radius:6px;font-weight:700;white-space:nowrap;font-variant-numeric:tabular-nums;user-select:none';
      box.innerHTML='<span id="tri_b" style="color:#63b3ed;cursor:pointer" title="Найдено в Steam">0</span><span style="color:#4a5568">/</span><span id="tri_r" style="color:#feb2b2;cursor:pointer" title="Нет в Steam (проверены)">0</span><span style="color:#4a5568">/</span><span id="tri_u" style="color:#8f98a0;cursor:pointer" title="Ещё не проверены">0</span>';
      hp.before(box);
      document.getElementById('tri_b').onclick=e=>{e.stopPropagation();if(typeof togStmOnly3==='function')togStmOnly3('blu');};
      document.getElementById('tri_r').onclick=e=>{e.stopPropagation();if(typeof togStmOnly3==='function')togStmOnly3('red');};
      document.getElementById('tri_u').onclick=e=>{e.stopPropagation();if(typeof togStmOnly3==='function')togStmOnly3('unk');};
      box.onmouseleave=()=>{if(typeof hideStmTip==='function')hideStmTip();};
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
        +'• <b style="color:#8f98a0">'+st.unk.toLocaleString('ru-RU')+'</b> — ждут проверки<br>'
        +'<span style="color:#718096;font-size:10.5px">Клик по числу фильтрует таблицу</span>';
      showStmTip(box,h);
    };
  }
  setInterval(mountTriPill,1000);
})();
"""

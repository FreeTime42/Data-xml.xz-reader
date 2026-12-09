# BUILD: v1.0-compact-search-history-module | DATE: 2026-12-09 11:05
# ENCODING: UTF-8 (no BOM)
# CODE: (q_hist_3_v10_standalone_search_history_and_keyup_debounce_u8) — Standalone <2KB module saving #q3 queries on paste/blur/Enter/keyup and showing full dropdown history on click

JS = r"""
(function(){
  let _TM=null,_KD=false;
  const HK='rt_q3_hist';
  const getH=()=>{try{const a=JSON.parse(localStorage.getItem(HK)||'[]');return Array.isArray(a)?a:[];}catch(e){return [];}};
  function saveH(v){
    const s=String(v||'').trim();if(s.length<2)return;
    const p=getH().filter(x=>x.toLowerCase()!==s.toLowerCase());
    try{localStorage.setItem(HK,JSON.stringify([s,...p].slice(0,25)));}catch(e){}
  }
  function runS(){
    const inp=document.getElementById('q3');
    if(inp&&inp.value.trim().length>=2)saveH(inp.value);
    if(typeof render3==='function')render3(true);
  }
  function sched(ms){clearTimeout(_TM);_TM=setTimeout(()=>{if(!_KD)runS();},ms);}
  function showDD(open){
    const inp=document.getElementById('q3');if(!inp)return;
    let dd=document.getElementById('q3_hist_dd');
    if(!open){if(dd)dd.style.display='none';return;}
    const list=getH();if(!list.length){if(dd)dd.style.display='none';return;}
    if(!dd){
      dd=document.createElement('div');dd.id='q3_hist_dd';
      dd.style.cssText='position:fixed;z-index:2150;background:#161b22;border:1px solid #3b4454;border-radius:6px;max-height:380px;overflow-y:auto;box-shadow:0 8px 24px rgba(0,0,0,.85);font-size:12px;color:#e2e8f0';
      document.body.appendChild(dd);
      document.addEventListener('click',e=>{if(e.target!==inp&&!dd.contains(e.target))dd.style.display='none';});
    }
    const r=inp.getBoundingClientRect();
    dd.style.left=r.left+'px';dd.style.top=(r.bottom+3)+'px';dd.style.width=Math.max(240,r.width)+'px';
    const hd='<div style="position:sticky;top:0;z-index:1;display:flex;justify-content:space-between;padding:4px 10px;background:#1d222b;border-bottom:1px solid #303744;font-size:10.5px;color:#8f98a0"><span>История поиска ('+list.length+')</span><span id="q3_h_clr" style="color:#feb2b2;cursor:pointer">Очистить</span></div>';
    dd.innerHTML=hd+list.map(t=>'<div class="qh-it" data-v="'+esc(t)+'" style="display:flex;justify-content:space-between;gap:8px;padding:5px 10px;cursor:pointer;border-bottom:1px solid #21262d"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+esc(t)+'</span><span class="qh-del" data-v="'+esc(t)+'" style="color:#718096;padding:0 5px;font-weight:700">×</span></div>').join('');
    const clr=document.getElementById('q3_h_clr');
    if(clr)clr.onmousedown=e=>{e.preventDefault();e.stopPropagation();try{localStorage.removeItem(HK);}catch(ex){}dd.style.display='none';};
    dd.querySelectorAll('.qh-it').forEach(el=>{
      el.onmouseenter=()=>el.style.background='#242b38';el.onmouseleave=()=>el.style.background='';
      el.onmousedown=e=>{
        e.preventDefault();
        if(e.target.classList.contains('qh-del')){try{localStorage.setItem(HK,JSON.stringify(getH().filter(x=>x!==e.target.dataset.v)));}catch(ex){}showDD(true);return;}
        inp.value=el.dataset.v;saveH(inp.value);dd.style.display='none';if(typeof render3==='function')render3(true);
      };
    });
    dd.style.display='block';
  }
  setInterval(()=>{
    const inp=document.getElementById('q3');if(!inp||inp.dataset.qHist)return;
    inp.dataset.qHist='1';inp.removeAttribute('oninput');inp.oninput=null;inp.setAttribute('autocomplete','off');
    if(inp.value.trim().length>=2)saveH(inp.value);
    inp.addEventListener('focus',()=>showDD(true));
    inp.addEventListener('click',()=>showDD(true));
    inp.addEventListener('input',()=>{if(!_KD)sched(240);});
    inp.addEventListener('paste',()=>setTimeout(()=>{_KD=false;clearTimeout(_TM);showDD(false);runS();},20));
    inp.addEventListener('blur',()=>{_KD=false;if(inp.value.trim().length>=2)saveH(inp.value);setTimeout(()=>showDD(false),120);});
    inp.addEventListener('keydown',e=>{
      if(e.key==='Enter'){_KD=false;clearTimeout(_TM);showDD(false);runS();return;}
      if(e.key==='Escape'){_KD=false;showDD(false);return;}
      if(!e.ctrlKey&&!e.altKey&&!e.metaKey){_KD=true;clearTimeout(_TM);}
    });
    inp.addEventListener('keyup',()=>{_KD=false;sched(220);});
  },500);
})();
"""

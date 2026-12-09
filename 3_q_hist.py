# BUILD: v1.2-fix-delete-history-item-click | DATE: 2026-12-09 11:14
# ENCODING: UTF-8 (no BOM)
# CODE: (q_hist_3_v12_fixes_delete_button_propagation_and_hover_u8) — Adds stopPropagation() on history item/delete clicks so clicking × reliably deletes the item and keeps the dropdown open

JS = r"""
(function(){
  let _TM=null,_KD=false;
  const HK='rt_q3_hist';
  const getH=()=>{try{const a=JSON.parse(localStorage.getItem(HK)||'[]');return Array.isArray(a)?a:[];}catch(e){return [];}};
  function saveH(v){
    const s=String(v||'').trim();if(s.length<2)return;
    const p=getH().filter(x=>x.toLowerCase()!==s.toLowerCase()&&!s.toLowerCase().startsWith(x.toLowerCase()));
    try{localStorage.setItem(HK,JSON.stringify([s,...p].slice(0,25)));}catch(e){}
  }
  function sched(ms){clearTimeout(_TM);_TM=setTimeout(()=>{if(!_KD&&typeof render3==='function')render3(true);},ms);}
  function showDD(open){
    const inp=document.getElementById('q3');if(!inp)return;
    let dd=document.getElementById('q3_hist_dd');
    if(!open){if(dd)dd.style.display='none';return;}
    const list=getH();if(!list.length){if(dd)dd.style.display='none';return;}
    if(!dd){
      dd=document.createElement('div');dd.id='q3_hist_dd';
      dd.style.cssText='position:fixed;z-index:2150;background:#161b22;border:1px solid #3b4454;border-radius:6px;max-height:380px;overflow-y:auto;box-shadow:0 8px 24px rgba(0,0,0,.85);font-size:12px;color:#e2e8f0';
      document.body.appendChild(dd);
      dd.addEventListener('mousedown',e=>{e.preventDefault();e.stopPropagation();});
      dd.addEventListener('click',e=>e.stopPropagation());
      document.addEventListener('mousedown',e=>{if(e.target!==inp&&!dd.contains(e.target))dd.style.display='none';});
    }
    const r=inp.getBoundingClientRect();
    dd.style.left=r.left+'px';dd.style.top=(r.bottom+3)+'px';dd.style.width=Math.max(240,r.width)+'px';
    const hd='<div style="position:sticky;top:0;z-index:1;display:flex;justify-content:space-between;padding:4px 10px;background:#1d222b;border-bottom:1px solid #303744;font-size:10.5px;color:#8f98a0"><span>История поиска ('+list.length+')</span><span id="q3_h_clr" style="color:#feb2b2;cursor:pointer">Очистить</span></div>';
    dd.innerHTML=hd+list.map(t=>'<div class="qh-it" data-v="'+esc(t)+'" style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:5px 10px;cursor:pointer;border-bottom:1px solid #21262d"><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">'+esc(t)+'</span><span class="qh-del" data-v="'+esc(t)+'" title="Удалить" style="color:#8f98a0;padding:1px 7px;font-weight:700;border-radius:4px">×</span></div>').join('');
    const clr=document.getElementById('q3_h_clr');
    if(clr)clr.onclick=e=>{e.stopPropagation();try{localStorage.removeItem(HK);}catch(ex){}dd.style.display='none';};
    dd.querySelectorAll('.qh-del').forEach(btn=>{
      btn.onmouseenter=()=>{btn.style.color='#feb2b2';btn.style.background='#3b181c';};
      btn.onmouseleave=()=>{btn.style.color='#8f98a0';btn.style.background='';};
      btn.onclick=e=>{
        e.stopPropagation();
        const v=btn.dataset.v;
        try{localStorage.setItem(HK,JSON.stringify(getH().filter(x=>x!==v)));}catch(ex){}
        showDD(true);
      };
    });
    dd.querySelectorAll('.qh-it').forEach(el=>{
      el.onmouseenter=()=>el.style.background='#242b38';el.onmouseleave=()=>el.style.background='';
      el.onclick=e=>{
        if(e.target.closest('.qh-del'))return;
        e.stopPropagation();
        inp.value=el.dataset.v;saveH(inp.value);dd.style.display='none';if(typeof render3==='function')render3(true);
      };
    });
    dd.style.display='block';
  }
  setInterval(()=>{
    const inp=document.getElementById('q3');if(!inp||inp.dataset.qHist)return;
    inp.dataset.qHist='1';inp.removeAttribute('oninput');inp.oninput=null;inp.setAttribute('autocomplete','off');
    inp.addEventListener('focus',()=>showDD(true));
    inp.addEventListener('click',()=>showDD(true));
    inp.addEventListener('input',()=>{if(!_KD)sched(240);});
    inp.addEventListener('paste',()=>setTimeout(()=>{_KD=false;clearTimeout(_TM);saveH(inp.value);showDD(false);if(typeof render3==='function')render3(true);},20));
    inp.addEventListener('blur',()=>{_KD=false;saveH(inp.value);setTimeout(()=>showDD(false),150);});
    inp.addEventListener('keydown',e=>{
      if(e.key==='Enter'){_KD=false;clearTimeout(_TM);saveH(inp.value);showDD(false);if(typeof render3==='function')render3(true);return;}
      if(e.key==='Escape'){_KD=false;showDD(false);return;}
      if(!e.ctrlKey&&!e.altKey&&!e.metaKey){_KD=true;clearTimeout(_TM);}
    });
    inp.addEventListener('keyup',()=>{_KD=false;sched(220);});
  },500);
})();
"""

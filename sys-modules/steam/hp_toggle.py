# BUILD: v1.1-steam-paused-by-default | DATE: 2026-12-11 11:08
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_steam_hp_toggle_v11_paused_default_u8) — Sets _PAUSED = True by default on server startup so Steam background and screen polling stay off until manually started

import threading

_LOCK = threading.Lock()
_PAUSED = True

def is_paused():
    with _LOCK:
        return _PAUSED

def set_paused(val=None):
    global _PAUSED
    with _LOCK:
        _PAUSED = (not _PAUSED) if val is None else bool(val)
        return {'ok': True, 'paused': _PAUSED}

JS_PLUGIN = r"""
(function(){
  if(window._stmHpToggleInit)return;window._stmHpToggleInit=true;
  window.STM_BG_PAUSED=true;
  const sl=String.fromCharCode(47),uTgl=['','api','steam_bg_toggle'].join(sl);
  function paintBtn(){
    const tEl=document.getElementById('stm_tbl_hp');if(!tEl)return;
    let btn=document.getElementById('stm_hp_tgl_btn');
    if(!btn){
      btn=document.createElement('button');btn.id='stm_hp_tgl_btn';btn.type='button';
      btn.style.cssText='position:relative;z-index:2;margin-right:6px;padding:0 5px;height:16px;line-height:14px;font-size:10px;border-radius:4px;border:1px solid rgba(255,255,255,.35);color:#fff;cursor:pointer;vertical-align:middle';
      btn.onclick=async function(e){
        e.stopPropagation();e.preventDefault();
        try{
          const r=await fetch(uTgl),d=await r.json();
          if(d&&d.ok){
            window.STM_BG_PAUSED=Boolean(d.paused);
            if(window.STM_BG_PAUSED&&typeof REV_Q!=='undefined'){REV_Q.length=0;if(typeof REV_IN!=='undefined')REV_IN.clear();}
            else if(typeof schedRevVis==='function')schedRevVis();
            paintBtn();
          }
        }catch(err){void 0;}
      };
      tEl.insertBefore(btn,tEl.firstChild);
    }
    const p=Boolean(window.STM_BG_PAUSED);
    btn.textContent=p?'▶':'⏸';
    btn.style.background=p?'#2f855a':'#2b6cb0';
    btn.title=p?'Запустить опрос Steam':'Поставить опрос Steam на паузу';
    const fill=tEl.firstElementChild;
    if(fill&&fill.tagName==='SPAN'&&fill.style.position==='absolute')fill.style.background=p?'#4a5568':'#2f855a';
  }
  async function syncState(){
    try{
      const r=await fetch(uTgl+'?peek=1'),d=await r.json();
      if(d&&d.ok){window.STM_BG_PAUSED=Boolean(d.paused);paintBtn();}
    }catch(e){void 0;}
  }
  setInterval(paintBtn,450);
  setInterval(syncState,2500);
  setTimeout(syncState,120);
})();
"""

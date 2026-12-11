# BUILD: v1.2-block-client-pump-rev-when-paused | DATE: 2026-12-11 11:17
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_steam_hp_toggle_v12_block_client_pump_u8) — Wraps window.pumpRevQ and window.schedRevVis so zero Steam requests fire from browser while STM_BG_PAUSED is true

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
  function wrapClientPump(){
    ['pumpRevQ','schedRevVis'].forEach(fn=>{
      const orig=window[fn];
      if(typeof orig==='function'&&!orig._hpWrapped){
        const w=function(){
          if(window.STM_BG_PAUSED){if(typeof REV_Q!=='undefined')REV_Q.length=0;return;}
          return orig.apply(this,arguments);
        };
        w._hpWrapped=true;window[fn]=w;
      }
    });
  }
  function paintBtn(){
    wrapClientPump();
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
  wrapClientPump();
  setInterval(paintBtn,250);
  setInterval(syncState,2500);
  setTimeout(syncState,80);
})();
"""

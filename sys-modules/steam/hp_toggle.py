# BUILD: v1.4-fix-steam-pill-flicker-via-gauge-hook | DATE: 2026-12-11 11:37
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_steam_hp_toggle_v14_fixes_pill_flicker_u8) — Hooks window.updStmGauge synchronously instead of polling innerHTML every 250ms so the Start/Pause button never flickers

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
          if(window.STM_BG_PAUSED){
            if(typeof REV_Q!=='undefined')REV_Q.length=0;
            if(typeof REV_IN!=='undefined')REV_IN.clear();
            return;
          }
          return orig.apply(this,arguments);
        };
        w._hpWrapped=true;window[fn]=w;
      }
    });
  }
  function resetIdleButtons(){
    if(!window.STM_BG_PAUSED)return;
    if(typeof REV_Q!=='undefined')REV_Q.length=0;
    if(typeof REV_IN!=='undefined')REV_IN.clear();
    document.querySelectorAll('button[data-sq]').forEach(b=>{
      const sq=b.dataset.sq||'',nk=typeof normStmK==='function'?normStmK(sq):sq;
      const v=typeof REV_M!=='undefined'?(REV_M.get(sq)||REV_M.get(nk)):null;
      if(!v&&b.style.background!=='rgb(24, 28, 34)'){
        b.style.background='#181c22';b.style.color='#718096';b.style.border='1px solid #2d3748';
      }
    });
  }
  function decoratePill(){
    const tEl=document.getElementById('stm_tbl_hp');if(!tEl)return;
    const p=Boolean(window.STM_BG_PAUSED);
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
            if(window.STM_BG_PAUSED)resetIdleButtons();
            else if(typeof schedRevVis==='function')schedRevVis();
            decoratePill();
          }
        }catch(err){void 0;}
      };
      tEl.insertBefore(btn,tEl.firstChild);
    }
    const wantTxt=p?'▶':'⏸',wantBg=p?'rgb(47, 133, 90)':'rgb(43, 108, 176)';
    if(btn.textContent!==wantTxt)btn.textContent=wantTxt;
    if(btn.style.background!==wantBg)btn.style.background=p?'#2f855a':'#2b6cb0';
    btn.title=p?'Запустить опрос Steam':'Поставить опрос Steam на паузу';
    const fill=tEl.firstElementChild;
    if(fill&&fill.tagName==='SPAN'&&fill.style.position==='absolute'&&p&&fill.style.background!=='rgb(74, 85, 104)'){
      fill.style.background='#4a5568';
    }
  }
  function hookGauge(){
    wrapClientPump();
    const gOrig=window.updStmGauge;
    if(typeof gOrig==='function'&&!gOrig._hpGaugeWrapped){
      const gw=function(){
        const r=gOrig.apply(this,arguments);
        decoratePill();
        resetIdleButtons();
        return r;
      };
      gw._hpGaugeWrapped=true;window.updStmGauge=gw;
      decoratePill();
    }else if(!document.getElementById('stm_hp_tgl_btn')){
      decoratePill();
    }
  }
  async function syncState(){
    try{
      const r=await fetch(uTgl+'?peek=1'),d=await r.json();
      if(d&&d.ok){window.STM_BG_PAUSED=Boolean(d.paused);decoratePill();}
    }catch(e){void 0;}
  }
  hookGauge();
  setInterval(hookGauge,1200);
  setInterval(syncState,3000);
  setTimeout(syncState,100);
})();
"""

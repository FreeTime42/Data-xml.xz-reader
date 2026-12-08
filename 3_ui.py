# BUILD: v4.25-sync-steam-revs-on-tab3-return | DATE: 2026-12-08 11:46
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v425_syncs_cached_steam_revs_when_switching_to_tab3_u8) — Calls bootCachedRevs() when switching back to tab 3 (Игры) so background-scanned ratings appear immediately
import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
def _ld(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

css3, js3, slots3 = _ld("3_ui_css.py"), _ld("3_ui_js.py"), _ld("3_slots.py")
spop, sidle = _ld("3_steam_pop.py"), _ld("3_steam_idle.py")
t1, t2, t3, t4, t5 = _ld("3_ui_tab1.py"), _ld("3_ui_tab2.py"), _ld("3_ui_tab3.py"), _ld("3_ui_tab4.py"), _ld("3_ui_tab5.py")

HTML = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Анализатор раздач</title>
<style>{css3.CSS} #btt,#btb{{right:22px !important;opacity:.55}} #btt:hover,#btb:hover{{opacity:1}} #stm_tbl_hp{{min-width:250px !important}}</style></head><body>
<div class="tabs">
  <button id="t3" class="tab act" onclick="sw(3)">Игры</button>
  <button id="t1" class="tab" onclick="sw(1)">Тест 1</button>
  <button id="t5" class="tab" onclick="sw(5)">Тест 2</button>
  <button id="t4" class="tab" onclick="sw(4)">Поиск</button>
  <button id="t2" class="tab" onclick="sw(2)">База XML / Настройки</button>
  <div id="stmTopWrap" style="flex:1;display:flex;gap:8px;align-items:center;margin-left:10px;min-width:0">
    <span id="stmLoad" class="pill pn" style="background:#141920;color:#fff;border:1px solid #2d3748;min-width:170px;text-align:center">❤ Steam: 200/200</span>
    <div id="stmTopTools" style="margin-left:auto;display:flex;gap:6px;align-items:center;flex-shrink:0">
      <div style="display:inline-flex;align-items:center;gap:3px;background:#141920;border:1px solid #2d3748;border-radius:6px;padding:2px 5px">
        <span style="font-size:10px;color:#8f98a0;font-weight:700">Фильтр:</span>
        <button id="stm_f_red3" class="btn" onclick="togStmOnly3('red')" title="Нет в Steam (проверены, не найдены)" style="padding:2px 6px;font-size:10.5px;background:#3b181c;color:#feb2b2;border:1px solid #9b2c2c">Steam</button>
        <button id="stm_f_unk3" class="btn" onclick="togStmOnly3('unk')" title="Ещё не прогнаны через Steam" style="padding:2px 6px;font-size:10.5px;background:#142234;color:#66c0f4;border:1px solid #2a475e">Steam</button>
        <button id="stm_f_blu3" class="btn" onclick="togStmOnly3('blu')" title="Есть в Steam (найдены и оценены)" style="padding:2px 6px;font-size:10.5px;background:#1b4d89;color:#fff;border:1px solid #4299e1">Steam</button>
      </div>
    </div>
  </div>
</div>
{t3.HTML}{t1.HTML}{t5.HTML}{t4.HTML}{t2.HTML}
<script>{js3.JS}</script>
<script>{slots3.JS}</script>
<script>{spop.JS}</script>
<script>{sidle.JS}</script>
<script>{t3.JS}</script>
<script>{t5.JS}</script>
<script>{t4.JS}</script>
<script>
const _sw0=sw,TN={{3:'1: Игры',1:'2: Тест 1',5:'3: Тест 2',4:'4: Поиск',2:'5: База XML / Настройки'}};
sw=function(n){{const t0=performance.now();_sw0(n);const stw=document.getElementById('stmTopWrap');if(stw)stw.style.display=(n===3?'flex':'none');if(n===3&&typeof bootCachedRevs==='function'&&typeof REV_BOOT!=='undefined'&&REV_BOOT)bootCachedRevs();requestAnimationFrame(()=>fetch('/api/perf',{{method:'POST',body:JSON.stringify({{tab:TN[n]||n,ms:Math.round(performance.now()-t0)}})}}));}};
function _bindHpTip(id){{const e=document.getElementById(id);if(!e||e.dataset.hpTip)return;e.dataset.hpTip='1';e.style.cursor='help';e.onmouseenter=function(){{const u=(typeof STM_USED!=='undefined'?STM_USED:0),cur=Math.floor(Math.max(15,200-u));showStmTip(e,'<b style="color:#68d391">Запас запросов к Steam ('+cur+' / 200)</b><br>Пороги работы <b>15 / 80 / 190</b>:<br>• <b>190–200:</b> работает глубокий фон и предзагрузка.<br>• <b>80–190:</b> грузятся только видимые на экране игры.<br>• <b>15–80:</b> авто-очередь на паузе, резерв только для ваших кликов.<br>• <b>Восстановление:</b> +0.62/с');const tip=document.getElementById('stm_hover_tip');if(tip){{tip.style.setProperty('max-width','none','important');tip.style.whiteSpace='nowrap';const r=e.getBoundingClientRect(),w=tip.offsetWidth||480;tip.style.left=Math.max(8,Math.min(window.innerWidth-w-8,r.left+(r.width-w)/2))+'px';}}}};e.onmouseleave=function(){{const tip=document.getElementById('stm_hover_tip');if(tip){{tip.style.setProperty('max-width','340px','important');tip.style.whiteSpace='';}}hideStmTip();}};}}
function _mountDbPill(){{const hp=document.getElementById('stm_tbl_hp');if(!hp)return;let b=document.getElementById('stm_db_cnt');if(!b){{b=document.createElement('button');b.id='stm_db_cnt';b.className='btn';b.style.cssText='margin-left:auto;margin-right:6px;padding:2px 8px;font-size:11px;background:#142234;color:#90cdf4;border:1px solid #2a475e;border-radius:6px;font-weight:600;white-space:nowrap';b.onclick=()=>{{if(typeof togStmOnly3==='function')togStmOnly3('blu');}};b.onmouseenter=()=>{{const rec=(typeof REV_M!=='undefined'?[...REV_M.entries()].filter(([,v])=>v&&v.ok).slice(-6).reverse():[]);const rows=rec.map(([k,v])=>'• <b style="color:#e2e8f0">'+k+'</b>'+(v.all?' <span style="color:#68d391">('+v.all.pct+'%)</span>':'')).join('<br>');showStmTip(b,'<b style="color:#63b3ed">Найдено в Steam: '+(typeof STM_CACHE!=='undefined'?STM_CACHE:0)+' игр</b><br><span style="color:#8b95a5;font-size:11px">Нажмите, чтобы показать все найденные</span>'+(rows?'<div style="margin-top:5px;padding-top:4px;border-top:1px solid #2d3748">'+rows+'</div>':''));}};b.onmouseleave=hideStmTip;hp.before(b);}}const c=(typeof STM_CACHE!=='undefined'?STM_CACHE:0);if(b.dataset.c!==String(c)){{b.dataset.c=String(c);b.textContent='В базе: '+c+' игр.';}}}}
function _syncStmBox(){{const ub=document.getElementById('stm_upd_box'),tt=document.getElementById('stmTopTools');if(ub&&tt&&ub.parentElement!==tt)tt.appendChild(ub);_bindHpTip('stmLoad');_bindHpTip('stm_tbl_hp');_mountDbPill();}}
setInterval(_syncStmBox,250);
setInterval(()=>{{if(typeof STM_USED!=='undefined'&&STM_USED>0){{STM_USED=Math.round(Math.max(0,STM_USED-0.308)*100)/100;if(typeof updStmGauge==='function')updStmGauge();}}}},500);
let _BG_POOL3=null;
function _pumpOffscreen3(){{
  if(!REV_BOOT||REV_Q.length||REV_W>0||STM_USED>=10||document.getElementById('stm_pop_box'))return;
  if(!_BG_POOL3&&typeof RAW!=='undefined'&&Array.isArray(RAW)&&RAW.length){{
    const mp=new Map();
    for(let i=0;i<RAW.length;i++){{const it=RAW[i];if(!isGameCat(it.folder_cat||''))continue;const q=cleanStm((it.branches&&it.branches[0])||it.name||it.title||''),nk=normStmK(q);if(q.length<3||!nk)continue;const sd=Number(it.seeds)||0;if(!mp.has(nk)||sd>mp.get(nk).sd)mp.set(nk,{{q:q,nk:nk,sd:sd}});}}
    _BG_POOL3=[...mp.values()].sort((a,b)=>b.sd-a.sd);
  }}
  const src=_BG_POOL3||[];
  for(let i=0;i<src.length&&REV_Q.length<3;i++){{const x=src[i];if(!REV_M.has(x.q)&&!REV_M.has(x.nk)&&!REV_IN.has(x.nk)){{REV_IN.add(x.nk);REV_Q.push({{q:x.q,nk:x.nk,y:99999,vis:true}});}}}}
  if(REV_Q.length)pumpRevQ();
}}
setInterval(_pumpOffscreen3,900);
initColResize();sw(3);loadMain();
</script>
</body></html>"""

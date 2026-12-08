# BUILD: v4.15-offscreen-gps3-pump-hook | DATE: 2026-12-08 08:36
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v415_hooks_offscreen_gps3_branches_into_pumpRevQ_u8) — Wraps schedRevVis in 3_ui.py so when visible queue is empty and HP > 190, offscreen GPS3/DATA branches are fed into pumpRevQ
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
<style>{css3.CSS}</style></head><body>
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
sw=function(n){{const t0=performance.now();_sw0(n);const stw=document.getElementById('stmTopWrap');if(stw)stw.style.display=(n===3?'flex':'none');requestAnimationFrame(()=>fetch('/api/perf',{{method:'POST',body:JSON.stringify({{tab:TN[n]||n,ms:Math.round(performance.now()-t0)}})}}));}};
function _bindHpTip(id){{const e=document.getElementById(id);if(!e||e.dataset.hpTip)return;e.dataset.hpTip='1';e.style.cursor='help';e.onmouseenter=function(){{const u=(typeof STM_USED!=='undefined'?STM_USED:0),c=(typeof STM_CACHE!=='undefined'?STM_CACHE:0),cur=Math.round(Math.max(15,200-u));showStmTip(e,'<b style="color:#68d391">Запас запросов к Steam ('+cur+' / 200)</b><br>Пороги работы <b>15 / 80 / 190</b>:<br>• <b>190–200:</b> работает глубокий фон и предзагрузка.<br>• <b>80–190:</b> грузятся только видимые на экране игры.<br>• <b>15–80:</b> авто-очередь на паузе, резерв только для ваших кликов.<br>• <b>Восстановление:</b> +0.6/с • <b>В базе:</b> '+c+' игр.');}};e.onmouseleave=hideStmTip;}}
function _syncStmBox(){{const ub=document.getElementById('stm_upd_box'),tt=document.getElementById('stmTopTools');if(ub&&tt&&ub.parentElement!==tt)tt.appendChild(ub);_bindHpTip('stmLoad');_bindHpTip('stm_tbl_hp');}}
setInterval(_syncStmBox,250);
function _pumpOffscreen3(){{
  if(!REV_BOOT||REV_Q.length||REV_W>0||STM_USED>=10||document.getElementById('stm_pop_box'))return;
  const src=(typeof GPS3!=='undefined'&&Array.isArray(GPS3)&&GPS3.length)?GPS3:(typeof DATA!=='undefined'&&Array.isArray(DATA)?DATA:[]);
  for(let i=0;i<src.length&&REV_Q.length<4;i++){{
    const g=src[i],it0=(g.items&&g.items[0])||g,cat=it0.folder_cat||g.folder_cat||'';
    if(!isGameCat(cat))continue;
    const raw=g.title||g.name||(it0.branches&&it0.branches[0])||it0.name||'',q=cleanStm(raw),nk=normStmK(q);
    if(q.length>=3&&!REV_M.has(q)&&!REV_M.has(nk)&&!REV_IN.has(nk)){{REV_IN.add(nk);REV_Q.push({{q:q,nk:nk,y:99999,vis:false}});}}
  }}
  if(REV_Q.length)pumpRevQ();
}}
setInterval(_pumpOffscreen3,1100);
initColResize();sw(3);loadMain();
</script>
</body></html>"""

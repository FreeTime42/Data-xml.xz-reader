# BUILD: v4.33-two-stage-client-preload-from-scroll | DATE: 2026-12-10 11:40
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v433_two_stage_client_preload_from_scroll_u8) — Replaces static _BG_POOL3 in 3_ui.py with two-stage preload: Stage 1 preloads active filtered/sorted GPS3 starting from current scroll index WS3; Stage 2 preloads full RAW sorted by active sort column and direction

import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
def _ld(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

css3, js3, slots3 = _ld("3_ui_css.py"), _ld("3_ui_js.py"), _ld("3_slots.py")
spop, sidle, stags, prv3, stats3, qhist3 = _ld("3_steam_pop.py"), _ld("3_steam_idle.py"), _ld("steam_tags_filter.py"), _ld("3_preview.py"), _ld("3_stats_pill.py"), _ld("3_q_hist.py")
t1, t2, t3, t4, t5 = _ld("3_ui_tab1.py"), _ld("3_ui_tab2.py"), _ld("3_ui_tab3.py"), _ld("3_ui_tab4.py"), _ld("3_ui_tab5.py")

HTML = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Анализатор раздач</title>
<style>{css3.CSS} #btt,#btb{{right:22px !important;opacity:.55}} #btt:hover,#btb:hover{{opacity:1}} #stm_tbl_hp{{min-width:170px !important;max-width:195px !important;flex-shrink:1 !important;overflow:hidden !important;text-overflow:ellipsis !important}}</style></head><body>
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
<script>{stags.JS}</script>
<script>{prv3.JS}</script>
<script>{stats3.JS}</script>
<script>{qhist3.JS}</script>
<script>{t3.JS}</script>
<script>{t5.JS}</script>
<script>{t4.JS}</script>
<script>
const _sw0=sw,TN={{3:'1: Игры',1:'2: Тест 1',5:'3: Тест 2',4:'4: Поиск',2:'5: База XML / Настройки'}};
sw=function(n){{const t0=performance.now();_sw0(n);const stw=document.getElementById('stmTopWrap');if(stw)stw.style.display=(n===3?'flex':'none');if(n===3&&typeof bootCachedRevs==='function'&&typeof REV_BOOT!=='undefined'&&REV_BOOT)bootCachedRevs();requestAnimationFrame(()=>fetch('/api/perf',{{method:'POST',body:JSON.stringify({{tab:TN[n]||n,ms:Math.round(performance.now()-t0)}})}}));}};
function _bindHpTip(id){{const e=document.getElementById(id);if(!e||e.dataset.hpTip)return;e.dataset.hpTip='1';e.style.cursor='help';e.onmouseenter=function(){{const u=(typeof STM_USED!=='undefined'?STM_USED:0),cur=Math.floor(Math.max(15,200-u));showStmTip(e,'<b style="color:#68d391">Запас запросов к Steam ('+cur+' / 200)</b><br>Пороги работы <b>15 / 80 / 190</b>:<br>• <b>190–200:</b> работает глубокий фон всей базы.<br>• <b>80–190:</b> грузятся экран и предзагрузка по вашей сортировке.<br>• <b>15–80:</b> авто-очередь на паузе, резерв только для ваших кликов.<br>• <b>Восстановление:</b> +0.62/с');const tip=document.getElementById('stm_hover_tip');if(tip){{tip.style.setProperty('max-width','none','important');tip.style.whiteSpace='nowrap';const r=e.getBoundingClientRect(),w=tip.offsetWidth||480;tip.style.left=Math.max(8,Math.min(window.innerWidth-w-8,r.left+(r.width-w)/2))+'px';}}}};e.onmouseleave=function(){{const tip=document.getElementById('stm_hover_tip');if(tip){{tip.style.setProperty('max-width','340px','important');tip.style.whiteSpace='';}}hideStmTip();}};}}
function _syncStmBox(){{const ub=document.getElementById('stm_upd_box'),tt=document.getElementById('stmTopTools');if(ub&&tt&&ub.parentElement!==tt)tt.appendChild(ub);_bindHpTip('stmLoad');_bindHpTip('stm_tbl_hp');}}
setInterval(_syncStmBox,250);
setInterval(()=>{{if(typeof STM_USED!=='undefined'&&STM_USED>0){{STM_USED=Math.round(Math.max(0,STM_USED-0.308)*100)/100;if(typeof updStmGauge==='function')updStmGauge();}}}},500);
let _BG_POOL3=null,_BG_PSIG3='';
function _getSortedAllPool3(){{
  const sk=(document.getElementById('s3')||{{}}).value||'seeds',dr=(typeof SDIR3!=='undefined'?SDIR3:-1);
  const sig=sk+':'+dr+':'+(typeof RAW!=='undefined'?RAW.length:0);
  if(_BG_POOL3&&_BG_PSIG3===sig)return _BG_POOL3;
  _BG_PSIG3=sig;
  const mp=new Map();
  if(typeof RAW!=='undefined'&&Array.isArray(RAW)){{
    for(let i=0;i<RAW.length;i++){{
      const it=RAW[i];if(!isGameCat(it.folder_cat||''))continue;
      const q=cleanStm((it.branches&&it.branches[0])||it.name||it.title||''),nk=normStmK(q);
      if(q.length<2||!nk)continue;
      const val=sk==='name'?q.toLowerCase():(Number(it[sk])||0);
      if(!mp.has(nk)||(dr<0?val>mp.get(nk).v:val<mp.get(nk).v))mp.set(nk,{{q:q,nk:nk,v:val}});
    }}
  }}
  _BG_POOL3=[...mp.values()].sort((a,b)=>sk==='name'?dr*b.v.localeCompare(a.v):(a.v-b.v)*dr);
  return _BG_POOL3;
}}
function _pumpOffscreen3(){{
  if(!REV_BOOT||REV_Q.length||REV_W>0||document.getElementById('stm_pop_box'))return;
  const v3=document.getElementById('v3');if(!v3||v3.style.display==='none')return;
  if(STM_USED<115&&typeof GPS3!=='undefined'&&Array.isArray(GPS3)&&GPS3.length){{
    const st=Math.max(0,(typeof WS3!=='undefined'?WS3:0)),n=GPS3.length;
    for(let off=0;off<n&&REV_Q.length<4;off++){{
      const g=GPS3[(st+off)%n];
      if(!g||!isGameCat(g.folders||''))continue;
      const q=cleanStm(g.title),nk=normStmK(q);
      if(q.length>=2&&nk&&!REV_M.has(q)&&!REV_M.has(nk)&&!REV_IN.has(nk)){{REV_IN.add(nk);REV_Q.push({{q:q,nk:nk}});}}
    }}
    if(REV_Q.length){{pumpRevQ();return;}}
  }}
  if(STM_USED<15){{
    const src=_getSortedAllPool3();
    for(let i=0;i<src.length&&REV_Q.length<3;i++){{
      const x=src[i];
      if(!REV_M.has(x.q)&&!REV_M.has(x.nk)&&!REV_IN.has(x.nk)){{REV_IN.add(x.nk);REV_Q.push(x);}}
    }}
    if(REV_Q.length)pumpRevQ();
  }}
}}
setInterval(_pumpOffscreen3,450);
initColResize();sw(3);loadMain();
</script>
</body></html>"""

# BUILD: v4.1-tab-order-games-tests-xml | DATE: 2026-12-07 21:35
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v41_reorders_tabs_games_test123_xml_u8) — Places Игры first, Тест 1-3 in positions 2-4, and База XML / Поиск архива last
import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
def _ld(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

css3, js3, gar3 = _ld("3_ui_css.py"), _ld("3_ui_js.py"), _ld("3_garage.py")
spop, sidle = _ld("3_steam_pop.py"), _ld("3_steam_idle.py")
t1, t2, t3, t4, t5 = _ld("3_ui_tab1.py"), _ld("3_ui_tab2.py"), _ld("3_ui_tab3.py"), _ld("3_ui_tab4.py"), _ld("3_ui_tab5.py")

HTML = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Анализатор раздач</title>
<style>{css3.CSS}</style></head><body>
<div class="tabs">
  <button id="t3" class="tab act" onclick="sw(3)">Игры</button>
  <button id="t1" class="tab" onclick="sw(1)">Тест 1</button>
  <button id="t4" class="tab" onclick="sw(4)">Тест 2</button>
  <button id="t5" class="tab" onclick="sw(5)">Тест 3</button>
  <button id="t2" class="tab" onclick="sw(2)">База XML / Поиск архива</button>
  <div style="margin-left:auto;display:flex;gap:6px;align-items:center">
    <span id="stmLoad" class="pill pn" style="background:#141920;color:#fff;border:1px solid #2d3748;min-width:220px;text-align:center">❤ Steam: 200/200</span>
    <span id="dbBadge" class="pill pn">Загрузка...</span>
  </div>
</div>
{t3.HTML}{t1.HTML}{t4.HTML}{t5.HTML}{t2.HTML}
<script>{js3.JS}</script>
<script>{gar3.JS}</script>
<script>{spop.JS}</script>
<script>{sidle.JS}</script>
<script>{t3.JS}</script>
<script>{t4.JS}</script>
<script>{t5.JS}</script>
<script>
const _sw0=sw,TN={{3:'1: Игры',1:'2: Тест 1',4:'3: Тест 2',5:'4: Тест 3',2:'5: База XML'}};
sw=function(n){{const t0=performance.now();_sw0(n);requestAnimationFrame(()=>fetch('/api/perf',{{method:'POST',body:JSON.stringify({{tab:TN[n]||n,ms:Math.round(performance.now()-t0)}})}}));}};
initColResize();sw(3);loadMain();
</script>
</body></html>"""

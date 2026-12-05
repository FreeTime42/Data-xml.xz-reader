# BUILD: v3.7-tab-render-telemetry | DATE: 2026-12-05 19:30 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v37_logs_tab_switch_render_time_to_server_console_u8) — Wraps sw(n) to measure tab render duration in ms and report to /api/perf
import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
def _ld(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

css3, js3, spop = _ld("3_ui_css.py"), _ld("3_ui_js.py"), _ld("3_steam_pop.py")
t1, t2, t3, t4 = _ld("3_ui_tab1.py"), _ld("3_ui_tab2.py"), _ld("3_ui_tab3.py"), _ld("3_ui_tab4.py")

HTML = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Анализатор раздач</title>
<style>{css3.CSS}</style></head><body>
<div class="tabs">
  <button id="t3" class="tab act" onclick="sw(3)">Сортировка</button>
  <button id="t2" class="tab" onclick="sw(2)">База XML / Поиск архива</button>
  <button id="t1" class="tab" onclick="sw(1)">Ветки (живая база)</button>
  <button id="t4" class="tab" onclick="sw(4)">Steam</button>
  <span id="dbBadge" class="pill pn" style="margin-left:auto">Загрузка...</span>
</div>
{t3.HTML}{t2.HTML}{t1.HTML}{t4.HTML}
<script>{js3.JS}</script>
<script>{spop.JS}</script>
<script>{t3.JS}</script>
<script>{t4.JS}</script>
<script>
const _sw0=sw,TN={{1:'1: Ветки',2:'2: База XML',3:'3: Сортировка',4:'4: Steam'}};
sw=function(n){{const t0=performance.now();_sw0(n);requestAnimationFrame(()=>fetch('/api/perf',{{method:'POST',body:JSON.stringify({{tab:TN[n]||n,ms:Math.round(performance.now()-t0)}})}}));}};
initColResize();sw(3);loadMain();
</script>
</body></html>"""

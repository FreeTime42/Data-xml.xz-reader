# TARGET: 3_ui.py
# BUILD: v3.0-isolated-tab-scripts | DATE: 2026-12-05 10:20 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v30_isolates_tab3_script_tag_from_core_js_u8) — Separates core JS and Tab 3 JS into independent script tags so Tab 3 edits never affect Tabs 1 & 2
from importlib.util import spec_from_file_location, module_from_spec
import os

BASE = os.path.dirname(os.path.abspath(__file__))
def _ld(k, fn):
    sp = spec_from_file_location(k, os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m)
    return m

css3, js3 = _ld("css3", "3_ui_css.py"), _ld("js3", "3_ui_js.py")
t1, t2, t3 = _ld("t1", "3_ui_tab1.py"), _ld("t2", "3_ui_tab2.py"), _ld("t3", "3_ui_tab3.py")

HTML = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<title>Каталог и читалка раздач</title>
<style>{css3.CSS}</style>
</head>
<body>
<div class="tabs" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid #2d323b">
  <div id="t1" class="tab act" onclick="sw(1)">Ветки (живая база)</div>
  <div id="t2" class="tab" onclick="sw(2)">База XML / Поиск архива</div>
  <div id="t3" class="tab" onclick="sw(3)">Сортировка</div>
  <span id="dbBadge" class="pill pn" style="margin-left:auto">Загрузка...</span>
</div>
{t1.HTML}
{t2.HTML}
{t3.HTML}
<script>{js3.JS}</script>
<script>{getattr(t3, 'JS', '')}</script>
</body>
</html>
"""

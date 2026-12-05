# TARGET: 3_ui_tab2.py
# BUILD: v1.2-tab2-panel-spacing | DATE: 2026-12-05 09:59 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab2_3_v12_adds_panel_margins_and_separates_legend_u8) — Adds vertical margins between panels so status text and section header do not merge

HTML = r"""
<div id="v2" style="display:none">
  <div class="panel" style="margin-bottom:12px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
      <div id="xst" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px">Проверка папки xml/...</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button id="xb1" class="btn bb" onclick="runXml('db',false)">1. Обновить БД поиска (быстро)</button>
        <button id="xb2" class="btn bg" onclick="runXml('info',true)">2. Загрузить Info для выбранных (<span id="sc">0</span>)</button>
        <button class="btn bd" onclick="rstXml()">Остановить / Сбросить</button>
      </div>
    </div>
    <div class="pbar"><div id="xpf" class="pf"></div></div>
    <div id="xmsg" class="fldr" style="margin-top:6px"></div>
  </div>
  <div class="panel" style="margin-bottom:12px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #2a2e35">
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
        <button id="bk" class="btn bb" style="display:none" onclick="spath.pop();loadCats()">◂ Назад</button>
        <div id="crumb" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px">Разделы в SQLite</div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button class="btn bb" onclick="selAllCats()">Выбрать все</button>
        <button class="btn bd" onclick="sel.clear();updSelCnt();renderCats(true)">Снять галочки</button>
      </div>
    </div>
    <div id="cats" class="cats"></div>
  </div>
  <div class="panel">
    <div class="bar" style="margin-bottom:8px">
      <input id="sq" placeholder="Поиск по всей базе SQLite (или внутри открытого раздела)..." onkeydown="if(event.key==='Enter')doSearch()">
      <button class="btn bb" onclick="doSearch()">Найти</button>
      <span id="sst" class="stat"></span>
    </div>
    <div id="sres"></div>
  </div>
</div>
"""

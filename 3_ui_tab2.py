# BUILD: v1.3-move-search-to-tab3 | DATE: 2026-12-07 22:02
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab2_3_v13_moves_search_panel_to_tab3_poisk_u8) — Removes duplicate search panel from База XML after moving it to 3rd tab Поиск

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
  <div class="panel">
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
</div>
"""

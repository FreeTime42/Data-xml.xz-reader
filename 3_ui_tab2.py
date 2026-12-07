# BUILD: v1.4-four-modular-action-buttons | DATE: 2026-12-07 22:18
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab2_3_v14_four_modular_buttons_db_slot_info_reset_u8) — Configures 4 clean action buttons in База XML / Настройки: 1. База данных, 2. Модули, 3. Скачать Info, and red 4. Сбросить

HTML = r"""
<div id="v2" style="display:none">
  <div class="panel" style="margin-bottom:12px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
      <div id="xst" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px">Проверка папки xml/...</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button id="xb1" class="btn bb" onclick="runXml('db',false)">1. База данных</button>
        <button id="xb_slot2" class="btn pn" onclick="runTab2Slot2()">2. Модули</button>
        <button id="xb2" class="btn bg" onclick="runXml('info',true)">3. Скачать Info (<span id="sc">0</span>)</button>
        <button id="xb4" class="btn bd" onclick="rstXml()">4. Сбросить</button>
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
<script>
function runTab2Slot2(){
  const xm=document.getElementById('xmsg');
  if(xm)xm.textContent='Слот «2. Модули» готов к подключению модуля.';
}
</script>
"""

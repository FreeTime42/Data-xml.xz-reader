# BUILD: v3.0-modular-router-map-for-tab3 | DATE: 2026-12-09 15:35
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_3_v30_converts_tab3_into_modular_router_map_u8) — Replaces monolithic 46 KB 3_ui_tab3.py with a 4.6 KB PARTS_MAP router that loads JS_PART from 3_ui_tab3_0..5

import os
from importlib.util import spec_from_file_location, module_from_spec

# КАРТА МОДУЛЕЙ ВКЛАДКИ 1 (ИГРЫ) — где искать функции:
PARTS_MAP = (
    ("3_ui_tab3_0.py", "MRK, M3, TF3, initTab3, renderTagBar3, badgesHtml3, togHide3"),
    ("3_ui_tab3_1.py", "mkBox3, openTagPop3, openTagDlg3, moveTag3, openSaveDlg3, openLoadDlg3"),
    ("3_ui_tab3_2.py", "cpBtn3, isGameCat, cleanStm, actPair3, rowLinks3, addonKind3, isMmo3, moveJunkEnd"),
    ("3_ui_tab3_3.py", "stCell3, setGrpStyle3, mkSub3, _renderFldrTags3, _moveStmToStatusCol3"),
    ("3_ui_tab3_4.py", "GPS3, paintColHdr3, ak3, makeTr3 (плашки АДДОН и СБОРНИК)"),
    ("3_ui_tab3_5.py", "paintWin3, jumpWin3, checkScroll3, filterItems3, buildGroups3, render3"),
)

HTML = r"""
<div id="v3" style="display:none">
  <div class="bar">
    <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;width:100%">
      <button id="m3_show" class="btn bb" onclick="setM3('show')">Показано (<span id="c3_show">0</span>)</button>
      <button id="m3_hid" class="btn pn" onclick="setM3('hid')">Скрыто (<span id="c3_hid">0</span>)</button>
      <button id="m3_tag" class="btn pn" onclick="setM3('tag')">Мой список (<span id="c3_tag">0</span>)</button>
      <div id="t3_bar" style="display:inline-flex;gap:5px;flex-wrap:wrap;align-items:center"></div>
      <button class="btn pn" onclick="openTagPop3(event,'')" title="Создать новый тег" style="padding:3px 8px;color:#fc8181;font-weight:700">+</button>
      <div style="margin-left:auto;display:flex;gap:6px;align-items:center">
        <button class="btn bb" onclick="openSaveDlg3()">Сохранить</button>
        <button class="btn bd" onclick="openLoadDlg3()">Загрузить</button>
        <span id="b_add_t3" style="display:none!important"></span>
      </div>
    </div>
  </div>
  <style>#v3 thead th{top:46px;z-index:12}#b_add_t3{display:none!important}#v3 button[data-sq]{background:#181c22;color:#718096;border:1px solid #2d3748}#v3 td:has(span[data-rq]:not(:empty)) button[data-sq]{background:#1b4d89!important;color:#fff!important;border-color:#4299e1!important}#v3 td:has(span[data-rq] [style*="fc8181"]) button[data-sq],#v3 button[data-sq][style*="4a1c24"]{background:#4a1c24!important;color:#feb2b2!important;border-color:#9b2c2c!important}</style>
  <div id="srch3_bar" style="position:sticky;top:0;z-index:15;background:#0f1115;padding:7px 0;height:46px;box-sizing:border-box;margin:0;border-bottom:1px solid #232934;display:flex;gap:8px;align-items:center;width:100%">
    <input id="q3" placeholder="Поиск во вкладке Сортировка..." oninput="render3(true)" style="flex:1">
    <select id="s3" onchange="onSelSort3(this.value)">
      <option value="seeds">По сидам</option>
      <option value="downloads">По скачиваниям</option>
      <option value="stm_pct">По оценке Steam (%)</option>
      <option value="stm_cnt">По отзывам Steam</option>
      <option value="size_mb">По размеру</option>
      <option value="name">По названию</option>
    </select>
    <span id="st3" class="stat">Загрузка...</span>
  </div>
  <div class="wrap">
    <table>
      <thead>
        <tr>
          <th style="width:auto">Игра / Ветка</th>
          <th style="width:13%">Раздел</th>
          <th style="width:22%"><div style="display:flex;align-items:center;justify-content:space-between;gap:8px"><span>Статус</span><span id="stm_tbl_hp"></span></div></th>
          <th onclick="togColSort3('size_mb')" title="Сортировать по размеру" style="width:102px;white-space:nowrap;text-align:right;cursor:pointer;user-select:none;padding:8px 8px 8px 6px"><div style="position:relative;padding-left:20px"><button id="sum_sz3" class="btn" onclick="event.stopPropagation();togSumCol3('sz')" title="Суммировать Размер" style="position:absolute;left:0;top:50%;transform:translateY(-50%);z-index:2;width:17px;height:17px;padding:0;font-size:10.5px;font-weight:700;line-height:1">Σ</button><span id="lbl_sz3">Размер</span></div></th>
          <th onclick="togColSort3('seeds')" title="Сортировать по сидам" style="width:86px;white-space:nowrap;text-align:right;cursor:pointer;user-select:none;padding:8px 8px 8px 6px"><div style="position:relative;padding-left:20px"><button id="sum_sd3" class="btn" onclick="event.stopPropagation();togSumCol3('sd')" title="Суммировать Сиды" style="position:absolute;left:0;top:50%;transform:translateY(-50%);z-index:2;width:17px;height:17px;padding:0;font-size:10.5px;font-weight:700;line-height:1">Σ</button><span id="lbl_sd3">Сиды</span></div></th>
          <th onclick="togColSort3('downloads')" title="Сортировать по скачиваниям" style="width:106px;white-space:nowrap;text-align:right;cursor:pointer;user-select:none;padding:8px 10px 8px 6px"><div style="position:relative;padding-left:20px"><button id="sum_dl3" class="btn" onclick="event.stopPropagation();togSumCol3('dl')" title="Суммировать Скачано" style="position:absolute;left:0;top:50%;transform:translateY(-50%);z-index:2;width:17px;height:17px;padding:0;font-size:10.5px;font-weight:700;line-height:1">Σ</button><span id="lbl_dl3">Скачано</span></div></th>
        </tr>
      </thead>
      <tbody id="tb3"></tbody>
    </table>
  </div>
  <button id="jmp3_top" class="btn pn" onclick="jumpWin3('top')" title="В начало" style="position:fixed;right:16px;top:96px;opacity:.72;z-index:950;width:28px;height:26px;padding:0;font-size:13px;font-weight:700">⤒</button>
  <button id="jmp3_bot" class="btn pn" onclick="jumpWin3('bot')" title="В конец" style="position:fixed;right:16px;bottom:16px;opacity:.72;z-index:950;width:28px;height:26px;padding:0;font-size:13px;font-weight:700">⤓</button>
</div>
"""

def _load_tab3_js():
    base = os.path.dirname(os.path.abspath(__file__))
    chunks = []
    for idx, (fn, desc) in enumerate(PARTS_MAP):
        fp = os.path.join(base, fn)
        if not os.path.exists(fp):
            raise FileNotFoundError(f"[3_ui_tab3.py] Не найден модуль {fn} ({desc})")
        sp = spec_from_file_location(f"tab3_part_{idx}", fp)
        mod = module_from_spec(sp); sp.loader.exec_module(mod)
        chunks.append(getattr(mod, "JS_PART", ""))
    return "\n".join(chunks)

JS = _load_tab3_js()

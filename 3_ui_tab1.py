# BUILD: v1.4-fix-sort-id-and-width | DATE: 2026-12-05 15:25 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab1_3_v14_restores_sort_select_id_and_32pct_col_u8) — Fixes select id="sort" expected by 3_ui_js.py while keeping the 32% title column width

HTML = r"""
<div id="v1">
  <div class="bar">
    <input id="q" placeholder="Поиск по названию, разделу или автору..." oninput="render(true)">
    <div class="cwrap"><button id="cbtn" class="cbtn" onclick="togCMenu(event)">Все разделы ▾</button><div id="cmenu" class="cmenu"></div></div>
    <select id="sort" onchange="render(true)">
      <option value="seeds">По сидам</option>
      <option value="downloads">По скачиваниям</option>
      <option value="size_mb">По размеру</option>
      <option value="leech">По личам</option>
      <option value="name">По названию</option>
    </select>
    <select id="dir" onchange="render(true)">
      <option value="-1">По убыванию</option>
      <option value="1">По возрастанию</option>
    </select>
    <span id="st" class="stat">Загрузка...</span>
  </div>
  <div class="wrap">
    <table>
      <thead>
        <tr>
          <th style="width:32%">Игра / Ветка</th>
          <th style="width:22%">Раздел</th>
          <th class="num" style="width:13%">Размер</th>
          <th class="num" style="width:6%">Сиды</th>
          <th class="num" style="width:6%">Личи</th>
          <th class="num" style="width:8%">Скачано</th>
          <th style="text-align:right;width:13%">Действия</th>
        </tr>
      </thead>
      <tbody id="tb"></tbody>
    </table>
  </div>
</div>
"""

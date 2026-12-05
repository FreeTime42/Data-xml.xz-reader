# TARGET: 3_ui_tab1.py
# BUILD: v1.0-tab1-branches | DATE: 2026-12-05 09:48 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab1_3_v10_extracts_branches_view_html_u8) — Standalone HTML layout for Tab 1 (Branches / Live DB)

HTML = r"""
<div id="v1">
  <div class="bar">
    <input id="q" placeholder="Поиск по названию, разделу или автору...">
    <div class="cbox">
      <button id="cbtn" class="cbtn" onclick="togCMenu(event)">Все разделы ▾</button>
      <div id="cmenu" class="cmenu"></div>
    </div>
    <select id="sort">
      <option value="seeds">По сидам</option>
      <option value="downloads">По скачиваниям</option>
      <option value="size_mb">По размеру</option>
      <option value="leeches">По личам</option>
      <option value="name">По названию</option>
    </select>
    <select id="dir">
      <option value="-1">По убыванию</option>
      <option value="1">По возрастанию</option>
    </select>
    <span id="st" class="stat">Загрузка...</span>
  </div>
  <div class="wrap">
    <table>
      <thead>
        <tr>
          <th>Игра / Ветка</th>
          <th>Раздел</th>
          <th class="num">Размер</th>
          <th class="num">Сиды</th>
          <th class="num">Личи</th>
          <th class="num">Скачано</th>
          <th style="text-align:right">Действия</th>
        </tr>
      </thead>
      <tbody id="tb"></tbody>
    </table>
  </div>
</div>
"""

# -*- coding: utf-8 -*-
# TARGET: 3_ui.py
# BUILD: v2.5-hierarchical-cat-picker | DATE: 2026-12-04 20:50 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_3_v25_drilldown_category_picker_u8) — Replaces flat category select with interactive multi-level drill-down picker
import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
def _ld(n, fn):
    s = spec_from_file_location(n, os.path.join(BASE, fn))
    m = module_from_spec(s); s.loader.exec_module(m); return m

_c = _ld("css3", "3_ui_css.py")
_j = _ld("js3", "3_ui_js.py")

HTML = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Каталог и База XML</title>
<style>__CSS__</style></head><body>
<div class="nav">
  <button class="tab act" id="t1" onclick="sw(1)">Ветки (живая база)</button>
  <button class="tab" id="t2" onclick="sw(2)">База XML / Поиск архива</button>
  <span class="stat" id="dbBadge"></span>
</div>
<div id="v1">
  <div class="bar">
    <input id="q" placeholder="Поиск по названию или разделу...">
    <div class="cpick" id="cpick">
      <button type="button" class="cbtn" id="cbtn" onclick="togCMenu(event)">Все разделы ▾</button>
      <div class="cmenu" id="cmenu" onclick="event.stopPropagation()"></div>
    </div>
    <select id="sort"><option value="seeds">Сорт: Сиды</option><option value="downloads">Сорт: Скачивания</option><option value="size_mb">Сорт: Размер</option><option value="leeches">Сорт: Личи</option><option value="name">Сорт: Название</option></select>
    <select id="dir"><option value="-1">По убыванию</option><option value="1">По возрастанию</option></select>
    <div class="stat" id="st"></div>
  </div>
  <div class="wrap"><table><thead><tr>
    <th>Игра / Ветка</th><th>Раздел</th><th class="num">Размер</th><th class="num">Сиды</th><th class="num">Личи</th><th class="num">Скачано</th><th style="text-align:right">Действия</th>
  </tr></thead><tbody id="tb"></tbody></table></div>
</div>
<div id="v2" style="display:none">
  <div class="box">
    <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between">
      <div id="xst" style="font-size:13px;color:#8ab4f8;font-weight:600">Проверка папки xml/...</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button class="tab act" id="xb1" onclick="runXml('db',false)">1. Обновить БД поиска (быстро)</button>
        <button class="tab" style="background:#2f855a;color:#fff" id="xb2" onclick="runXml('arc',true)">2. Загрузить Info для выбранных (<span id="sc">0</span>)</button>
        <button class="btn bd" id="xb3" style="padding:7px 12px;font-size:13px" onclick="rstXml()">Остановить / Сбросить</button>
      </div>
    </div>
    <div class="pbar"><div class="pf" id="xpf"></div></div>
    <div id="xmsg" class="fldr"></div>
  </div>
  <div class="box">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
      <div><button class="tab" id="bk" style="display:none;margin-right:8px" onclick="spath.pop();loadCats()">Назад</button><strong id="crumb" style="color:#8ab4f8;font-size:13px">Разделы в SQLite (отметьте нужные для Info)</strong></div>
      <div style="display:flex;gap:6px"><button class="tab" onclick="selAllCats()">Выбрать всё</button><button class="tab" onclick="sel.clear();updSelCnt();renderCats(true)">Снять галочки</button></div>
    </div>
    <div class="cats" id="cats"></div>
  </div>
  <div class="bar"><input id="sq" placeholder="Поиск по xml/*.db (слова в любом порядке)..." onkeydown="if(event.key==='Enter')doSearch()"><button class="tab act" onclick="doSearch()">Найти</button><div class="stat" id="sst"></div></div>
  <div id="sres"></div>
</div>
<script>__JS__</script></body></html>""".replace('__CSS__', _c.CSS).replace('__JS__', _j.JS)

# BUILD: v2.3-sync-latest-arch-and-telemetry | DATE: 2026-12-05 19:35 | ENCODING: UTF-8 (no BOM)
# CODE: (map_0_v23_records_console_v46_telemetry_and_game_only_steam_btn_u8) — Updates master project map with modular updater v4.2, console v4.6 cyan task block, tab/XML perf logs, and game-only Steam button rule
import glob, os

BASE = os.path.dirname(os.path.abspath(__file__))

PROJECT_MAP = """
=== ГЛАВНЫЙ НАВИГАТОР ПРОЕКТА (0_map.py) ===

[1. ИНСТРУКЦИЯ ДЛЯ НОВОГО ЧАТА (ХОЛОДНЫЙ СТАРТ)]
- Проект: Локальный веб-каталог раздач RuTracker (Python stdlib HTTP-сервер + SQLite/JSON + парсер .xml.xz + Steam API).
- Как править код: Пользователь НЕ правит файлы вручную. Всегда выдавать патчи `# TARGET: file.py` (или `# TARGET: file.py | BLOCK: name`) для вставки через Ctrl+V в `0_update.py`.
- Правило тега куска и статуса: Первой строкой каждого блока кода писать `# [КУСОК #NN] ВСТАВИТЬ В КОНСОЛЬ (Ctrl+V) -> ПОТОМ <действие>`, второй строкой `# STEP: [КУСОК #NN] <суть> | NEXT: <следующий кусок>`, а в тексте над кодом дублировать номер куска и инструкцию.
- Жёсткий лимит 5 КБ: Любой обновляемый файл/блок должен быть строго < 5.00 КБ (`0_chk_meta.py`). В JS внутри `.py` не писать одиночный `/` (использовать `String.fromCharCode(47)`). В многострочных строках внутри патчей не писать `# TARGET:` с 0-го символа (сдвигать на 2 пробела).
- Как читать файлы ПК: Выдать патч `# TARGET: 42_analyzer.py` с `print(...)` — обновлятор сам запустит его с `--auto` и скопирует stdout в буфер пользователя (лимит вывода 4500 символов).
- Предпочтения пользователя:
  1) Вкладка «Сортировка» (`t3`) стоит первой и открывается по умолчанию (`sw(3)`).
  2) Регионы Steam: строго `RU -> US -> KZ` (без `UA`), язык всегда `l=russian`.
  3) Цены: оригинальная валюта региона + `(~XXX ₽)` в скобках по суточному кэшу ЦБ (`fx_rub`).
  4) Окно Steam: двойной макет (скриншоты слева + описание/отзывы/метки справа), закрывается по `Esc`, по клику на кнопку `Steam` обновляется в обход кэша (`&force=1`).
  5) Кнопка `Steam` в строках таблиц показывается ТОЛЬКО для игровых разделов (`isGameCat`), скрыта для книг, фильмов, музыки и т.д.
  6) В консоль сервера (`3_viewer.py`) выводится время прогрузки вкладок и базы XML в мс.

[2. КАРТА ФАЙЛОВ ПРОЕКТА]
- Ядро: `000_Start_Gemini.py` (v1.1), `0_update.py` (v4.2), `0_upd_io.py` (v1.0), `0_chk_meta.py`, `0_chk_py.py`, `0_chk_js.py`, `42_analyzer.py`.
- Консоль/Парсер: `1_console.py` [helpers, menu] (v4.6 — ровный список обн. + голубой блок задачи, пункт `42` -> анализатор), `2_branches.py`, `2_grab.py` [clip, worker], `2_test_parse.py` [parser, builder].
- Сервер/Steam: `3_viewer.py` [diag, routes], `3_bridge.py` [helpers, enrich, slide, slide_meta, slide_css, slide_view, search], `3_marks.py`, `3_steam.py` [cache, api], `3_steam_dict.py`, `3_xml_mgr.py`, `3_xml_work.py`.
- Фронтенд: `3_ui.py` (v3.7), `3_ui_css.py` [base, tabs, table, xml_cats], `3_ui_js.py` [helpers, col_res, branches, render_tbl, xml_api], `3_ui_tab1.py`, `3_ui_tab2.py`, `3_ui_tab3.py` [html, tags, tag_dlg, save_dlg, helpers_tbl, render], `3_ui_tab4.py` [html, hist, tpl_12, tpl_34], `3_steam_pop.py` [core, left, right].

[3. ОТСЫЛКИ ДАЛЬШЕ]
- Схемы БД, JSON, ключи кэша Steam и API-маршруты -> `0_map_db.py` (`SUBMAP_DB`).
- Устройство UI, DOM ID, `localStorage` и функции JS -> `0_map_ui.py` (`SUBMAP_UI`).
- Следующая задача: Добавить колонку «Отзывы» (% + кол-во отзывов Steam) для видимых строк в «Сортировке» с очередью при скролле и кэшем `rv:`.
"""

def get_map(part=None):
    if part == 'all':
        files = sorted(glob.glob(os.path.join(BASE, '0_map*.py')))
        return "\n\n".join(open(f, encoding='utf-8').read() for f in files)
    return PROJECT_MAP.strip()

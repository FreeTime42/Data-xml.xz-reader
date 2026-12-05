# BUILD: v1.1-submap-ui-and-game-filter | DATE: 2026-12-05 19:35 | ENCODING: UTF-8 (no BOM)
# CODE: (map_ui_0_v11_documents_tab_telemetry_and_isgamecat_filter_u8) — Updates UI sub-map with sw(n) telemetry wrapper, isGameCat() filter, and Tab 3 review column readiness

SUBMAP_UI = """
=== ПОДРОБНАЯ КАРТА ВЕБ-ИНТЕРФЕЙСА И JS-БЛОКОВ (0_map_ui.py) ===

[1. ВКЛАДКИ И КОНТЕЙНЕРЫ (3_ui.py v3.7)]
- Шапка `.tabs`:
  * `#t3` (`sw(3)`) -> `#v3`: Вкладка **«Сортировка»** (стоит первой, открывается при старте).
  * `#t2` (`sw(2)`) -> `#v2`: Вкладка **«База XML / Поиск архива»**.
  * `#t1` (`sw(1)`) -> `#v1`: Вкладка **«Ветки (живая база)»**.
  * `#t4` (`sw(4)`) -> `#v4`: Вкладка **«Steam»** (4 переключаемых макета карточек `CUR_PG4 = 1..4`).
  * `#dbBadge`: Индикатор статуса базы справа в шапке.
- Телеметрия в `3_ui.py`: обёртка над `sw(n)` замеряет время рендера вкладки через `performance.now()` + `requestAnimationFrame` и отправляет в `POST /api/perf`.

[2. КЛЮЧИ LOCALSTORAGE БРАУЗЕРА]
- `rt_steam_cc`: Выбранный регион Steam (`RU`, `US`, `KZ`).
- `rt_steam_hist3`: Последние 3 поисковых запроса во вкладке `Steam`.
- `rt_cols_v3_<ti>`: Сохранённая ширина колонок таблиц (`initColResize()` в `3_ui_js.py`).

[3. КЛЮЧЕВЫЕ ФУНКЦИИ И БЛОКИ ФРОНТЕНДА]
- `3_ui_js.py`:
  * `helpers`: `esc(s)`, `sw(n)`, `loadMain()`, `mkCp(t)`, `mkBtns(it)`.
  * `col_res`: `initColResize()`.
  * `branches`: фильтрация и группировка для вкладки `#v1` (`#q`, `#sort`, `#dir`, `#st`).
  * `render_tbl`: `APOS_RX`, `render(rst)`, `renderTbl(grps, tot)` — вызывает `mkActPair(..., g.folders)`.
- `3_ui_tab3.py` (Вкладка «Сортировка» — править строго по блокам!):
  * `html`: Панель фильтров и таблица `#tb3` (сейчас 7 колонок; для колонки «Отзывы» добавить 8-ю колонку `Отзывы` перед `Размер` и обновить `colspan="8"`).
  * `helpers_tbl`: `actPair3(cpTxt, stmTxt, tip, cat)` — проверяет `isGameCat(cat)` перед показом кнопки `Steam`.
  * `render`: `render3(rst)` — фильтрует `RAW`, группирует по веткам и рисует `#tb3`.
- `3_steam_pop.py`:
  * `core`: `isGameCat(cat)`, `cleanStm(s)`, `mkStmBtn(t)`, `mkActPair(cp, st, cat)`, `mkStmPopBox()`, `clsStmPop()` (клик вне + `Escape`).
  * `left` / `right`: `popPrice(d, fx)`, `popRev(r)`, `buildPopLeft(res)`, `buildPopRight(res)`, `openStmPop(rawTitle)` (запрос с `&force=1`).
"""

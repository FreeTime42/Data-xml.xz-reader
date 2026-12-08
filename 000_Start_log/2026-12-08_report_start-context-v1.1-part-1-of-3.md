# Стартовый отчёт проекта (2026-12-08 11:22) | v1.1 | Часть 1/3

## 1. Правила, конвейер и стандарт именования
- **Стандарт имён:** новый код -> `snake_case` без сокращений (`data_processor.py`), папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. Существующие `0_`..`99_` — легаси.
- **Буфер вставки `0_update.py`:** патч <= **5.5 КБ** на один `# [КУСОК #NN]`; после правок `.py` в `# NEXT:` писать `[ЗАПУСТИТЬ] Сервер [2]`.
- **Валидаторы:** не удалять существующие `def`/`function`, без глухого `except: pass`, шапка `# BUILD / # ENCODING / # CODE` для новых `.py`.

## 2. Архитектура, контракты данных и глобальные переменные
- **Вкладки (`3_ui.py`):** `1: Игры` (`3_ui_tab3.py`), `2: Тест 1` (`3_ui_tab1.py`), `3: Тест 2` (`3_ui_tab5.py`), `4: Поиск` (`3_ui_tab4.py`), `5: База XML / Настройки` (`3_ui_tab2.py`).
- **Сервер (`3_viewer.py` + `3_bridge.py`):** `/api/data`, `/api/search`, `/api/steam_lim`, `/api/steam_rev`, `/api/steam_revs_all`, `/api/steam_card`, `/api/steam_purge`.
- **Базы:** `database.json` = 44560 записей (18.0 МБ) | `steam_cache.json` = 1255 найдено / 1659 проверено (3.55 МБ) | `steam_rate.json` = hp=189.9 (пороги 15/80/190).
- **Схема `database.json['items'][i]`:** `{full_title, name, branches[], is_pack, folder_cat, author, size, size_mb, seeds, leeches, downloads}`.
- **Схема `steam_cache.json['rv:<norm_q>']`:** `{ts, val: {ok, id, all:{desc,total,pct}, tags[], soon, pinned}}`.
- **JS-глобалы:** `RAW[]` (все раздачи), `GPS3[]` (ветки вкладки 1), `REV_M` (Map кэша Steam), `MRK` (`{tags,hidden,item_tags}`), `STM_USED` (`200 - hp`).

## 3. Последние 10 изменений (`00_block_versions.json`)
- `2026-12-08 11:22` **bootstrap/project_report_generator.py** [full] (v1.1): Дорабатываем bootstrap/project_report_generator.py (v1.1): привязываем функции к конкретным блокам (BLOCK -> функции), добавляем контракты структур данных (database.json, steam_cache.json, JS globals) и чистим ложные сигнатуры 1/2
- `2026-12-08 11:20` **000_Start_Gemini.py** [full] (v1.2): Записываем обновлённый «Букварь» 000_Start_Gemini.py (v4.0) с 4-шаговым протоколом холодного старта через 1_console.py и генератор многотомного отчёта в 000_Start_log 2/2
- `2026-12-08 11:09` **bootstrap/context_snapshot_builder.py** [full] (v1.0): Создаём модуль генерации компактного слепка контекста bootstrap/context_snapshot_builder.py по новому стандарту именования (без раздувания служебной папки textData) 1/2
- `2026-12-08 10:58` **0_chk_meta.py** [full] (v1.0): Внедряем поддержку вложенных путей по фичам и валидацию AI-Optimized Naming Convention для новых файлов в 0_chk_meta.py (v1.9) и 0_update.py (v6.0)
- `2026-12-08 10:47` **3_ui.py** [full] (v1.30): Убираем дробные доли HP из подсказки в 3_ui.py (v4.24) — режем строго вниз Math.floor (199.60 -> 199) для отображения, оставляя точное число в данных
- `2026-12-08 10:35` **3_steam.py** [cache] (v1.5): Округляем дробное HP до 2 знаков после запятой в 3_steam.py (BLOCK: cache) 1/2
- `2026-12-08 10:29` **3_ui_tab3.py** [helpers_tbl_status] (v1.20): Переносим полоску ❤ Steam (#stm_tbl_hp) из заголовка «Статус» в правую часть заголовка первого столбца «Игра / Ветка» в 3_ui_tab3.py (BLOCK: helpers_tbl_status)
- `2026-12-08 08:29` **3_steam_dict.py** [full] (v1.15): Включаем реальный фоновый прогон с порогом 190 HP (rem >= 191) через mode='vis' внутри _bg_worker() в 3_steam_dict.py (v4.0), не трогая 3_steam.py
- `2026-12-08 07:40` **3_steam.py** [api] (v1.14): Исправляем KeyError 'rem' в _bg_worker_loop (меняем на rate_stat()['used'] > 5) в 3_steam.py (BLOCK: api), чтобы фоновый сканер сразу стартовал 2/2
- `2026-12-08 01:53` **3_ui_js.py** [col_res] (v1.1): Исправляем конфликт width:auto и процентов при ресайзе столбцов в 3_ui_js.py (BLOCK: col_res), задаём компактную ширину «Статус» (16%) и широкую «Метки» (20%) 2/2

## 4. Реестр модулей, блоков и сигнатур функций

### `000_Start_Gemini.py` (v4.0-four-step-cold-start-with-chunked-logs | 2.7 КБ)
- Назначение: Cold-start bootstrap instructing Gemini to follow the 4-step Cascading Debugging protocol starting from 00_block_versions.json instead of requesting entire files

### `000_help.py` (v1.0-protected-emergency-rescue-tool | 4.7 КБ)
- Назначение: Protected standalone recovery script: checks all .py files, restores 1_console.py if broken, clears stale server locks, and copies diagnostics
- Вне блоков: `check_all()`

### `0_chk_js.py` (v1.2-js-func-length-and-nesting-check | 3.7 КБ)
- Назначение: Blocks JS functions >150 lines, warns on >75 lines or >5 curly nesting levels, and checks bracket/quote balance
- Вне блоков: `_scan_js(js, start_line), check_code(fn, code)`

### `0_chk_meta.py` (v1.9-ai-naming-convention-and-subdirs | 4.9 КБ)
- Назначение: Validates snake_case for new code files, kebab-case for folders/docs, and YYYY-MM-DD_cat_slug.md for reports while keeping legacy numbered files working
- Вне блоков: `check_naming(rel_path, base), check_hash(fn, body, bn=""), check_size(fn, body), _extract_funcs(txt), apply_target(base, fn, bn, body)`

### `0_chk_py.py` (v1.0-python-ast-validator | 0.5 КБ)
- Назначение: External validator module checking Python syntax before disk write
- Вне блоков: `check_code(fn, code)`

### `0_map.py` (v4.1-rename-tab5-to-xml-settings | 9.5 КБ)
- Назначение: Updates 0_map.py documentation for 5th tab База XML / Настройки
- Вне блоков: `_scan_one(fp), build_manifest(), show_map()`

### `0_upd_io.py` (v1.8-console-hwnd-clipboard-fix | 3.6 КБ)
- Назначение: Passes GetConsoleWindow() to Win32 OpenClipboard and flushes getwch buffer cleanly on paste
- Вне блоков: `save_st(ok, lbl, crc="", step="", nxt="", err="", full_err=""), get_clip(), to_clip(txt), wait_any_exit(prompt, action_line="")`

### `0_update.py` (v6.0-support-feature-subpaths-and-naming-standard | 8.3 КБ)
- Назначение: Preserves relative directory paths in # TARGET: (e.g. steam-core/review_cache.py) so new feature modules can be created inside kebab-case folders
- Вне блоков: `step_msg(txt), load_mod(fn), log_ver_direct(fn, bn, desc), fmt_action(err_log, diag_log, next_s, step_s, sync_id)`

### `1_console.py` (v3.0-clean-cls-execv | 10.0 КБ)
- Назначение: Restores seamless os.execv process replacement and clears screen before menu
- Блок `helpers`: `_fdate(p), _cut80(s, lim=78), get_upd_hist(), fmt_upd_and_task(hist), db_status_line(), stop_server(), run_py(fn, new_win=False)`
- Блок `menu`: `run_py(fn, new_win=False), pause(msg="Нажмите пробел или Enter для возврата..."), read_cmd(max_len=5)`

### `2_branches.py` (v2.2-group-anthologies-into-single-branch | 7.1 КБ)
- Назначение: Prevents splitting [Антология] / Anthology releases by parentheses or commas so each anthology stays in one consolidated branch
- Вне блоков: `clean_b(s), get_franchise(p0), _pick_bracket_games(txt), _extract_addon_game(clean), extract_branches(raw)`

[END OF PART 1/3]

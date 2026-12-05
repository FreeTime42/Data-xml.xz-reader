# BUILD: v1.1-submap-db-and-perf-routes | DATE: 2026-12-05 19:35 | ENCODING: UTF-8 (no BOM)
# CODE: (map_db_0_v11_adds_xml_timing_logs_and_steam_rev_route_u8) — Updates DB/API sub-map with XML timing logs (/api/cats, /api/search) and /api/steam_rev route status

SUBMAP_DB = """
=== ПОДРОБНАЯ КАРТА ДАННЫХ, БД И STEAM API (0_map_db.py) ===

[1. ЛОКАЛЬНЫЕ ФАЙЛЫ ДАННЫХ (local_data/)]
- `local_data/data/database.json`: Основной срез каталога (~34 516 записей). Поля элемента: `hash` (info_hash), `full_title` (полное название), `title`/`name` (очищенное), `branches` (ветки), `folder_cat` (путь раздела `'Игры > Игры для Windows > ...'`), `size`, `size_mb`, `seeds`, `leeches`, `downloads`, `author`, `is_pack`, `info_ready`.
- `local_data/data/user_marks.json`: Пользовательские пометки (`tags`, `item_tags`, `hidden`, `pinned`).
- `local_data/saves/*.json`: Именованные снапшоты меток (`3_marks.py`, POST `/api/saves`).
- `local_data/xml/rutracker-*.db`: Полная SQLite-база (~2 ГБ) для поиска по архиву и карточек `/slide`.
- `local_data/last_update.json`: История последних 3 обновлений (`ok`, `lbl`, `crc`, `step`, `next`, `err`, `ts`).
- `local_data/steam_cache.json`: Единый кэш Steam и курсов валют:
  * `fx_rub`: `{"RUB": 1.0, "KZT": 0.19, "USD": 95.0, "EUR": 102.0}`, TTL = 86400 сек (курс ЦБ РФ, обновляется раз в сутки).
  * `s:<cc>:<q_lower>`: сырой JSON поиска `/api/storesearch/` (TTL 7 дней).
  * `a:<cc>:<appid>`: детали игры `/api/appdetails` (TTL 7 дней).
  * `m10:<cc>:<q_lower>`: готовая карточка `main_game_card` (TTL 7 дней).
  * `rv:<norm_title>`: компактная сводка отзывов `{"ok": True, "id": appid, "all": {"desc", "total", "pct"}}` (TTL 14 дней).

[2. HTTP-МАРШРУТЫ СЕРВЕРА (3_viewer.py)]
- GET `/api/data`: Возвращает `{"items": [...], "has_db": bool, "updated_at": str}` + печатает в консоль `[/api/data] N зап. за X мс`.
- GET `/api/cats` и `/api/search`: Навигация и поиск по SQLite-базе XML + печатают в консоль время отклика (`[/api/cats] ... за X мс`, `[/api/search] ... за X мс`).
- GET `/api/marks` | POST `/api/marks` | GET `/api/saves` | POST `/api/saves`.
- GET `/api/steam_main?q=<название>&cc=<RU|US|KZ>&force=<0|1>`: Поиск главной игры (отсев `JUNK_RX`, автопереход `demo/dlc -> fullgame.appid`, цепочка `RU -> US -> KZ`, отзывы из `appreviews` с фолбэком на `steamspy`, перевод тегов через `3_steam_dict.py`).
- GET `/api/steam_rev?q=<название>&cc=<RU|US|KZ>`: Подключён в `3_viewer.py`, остаётся добавить функцию `quick_rev()` в `3_steam.py`.
- POST `/api/perf`: Принимает замеры времени отрисовки вкладок с фронта и печатает `[TAB <№>: <имя>] <X> мс` в консоль.
"""

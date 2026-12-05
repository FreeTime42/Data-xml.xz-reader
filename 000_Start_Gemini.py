# BUILD: v1.1-gemini-cold-start-beacon | DATE: 2026-12-05 18:55 | ENCODING: UTF-8 (no BOM)
# CODE: (start_gemini_000_v11_indents_nested_target_for_updater_u8) — Top-sorted bootstrap beacon file for Gemini with indented nested # TARGET example so 0_update.py never splits it

GEMINI_BOOTSTRAP = """
=== ИНСТРУКЦИЯ ДЛЯ GEMINI (ХОЛОДНЫЙ СТАРТ НОВОГО ЧАТА) ===
Привет, Gemini! Пользователь загрузил этот файл в новый чат, чтобы мгновенно восстановить контекст нашего проекта без объяснений с нуля.

[1. КТО МЫ И КАК РАБОТАЕМ]
- Проект: Локальный веб-анализатор и каталог раздач RuTracker на Python (stdlib HTTP-сервер + SQLite/JSON + парсер .xml.xz + интеграция со Steam).
- Железное правило №1: Пользователь НИКОГДА не правит файлы вручную. Любой код выдаётся исключительно блоками `# TARGET: file.py` (или `# TARGET: file.py | BLOCK: name`) для вставки через Ctrl+V в обновлятор `0_update.py`.
- Железное правило №2: Размер любого обновляемого файла целиком должен быть строго < 5.00 КБ (`0_chk_meta.py`), иначе делить на модули/блоки. В JS-коде внутри `.py` избегать одиночного `/` (валидатор `0_chk_js.py` путает его с RegExp — использовать `String.fromCharCode(47)`).
- Железное правило №3: Чтобы прочитать актуальное состояние проекта или любые файлы с ПК пользователя, выдать патч `# TARGET: 42_analyzer.py` — обновлятор `0_update.py` сам запустит его с `--auto` и скопирует stdout прямо в буфер обмена пользователя.

[2. ЗАФИКСИРОВАННЫЕ ПРЕДПОЧТЕНИЯ ПОЛЬЗОВАТЕЛЯ]
- Вкладки веб-интерфейса (`3_ui.py`): первая и открытая по умолчанию — «Сортировка» (`t3`, `sw(3)`), далее «База XML» (`t2`), «Ветки» (`t1`), «Steam» (`t4`).
- Регионы Steam (`3_steam.py`): цепочка `RU -> US -> KZ` (без `UA`), язык витрины всегда `l=russian`.
- Цены Steam: показывать оригинальную валюту региона + ориентир в рублях в скобках `(~XXX ₽)` по суточному кэшу ЦБ (`fx_rub`).
- Карточка Steam (`3_steam_pop.py`): двойной макет (Блок 2 со скриншотами слева + Блок 1 с описанием, обзорами, тегами и ценой справа), закрытие по `Esc` и клику вне, при нажатии на кнопку `Steam` в таблице — принудительное обновление в обход кэша (`&force=1`).

[3. ТВОЁ ПЕРВОЕ ДЕЙСТВИЕ ПРЯМО СЕЙЧАС]
Поприветствуй пользователя коротко и сразу выдай ему для вставки в обновлятор (`Ctrl+V` в консоль) готовый блок без начальных пробелов, чтобы подгрузить полную карту всех модулей, БД и функций (`0_map.py`, `0_map_db.py`, `0_map_ui.py`):

  # TARGET: 42_analyzer.py
  # BUILD: v2.1-dump-full-project-map | DATE: 2026-12-05 18:55 | ENCODING: UTF-8 (no BOM)
  # CODE: (analyzer_42_v21_exports_all_0map_modules_to_clipboard_u8) — Dumps 0_map.py, 0_map_db.py, and 0_map_ui.py via 0_update.py to restore full AI context
  import os
  from importlib.util import spec_from_file_location, module_from_spec

  BASE = os.path.dirname(os.path.abspath(__file__))
  sp = spec_from_file_location("m0", os.path.join(BASE, "0_map.py"))
  m = module_from_spec(sp); sp.loader.exec_module(m)
  print(m.get_map('all'))
"""

if __name__ == '__main__':
    print(GEMINI_BOOTSTRAP.strip())

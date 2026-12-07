# BUILD: v3.9-sync-code-and-4-states-protocol | DATE: 2026-12-07 21:46
# ENCODING: UTF-8 (no BOM)
# CODE: (map_0_v39_documents_sync_code_and_4_states_protocol_u8) — Documents #NN-CRC sync codes and 4 states ([Успех], [Обновление], [Проверить], [Ошибка]) in 0_map.py
import ast, glob, json, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))

PROJECT_MAP = (
    "=== ГЛАВНЫЙ НАВИГАТОР ПРОЕКТА (0_map.py — АКТУАЛЬНАЯ ВЕРСИЯ v3.9) ===\n\n"
    "[1. ЖЕЛЕЗНЫЕ ПРАВИЛА ПОВЕДЕНИЯ И РАЗРАБОТКИ]\n"
    "- ПРАВИЛО ЧЕСТНОЙ ДИАГНОСТИКИ (ОБЯЗАТЕЛЬНО): Никогда не обманывать пользователя, не придумывать оправданий и называть реальную причину сбоя. Строго запрещено сваливать вину на исправно работающие функции, модули или системные инструменты.\n"
    "- ПРАВИЛО СОХРАНЕНИЯ ФУНКЦИЙ: При обновлении файла или блока сохранять ВСЕ существующие функции и маршруты (`0_chk_meta.py` блокирует запись при потере `def`/`function` и даже при пометке `UNUSED`, если функция вызывается снаружи). Неиспользуемые функции помечать `# UNUSED: имя` / `// UNUSED: имя`.\n"
    "- ЕДИНЫЙ СТИЛЬ JS-ФУНКЦИЙ: Для объявления JS-функций верхнего уровня использовать только `function name(...)` (для однострочных хелперов допустим `const name = ... =>`). Не использовать `const name = function(...)` и `obj.method = function(...)`.\n"
    "- ПРАВИЛО ПЕРЕКРЁСТНЫХ СВЯЗЕЙ (CROSS-BLOCK DEPENDENCIES): Перед правкой блока проверять в `00_manifest.json`, какие функции вызываются из соседних блоков, и указывать их в `// EXPORTS: fn1, fn2`. Разделять вёрстку и логику на независимые блоки.\n"
    "- ПРАВИЛО ДРОБЛЕНИЯ JS: JS-функция не должна превышать **150 строк** (`0_chk_js.py` блокирует >150 строк, предупреждает на >75 строк или при глубине `{` > 5). Крупные функции дробить на подфункции по 30–50 строк.\n"
    "- ПРАВИЛО РЕЖИМОВ: Если в функции есть параметр `mode`, перед функцией обязательно перечислить все допустимые значения: `# MODES: 'db', 'arc', 'info'`.\n"
    "- ПРАВИЛО АТОМАРНОЙ ЗАПИСИ: На Windows запись критичных JSON/DB файлов выполнять через `tmp` + `os.replace(tmp, final)` с ретраем от `PermissionError` (`WinError 5`).\n"
    "- ВИДИМОСТЬ ОШИБОК И КОНТРАКТЫ: Запрещён глухой `except Exception: pass` — в критичной логике писать `print(f\"[ERR] fn: {e}\")`, в некритичной — `print(f\"[DEBUG] fn: {e}\")`. Исключение допускается только для обработчиков завершения/сокетов (`stop_server`, `graceful_stop`, `_send`, `clean_tmp`).\n"
    "- ПРАВИЛО ПЕРЕЗАПУСКА СЕРВЕРА (БЕЗ ВРЕДНОГО F5): Веб-сервер (`3_viewer.py`) кэширует `.py`-модули в памяти — простой `F5` в браузере НЕ подхватывает правки! После любого изменения `.py`-файла в `# NEXT:` всегда писать: `[ЗАПУСТИТЬ] Сервер [2]`.\n"
    "- ПРОТОКОЛ СИНХРОНИЗАЦИИ И 4 СОСТОЯНИЙ (`0_update.py`): В самом низу консоли выводится код синхронизации `#NN-CRC` и одно из 4 состояний: `[Успех]` (зелёный), `[Обновление] 1/3` (оранжевый — часть серии или диагностический срез), `[Проверить]` (жёлтый — перезапуск сервера `[2]` / проверка), `[Ошибка]` (красный — сбой). При `[Обновление]` и `[Ошибка]` код синхронизации дописывается в самый конец отчёта в буфере обмена; при `[Успех]` и `[Проверить]` в буфер кладётся сам код `#NN-CRC [Статус]` для быстрой синхронизации в чате.\n"
    "- Как править код: Всегда выдавать патчи с заголовком TARGET (или TARGET | BLOCK) с меткой `# [КУСОК #NN]`, `# STEP:` (с дробью `1/3`, `2/3` для серий) и `# NEXT:` для вставки через Ctrl+V в консоль (`1_console.py` -> `0_update.py`). Мягкий лимит блока = **15.00 КБ**, жёсткий = **16.50 КБ**. Файл `000_help.py` защищён от перезаписи.\n\n"
    "[2. ПРОТОКОЛ КАСКАДНОЙ ДИАГНОСТИКИ (CASCADING DEBUGGING — 4 ШАГА)]\n"
    "Когда пользователь присылает ошибку, НЕ просить весь файл целиком. Действовать по каскаду:\n"
    "- ШАГ 1 — ЧЁРНЫЙ ЯЩИК (`00_block_versions.json`): запросить историю версий блоков (`python 42_analyzer.py --report <имя_файла>`).\n"
    "- ШАГ 2 — МИНИМАЛЬНЫЙ БЛОК (10–15 КБ): запросить ТОЛЬКО проблемный блок (`python 42_analyzer.py --show-block <имя_файла> <имя_блока>`).\n"
    "- ШАГ 3 — СВЯЗИ: если вызывается функция из соседнего блока (см. `00_manifest.json`), запросить только этот соседний блок.\n"
    "- ШАГ 4 — ГЛУБЖЕ: запросить точечный диапазон строк (`python 42_analyzer.py --show-lines <имя_файла> <от> <до>`), и только в крайнем случае — весь файл.\n\n"
    "[3. АРХИТЕКТУРА ГАРАЖЕЙ, STEAM И ВКЛАДОК]\n"
    "- Живой манифест и журнал версий: `00_manifest.json` содержит реестр всех `.py` модулей, их ролей, блоков и Python/JS функций; `00_block_versions.json` хранит историю версий рабочих блоков (временные прогоны `42_analyzer.py` изолируются в `local_data/_last_42.py`).\n"
    "- Архитектура «Гаражи и Машины» (`3_garage.py`): 5 вкладок (`1: Игры` `#v3`, `2: Тест 1` `#v1`, `3: Тест 2` `#v4`, `4: Тест 3` `#v5`, `5: База XML / Поиск архива` `#v2`), куда через `registerCar` / `parkCar` / `parkNested` можно парковать любые модули в нужной комплектации.\n"
    "- Вкладка «База XML / Поиск архива» (`3_ui_tab2.py` + `3_xml_mgr.py` + `3_xml_work.py`): индексация `.xml.xz` в SQLite, массовое извлечение `Info` (`preset=0`, буфер 256 КБ) и поиск по архиву.\n"
    "- Интеграция со Steam (`3_steam.py` + `3_steam_dict.py` + `3_steam_pop.py` + `3_steam_idle.py`): отзывы `IStoreBrowseService`, русские метки `GetTagList`, перевод описаний `_tr_ru`, статус «Скоро в Steam», шкала `❤ Steam` и кнопки `Обн.: Синие | Красные | Зелёные`."
)

def build_manifest():
    files_info = {}
    for fp in sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py'))):
        fn = os.path.basename(fp)
        txt = open(fp, 'r', encoding='utf-8', errors='replace').read()
        blocks = re.findall(r'(?:#|//)\s*===\s*BLOCK:\s*([A-Za-z0-9_]+)\s*===', txt)
        funcs, role = [], ''
        for line in txt.splitlines()[:6]:
            if line.startswith('# CODE:'):
                role = line.split('—', 1)[-1].strip() if '—' in line else line[7:].strip()
        try:
            tree = ast.parse(txt)
            funcs = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
        except Exception as e:
            print(f"[ERR] build_manifest: {e}")
        js_f = re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', txt)
        for a, b in js_f:
            nm = a or b
            if nm and nm not in funcs:
                funcs.append(nm)
        files_info[fn] = {'role': role, 'blocks': blocks, 'functions': funcs}
    mp = os.path.join(BASE, '00_manifest.json')
    tmp = mp + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({'version': '3.9', 'files': files_info}, f, ensure_ascii=False, indent=2)
    os.replace(tmp, mp)
    return mp

def show_map():
    mp = build_manifest()
    files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(BASE), '*.py')))
    print(PROJECT_MAP.strip())
    print(f"\n[МАНИФЕСТ ОБНОВЛЁН]: {os.path.basename(mp)} ({len(files)} модулей)")

if __name__ == '__main__':
    if '--check' in sys.argv:
        mp = build_manifest()
        print(f"[OK] Манифест {os.path.basename(mp)} проверен и актуален.")
    else:
        show_map()

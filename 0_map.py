# BUILD: v3.7-cascading-debugging-protocol | DATE: 2026-12-06 18:45
# ENCODING: UTF-8 (no BOM)
# CODE: (map_0_v37_adds_cascading_debugging_protocol_section_u8) — Adds 4-step Cascading Debugging protocol section to 0_map.py and updates 00_manifest.json to v3.7
import ast, glob, json, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))

PROJECT_MAP = """
=== ГЛАВНЫЙ НАВИГАТОР ПРОЕКТА (0_map.py — АКТУАЛЬНАЯ ВЕРСИЯ v3.7) ===

[1. ЖЕЛЕЗНЫЕ ПРАВИЛА ПОВЕДЕНИЯ И РАЗРАБОТКИ]
- ПРАВИЛО ЧЕСТНОЙ ДИАГНОСТИКИ (ОБЯЗАТЕЛЬНО): Никогда не обманывать пользователя, не придумывать оправданий и называть реальную причину сбоя (если пропущена скобка, забыт режим или допущена опечатка — прямо признавать это). Строго запрещено сваливать вину на исправно работающие функции, модули или системные инструменты.
- ПРАВИЛО СОХРАНЕНИЯ ФУНКЦИЙ: При обновлении файла или блока сохранять ВСЕ существующие функции и маршруты (`0_chk_meta.py` блокирует запись при потере `def`/`function` и даже при пометке `UNUSED`, если функция вызывается снаружи). Неиспользуемые функции помечать `# UNUSED: имя` / `// UNUSED: имя`, но не удалять без команды пользователя.
- ЕДИНЫЙ СТИЛЬ JS-ФУНКЦИЙ: Для объявления JS-функций верхнего уровня использовать только `function name(...)` (для однострочных хелперов допустим `const name = ... =>`). Не использовать `const name = function(...)` и `obj.method = function(...)`, чтобы валидаторы отслеживали 100% функций.
- ПРАВИЛО ПЕРЕКРЁСТНЫХ СВЯЗЕЙ (CROSS-BLOCK DEPENDENCIES): Перед правкой блока проверять в `00_manifest.json`, какие функции этого блока вызываются из соседних блоков, и указывать их в шапке блока (`// EXPORTS: fn1, fn2`). Разделять вёрстку и логику на независимые блоки (`helpers_tbl_actions` / `helpers_tbl_status`).
- ПРАВИЛО ДРОБЛЕНИЯ JS: JS-функция не должна превышать **150 строк** (`0_chk_js.py` блокирует >150 строк, предупреждает на >75 строк или при глубине `{` > 5). Крупные функции дробить на подфункции по 30–50 строк.
- ПРАВИЛО РЕЖИМОВ: Если в функции есть параметр `mode`, перед функцией обязательно перечислить все допустимые значения: `# MODES: 'db', 'arc', 'info'`.
- ПРАВИЛО АТОМАРНОЙ ЗАПИСИ: На Windows запись критичных JSON/DB файлов выполнять через `tmp` + `os.replace(tmp, final)` с ретраем от `PermissionError` (`WinError 5`), чтобы не конфликтовать с параллельным чтением из браузера.
- ВИДИМОСТЬ ОШИБОК И КОНТРАКТЫ: Запрещён глухой `except Exception: pass` — в критичной логике писать `print(f"[ERR] fn: {e}")`, в некритичной — `print(f"[DEBUG] fn: {e}")`. Исключение допускается только для обработчиков завершения/сокетов (`stop_server`, `graceful_stop`, `_send`, `clean_tmp`). Для ключевых функций указывать паспорт и шапку `# SAFE:` / `# UNTESTED:`.
- Как править код: Пользователь НЕ правит файлы вручную. Всегда выдавать патчи `# TARGET: file.py` (или `# TARGET: file.py | BLOCK: name`) с меткой `# [КУСОК #NN]` и шагами в `# STEP:` / `# NEXT:` для вставки через Ctrl+V в консоль (`1_console.py` -> `0_update.py`).
- Лимиты и синтаксис JS: Мягкий лимит файла/блока в `0_chk_meta.py` = **15.00 КБ**, жёсткий = **16.50 КБ**; суммарный объём кода за один ответ держать в пределах **7.5–8.0 КБ**. В JS внутри `.py` не писать одиночный `/` (`String.fromCharCode(47)` или `new RegExp(...)`) и не писать тройные кавычки внутри `JS = r'''...'''`. Файл `000_help.py` защищён от перезаписи.

[2. ПРОТОКОЛ КАСКАДНОЙ ДИАГНОСТИКИ (CASCADING DEBUGGING — 4 ШАГА)]
Когда пользователь присылает ошибку, НЕ просить весь файл (33+ КБ) целиком. Действовать строго по каскаду:
- ШАГ 1 — ЧЁРНЫЙ ЯЩИК (`00_block_versions.json`): сначала запросить историю версий блоков (`python 42_analyzer.py --report <имя_файла>`), чтобы определить, какой именно блок менялся последним.
- ШАГ 2 — МИНИМАЛЬНЫЙ БЛОК (10–15 КБ): если журнала недостаточно, запросить ТОЛЬКО проблемный блок (`python 42_analyzer.py --show-block <имя_файла> <имя_блока>`).
- ШАГ 3 — СВЯЗИ: если в блоке вызывается функция из соседнего блока (см. `00_manifest.json`), запросить только этот соседний блок.
- ШАГ 4 — ГЛУБЖЕ: если блок и связи не помогли, запросить точечный диапазон строк (`python 42_analyzer.py --show-lines <имя_файла> <от> <до>`), и только в крайнем случае — весь файл целиком.

[3. АРХИТЕКТУРА STEAM, СВЯЗЕЙ И ВКЛАДОК]
- Живой манифест и журнал версий: `00_manifest.json` содержит реестр всех `.py` модулей, их ролей, блоков (`# === BLOCK: ... ===`) и всех Python/JS функций; `00_block_versions.json` хранит историю версий каждого блока.
- Вкладка «Сортировка» (`3_ui_tab3.py`): группировка веток (`2_branches.py`), склейка дублей (`|`/`/`), привязка `РУС`/`МОД`/`ГАЙД`, блоки `helpers_tbl_actions` и `helpers_tbl_status` (сетка тегов 3×2), сортировка по клику на заголовки `Размер`/`Сиды`/`Скачано` с разворотом и кнопки `Σ`, модал `Info` поверх таблицы (`openInfoPop`).
- Вкладка «База XML / Поиск архива» (`3_ui_tab2.py` + `3_xml_mgr.py` + `3_xml_work.py`): индексация `.xml.xz` в SQLite, массовое извлечение `Info` (`preset=0`, буфер 256 КБ, `gc.collect`) и поиск по архиву.
- Интеграция со Steam (`3_steam.py` + `3_steam_dict.py` + `3_steam_pop.py` + `3_steam_idle.py`): отзывы через `IStoreBrowseService`, русские метки (`GetTagList`), автоперевод описаний (`_tr_ru`), статус «Скоро в Steam», шкала `❤ Steam: 185/185` и кнопки `Обн.: Синие | Красные | Зелёные`.
"""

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
        json.dump({'version': '3.7', 'files': files_info}, f, ensure_ascii=False, indent=2)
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

# BUILD: v4.4-scan-js-blocks-only-in-manifest | DATE: 2026-12-08 12:07
# ENCODING: UTF-8 (no BOM)
# CODE: (map_0_v44_scans_js_functions_only_inside_js_blocks_u8) — Scans JS functions strictly inside JS = """...""" blocks so prose examples like function name(...) never pollute 00_manifest.json
import ast, glob, json, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))

PROJECT_MAP = (
    "=== ГЛАВНЫЙ НАВИГАТОР ПРОЕКТА (0_map.py — v4.4) ===\n\n"
    "[1. ПРОТОКОЛ ДЕТЕРМИНИРОВАННОГО ВОССТАНОВЛЕНИЯ (RULE: NO_HALLUCINATION_AND_FAST_RECOVERY)]\n"
    "- IF (контекст_неполный) OR (причина_сбоя_не_подтверждена_данными) OR (неудачных_патчей_подряд >= 2):\n"
    "  * STRICT_FORBIDDEN: генерация кода по предположениям, обход ошибок костылями, удаление/подмена рабочих функций.\n"
    "  * MANDATORY_ACTION: запросить уточнение у пользователя через bootstrap/project_report_generator.py -> 000_Start_log/ (level='basic' | 'medium' | 'large', focus=[...]).\n"
    "- OPTIMIZATION_TARGET: минимизация времени устранения дефекта (MTTR -> min) за счёт точных данных чёрного ящика.\n\n"
    "[2. ЖЕЛЕЗНЫЕ ПРАВИЛА РАЗРАБОТКИ]\n"
    "- СТАНДАРТ ИМЁН (AI-Optimized Naming Convention): новый код -> snake_case без сокращений (data_processor.py), папки и .md -> kebab-case, отчёты -> ГГГГ-ММ-ДД_категория_суть.md. Существующие 0_..99_ — легаси-ядро.\n"
    "- СОХРАНЕНИЕ ФУНКЦИЙ: При правке сохранять ВСЕ существующие def/function (неиспользуемые помечать # UNUSED: имя).\n"
    "- ЕДИНЫЙ СТИЛЬ JS: Объявлять функции верхнего уровня только через function name(...) (не более 150 строк, вложенность <= 5).\n"
    "- АТОМАРНАЯ ЗАПИСЬ: Критичные JSON/DB писать через .tmp + os.replace(tmp, final).\n"
    "- ВИДИМОСТЬ ОШИБОК: Запрещён глухой except Exception: pass — писать print(f'[ERR] fn: {e}') или [DEBUG].\n"
    "- ПЕРЕЗАПУСК СЕРВЕРА: После любой правки .py в # NEXT: писать [ЗАПУСТИТЬ] Сервер [2] (не F5).\n"
    "- ЛИМИТ БУФЕРА: Один # [КУСОК #NN] строго <= 5.5 КБ (жёсткий потолок 0_update.py = 16.5 КБ).\n\n"
    "[3. КАРТА ВКЛАДОК И СЕРВЕРА]\n"
    "- Вкладки (3_ui.py): 1: Игры (3_ui_tab3.py), 2: Тест 1 (3_ui_tab1.py), 3: Тест 2 (3_ui_tab5.py), 4: Поиск (3_ui_tab4.py), 5: База XML / Настройки (3_ui_tab2.py).\n"
    "- Сервер: 3_viewer.py + 3_bridge.py; Steam: 3_steam.py + 3_steam_dict.py + 3_steam_idle.py + 3_steam_pop.py.\n"
)

def _iter_py_files():
    out = sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py')))
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in sorted(dirs) if not d.startswith('.') and d not in ('__pycache__', 'local_data', '000_Start_log')]
        if root == BASE: continue
        for fn in sorted(files):
            if fn.endswith('.py'):
                out.append(os.path.join(root, fn))
    return out

def _scan_one(fp):
    txt = open(fp, 'r', encoding='utf-8', errors='replace').read()
    blocks = re.findall(r'(?:#|//)\s*===\s*BLOCK:\s*([A-Za-z0-9_]+)\s*===', txt)
    m_role = re.search(r'(?m)^# CODE:\s*(?:[^\n—]+—\s*)?(.+)$', txt[:600])
    role = m_role.group(1).strip() if m_role else ''
    try:
        funcs = [n.name for n in ast.parse(txt).body if isinstance(n, ast.FunctionDef)]
    except Exception as e:
        print(f"[ERR] _scan_one: {e}")
        funcs = []
    for jm in re.finditer(r'(?:^|\n)\s*JS\s*=\s*r?"""([\s\S]*?)"""', txt):
        clean_js = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", '""', jm.group(1))
        js_f = re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', clean_js)
        for a, b in js_f:
            nm = a or b
            if nm and nm not in funcs:
                funcs.append(nm)
    return {'role': role, 'blocks': blocks, 'functions': funcs}

def build_manifest():
    files_info = {os.path.relpath(fp, BASE).replace('\\', '/'): _scan_one(fp) for fp in _iter_py_files()}
    mp = os.path.join(BASE, '00_manifest.json')
    tmp = mp + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({'version': '4.4', 'files': files_info}, f, ensure_ascii=False, indent=2)
    os.replace(tmp, mp)
    return mp

def show_map():
    mp = build_manifest()
    files = _iter_py_files()
    print(PROJECT_MAP.strip())
    print(f"\n[МАНИФЕСТ ОБНОВЛЁН]: {os.path.basename(mp)} ({len(files)} модулей)")

if __name__ == '__main__':
    if '--check' in sys.argv:
        mp = build_manifest()
        print(f"[OK] Манифест {os.path.basename(mp)} проверен и актуален.")
    else:
        show_map()

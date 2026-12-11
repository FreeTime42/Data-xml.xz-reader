# BUILD: v4.8-mark-legacy-parser-and-dict-modules | DATE: 2026-12-11 17:58
# ENCODING: UTF-8 (no BOM)
# CODE: (map_0_v48_marks_legacy_modules_u8) — Marks legacy parser and dictionary modules (2_branches.py, 2_br_clean.py, 2_br_mods.py, 3_steam_dict_0.py) with [LEGACY] tag in 0_map.py

import ast, glob, json, os, re, sys
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))

def _load_sys_cat():
    fp = os.path.join(BASE, 'sys-modules', 'modules_catalog.py')
    if not os.path.exists(fp):
        return None
    sp = spec_from_file_location('sys_mod_cat', fp)
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

STATIC_ROLES = {
    '000_start_ai.py': 'Холодный старт ИИ-ассистента, новая мета парсера и правила протокола чёрного ящика',
    '000_help.py': 'Автономный аварийный спасатель: проверка синтаксиса, сброс блокировок и восстановление 1_console.py',
    '0_chk_js.py': 'Валидатор JS: проверка длины функций (<=150 стр.), вложенности (<=5) и баланса скобок/кавычек',
    '0_chk_meta.py': 'Валидатор метаданных, лимитов размера, стандарта имён (snake_case/kebab-case) и сохранности функций',
    '0_chk_py.py': 'Валидатор синтаксиса Python через compile() перед записью на диск',
    '0_map.py': 'Навигатор проекта и генератор живого манифеста 00_manifest.json и карты sys-modules/README.md',
    '0_upd_io.py': 'Работа с буфером обмена Win32 (GetConsoleWindow) и журналом обновлений last_update.json',
    '0_update.py': 'Модульный обновлятор кода из буфера обмена (Ctrl+V) с валидаторами и авто-запуском 42_analyzer.py',
    '1_console.py': 'Главная консоль управления: меню команд, статус баз, управление сервером и авто-вставка Ctrl+V',
    '2_branches.py': '[LEGACY] Устаревший роутер веток (заменён на sys-modules/parser/game_core.py и raw_branches.py)',
    '2_br_clean.py': '[LEGACY] Устаревший чистильщик названий с эвристиками (заменён на sys-modules/parser/game_core.py)',
    '2_br_mods.py': '[LEGACY] Устаревший парсер модов и скобок (заменён на привязку [1_1] в game_core.py и 3_ui_tab3_5.py)',
    '2_grab.py': 'Полуавтоматический сборщик страниц форума из буфера обмена с разбивкой по разделам',
    '2_grab_diff.py': 'Отслеживание перемещений раздач между разделами форума (из Новинок в целевые ветки)',
    '2_test_parse.py': 'Парсер сохранённых страниц textData в структурированную базу database.json',
    '3_bridge.py': 'Тонкий прокси-роутер серверного моста данных (делегирует в sys-modules/bridge/)',
    '3_marks.py': 'Хранение и управление пользовательскими тегами, скрытыми группами и пресетами local_data/saves/',
    '3_slots.py': 'Реестр и движок монтирования вложенных виджетов в слоты тестовых вкладок',
    '3_srv_exit.py': 'Безопасное авто-завершение HTTP-сервера при закрытии вкладки браузера (/api/bye)',
    '3_steam.py': 'Ядро Steam Store API: кэш steam_cache.json, лимитер запросов (200 HP) и карточки игр',
    '3_steam_dict.py': 'Фоновый воркер Steam Store, нормализация названий и парсинг обзоров/жанров',
    '3_steam_dict_0.py': '[LEGACY] Устаревшая резервная копия нормализатора Steam (заменена на 3_steam_dict.py)',
    '3_steam_idle.py': 'Клиентский контроллер очереди Steam, индикатор запаса запросов (HP) и синхронизация кэша',
    '3_steam_pop.py': 'Двухпанельное всплывающее окно карточки Steam (обзоры, цена, скриншоты, выбор AppID)',
    '3_ui.py': 'Главный сборщик HTML/JS веб-оболочки на 5 вкладок и переключение режимов',
    '3_ui_css.py': 'Стили веб-оболочки (базовая разметка, вкладки, виртуализированная таблица, дерево XML)',
    '3_ui_js.py': 'Общая клиентская логика: ресайз колонок, фильтрация веток, API выбора категорий XML',
    '3_ui_tab1.py': 'Вкладка 2 (Тест 1): изолированный слот для экспериментов и новых виджетов',
    '3_ui_tab2.py': 'Вкладка 5 (База XML / Настройки): управление индексацией XML-дампов и пересборкой баз',
    '3_ui_tab3.py': 'Вкладка 1 (Игры): главная таблица веток, сортировка, теги 3x2, статусы Steam и экспорт списков',
    '3_ui_tab4.py': 'Вкладка 4 (Поиск): дерево категорий и полнотекстовый поиск по модульным базам SQLite',
    '3_ui_tab5.py': 'Вкладка 3 (Тест 2): второй изолированный слот для проверки модулей',
    '3_viewer.py': 'Локальный HTTP-сервер веб-оболочки и маршрутизатор /api/* запросов',
    '3_xml_mgr.py': 'Менеджер фоновой индексации архивов *.xml.xz в SQLite и справочники Info',
    '3_xml_split.py': 'Потоковая нарезка XML-дампов по категориям форума в модульные базы SQLite (.db)',
    '3_xml_work.py': 'Быстрая потоковая упаковка справочников Info (.xml.xz) с контролем памяти',
    '42_analyzer.py': 'Исполнитель одноразовых диагностических и сервисных скриптов через 0_update.py',
    '4_clean.py': 'Очистка кэша, временных отчётов и баз с защитой пользовательских меток и сохранений',
    '5_stats.py': 'Консольная сводка статистики по database.json и собранным разделам textData',
    '96_sys_info.py': 'Обёртка системного отчёта: делегирует сборку в guard_audit_core.py',
    '97_health_check.py': 'Цветной консольный аудит здоровья проекта: делегирует проверку в guard_audit_core.py',
    '98_github_prep.py': 'Подготовка репозитория к публикации на GitHub: обновление манифеста, .gitignore и очистка корня',
    '99_help.py': 'Консольная справка по горячим клавишам и возможностям программы',
    '99_legacy_archive.py': '[LEGACY ARCHIVE] Архив вынесенных функций с прозрачным прокси-диспетчером call_legacy()',
    'guard_audit_core.py': '[NEW MODULE] Единое ядро Anti-Lie аудита здоровья проекта и слепка файлов главного каталога',
    'task_guard.py': '[NEW MODULE] Независимый перехватчик 1x/2x Esc, таймер задач и генератор сессионных отчётов',
    'red_digest_exporter.py': '[NEW MODULE] Интерактивный двухуровневый экспортёр выжимок веток Steam (красные/зелёные/все)',
    'steam_digest_core.py': '[NEW MODULE] Автономный движок классификации веток Steam и нарезки томов <=45 КБ',
    'steam_tags_filter.py': '[NEW MODULE] Фильтрация веток по тегам Steam и трекера с подсчётом охвата',
    'bootstrap/project_report_generator.py': 'Генератор 3-уровневых отчётов чёрного ящика (basic/medium/large) в папку 000_Start_log/',
}

def _iter_py_files():
    out = sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py')))
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in sorted(dirs) if not d.startswith('.') and d not in ('__pycache__', 'local_data', '000_Start_log')]
        if root == BASE: continue
        for fn in sorted(files):
            if fn.endswith('.py'):
                out.append(os.path.join(root, fn))
    return out

def _scan_one(fp, sys_roles):
    rel = os.path.relpath(fp, BASE).replace('\\', '/')
    txt = open(fp, 'r', encoding='utf-8', errors='replace').read()
    blocks = re.findall(r'(?:#|//)\s*===\s*BLOCK:\s*([A-Za-z0-9_]+)\s*===', txt)
    m_role = re.search(r'(?m)^# CODE:\s*(?:[^\n—]+—\s*)?(.+)$', txt[:600])
    role = sys_roles.get(rel) or STATIC_ROLES.get(rel) or (m_role.group(1).strip() if m_role else '')
    funcs, seen = [], set()
    try:
        for n in ast.parse(txt).body:
            if isinstance(n, ast.FunctionDef) and n.name not in seen:
                seen.add(n.name); funcs.append(n.name)
    except Exception as e:
        print(f"[ERR] _scan_one: {e}")
    for jm in re.finditer(r'(?:^|\n)\s*JS\s*=\s*[fFrRuU]{0,2}("""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\')', txt):
        raw_js = jm.group(1)[3:-3]
        clean_js = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", '""', raw_js)
        js_f = re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', clean_js)
        for a, b in js_f:
            nm = a or b
            if nm and nm not in seen:
                seen.add(nm); funcs.append(nm)
    info = {'role': role, 'blocks': blocks, 'functions': funcs}
    if rel == '99_legacy_archive.py' or role.startswith('[LEGACY]'):
        info['legacy'] = True
    elif role.startswith('[NEW MODULE]') or rel.startswith('sys-modules/'):
        info['module_type'] = 'standalone'
    return info

def build_manifest():
    cat = _load_sys_cat()
    sys_roles = getattr(cat, 'SYS_MODULES_ROLES', {}) if cat else {}
    files_info = {os.path.relpath(fp, BASE).replace('\\', '/'): _scan_one(fp, sys_roles) for fp in _iter_py_files()}
    mp = os.path.join(BASE, '00_manifest.json')
    tmp = mp + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({'version': '4.8', 'files': files_info}, f, ensure_ascii=False, indent=2)
    os.replace(tmp, mp)
    if cat and hasattr(cat, 'write_sys_modules_readme'):
        cat.write_sys_modules_readme(BASE, files_info)
    return mp

def show_map():
    mp = build_manifest()
    files = _iter_py_files()
    print(f"=== ГЛАВНЫЙ НАВИГАТОР ПРОЕКТА (0_map.py — v4.8) ===\n[МАНИФЕСТ И КАРТА sys-modules/README.md ОБНОВЛЕНЫ]: {os.path.basename(mp)} ({len(files)} модулей)")

if __name__ == '__main__':
    if '--check' in sys.argv:
        mp = build_manifest()
        print(f"[OK] Манифест {os.path.basename(mp)} проверен и актуален.")
    else:
        show_map()

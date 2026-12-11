# BUILD: v1.2-add-menu5-info-builder-and-menu8-help | DATE: 2026-12-11 10:32
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_console_1_2_v12_menu5_info_and_menu8_help_u8) — Adds main menu item [5] for building games_info.json with 3-tier status color and moves help to [8]

import msvcrt, os, sys, time
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def _c1():
    sp = spec_from_file_location("con1_sub", os.path.join(BASE, "sys-modules", "console", "1_console_1.py"))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

_C1 = _c1()
clr = _C1.clr
_GRD = _C1.load_mod('tsk_grd', 'task_guard.py')
_GRD.init_session_guard(BASE)

_MAIN_ITEMS = [
    ("  [1] Обновить код из буфера (нажмите Ctrl+V)", "0_update.py"),
    ("{line2}", ""),
    ("  [3] Сбор страниц с форума по Ctrl+A -> Ctrl+C", "2_grab.py"),
    ("{line4}", ""),
    ("{line5}", ""),
    ("  [8] Открыть инструкцию и заметки по обновлениям", "99_help.py"),
    ("{line9}", ""),
    ("  [0] Выход (или 2x Esc)", "закрыть сервер и консоль"),
]

_L2_RAW = f"{'  [2] Запустить веб-оболочку в отдельном окне':<54}(3_viewer.py)"
_L4_RAW = f"{'  [4] Собрать базу форума из local_data/textData':<54}(2_test_parse.py)"
_L5_RAW = f"{'  [5] Собрать базу игр из local_data/xml/archives':<54}(info_builder.py)"
_L9_RAW = f"{'  [9] Служебные (отчёты ИИ, сводка, очистка, тесты)':<54}(подменю 1..9)"
_S1_RAW = f"{'  [1] Собрать стартовый отчёт для ИИ (000_Start_log)':<54}(project_report_generator)"
_S2_RAW = f"{'  [2] Скачать и сжать справочник игр Steam (.xz)':<54}(3_steam_fetch/clean)"

_SVC_ITEMS = [
    ("{svc1}", ""), ("{svc2}", ""),
    ("  [3] Выжимка веток Steam (красные/зелёные/все)", "red_digest_exporter.py"),
    ("  [4] Показать сводку по базе и пропущенным", "5_stats.py"),
    ("  [5] Очистить локальные куки, кэш и базу", "4_clean.py"),
    ("  [6] Запустить автотесты парсеров (unittest)", "tests/test_parsers.py"),
    ("  [7] Открыть служебный отчёт в отдельном окне", "96_sys_info.py"),
    ("  [8] Проверить здоровье проекта (базы и связи)", "97_health_check.py"),
    ("  [9] Убрать личные файлы и подготовить к GitHub", "98_github_prep.py"),
    ("  [0] Назад (или 1x Esc)", "в главное меню"),
]

def _fmt_box(title, items):
    return "\n".join(["=" * 78, f"{title:^78}", "=" * 78, *[l if l.startswith("{") else f"{l:<54}({r})" for l, r in items], "=" * 78])

MENU_TPL = _fmt_box("АНАЛИЗАТОР РАЗДАЧ - ГЛАВНАЯ КОНСОЛЬ (v7.6)", _MAIN_ITEMS)
SVC_TPL = _fmt_box("СЛУЖЕБНЫЕ ИНСТРУМЕНТЫ И ДИАГНОСТИКА", _SVC_ITEMS)

def run_py(fn, new_win=False, label=None, args=None):
    return _GRD.run_guarded_py(BASE, fn, new_win=new_win, label=label, args=args)

def pause(msg="Нажмите пробел или Enter для возврата..."):
    print(msg, flush=True)
    while msvcrt.getch() not in (b' ', b'\r', b'\n', b'\x1b'): pass

def read_cmd(max_len=5, esc_mode='double'):
    return _GRD.read_cmd_esc(_C1.load_mod('upd_io0', '0_upd_io.py').get_clip, max_len=max_len, esc_mode=esc_mode)

def _src_line_status(json_fn, raw_lbl, src_dir):
    jp = os.path.join(_C1.DATA_DIR, json_fn)
    if not os.path.exists(jp): return clr(raw_lbl, 'R')
    jm = os.path.getmtime(jp)
    if (time.time() - jm) > 30 * 86400: return clr(raw_lbl, 'O')
    if os.path.isdir(src_dir):
        for r, _, fs in os.walk(src_dir):
            if any(os.path.getmtime(os.path.join(r, f)) > jm + 2 for f in fs): return clr(raw_lbl, 'O')
    return raw_lbl

def _run_svc_cmd(cmd):
    if cmd in ('1', '95'):
        t0 = time.perf_counter()
        try:
            _C1.load_mod('map0', '0_map.py').build_manifest()
            parts = _C1.load_mod('rep_gen', os.path.join('bootstrap', 'project_report_generator.py')).generate_start_reports("v1.6")
            _C1.load_mod('upd_io0', '0_upd_io.py').to_clip(f"[Отчёт чёрного ящика: {len(parts)} томов в 000_Start_log/ | Инструкция: 000_start_ai.py v7.5 | Тихий старт]")
            print(f"\n{clr(f'[✔] Манифест обновлён. Томов в 000_Start_log/: {len(parts)} (тег скопирован в буфер)', 'G')}")
            for fn, kb in parts: print(f"  - 000_Start_log/{fn} ({kb} КБ)")
            _GRD.log_event(BASE, 'TASK_OK', f"Стартовый отчёт ({len(parts)} томов)", dur_sec=time.perf_counter() - t0)
        except Exception as e:
            print(f"\n{clr(f'[ERR] Сборка отчёта: {e}', 'R')}"); _GRD.log_event(BASE, 'TASK_ERR', f"Сбой стартового отчёта: {e}", dur_sec=time.perf_counter() - t0)
        pause(); return True
    if cmd == '2':
        print("\n=== ОБНОВЛЕНИЕ СПРАВОЧНИКА ИГР STEAM ===\n")
        if run_py('3_steam_fetch.py', label='Скачивание списка игр Steam'): run_py('3_steam_clean.py', label='Очистка и сжатие справочника Steam')
        pause(); return True
    if cmd in ('3', '99'): run_py('red_digest_exporter.py', label='Выжимка веток Steam'); pause(); return True
    if cmd == '4': run_py('5_stats.py', label='Сводка по базе'); pause(); return True
    if cmd == '5': _C1.stop_server(); run_py('4_clean.py', label='Очистка локальных данных'); return True
    if cmd in ('6', '94'):
        print("\n=== ЗАПУСК МОДУЛЬНЫХ ТЕСТОВ (tests/test_parsers.py) ===\n")
        run_py(os.path.join('tests', 'test_parsers.py'), label='Автотесты парсеров'); pause(); return True
    if cmd in ('7', '96'): run_py('96_sys_info.py', new_win=True, label='Служебный отчёт'); return True
    if cmd in ('8', '97'): run_py('97_health_check.py', label='Проверка здоровья проекта'); return True
    if cmd in ('9', '98'): _C1.stop_server(); run_py('98_github_prep.py', label='Подготовка к GitHub'); pause(); return True
    return False

def service_menu():
    stm_xz = os.path.join(_C1.DATA_DIR, 'steam_clean.txt.xz')
    while True:
        c2 = 'R' if not os.path.exists(stm_xz) else _C1.age_col(stm_xz)
        os.system('cls'); print(SVC_TPL.format(svc1=clr(_S1_RAW, 'R'), svc2=clr(_S2_RAW, c2)))
        cmd = read_cmd(5, esc_mode='single')
        if cmd == '1_auto':
            run_py('0_update.py', label='Обновление кода из буфера', args=['--auto'])
            os.execv(sys.executable, [sys.executable, os.path.join(BASE, '1_console.py')])
        if cmd == '0': return
        _run_svc_cmd(cmd)

def main_loop():
    _C1.ensure_single_console()
    td_dir = os.path.join(BASE, 'local_data', 'textData')
    arc_dir = os.path.join(BASE, 'local_data', 'xml', 'archives', 'Игры')
    while True:
        hist = _C1.get_upd_hist()
        c2 = 'G' if (hist and hist[0].get('ok')) else ('R' if (hist is None or hist) else '')
        l4 = _src_line_status('database.json', _L4_RAW, td_dir)
        l5 = _src_line_status('games_info.json', _L5_RAW, arc_dir)
        os.system('cls'); print(MENU_TPL.format(line2=clr(_L2_RAW, c2), line4=l4, line5=l5, line9=clr(_L9_RAW, 'O'))); print(_C1.db_status_line()); print(_C1.fmt_upd_and_task(hist)); print("-" * 78)
        nc_fp = os.path.join(BASE, 'local_data', '_next_cmd.txt')
        if os.path.exists(nc_fp):
            cmd = open(nc_fp, encoding='utf-8').read().strip(); os.remove(nc_fp)
            print(clr(f"[⚡] Быстрый запуск пункта [{cmd}]...", 'C'))
        else: cmd = read_cmd(5, esc_mode='double')
        if cmd in ('1', '1_auto'):
            run_py('0_update.py', label='Обновление кода', args=(['--auto'] if cmd == '1_auto' else None))
            os.execv(sys.executable, [sys.executable, os.path.join(BASE, '1_console.py')])
        elif cmd == '2': _C1.stop_server(); run_py('3_viewer.py', new_win=True, label='Веб-оболочка')
        elif cmd == '3': run_py('2_grab.py', label='Сбор страниц с форума')
        elif cmd == '4':
            _C1.stop_server(); print(clr("[INFO] Сервер остановлен перед сборкой базы форума...", 'Y'))
            run_py('2_test_parse.py', label='Сборка базы database.json'); pause()
        elif cmd == '5':
            _C1.stop_server(); print(clr("[INFO] Сервер остановлен перед сборкой базы Info...", 'Y'))
            t0 = time.perf_counter()
            ok, msg = _C1.load_mod('info_bld_m', os.path.join('sys-modules', 'parser', 'info_builder.py')).build_games_info(BASE)
            print(clr(msg, 'G' if ok else 'R'))
            _GRD.log_event(BASE, 'TASK_OK' if ok else 'TASK_ERR', msg, dur_sec=time.perf_counter() - t0); pause()
        elif cmd == '8': run_py('99_help.py', label='Инструкция и заметки')
        elif cmd == '9': service_menu()
        elif cmd == '42': run_py('42_analyzer.py', new_win=True, label='Анализатор 42')
        elif cmd in ('94', '95', '96', '97', '98', '99'): _run_svc_cmd(cmd)
        elif cmd == '0': _GRD.mark_exit(BASE, 'Штатный выход из главного меню'); _C1.stop_server(); break

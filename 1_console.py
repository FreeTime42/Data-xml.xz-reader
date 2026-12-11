# -*- coding: utf-8 -*-
# TARGET: 1_console.py
# BUILD: v3.0-clean-cls-execv | DATE: 2026-12-04 23:59 | ENCODING: UTF-8 (no BOM)
# CODE: (con_1console_v30_restores_execv_and_cls_clean_screen_u8) — Restores seamless os.execv process replacement and clears screen before menu
import json, os, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
STATE_F = os.path.join(DATA_DIR, '_viewer.json')

# === BLOCK: helpers ===
# BUILD: v5.6-auto-move-root-xml-xz-to-local-data | DATE: 2026-12-11 08:58
# ENCODING: UTF-8 (no BOM)
# CODE: (console_1_v56_auto_moves_root_xml_xz_to_local_data_u8) — Automatically moves any *.xml.xz placed in the project root into local_data/xml/ inside db_status_line()

import ctypes, datetime, glob, re, time
from urllib.request import Request, urlopen

_CONSOLE_TITLE = "АНАЛИЗАТОР РАЗДАЧ - ГЛАВНАЯ КОНСОЛЬ"
_MUTEX_HANDLE = None

def _ensure_single_console():
    global _MUTEX_HANDLE
    try:
        k32 = ctypes.windll.kernel32
        u32 = ctypes.windll.user32
        k32.SetConsoleTitleW(_CONSOLE_TITLE)
        h = k32.CreateMutexW(None, False, "Local\\RT_Analyzer_Console_Single_Instance")
        err = k32.GetLastError()
        if err == 183:
            hwnd = u32.FindWindowW(None, _CONSOLE_TITLE)
            if hwnd:
                u32.ShowWindow(hwnd, 9)
                u32.SetForegroundWindow(hwnd)
            os._exit(0)
        _MUTEX_HANDLE = h
    except Exception:
        pass

_ensure_single_console()

def _fdate(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%d.%m.%Y %H:%M')

def _cut80(s, lim=78):
    s = " ".join(str(s or '').split())
    return s if len(s) <= lim else s[:lim - 1].rstrip() + "…"

def get_upd_hist():
    fp = os.path.join(BASE, 'local_data', 'last_update.json')
    if not os.path.exists(fp): return []
    try:
        d = json.load(open(fp, encoding='utf-8'))
        lst = d if isinstance(d, list) else ([d] if isinstance(d, dict) else [])
        return [x for x in lst if not str(x.get('err', '')).startswith('=== ')]
    except Exception as e:
        print(f"[DEBUG] get_upd_hist: {e}")
        return []

def fmt_upd_and_task(hist):
    G, R, C, Y, M, X = '\033[92m', '\033[91m', '\033[96m', '\033[93m', '\033[95m', '\033[0m'
    rows = []
    rev_hist = list(reversed((hist or [])[:3]))
    for i, e in enumerate(rev_hist):
        pref = "  Последние обн.    : " if i == 0 else "                    : "
        ts = str(e.get('ts', ''))
        col_w = 31
        if e.get('ok'):
            raw_b = _cut80("[OK] " + str(e.get('lbl', '')), col_w)
            rows.append(f"{pref}{G}{raw_b:<{col_w}}{X} | {ts}")
        else:
            raw_b = _cut80("[ОШИБКА] " + str(e.get('err') or e.get('lbl', '')), col_w)
            rows.append(f"{pref}{R}{raw_b:<{col_w}}{X} | {ts}")
    if not rows:
        rows.append("  Последние обн.    : нет")
    cur = hist[0] if hist else {}
    nx_raw = str(cur.get('next', ''))
    if cur and not cur.get('ok'):
        mode = f"{R}ОШИБКА В КОДЕ — ждём исправляющий кусок{X}"
    elif nx_raw.startswith('[В ЧАТ]'):
        mode = f"{M}ДЕБАГ 42 — вставьте результат из буфера в чат (Ctrl+V){X}"
    elif nx_raw.startswith('[ЗАПУСТИТЬ]'):
        mode = f"{G}ПЕРЕЗАПУСТИТЕ СЕРВЕР [2] — чтобы применить правки в браузере{X}"
    else:
        mode = f"{G}ГОТОВО — система в актуальном состоянии{X}"
    rows.append("-" * 78)
    rows.append(f"  Статус сейчас     : {mode}")
    goals = []
    for e in (hist or []):
        st = " ".join(str(e.get('step', '')).split())
        if not st: continue
        st = re.sub(r'^\[КУСОК[^\]]*\]\s*', '', st)
        st = re.sub(r'^\(\d+/\d+\)\s*', '', st)
        if st and st not in goals:
            goals.append(st)
        if len(goals) >= 5:
            break
    if goals:
        rows.append(f"  {C}Текущие цели (5)  :{X}")
        for idx, g in enumerate(reversed(goals), 1):
            rows.append(f"    {C}{_cut80(f'{idx}. {g}', 73)}{X}")
    nx = _cut80(nx_raw or "Нажмите 2 для перезапуска сервера", 56)
    rows.append(f"  {Y}Что делать дальше : {nx}{X}")
    return "\n".join(rows)

def db_status_line():
    G, R, X = '\033[92m', '\033[91m', '\033[0m'
    xd = os.path.join(BASE, 'local_data', 'xml')
    for rx in glob.glob(os.path.join(glob.escape(BASE), '*.xml.xz')):
        try:
            os.makedirs(xd, exist_ok=True)
            dst = os.path.join(xd, os.path.basename(rx))
            if not os.path.exists(dst):
                os.replace(rx, dst)
        except OSError:
            pass
    xzs = glob.glob(os.path.join(glob.escape(xd), '*.xml.xz'))
    dbs = glob.glob(os.path.join(glob.escape(xd), '*.db'))
    jp = os.path.join(DATA_DIR, 'database.json')
    sp = os.path.join(DATA_DIR, 'steam_clean.txt.xz')
    ax = max(xzs, key=os.path.getmtime) if xzs else ''
    ad = max(dbs, key=os.path.getmtime) if dbs else ''
    s_xz = f"{G}{os.path.basename(ax):<31}{X} | {_fdate(ax)}" if ax else f"{R}{'*.xml.xz (нет)':<31}{X} | -"
    s_db = f"{G}{os.path.basename(ad):<31}{X} | {_fdate(ad)}" if ad else f"{R}{'*.db (нет)':<31}{X} | -"
    if os.path.exists(jp):
        try:
            d = json.load(open(jp, encoding='utf-8'))
            lbl_js = f"database.json ({len(d.get('items', []))} зап.)"
            s_js = f"{G}{lbl_js:<31}{X} | {d.get('updated_at', _fdate(jp))}"
        except Exception:
            s_js = f"{G}{'database.json':<31}{X} | {_fdate(jp)}"
    else:
        s_js = f"{R}{'database.json (нет)':<31}{X} | -"
    if os.path.exists(sp):
        mb = os.path.getsize(sp) / 1048576
        s_st = f"{G}{f'steam_clean.txt.xz ({mb:.1f} МБ)':<31}{X} | {_fdate(sp)}"
    else:
        s_st = f"{R}{'steam_clean.txt.xz (нет)':<31}{X} | -"
    return f"  Архив (.xml.xz)   : {s_xz}\n  База SQLite (.db) : {s_db}\n  Сборка [4] (JSON) : {s_js}\n  Архив Steam (.xz) : {s_st}\n" + "-" * 78

def stop_server():
    pid, url = 0, ''
    if os.path.exists(STATE_F):
        try:
            st = json.load(open(STATE_F, encoding='utf-8'))
            pid, url = int(st.get('pid') or 0), str(st.get('url') or '').rstrip('/')
        except Exception as e:
            print(f"[DEBUG] stop_server read: {e}")
    if url:
        try:
            urlopen(Request(url + '/api/shutdown', data=b'{}', method='POST'), timeout=1.0).read()
            for _ in range(15):
                if not os.path.exists(STATE_F): return
                time.sleep(0.08)
        except Exception as e:
            print(f"[DEBUG] stop_server http: {e}")
    if pid > 0:
        try: subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True)
        except Exception as e:
            print(f"[DEBUG] stop_server kill: {e}")
    try: os.remove(STATE_F)
    except OSError: pass

def run_py(fn, new_win=False):
    fp = os.path.join(BASE, fn)
    if new_win:
        subprocess.Popen([sys.executable, fp], creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        subprocess.run([sys.executable, fp])
# === END BLOCK: helpers ===

# === BLOCK: menu ===
# BUILD: v6.7-highlight-missing-steam-clean-in-svc-menu | DATE: 2026-12-11 09:12
# ENCODING: UTF-8 (no BOM)
# CODE: (console_1_v67_highlights_missing_steam_clean_in_svc_menu_u8) — Renders service menu item [8] in red when local_data/data/steam_clean.txt.xz is missing

import msvcrt, time
from importlib.util import spec_from_file_location, module_from_spec

_MAIN_ITEMS = [
    ("  [1] Обновить код из буфера (нажмите Ctrl+V)", "0_update.py"),
    ("{line2}", ""),
    ("  [3] Сбор страниц с форума по Ctrl+A -> Ctrl+C", "2_grab.py"),
    ("  [4] Собрать / обновить базу из local_data/textData", "2_test_parse.py"),
    ("  [5] Открыть инструкцию и заметки по обновлениям", "99_help.py"),
    ("{line6}", ""),
    ("  [0] Выход (или 2x Esc)", "закрыть сервер и консоль"),
]

_SVC1_RAW = f"{'  [1] Собрать стартовый отчёт для ИИ (000_Start_log)':<54}(project_report_generator)"
_SVC1_RED = f"\033[91m{_SVC1_RAW}\033[0m"
_SVC8_RAW = f"{'  [8] Скачать и сжать справочник игр Steam (.xz)':<54}(3_steam_fetch/clean)"
_SVC8_RED = f"\033[91m{_SVC8_RAW}\033[0m"
_LINE6_RAW = f"{'  [6] Служебные (отчёты ИИ, сводка, очистка, тесты)':<54}(подменю 1..9)"
_LINE6_ORG = f"\033[38;5;214m{_LINE6_RAW}\033[0m"

_SVC_ITEMS = [
    ("{svc1}", ""),
    ("  [2] Показать сводку по базе и пропущенным", "5_stats.py"),
    ("  [3] Очистить локальные куки, кэш и базу", "4_clean.py"),
    ("  [4] Запустить автотесты парсеров (unittest)", "tests/test_parsers.py"),
    ("  [5] Открыть служебный отчёт в отдельном окне", "96_sys_info.py"),
    ("  [6] Проверить здоровье проекта (базы и связи)", "97_health_check.py"),
    ("  [7] Убрать личные файлы и подготовить к GitHub", "98_github_prep.py"),
    ("{svc8}", ""),
    ("  [9] Выжимка веток Steam (красные/зелёные/все)", "red_digest_exporter.py"),
    ("  [0] Назад (или 1x Esc)", "в главное меню"),
]

def _fmt_box(title, items):
    return "\n".join([
        "=" * 78,
        f"{title:^78}",
        "=" * 78,
        *[l if l in ("{line2}", "{line6}", "{svc1}", "{svc8}") else f"{l:<54}({r})" for l, r in items],
        "=" * 78,
    ])

MENU_TPL = _fmt_box("АНАЛИЗАТОР РАЗДАЧ - ГЛАВНАЯ КОНСОЛЬ (v6.7)", _MAIN_ITEMS)
SVC_TPL = _fmt_box("СЛУЖЕБНЫЕ ИНСТРУМЕНТЫ И ДИАГНОСТИКА", _SVC_ITEMS)

_IO_MOD, _GRD_MOD = None, None
def _get_io():
    global _IO_MOD
    if _IO_MOD is None:
        sp = spec_from_file_location("upd_io0", os.path.join(BASE, "0_upd_io.py"))
        m = module_from_spec(sp); sp.loader.exec_module(m); _IO_MOD = m
    return _IO_MOD

def _get_guard():
    global _GRD_MOD
    if _GRD_MOD is None:
        sp = spec_from_file_location("tsk_grd", os.path.join(BASE, "task_guard.py"))
        m = module_from_spec(sp); sp.loader.exec_module(m); _GRD_MOD = m
    return _GRD_MOD

_GRD = _get_guard()
_GRD.init_session_guard(BASE)

def run_py(fn, new_win=False, label=None, args=None):
    return _GRD.run_guarded_py(BASE, fn, new_win=new_win, label=label, args=args)

def pause(msg="Нажмите пробел или Enter для возврата..."):
    print(msg, flush=True)
    while msvcrt.getch() not in (b' ', b'\r', b'\n', b'\x1b'): pass

def read_cmd(max_len=5, esc_mode='double'):
    return _GRD.read_cmd_esc(_get_io().get_clip, max_len=max_len, esc_mode=esc_mode)

def _run_svc_cmd(cmd):
    if cmd in ('1', '95'):
        t0 = time.perf_counter()
        try:
            sp_m = spec_from_file_location("map0", os.path.join(BASE, "0_map.py"))
            m0 = module_from_spec(sp_m); sp_m.loader.exec_module(m0); m0.build_manifest()
            sp_r = spec_from_file_location("rep_gen", os.path.join(BASE, "bootstrap", "project_report_generator.py"))
            rg = module_from_spec(sp_r); sp_r.loader.exec_module(rg)
            parts = rg.generate_start_reports("v1.6")
            tag = f"[Отчёт чёрного ящика: {len(parts)} томов в 000_Start_log/ | Инструкция: 000_start_ai.py v7.4 | Тихий старт]"
            _get_io().to_clip(tag)
            print(f"\n\033[92m[✔] Манифест обновлён. Томов в 000_Start_log/: {len(parts)} (тег скопирован в буфер)\033[0m")
            for fn, kb in parts: print(f"  - 000_Start_log/{fn} ({kb} КБ)")
            _GRD.log_event(BASE, 'TASK_OK', f"Стартовый отчёт ({len(parts)} томов)", dur_sec=time.perf_counter() - t0)
        except Exception as e:
            print(f"\n\033[91m[ERR] Сборка отчёта: {e}\033[0m")
            _GRD.log_event(BASE, 'TASK_ERR', f"Сбой стартового отчёта: {e}", dur_sec=time.perf_counter() - t0)
        pause(); return True
    if cmd == '2': run_py('5_stats.py', label='Сводка по базе'); pause(); return True
    if cmd == '3': stop_server(); run_py('4_clean.py', label='Очистка локальных данных'); return True
    if cmd in ('4', '94'):
        print("\n=== ЗАПУСК МОДУЛЬНЫХ ТЕСТОВ (tests/test_parsers.py) ===\n")
        run_py(os.path.join('tests', 'test_parsers.py'), label='Автотесты парсеров'); pause(); return True
    if cmd in ('5', '96'): run_py('96_sys_info.py', new_win=True, label='Служебный отчёт'); return True
    if cmd in ('6', '97'): run_py('97_health_check.py', label='Проверка здоровья проекта'); return True
    if cmd in ('7', '98'): stop_server(); run_py('98_github_prep.py', label='Подготовка к GitHub'); pause(); return True
    if cmd == '8':
        print("\n=== ОБНОВЛЕНИЕ СПРАВОЧНИКА ИГР STEAM ===\n")
        if run_py('3_steam_fetch.py', label='Скачивание списка игр Steam'):
            run_py('3_steam_clean.py', label='Очистка и сжатие справочника Steam')
        pause(); return True
    if cmd in ('9', '99'):
        run_py('red_digest_exporter.py', label='Выжимка веток Steam')
        pause(); return True
    return False

def _service_menu():
    stm_xz = os.path.join(DATA_DIR, 'steam_clean.txt.xz')
    while True:
        svc8 = _SVC8_RAW if os.path.exists(stm_xz) else _SVC8_RED
        os.system('cls'); print(SVC_TPL.format(svc1=_SVC1_RED, svc8=svc8))
        cmd = read_cmd(5, esc_mode='single')
        if cmd == '1_auto':
            run_py('0_update.py', label='Обновление кода из буфера', args=['--auto'])
            os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])
        if cmd == '0': return
        _run_svc_cmd(cmd)

while True:
    hist = get_upd_hist()
    raw2 = f"{'  [2] Запустить веб-оболочку в отдельном окне':<54}(3_viewer.py)"
    c2 = "\033[92m" if (hist and hist[0].get('ok')) else ("\033[91m" if (hist is None or hist) else "")
    line2 = f"{c2}{raw2}\033[0m" if c2 else raw2
    os.system('cls'); print(MENU_TPL.format(line2=line2, line6=_LINE6_ORG)); print(db_status_line()); print(fmt_upd_and_task(hist)); print("-" * 78)
    nc_fp = os.path.join(BASE, 'local_data', '_next_cmd.txt')
    if os.path.exists(nc_fp):
        cmd = open(nc_fp, encoding='utf-8').read().strip()
        os.remove(nc_fp)
        print(f"\033[96m[⚡] Быстрый запуск пункта [{cmd}]...\033[0m")
    else:
        cmd = read_cmd(5, esc_mode='double')
    if cmd in ('1', '1_auto'):
        if cmd == '1_auto': run_py('0_update.py', label='Обновление кода из буфера', args=['--auto'])
        else: run_py('0_update.py', label='Обновление кода')
        os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])
    elif cmd == '2': stop_server(); run_py('3_viewer.py', new_win=True, label='Веб-оболочка')
    elif cmd == '3': run_py('2_grab.py', label='Сбор страниц с форума')
    elif cmd == '4':
        stop_server()
        print("\033[93m[INFO] Сервер остановлен перед пересборкой базы...\033[0m")
        run_py('2_test_parse.py', label='Пересборка базы database.json')
        pause()
    elif cmd in ('5', '8'): run_py('99_help.py', label='Инструкция и заметки')
    elif cmd in ('6', '9'): _service_menu()
    elif cmd == '42': run_py('42_analyzer.py', new_win=True, label='Анализатор 42')
    elif cmd in ('94', '95', '96', '97', '98', '99'): _run_svc_cmd(cmd)
    elif cmd == '0':
        _GRD.mark_exit(BASE, 'Штатный выход из главного меню')
        stop_server(); break
# === END BLOCK: menu ===
# === END BLOCK: menu ===
# === END BLOCK: menu ===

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
# BUILD: v5.4-green-color-all-four-existing-data-files | DATE: 2026-12-09 21:38
# ENCODING: UTF-8 (no BOM)
# CODE: (console_1_v54_green_color_all_four_data_files_u8) — Highlights all 4 present data files in green (and missing ones in red) in db_status_line()

import datetime, glob, re, time
from urllib.request import Request, urlopen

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
# BUILD: v6.2-mount-red-digest-exporter-in-submenu-9 | DATE: 2026-12-10 10:14
# ENCODING: UTF-8 (no BOM)
# CODE: (console_1_v62_mounts_red_digest_exporter_in_submenu_9_u8) — Adds option [9] in service submenu [9] (and quick shortcut 99) to invoke standalone red_digest_exporter.py for v1/v2 red branch digests

import msvcrt, time
from importlib.util import spec_from_file_location, module_from_spec

_MAIN_ITEMS = [
    ("  [1] Обновить код из буфера (нажмите Ctrl+V)", "0_update.py"),
    ("{line2}", ""),
    ("  [3] Сбор страниц с форума по Ctrl+A -> Ctrl+C", "2_grab.py"),
    ("  [4] Собрать / обновить базу из local_data/textData", "2_test_parse.py"),
    ("  [6] Открыть папку local_data/", "базы, выгрузки, XML"),
    ("  [8] Открыть инструкцию и заметки по обновлениям", "99_help.py"),
    ("{line9}", ""),
    ("  [0] Выход", "закрыть сервер и консоль"),
]

_SVC1_RAW = f"{'  [1] Собрать стартовый отчёт для ИИ (000_Start_log)':<54}(project_report_generator)"
_SVC1_RED = f"\033[91m{_SVC1_RAW}\033[0m"
_LINE9_RAW = f"{'  [9] Служебные (отчёты ИИ, сводка, очистка, тесты)':<54}(подменю 1..9)"
_LINE9_ORG = f"\033[38;5;214m{_LINE9_RAW}\033[0m"

_SVC_ITEMS = [
    ("{svc1}", ""),
    ("  [2] Показать сводку по базе и пропущенным", "5_stats.py"),
    ("  [3] Очистить локальные куки, кэш и базу", "4_clean.py"),
    ("  [4] Запустить автотесты парсеров (unittest)", "tests/test_parsers.py"),
    ("  [5] Открыть служебный отчёт в отдельном окне", "96_sys_info.py"),
    ("  [6] Проверить здоровье проекта (базы и связи)", "97_health_check.py"),
    ("  [7] Убрать личные файлы и подготовить к GitHub", "98_github_prep.py"),
    ("  [8] Скачать и сжать справочник игр Steam (.xz)", "3_steam_fetch/clean"),
    ("  [9] Выжимка красных веток Steam (v1 / v2)", "red_digest_exporter.py"),
    ("  [0] Назад", "в главное меню"),
]

def _fmt_box(title, items):
    return "\n".join([
        "=" * 78,
        f"{title:^78}",
        "=" * 78,
        *[l if l in ("{line2}", "{line9}", "{svc1}") else f"{l:<54}({r})" for l, r in items],
        "=" * 78,
    ])

MENU_TPL = _fmt_box("АНАЛИЗАТОР РАЗДАЧ - ГЛАВНАЯ КОНСОЛЬ (v6.2)", _MAIN_ITEMS)
SVC_TPL = _fmt_box("СЛУЖЕБНЫЕ ИНСТРУМЕНТЫ И ДИАГНОСТИКА", _SVC_ITEMS).format(svc1=_SVC1_RED)

_IO_MOD = None
def _get_io():
    global _IO_MOD
    if _IO_MOD is None:
        sp = spec_from_file_location("upd_io0", os.path.join(BASE, "0_upd_io.py"))
        m = module_from_spec(sp); sp.loader.exec_module(m); _IO_MOD = m
    return _IO_MOD

def run_py(fn, new_win=False):
    fp = os.path.join(BASE, fn)
    if not os.path.exists(fp):
        print(f"\n[ОШИБКА] Файл не найден: {fn}\n"); return
    if new_win:
        subprocess.Popen([sys.executable, fp], creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        subprocess.run([sys.executable, fp])

def pause(msg="Нажмите пробел или Enter для возврата..."):
    print(msg, flush=True)
    while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

def read_cmd(max_len=5):
    while msvcrt.kbhit(): msvcrt.getch()
    print("Введите команду или нажмите Ctrl+V для обновления: ", end='', flush=True)
    buf = []
    while True:
        ch = msvcrt.getwch()
        if ch == '\x16' or msvcrt.kbhit():
            time.sleep(0.05)
            while msvcrt.kbhit(): msvcrt.getch()
            clip = _get_io().get_clip()
            if re.search(r'(?m)^#\s*TARGET:', clip):
                print("\n\033[92m[⚡] Обнаружен патч в буфере — запускаю [1] Обновление...\033[0m")
                return '1_auto'
            print("\n\033[93m[INFO] В буфере нет патча (# TARGET:) — вставка отклонена.\033[0m")
            return ''
        if ch in ('\r', '\n') or len(buf) >= max_len:
            if ch not in ('\r', '\n'): buf.append(ch); print(ch, end='', flush=True)
            print(); return ''.join(buf).strip()
        if ch == '\x03': return '0'
        if ch == '\b':
            if buf: buf.pop(); print('\b \b', end='', flush=True)
        elif ch.isprintable(): buf.append(ch); print(ch, end='', flush=True)

def _run_svc_cmd(cmd):
    if cmd in ('1', '95'):
        try:
            sp_m = spec_from_file_location("map0", os.path.join(BASE, "0_map.py"))
            m0 = module_from_spec(sp_m); sp_m.loader.exec_module(m0); m0.build_manifest()
            sp_r = spec_from_file_location("rep_gen", os.path.join(BASE, "bootstrap", "project_report_generator.py"))
            rg = module_from_spec(sp_r); sp_r.loader.exec_module(rg)
            parts = rg.generate_start_reports("v1.6")
            tag = f"[Отчёт чёрного ящика: {len(parts)} томов в 000_Start_log/ | Инструкция: 000_start_ai.py v7.3 | Тихий старт]"
            _get_io().to_clip(tag)
            print(f"\n\033[92m[✔] Манифест обновлён. Томов в 000_Start_log/: {len(parts)} (тег скопирован в буфер)\033[0m")
            for fn, kb in parts: print(f"  - 000_Start_log/{fn} ({kb} КБ)")
        except Exception as e:
            print(f"\n\033[91m[ERR] Сборка отчёта: {e}\033[0m")
        pause(); return True
    if cmd == '2': run_py('5_stats.py'); pause(); return True
    if cmd == '3': stop_server(); run_py('4_clean.py'); return True
    if cmd in ('4', '94'):
        print("\n=== ЗАПУСК МОДУЛЬНЫХ ТЕСТОВ (tests/test_parsers.py) ===\n")
        run_py(os.path.join('tests', 'test_parsers.py')); pause(); return True
    if cmd in ('5', '96'): run_py('96_sys_info.py', new_win=True); return True
    if cmd in ('6', '97'): run_py('97_health_check.py'); return True
    if cmd in ('7', '98'): stop_server(); run_py('98_github_prep.py'); pause(); return True
    if cmd == '8':
        print("\n=== ОБНОВЛЕНИЕ СПРАВОЧНИКА ИГР STEAM ===\n")
        run_py('3_steam_fetch.py')
        run_py('3_steam_clean.py')
        pause(); return True
    if cmd in ('9', '99'):
        run_py('red_digest_exporter.py')
        pause(); return True
    return False

def _service_menu():
    while True:
        os.system('cls'); print(SVC_TPL)
        cmd = read_cmd(5)
        if cmd == '1_auto':
            subprocess.run([sys.executable, os.path.join(BASE, '0_update.py'), '--auto'])
            os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])
        if cmd == '0': return
        _run_svc_cmd(cmd)

while True:
    hist = get_upd_hist()
    raw2 = f"{'  [2] Запустить веб-оболочку в отдельном окне':<54}(3_viewer.py)"
    c2 = "\033[92m" if (hist and hist[0].get('ok')) else ("\033[91m" if (hist is None or hist) else "")
    line2 = f"{c2}{raw2}\033[0m" if c2 else raw2
    os.system('cls'); print(MENU_TPL.format(line2=line2, line9=_LINE9_ORG)); print(db_status_line()); print(fmt_upd_and_task(hist)); print("-" * 78)
    nc_fp = os.path.join(BASE, 'local_data', '_next_cmd.txt')
    if os.path.exists(nc_fp):
        cmd = open(nc_fp, encoding='utf-8').read().strip()
        os.remove(nc_fp)
        print(f"\033[96m[⚡] Быстрый запуск пункта [{cmd}]...\033[0m")
    else:
        cmd = read_cmd(5)
    if cmd in ('1', '1_auto'):
        if cmd == '1_auto': subprocess.run([sys.executable, os.path.join(BASE, '0_update.py'), '--auto'])
        else: run_py('0_update.py')
        os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])
    elif cmd == '2': stop_server(); run_py('3_viewer.py', new_win=True)
    elif cmd == '3': run_py('2_grab.py')
    elif cmd == '4':
        stop_server()
        print("\033[93m[INFO] Сервер остановлен перед пересборкой базы...\033[0m")
        run_py('2_test_parse.py')
        pause()
    elif cmd == '6': os.startfile(os.path.join(BASE, 'local_data'))
    elif cmd == '8': run_py('99_help.py')
    elif cmd == '9': _service_menu()
    elif cmd == '42': run_py('42_analyzer.py', new_win=True)
    elif cmd in ('94', '95', '96', '97', '98', '99'): _run_svc_cmd(cmd)
    elif cmd == '0': stop_server(); break
# === END BLOCK: menu ===
# === END BLOCK: menu ===
# === END BLOCK: menu ===

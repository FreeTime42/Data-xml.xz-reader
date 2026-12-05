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
import datetime, glob

def _fdate(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%d.%m.%Y %H:%M')

def db_status_line():
    xd = os.path.join(BASE, 'local_data', 'xml')
    xzs = glob.glob(os.path.join(glob.escape(xd), '*.xml.xz'))
    dbs = glob.glob(os.path.join(glob.escape(xd), '*.db'))
    jp = os.path.join(DATA_DIR, 'database.json')
    ax = max(xzs, key=os.path.getmtime) if xzs else ''
    ad = max(dbs, key=os.path.getmtime) if dbs else ''
    s_xz = f"{os.path.basename(ax):<28} | {_fdate(ax)}" if ax else "нет"
    s_db = f"{os.path.basename(ad):<28} | {_fdate(ad)}" if ad else "нет"
    s_js = "нет"
    if os.path.exists(jp):
        try:
            with open(jp, 'r', encoding='utf-8') as f: d = json.load(f)
            s_js = f"{'database.json (' + str(len(d.get('items', []))) + ' зап.)':<28} | {d.get('updated_at', _fdate(jp))}"
        except Exception: s_js = f"{'database.json':<28} | {_fdate(jp)}"
    return (
        f"  Архив (.xml.xz)   : {s_xz}\n"
        f"  База SQLite (.db) : {s_db}\n"
        f"  Сборка [4] (JSON) : {s_js}\n" + "-" * 81
    )

def stop_server():
    if not os.path.exists(STATE_F): return
    try:
        with open(STATE_F, 'r', encoding='utf-8') as f:
            pid = int(json.load(f).get('pid', 0))
        if pid > 0:
            subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True)
    except Exception:
        pass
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
MENU = """
=================================================================================
                   АНАЛИЗАТОР РАЗДАЧ — ГЛАВНАЯ КОНСОЛЬ (v3.3)
=================================================================================
  [1] Обновить код / блоки модулей из буфера обмена    (0_update.py)
  [2] Запустить веб-оболочку в отдельном окне          (3_viewer.py)
  [3] Сбор страниц с форума по Ctrl+A -> Ctrl+C        (2_grab.py)
  [4] Собрать / обновить базу из local_data/textData   (2_test_parse.py)
  [5] Показать сводку по базе и пропущенным страницам  (5_stats.py)
  [6] Открыть папку local_data/                        (базы, выгрузки, XML)
  [7] Очистить локальные куки, кэш и базу в папке      (4_clean.py)
  [8] Открыть инструкцию и заметки по обновлениям      (99_help.py)
  [9] Убрать личные файлы и подготовить к GitHub       (98_github_prep.py)
  [0] Выход                                            (закрыть сервер и консоль)
---------------------------------------------------------------------------------"""

while True:
    os.system('cls')
    print(MENU)
    print(db_status_line())
    cmd = input("Введите цифру команды и нажмите Enter: ").strip()
    if cmd == '1':
        stop_server()
        run_py('0_update.py')
        os.execv(sys.executable, [sys.executable] + sys.argv)
    elif cmd == '2':
        stop_server()
        run_py('3_viewer.py', new_win=True)
    elif cmd == '3':
        run_py('2_grab.py')
        input("\nНажмите Enter, чтобы вернуться в меню...")
    elif cmd == '4':
        run_py('2_test_parse.py')
        input("\nНажмите Enter, чтобы вернуться в меню...")
    elif cmd == '5':
        run_py('5_stats.py')
    elif cmd == '6':
        loc = os.path.join(BASE, 'local_data')
        os.makedirs(loc, exist_ok=True)
        os.startfile(loc)
    elif cmd == '7':
        stop_server()
        run_py('4_clean.py')
    elif cmd == '8':
        run_py('99_help.py')
    elif cmd == '9':
        stop_server()
        run_py('98_github_prep.py')
        input("\nНажмите Enter, чтобы вернуться в меню...")
    elif cmd == '0':
        stop_server()
        break
# === END BLOCK: menu ===

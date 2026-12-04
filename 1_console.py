# -*- coding: utf-8 -*-
# TARGET: 1_console.py
# BUILD: v2.8-local-data-paths | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (con_1console_v28_uses_ignored_local_data_dir_u8) — Points console state and data folder shortcut to ignored local_data/data
import json, msvcrt, os, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
STATE_F = os.path.join(DATA_DIR, '_viewer.json')

def stop_server():
    if os.path.exists(STATE_F):
        try:
            pid = json.load(open(STATE_F, 'r', encoding='utf-8')).get('pid', 0)
            if pid and int(pid) > 0: subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)], capture_output=True)
        except Exception: pass
        try: os.remove(STATE_F)
        except Exception: pass

def run_mod(fn, pause_ok=False):
    r = subprocess.run([sys.executable, os.path.join(BASE, fn)])
    if r.returncode != 0:
        print(f"\n\033[91m[СБОЙ МОДУЛЯ {fn}] Код: {r.returncode}. Нажмите ПРОБЕЛ...\033[0m")
        while msvcrt.getwch() not in (' ', '\r', '\n', '\x1b'): pass
    elif pause_ok:
        print("\nНажмите ПРОБЕЛ для возврата в меню...")
        while msvcrt.getwch() not in (' ', '\r', '\n', '\x1b'): pass

while True:
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=====================================================================================")
    print("                    АНАЛИЗАТОР РАЗДАЧ — ГЛАВНАЯ КОНСОЛЬ (v2.8)                       ")
    print("=====================================================================================")
    print(" [1] Обновить код / блоки модулей из буфера обмена    (0_update.py)")
    print(" [2] Открыть веб-оболочку в отдельном окне            (3_viewer.py)")
    print(" [3] Сбор страниц с форума по Ctrl+A -> Ctrl+C        (2_grab.py)")
    print(" [4] Собрать / обновить базу из local_data/textData   (2_test_parse.py)")
    print(" [5] Показать сводку по базе и пропущенным страницам  (5_stats.py)")
    print(" [6] Открыть папку local_data/                        (базы, выгрузки, XML)")
    print(" [7] Очистить локальные куки, кэш и базу в папке      (4_clean.py)")
    print(" [8] Открыть инструкцию и заметки по обновлениям      (99_help.py)")
    print(" [9] Упаковать личные файлы и подготовить к GitHub    (98_github_prep.py)")
    print(" [0] Выход                                            (закрыть сервер и консоль)")
    print("-------------------------------------------------------------------------------------")
    cmd = input("Введите цифру команды и нажмите Enter: ").strip()

    if cmd == '1':
        stop_server(); run_mod('0_update.py'); os.execv(sys.executable, [sys.executable] + sys.argv)
    elif cmd == '2':
        stop_server(); subprocess.Popen([sys.executable, os.path.join(BASE, '3_viewer.py')], creationflags=subprocess.CREATE_NEW_CONSOLE)
    elif cmd == '3': run_mod('2_grab.py')
    elif cmd == '4': run_mod('2_test_parse.py', pause_ok=True)
    elif cmd == '5': run_mod('5_stats.py')
    elif cmd == '6':
        loc = os.path.join(BASE, 'local_data'); os.makedirs(loc, exist_ok=True); os.startfile(loc)
    elif cmd == '7': stop_server(); run_mod('4_clean.py')
    elif cmd == '8': run_mod('99_help.py')
    elif cmd == '9': stop_server(); run_mod('98_github_prep.py', pause_ok=True)
    elif cmd == '0': stop_server(); break

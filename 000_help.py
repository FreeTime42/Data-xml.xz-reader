# BUILD: v1.0-protected-emergency-rescue-tool | DATE: 2026-12-05 22:22
# ENCODING: UTF-8 (no BOM)
# CODE: (help_000_v10_standalone_recovery_for_console_and_syntax_checks_u8) — Protected standalone recovery script: checks all .py files, restores 1_console.py if broken, clears stale server locks, and copies diagnostics
import glob, os, py_compile, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, R, C, Y, X = '\033[92m', '\033[91m', '\033[96m', '\033[93m', '\033[0m'

RESCUE_LINES = [
    "# -*- coding: utf-8 -*-",
    "# BUILD: v4.7-rescue-restored-console | DATE: 2026-12-05 22:22",
    "# ENCODING: UTF-8 (no BOM)",
    "# CODE: (con_1console_v47_restored_by_000_help_emergency_u8) — Clean standalone console restored by 000_help.py",
    "import json, os, subprocess, sys",
    "if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')",
    "os.system('')",
    "BASE = os.path.dirname(os.path.abspath(__file__))",
    "DATA_DIR = os.path.join(BASE, 'local_data', 'data')",
    "STATE_F = os.path.join(DATA_DIR, '_viewer.json')",
    "# === BLOCK: helpers ===",
    "from urllib.request import Request, urlopen",
    "def get_upd_hist(): return []",
    "def fmt_upd_and_task(h): return '  Консоль восстановлена через 000_help.py'",
    "def db_status_line(): return '  База: local_data/data/database.json\\n' + '-' * 81",
    "def stop_server():",
    "    if not os.path.exists(STATE_F): return",
    "    try:",
    "        st = json.load(open(STATE_F, encoding='utf-8'))",
    "        if st.get('url'): urlopen(Request(st['url'].rstrip('/') + '/api/shutdown', data=b'{}', method='POST'), timeout=1.0).read()",
    "    except Exception: pass",
    "    try: os.remove(STATE_F)",
    "    except OSError: pass",
    "def run_py(fn, new_win=False):",
    "    fp = os.path.join(BASE, fn)",
    "    if new_win: subprocess.Popen([sys.executable, fp], creationflags=subprocess.CREATE_NEW_CONSOLE)",
    "    else: subprocess.run([sys.executable, fp])",
    "# === END BLOCK: helpers ===",
    "# === BLOCK: menu ===",
    "while True:",
    "    os.system('cls')",
    "    print('=== АВАРИЙНАЯ КОНСОЛЬ (000_help.py) ===\\n[1] Обновить (0_update.py) | [2] Сервер | [0] Выход')",
    "    cmd = input('Команда: ').strip()",
    "    if cmd == '1': run_py('0_update.py'); os.execv(sys.executable, [sys.executable, os.path.abspath(__file__)])",
    "    elif cmd == '2': stop_server(); run_py('3_viewer.py', new_win=True)",
    "    elif cmd == '0': stop_server(); break",
    "# === END BLOCK: menu ===",
]

def check_all():
    errs = []
    for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py'))):
        try: py_compile.compile(p, doraise=True)
        except Exception as e: errs.append(f"{os.path.basename(p)}: {e}")
    return errs

while True:
    os.system('cls')
    print(f"{C}=== АВАРИЙНЫЙ СПАСАТЕЛЬ — 000_help.py (НЕПРИКОСНОВЕННЫЙ) ==={X}")
    print("  [1] Проверить все .py файлы и скопировать отчёт в буфер")
    print("  [2] Восстановить главную консоль (1_console.py)")
    print("  [3] Снять зависшую блокировку сервера и показать логи ошибок")
    print("  [0] Выход\n" + "-" * 65)
    ch = input("Выбор: ").strip()
    if ch == '1':
        es = check_all()
        msg = "ВСЕ ФАЙЛЫ .py БЕЗ ОШИБОК!" if not es else "\n".join(es)
        print(f"\n{R if es else G}{msg}{X}")
        subprocess.run(['clip'], input=msg.encode('utf-16le'))
        input("\nОтчёт в буфере (Ctrl+V в чат). Enter...")
    elif ch == '2':
        with open(os.path.join(BASE, '1_console.py'), 'w', encoding='utf-8', newline='\n') as f:
            f.write("\n".join(RESCUE_LINES) + "\n")
        print(f"\n{G}[✔] 1_console.py восстановлена! Запустите её и вставьте патч.{X}")
        input("Enter...")
    elif ch == '3':
        sf = os.path.join(BASE, 'local_data', 'data', '_viewer.json')
        if os.path.exists(sf): os.remove(sf); print(f"{G}[✔] Блокировка удалена.{X}")
        lf = os.path.join(BASE, 'local_data', 'update_history.log')
        if os.path.exists(lf):
            tail = "\n".join(open(lf, encoding='utf-8', errors='replace').read().splitlines()[-10:])
            print(f"\n{Y}=== ЛОГ ==={X}\n{tail}")
            subprocess.run(['clip'], input=tail.encode('utf-16le'))
        input("\nEnter...")
    elif ch == '0': break

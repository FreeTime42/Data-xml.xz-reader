# BUILD: v1.5-fix-steam-cache-path | DATE: 2026-12-08 11:46
# ENCODING: UTF-8 (no BOM)
# CODE: (clean_4_v15_fixes_local_data_steam_cache_path_u8) — Points cleanup targets to local_data/steam_cache.json and steam_rate.json while preserving saves and user_marks.json
import msvcrt, os, shutil, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
LOC_DIR = os.path.join(BASE, 'local_data')
DATA_DIR = os.path.join(LOC_DIR, 'data')
G, Y, Z = '\033[92m', '\033[93m', '\033[0m'

PROTECTED = {'user_marks.json'}
TARGETS = [
    os.path.join(DATA_DIR, 'database.json'),
    os.path.join(DATA_DIR, 'database.csv'),
    os.path.join(DATA_DIR, '_viewer.json'),
    os.path.join(LOC_DIR, 'steam_cache.json'),
    os.path.join(LOC_DIR, 'steam_rate.json'),
    os.path.join(LOC_DIR, 'sys_report.txt'),
]

print("=== ОЧИСТКА КЭША И ВРЕМЕННЫХ ДАННЫХ (v1.5) ===\n")
removed = 0
for fp in TARGETS:
    if os.path.basename(fp) in PROTECTED: continue
    if os.path.exists(fp):
        os.remove(fp)
        print(f"  [-] Удалён: {os.path.relpath(fp, BASE)}")
        removed += 1

for root, dirs, _ in os.walk(BASE):
    if '__pycache__' in dirs:
        pp = os.path.join(root, '__pycache__')
        shutil.rmtree(pp, ignore_errors=True)
        print(f"  [-] Удалён кэш: {os.path.relpath(pp, BASE)}")
        removed += 1

if removed == 0:
    print(f"{Y}[i] Временных файлов и кэша для удаления не найдено.{Z}")
else:
    print(f"\n{G}[✔] Очистка завершена (удалено объектов: {removed}). Личные метки и сейвы сохранены.{Z}")

while msvcrt.kbhit(): msvcrt.getch()
print("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...", flush=True)
while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

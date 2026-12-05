# BUILD: v1.4-protect-marks-and-saves | DATE: 2026-12-05 14:52 | ENCODING: UTF-8 (no BOM)
# CODE: (clean_4_v14_protects_user_marks_and_saves_folder_u8) — Cleans cache, temp reports, and parsed database files while strictly preserving local_data/saves and user_marks.json
import glob, msvcrt, os, shutil, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
G, Y, Z = '\033[92m', '\033[93m', '\033[0m'

PROTECTED = {'user_marks.json'}
TARGETS = [
    os.path.join(DATA_DIR, 'database.json'),
    os.path.join(DATA_DIR, 'database.csv'),
    os.path.join(DATA_DIR, 'steam_cache.json'),
    os.path.join(DATA_DIR, '_viewer.json'),
    os.path.join(BASE, 'local_data', 'sys_report.txt'),
]

print("=== ОЧИСТКА КЭША И ВРЕМЕННЫХ ДАННЫХ (v1.4) ===\n")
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

if not removed:
    print("  Временных файлов и кэша для удаления не найдено.")

print(f"\n{G}[✔ ЗАЩИЩЕНО] Папка local_data/saves/ и текущие метки (user_marks.json) сохранены.{Z}")
print(f"{Y}[i] Архивы .xml.xz, база .db и исходники textData/ не затрагивались.{Z}")

while msvcrt.kbhit(): msvcrt.getch()
print("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...", flush=True)
while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

# BUILD: v1.8-auto-untrack-start-log-and-release-msg | DATE: 2026-12-08 11:46
# ENCODING: UTF-8 (no BOM)
# CODE: (github_prep_98_v18_auto_untracks_start_log_and_prints_commit_u8) — Automatically untracks 000_Start_log/ from Git index and prints up-to-date release commit command
import datetime, importlib.util, msvcrt, os, re, shutil, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
PRIV_DIR = os.path.join(BASE, 'local_data', 'private')
G, Y, R, Z = '\033[92m', '\033[93m', '\033[91m', '\033[0m'

GITIGNORE_TXT = """# Локальные базы, выгрузки, архивы, стартовые логи и личные метки
local_data/
000_Start_log/
*.db
*.xml.xz
sys_report.txt

# Кэш Python и системные файлы
__pycache__/
*.py[cod]
*$py.class
.vscode/
.idea/
.DS_Store
Thumbs.db
"""

ALLOWED_FIXED = {'README.md', 'START.bat', '.gitignore', 'LICENSE', '00_manifest.json', '00_block_versions.json'}
_KEBAB_DIR = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

print("=== ПОДГОТОВКА ПРОЕКТА К ВЫКЛАДКЕ НА GITHUB (v1.8) ===\n")

try:
    sp = importlib.util.spec_from_file_location("map0", os.path.join(BASE, "0_map.py"))
    m0 = importlib.util.module_from_spec(sp); sp.loader.exec_module(m0)
    m0.build_manifest()
    print(f"{G}[✔] Живой манифест 00_manifest.json обновлён.{Z}")
except Exception as e:
    print(f"{Y}[!] Не удалось обновить 00_manifest.json: {e}{Z}")

gi_path = os.path.join(BASE, '.gitignore')
with open(gi_path, 'w', encoding='utf-8', newline='\n') as f:
    f.write(GITIGNORE_TXT)
print(f"{G}[✔] Файл .gitignore обновлён (local_data/ и 000_Start_log/ надёжно исключены).{Z}")

if os.path.exists(os.path.join(BASE, '.git')):
    r = subprocess.run(['git', 'rm', '-r', '--cached', '--ignore-unmatch', '000_Start_log'], cwd=BASE, capture_output=True, text=True)
    if r.stdout.strip():
        print(f"{Y}[!] Снята с отслеживания Git папка 000_Start_log/{Z}")

moved = []
for nm in sorted(os.listdir(BASE)):
    if nm in ('.git', '.github', '__pycache__', 'local_data', '000_Start_log'): continue
    fp = os.path.join(BASE, nm)
    if os.path.isdir(fp):
        if _KEBAB_DIR.match(nm): continue
        os.makedirs(PRIV_DIR, exist_ok=True)
        shutil.move(fp, os.path.join(PRIV_DIR, nm))
        moved.append(nm + '/')
        continue
    is_mod = bool(re.match(r'^\d+_[A-Za-z0-9_]+\.py$', nm))
    if not is_mod and nm not in ALLOWED_FIXED:
        os.makedirs(PRIV_DIR, exist_ok=True)
        shutil.move(fp, os.path.join(PRIV_DIR, nm))
        moved.append(nm)

if moved:
    print(f"{Y}[!] Перенесены лишние файлы в local_data/private/: {', '.join(moved)}{Z}")
else:
    print(f"{G}[✔] Корень проекта чист — посторонних или временных файлов не найдено.{Z}")

pub_files = [nm for nm in sorted(os.listdir(BASE)) if os.path.isfile(os.path.join(BASE, nm))]
print(f"\nГотово к публикации файлов в корне: {len(pub_files)} шт.")
print("  " + ", ".join(pub_files))

today = datetime.datetime.now().strftime('%Y-%m-%d')
print(f"\n{G}--- Команды для загрузки на GitHub ---{Z}")
print("  git status")
print("  git add .")
print(f'  git commit -m "Release {today}: Steam background pump, AI naming standard & bootstrap logs"')
print("  git push")

while msvcrt.kbhit(): msvcrt.getch()
print("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...", flush=True)
while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

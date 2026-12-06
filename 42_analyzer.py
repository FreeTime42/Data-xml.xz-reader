# BUILD: v3.65-collect-system-and-code-data | DATE: 2026-12-06 18:40
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v365_collects_system_and_code_data_u8) — Collects live code metrics (modules, lines, blocks, functions) and system/DB metrics (JSON, SQLite, Steam cache) into clipboard
import glob, json, os, sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
py_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(BASE), '*.py')))
total_lines = sum(len(open(os.path.join(BASE, f), encoding='utf-8', errors='replace').read().splitlines()) for f in py_files)
total_kb = sum(os.path.getsize(os.path.join(BASE, f)) for f in py_files) / 1024

man = json.load(open(os.path.join(BASE, '00_manifest.json'), encoding='utf-8')).get('files', {}) if os.path.exists(os.path.join(BASE, '00_manifest.json')) else {}
total_funcs = sum(len(v.get('functions', [])) for v in man.values())
total_blocks = sum(len(v.get('blocks', [])) for v in man.values())

db_json_cnt = 0
jp = os.path.join(BASE, 'local_data', 'data', 'database.json')
if os.path.exists(jp):
    db_json_cnt = len(json.load(open(jp, encoding='utf-8')).get('items', []))

sql_cnt, sql_cats = 0, []
dbs = glob.glob(os.path.join(glob.escape(os.path.join(BASE, 'local_data', 'xml')), '*.db'))
if dbs:
    con = sqlite3.connect(max(dbs, key=os.path.getmtime))
    try:
        sql_cnt = con.execute("SELECT COUNT(*) FROM torrents").fetchone()[0]
        sql_cats = [r[0] for r in con.execute("SELECT DISTINCT forum_name FROM torrents WHERE forum_name LIKE '%Фильм%' OR forum_name LIKE '%Кино%' LIMIT 10").fetchall()]
    except Exception as e:
        print(f"[DEBUG] sqlite: {e}")
    finally:
        con.close()

print("=== СВОДКА СИСТЕМЫ И КОДА ===")
print(f"Код: {len(py_files)} модулей | {total_lines} строк | {total_kb:.1f} КБ | блоков: {total_blocks} | функций: {total_funcs}")
print(f"База JSON (игры/ветки): {db_json_cnt} записей")
print(f"База SQLite (весь архив): {sql_cnt} записей")
print(f"Кино-категории в SQLite (пример): {', '.join(sql_cats) if sql_cats else 'не найдены'}")

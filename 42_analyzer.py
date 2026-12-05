# BUILD: v2.44-sample-rus-mods-sql | DATE: 2026-12-05 23:58
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v244_samples_rus_and_mods_titles_from_sqlite_u8) — Queries SQLite for exact category names and sample titles of Русификаторы and Моды
import glob, os, sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
dbs = glob.glob(os.path.join(glob.escape(os.path.join(BASE, 'local_data', 'xml')), '*.db'))
con = sqlite3.connect(max(dbs, key=os.path.getmtime))
cats = [r[0] for r in con.execute("SELECT DISTINCT cat FROM torrents WHERE cat LIKE '%Русификатор%' OR cat LIKE '%Моды%'").fetchall()]
print("Категории:", cats)
for c in cats[:3]:
    print(f"\n--- {c} ---")
    for (t,) in con.execute("SELECT title FROM torrents WHERE cat=? LIMIT 6", (c,)).fetchall():
        print(" ", t)

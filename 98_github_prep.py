# -*- coding: utf-8 -*-
# TARGET: 98_github_prep.py
# BUILD: v1.1-migrate-to-local-data | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (git_98githubprep_v11_migrates_all_user_data_into_local_data_u8) — Moves data/, textData/, xml/, and stray files into ignored local_data/ folder
import os, shutil, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
LOC = os.path.join(BASE, 'local_data')
PRIV = os.path.join(LOC, 'private')
for sub in ('data', 'textData', 'xml', 'private'):
    os.makedirs(os.path.join(LOC, sub), exist_ok=True)

KEEP_ROOT = {
    '0_update.py', '1_console.py', '2_branches.py', '2_grab.py', '2_test_parse.py',
    '3_bridge.py', '3_ui.py', '3_ui_css.py', '3_ui_js.py', '3_viewer.py',
    '3_xml_mgr.py', '3_xml_work.py', '4_clean.py', '5_stats.py',
    '98_github_prep.py', '99_help.py', 'README.md', 'START.bat', '.gitignore',
    'local_data', '.git', '__pycache__'
}

def merge_move(src, dst):
    if os.path.isdir(src):
        os.makedirs(dst, exist_ok=True)
        for item in os.listdir(src):
            merge_move(os.path.join(src, item), os.path.join(dst, item))
        try: os.rmdir(src)
        except Exception: pass
    else:
        if os.path.exists(dst): os.remove(dst)
        shutil.move(src, dst)

for d in ('data', 'textData', 'xml'):
    sp = os.path.join(BASE, d)
    if os.path.exists(sp):
        merge_move(sp, os.path.join(LOC, d))
        print(f"[ПЕРЕНОС] {d}/ -> local_data/{d}/")

moved = []
for fn in os.listdir(BASE):
    if fn not in KEEP_ROOT:
        merge_move(os.path.join(BASE, fn), os.path.join(PRIV, fn))
        moved.append(fn)

print("\n=== ПРОЕКТ ОЧИЩЕН ДЛЯ GITHUB ===")
print(f"Личные папки перенесены в local_data/ (полностью скрыта в .gitignore).")
print(f"Лишние файлы в local_data/private/: {moved if moved else 'нет'}")

# -*- coding: utf-8 -*-
# TARGET: 98_github_prep.py
# BUILD: v1.2-safe-merge-move | DATE: 2026-12-04 23:29 | ENCODING: UTF-8 (no BOM)
# CODE: (git_98githubprep_v12_handles_symlinks_and_dir_collisions_u8) — Prevents traversing directory symlinks and safely replaces colliding paths during move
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
    if os.path.isdir(src) and not os.path.islink(src):
        if os.path.isfile(dst) or os.path.islink(dst): os.remove(dst)
        os.makedirs(dst, exist_ok=True)
        for item in os.listdir(src):
            merge_move(os.path.join(src, item), os.path.join(dst, item))
        try: os.rmdir(src)
        except OSError: pass
    else:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.isdir(dst) and not os.path.islink(dst): shutil.rmtree(dst)
        elif os.path.lexists(dst): os.remove(dst)
        shutil.move(src, dst)

for d in ('data', 'textData', 'xml'):
    sp = os.path.join(BASE, d)
    if os.path.exists(sp):
        merge_move(sp, os.path.join(LOC, d))
        print(f"[ПЕРЕНОС] {d}/ -> local_data/{d}/")

moved = []
for fn in os.listdir(BASE):
    if fn not in KEEP_ROOT:
        try:
            merge_move(os.path.join(BASE, fn), os.path.join(PRIV, fn))
            moved.append(fn)
        except OSError as e:
            print(f"[ПРОПУСК] {fn}: {e}")

print("\n=== ПРОЕКТ ОЧИЩЕН ДЛЯ GITHUB ===")
print("Личные папки перенесены в local_data/ (полностью скрыта в .gitignore).")
print(f"Лишние файлы в local_data/private/: {moved if moved else 'нет'}")

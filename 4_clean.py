# -*- coding: utf-8 -*-
# TARGET: 4_clean.py
# BUILD: v1.3-safe-glob-and-report | DATE: 2026-12-04 23:30 | ENCODING: UTF-8 (no BOM)
# CODE: (cln_4clean_v13_escapes_glob_path_and_reports_errors_u8) — Uses glob.escape for paths with brackets, recreates local_data/data, and reports locked files
import glob, os, shutil, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
LOC = os.path.join(BASE, 'local_data')
ESC_LOC = glob.escape(LOC)

print("=== ОЧИСТКА ЛОКАЛЬНОГО КЭША (local_data) ===")
ans = input("Очистить временные файлы, кэш и database.json в local_data/? (y/N): ").strip().lower()
if ans in ('y', 'д', 'yes', 'да'):
    removed, errs = 0, []
    for sub in ('data', os.path.join('xml', '*.tmp*')):
        for item in glob.glob(os.path.join(ESC_LOC, sub)):
            try:
                if os.path.isdir(item): shutil.rmtree(item)
                else: os.remove(item)
                removed += 1
            except OSError as e:
                errs.append(f"{os.path.basename(item)}: {e}")
    os.makedirs(os.path.join(LOC, 'data'), exist_ok=True)
    if errs:
        print(f"[ВНИМАНИЕ] Удалено: {removed}, не удалось удалить: {len(errs)}")
        for err in errs: print(f"  - {err}")
    else:
        print(f"[OK] Локальный кэш очищен (удалено объектов: {removed}; textData/ и XML сохранены).")
else:
    print("Отменено.")
input("\nНажмите Enter для выхода...")

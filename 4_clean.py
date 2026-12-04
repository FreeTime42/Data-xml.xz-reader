# -*- coding: utf-8 -*-
# TARGET: 4_clean.py
# BUILD: v1.2-clean-local-data | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (cln_4clean_v12_cleans_local_data_cache_only_u8) — Cleans temporary cache and database files strictly inside local_data/
import glob, os, shutil, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
LOC = os.path.join(BASE, 'local_data')

print("=== ОЧИСТКА ЛОКАЛЬНОГО КЭША (local_data) ===")
ans = input("Очистить временные файлы, кэш и database.json в local_data/? (y/N): ").strip().lower()
if ans in ('y', 'д', 'yes', 'да'):
    for sub in ('data', os.path.join('xml', '*.tmp*')):
        p = os.path.join(LOC, sub)
        for item in glob.glob(p):
            try:
                if os.path.isdir(item): shutil.rmtree(item, ignore_errors=True)
                else: os.remove(item)
            except Exception: pass
    print("[OK] Локальный кэш в local_data/ очищен (исходники textData/ и XML-архивы сохранены).")
else:
    print("Отменено.")
input("\nНажмите Enter для выхода...")

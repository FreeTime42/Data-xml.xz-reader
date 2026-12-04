# -*- coding: utf-8 -*-
# TARGET: 5_stats.py
# BUILD: v1.1-stats-local-data | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (sts_5stats_v11_reads_local_data_folders_u8) — Scans local_data/textData and local_data/data for page gaps and summary stats
import json, os, re, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
TEXT_DIR = os.path.join(BASE, 'local_data', 'textData')
DB_F = os.path.join(BASE, 'local_data', 'data', 'database.json')

print("=== СВОДКА ПО БАЗЕ И ПРОПУЩЕННЫМ СТРАНИЦАМ ===")
if os.path.exists(DB_F):
    items = json.load(open(DB_F, 'r', encoding='utf-8')).get('items', [])
    print(f"Всего раздач в database.json: {len(items)}")
else:
    print("База local_data/data/database.json ещё не собрана (выполните [4]).")

print("\n--- Проверка папок local_data/textData ---")
if os.path.isdir(TEXT_DIR):
    for root, _, fs in os.walk(TEXT_DIR):
        nums = sorted(int(fn[:4]) for fn in fs if re.match(r'^\d{4}\.txt$', fn))
        if nums:
            rel = os.path.relpath(root, TEXT_DIR)
            mx = nums[-1]; miss = [str(i) for i in range(1, mx + 1) if i not in set(nums)]
            st = f"Пропуски ({len(miss)}): {', '.join(miss[:15])}" if miss else "Полный комплект!"
            print(f"  {rel}: {len(nums)}/{mx} стр. | {st}")
input("\nНажмите Enter для выхода...")

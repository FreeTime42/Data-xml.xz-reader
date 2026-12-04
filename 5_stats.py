# -*- coding: utf-8 -*-
# TARGET: 5_stats.py
# BUILD: v1.2-safe-json-and-empty-hints | DATE: 2026-12-04 23:30 | ENCODING: UTF-8 (no BOM)
# CODE: (sts_5stats_v12_adds_safe_json_read_and_empty_folder_msg_u8) — Wraps database.json read in with-open/try-except and shows clear messages when folders are empty
import json, os, re, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
TEXT_DIR = os.path.join(BASE, 'local_data', 'textData')
DB_F = os.path.join(BASE, 'local_data', 'data', 'database.json')

print("=== СВОДКА ПО БАЗЕ И ПРОПУЩЕННЫМ СТРАНИЦАМ ===")
if os.path.exists(DB_F):
    try:
        with open(DB_F, 'r', encoding='utf-8') as f:
            items = json.load(f).get('items', [])
        print(f"Всего раздач в database.json: {len(items)}")
    except Exception as e:
        print(f"Ошибка чтения database.json: {e}")
else:
    print("База local_data/data/database.json ещё не собрана (выполните [4]).")

print("\n--- Проверка папок local_data/textData ---")
found = 0
if os.path.isdir(TEXT_DIR):
    for root, _, fs in os.walk(TEXT_DIR):
        nums = sorted(int(fn[:4]) for fn in fs if re.match(r'^\d{4}\.txt$', fn))
        if nums:
            found += 1
            rel = os.path.relpath(root, TEXT_DIR)
            mx = nums[-1]; miss = [str(i) for i in range(1, mx + 1) if i not in set(nums)]
            tail = f" ... (+{len(miss) - 15})" if len(miss) > 15 else ""
            st = f"Пропуски ({len(miss)}): {', '.join(miss[:15])}{tail}" if miss else "Полный комплект!"
            print(f"  {rel}: {len(nums)}/{mx} стр. | {st}")
if not found:
    print("  Сохранённых страниц в local_data/textData пока нет (выполните [3]).")
input("\nНажмите Enter для выхода...")

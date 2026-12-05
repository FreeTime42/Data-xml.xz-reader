# BUILD: v2.13-check-tab1-ids | DATE: 2026-12-05 19:26 | ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v213_prints_tab1_html_and_ui_js_helpers_u8) — Inspects 3_ui_tab1.py and top of 3_ui_js.py to match exact DOM element IDs
import os

BASE = os.path.dirname(os.path.abspath(__file__))
print("=== 3_ui_tab1.py ===")
print(open(os.path.join(BASE, '3_ui_tab1.py'), encoding='utf-8').read())
print("=== 3_ui_js.py (L1..45) ===")
lines = open(os.path.join(BASE, '3_ui_js.py'), encoding='utf-8').read().splitlines()
print("\n".join(f"L{i+1}: {lines[i]}" for i in range(min(45, len(lines)))))

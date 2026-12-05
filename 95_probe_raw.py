# BUILD: v1.7-dump-ui-tabs | DATE: 2026-12-05 18:45 | ENCODING: UTF-8 (no BOM)
# CODE: (probe_raw_95_v17_dumps_3ui_and_tab_switcher_via_updater_u8) — Exports 3_ui.py and tab switching logic from 3_ui_js.py into clipboard via 0_update.py
import os

BASE = os.path.dirname(os.path.abspath(__file__))
u1 = open(os.path.join(BASE, '3_ui.py'), encoding='utf-8').read()
u2 = open(os.path.join(BASE, '3_ui_js.py'), encoding='utf-8').read()
lines = [l for l in u2.splitlines() if any(k in l for k in ('setTab', 'v1', 'v2', 'v3', 'v4', 't1', 't2', 't3', 't4', 'initTab'))]
print("=== 3_ui.py ===\n" + u1 + "\n=== 3_ui_js.py (tabs) ===\n" + "\n".join(lines[:60]))

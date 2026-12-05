# BUILD: v2.40-cleanup-temp-probes | DATE: 2026-12-05 23:26
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v240_removes_obsolete_probe_scripts_and_submaps_u8) — Removes obsolete 95_probe_raw.py, 97_err_probe.py, 0_map_db.py, and 0_map_ui.py
import glob, os

BASE = os.path.dirname(os.path.abspath(__file__))
removed = []
for fn in ('95_probe_raw.py', '97_err_probe.py', '0_map_db.py', '0_map_ui.py'):
    fp = os.path.join(BASE, fn)
    if os.path.exists(fp):
        os.remove(fp)
        removed.append(fn)
left = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(BASE), '*.py')))
print(f"Удалено: {removed or 'уже чисто'}\nОсталось модулей: {len(left)}")

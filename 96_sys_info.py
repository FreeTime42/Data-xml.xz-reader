# BUILD: v2.0-delegate-to-guard-audit-core | DATE: 2026-12-10 11:52
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_info_96_v20_delegates_to_guard_audit_core_u8) — Delegates system report generation to guard_audit_core.py, writes local_data/sys_report.txt, and copies report to clipboard

import importlib.util, msvcrt, os, subprocess, sys, traceback
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
REP_FILE = os.path.join(BASE, 'local_data', 'sys_report.txt')

try:
    sp = importlib.util.spec_from_file_location("grd_aud", os.path.join(BASE, "guard_audit_core.py"))
    mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    rep = mod.run_full_audit(BASE)
    print(rep, flush=True)
    os.makedirs(os.path.dirname(REP_FILE), exist_ok=True)
    with open(REP_FILE, 'w', encoding='utf-8') as f: f.write(rep)
    try: subprocess.run(['clip'], input=rep.encode('utf-16le'), check=True)
    except Exception: pass
except Exception:
    print("\n[КРИТИЧЕСКАЯ ОШИБКА 96_sys_info.py]:")
    traceback.print_exc()

while msvcrt.kbhit(): msvcrt.getch()
print("\n[Отчёт скопирован в буфер] Нажмите ПРОБЕЛ или ENTER для выхода...", flush=True)
while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

# BUILD: v3.1-ansi-colored-health-output | DATE: 2026-12-10 11:53
# ENCODING: UTF-8 (no BOM)
# CODE: (health_check_97_v31_adds_ansi_colors_to_console_output_u8) — Colorizes headers, status badges, and inline values with ANSI codes in terminal while keeping clipboard text plain Markdown

import importlib.util, msvcrt, os, re, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, Y, R, C, W, Z = '\033[92m', '\033[93m', '\033[91m', '\033[96m', '\033[1;97m', '\033[0m'

def _copy_clip(txt):
    try:
        sp = importlib.util.spec_from_file_location("updio", os.path.join(BASE, "0_upd_io.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        m.to_clip(txt)
        return True
    except Exception:
        return False

def _colorize(md):
    out = []
    for ln in md.splitlines():
        if ln.startswith('###'):
            out.append(f"\033[1;96m{ln}{Z}")
            continue
        s = re.sub(r'\*\*\[ЗЕЛ\]\*\*', f"{G}[ЗЕЛ]{Z}", ln)
        s = re.sub(r'\*\*\[ОРН\]\*\*', f"{Y}[ОРН]{Z}", s)
        s = re.sub(r'\*\*\[КРС\]\*\*', f"{R}[КРС]{Z}", s)
        s = re.sub(r'`(\d+\s+ЗЕЛ)`', f"{G}\\1{Z}", s)
        s = re.sub(r'`(\d+\s+ОРН)`', f"{Y}\\1{Z}", s)
        s = re.sub(r'`(\d+\s+КРС)`', f"{R}\\1{Z}", s)
        s = s.replace('**ВСЁ ОТЛИЧНО**', f"\033[1;92mВСЁ ОТЛИЧНО{Z}")
        s = s.replace('**ЕСТЬ ПРЕДУПРЕЖДЕНИЯ**', f"\033[1;93mЕСТЬ ПРЕДУПРЕЖДЕНИЯ{Z}")
        s = s.replace('**ANTI-LIE: ОБНАРУЖЕНЫ ОШИБКИ**', f"\033[1;91mANTI-LIE: ОБНАРУЖЕНЫ ОШИБКИ{Z}")
        s = s.replace('**ОТСУТСТВУЕТ**', f"{R}ОТСУТСТВУЕТ{Z}")
        s = re.sub(r'`([^`]+)`', f"{C}\\1{Z}", s)
        s = re.sub(r'\*\*([^*]+)\*\*', f"{W}\\1{Z}", s)
        out.append(s)
    return "\n".join(out)

def run_health():
    sp = importlib.util.spec_from_file_location("grd_aud", os.path.join(BASE, "guard_audit_core.py"))
    mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
    rep = mod.run_full_audit(BASE)
    print(_colorize(rep), flush=True)
    if _copy_clip(rep):
        print(f"\n{C}[📋] Отчёт скопирован в буфер обмена (можно вставить в чат через Ctrl+V).{Z}", flush=True)

if __name__ == '__main__':
    run_health()
    while msvcrt.kbhit(): msvcrt.getch()
    print("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...", flush=True)
    while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

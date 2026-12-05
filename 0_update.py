# BUILD: v3.2-modular-external-validators | DATE: 2026-12-05 11:08 | ENCODING: UTF-8 (no BOM)
# CODE: (upd_0update_v32_delegates_checks_to_external_0_chk_modules_u8) — Lightweight updater delegating validation to external 0_chk_*.py modules and reporting which module caught an error
import glob, hashlib, msvcrt, os, re, sys, tkinter as tk
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, R, Z = '\033[92m', '\033[91m', '\033[0m'

def load_mod(fn):
    fp = os.path.join(BASE, fn)
    sp = spec_from_file_location(fn[:-3], fp)
    m = module_from_spec(sp); sp.loader.exec_module(m)
    return m

def run_probe(fn, msg):
    pp = os.path.join(BASE, '97_err_probe.py')
    if os.path.exists(pp):
        try: print(f"\n{load_mod('97_err_probe.py').analyze_file(fn, msg)}")
        except Exception: pass

def get_clip():
    r = tk.Tk(); r.withdraw()
    try: return r.clipboard_get()
    except Exception: return ""
    finally: r.destroy()

def wait_key(msg):
    while msvcrt.kbhit(): msvcrt.getch()
    print(msg, flush=True)
    while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

print("=== МОДУЛЬНЫЙ ОБНОВЛЯТОР (0_update.py v3.2) ===")
wait_key("Нажмите ПРОБЕЛ или ENTER для считывания буфера...")
has_err = False
try:
    meta = load_mod('0_chk_meta.py')
    code_chks = [load_mod(os.path.basename(p)) for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '0_chk_*.py'))) if os.path.basename(p) != '0_chk_meta.py']
    raw = get_clip().replace('\r\n', '\n').strip()
    if not raw:
        print(f"{R}[ОШИБКА] Буфер обмена пуст!{Z}")
        wait_key("\nНажмите ПРОБЕЛ или ENTER для выхода..."); sys.exit(1)

    sections = [p.strip() for p in re.split(r'(?m)^(?=#\s*TARGET:\s*)', raw) if re.match(r'^#\s*TARGET:\s*', p.strip())]
    if not sections:
        print(f"{R}[ОШИБКА] В буфере нет '# TARGET: ...'!{Z}")
        wait_key("\nНажмите ПРОБЕЛ или ENTER для выхода..."); sys.exit(1)

    for sec in sections:
        lines = sec.split('\n')
        m_t = re.search(r'#\s*TARGET:\s*([^\s|]+)', lines[0])
        m_b = re.search(r'\|\s*BLOCK:\s*([^\s|]+)', lines[0])
        fn = os.path.basename(m_t.group(1))
        bn = m_b.group(1) if m_b else ""
        body, err = meta.check_hash(fn, '\n'.join(lines[1:]).strip())
        if err:
            print(f"{R}[ОШИБКА] Нашёл модуль {meta.MOD_NAME}: {err}{Z}"); has_err = True; continue
        if err := meta.check_size(fn, body):
            print(f"{R}[ОШИБКА] Нашёл модуль {meta.MOD_NAME}: {err}{Z}"); has_err = True; continue
        fp, new_code, lbl, err = meta.apply_target(BASE, fn, bn, body)
        if err:
            print(f"{R}[ОШИБКА] Нашёл модуль {meta.MOD_NAME}: {err}{Z}")
            run_probe(fn, err); has_err = True; continue
        bad = False
        for chk in code_chks:
            if hasattr(chk, 'check_code') and (err := chk.check_code(fn, new_code)):
                mname = getattr(chk, 'MOD_NAME', '0_chk_?')
                print(f"{R}[ОШИБКА] Нашёл модуль {mname}: {lbl} -> {err} (запись отменена!){Z}")
                run_probe(fn, f"[{mname}] {lbl}: {err}"); has_err = True; bad = True; break
        if bad: continue
        with open(fp, 'w', encoding='utf-8', newline='\n') as f: f.write(new_code)
        crc = hashlib.sha256(new_code.encode('utf-8')).hexdigest()[:8]
        kb = len(body.encode('utf-8')) / 1024
        print(f"{G}[✔ OK] {lbl} ({kb:.2f} КБ) | Проверили: {len(code_chks)+1} мод. | CRC:{crc}{Z}")
except Exception as e:
    print(f"{R}[СБОЙ ОБНОВЛЯТОРА] {e}{Z}"); has_err = True

wait_key("\nБыли ошибки! Нажмите ПРОБЕЛ или ENTER для выхода..." if has_err else "\nНажмите ПРОБЕЛ или ENTER для выхода...")

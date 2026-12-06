# BUILD: v4.7-skip-system-files-in-block-log | DATE: 2026-12-06 18:14
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_0update_v47_skips_system_files_in_block_version_log_u8) — Excludes 0_update.py, 42_analyzer.py, 0_map.py, and 00_manifest.json from 00_block_versions.json logging so only working modules are tracked
import glob, hashlib, os, re, subprocess, sys
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, R, B, Z = '\033[92m', '\033[91m', '\033[96m', '\033[0m'
SKIP_LOG = {'0_update.py', '42_analyzer.py', '0_map.py', '00_manifest.json'}

def load_mod(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

io = load_mod('0_upd_io.py')
print("=== МОДУЛЬНЫЙ ОБНОВЛЯТОР (0_update.py v4.7) ===")
if '--auto' not in sys.argv: io.wait_any_exit("Нажмите ПРОБЕЛ, ENTER или Ctrl+V...")

err_log, ok_lbls, last_crc, step_s, next_s = [], [], "", "", ""
try:
    meta = load_mod('0_chk_meta.py')
    chks = [load_mod(os.path.basename(p)) for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '0_chk_*.py'))) if os.path.basename(p) != '0_chk_meta.py']
    raw = io.get_clip().replace('\r\n', '\n').strip()
    if m_st := re.search(r'(?m)^#\s*STEP:\s*([^\n|]+)(?:\|\s*NEXT:\s*(.+))?$', raw):
        step_s, next_s = m_st.group(1).strip(), (m_st.group(2) or '').strip()
    secs = [p.strip() for p in re.split(r'(?m)^(?=#\s*TARGET:\s*)', raw) if re.match(r'^#\s*TARGET:\s*', p.strip())] if raw else []
    if not secs: err_log.append("[ОШИБКА] Нет '# TARGET: ...'"); print(f"{R}{err_log[-1]}{Z}")
    an_fp = os.path.join(BASE, '42_analyzer.py')
    for sec in secs:
        ls = sec.split('\n')
        m_t, m_b = re.search(r'#\s*TARGET:\s*([^\s|]+)', ls[0]), re.search(r'\|\s*BLOCK:\s*([^\s|]+)', ls[0])
        fn, bn = os.path.basename(m_t.group(1)), (m_b.group(1) if m_b else "")
        body, err = meta.check_hash(fn, '\n'.join(ls[1:]).strip(), bn)
        if not err: err = meta.check_size(fn, body)
        if err: err_log.append(f"[{meta.MOD_NAME}] {err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}"); continue
        fp, new_code, lbl, err = meta.apply_target(BASE, fn, bn, body)
        if err: err_log.append(f"[{meta.MOD_NAME}] {err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}"); continue
        if fn.endswith('.py'):
            try: compile(new_code, fn, 'exec')
            except SyntaxError as se:
                err_log.append(f"[0_update.py] Синтаксис {fn} (стр. {se.lineno}): {se.msg}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}"); continue
        bad = False
        for c in chks:
            if hasattr(c, 'check_code') and (ce := c.check_code(fn, new_code)):
                msg = f"[{getattr(c, 'MOD_NAME', '0_chk_?')}] {lbl} -> {ce}"
                prb = load_mod('97_err_probe.py').analyze_file(fn, msg) if os.path.exists(os.path.join(BASE, '97_err_probe.py')) else ""
                err_log.append(msg + ("\n" + prb if prb else "")); print(f"{R}[ОШИБКА] {msg}{Z}"); bad = True; break
        if bad: continue
        with open(fp, 'w', encoding='utf-8', newline='\n') as f: f.write(new_code)
        last_crc = hashlib.sha256(new_code.encode('utf-8')).hexdigest()[:8]; ok_lbls.append(lbl)
        print(f"{G}[✔ OK] {lbl} ({len(body.encode('utf-8'))/1024:.2f} КБ) | CRC:{last_crc}{Z}")
        if os.path.exists(an_fp) and fn not in SKIP_LOG:
            subprocess.run([sys.executable, an_fp, '--log-block', fn, bn or 'full', step_s or lbl], capture_output=True)
        if fn == '42_analyzer.py':
            if out42 := subprocess.run([sys.executable, fp, '--auto'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip(): err_log.append(out42)
except Exception as e: err_log.append(f"[СБОЙ] {e}"); print(f"{R}[СБОЙ] {e}{Z}")

summary = ", ".join(ok_lbls) if len(ok_lbls) <= 2 else f"{ok_lbls[0]} (+{len(ok_lbls)-1})"
if err_log:
    full_e = "\n\n".join(err_log)[:4500]
    io.to_clip(full_e); io.save_st(False, summary, last_crc, step_s, "Отдать отчёт (Ctrl+V в чат)", err_log[0][:56], full_e)
    print(f"\n{R}[!] Отчёт в буфере (жмите Ctrl+V в чате).{Z}")
elif ok_lbls: io.save_st(True, summary, last_crc, step_s, next_s)
hint = f"\n{B}[ЗАДАЧА] {step_s}" + (f" -> Далее: {next_s}" if next_s else "") + Z if (step_s or next_s) else ""
io.wait_any_exit("\nНажмите Ctrl+V (или ПРОБЕЛ / ENTER), чтобы закрыть..." + hint)

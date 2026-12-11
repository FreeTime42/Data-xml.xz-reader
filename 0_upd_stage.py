# BUILD: v1.2-connect-updater-tail-guard | DATE: 2026-12-11 10:07
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_stage_0_v12_connects_updater_tail_guard_u8) — Integrates sys-modules/updater/tail_guard.py into run_pass1 to validate # END_CHUNK checksums and log exact truncated tail lines on SyntaxError

import contextlib, hashlib, io as pyio, os, re, runpy, sys
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
G, R, D, Z = '\033[92m', '\033[91m', '\033[90m', '\033[0m'
SKIP_LOG = {'42_analyzer.py', '00_manifest.json'}

def _load_tail_guard():
    fp = os.path.join(BASE, 'sys-modules', 'updater', 'tail_guard.py')
    if not os.path.exists(fp): return None
    sp = spec_from_file_location('upd_tg_sub', fp)
    m = module_from_spec(sp); sp.loader.exec_module(m)
    return m

def write_atomic(p, txt):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(txt)
    os.replace(p + '.tmp', p)

def run_pass1(secs, meta, chks, err_log, step_msg, load_mod):
    staged, virt, tg = [], {}, _load_tail_guard()
    for sec in secs:
        ls = sec.split('\n')
        m_t, m_b = re.search(r'#\s*TARGET:\s*([^\s|]+)', ls[0]), re.search(r'\|\s*BLOCK:\s*([^\s|]+)', ls[0])
        fn, bn, raw_body = m_t.group(1).replace('\\', '/').strip('/'), (m_b.group(1) if m_b else ""), '\n'.join(ls[1:]).strip()
        body, tg_err = tg.check_and_strip(raw_body) if tg else (raw_body, "")
        if tg_err:
            err_log.append(f"[TAIL-GUARD] {tg_err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}", flush=True); break
        step_msg(f"Проверка {fn}"); _, err = meta.check_hash(fn, body, bn)
        if err: err_log.append(f"[{meta.MOD_NAME}] {err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}", flush=True); break
        fp = os.path.join(BASE, *fn.split('/')); had_v = fp in virt
        prev_d = open(fp, encoding='utf-8').read() if (not had_v and os.path.exists(fp)) else None
        if had_v: write_atomic(fp, virt[fp])
        try: fp, new_code, lbl, err = meta.apply_target(BASE, fn, bn, body)
        finally:
            if had_v: write_atomic(fp, prev_d) if prev_d is not None else (os.remove(fp) if os.path.exists(fp) else None)
        if not err: err = meta.check_size(fn, new_code)
        if err: err_log.append(f"[{meta.MOD_NAME}] {err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}", flush=True); break
        if fn.endswith('.py'):
            try: compile(new_code, fn, 'exec')
            except SyntaxError as se:
                msg = tg.format_syntax_err(fn, raw_body, se) if tg else f"[0_update.py] Синтаксис {fn} (стр. {se.lineno}): {se.msg}"
                err_log.append(msg); print(f"{R}[ОШИБКА] {msg}{Z}", flush=True); break
        bad = False
        for c in chks:
            if hasattr(c, 'check_code') and (ce := c.check_code(os.path.basename(fn), new_code)):
                msg = f"[{getattr(c, 'MOD_NAME', '0_chk_?')}] {lbl} -> {ce}"
                prb = load_mod('97_err_probe.py').analyze_file(fn, msg) if os.path.exists(os.path.join(BASE, '97_err_probe.py')) else ""
                err_log.append(msg + ("\n" + prb if prb else "")); print(f"{R}[ОШИБКА] {msg}{Z}", flush=True); bad = True; break
        if bad: break
        virt[fp] = new_code; staged.append((fn, bn, fp, new_code, body, lbl))
    return staged

def run_pass2(staged, step_s, err_log, diag_log, ok_lbls, ok_msgs, step_msg, log_ver_fn):
    backups, p42, h_all = {}, [], hashlib.sha256()
    try:
        for fn, bn, fp, new_code, body, lbl in staged:
            if fn == '42_analyzer.py' and 'v3.6-cascading-debug-cli-tools' not in new_code:
                p42.append((fn, bn, fp, new_code, body, lbl)); continue
            if fp not in backups: backups[fp] = open(fp, encoding='utf-8').read() if os.path.exists(fp) else None
            step_msg(f"Запись {lbl}"); write_atomic(fp, new_code); h_all.update(new_code.encode('utf-8')); ok_lbls.append(lbl)
            ok_msgs.append(f"{G}[✔ OK] {lbl} ({len(body.encode('utf-8'))/1024:.2f} КБ) | CRC:{hashlib.sha256(new_code.encode('utf-8')).hexdigest()[:8]}{Z}")
            if os.path.basename(fn) not in SKIP_LOG:
                try: log_ver_fn(fn, bn or 'full', step_s or lbl, body)
                except Exception as le: print(f"{D}[DEBUG] log_ver: {le}{Z}", flush=True)
    except Exception as e:
        for r_fp, r_old in backups.items():
            try: write_atomic(r_fp, r_old) if r_old is not None else (os.remove(r_fp) if os.path.exists(r_fp) else None)
            except Exception as re_e: print(f"{R}[ROLLBACK ERR] {r_fp}: {re_e}{Z}", flush=True)
        err_log.append(f"[СБОЙ ЗАПИСИ — ОТКАТ] {e}"); print(f"{R}{err_log[-1]}{Z}", flush=True); return ""
    for fn, bn, fp, new_code, body, lbl in p42:
        prev42 = open(fp, encoding='utf-8').read() if os.path.exists(fp) else ""
        try:
            step_msg(f"Запуск {lbl}"); write_atomic(fp, new_code); h_all.update(new_code.encode('utf-8')); ok_lbls.append(lbl)
            ok_msgs.append(f"{G}[✔ OK] {lbl} ({len(body.encode('utf-8'))/1024:.2f} КБ) | CRC:{hashlib.sha256(new_code.encode('utf-8')).hexdigest()[:8]}{Z}")
            buf = pyio.StringIO()
            with contextlib.redirect_stdout(buf):
                old_argv = sys.argv[:]; sys.argv = [fp, '--auto']
                try: runpy.run_path(fp, run_name='__main__')
                finally: sys.argv = old_argv
            if out42 := buf.getvalue().strip():
                if re.search(r'(?m)^(?:\[ERR\]|\[ОШИБКА\]|Traceback)', out42): err_log.append(out42)
                else: diag_log.append(out42)
        finally:
            write_atomic(os.path.join(BASE, 'local_data', '_last_42.py'), new_code)
            if prev42: write_atomic(fp, prev42)
    return h_all.hexdigest()[:8] if staged else ""
# END_CHUNK

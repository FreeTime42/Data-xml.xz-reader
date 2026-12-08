# BUILD: v6.0-support-feature-subpaths-and-naming-standard | DATE: 2026-12-08 11:08
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_0update_v60_preserves_relative_subpaths_for_feature_dirs_u8) — Preserves relative directory paths in # TARGET: (e.g. steam-core/review_cache.py) so new feature modules can be created inside kebab-case folders
import contextlib, datetime, glob, hashlib, io as pyio, json, os, re, runpy, sys
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, O, Y, R, B, D, Z = '\033[92m', '\033[38;5;208m', '\033[93m', '\033[91m', '\033[96m', '\033[90m', '\033[0m'
SKIP_LOG = {'0_update.py', '42_analyzer.py', '0_map.py', '00_manifest.json'}

def step_msg(txt): print(f"{D}[В РАБОТЕ] {txt}...{Z}", flush=True)
def load_mod(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

def log_ver_direct(fn, bn, desc):
    vf = os.path.join(BASE, '00_block_versions.json')
    data = json.load(open(vf, encoding='utf-8')) if os.path.exists(vf) else {}
    fe = data.setdefault(fn, {}); k = bn or 'full'
    pv = fe.get(k, {}).get('version', ''); nv = 'v1.0'
    if pv.startswith('v') and '.' in pv:
        try: a, b = pv[1:].split('.', 1); nv = f"v{int(a)}.{int(b)+1}"
        except Exception: nv = 'v1.0'
    fe[k] = {'version': nv, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'desc': (desc or 'Обновление').strip()}
    with open(vf + '.tmp', 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(vf + '.tmp', vf)

def fmt_action(err_log, diag_log, next_s, step_s, sync_id):
    nx = (next_s or "").strip()
    m_fr = re.search(r'\b(\d+)/(\d+)\b', f"{step_s} {nx}")
    frac = f" {m_fr.group(1)}/{m_fr.group(2)}" if m_fr else ""
    is_partial = bool(m_fr and int(m_fr.group(1)) < int(m_fr.group(2)))
    if err_log:
        return "err", f"{sync_id} [Ошибка]", f"{R}{sync_id} [Ошибка]{Z}", "Отдайте отчёт в чат (Ctrl+V)"
    if diag_log or is_partial or nx.startswith(('[В ЧАТ]', '[ОБНОВЛЕНИЕ]')):
        lbl = f"{sync_id} [Обновление]{frac}"
        return "upd", lbl, f"{O}{lbl}{Z}", "Вставьте отчёт/прогресс в чат (Ctrl+V)"
    if nx.startswith(('[ЗАПУСТИТЬ]', '[ПРОВЕРИТЬ]')) or ('2' in nx and ('сервер' in nx.lower() or 'перезапуст' in nx.lower())):
        lbl = f"{sync_id} [Проверить]"
        return "chk", lbl, f"{Y}{lbl}{Z}", "Нажмите [2] в меню для перезапуска сервера и проверьте"
    lbl = f"{sync_id} [Успех]"
    return "ok", lbl, f"{G}{lbl}{Z}", ""

io = load_mod('0_upd_io.py')
print("=== МОДУЛЬНЫЙ ОБНОВЛЯТОР (0_update.py v6.0) ===", flush=True)
if '--auto' not in sys.argv: io.wait_any_exit("Нажмите ПРОБЕЛ, ENTER или Ctrl+V...")

err_log, diag_log, ok_lbls, ok_msgs, last_crc, chk_tag, step_s, next_s = [], [], [], [], "", "", "", ""
try:
    step_msg("Загрузка валидаторов"); meta = load_mod('0_chk_meta.py')
    chks = [load_mod(os.path.basename(p)) for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '0_chk_*.py'))) if os.path.basename(p) != '0_chk_meta.py']
    step_msg("Чтение буфера обмена"); raw = io.get_clip().replace('\r\n', '\n').strip()
    if m_ck := re.search(r'(?m)^#\s*\[КУСОК\s*#(\d+)\]', raw): chk_tag = f"#{m_ck.group(1)}"
    if m_st := re.search(r'(?m)^#\s*STEP:\s*([^\n|]+)(?:\|\s*NEXT:\s*(.+))?$', raw): step_s, next_s = m_st.group(1).strip(), (m_st.group(2) or '').strip()
    secs = [p.strip() for p in re.split(r'(?m)^(?=#\s*TARGET:\s*)', raw) if re.match(r'^#\s*TARGET:\s*', p.strip())] if raw else []
    if not secs: err_log.append("[ОШИБКА] Нет '# TARGET: ...'"); print(f"{R}{err_log[-1]}{Z}", flush=True)
    for sec in secs:
        ls = sec.split('\n')
        m_t, m_b = re.search(r'#\s*TARGET:\s*([^\s|]+)', ls[0]), re.search(r'\|\s*BLOCK:\s*([^\s|]+)', ls[0])
        fn, bn = m_t.group(1).replace('\\', '/').strip('/'), (m_b.group(1) if m_b else "")
        step_msg(f"Проверка {fn}"); body, err = meta.check_hash(fn, '\n'.join(ls[1:]).strip(), bn)
        if not err: err = meta.check_size(fn, body)
        if err: err_log.append(f"[{meta.MOD_NAME}] {err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}", flush=True); continue
        fp, new_code, lbl, err = meta.apply_target(BASE, fn, bn, body)
        if err: err_log.append(f"[{meta.MOD_NAME}] {err}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}", flush=True); continue
        if fn.endswith('.py'):
            try: compile(new_code, fn, 'exec')
            except SyntaxError as se: err_log.append(f"[0_update.py] Синтаксис {fn} (стр. {se.lineno}): {se.msg}"); print(f"{R}[ОШИБКА] {err_log[-1]}{Z}", flush=True); continue
        bad = False
        for c in chks:
            if hasattr(c, 'check_code') and (ce := c.check_code(os.path.basename(fn), new_code)):
                msg = f"[{getattr(c, 'MOD_NAME', '0_chk_?')}] {lbl} -> {ce}"
                prb = load_mod('97_err_probe.py').analyze_file(fn, msg) if os.path.exists(os.path.join(BASE, '97_err_probe.py')) else ""
                err_log.append(msg + ("\n" + prb if prb else "")); print(f"{R}[ОШИБКА] {msg}{Z}", flush=True); bad = True; break
        if bad: continue
        is_s42 = (fn == '42_analyzer.py' and 'v3.6-cascading-debug-cli-tools' not in new_code)
        prev42 = open(fp, encoding='utf-8').read() if (is_s42 and os.path.exists(fp)) else ""
        try:
            step_msg(f"Запись {lbl}"); tmp = fp + '.tmp'
            with open(tmp, 'w', encoding='utf-8', newline='\n') as f: f.write(new_code)
            os.replace(tmp, fp); last_crc = hashlib.sha256(new_code.encode('utf-8')).hexdigest()[:8]; ok_lbls.append(lbl)
            ok_msgs.append(f"{G}[✔ OK] {lbl} ({len(body.encode('utf-8'))/1024:.2f} КБ) | CRC:{last_crc}{Z}")
            if os.path.basename(fn) not in SKIP_LOG:
                try: log_ver_direct(fn, bn or 'full', step_s or lbl)
                except Exception as le: print(f"{D}[DEBUG] log_ver: {le}{Z}", flush=True)
            if fn == '42_analyzer.py':
                step_msg("Запуск 42_analyzer.py"); buf = pyio.StringIO()
                with contextlib.redirect_stdout(buf):
                    old_argv = sys.argv[:]; sys.argv = [fp, '--auto']
                    try: runpy.run_path(fp, run_name='__main__')
                    finally: sys.argv = old_argv
                if out42 := buf.getvalue().strip():
                    if re.search(r'(?m)^(?:\[ERR\]|\[ОШИБКА\]|Traceback)', out42): err_log.append(out42)
                    else: diag_log.append(out42)
        finally:
            if is_s42:
                os.makedirs(os.path.join(BASE, 'local_data'), exist_ok=True)
                with open(os.path.join(BASE, 'local_data', '_last_42.py'), 'w', encoding='utf-8', newline='\n') as sf: sf.write(new_code)
                if prev42:
                    with open(fp, 'w', encoding='utf-8', newline='\n') as rf: rf.write(prev42)
except Exception as e: err_log.append(f"[СБОЙ] {e}"); print(f"{R}[СБОЙ] {e}{Z}", flush=True)

for om in ok_msgs: print(om, flush=True)
sync_id = f"{chk_tag}-{last_crc}" if (chk_tag and last_crc) else (last_crc or chk_tag or "00000000")
summary = ", ".join(ok_lbls) if len(ok_lbls) <= 2 else f"{ok_lbls[0]} (+{len(ok_lbls)-1})"
kind, plain_act, color_act, hint = fmt_action(err_log, diag_log, next_s, step_s, sync_id)
if kind == "err":
    full_e = ("\n\n".join(err_log)[:4400] + f"\n\n{plain_act}").strip(); io.to_clip(full_e)
    io.save_st(False, summary, last_crc, step_s, plain_act, err_log[0][:56], full_e)
elif kind == "upd":
    body_u = "\n\n".join(diag_log)[:4400]
    full_u = (f"{body_u}\n\n{plain_act}" if body_u else plain_act).strip(); io.to_clip(full_u)
    io.save_st(True, summary, last_crc, step_s, plain_act, "", full_u)
else:
    io.to_clip(plain_act)
    if ok_lbls: io.save_st(True, summary, last_crc, step_s, plain_act)
if hint: print(f"\n{D}{hint}{Z}", flush=True)
print(("\n" if not hint else "") + color_act, flush=True); io.wait_any_exit("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...")

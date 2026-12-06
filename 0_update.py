# BUILD: v5.7-fix-diagnostic-clipboard-and-width | DATE: 2026-12-06 22:48
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_0update_v57_fixes_diagnostic_clipboard_copy_u8) — Ensures 42_analyzer.py diagnostic output is always copied to clipboard when NEXT is [В ЧАТ] or on errors, and trims 81-char lines to 78
import contextlib, datetime, glob, hashlib, io as pyio, json, os, re, runpy, sys
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, Y, R, B, D, Z = '\033[92m', '\033[93m', '\033[91m', '\033[96m', '\033[90m', '\033[0m'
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

def fmt_action(err_log, next_s):
    if err_log: return f"{R}[В ЧАТ] Отдать отчёт — текст уже в буфере, вставьте в чат (Ctrl+V){Z}"
    nx = (next_s or "").strip()
    for pfx, col in (('[В ЧАТ]', R), ('[ЗАПУСТИТЬ]', B), ('[ПРОВЕРИТЬ]', Y), ('[ГОТОВО]', G)):
        if nx.startswith(pfx): return f"{col}{nx}{Z}"
    if '2' in nx and ('сервер' in nx.lower() or 'перезапуст' in nx.lower()):
        return f"{B}[ЗАПУСТИТЬ] Сервер [2] — нажмите цифру 2 для перезапуска сервера{Z}"
    return f"{G}[ГОТОВО] {nx or 'Задача выполнена — можно продолжать работу'}{Z}"

c_fp = os.path.join(BASE, '1_console.py')
if os.path.exists(c_fp):
    ct = open(c_fp, encoding='utf-8').read()
    ct2 = ct.replace('=' * 81, '=' * 78).replace('"-" * 81', '"-" * 78')
    if ct2 != ct:
        with open(c_fp + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(ct2)
        os.replace(c_fp + '.tmp', c_fp)

io = load_mod('0_upd_io.py')
print("=== МОДУЛЬНЫЙ ОБНОВЛЯТОР (0_update.py v5.7) ===", flush=True)
if '--auto' not in sys.argv: io.wait_any_exit("Нажмите ПРОБЕЛ, ENTER или Ctrl+V...")

err_log, ok_lbls, ok_msgs, last_crc, step_s, next_s = [], [], [], "", "", ""
try:
    step_msg("Загрузка валидаторов"); meta = load_mod('0_chk_meta.py')
    chks = [load_mod(os.path.basename(p)) for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '0_chk_*.py'))) if os.path.basename(p) != '0_chk_meta.py']
    step_msg("Чтение буфера обмена"); raw = io.get_clip().replace('\r\n', '\n').strip()
    if m_st := re.search(r'(?m)^#\s*STEP:\s*([^\n|]+)(?:\|\s*NEXT:\s*(.+))?$', raw): step_s, next_s = m_st.group(1).strip(), (m_st.group(2) or '').strip()
    secs = [p.strip() for p in re.split(r'(?m)^(?=#\s*TARGET:\s*)', raw) if re.match(r'^#\s*TARGET:\s*', p.strip())] if raw else []
    if not secs: err_log.append("[ОШИБКА] Нет '# TARGET: ...'"); print(f"{R}{err_log[-1]}{Z}", flush=True)
    for sec in secs:
        ls = sec.split('\n')
        m_t, m_b = re.search(r'#\s*TARGET:\s*([^\s|]+)', ls[0]), re.search(r'\|\s*BLOCK:\s*([^\s|]+)', ls[0])
        fn, bn = os.path.basename(m_t.group(1)), (m_b.group(1) if m_b else "")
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
            if hasattr(c, 'check_code') and (ce := c.check_code(fn, new_code)):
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
            if fn not in SKIP_LOG:
                try: log_ver_direct(fn, bn or 'full', step_s or lbl)
                except Exception as le: print(f"{D}[DEBUG] log_ver: {le}{Z}", flush=True)
            if fn == '42_analyzer.py':
                step_msg("Запуск 42_analyzer.py"); buf = pyio.StringIO()
                with contextlib.redirect_stdout(buf):
                    old_argv = sys.argv[:]; sys.argv = [fp, '--auto']
                    try: runpy.run_path(fp, run_name='__main__')
                    finally: sys.argv = old_argv
                if out42 := buf.getvalue().strip():
                    is_diag = next_s.startswith('[В ЧАТ]') or any(t in out42 for t in ('[ERR]', '[ОШИБКА]', 'Traceback'))
                    if is_diag: err_log.append(out42)
                    else: ok_msgs.append(f"{Y}{out42}{Z}")
        finally:
            if is_s42:
                os.makedirs(os.path.join(BASE, 'local_data'), exist_ok=True)
                with open(os.path.join(BASE, 'local_data', '_last_42.py'), 'w', encoding='utf-8', newline='\n') as sf: sf.write(new_code)
                if prev42:
                    with open(fp, 'w', encoding='utf-8', newline='\n') as rf: rf.write(prev42)
except Exception as e: err_log.append(f"[СБОЙ] {e}"); print(f"{R}[СБОЙ] {e}{Z}", flush=True)

for om in ok_msgs: print(om, flush=True)
summary = ", ".join(ok_lbls) if len(ok_lbls) <= 2 else f"{ok_lbls[0]} (+{len(ok_lbls)-1})"
act_line = fmt_action(err_log, next_s)
if err_log:
    full_e = "\n\n".join(err_log)[:4500]; io.to_clip(full_e)
    io.save_st(False, summary, last_crc, step_s, "[В ЧАТ] Отдать отчёт — вставьте в чат (Ctrl+V)", err_log[0][:56], full_e)
elif ok_lbls: io.save_st(True, summary, last_crc, step_s, re.sub(r'\033\[[0-9;]*m', '', act_line))
print("\n" + act_line, flush=True); io.wait_any_exit("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...")

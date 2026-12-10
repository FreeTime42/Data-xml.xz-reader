# BUILD: v6.2-modular-atomic-updater | DATE: 2026-12-09 14:28
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_0update_v62_connects_stage_module_and_build_sync_u8) — Delegates two-pass staging to 0_upd_stage.py, extracts # BUILD: tag from body in log_ver_direct, uses strict fmt_action regex, and marks helpers/pipeline blocks

import datetime, glob, json, os, re, sys
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, O, Y, R, B, D, Z = '\033[92m', '\033[38;5;208m', '\033[93m', '\033[91m', '\033[96m', '\033[90m', '\033[0m'

# === BLOCK: helpers ===
# BUILD: v7.3-store-seq-as-string-in-meta | DATE: 2026-12-10 14:02
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_helpers_v73_stores_seq_as_string_in_meta_u8) — Eliminates all int and str values from 00_block_versions.json by storing sequence counter as nested dict of strings inside _meta so report generator never crashes

def step_msg(txt): print(f"{D}[В РАБОТЕ] {txt}...{Z}", flush=True)

def load_mod(fn):
    sp = spec_from_file_location(fn[:-3], os.path.join(BASE, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

def log_ver_direct(fn, bn, desc, body=""):
    vf = os.path.join(BASE, '00_block_versions.json')
    raw = "\n".join(ln for ln in open(vf, encoding='utf-8').read().splitlines() if not ln.lstrip().startswith('//')) if os.path.exists(vf) else "{}"
    data = json.loads(raw or "{}")
    old_meta = data.pop('_meta', {})
    for old_k in [k for k in data if k in ('_last_commit', '_comment') or re.match(r'^\d+\.\d{3}$', k)]:
        data.pop(old_k, None)
    prev_seq = 518
    if isinstance(old_meta, dict):
        sq = old_meta.get('seq')
        if isinstance(sq, int): prev_seq = sq
        elif isinstance(sq, dict):
            if isinstance(sq.get('val'), int): prev_seq = sq['val']
            elif m_s := re.match(r'^(\d+)\.(\d{3})$', str(sq.get('version', ''))):
                prev_seq = int(m_s.group(1)) * 1000 + int(m_s.group(2))
    seq = prev_seq + 1
    fe = data.setdefault(fn, {}); k = bn or 'full'; nv = ''
    for ln in (body or '').splitlines():
        if ln.strip():
            if m := re.match(r'^#\s*BUILD:\s*(v\d+\.\d+(?:-[A-Za-z0-9._-]+)?)', ln.strip()): nv = m.group(1)
            break
    if not nv:
        pv = fe.get(k, {}).get('version', ''); nv = 'v1.0'
        if m_v := re.match(r'^v(\d+)\.(\d+)', pv): nv = f"v{int(m_v.group(1))}.{int(m_v.group(2))+1}"
    d = re.sub(r'^(?:\[Шаг\s*\d+/\d+\]\s*|\d+\.\d{3}\s*(?:\|\s*|В\s+)?)', '', (desc or 'обновление').strip())
    d = re.sub(rf'^(?:В\s+)?{re.escape(fn)}(?:\s*\(BLOCK:\s*[^)]+\))?\s*', '', d, flags=re.I)
    d = re.sub(rf'\s+в\s+{re.escape(fn)}(?:\s*\(BLOCK:\s*[^)]+\))?$', '', d, flags=re.I).strip(' .')
    if d: d = d[0].lower() + d[1:]
    blk_s = f" ({bn})" if (bn and bn != 'full') else ""
    body_s = f"В {fn}{blk_s} {d}"
    ver_s = f"{seq // 1000}.{seq % 1000:03d}"
    fe[k] = {'version': nv, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'desc': f"{ver_s} {body_s}"}
    data['_meta'] = {'seq': {'version': ver_s, 'date': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'desc': f"{ver_s} {body_s}"}}
    with open(vf + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(vf + '.tmp', vf)

def fmt_action(err_log, diag_log, next_s, step_s, sync_id):
    nx = (next_s or "").strip()
    m_fr = re.search(r'\b(\d+)/(\d+)\b', f"{step_s} {nx}")
    frac = f" {m_fr.group(1)}/{m_fr.group(2)}" if m_fr else ""
    if err_log: return "err", f"{sync_id} [Ошибка]", f"{R}{sync_id} [Ошибка]{Z}", "Отдайте отчёт в чат (Ctrl+V)"
    if diag_log or (m_fr and int(m_fr.group(1)) < int(m_fr.group(2))) or nx.startswith(('[В ЧАТ]', '[ОБНОВЛЕНИЕ]')):
        lbl = f"{sync_id} [Обновление]{frac}"; return "upd", lbl, f"{O}{lbl}{Z}", "Вставьте отчёт/прогресс в чат (Ctrl+V)"
    if re.match(r'^\[(?:ЗАПУСТИТЬ|ПРОВЕРИТЬ)(?::\d+)?\]', nx):
        lbl = f"{sync_id} [Проверить]"; return "chk", lbl, f"{Y}{lbl}{Z}", "Нажмите [2] в меню для перезапуска сервера и проверьте"
    lbl = f"{sync_id} [Успех]"; return "ok", lbl, f"{G}{lbl}{Z}", ""
# === END BLOCK: helpers ===

# === BLOCK: pipeline ===
# BUILD: v6.2-pipeline-atomic-orchestrator | DATE: 2026-12-09 14:28
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_pipeline_v62_orchestrates_pass1_and_pass2_u8) — Reads clipboard, calls 0_upd_stage.run_pass1 and run_pass2, updates state/clipboard, and prompts exit

io, stg = load_mod('0_upd_io.py'), load_mod('0_upd_stage.py')
print("=== МОДУЛЬНЫЙ ОБНОВЛЯТОР (0_update.py v6.2) ===", flush=True)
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
    else:
        staged = stg.run_pass1(secs, meta, chks, err_log, step_msg, load_mod)
        if not err_log and staged: last_crc = stg.run_pass2(staged, step_s, err_log, diag_log, ok_lbls, ok_msgs, step_msg, log_ver_direct)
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
# === END BLOCK: pipeline ===

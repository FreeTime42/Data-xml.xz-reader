# BUILD: v2.5-add-crc-tag-to-top10-and-clean-events | DATE: 2026-12-10 12:13
# ENCODING: UTF-8 (no BOM)
# CODE: (task_guard_v25_adds_crc_tag_to_top10_and_cleans_events_u8) — Includes #1-<crc> tag in each of the last 10 updates and restricts _extract_events strictly to HH:MM:SS event lines

import atexit, glob, hashlib, json, msvcrt, os, re, subprocess, sys, threading, time
from datetime import datetime
from importlib.util import spec_from_file_location, module_from_spec

_STATE = {'base': None, 'last_task': 'idle', 'closed': False}
_TOP_MARK = "### Итог здоровья и Anti-Lie"
_SES_MARK = "### Журнал сессии консоли"

def fmt_ms(sec):
    ms = int(round(sec * 1000))
    return f"{sec:.2f}с ({ms}мс)" if sec >= 1.0 else f"{ms}мс"

def _get_crc(base, u):
    if u.get('crc'): return str(u['crc'])[:8]
    fn = str(u.get('lbl') or '').split(' -> ')[0].strip()
    fp = os.path.join(base, fn)
    if fn and os.path.isfile(fp):
        try: return hashlib.sha256(open(fp, 'rb').read()).hexdigest()[:8]
        except Exception: pass
    return '--------'

def _read_updates(base, limit=10, skip_ok_42=True):
    fp = os.path.join(base, 'local_data', 'last_update.json')
    if not os.path.exists(fp): return []
    try:
        data = json.load(open(fp, 'r', encoding='utf-8'))
        if not isinstance(data, list): return []
        out = []
        for u in data:
            if skip_ok_42 and u.get('lbl') == '42_analyzer.py' and u.get('ok'): continue
            out.append(u)
            if len(out) >= limit: break
        return out
    except Exception: return []

def _rotate_logs(log_dir):
    old = sorted(glob.glob(os.path.join(log_dir, '*_console_session_log*.md')), key=os.path.getmtime)
    for fp in old[:-3]:
        try: os.remove(fp)
        except OSError: pass

def _extract_events(raw):
    if _SES_MARK in raw: raw = raw.split(_SES_MARK, 1)[1]
    return "\n".join(ln for ln in raw.splitlines() if re.match(r'^- `\d{2}:\d{2}:\d{2}` \*\*\[', ln))

def _build_top_summary(base):
    top_aud, bot_files = "", ""
    try:
        sp = spec_from_file_location("grd_aud", os.path.join(base, "guard_audit_core.py"))
        mod = module_from_spec(sp); sp.loader.exec_module(mod)
        top_aud, bot_files = mod.build_audit_parts(base)
    except Exception as e:
        top_aud = f"{_TOP_MARK} ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n- **[ERR_AUDIT]** {e}"
    upds = _read_updates(base, 10, skip_ok_42=True)
    u_lines = ["\n### Последние 10 обновлений (last_update.json)\n"]
    if not upds: u_lines.append("- *(нет записей)*")
    else:
        for u in upds:
            st = "OK" if u.get('ok') else "ERR"
            u_lines.append(f"- `[{u.get('ts', '-')}]` **[{st}]** `#1-{_get_crc(base, u)}` | `{u.get('lbl', '-')}` — {u.get('step', '')}")
    return top_aud + "\n" + "\n".join(u_lines), bot_files

def log_event(base_dir, kind, detail, dur_sec=None, is_exit=False):
    base = base_dir or _STATE.get('base') or os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base, '000_Start_log')
    os.makedirs(log_dir, exist_ok=True)
    now = datetime.now()
    fp = os.path.join(log_dir, f"{now.strftime('%Y-%m-%d')}_console_session_log.md")
    dur_s = f" | время: {fmt_ms(dur_sec)}" if dur_sec is not None else ""
    new_ev = f"- `{now.strftime('%H:%M:%S')}` **[{kind}]** {detail}{dur_s}"
    prev_ev = _extract_events(open(fp, 'r', encoding='utf-8').read()) if os.path.exists(fp) else ""
    evs = (prev_ev + "\n" + new_ev).strip() if prev_ev else new_ev
    ses_blk = f"{_SES_MARK} ({now.strftime('%Y-%m-%d')})\n\n{evs}\n"
    if is_exit:
        top_blk, bot_blk = _build_top_summary(base)
        body = f"{top_blk}\n\n{ses_blk}\n{bot_blk}\n"
    else:
        body = ses_blk
    with open(fp + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(body)
    os.replace(fp + '.tmp', fp)
    _rotate_logs(log_dir)
    return fp

def init_session_guard(base_dir):
    _STATE['base'] = base_dir; _STATE['closed'] = False
    is_reload = os.environ.pop('RT_CONSOLE_RELOAD', '') == '1'
    log_event(base_dir, 'RELOAD' if is_reload else 'START', 'Перезапуск консоли после обновления' if is_reload else 'Запуск главной консоли')
    def _on_exit():
        if not _STATE['closed']:
            _STATE['closed'] = True
            log_event(base_dir, 'EXIT', f"Закрытие консоли (последнее: {_STATE['last_task']})", is_exit=True)
    atexit.register(_on_exit)

def mark_exit(base_dir, reason):
    if _STATE['closed']: return
    _STATE['closed'] = True
    base = base_dir or _STATE.get('base')
    print("[GUARD] Формирую итоговый авто-отчёт сессии в 000_Start_log/...", flush=True)
    log_event(base, 'EXIT', f"{reason} (последнее: {_STATE['last_task']})", is_exit=True)

def read_cmd_esc(get_clip_fn, max_len=5, esc_mode='double'):
    while msvcrt.kbhit(): msvcrt.getch()
    print("Введите команду или нажмите Ctrl+V для обновления: ", end='', flush=True)
    buf, last_esc = [], 0.0
    while True:
        ch = msvcrt.getwch()
        if ch == '\x1b':
            if esc_mode == 'single': print("\n[ESC] Возврат в главное меню..."); return '0'
            now = time.perf_counter()
            if now - last_esc <= 1.5:
                print("\n[ESC x2] Выход из консоли...")
                mark_exit(_STATE['base'], 'Выход по двойному Esc из главного меню'); return '0'
            last_esc = now
            print("\n\033[93m[ESC] Нажмите Esc ещё раз для выхода из консоли (или введите команду): \033[0m", end='', flush=True)
            buf.clear(); continue
        if ch == '\x16' or msvcrt.kbhit():
            time.sleep(0.05)
            while msvcrt.kbhit(): msvcrt.getch()
            clip = get_clip_fn() if callable(get_clip_fn) else ''
            if re.search(r'(?m)^#\s*TARGET:', clip):
                print("\n\033[92m[⚡] Обнаружен патч в буфере — запускаю [1] Обновление...\033[0m")
                os.environ['RT_CONSOLE_RELOAD'] = '1'; return '1_auto'
            print("\n\033[93m[INFO] В буфере нет патча (# TARGET:) — вставка отклонена.\033[0m"); return ''
        if ch in ('\r', '\n') or len(buf) >= max_len:
            if ch not in ('\r', '\n'): buf.append(ch); print(ch, end='', flush=True)
            print(); return ''.join(buf).strip()
        if ch == '\x03': mark_exit(_STATE['base'], 'Прерывание по Ctrl+C'); return '0'
        if ch == '\b':
            if buf: buf.pop(); print('\b \b', end='', flush=True)
        elif ch.isprintable(): buf.append(ch); print(ch, end='', flush=True)

def run_guarded_py(base_dir, fn, new_win=False, label=None, args=None):
    fp = os.path.join(base_dir, fn); tname = label or fn
    _STATE['last_task'] = f"{tname} ({fn})"
    if not os.path.exists(fp):
        print(f"\n[ОШИБКА] Файл не найден: {fn}\n"); log_event(base_dir, 'ERR_MISSING', f"Файл не найден: {fn}"); return False
    cmd = [sys.executable, fp] + list(args or [])
    if new_win:
        subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
        log_event(base_dir, 'SPAWN', f"Отдельное окно: {tname} ({fn})"); return True
    t0 = time.perf_counter(); proc = subprocess.Popen(cmd)
    aborted, stop_w = {'flag': False}, threading.Event()
    def _watch_esc():
        last_esc = 0.0
        while not stop_w.is_set() and proc.poll() is None:
            if msvcrt.kbhit() and msvcrt.getwch() == '\x1b':
                now = time.perf_counter()
                if now - last_esc <= 1.5:
                    aborted['flag'] = True
                    try: proc.terminate()
                    except Exception: pass
                    return
                last_esc = now
            time.sleep(0.03)
    threading.Thread(target=_watch_esc, daemon=True).start()
    rc = proc.wait(); stop_w.set(); dt = time.perf_counter() - t0
    if fn == '0_update.py':
        os.environ['RT_CONSOLE_RELOAD'] = '1'
        upds = _read_updates(base_dir, 1, skip_ok_42=False)
        if upds:
            u = upds[0]
            tname = f"#1-{_get_crc(base_dir, u)} | {u.get('lbl', fn)} -> {u.get('step', '')} [{'OK' if u.get('ok') else 'ERR'}]"
            _STATE['last_task'] = tname
    if aborted['flag']:
        print(f"\n\033[93m[ABORT] Задача '{tname}' прервана по 2x Esc за ({fmt_ms(dt)})\033[0m")
        log_event(base_dir, 'ABORT_ESC2', f"Прервано по 2x Esc: {tname}", dur_sec=dt); return False
    if rc != 0:
        print(f"\n\033[91m[ERR] Задача '{tname}' завершилась с кодом {rc} за ({fmt_ms(dt)})\033[0m")
        log_event(base_dir, 'TASK_ERR', f"Ошибка (код {rc}): {tname}", dur_sec=dt); return False
    log_event(base_dir, 'TASK_OK', f"Выполнено: {tname}", dur_sec=dt); return True

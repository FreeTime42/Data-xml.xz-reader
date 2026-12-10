# BUILD: v2.2-replace-exit-snapshot-and-rotate-logs | DATE: 2026-12-10 11:48
# ENCODING: UTF-8 (no BOM)
# CODE: (task_guard_v22_replaces_exit_snapshot_and_rotates_logs_u8) — Replaces previous exit audit snapshot block in session log instead of duplicating it across restarts, tags execv reloads cleanly, and keeps last 3 session logs

import atexit, glob, json, msvcrt, os, re, subprocess, sys, threading, time
from datetime import datetime
from importlib.util import spec_from_file_location, module_from_spec

_STATE = {'base': None, 'last_task': 'idle', 'closed': False}
_SNAP_MARK = "### Последние 10 обновлений (last_update.json)"

def fmt_ms(sec):
    ms = int(round(sec * 1000))
    return f"{sec:.2f}с ({ms}мс)" if sec >= 1.0 else f"{ms}мс"

def _read_updates(base, limit=10):
    fp = os.path.join(base, 'local_data', 'last_update.json')
    if not os.path.exists(fp): return []
    try:
        data = json.load(open(fp, 'r', encoding='utf-8'))
        return data[:limit] if isinstance(data, list) else []
    except Exception: return []

def _rotate_logs(log_dir):
    old = sorted(glob.glob(os.path.join(log_dir, '*_console_session_log*.md')), key=os.path.getmtime)
    for fp in old[:-3]:
        try: os.remove(fp)
        except OSError: pass

def _write_exit_summary(base):
    upds = _read_updates(base, 10)
    lines = [f"\n{_SNAP_MARK}\n"]
    if not upds:
        lines.append("- *(нет записей)*")
    else:
        for u in upds:
            st = "OK" if u.get('ok') else "ERR"
            lines.append(f"- `[{u.get('ts', '-')}]` **[{st}]** `{u.get('lbl', '-')}` — {u.get('step', '')}")
    try:
        sp = spec_from_file_location("grd_aud", os.path.join(base, "guard_audit_core.py"))
        mod = module_from_spec(sp); sp.loader.exec_module(mod)
        lines.append("\n" + mod.run_full_audit(base) + "\n")
    except Exception as e:
        lines.append(f"\n- **[ERR_AUDIT]** Сбой авто-аудита: {e}\n")
    return "\n".join(lines)

def log_event(base_dir, kind, detail, dur_sec=None, extra=''):
    base = base_dir or _STATE.get('base') or os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base, '000_Start_log')
    os.makedirs(log_dir, exist_ok=True)
    now = datetime.now()
    fp = os.path.join(log_dir, f"{now.strftime('%Y-%m-%d')}_console_session_log.md")
    dur_s = f" | время: {fmt_ms(dur_sec)}" if dur_sec is not None else ""
    line = f"- `{now.strftime('%H:%M:%S')}` **[{kind}]** {detail}{dur_s}\n"
    prev = open(fp, 'r', encoding='utf-8').read() if os.path.exists(fp) else f"### Журнал сессии консоли ({now.strftime('%Y-%m-%d')})\n\n"
    if _SNAP_MARK in prev:
        prev = prev.split(_SNAP_MARK, 1)[0].rstrip() + "\n"
    body = prev + line + (extra or '')
    if len(body.encode('utf-8')) > 44000 and not extra:
        try: os.replace(fp, fp[:-3] + f"_{now.strftime('%H%M%S')}.md")
        except OSError: pass
        body = f"### Журнал сессии консоли ({now.strftime('%Y-%m-%d')})\n\n" + line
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
            log_event(base_dir, 'EXIT', f"Закрытие консоли (последнее: {_STATE['last_task']})", extra=_write_exit_summary(base_dir))
    atexit.register(_on_exit)

def mark_exit(base_dir, reason):
    if _STATE['closed']: return
    _STATE['closed'] = True
    base = base_dir or _STATE.get('base')
    print("[GUARD] Формирую итоговый авто-отчёт сессии в 000_Start_log/...", flush=True)
    log_event(base, 'EXIT', f"{reason} (последнее: {_STATE['last_task']})", extra=_write_exit_summary(base))

def read_cmd_esc(get_clip_fn, max_len=5, esc_mode='double'):
    while msvcrt.kbhit(): msvcrt.getch()
    print("Введите команду или нажмите Ctrl+V для обновления: ", end='', flush=True)
    buf, last_esc = [], 0.0
    while True:
        ch = msvcrt.getwch()
        if ch == '\x1b':
            if esc_mode == 'single':
                print("\n[ESC] Возврат в главное меню..."); return '0'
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
        if ch == '\x03':
            mark_exit(_STATE['base'], 'Прерывание по Ctrl+C'); return '0'
        if ch == '\b':
            if buf: buf.pop(); print('\b \b', end='', flush=True)
        elif ch.isprintable(): buf.append(ch); print(ch, end='', flush=True)

def run_guarded_py(base_dir, fn, new_win=False, label=None, args=None):
    fp = os.path.join(base_dir, fn); tname = label or fn
    _STATE['last_task'] = f"{tname} ({fn})"
    if not os.path.exists(fp):
        print(f"\n[ОШИБКА] Файл не найден: {fn}\n")
        log_event(base_dir, 'ERR_MISSING', f"Файл не найден: {fn}"); return False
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
        upds = _read_updates(base_dir, 1)
        if upds:
            u = upds[0]
            tname = f"{u.get('lbl', fn)} -> {u.get('step', '')} [{'OK' if u.get('ok') else 'ERR'}]"
            _STATE['last_task'] = tname
    if aborted['flag']:
        print(f"\n\033[93m[ABORT] Задача '{tname}' прервана по 2x Esc за ({fmt_ms(dt)})\033[0m")
        log_event(base_dir, 'ABORT_ESC2', f"Прервано по 2x Esc: {tname}", dur_sec=dt); return False
    if rc != 0:
        print(f"\n\033[91m[ERR] Задача '{tname}' завершилась с кодом {rc} за ({fmt_ms(dt)})\033[0m")
        log_event(base_dir, 'TASK_ERR', f"Ошибка (код {rc}): {tname}", dur_sec=dt); return False
    log_event(base_dir, 'TASK_OK', f"Выполнено: {tname}", dur_sec=dt); return True

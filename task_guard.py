# BUILD: v1.2-dedup-exit-log-entry | DATE: 2026-12-10 10:55
# ENCODING: UTF-8 (no BOM)
# CODE: (task_guard_v12_dedups_exit_log_entry_u8) — Prevents duplicate EXIT log lines in mark_exit when session was already marked closed by double Esc

import atexit, msvcrt, os, re, subprocess, sys, threading, time
from datetime import datetime

_STATE = {'base': None, 'last_task': 'idle', 'closed': False}

def fmt_ms(sec):
    ms = int(round(sec * 1000))
    return f"{sec:.2f}с ({ms}мс)" if sec >= 1.0 else f"{ms}мс"

def log_event(base_dir, kind, detail, dur_sec=None):
    base = base_dir or _STATE.get('base') or os.path.dirname(os.path.abspath(__file__))
    log_dir = os.path.join(base, '000_Start_log')
    os.makedirs(log_dir, exist_ok=True)
    now = datetime.now()
    fp = os.path.join(log_dir, f"{now.strftime('%Y-%m-%d')}_console_session_log.md")
    if os.path.exists(fp) and os.path.getsize(fp) > 42000:
        old_fp = fp[:-3] + f"_{now.strftime('%H%M%S')}.md"
        try: os.replace(fp, old_fp)
        except OSError: pass
    need_hdr = not os.path.exists(fp)
    dur_s = f" | время: {fmt_ms(dur_sec)}" if dur_sec is not None else ""
    line = f"- `{now.strftime('%H:%M:%S')}` **[{kind}]** {detail}{dur_s}\n"
    with open(fp, 'a', encoding='utf-8', newline='\n') as f:
        if need_hdr:
            f.write(f"### Журнал сессии консоли ({now.strftime('%Y-%m-%d')})\n\n")
        f.write(line)
    return fp

def init_session_guard(base_dir):
    _STATE['base'] = base_dir
    _STATE['closed'] = False
    log_event(base_dir, 'START', 'Запуск главной консоли')
    def _on_exit():
        if not _STATE['closed']:
            _STATE['closed'] = True
            log_event(base_dir, 'EXIT', f"Закрытие консоли (последнее состояние: {_STATE['last_task']})")
    atexit.register(_on_exit)

def mark_exit(base_dir, reason):
    if _STATE['closed']:
        return
    _STATE['closed'] = True
    log_event(base_dir, 'EXIT', f"{reason} (последняя задача: {_STATE['last_task']})")

def read_cmd_esc(get_clip_fn, max_len=5, esc_mode='double'):
    while msvcrt.kbhit(): msvcrt.getch()
    print("Введите команду или нажмите Ctrl+V для обновления: ", end='', flush=True)
    buf, last_esc = [], 0.0
    while True:
        ch = msvcrt.getwch()
        if ch == '\x1b':
            if esc_mode == 'single':
                print("\n[ESC] Возврат в главное меню...")
                return '0'
            now = time.perf_counter()
            if now - last_esc <= 1.5:
                print("\n[ESC x2] Выход из консоли...")
                mark_exit(_STATE['base'], 'Выход по двойному Esc из главного меню')
                return '0'
            last_esc = now
            print("\n\033[93m[ESC] Нажмите Esc ещё раз для выхода из консоли (или введите команду): \033[0m", end='', flush=True)
            buf.clear()
            continue
        if ch == '\x16' or msvcrt.kbhit():
            time.sleep(0.05)
            while msvcrt.kbhit(): msvcrt.getch()
            clip = get_clip_fn() if callable(get_clip_fn) else ''
            if re.search(r'(?m)^#\s*TARGET:', clip):
                print("\n\033[92m[⚡] Обнаружен патч в буфере — запускаю [1] Обновление...\033[0m")
                return '1_auto'
            print("\n\033[93m[INFO] В буфере нет патча (# TARGET:) — вставка отклонена.\033[0m")
            return ''
        if ch in ('\r', '\n') or len(buf) >= max_len:
            if ch not in ('\r', '\n'):
                buf.append(ch); print(ch, end='', flush=True)
            print(); return ''.join(buf).strip()
        if ch == '\x03':
            mark_exit(_STATE['base'], 'Прерывание по Ctrl+C')
            return '0'
        if ch == '\b':
            if buf: buf.pop(); print('\b \b', end='', flush=True)
        elif ch.isprintable():
            buf.append(ch); print(ch, end='', flush=True)

def run_guarded_py(base_dir, fn, new_win=False, label=None, args=None):
    fp = os.path.join(base_dir, fn)
    tname = label or fn
    _STATE['last_task'] = f"{tname} ({fn})"
    if not os.path.exists(fp):
        print(f"\n[ОШИБКА] Файл не найден: {fn}\n")
        log_event(base_dir, 'ERR_MISSING', f"Файл не найден: {fn}")
        return False
    cmd = [sys.executable, fp] + list(args or [])
    if new_win:
        subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_CONSOLE)
        log_event(base_dir, 'SPAWN', f"Запущено в отдельном окне: {tname} ({fn})")
        return True
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd)
    aborted = {'flag': False}
    stop_w = threading.Event()
    def _watch_esc():
        last_esc = 0.0
        while not stop_w.is_set() and proc.poll() is None:
            if msvcrt.kbhit():
                ch = msvcrt.getwch()
                if ch == '\x1b':
                    now = time.perf_counter()
                    if now - last_esc <= 1.5:
                        aborted['flag'] = True
                        try: proc.terminate()
                        except Exception: pass
                        return
                    last_esc = now
            time.sleep(0.03)
    wt = threading.Thread(target=_watch_esc, daemon=True)
    wt.start()
    rc = proc.wait()
    stop_w.set()
    dt = time.perf_counter() - t0
    if aborted['flag']:
        msg = f"Задача '{tname}' ({fn}) прервана по 2x Esc"
        print(f"\n\033[93m[ABORT] {msg} за ({fmt_ms(dt)})\033[0m")
        log_event(base_dir, 'ABORT_ESC2', msg, dur_sec=dt)
        return False
    if rc != 0:
        msg = f"Задача '{tname}' ({fn}) завершилась с кодом {rc}"
        print(f"\n\033[91m[ERR] {msg} за ({fmt_ms(dt)})\033[0m")
        log_event(base_dir, 'TASK_ERR', msg, dur_sec=dt)
        return False
    log_event(base_dir, 'TASK_OK', f"Выполнена задача '{tname}' ({fn})", dur_sec=dt)
    return True

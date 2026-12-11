# BUILD: v1.0-flush-console-input-on-paste | DATE: 2026-12-11 12:31
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_console_input_guard_v10_u8) — Drains multi-char paste bursts and calls Win32 FlushConsoleInputBuffer so pasted digits like '9' never trigger submenu [9]

import ctypes, msvcrt, os, re, time

def flush_win_input():
    try:
        k32 = ctypes.windll.kernel32
        h = k32.GetStdHandle(-10)
        if h and h != -1:
            k32.FlushConsoleInputBuffer(h)
    except Exception:
        pass
    while msvcrt.kbhit():
        try:
            msvcrt.getwch()
        except Exception:
            break

def drain_paste_burst():
    idle = 0
    while idle < 4:
        if msvcrt.kbhit():
            while msvcrt.kbhit():
                msvcrt.getwch()
            idle = 0
        else:
            time.sleep(0.02)
            idle += 1
    flush_win_input()

def read_cmd_safe(get_clip_fn, mark_exit_fn, base_dir, max_len=5, esc_mode='double'):
    flush_win_input()
    print("Введите команду или нажмите Ctrl+V для обновления: ", end='', flush=True)
    buf, last_esc = [], 0.0
    while True:
        ch = msvcrt.getwch()
        if ch in ('\x00', '\xe0'):
            if msvcrt.kbhit():
                msvcrt.getwch()
            continue
        if ch == '\x1b':
            if esc_mode == 'single':
                print("\n[ESC] Возврат в главное меню...")
                return '0'
            now = time.perf_counter()
            if now - last_esc <= 1.5:
                print("\n[ESC x2] Выход из консоли...")
                mark_exit_fn(base_dir, 'Выход по двойному Esc из главного меню')
                return '0'
            last_esc = now
            print("\n\033[93m[ESC] Нажмите Esc ещё раз для выхода из консоли (или введите команду): \033[0m", end='', flush=True)
            buf.clear()
            continue
        if ch == '\x16' or msvcrt.kbhit():
            drain_paste_burst()
            buf.clear()
            clip = get_clip_fn() if callable(get_clip_fn) else ''
            if re.search(r'(?m)^#\s*TARGET:', clip):
                print("\n\033[92m[⚡] Обнаружен патч в буфере — запускаю [1] Обновление...\033[0m")
                os.environ['RT_CONSOLE_RELOAD'] = '1'
                return '1_auto'
            print("\n\033[93m[INFO] В буфере нет патча (# TARGET:) — вставка отклонена.\033[0m")
            return ''
        if ch in ('\r', '\n') or len(buf) >= max_len:
            if ch not in ('\r', '\n'):
                buf.append(ch)
                print(ch, end='', flush=True)
            print()
            return ''.join(buf).strip()
        if ch == '\x03':
            mark_exit_fn(base_dir, 'Прерывание по Ctrl+C')
            return '0'
        if ch == '\b':
            if buf:
                buf.pop()
                print('\b \b', end='', flush=True)
        elif ch.isprintable():
            buf.append(ch)
            print(ch, end='', flush=True)

# BUILD: v1.8-console-hwnd-clipboard-fix | DATE: 2026-12-06 23:20
# ENCODING: UTF-8 (no BOM)
# CODE: (upd_io_0_v18_binds_clipboard_to_console_hwnd_u8) — Passes GetConsoleWindow() to Win32 OpenClipboard and flushes getwch buffer cleanly on paste
import ctypes, datetime, json, msvcrt, os, subprocess, time

BASE = os.path.dirname(os.path.abspath(__file__))
ST_FILE = os.path.join(BASE, 'local_data', 'last_update.json')
LOG_FILE = os.path.join(BASE, 'local_data', 'update_history.log')
NEXT_CMD_F = os.path.join(BASE, 'local_data', '_next_cmd.txt')

def save_st(ok, lbl, crc="", step="", nxt="", err="", full_err=""):
    os.makedirs(os.path.dirname(ST_FILE), exist_ok=True)
    ts = datetime.datetime.now().strftime('%d.%m %H:%M:%S')
    rec = {'ok': ok, 'lbl': lbl, 'crc': crc, 'step': step, 'next': nxt, 'err': err, 'ts': ts}
    hist = []
    if os.path.exists(ST_FILE) and os.path.getsize(ST_FILE) > 0:
        try:
            d = json.load(open(ST_FILE, encoding='utf-8'))
            hist = d if isinstance(d, list) else ([d] if isinstance(d, dict) else [])
        except Exception as e:
            print(f"[DEBUG] save_st reset: {e}")
    hist.insert(0, rec)
    tmp = ST_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(hist[:30], f, ensure_ascii=False, indent=2)
    os.replace(tmp, ST_FILE)
    try:
        st_s = "OK" if ok else f"ERR ({err})"
        with open(LOG_FILE, 'a', encoding='utf-8') as lf:
            lf.write(f"[{ts}] {st_s} | {lbl} | CRC:{crc} | STEP:{step} | NEXT:{nxt}\n")
    except Exception as e:
        print(f"[ERR] save_st log: {e}")

def get_clip():
    cmd = "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8; Get-Clipboard -Raw"
    p = subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True)
    return p.stdout.decode('utf-8', errors='replace')

def to_clip(txt):
    s = str(txt)
    try:
        u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
        k32.GetConsoleWindow.restype = ctypes.c_void_p
        hwnd = k32.GetConsoleWindow() or 0
        k32.GlobalAlloc.argtypes, k32.GlobalAlloc.restype = [ctypes.c_uint, ctypes.c_size_t], ctypes.c_void_p
        k32.GlobalLock.argtypes, k32.GlobalLock.restype = [ctypes.c_void_p], ctypes.c_void_p
        k32.GlobalUnlock.argtypes = [ctypes.c_void_p]
        u32.OpenClipboard.argtypes, u32.SetClipboardData.argtypes = [ctypes.c_void_p], [ctypes.c_uint, ctypes.c_void_p]
        raw_b = s.encode('utf-16le') + b'\x00\x00'
        h = k32.GlobalAlloc(0x0002, len(raw_b))
        p = k32.GlobalLock(h); ctypes.memmove(p, raw_b, len(raw_b)); k32.GlobalUnlock(h)
        for _ in range(12):
            if u32.OpenClipboard(hwnd):
                u32.EmptyClipboard(); u32.SetClipboardData(13, h); u32.CloseClipboard(); return
            time.sleep(0.03)
    except Exception as e:
        print(f"[DEBUG] to_clip win32: {e}")
    try:
        subprocess.run(['powershell', '-NoProfile', '-Command', '$input | Set-Clipboard'], input=s.encode('utf-8'), check=True)
    except Exception as e:
        print(f"[DEBUG] to_clip ps: {e}")

def wait_any_exit(prompt, action_line=""):
    while msvcrt.kbhit(): msvcrt.getwch()
    print(prompt, flush=True)
    if action_line: print("\n" + action_line, flush=True)
    ch = msvcrt.getwch()
    if ch == '\x16':
        time.sleep(0.05)
        while msvcrt.kbhit(): msvcrt.getwch()
    elif ch in ('2', '3', '4', '5', '6', '7', '8', '9'):
        os.makedirs(os.path.dirname(NEXT_CMD_F), exist_ok=True)
        with open(NEXT_CMD_F, 'w', encoding='utf-8') as f: f.write(ch)

# BUILD: v1.0-updater-io-and-history | DATE: 2026-12-05 19:10 | ENCODING: UTF-8 (no BOM)
# CODE: (upd_io_0_v10_handles_clipboard_console_keys_and_json_history_u8) — Helper module for 0_update.py handling clipboard, keypress wait, and last_update.json logging
import datetime, json, msvcrt, os, subprocess, time, tkinter as tk

BASE = os.path.dirname(os.path.abspath(__file__))
ST_FILE = os.path.join(BASE, 'local_data', 'last_update.json')

def save_st(ok, lbl, crc="", step="", nxt="", err=""):
    try:
        os.makedirs(os.path.dirname(ST_FILE), exist_ok=True)
        h = json.load(open(ST_FILE, encoding='utf-8')) if os.path.exists(ST_FILE) else []
        if not isinstance(h, list): h = [h]
        e = {'ok': ok, 'lbl': lbl, 'crc': crc, 'step': step, 'next': nxt, 'err': err, 'ts': datetime.datetime.now().strftime('%d.%m %H:%M')}
        with open(ST_FILE, 'w', encoding='utf-8') as f: json.dump(([e] + h)[:3], f, ensure_ascii=False)
    except Exception: pass

def to_clip(txt):
    try: subprocess.run(['clip'], input=txt.encode('utf-16le'), check=True)
    except Exception: pass

def get_clip():
    r = tk.Tk(); r.withdraw()
    try: return r.clipboard_get()
    except Exception: return ""
    finally: r.destroy()

def wait_any_exit(msg):
    while msvcrt.kbhit(): msvcrt.getwch()
    print(msg, flush=True)
    while True:
        if msvcrt.getwch() in (' ', '\r', '\n', '\x16'):
            if msvcrt.kbhit():
                time.sleep(0.05)
                while msvcrt.kbhit(): msvcrt.getwch()
            return

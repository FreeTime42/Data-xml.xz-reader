# BUILD: v1.1-persistent-task-and-error-log | DATE: 2026-12-05 21:35 | ENCODING: UTF-8 (no BOM)
# CODE: (upd_io_0_v11_appends_full_task_and_error_history_to_log_file_u8) — Logs every update step, target files, CRC, and full error details into local_data/update_history.log alongside the 3-item menu state
import datetime, json, msvcrt, os, subprocess, time, tkinter as tk

BASE = os.path.dirname(os.path.abspath(__file__))
ST_FILE = os.path.join(BASE, 'local_data', 'last_update.json')
LOG_FILE = os.path.join(BASE, 'local_data', 'update_history.log')

def save_st(ok, lbl, crc="", step="", nxt="", err="", err_full=""):
    try:
        os.makedirs(os.path.dirname(ST_FILE), exist_ok=True)
        now_full = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        now_short = now_full[8:10] + '.' + now_full[5:7] + ' ' + now_full[11:16]
        h = json.load(open(ST_FILE, encoding='utf-8')) if os.path.exists(ST_FILE) else []
        if not isinstance(h, list): h = [h]
        e = {'ok': ok, 'lbl': lbl, 'crc': crc, 'step': step, 'next': nxt, 'err': err, 'ts': now_short}
        with open(ST_FILE, 'w', encoding='utf-8') as f: json.dump(([e] + h)[:3], f, ensure_ascii=False)
        st_tag = "OK" if ok else "ОШИБКА"
        line = f"[{now_full}] [{st_tag}] ЗАДАЧА: {step or 'без описания'} | ФАЙЛЫ: {lbl or '—'} | CRC: {crc or '—'}"
        if nxt: line += f" | ДАЛЕЕ: {nxt}"
        if err_full: line += f"\n    ДЕТАЛИ ОШИБКИ: {err_full.replace(chr(10), ' | ')}"
        with open(LOG_FILE, 'a', encoding='utf-8') as lf: lf.write(line + "\n")
    except Exception as e: print(f"[ERR] save_st: {e}")

def to_clip(txt):
    try: subprocess.run(['clip'], input=txt.encode('utf-16le'), check=True)
    except Exception as e: print(f"[DEBUG] to_clip: {e}")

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

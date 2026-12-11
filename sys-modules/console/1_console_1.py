# BUILD: v1.1-move-console-helpers-to-sys-modules | DATE: 2026-12-11 09:45
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_console_1_1_v11_helpers_u8) — Places console helpers module inside sys-modules/console/ with project root BASE resolution

import ctypes, datetime, glob, json, os, re, subprocess, time
from importlib.util import spec_from_file_location, module_from_spec
from urllib.request import Request, urlopen

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
STATE_F = os.path.join(DATA_DIR, '_viewer.json')

PAL = {
    'G': '\033[92m',
    'R': '\033[91m',
    'O': '\033[38;5;214m',
    'Y': '\033[93m',
    'C': '\033[96m',
    'M': '\033[95m',
    'X': '\033[0m',
}
clr = lambda s, k='': f"{PAL[k]}{s}{PAL['X']}" if k in PAL else str(s)
_MOD_CACHE = {}

def load_mod(tag, rel_path):
    if tag not in _MOD_CACHE:
        sp = spec_from_file_location(tag, os.path.join(BASE, rel_path))
        m = module_from_spec(sp)
        sp.loader.exec_module(m)
        _MOD_CACHE[tag] = m
    return _MOD_CACHE[tag]

_CONSOLE_TITLE = "АНАЛИЗАТОР РАЗДАЧ - ГЛАВНАЯ КОНСОЛЬ"
_MUTEX_HANDLE = None

def ensure_single_console():
    global _MUTEX_HANDLE
    try:
        k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
        k32.SetConsoleTitleW(_CONSOLE_TITLE)
        h = k32.CreateMutexW(None, False, "Local\\RT_Analyzer_Console_Single_Instance")
        if k32.GetLastError() == 183:
            hwnd = u32.FindWindowW(None, _CONSOLE_TITLE)
            if hwnd:
                u32.ShowWindow(hwnd, 9)
                u32.SetForegroundWindow(hwnd)
            os._exit(0)
        _MUTEX_HANDLE = h
    except Exception:
        pass

def fdate(p):
    return datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%d.%m.%Y %H:%M')

def cut80(s, lim=78):
    s = " ".join(str(s or '').split())
    return s if len(s) <= lim else s[:lim - 1].rstrip() + "…"

def age_col(fp):
    return 'O' if (time.time() - os.path.getmtime(fp)) > 30 * 86400 else 'G'

def get_upd_hist():
    fp = os.path.join(BASE, 'local_data', 'last_update.json')
    if not os.path.exists(fp):
        return []
    try:
        d = json.load(open(fp, encoding='utf-8'))
        lst = d if isinstance(d, list) else ([d] if isinstance(d, dict) else [])
        return [x for x in lst if not str(x.get('err', '')).startswith('=== ')]
    except Exception as e:
        print(f"[DEBUG] get_upd_hist: {e}")
        return []

def fmt_upd_and_task(hist):
    rows = []
    for i, e in enumerate(reversed((hist or [])[:3])):
        pref = "  Последние обн.    : " if i == 0 else "                    : "
        ts, w = str(e.get('ts', '')), 31
        tag = ("[OK] " + str(e.get('lbl', ''))) if e.get('ok') else ("[ОШИБКА] " + str(e.get('err') or e.get('lbl', '')))
        rows.append(f"{pref}{clr(f'{cut80(tag, w):<{w}}', 'G' if e.get('ok') else 'R')} | {ts}")
    if not rows:
        rows.append("  Последние обн.    : нет")
    cur = hist[0] if hist else {}
    nx_raw = str(cur.get('next', ''))
    if cur and not cur.get('ok'):
        mode = clr("ОШИБКА В КОДЕ — ждём исправляющий кусок", 'R')
    elif nx_raw.startswith('[В ЧАТ]'):
        mode = clr("ДЕБАГ 42 — вставьте результат из буфера в чат (Ctrl+V)", 'M')
    elif nx_raw.startswith('[ЗАПУСТИТЬ]'):
        mode = clr("ПЕРЕЗАПУСТИТЕ СЕРВЕР [2] — чтобы применить правки в браузере", 'G')
    else:
        mode = clr("ГОТОВО — система в актуальном состоянии", 'G')
    rows.extend(["-" * 78, f"  Статус сейчас     : {mode}"])
    goals = []
    for e in (hist or []):
        st = re.sub(r'^(?:\[КУСОК[^\]]*\]|\(\d+/\d+\))\s*', '', " ".join(str(e.get('step', '')).split()))
        if st and st not in goals:
            goals.append(st)
        if len(goals) >= 5:
            break
    if goals:
        rows.append(f"  {clr('Текущие цели (5)  :', 'C')}")
        for idx, g in enumerate(reversed(goals), 1):
            rows.append(f"    {clr(cut80(f'{idx}. {g}', 73), 'C')}")
    rows.append(f"  {clr('Что делать дальше : ' + cut80(nx_raw or 'Нажмите 2 для перезапуска сервера', 56), 'Y')}")
    return "\n".join(rows)

def db_status_line():
    xd = os.path.join(BASE, 'local_data', 'xml')
    for rx in glob.glob(os.path.join(glob.escape(BASE), '*.xml.xz')):
        try:
            os.makedirs(xd, exist_ok=True)
            dst = os.path.join(xd, os.path.basename(rx))
            if not os.path.exists(dst):
                os.replace(rx, dst)
        except OSError:
            pass
    xzs = glob.glob(os.path.join(glob.escape(xd), '*.xml.xz'))
    dbs = glob.glob(os.path.join(glob.escape(xd), '*.db'))
    jp = os.path.join(DATA_DIR, 'database.json')
    sp = os.path.join(DATA_DIR, 'steam_clean.txt.xz')
    ax = max(xzs, key=os.path.getmtime) if xzs else ''
    ad = max(dbs, key=os.path.getmtime) if dbs else ''
    s_xz = f"{clr(f'{os.path.basename(ax):<31}', 'G')} | {fdate(ax)}" if ax else f"{clr('*.xml.xz (нет)'.ljust(31), 'R')} | -"
    s_db = f"{clr(f'{os.path.basename(ad):<31}', 'G')} | {fdate(ad)}" if ad else f"{clr('*.db (нет)'.ljust(31), 'R')} | -"
    if os.path.exists(jp):
        try:
            d = json.load(open(jp, encoding='utf-8'))
            lbl_js = f"database.json ({len(d.get('items', []))} зап.)"
            dt_js = d.get('updated_at', fdate(jp))
        except Exception:
            lbl_js, dt_js = "database.json", fdate(jp)
        s_js = f"{clr(f'{lbl_js:<31}', age_col(jp))} | {dt_js}"
    else:
        s_js = f"{clr('database.json (нет)'.ljust(31), 'R')} | -"
    if os.path.exists(sp):
        lbl_st = f"steam_clean.txt.xz ({os.path.getsize(sp) / 1048576:.1f} МБ)"
        s_st = f"{clr(f'{lbl_st:<31}', age_col(sp))} | {fdate(sp)}"
    else:
        s_st = f"{clr('steam_clean.txt.xz (нет)'.ljust(31), 'R')} | -"
    return (
        f"  Архив (.xml.xz)   : {s_xz}\n"
        f"  База SQLite (.db) : {s_db}\n"
        f"  Сборка [4] (JSON) : {s_js}\n"
        f"  Архив Steam (.xz) : {s_st}\n" + "-" * 78
    )

def stop_server():
    pid, url = 0, ''
    if os.path.exists(STATE_F):
        try:
            st = json.load(open(STATE_F, encoding='utf-8'))
            pid, url = int(st.get('pid') or 0), str(st.get('url') or '').rstrip('/')
        except Exception as e:
            print(f"[DEBUG] stop_server read: {e}")
    if url:
        try:
            urlopen(Request(url + '/api/shutdown', data=b'{}', method='POST'), timeout=1.0).read()
            for _ in range(15):
                if not os.path.exists(STATE_F):
                    return
                time.sleep(0.08)
        except Exception as e:
            print(f"[DEBUG] stop_server http: {e}")
    if pid > 0:
        try:
            subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True)
        except Exception as e:
            print(f"[DEBUG] stop_server kill: {e}")
    try:
        os.remove(STATE_F)
    except OSError:
        pass

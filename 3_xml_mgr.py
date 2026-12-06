# BUILD: v1.8-retry-safe-write-stat-winerror5 | DATE: 2026-12-06 11:41
# ENCODING: UTF-8 (no BOM)
# CODE: (xml_3xmlmgr_v18_adds_retry_safe_write_stat_against_winerror5_u8) — Adds PermissionError retry loop to write_stat so concurrent browser polling never raises WinError 5
import ctypes, glob, json, os, re, shutil, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
XML_DIR = os.path.join(BASE, 'local_data', 'xml')
ARC_DIR = os.path.join(XML_DIR, 'archives')
STAT_F = os.path.join(XML_DIR, '_status.json')
ESC_BASE, ESC_XML = glob.escape(BASE), glob.escape(XML_DIR)
os.makedirs(XML_DIR, exist_ok=True)

def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'

def pid_alive(pid):
    if not pid or int(pid) <= 0: return False
    try:
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
        if not h: return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h)
        return code.value == 259
    except Exception: return False

def clean_tmp():
    for f in glob.glob(os.path.join(ESC_XML, '*.tmp*')):
        try: os.remove(f)
        except Exception: pass

def auto_hide_xml():
    os.makedirs(XML_DIR, exist_ok=True)
    for src in glob.glob(os.path.join(ESC_BASE, '*.xml.xz')):
        dst = os.path.join(XML_DIR, os.path.basename(src))
        try:
            if os.path.exists(dst): os.remove(dst)
            shutil.move(src, dst)
        except Exception as e: print(f"[ERR] auto_hide_xml: {e}")

def get_paths():
    auto_hide_xml()
    xzs = glob.glob(os.path.join(ESC_XML, '*.xml.xz'))
    arc = max(xzs, key=os.path.getmtime) if xzs else ''
    db = os.path.join(XML_DIR, f"{os.path.splitext(os.path.splitext(os.path.basename(arc))[0])[0]}.db") if arc else ''
    if not db:
        dbs = glob.glob(os.path.join(ESC_XML, '*.db'))
        db = max(dbs, key=os.path.getmtime) if dbs else ''
    return arc, db

def read_stat():
    try:
        if not os.path.exists(STAT_F): return {}
        with open(STAT_F, 'r', encoding='utf-8') as f: return json.load(f)
    except Exception: return {}

def write_stat(busy, pct, msg, pid=0, err=False):
    os.makedirs(XML_DIR, exist_ok=True)
    tmp = f"{STAT_F}.{os.getpid()}.tmp"
    payload = json.dumps({'busy': busy, 'pct': pct, 'msg': msg, 'pid': pid, 'err': err}, ensure_ascii=False)
    for _ in range(12):
        try:
            with open(tmp, 'w', encoding='utf-8') as f: f.write(payload)
            os.replace(tmp, STAT_F)
            return
        except PermissionError:
            time.sleep(0.03)
    try:
        with open(STAT_F, 'w', encoding='utf-8') as f: f.write(payload)
    except Exception as e: print(f"[ERR] write_stat: {e}")
    try:
        if os.path.exists(tmp): os.remove(tmp)
    except Exception as e: print(f"[ERR] write_stat: {e}")

def get_status():
    arc, db = get_paths(); st = read_stat()
    if st.get('busy') and not pid_alive(st.get('pid', 0)):
        clean_tmp()
        msg = 'Прерванный процесс очищен — можно запускать заново'
        write_stat(False, 0, msg, 0, True)
        st = {'busy': False, 'pct': 0, 'msg': msg, 'pid': 0, 'err': True}
    ac = sum(len(fs) for _, _, fs in os.walk(ARC_DIR)) if os.path.isdir(ARC_DIR) else 0
    return {
        'busy': st.get('busy', False), 'pct': st.get('pct', 0), 'msg': st.get('msg', 'Готов к работе'),
        'err': st.get('err', False),
        'arc': os.path.basename(arc) if arc else 'Не найден (положите *.xml.xz в local_data/xml/)',
        'has_arc': bool(arc), 'db': os.path.basename(db) if (db and os.path.exists(db)) else '',
        'has_db': bool(db and os.path.exists(db)), 'ac': ac
    }

def slice_state(pl, sub_total=0):
    if not pl: return ''
    cp = [cfn(p) for p in pl]; pd = os.path.join(ARC_DIR, *cp)
    pf = os.path.join(ARC_DIR, *cp[:-1], f"{cp[-1]}.xml.xz") if len(cp) > 1 else os.path.join(ARC_DIR, cp[0], f"{cp[0]}.xml.xz")
    if os.path.exists(pf): return 'full'
    if os.path.isdir(pd):
        cnt = sum(len(fs) for _, _, fs in os.walk(pd))
        if cnt > 0: return 'full' if (sub_total > 0 and cnt >= sub_total) else 'part'
    return ''

def reset_xml_data():
    pid = read_stat().get('pid', 0)
    if pid_alive(pid):
        subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True)
        for _ in range(10):
            if not pid_alive(pid): break
            time.sleep(0.05)
    clean_tmp()
    for db in glob.glob(os.path.join(ESC_XML, '*.db*')):
        try: os.remove(db)
        except Exception as e: print(f"[ERR] reset_xml_data: {e}")
    if os.path.exists(ARC_DIR): shutil.rmtree(ARC_DIR, ignore_errors=True)
    write_stat(False, 0, 'Остановлено и сброшено: .db и archives/ очищены', 0, False)
    return True

def start_build(mode, targets):
    if get_status().get('busy'): return False
    arc, db = get_paths()
    if not arc: return False
    clean_tmp()
    cfg_f = os.path.join(XML_DIR, '_cfg.json')
    with open(cfg_f, 'w', encoding='utf-8') as f:
        json.dump({'arc': arc, 'db': db, 'arc_dir': ARC_DIR, 'stat_f': STAT_F, 'mode': mode, 'targets': targets}, f)
    write_stat(True, 0, 'Запуск распаковки...', 0, False)
    p = subprocess.Popen([sys.executable, os.path.join(BASE, '3_xml_work.py'), cfg_f])
    write_stat(True, 0, 'Запуск распаковки...', p.pid, False)
    return True

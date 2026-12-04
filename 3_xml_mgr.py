# -*- coding: utf-8 -*-
# TARGET: 3_xml_mgr.py
# BUILD: v1.5-local-data-xml-dir | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (xml_3xmlmgr_v15_stores_xml_and_archives_in_local_data_u8) — Points XML_DIR and ARC_DIR to ignored local_data/xml folder
import ctypes, glob, json, os, re, shutil, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
XML_DIR = os.path.join(BASE, 'local_data', 'xml')
ARC_DIR = os.path.join(XML_DIR, 'archives')
STAT_F = os.path.join(XML_DIR, '_status.json')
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
    for f in glob.glob(os.path.join(XML_DIR, '*.tmp*')):
        try: os.remove(f)
        except Exception: pass

def auto_hide_xml():
    os.makedirs(XML_DIR, exist_ok=True)
    for src in glob.glob(os.path.join(BASE, '*.xml.xz')):
        dst = os.path.join(XML_DIR, os.path.basename(src))
        try:
            if os.path.exists(dst): os.remove(dst)
            shutil.move(src, dst)
        except Exception: pass

def get_paths():
    auto_hide_xml()
    xzs = glob.glob(os.path.join(XML_DIR, '*.xml.xz'))
    arc = max(xzs, key=os.path.getmtime) if xzs else ''
    db = os.path.join(XML_DIR, f"{os.path.splitext(os.path.splitext(os.path.basename(arc))[0])[0]}.db") if arc else ''
    if not db:
        dbs = glob.glob(os.path.join(XML_DIR, '*.db'))
        db = max(dbs, key=os.path.getmtime) if dbs else ''
    return arc, db

def read_stat():
    try: return json.load(open(STAT_F, 'r', encoding='utf-8')) if os.path.exists(STAT_F) else {}
    except Exception: return {}

def write_stat(busy, pct, msg, pid=0):
    os.makedirs(XML_DIR, exist_ok=True)
    open(STAT_F, 'w', encoding='utf-8').write(json.dumps({'busy': busy, 'pct': pct, 'msg': msg, 'pid': pid}, ensure_ascii=False))

def get_status():
    arc, db = get_paths(); st = read_stat()
    if st.get('busy') and not pid_alive(st.get('pid', 0)):
        clean_tmp()
        write_stat(False, 0, 'Прерванный процесс очищен — можно запускать заново', 0)
        st = {'busy': False, 'pct': 0, 'msg': 'Прерванный процесс очищен — можно запускать заново', 'pid': 0}
    ac = sum(len(fs) for _, _, fs in os.walk(ARC_DIR)) if os.path.isdir(ARC_DIR) else 0
    return {
        'busy': st.get('busy', False), 'pct': st.get('pct', 0), 'msg': st.get('msg', 'Готов к работе'),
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
    if pid_alive(pid): subprocess.run(['taskkill', '/F', '/PID', str(pid)], capture_output=True)
    clean_tmp()
    for db in glob.glob(os.path.join(XML_DIR, '*.db*')):
        try: os.remove(db)
        except Exception: pass
    if os.path.exists(ARC_DIR): shutil.rmtree(ARC_DIR, ignore_errors=True)
    write_stat(False, 0, 'Остановлено и сброшено: .db и archives/ очищены', 0)
    return True

def start_build(mode, targets):
    if get_status().get('busy'): return False
    arc, db = get_paths()
    if not arc: return False
    clean_tmp()
    cfg_f = os.path.join(XML_DIR, '_cfg.json')
    open(cfg_f, 'w', encoding='utf-8').write(json.dumps({'arc': arc, 'db': db, 'arc_dir': ARC_DIR, 'stat_f': STAT_F, 'mode': mode, 'targets': targets}))
    p = subprocess.Popen([sys.executable, os.path.join(BASE, '3_xml_work.py'), cfg_f])
    write_stat(True, 0, 'Запуск...', p.pid)
    return True

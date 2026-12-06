# BUILD: v1.6-fast-bulk-info-500k-no-hang | DATE: 2026-12-06 11:50
# ENCODING: UTF-8 (no BOM)
# CODE: (xml_3xmlwork_v16_optimizes_bulk_info_500k_preset0_buffered_u8) — Uses preset=0, 256KB per-file write buffers, and periodic gc.collect so extracting 500k+ records never hangs or spikes RAM
import gc, json, lzma, os, re, shutil, sqlite3, subprocess, sys, time
import xml.etree.ElementTree as ET
from collections import OrderedDict

with open(sys.argv[1], 'r', encoding='utf-8') as f: cfg = json.load(f)
arc, db_final, arc_dir, stat_f = cfg['arc'], cfg['db'], cfg['arc_dir'], cfg['stat_f']
mode, targets = cfg.get('mode', 'db'), cfg.get('targets', [])
MY_PID = os.getpid()

try:
    if os.path.exists(stat_f):
        old_pid = int(json.load(open(stat_f, 'r', encoding='utf-8')).get('pid', 0))
        if old_pid > 0 and old_pid != MY_PID:
            subprocess.run(['taskkill', '/F', '/PID', str(old_pid)], capture_output=True)
except Exception: pass

def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'
def ws(b, p, m, err=False):
    payload = json.dumps({'busy': b, 'pct': p, 'msg': m, 'pid': MY_PID if b else 0, 'err': err}, ensure_ascii=False)
    for _ in range(10):
        try:
            with open(stat_f, 'w', encoding='utf-8') as f: f.write(payload)
            return
        except PermissionError:
            time.sleep(0.02)

szt = os.path.getsize(arc); t0 = lt = time.time(); cnt = sav = 0
do_db = (mode == 'db') or not os.path.exists(db_final)
do_arc = mode in ('arc', 'info')
db_tmp = db_final + '.tmp'

if do_arc:
    if not targets:
        shutil.rmtree(arc_dir, ignore_errors=True)
    else:
        for tp in targets:
            cp = [cfn(p) for p in tp]; dp = os.path.join(arc_dir, *cp)
            fp = os.path.join(arc_dir, *cp[:-1], f"{cp[-1]}.xml.xz") if len(cp) > 1 else os.path.join(arc_dir, cp[0], f"{cp[0]}.xml.xz")
            if os.path.exists(dp): shutil.rmtree(dp, ignore_errors=True)
            if os.path.exists(fp): os.remove(fp)
    os.makedirs(arc_dir, exist_ok=True)

conn = cur = None
if do_db:
    if os.path.exists(db_tmp): os.remove(db_tmp)
    conn = sqlite3.connect(db_tmp); cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=OFF"); cur.execute("PRAGMA synchronous=OFF")
    cur.execute("CREATE TABLE torrents (id INTEGER PRIMARY KEY,title TEXT,title_lower TEXT,main_cat TEXT,forum TEXT,size INTEGER,hash TEXT)")

ws(True, 0, 'Чтение архива...')
pool, bufs, bat = OrderedDict(), {}, []

def write_arc(out_p, raw_bytes):
    b = bufs.get(out_p)
    if b is None:
        b = bytearray(); bufs[out_p] = b
    b.extend(raw_bytes)
    if len(b) >= 262144:
        flush_one(out_p)

def flush_one(out_p):
    b = bufs.get(out_p)
    if not b: return
    if out_p in pool:
        fo = pool.pop(out_p); pool[out_p] = fo
    else:
        if len(pool) >= 32: pool.popitem(last=False)[1].close()
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        fo = lzma.open(out_p, 'ab' if os.path.exists(out_p) else 'wb', preset=0); pool[out_p] = fo
    fo.write(b); b.clear()

try:
    root = None
    with open(arc, 'rb') as rf, lzma.open(rf, 'rb') as f:
        for ev, el in ET.iterparse(f, events=('start', 'end')):
            if ev == 'start':
                if root is None: root = el
                continue
            if el.tag == 'torrent' and 'id' in el.attrib:
                cnt += 1; nw = time.time()
                if nw - lt >= 0.45:
                    lt = nw; pct = round((rf.tell() / max(1, szt)) * 100, 1)
                    extra = f" | Info: {sav:,}" if do_arc else ""
                    ws(True, pct, f"{pct}% | Прочитано: {cnt:,}{extra}")
                fm = el.findtext('forum') or 'NoCat'
                if do_db:
                    inn = el.find('torrent'); h = inn.attrib.get('hash') if inn is not None else None
                    if h:
                        ti = el.findtext('title') or ''
                        bat.append((int(el.attrib['id']) if el.attrib['id'].isdigit() else None, ti, ti.lower(), fm.split(' - ')[0].strip(), fm, int(el.attrib.get('size', '0')) if el.attrib.get('size', '').isdigit() else 0, h))
                        if len(bat) >= 10000: cur.executemany("INSERT OR IGNORE INTO torrents VALUES (?,?,?,?,?,?,?)", bat); bat.clear()
                if do_arc:
                    fp = [p.strip() for p in fm.split(' - ') if p.strip()]
                    if not targets or any(fp[:len(tp)] == tp for tp in targets):
                        ps = [cfn(p) for p in fp] or ['NoCat']
                        sd = os.path.join(arc_dir, ps[0]) if len(ps) == 1 else os.path.join(arc_dir, *ps[:-1])
                        write_arc(os.path.join(sd, f"{ps[-1]}.xml.xz"), ET.tostring(el, encoding='utf-8') + b'\n')
                        sav += 1
                el.clear()
                if root is not None: root.clear()
                if cnt % 50000 == 0: gc.collect()
    for op in list(bufs.keys()): flush_one(op)
    if do_db:
        if bat: cur.executemany("INSERT OR IGNORE INTO torrents VALUES (?,?,?,?,?,?,?)", bat)
        ws(True, 99, 'Индексация SQLite...'); cur.execute("CREATE INDEX idx_mc ON torrents(main_cat)"); cur.execute("CREATE INDEX idx_tl ON torrents(title_lower)"); cur.execute("CREATE INDEX idx_hs ON torrents(hash)"); conn.commit(); conn.close(); conn = None
        if os.path.exists(db_final): os.remove(db_final)
        os.replace(db_tmp, db_final)
    ws(False, 100, f"Готово за {int(time.time()-t0)} сек.! Записей: {cnt:,}" + (f" | Info: {sav:,}" if do_arc else ""))
except Exception as e:
    try:
        if conn: conn.close()
    except Exception: pass
    ws(False, 0, f"Ошибка: {e}", True)
finally:
    while pool:
        try: pool.popitem()[1].close()
        except Exception: pass

# -*- coding: utf-8 -*-
# TARGET: 2_data1.py
# BUILD: v1.0-splitter-data1 | DATE: 2026-12-03 16:01 | ENCODING: UTF-8 (no BOM)
# CODE: (split_worker_2_data1_v10_compact_lzma_sqlite_u8) — Compact <2.9KB worker for 2 splitter.py: slices selected trees or builds search DB
import sys, os, re, lzma, json, time, shutil, sqlite3, glob
import xml.etree.ElementTree as ET
from collections import OrderedDict
from datetime import datetime

cfg = json.load(open(sys.argv[1], 'r', encoding='utf-8'))
arc, data, out_a, st_f, sp_f = cfg['arc'], cfg['data'], cfg['out_a'], cfg['st_f'], cfg['sp_f']
mode, tgs, pr = cfg['mode'], cfg['targets'], cfg['preset']
szt = os.path.getsize(arc); arcn = os.path.basename(arc)

def ws(b, p, m): open(sp_f, 'w', encoding='utf-8').write(json.dumps({'busy': b, 'pct': p, 'msg': m}))
def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'

def gtp(ft):
    ps = [cfn(p) for p in (ft or '').split(' - ') if p.strip()] or ['NoCat']
    sd = os.path.join(out_a, ps[0]) if len(ps) == 1 else os.path.join(out_a, *ps[:-1])
    os.makedirs(sd, exist_ok=True)
    return os.path.join(sd, f"{ps[-1]}.xml.xz")

ws(True, 0, 'Старт...')
t0 = lt = time.time(); cnt = sav = 0
ddb = (mode == 'db'); da = (mode == 'arc')

if da:
    if not tgs:
        shutil.rmtree(out_a, ignore_errors=True); os.makedirs(out_a, exist_ok=True)
    else:
        for tp in tgs:
            cp = [cfn(p) for p in tp]; dp = os.path.join(out_a, *cp)
            fp = os.path.join(out_a, *cp[:-1], f"{cp[-1]}.xml.xz") if len(cp) > 1 else os.path.join(out_a, cp[0], f"{cp[0]}.xml.xz")
            if os.path.exists(dp): shutil.rmtree(dp, ignore_errors=True)
            if os.path.exists(fp): os.remove(fp)

dbt = os.path.join(data, 'rt_new.db')
dbf = os.path.join(data, f"{os.path.splitext(os.path.splitext(arcn)[0])[0]}.db")
conn = cur = None
if ddb:
    if os.path.exists(dbt): os.remove(dbt)
    conn = sqlite3.connect(dbt); cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=OFF"); cur.execute("PRAGMA synchronous=OFF")
    cur.execute("CREATE TABLE torrents (id INTEGER PRIMARY KEY,title TEXT,title_lower TEXT,main_cat TEXT,forum TEXT,size INTEGER,hash TEXT)")

pool = OrderedDict()
def wel(fp, raw):
    if fp in pool: f = pool.pop(fp); pool[fp] = f
    else:
        if len(pool) >= 16:
            _, o = pool.popitem(last=False)
            try: o.close()
            except Exception: pass
        f = lzma.open(fp, 'ab' if os.path.exists(fp) else 'wb', preset=pr); pool[fp] = f
    f.write(raw)

bat = []
try:
    with open(arc, 'rb') as rf, lzma.open(rf, 'rb') as f:
        for _, el in ET.iterparse(f, events=('end',)):
            if el.tag == 'torrent' and 'id' in el.attrib:
                cnt += 1; nw = time.time()
                if nw - lt >= 0.4:
                    lt = nw; pct = round((rf.tell() / szt) * 100, 1)
                    ws(True, pct, f"{pct}% | Прочитано: {cnt:,} | Нарезано: {sav:,}")
                fm = el.findtext('forum') or 'NoCat'
                if ddb:
                    inn = el.find('torrent'); h = inn.attrib.get('hash') if inn is not None else None
                    if h:
                        ti = el.findtext('title') or ''
                        bat.append((int(el.attrib['id']) if el.attrib['id'].isdigit() else None, ti, ti.lower(), fm.split(' - ')[0].strip(), fm, int(el.attrib.get('size', '0')) if el.attrib.get('size', '').isdigit() else 0, h))
                        if len(bat) >= 10000: cur.executemany("INSERT OR IGNORE INTO torrents VALUES (?,?,?,?,?,?,?)", bat); bat.clear()
                if da:
                    fp = [p.strip() for p in fm.split(' - ') if p.strip()]
                    if not tgs or any(fp[:len(tp)] == tp for tp in tgs):
                        wel(gtp(fm), ET.tostring(el, encoding='utf-8') + b'\n'); sav += 1
                el.clear()
    if ddb and bat: cur.executemany("INSERT OR IGNORE INTO torrents VALUES (?,?,?,?,?,?,?)", bat)
finally:
    while pool:
        _, f = pool.popitem()
        try: f.close()
        except Exception: pass

st = json.load(open(st_f, 'r', encoding='utf-8')) if os.path.exists(st_f) else {}
ns = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
if ddb:
    ws(True, 99, 'Индексация...'); cur.execute("CREATE INDEX idx_mc ON torrents(main_cat)"); cur.execute("CREATE INDEX idx_tl ON torrents(title_lower)"); conn.commit(); conn.close()
    for o in glob.glob(os.path.join(data, '*.db')):
        if o != dbt:
            try: os.remove(o)
            except Exception: pass
    os.replace(dbt, dbf); st['search_db_dump'] = arcn; st['search_db_date'] = ns
if da:
    if not tgs: st['archives_dump'] = arcn
    st['archives_date'] = ns; st['archives_mode'] = f"выборочно ({len(tgs)})" if tgs else f"полная preset={pr}"
open(st_f, 'w', encoding='utf-8').write(json.dumps(st, ensure_ascii=False, indent=2))
ws(False, 100, f"Готово за {int(time.time()-t0)} сек.! Нарезано: {sav:,}")


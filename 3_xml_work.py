# -*- coding: utf-8 -*-
# TARGET: 3_xml_work.py
# BUILD: v1.1-fast-db-worker | DATE: 2026-12-04 19:15 | ENCODING: UTF-8 (no BOM)
# CODE: (xml_3xmlwork_v11_mode_db_or_arc_u8) — Fast DB-only pass or selective Info archive slicing
import json, lzma, os, re, shutil, sqlite3, sys, time
import xml.etree.ElementTree as ET
from collections import OrderedDict

cfg = json.load(open(sys.argv[1], 'r', encoding='utf-8'))
arc, db_final, arc_dir, stat_f = cfg['arc'], cfg['db'], cfg['arc_dir'], cfg['stat_f']
mode, targets = cfg.get('mode', 'db'), cfg.get('targets', [])
MY_PID = os.getpid()

def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'
def ws(b, p, m): open(stat_f, 'w', encoding='utf-8').write(json.dumps({'busy': b, 'pct': p, 'msg': m, 'pid': MY_PID if b else 0}, ensure_ascii=False))

szt = os.path.getsize(arc); t0 = lt = time.time(); cnt = sav = 0
do_db = (mode == 'db') or not os.path.exists(db_final)
do_arc = (mode == 'arc')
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

pool, bat = OrderedDict(), []
try:
    with open(arc, 'rb') as rf, lzma.open(rf, 'rb') as f:
        for _, el in ET.iterparse(f, events=('end',)):
            if el.tag == 'torrent' and 'id' in el.attrib:
                cnt += 1; nw = time.time()
                if nw - lt >= 0.4:
                    lt = nw; pct = round((rf.tell() / szt) * 100, 1)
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
                        os.makedirs(sd, exist_ok=True); out_p = os.path.join(sd, f"{ps[-1]}.xml.xz")
                        if out_p in pool: fo = pool.pop(out_p); pool[out_p] = fo
                        else:
                            if len(pool) >= 16: pool.popitem(last=False)[1].close()
                            fo = lzma.open(out_p, 'ab' if os.path.exists(out_p) else 'wb', preset=1); pool[out_p] = fo
                        fo.write(ET.tostring(el, encoding='utf-8') + b'\n'); sav += 1
                el.clear()
    if do_db:
        if bat: cur.executemany("INSERT OR IGNORE INTO torrents VALUES (?,?,?,?,?,?,?)", bat)
        ws(True, 99, 'Индексация SQLite...'); cur.execute("CREATE INDEX idx_mc ON torrents(main_cat)"); cur.execute("CREATE INDEX idx_tl ON torrents(title_lower)"); conn.commit(); conn.close()
        if os.path.exists(db_final): os.remove(db_final)
        os.replace(db_tmp, db_final)
finally:
    while pool:
        try: pool.popitem()[1].close()
        except Exception: pass

ws(False, 100, f"Готово за {int(time.time()-t0)} сек.! Записей: {cnt:,}" + (f" | Info: {sav:,}" if do_arc else ""))

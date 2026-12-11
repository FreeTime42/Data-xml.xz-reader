# BUILD: v1.0-bridge-core-and-hybrid-enrich | DATE: 2026-12-11 10:51
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_bridge_core_v10_u8) — Extracts database helpers and hybrid get_enriched_payload() into sys-modules/bridge/bridge_core.py

import glob, json, os, re, sqlite3
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
XML_DIR = os.path.join(BASE, 'local_data', 'xml')
ARC_DIR = os.path.join(XML_DIR, 'archives')
_CAT_CACHE = {'key': None, 'rows': []}
_DATA_CACHE = {'key': None, 'payload': None}

def get_db_path():
    dbs = glob.glob(os.path.join(glob.escape(XML_DIR), '*.db')) + glob.glob(os.path.join(glob.escape(BASE), 'local_data', 'data', '*.db'))
    return max(dbs, key=os.path.getmtime) if dbs else ''

def norm_core(s):
    s = re.sub(r'^[^A-Za-zА-Яа-яЁё0-9\[(]+', '', s or '')
    s = re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', s, maxsplit=1)[0]
    return re.sub(r'[^a-zа-яё0-9]+', ' ', re.sub(r'\[[^\]]+\]', ' ', s).lower()).strip()

def norm_words(s):
    return re.sub(r'[^\w]+', ' ', (s or '').lower()).replace('_', ' ')

def cfn(s):
    return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'

def arc_path_for(forum):
    ps = [cfn(p) for p in (forum or '').split(' - ') if p.strip()] or ['NoCat']
    sd = os.path.join(ARC_DIR, ps[0]) if len(ps) == 1 else os.path.join(ARC_DIR, *ps[:-1])
    return os.path.join(sd, f"{ps[-1]}.xml.xz")

def get_forum_rows(dbp):
    key = (dbp, os.path.getmtime(dbp))
    if _CAT_CACHE['key'] == key:
        return _CAT_CACHE['rows']
    c = sqlite3.connect(dbp, timeout=2.0)
    cur = c.cursor()
    cur.execute("SELECT forum, COUNT(*) FROM torrents GROUP BY forum")
    rows = [([p.strip() for p in (fs or '').split(' - ') if p.strip()], cnt) for fs, cnt in cur]
    c.close()
    _CAT_CACHE['key'], _CAT_CACHE['rows'] = key, rows
    return rows

def _load_merged(json_path):
    fp = os.path.join(BASE, 'sys-modules', 'parser', 'hybrid_merger.py')
    sp = spec_from_file_location('hyb_mrg_bc', fp)
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.load_merged_items(json_path)

def get_enriched_payload(json_path):
    dbp = get_db_path()
    info_path = os.path.join(os.path.dirname(os.path.abspath(json_path)), 'games_info.json')
    j_mt = os.path.getmtime(json_path) if os.path.exists(json_path) else 0
    i_mt = os.path.getmtime(info_path) if os.path.exists(info_path) else 0
    d_mt = os.path.getmtime(dbp) if (dbp and os.path.exists(dbp)) else 0
    ac_cnt = sum(len(fs) for _, _, fs in os.walk(ARC_DIR)) if os.path.isdir(ARC_DIR) else 0
    key = (json_path, j_mt, i_mt, dbp, d_mt, ac_cnt)
    if _DATA_CACHE['key'] == key and _DATA_CACHE['payload'] is not None:
        return _DATA_CACHE['payload']
    items = _load_merged(json_path)
    d = {'items': items, 'has_db': bool(d_mt)}
    if d_mt and items:
        idx, arc_ok = {}, {}
        try:
            c = sqlite3.connect(dbp, timeout=2.0)
            cur = c.cursor()
            cur.execute("SELECT title, size, hash, forum FROM torrents WHERE main_cat = 'Игры'")
            rows = cur.fetchall() or cur.execute("SELECT title, size, hash, forum FROM torrents WHERE main_cat LIKE '%Игр%'").fetchall()
            for t, sz, h, fm in rows:
                k = norm_core(t)
                if k:
                    idx.setdefault(k, []).append((sz or 0, h, fm, t))
            c.close()
            for it in items:
                k = norm_core(it.get('full_title', '')) or norm_core(it.get('name', ''))
                if cands := idx.get(k):
                    best = min(cands, key=lambda r: abs(r[0] - it.get('size_mb', 0) * 1048576))
                    fm = best[2]
                    if fm not in arc_ok:
                        arc_ok[fm] = os.path.exists(arc_path_for(fm))
                    it['hash'], it['db_forum'], it['db_title'], it['info_ready'] = best[1], fm, best[3], arc_ok[fm]
        except Exception as e:
            print(f"[DEBUG] get_enriched_payload: {e}")
    _DATA_CACHE['key'], _DATA_CACHE['payload'] = key, d
    return d

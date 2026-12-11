# BUILD: v1.0-bridge-cats-and-search | DATE: 2026-12-11 10:52
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_bridge_search_v10_u8) — Extracts api_cats() and api_search() SQLite category tree and search queries into sys-modules/bridge/bridge_search.py

import os, sqlite3, time
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_sp = spec_from_file_location('brg_core_sr', os.path.join(BASE, 'sys-modules', 'bridge', 'bridge_core.py'))
_BC = module_from_spec(_sp); _sp.loader.exec_module(_BC)

SNAP_F = os.path.join(_BC.XML_DIR, '_cats_snap.json')
def read_cats_snap(*a): return None
def write_cats_snap(*a): return None

def mod_dbs_for(path):
    if not os.path.isdir(_BC.ARC_DIR): return []
    if not path:
        res = []
        for root, _, fs in os.walk(_BC.ARC_DIR):
            for f in fs:
                if f.endswith('.db'): res.append(os.path.join(root, f))
        return res
    cp = [_BC.cfn(p) for p in path if p]
    if not cp: return []
    pf = os.path.join(_BC.ARC_DIR, cp[0], f"{cp[0]}.db") if len(cp) == 1 else os.path.join(_BC.ARC_DIR, *cp[:-1], f"{cp[-1]}.db")
    pd = os.path.join(_BC.ARC_DIR, *cp)
    res = [pf] if os.path.exists(pf) else []
    if os.path.isdir(pd):
        for root, _, fs in os.walk(pd):
            for f in fs:
                if f.endswith('.db'):
                    fp = os.path.join(root, f)
                    if fp not in res: res.append(fp)
    return res

def fmt_read_vol(n_bytes):
    return f"{n_bytes / (1024 ** 2):.1f} МБ ({n_bytes / (1024 ** 3):.3f} ГБ)"

def api_cats(path, state_fn=None):
    t0 = time.time()
    dbp = _BC.get_db_path()
    if not dbp: return {'items': [], 'has_db': False, 'ms': 0, 'src': 'нет БД'}
    if os.path.exists(SNAP_F):
        try: os.remove(SNAP_F)
        except Exception as e: print(f"[DEBUG] rm snap: {e}")
    mt = os.path.getmtime(dbp)
    src = 'кэш БД' if _BC._CAT_CACHE.get('key') == (dbp, mt) else 'SQLite'
    d, counts, subs = len(path), {}, {}
    for fp, cnt in _BC.get_forum_rows(dbp):
        if fp[:d] == path and len(fp) > d:
            k = fp[d]; counts[k] = counts.get(k, 0) + cnt
            if len(fp) > d + 1: subs.setdefault(k, set()).add(fp[d + 1])
    items = [{'name': k, 'count': v, 'st': state_fn(path + [k], len(subs.get(k, ()))) if state_fn else ''} for k, v in sorted(counts.items(), key=lambda x: x[1], reverse=True)]
    return {'has_db': True, 'items': items, 'ms': int((time.time() - t0) * 1000), 'src': src}

def api_search(q, path):
    words = [w for w in _BC.norm_words(q).split() if w]
    if not words: return {'rows': [], 'ms': 0, 'src': '', 'read_txt': '0.0 МБ (0.000 ГБ)'}
    t0 = time.time(); anchor = max(words, key=len)
    mod_dbs = mod_dbs_for(path)
    rows, read_b, opened = [], 0, 0
    if mod_dbs:
        for mdb in mod_dbs:
            try:
                read_b += os.path.getsize(mdb); opened += 1
                c = sqlite3.connect(mdb, timeout=2.0); cur = c.cursor()
                cur.execute("SELECT title, forum, size, hash FROM torrents WHERE title_lower LIKE ?", (f"%{anchor}%",))
                for r in cur:
                    if all(w in _BC.norm_words(r[0]) for w in words):
                        rows.append({'title': r[0], 'forum': r[1], 'size': f"{r[2]/(1024**3):.2f} ГБ" if r[2] else "0 ГБ", 'hash': r[3], 'info_ready': os.path.exists(_BC.arc_path_for(r[1]))})
                        if len(rows) >= 400: break
                c.close()
            except Exception as e:
                print(f"[ERR] api_search mod {os.path.basename(mdb)}: {e}")
            if len(rows) >= 400: break
        return {'rows': rows, 'ms': int((time.time() - t0) * 1000), 'src': f"модули: {opened}/{len(mod_dbs)} .db", 'read_txt': fmt_read_vol(read_b)}
    dbp = _BC.get_db_path()
    if not dbp: return {'rows': [], 'ms': 0, 'src': 'нет БД', 'read_txt': '0.0 МБ (0.000 ГБ)'}
    read_b = os.path.getsize(dbp)
    conds, params = ["title_lower LIKE ?"], [f"%{anchor}%"]
    if path:
        conds.append("main_cat = ?"); params.append(path[0])
        if len(path) > 1: px = " - ".join(path); conds.append("(forum = ? OR forum LIKE ?)"); params.extend([px, f"{px} - %"])
    c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
    cur.execute(f"SELECT title, forum, size, hash FROM torrents WHERE {' AND '.join(conds)}", params)
    for r in cur:
        if all(w in _BC.norm_words(r[0]) for w in words):
            rows.append({'title': r[0], 'forum': r[1], 'size': f"{r[2]/(1024**3):.2f} ГБ" if r[2] else "0 ГБ", 'hash': r[3], 'info_ready': os.path.exists(_BC.arc_path_for(r[1]))})
            if len(rows) >= 400: break
    c.close()
    return {'rows': rows, 'ms': int((time.time() - t0) * 1000), 'src': 'основная БД', 'read_txt': fmt_read_vol(read_b)}

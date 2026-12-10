# BUILD: v1.1-bucket-step-100k-compact | DATE: 2026-12-10 19:45
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_vault_io_3_v11_bucket_step_100k_compact_u8) — Changes bucket granularity from 1,000 to 100,000 (aid // 100000) so total files drop from ~11,000 to ~80

import datetime, json, lzma, os, threading, time

BASE = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE, 'local_data', 'steam_vault')
XZ_FP = os.path.join(BASE, 'local_data', 'data', 'steam_clean.txt.xz')
CACHE_FP = os.path.join(BASE, 'local_data', 'steam_cache.json')
BUCKET_STEP = 100000
_VLOCK = threading.RLock()
_B_CACHE, _XZ_BY_ID = {}, None

def fix_imgs(dt):
    if not isinstance(dt, dict): return dt
    def _u(s):
        return str(s or '').replace('https://steamstatic.com', 'https://steamstatic.com').replace('https://steamstatic.com', 'https://steamstatic.com')
    for k in ('header_image', 'background', 'background_raw'):
        if dt.get(k): dt[k] = _u(dt[k])
    if isinstance(dt.get('screenshots'), list):
        for sc in dt['screenshots']:
            if isinstance(sc, dict):
                if sc.get('path_thumbnail'): sc['path_thumbnail'] = _u(sc['path_thumbnail'])
                if sc.get('path_full'): sc['path_full'] = _u(sc['path_full'])
    return dt

def b_path(aid, kind='rev'):
    return os.path.join(VAULT_DIR, f"{int(aid) // BUCKET_STEP}_{kind}.json")

def write_json(fp, obj):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, fp)

def upd_meta(data, b_idx, kind):
    slots = [k for k in data if k != '_meta']
    filled = sum(1 for k in slots if data[k] is not None)
    ts = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    lo, hi = b_idx * BUCKET_STEP, (b_idx + 1) * BUCKET_STEP - 1
    data['_meta'] = f"Бакет #{b_idx} ({'рейтинги' if kind == 'rev' else 'карточки'}) | AppID: {lo}..{hi} | Заполнено: {filled} / {len(slots)} | Обновлено: {ts}"

def load_bucket(b_idx, kind='rev'):
    if (b_idx, kind) in _B_CACHE: return _B_CACHE[(b_idx, kind)]
    fp, data = b_path(b_idx * BUCKET_STEP, kind), None
    if os.path.exists(fp):
        try: data = json.load(open(fp, encoding='utf-8'))
        except Exception: data = None
    if not isinstance(data, dict):
        data = {'_meta': ''}; upd_meta(data, b_idx, kind)
    _B_CACHE[(b_idx, kind)] = data
    return data

def get_xz_names():
    global _XZ_BY_ID
    if _XZ_BY_ID is not None: return _XZ_BY_ID
    mp = {}
    if os.path.exists(XZ_FP):
        try:
            with lzma.open(XZ_FP, 'rt', encoding='utf-8') as f:
                for ln in f:
                    if ' | ' in ln:
                        a, n = ln.rstrip('\r\n').split(' | ', 1)
                        if a.isdigit(): mp[int(a)] = n.strip()
        except Exception: pass
    _XZ_BY_ID = mp
    return mp

def vault_get_rev(aid):
    with _VLOCK:
        v = load_bucket(int(aid) // BUCKET_STEP, 'rev').get(str(int(aid)))
        return dict(v) if isinstance(v, dict) else None

def vault_set_rev(aid, val, flush=True):
    aid_i, b_idx = int(aid), int(aid) // BUCKET_STEP
    with _VLOCK:
        d = load_bucket(b_idx, 'rev')
        d[str(aid_i)] = {**val, 'ts': int(val.get('ts') or time.time()), 'name': val.get('name') or get_xz_names().get(aid_i, '')}
        upd_meta(d, b_idx, 'rev')
        if flush: write_json(b_path(aid_i, 'rev'), d)

def vault_get_card(aid):
    with _VLOCK:
        v = load_bucket(int(aid) // BUCKET_STEP, 'card').get(str(int(aid)))
        if isinstance(v, dict):
            out = dict(v)
            if isinstance(out.get('data'), dict): out['data'] = fix_imgs(dict(out['data']))
            return out
        return None

def vault_set_card(aid, val, flush=True):
    aid_i, b_idx = int(aid), int(aid) // BUCKET_STEP
    with _VLOCK:
        d = load_bucket(b_idx, 'card')
        d[str(aid_i)] = {**val, 'ts': int(val.get('ts') or time.time())}
        upd_meta(d, b_idx, 'card')
        if flush: write_json(b_path(aid_i, 'card'), d)

def clear_b_cache():
    with _VLOCK: _B_CACHE.clear()

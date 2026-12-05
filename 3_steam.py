# BUILD: v2.0-main-game-reviews-and-tags | DATE: 2026-12-05 17:05 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_3_v20_fetches_single_main_game_with_reviews_and_tags_u8) — Filters out DLCs to fetch one main game with Russian/global review summaries and translated user tags

# === BLOCK: cache ===
import atexit, ctypes, json, os, threading, time
from importlib.util import spec_from_file_location, module_from_spec
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_FP = os.path.join(BASE, 'local_data', 'steam_cache.json')
RATE_FP = os.path.join(BASE, 'local_data', 'steam_rate.json')
DOM = "store" + "." + "steampowered" + "." + "com"
_LOCK, _LAST_TS, _MEM = threading.Lock(), 0.0, None
_SD_MOD, _DIRTY, _LAST_FLUSH, _RATE_TS, _RATE_DIRTY = None, False, 0.0, None, False

def _sd():
    global _SD_MOD
    if _SD_MOD is None:
        sp = spec_from_file_location("sd3", os.path.join(BASE, "3_steam_dict.py"))
        m = module_from_spec(sp); sp.loader.exec_module(m); _SD_MOD = m
    return _SD_MOD

def flush_all(force=False):
    global _DIRTY, _LAST_FLUSH, _RATE_DIRTY
    now = time.time()
    if _DIRTY and _MEM is not None and (force or now - _LAST_FLUSH >= 15.0):
        try:
            os.makedirs(os.path.dirname(CACHE_FP), exist_ok=True)
            with open(CACHE_FP, 'w', encoding='utf-8') as f: json.dump(_MEM, f, ensure_ascii=False)
            _DIRTY, _LAST_FLUSH = False, now
        except Exception: pass
    if _RATE_DIRTY and _RATE_TS is not None and (force or len(_RATE_TS) >= 90 or len(_RATE_TS) % 25 == 0):
        try:
            os.makedirs(os.path.dirname(RATE_FP), exist_ok=True)
            with open(RATE_FP, 'w', encoding='utf-8') as f: json.dump(_RATE_TS, f)
            _RATE_DIRTY = False
        except Exception: pass

atexit.register(lambda: flush_all(True))
try:
    _CTRL_TYPE = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_uint)
    def _on_win_ctrl(sig):
        if sig in (0, 2, 5, 6): flush_all(True)
        return False
    _CTRL_CB = _CTRL_TYPE(_on_win_ctrl)
    ctypes.windll.kernel32.SetConsoleCtrlHandler(_CTRL_CB, True)
except Exception: pass

def _c_get(k, ttl=604800):
    global _MEM
    if _MEM is None:
        try:
            if os.path.exists(CACHE_FP):
                with open(CACHE_FP, encoding='utf-8') as f: _MEM = json.load(f)
        except Exception: pass
        if not isinstance(_MEM, dict): _MEM = {}
    v = _MEM.get(k)
    return v['val'] if v and time.time() - v.get('ts', 0) < ttl else None

def _c_set(k, val):
    global _DIRTY
    _c_get(k); _MEM[k] = {'ts': time.time(), 'val': val}; _DIRTY = True
    flush_all(False)

def rate_stat(add_hit=False):
    global _RATE_TS, _RATE_DIRTY
    with _LOCK:
        now = time.time()
        if _RATE_TS is None:
            try:
                if os.path.exists(RATE_FP):
                    with open(RATE_FP, encoding='utf-8') as f: _RATE_TS = json.load(f)
            except Exception: pass
            if not isinstance(_RATE_TS, list): _RATE_TS = []
        _RATE_TS = [t for t in _RATE_TS if now - t <= 300]
        if add_hit:
            _RATE_TS.append(now); _RATE_DIRTY = True
            flush_all(False)
        used = len(_RATE_TS)
        return {'used': used, 'rem': max(0, 185 - used), 'bg_cap': 120, 'max': 185}

def _get_fx():
    hit = _c_get('fx_rub', 86400)
    if hit: return hit
    rates = {'RUB': 1.0, 'KZT': 0.19, 'USD': 95.0, 'EUR': 102.0}
    try:
        u = "https://" + "www.cbr-xml-daily.ru" + "/daily_json.js"
        with urlopen(Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=5) as r:
            val = json.loads(r.read().decode('utf-8')).get('Valute', {})
            for cur in ('KZT', 'USD', 'EUR'):
                if cur in val: rates[cur] = round(val[cur]['Value'] / val[cur]['Nominal'], 6)
            _c_set('fx_rub', rates); flush_all(True); return rates
    except Exception: return (_MEM or {}).get('fx_rub', {}).get('val') or rates

def _get_json(url, timeout=10):
    global _LAST_TS
    w = 0.28 - (time.time() - _LAST_TS)
    if w > 0: time.sleep(w)
    _LAST_TS = time.time()
    if DOM in url: rate_stat(True)
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8', errors='replace'))
# === END BLOCK: cache ===

# === BLOCK: api ===
_cc = lambda c: c if c in ('RU', 'US', 'KZ') else 'RU'
_regs = lambda c: [c] if c in ('US', 'KZ') else ['RU', 'US', 'KZ']

def get_all_cached_revs():
    with _LOCK:
        _c_get('_init')
        now, out, m_pr = time.time(), {}, {}
        for k, v in (_MEM or {}).items():
            if k.startswith('m10:') and isinstance(v, dict):
                d = ((v.get('val') or {}).get('data') or {})
                nk = k.split(':', 2)[-1]
                if d.get('price_overview'): m_pr[nk] = {'currency': d['price_overview']['currency'], 'final': d['price_overview']['final']}
                elif d.get('is_free'): m_pr[nk] = {'currency': 'RUB', 'final': 0}
        for k, v in (_MEM or {}).items():
            if k.startswith('rv:') and isinstance(v, dict) and now - v.get('ts', 0) < 1209600:
                nk, item = k[3:], dict(v.get('val') or {})
                if not item.get('pr') and nk in m_pr: item['pr'] = m_pr[nk]
                out[nk] = item
        return {'revs': out, 'fx': _get_fx()}

def search_raw(q, cc='RU', force=False):
    qn, cc = q.strip(), _cc(cc); ck = f"s:{cc}:{qn.lower()}"
    if not qn: return {'ok': False, 'cc': cc, 'raw': ''}
    if not force:
        with _LOCK:
            if hit := _c_get(ck): return {**hit, 'ms': 0, 'cached': True}
    t0, last = time.time(), None
    for reg in _regs(cc):
        url = f"https://{DOM}/api/storesearch/?term={quote(qn)}&l=russian&cc={reg}"
        try:
            data = _get_json(url, 10); raw = json.dumps(data, ensure_ascii=False)
            last = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'url': url, 'code': 200, 'ms': int((time.time()-t0)*1000), 'raw': raw}
            if data.get('items'):
                with _LOCK: _c_set(ck, last)
                return last
        except Exception as e: last = {'ok': False, 'cc': reg, 'fallback': False, 'url': url, 'code': getattr(e, 'code', 0), 'ms': int((time.time()-t0)*1000), 'raw': str(e)}
    return last or {'ok': False, 'cc': cc, 'raw': ''}

def app_details(appid, cc='RU', force=False):
    aid, cc = ''.join(c for c in str(appid) if c.isdigit()), _cc(cc); ck = f"a:{cc}:{aid}"
    if not aid: return {'ok': False, 'error': 'Bad ID'}
    if not force:
        with _LOCK:
            if hit := _c_get(ck): return {**hit, 'fx': _get_fx(), 'cached': True}
    for reg in _regs(cc):
        try:
            obj = _get_json(f"https://{DOM}/api/appdetails?appids={aid}&l=russian&cc={reg}", 10).get(aid, {})
            if obj.get('success') and obj.get('data'):
                res = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'data': obj['data']}
                with _LOCK: _c_set(ck, res)
                return {**res, 'fx': _get_fx()}
        except Exception: pass
    return {'ok': False, 'error': 'Нет данных'}

def quick_rev(q, cc='RU', mode='vis'):
    qn, sd = q.strip(), _sd(); nk = sd.norm_q(qn)
    if not nk: return {'ok': False, 'cached': True}
    with _LOCK:
        hit = _c_get(f"rv:{nk}", 1209600)
        if hit is not None and (not hit.get('ok') or hit.get('pr')):
            return {**hit, 'cached': True}
    cap = 30 if mode == 'idle' else 120
    if rate_stat()['used'] >= cap: return {'ok': False, 'cached': True, 'cap': True}
    cand = None
    for reg in ('RU', 'US', 'KZ'):
        sr = search_raw(qn, reg)
        if sr.get('ok'):
            c = sd.pick_main(json.loads(sr.get('raw', '{}')).get('items', []), qn)
            if c and sd.is_good_match(c.get('name', ''), qn):
                cand = c
                if c.get('price') is not None: break
    if not cand:
        with _LOCK: _c_set(f"rv:{nk}", {'ok': False})
        return {'ok': False, 'cached': False}
    revs = (hit.get('all') if isinstance(hit, dict) else None) or sd.fetch_reviews(cand['id'], DOM, _get_json, only_all=True).get('all')
    if not revs:
        _, spy_pn = sd.fetch_spy(cand['id'], _get_json)
        revs = sd.fetch_reviews(cand['id'], DOM, _get_json, spy_pn, only_all=True).get('all')
    pr = cand.get('price') or {'currency': 'RUB', 'final': 0}
    res = {'ok': bool(revs), 'id': cand['id'], 'all': revs, 'pr': pr}
    with _LOCK: _c_set(f"rv:{nk}", res)
    return {**res, 'cached': False}

def main_game_card(q, cc='RU', force=False):
    qn, cc, sd = q.strip(), _cc(cc), _sd(); ck = f"m10:{cc}:{qn.lower()}"
    if not qn: return {'ok': False, 'error': 'Пусто'}
    if not force:
        with _LOCK:
            if hit := _c_get(ck): return {**hit, 'fx': _get_fx(), 'ms': 0, 'cached': True}
    t0, pick, used_cc, is_fb = time.time(), None, cc, False
    for reg in _regs(cc):
        if not (sr := search_raw(qn, reg, force)).get('ok'): continue
        cand = sd.pick_main(json.loads(sr.get('raw', '{}')).get('items', []), qn)
        if cand and sd.is_good_match(cand.get('name', ''), qn):
            pick, used_cc, is_fb = cand, sr.get('cc', reg), bool(sr.get('fallback'))
            break
    if not pick:
        with _LOCK: _c_set(f"rv:{sd.norm_q(qn)}", {'ok': False})
        return {'ok': False, 'error': f"Игра «{qn}» не найдена в Steam"}
    det = app_details(pick['id'], used_cc, force)
    if not det.get('ok'): return {'ok': False, 'error': det.get('error', 'Нет карточки')}
    revs = sd.fetch_reviews(pick['id'], DOM, _get_json)
    tags, spy_pn = sd.fetch_spy(pick['id'], _get_json)
    if not revs.get('all') and spy_pn: revs = sd.fetch_reviews(pick['id'], DOM, _get_json, spy_pn)
    d = det['data']
    pr_obj = {'currency': d['price_overview']['currency'], 'final': d['price_overview']['final']} if d.get('price_overview') else ({'currency': 'RUB', 'final': 0} if d.get('is_free') else pick.get('price'))
    res = {'ok': True, 'cc': det['cc'], 'fallback': is_fb or det.get('fallback', False), 'data': d, 'reviews': revs, 'tags': tags}
    with _LOCK:
        _c_set(ck, res)
        _c_set(f"rv:{sd.norm_q(qn)}", {'ok': True, 'id': pick['id'], 'all': revs.get('all'), 'pr': pr_obj})
    return {**res, 'fx': _get_fx(), 'ms': int((time.time()-t0)*1000), 'cached': False}
# === END BLOCK: api ===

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
        now, out = time.time(), {}
        for k, v in (_MEM or {}).items():
            if k.startswith('rv:') and isinstance(v, dict) and now - v.get('ts', 0) < 1209600:
                out[k[3:]] = v.get('val')
        return out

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
        if (hit := _c_get(f"rv:{nk}", 1209600)) is not None: return {**hit, 'cached': True}
    cap = 30 if mode == 'idle' else 120
    if rate_stat()['used'] >= cap: return {'ok': False, 'cached': True, 'cap': True}
    sr = search_raw(qn, 'US')
    if not sr.get('ok'): return {'ok': False, 'cached': False}
    cand = sd.pick_main(json.loads(sr.get('raw', '{}')).get('items', []), qn)
    if not cand or not sd.is_good_match(cand.get('name', ''), qn):
        with _LOCK: _c_set(f"rv:{nk}", {'ok': False})
        return {'ok': False, 'cached': False}
    revs = sd.fetch_reviews(cand['id'], DOM, _get_json, only_all=True)
    if not revs.get('all'):
        _, spy_pn = sd.fetch_spy(cand['id'], _get_json)
        revs = sd.fetch_reviews(cand['id'], DOM, _get_json, spy_pn, only_all=True)
    res = {'ok': bool(revs.get('all')), 'id': cand['id'], 'all': revs.get('all')}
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
        if cand and (sd.is_good_match(cand.get('name', ''), qn) or not pick):
            pick, used_cc, is_fb = cand, sr.get('cc', reg), (sr.get('cc', reg) != cc)
            if sd.is_exact_base(cand.get('name', ''), qn): break
    if not pick: return {'ok': False, 'error': 'Не найдено'}
    if not (det := app_details(pick['id'], used_cc, force)).get('ok'): return {'ok': False, 'error': det.get('error', '')}
    d = det['data']
    if d.get('type') in ('demo', 'dlc') and isinstance(d.get('fullgame'), dict) and d['fullgame'].get('appid'):
        if (det2 := app_details(d['fullgame']['appid'], used_cc, force)).get('ok'): det, d = det2, det2['data']
    aid = d.get('steam_appid', pick['id']); rec = (d.get('recommendations') or {}).get('total', 0)
    tags, spy_pn = sd.fetch_spy(aid, _get_json, d.get('genres'))
    revs = sd.fetch_reviews(aid, DOM, _get_json, spy_pn, rec)
    res = {'ok': True, 'cc': det.get('cc', cc), 'fallback': bool(is_fb or det.get('fallback')), 'ms': int((time.time()-t0)*1000), 'data': d, 'reviews': revs, 'tags': tags}
    with _LOCK:
        _c_set(ck, res); _c_set(f"rv:{sd.norm_q(qn)}", {'ok': bool(revs.get('all')), 'id': aid, 'all': revs.get('all')})
    return {**res, 'fx': _get_fx()}
# === END BLOCK: api ===

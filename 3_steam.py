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
_STM_HDR = {'User-Agent': 'Mozilla/5.0', 'Cookie': 'birthtime=283993201; lastagecheckage=1-0-1979; wants_mature_content=1'}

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
        except Exception as e: print(f"[ERR] flush_all: {e}")
    if _RATE_DIRTY and _RATE_TS is not None:
        try:
            os.makedirs(os.path.dirname(RATE_FP), exist_ok=True)
            with open(RATE_FP, 'w', encoding='utf-8') as f: json.dump(_RATE_TS, f)
            _RATE_DIRTY = False
        except Exception as e: print(f"[ERR] flush_all: {e}")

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
        except Exception as e: print(f"[ERR] _c_get: {e}")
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
        _c_get('_init')
        if _RATE_TS is None:
            try:
                if os.path.exists(RATE_FP):
                    with open(RATE_FP, encoding='utf-8') as f: _RATE_TS = json.load(f)
            except Exception as e: print(f"[ERR] rate_stat: {e}")
            if not isinstance(_RATE_TS, list): _RATE_TS = []
        _RATE_TS = [t for t in _RATE_TS if now - t <= 300]
        if add_hit:
            _RATE_TS.append(now); _RATE_DIRTY = True
            flush_all(False)
        used = len(_RATE_TS)
        saved = sum(1 for k, v in (_MEM or {}).items() if k.startswith('rv:') and isinstance(v, dict) and (v.get('val') or {}).get('ok'))
        return {'used': used, 'rem': max(0, 185 - used), 'bg_cap': 120, 'max': 185, 'saved': saved}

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
    with urlopen(Request(url, headers=_STM_HDR), timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8', errors='replace'))
# === END BLOCK: cache ===

# === BLOCK: api ===
_cc = lambda c: c if c in ('RU', 'US', 'KZ') else 'RU'
_regs = lambda c: [c] if c in ('US', 'KZ') else ['RU', 'US', 'KZ']
_has_cyr = lambda s: any('а' <= c <= 'я' or 'А' <= c <= 'Я' or c in 'ёЁ' for c in (s or ''))
_good_ru_desc = lambda d: _has_cyr(d.get('short_description', '')) and len((d.get('short_description') or '').strip()) >= 25

def _tr_ru(txt):
    s = " ".join((txt or '').split())
    if not s or _has_cyr(s): return s
    hdr = {'User-Agent': 'Mozilla/5.0'}
    for u, parse in [
        ("https://" + "https://googleapis.com" + quote(s[:900]),
         lambda d: "".join(p[0] for p in (d[0] or []) if p and p[0])),
        ("https://" + "api.mymemory.translated.net/get?langpair=en|ru&q=" + quote(s[:480]),
         lambda d: (d.get('responseData') or {}).get('translatedText', '')),
    ]:
        try:
            raw = urlopen(Request(u, headers=hdr), timeout=4).read().decode('utf-8', 'replace')
            out = parse(json.loads(raw)).strip()
            if out and _has_cyr(out) and 'MYMEMORY WARNING' not in out.upper():
                return out
        except Exception as e: print(f"[DEBUG] _tr_ru: {e}")
    return s

def _find_app_cand(qn, cc, sd, force=False):
    qs = [qn]
    base_q = sd.strip_ed(qn)
    if base_q and base_q.lower() != qn.lower(): qs.append(base_q)
    for sq in qs:
        for reg in _regs(cc):
            sr = search_raw(sq, reg, force)
            if not sr.get('ok'): continue
            cand = sd.pick_main(json.loads(sr.get('raw', '{}')).get('items', []), sq)
            if cand and sd.is_good_match(cand.get('name', ''), sq):
                return cand, sr.get('cc', reg), bool(sr.get('fallback'))
    return None, cc, False

def get_all_cached_revs():
    with _LOCK:
        _c_get('_init')
        now, out = time.time(), {}
        for k, v in (_MEM or {}).items():
            if k.startswith('rv:') and isinstance(v, dict) and now - v.get('ts', 0) < 1209600:
                val = dict(v.get('val') or {})
                if _MEM.get('pin:' + k[3:]): val['pinned'] = True
                out[k[3:]] = val
        return {'revs': out, 'fx': _get_fx()}

def purge_revs(kind='red'):
    with _LOCK:
        _c_get('_init')
        if not isinstance(_MEM, dict): return {'ok': True, 'cnt': 0}
        del_k = []
        if kind == 'green':
            pins = [k[4:] for k in _MEM if k.startswith('pin:')]
            for nk in pins:
                _MEM.pop('pin:' + nk, None)
                if 'rv:' + nk in _MEM: del_k.append('rv:' + nk)
                for sk in [x for x in _MEM if x.startswith(('m:', 's:')) and x.endswith(':' + nk)]: _MEM.pop(sk, None)
            for k in del_k: _MEM.pop(k, None)
            if pins or del_k: flush_all(True)
            return {'ok': True, 'cnt': len(pins)}
        for k, v in _MEM.items():
            if not k.startswith('rv:') or not isinstance(v, dict): continue
            nk = k[3:]
            if _MEM.get('pin:' + nk): continue
            ok = bool((v.get('val') or {}).get('ok'))
            if (kind == 'red' and not ok) or (kind == 'blue' and ok): del_k.append(k)
        for k in del_k:
            _MEM.pop(k, None)
            if kind == 'red':
                nk = k[3:]
                for sk in [x for x in _MEM if x.startswith('s:') and x.endswith(':' + nk)]: _MEM.pop(sk, None)
        if del_k: flush_all(True)
        return {'ok': True, 'cnt': len(del_k)}

def search_raw(q, cc='RU', force=False):
    qn, cc = q.strip(), _cc(cc)
    lng = 'russian' if _has_cyr(qn) else 'english'
    ck = f"s:{cc}:{lng}:{qn.lower()}"
    if not qn: return {'ok': False, 'cc': cc, 'raw': ''}
    if not force:
        with _LOCK:
            if hit := _c_get(ck): return {**hit, 'ms': 0, 'cached': True}
    t0, last = time.time(), None
    for reg in _regs(cc):
        url = f"https://{DOM}/api/storesearch/?term={quote(qn)}&l={lng}&cc={reg}"
        try:
            data = _get_json(url, 8); raw = json.dumps(data, ensure_ascii=False)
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
    best = None
    for reg in _regs(cc):
        try:
            obj = _get_json(f"https://{DOM}/api/appdetails?appids={aid}&l=russian&cc={reg}", 8).get(aid, {})
            if obj.get('success') and obj.get('data'):
                dt = obj['data']
                if not best:
                    best = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'data': dt}
                elif not _good_ru_desc(best['data']) and _good_ru_desc(dt):
                    for fld in ('short_description', 'about_the_game', 'detailed_description', 'genres'):
                        if dt.get(fld): best['data'][fld] = dt[fld]
                if _good_ru_desc(best['data']):
                    break
        except Exception as e: print(f"[DEBUG] app_details: {e}")
    if best:
        if not _has_cyr(best['data'].get('short_description', '')):
            best['data']['short_description'] = _tr_ru(best['data'].get('short_description', ''))
        with _LOCK: _c_set(ck, best)
        return {**best, 'fx': _get_fx()}
    return {'ok': False, 'error': 'Нет данных'}

def quick_rev(q, cc='RU', mode='vis'):
    qn, sd = q.strip(), _sd(); nk = sd.norm_q(qn)
    if not nk: return {'ok': False, 'cached': True}
    with _LOCK:
        pin = _c_get(f"pin:{nk}", 31536000)
        if not pin and (hit := _c_get(f"rv:{nk}", 1209600)) is not None: return {**hit, 'cached': True}
    cap = 30 if mode == 'idle' else 120
    if rate_stat()['used'] >= cap: return {'ok': False, 'cached': True, 'cap': True}
    aid = pin.get('id') if isinstance(pin, dict) else None
    if not aid:
        cand, _, _ = _find_app_cand(qn, 'US', sd, False)
        if not cand:
            with _LOCK: _c_set(f"rv:{nk}", {'ok': False})
            return {'ok': False, 'cached': False}
        aid = cand['id']
    revs = sd.fetch_reviews(aid, DOM, _get_json, only_all=True)
    val = {'ok': True, 'id': aid, 'all': revs.get('all'), 'soon': bool(revs.get('soon')), 'pinned': bool(pin)}
    with _LOCK: _c_set(f"rv:{nk}", val)
    return {**val, 'cached': False}

def main_game_card(q, cc='RU', force=False, pin_id=''):
    qn, cc, sd = q.strip(), _cc(cc), _sd(); nk = sd.norm_q(qn); ck = f"m:{cc}:{nk}"
    if not qn: return {'ok': False, 'error': 'Пустой запрос'}
    new_pid = ''.join(c for c in str(pin_id or '') if c.isdigit())
    if new_pid:
        with _LOCK: _c_set(f"pin:{nk}", {'id': int(new_pid)})
    if not force and not new_pid:
        with _LOCK:
            if hit := _c_get(ck): return {**hit, 'fx': _get_fx(), 'ms': 0, 'cached': True}
    pid = new_pid
    if not pid:
        with _LOCK:
            pin = _c_get(f"pin:{nk}", 31536000)
            if isinstance(pin, dict) and pin.get('id'): pid = str(pin['id'])
    t0, pick, used_cc, is_fb = time.time(), None, cc, False
    if pid:
        pick, used_cc = {'id': int(pid)}, cc
    else:
        pick, used_cc, is_fb = _find_app_cand(qn, cc, sd, force)
    if not pick:
        with _LOCK: _c_set(f"rv:{nk}", {'ok': False})
        return {'ok': False, 'error': f"Игра «{qn}» не найдена в Steam"}
    det = app_details(pick['id'], used_cc, force)
    if not det.get('ok'): return {'ok': False, 'error': det.get('error', 'Нет карточки')}
    sp = sd.fetch_store_page(pick['id'], DOM)
    revs = {'all': sp['rev']} if sp.get('rev') else {}
    tags = sp.get('tags') or [g.get('description', '') for g in (det['data'].get('genres') or []) if g.get('description')][:6]
    is_pin = bool(pid)
    res = {'ok': True, 'cc': det['cc'], 'fallback': is_fb or det.get('fallback', False), 'pinned': is_pin, 'soon': bool(sp.get('soon')), 'data': det['data'], 'reviews': revs, 'tags': tags}
    with _LOCK:
        _c_set(ck, res)
        _c_set(f"rv:{nk}", {'ok': True, 'id': pick['id'], 'all': revs.get('all'), 'soon': bool(sp.get('soon')), 'pinned': is_pin})
    return {**res, 'fx': _get_fx(), 'ms': int((time.time()-t0)*1000), 'cached': False}
# === END BLOCK: api ===

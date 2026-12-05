# BUILD: v2.0-main-game-reviews-and-tags | DATE: 2026-12-05 17:05 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_3_v20_fetches_single_main_game_with_reviews_and_tags_u8) — Filters out DLCs to fetch one main game with Russian/global review summaries and translated user tags

# === BLOCK: cache ===
import json, os, threading, time
from importlib.util import spec_from_file_location, module_from_spec
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_FP = os.path.join(BASE, 'local_data', 'steam_cache.json')
DOM = "store" + "." + "steampowered" + "." + "com"
_LOCK, _LAST_TS, _MEM = threading.Lock(), 0.0, None

def _sd():
    sp = spec_from_file_location("sd3", os.path.join(BASE, "3_steam_dict.py"))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

def _c_get(k, ttl=604800):
    global _MEM
    if _MEM is None:
        try:
            if os.path.exists(CACHE_FP): _MEM = json.load(open(CACHE_FP, encoding='utf-8'))
        except Exception: pass
        if not isinstance(_MEM, dict): _MEM = {}
    v = _MEM.get(k)
    return v['val'] if v and time.time() - v.get('ts', 0) < ttl else None

def _c_set(k, val):
    _c_get(k); _MEM[k] = {'ts': time.time(), 'val': val}
    try: os.makedirs(os.path.dirname(CACHE_FP), exist_ok=True); json.dump(_MEM, open(CACHE_FP, 'w', encoding='utf-8'), ensure_ascii=False)
    except Exception: pass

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
            _c_set('fx_rub', rates); return rates
    except Exception: return (_MEM or {}).get('fx_rub', {}).get('val') or rates

def _get_json(url, timeout=10):
    global _LAST_TS
    w = 1.1 - (time.time() - _LAST_TS)
    if w > 0: time.sleep(w)
    _LAST_TS = time.time()
    with urlopen(Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8', errors='replace'))
# === END BLOCK: cache ===

# === BLOCK: api ===
_cc = lambda c: c if c in ('RU', 'US', 'KZ') else 'RU'
_regs = lambda c: [c] if c in ('US', 'KZ') else ['RU', 'US', 'KZ']

def _fetch_reviews(aid, spy_pn=None, rec=0):
    out, sd = {}, _sd()
    for lang, k in (('russian', 'ru'), ('all', 'all')):
        try:
            qs = _get_json(f"https://{DOM}/appreviews/{aid}?json=1&language={lang}&purchase_type=all&num_per_page=1", 8).get('query_summary', {})
            d, tot, pos = qs.get('review_score_desc', ''), qs.get('total_reviews', 0), qs.get('total_positive', 0)
            if tot: out[k] = {'desc': sd.REV_RU.get(d, d), 'total': tot, 'pct': round(pos * 100 / tot)}
        except Exception: pass
    if not out.get('all') and spy_pn and (spy_pn[0] + spy_pn[1]) > 0:
        tot = spy_pn[0] + spy_pn[1]; pct = round(spy_pn[0] * 100 / tot)
        out['all'] = {'desc': sd.tier_ru(tot, pct), 'total': tot, 'pct': pct}
    elif not out.get('all') and rec: out['all'] = {'desc': 'Рекомендуют', 'total': rec, 'pct': 0}
    return out

def _fetch_spy(aid, genres):
    sd, gl = _sd(), [g.get('description', '') for g in (genres or []) if g.get('description')][:6]
    try:
        obj = _get_json("https://" + "steamspy" + ".com/api.php?request=appdetails&appid=" + str(aid), 7)
        td, pos, neg = obj.get('tags', {}), int(obj.get('positive') or 0), int(obj.get('negative') or 0)
        tags = [sd.TAG_RU.get(k, k) for k in list(td.keys())[:8]] if isinstance(td, dict) and td else []
        if tags or pos or neg: return (tags or gl), (pos, neg)
    except Exception: pass
    return gl, None

def search_raw(q, cc='RU', force=False):
    qn, cc = q.strip(), _cc(cc); ck = f"s:{cc}:{qn.lower()}"
    if not qn: return {'ok': False, 'cc': cc, 'raw': ''}
    with _LOCK:
        if not force and (hit := _c_get(ck)): return {**hit, 'ms': 0, 'cached': True}
        t0, last = time.time(), None
        for reg in _regs(cc):
            url = f"https://{DOM}/api/storesearch/?term={quote(qn)}&l=russian&cc={reg}"
            try:
                data = _get_json(url, 12); raw = json.dumps(data, ensure_ascii=False)
                last = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'url': url, 'code': 200, 'ms': int((time.time()-t0)*1000), 'raw': raw}
                if data.get('items'): _c_set(ck, last); return last
            except Exception as e: last = {'ok': False, 'cc': reg, 'fallback': False, 'url': url, 'code': getattr(e, 'code', 0), 'ms': int((time.time()-t0)*1000), 'raw': str(e)}
        return last or {'ok': False, 'cc': cc, 'raw': ''}

def app_details(appid, cc='RU', force=False):
    aid, cc = ''.join(c for c in str(appid) if c.isdigit()), _cc(cc); ck = f"a:{cc}:{aid}"
    if not aid: return {'ok': False, 'error': 'Bad ID'}
    with _LOCK:
        if not force and (hit := _c_get(ck)): return {**hit, 'fx': _get_fx(), 'cached': True}
        for reg in _regs(cc):
            try:
                obj = _get_json(f"https://{DOM}/api/appdetails?appids={aid}&l=russian&cc={reg}", 12).get(aid, {})
                if obj.get('success') and obj.get('data'):
                    res = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'data': obj['data']}; _c_set(ck, res); return {**res, 'fx': _get_fx()}
            except Exception: pass
        return {'ok': False, 'error': 'Нет данных'}

def main_game_card(q, cc='RU', force=False):
    qn, cc, sd = q.strip(), _cc(cc), _sd(); ck = f"m10:{cc}:{qn.lower()}"
    if not qn: return {'ok': False, 'error': 'Пусто'}
    with _LOCK:
        if not force and (hit := _c_get(ck)): return {**hit, 'fx': _get_fx(), 'ms': 0, 'cached': True}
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
    with _LOCK:
        tags, spy_pn = _fetch_spy(aid, d.get('genres')); revs = _fetch_reviews(aid, spy_pn, rec)
        res = {'ok': True, 'cc': det.get('cc', cc), 'fallback': bool(is_fb or det.get('fallback')), 'ms': int((time.time()-t0)*1000), 'data': d, 'reviews': revs, 'tags': tags}
        _c_set(ck, res); _c_set(f"rv:{sd.norm_q(qn)}", {'ok': True, 'id': aid, 'all': revs.get('all'), 'ru': revs.get('ru')})
        return {**res, 'fx': _get_fx()}
# === END BLOCK: api ===

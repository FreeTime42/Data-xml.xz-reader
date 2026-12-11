# BUILD: v2.3-restore-v20-structure-with-working-bg-worker | DATE: 2026-12-08 00:08
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_3_v23_restores_v20_paths_and_main_game_card_with_bg_worker_u8) — Restores cache block and api block markers in 3_steam.py

# === BLOCK: cache ===
# BUILD: v2.4-flush-cache-and-rate-every-15s-compact | DATE: 2026-12-10 15:48
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_3_v24_flushes_cache_and_rate_every_15s_compact_u8) — Lowers auto-flush interval for steam_cache.json and steam_rate.json to 15s with atomic .tmp writes while keeping 3_steam.py under 16.50 KB

import atexit, ctypes, json, os, re, sys, threading, time
from importlib.util import spec_from_file_location, module_from_spec
from urllib.parse import quote
from urllib.request import Request, urlopen

BASE = os.path.dirname(os.path.abspath(__file__))
CACHE_FP = os.path.join(BASE, 'local_data', 'steam_cache.json')
RATE_FP = os.path.join(BASE, 'local_data', 'steam_rate.json')
DOM = "store" + "." + "steampowered" + "." + "com"
_LOCK, _LAST_TS, _MEM = threading.RLock(), 0.0, None
_SD_MOD, _DIRTY, _LAST_FLUSH, _RATE_ST, _RATE_DIRTY, _LAST_RFLUSH = None, False, 0.0, None, False, 0.0
_BG_STARTED, _BG_Q = False, None
_STM_HDR = {'User-Agent': 'Mozilla/5.0', 'Cookie': 'birthtime=283993201; lastagecheckage=1-0-1979; wants_mature_content=1'}

def _sd():
    global _SD_MOD
    if _SD_MOD is None:
        sp = spec_from_file_location("sd3", os.path.join(BASE, "3_steam_dict.py"))
        m = module_from_spec(sp); sys.modules["sd3"] = m; sp.loader.exec_module(m); _SD_MOD = m
    return _SD_MOD

def _write_atom(fp, obj, ascii_ok=False):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=ascii_ok)
    os.replace(tmp, fp)

def flush_all(force=False):
    global _DIRTY, _LAST_FLUSH, _RATE_DIRTY, _LAST_RFLUSH
    with _LOCK:
        now = time.time()
        if _DIRTY and _MEM is not None and (force or now - _LAST_FLUSH >= 15.0):
            try: _write_atom(CACHE_FP, _MEM, False); _DIRTY, _LAST_FLUSH = False, now
            except Exception as e: print(f"[ERR] flush_all: {e}")
        if _RATE_DIRTY and _RATE_ST is not None and (force or now - _LAST_RFLUSH >= 15.0):
            try: _write_atom(RATE_FP, _RATE_ST, True); _RATE_DIRTY, _LAST_RFLUSH = False, now
            except Exception as e: print(f"[ERR] flush_all rate: {e}")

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
    global _RATE_ST, _RATE_DIRTY
    try: _sd()
    except Exception: pass
    with _LOCK:
        now = time.time(); _c_get('_init')
        if _RATE_ST is None:
            d = json.load(open(RATE_FP, encoding='utf-8')) if os.path.exists(RATE_FP) else None
            _RATE_ST = {'hp': round(float(d.get('hp', 200.0)), 2), 'ts': round(float(d.get('ts', now)), 2)} if isinstance(d, dict) and 'hp' in d else {'hp': 200.0, 'ts': round(now, 2)}
        dt = max(0.0, now - _RATE_ST['ts'])
        _RATE_ST['hp'] = round(min(200.0, max(15.0, _RATE_ST['hp'] + dt * (185.0 / 300.0))), 2)
        _RATE_ST['ts'] = round(now, 2)
        if add_hit:
            _RATE_ST['hp'] = round(max(15.0, _RATE_ST['hp'] - 1.0), 2)
            _RATE_DIRTY = True; flush_all(False)
        hp_int = int(round(_RATE_ST['hp']))
        saved = sum(1 for k, v in (_MEM or {}).items() if k.startswith('rv:') and isinstance(v, dict) and (v.get('val') or {}).get('ok'))
        return {'used': round(max(0.0, 200.0 - _RATE_ST['hp']), 2), 'rem': hp_int, 'hp': _RATE_ST['hp'], 'bg_cap': 10, 'max': 200, 'min': 15, 'saved': saved}

def _get_fx():
    if hit := _c_get('fx_rub', 86400): return hit
    rates = {'RUB': 1.0, 'KZT': 0.19, 'USD': 95.0, 'EUR': 102.0}
    try:
        val = json.loads(urlopen(Request("https://cbr-xml-daily.ru", headers={'User-Agent': 'Mozilla/5.0'}), timeout=5).read().decode('utf-8')).get('Valute', {})
        for cur in ('KZT', 'USD', 'EUR'):
            if cur in val: rates[cur] = round(val[cur]['Value'] / val[cur]['Nominal'], 6)
        _c_set('fx_rub', rates); flush_all(True); return rates
    except Exception: return (_MEM or {}).get('fx_rub', {}).get('val') or rates

def _get_json(url, timeout=10):
    global _LAST_TS
    if (w := 0.28 - (time.time() - _LAST_TS)) > 0: time.sleep(w)
    _LAST_TS = time.time()
    if DOM in url: rate_stat(True)
    with urlopen(Request(url, headers=_STM_HDR), timeout=timeout) as r:
        return json.loads(r.read().decode('utf-8', errors='replace'))
# === END BLOCK: cache ===

# === BLOCK: api_core ===
# BUILD: v3.0-propagate-search-net-err-flag | DATE: 2026-12-11 08:47
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_3_v30_propagates_search_net_err_flag_u8) — Returns 4-tuple (cand, cc, fallback, net_err) from _find_app_cand when all storesearch attempts fail due to network errors

_cc = lambda c: c if c in ('RU', 'US', 'KZ') else 'RU'
_regs = lambda c: [c] if c in ('US', 'KZ') else ['RU', 'US', 'KZ']
_has_cyr = lambda s: any('а' <= c <= 'я' or 'А' <= c <= 'Я' or c in 'ёЁ' for c in (s or ''))
_good_ru_desc = lambda d: _has_cyr(d.get('short_description', '')) and len((d.get('short_description') or '').strip()) >= 25
_STM_XZ_IDX, _STM_NORM_FN, _VAULT_HYDRATED = None, None, False

def _local_stm_idx():
    global _STM_XZ_IDX, _STM_NORM_FN
    if _STM_XZ_IDX is None:
        idx, nfn, xz_fp = {}, None, os.path.join(BASE, 'local_data', 'data', 'steam_clean.txt.xz')
        try:
            sp = spec_from_file_location("stm_cln3", os.path.join(BASE, "3_steam_clean.py"))
            mc = module_from_spec(sp); sp.loader.exec_module(mc)
            nfn = getattr(mc, 'norm_steam_key', None)
            if os.path.exists(xz_fp): idx = mc.load_steam_index(xz_fp) or {}
            sd = _sd()
            for aid_i, snm in list(idx.values()):
                nk2 = sd.norm_q(snm)
                if nk2 and nk2 not in idx: idx[nk2] = (aid_i, snm)
        except Exception as e:
            print(f"[DEBUG] _local_stm_idx: {e}")
        _STM_XZ_IDX, _STM_NORM_FN = idx, nfn or (lambda s: re.sub(r'[^a-zа-яё0-9]+', '', (s or '').lower()))
    return _STM_XZ_IDX

def _tr_ru(txt):
    s = " ".join((txt or '').split())
    if not s or _has_cyr(s): return s
    for u, parse in [
        ("https://" + "https://googleapis.com" + quote(s[:900]), lambda d: "".join(p[0] for p in (d[0] or []) if p and p[0])),
        ("https://" + "api.mymemory.translated.net/get?langpair=en|ru&q=" + quote(s[:480]), lambda d: (d.get('responseData') or {}).get('translatedText', '')),
    ]:
        try:
            out = parse(json.loads(urlopen(Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=2.5).read().decode('utf-8', errors='replace'))).strip()
            if out and _has_cyr(out) and 'MYMEMORY WARNING' not in out.upper(): return out
        except Exception: pass
    return s

def _find_app_cand(qn, cc, sd, force=False):
    qs, seen_l = [], set()
    def _add_q(v):
        v = " ".join((v or '').split()).strip()
        if len(v) >= 2 and v.lower() not in seen_l:
            seen_l.add(v.lower()); qs.append(v)
    _add_q(qn); _add_q(sd.strip_ed(qn))
    for qx in list(qs):
        if ':' in qx and len(qx.split(':', 1)[0].strip()) >= 5: _add_q(qx.split(':', 1)[0])
        if re.search(r'\band\b', qx, re.I): _add_q(re.sub(r'\band\b', '&', qx, flags=re.I))
        if re.search(r'(?:\band\b|&)', qx, re.I): _add_q(re.sub(r'(?:\band\b|&)', ' ', qx, flags=re.I))
    wds = [w for w in sd.strip_ed(qn).split() if w.lower() not in ('the', 'a', 'an', 'of', 'for', 'in', 'to', 'and', '&')]
    if len(wds) >= 4: _add_q(" ".join(wds[:3]))
    if not force and (lidx := _local_stm_idx()):
        for sq in qs:
            for fn in (_STM_NORM_FN, sd.norm_q):
                if (sk := fn(sq)) in lidx:
                    aid, snm = lidx[sk]
                    return {'id': int(aid), 'name': snm}, cc, False, False
    any_http_ok = False
    for sq in qs:
        for reg in _regs(cc):
            sr = search_raw(sq, reg, force)
            if not sr.get('ok'): continue
            any_http_ok = True
            cand = sd.pick_main(json.loads(sr.get('raw', '{}')).get('items', []), qn)
            if cand and sd.is_good_match(cand.get('name', ''), qn):
                return cand, sr.get('cc', reg), bool(sr.get('fallback')), False
    return None, cc, False, bool(qs) and not any_http_ok

def get_all_cached_revs():
    global _VAULT_HYDRATED
    if not _VAULT_HYDRATED:
        _VAULT_HYDRATED = True
        try: _sv().vault_preload_all_revs(sys.modules[__name__])
        except Exception as e: print(f"[DEBUG] vault_preload: {e}")
    with _LOCK:
        _c_get('_init'); now, out = time.time(), {}
        for k, v in (_MEM or {}).items():
            if k.startswith('rv:') and isinstance(v, dict) and now - v.get('ts', 0) < 1209600:
                nk = k[3:]; val = dict(v.get('val') or {})
                if _MEM.get('pin:' + nk): val['pinned'] = True
                if not val.get('tags'):
                    for mk in (f"m:RU:{nk}", f"m:US:{nk}", f"m:KZ:{nk}"):
                        mv = (_MEM.get(mk) or {}).get('val') or {}
                        if mv.get('tags'): val['tags'] = mv['tags'][:10]; break
                out[nk] = val
        return {'revs': out, 'fx': _get_fx()}

def purge_revs(kind='red'):
    global _BG_Q, _VAULT_HYDRATED
    with _LOCK:
        _BG_Q = None; _c_get('_init')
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
        if kind == 'blue': _VAULT_HYDRATED = False
        if del_k: flush_all(True)
        return {'ok': True, 'cnt': len(del_k)}
# === END BLOCK: api_core ===

# === BLOCK: api_cards ===
# BUILD: v3.0-intercept-outgoing-empty-search-command | DATE: 2026-12-10 20:17
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_3_v30_intercepts_outgoing_empty_search_command_u8) — Intercepts exact outgoing storesearch command (reg:lng:term) via steam_empty_archive.py so confirmed HTTP 200 empty commands are never re-sent

_SV_MOD, _EA_MOD = None, None
def _sv():
    global _SV_MOD
    if _SV_MOD is None:
        sp = spec_from_file_location("sv3", os.path.join(BASE, "3_steam_vault.py"))
        m = module_from_spec(sp); sys.modules["sv3"] = m; sp.loader.exec_module(m); _SV_MOD = m
    return _SV_MOD

def _ea():
    global _EA_MOD
    if _EA_MOD is None:
        sp = spec_from_file_location("ea3", os.path.join(BASE, "steam_empty_archive.py"))
        m = module_from_spec(sp); sys.modules["ea3"] = m; sp.loader.exec_module(m); _EA_MOD = m
    return _EA_MOD

def search_raw(q, cc='RU', force=False):
    qn, cc = q.strip(), _cc(cc); lng = 'russian' if _has_cyr(qn) else 'english'; ck = f"s:{cc}:{lng}:{qn.lower()}"
    if not qn: return {'ok': False, 'cc': cc, 'raw': ''}
    if not force:
        with _LOCK:
            if hit := _c_get(ck): return {**hit, 'ms': 0, 'cached': True}
    t0, last, ea = time.time(), None, _ea()
    for reg in _regs(cc):
        url = f"https://{DOM}/api/storesearch/?term={quote(qn)}&l={lng}&cc={reg}"
        cmd_k = f"{reg}:{lng}:{qn.lower()}"
        if not force and ea.is_known_empty(cmd_k):
            last = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'url': url, 'code': 200, 'ms': 0, 'raw': '{"total":0,"items":[]}', 'cached': True}
            continue
        try:
            data = _get_json(url, 8); raw = json.dumps(data, ensure_ascii=False)
            last = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'url': url, 'code': 200, 'ms': int((time.time()-t0)*1000), 'raw': raw}
            if data.get('items'):
                ea.remove_empty_query(cmd_k)
                with _LOCK: _c_set(ck, last)
                return last
            ea.record_empty_query(cmd_k, source='storesearch', cc=reg, raw_query=qn)
        except Exception as e:
            last = {'ok': False, 'cc': reg, 'fallback': False, 'url': url, 'code': getattr(e, 'code', 0), 'ms': int((time.time()-t0)*1000), 'raw': str(e)}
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
                if not best: best = {'ok': True, 'cc': reg, 'fallback': reg != cc, 'data': dt}
                elif not _good_ru_desc(best['data']) and _good_ru_desc(dt):
                    for fld in ('short_description', 'about_the_game', 'detailed_description', 'genres'):
                        if dt.get(fld): best['data'][fld] = dt[fld]
                if _good_ru_desc(best['data']): break
        except Exception: pass
    if best:
        if not _has_cyr(best['data'].get('short_description', '')): best['data']['short_description'] = _tr_ru(best['data'].get('short_description', ''))
        with _LOCK: _c_set(ck, best)
        return {**best, 'fx': _get_fx()}
    return {'ok': False, 'error': 'Нет данных'}

def quick_rev(q, cc='RU', mode='vis'):
    return _sv().vault_quick_rev(globals(), q, cc, mode)

def main_game_card(q, cc='RU', force=False, pin_id=''):
    return _sv().vault_main_card(globals(), q, cc, force, pin_id)

def _build_bg_queue():
    return []
# === END BLOCK: api_cards ===

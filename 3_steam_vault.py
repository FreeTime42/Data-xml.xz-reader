# BUILD: v2.2-split-blocks-and-guard-network-error | DATE: 2026-12-11 08:50
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_vault_3_v22_splits_blocks_and_guards_net_error_u8) — Marks core and sync blocks in 3_steam_vault.py and skips writing empty records when fetch_store_page returns err=True

import glob, json, os, time
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
_DOM_DEF = "store" + "." + "steampowered" + "." + "com"
_FX_DEF = {'RUB': 1.0, 'KZT': 0.19, 'USD': 95.0, 'EUR': 102.0}

_sp_io = spec_from_file_location("sv_io3", os.path.join(BASE, "3_steam_vault_io.py"))
_io = module_from_spec(_sp_io)
_sp_io.loader.exec_module(_io)

VAULT_DIR = _io.VAULT_DIR
vault_get_rev = _io.vault_get_rev
vault_set_rev = _io.vault_set_rev
vault_get_card = _io.vault_get_card
vault_set_card = _io.vault_set_card

def _g(st3, k, d=None):
    return st3.get(k, d) if isinstance(st3, dict) else getattr(st3, k, d)

def _safe_fx(st3):
    fn = _g(st3, '_get_fx')
    val = fn() if callable(fn) else None
    return val if isinstance(val, dict) else dict(_FX_DEF)

def _resolve_aid(st3, qn, sd):
    fn_idx = _g(st3, '_local_stm_idx')
    if callable(fn_idx) and (lidx := fn_idx()):
        fns = [f for f in (_g(st3, '_STM_NORM_FN'), getattr(sd, 'norm_q', None)) if callable(f)]
        for sq in (qn, sd.strip_ed(qn)):
            for fn in fns:
                if (sk := fn(sq)) and sk in lidx: return int(lidx[sk][0])
    return 0

def _is_empty_blue(val):
    return isinstance(val, dict) and val.get('ok') and not val.get('all') and not val.get('tags') and not val.get('soon')

# === BLOCK: core ===
# BUILD: v2.4-guard-quick-rev-on-search-net-err | DATE: 2026-12-11 08:48
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_vault_3_v24_guards_quick_rev_on_search_net_err_u8) — Prevents recording red ok=False entries when _find_app_cand reports network failure

def vault_preload_all_revs(st3):
    if not os.path.exists(VAULT_DIR): return 0
    sd, xz_names, added = _g(st3, '_sd')(), _io.get_xz_names(), 0
    with _g(st3, '_LOCK'):
        _g(st3, '_c_get')('_init')
        mem = _g(st3, '_MEM')
        if not isinstance(mem, dict): return 0
        for fp in glob.glob(os.path.join(VAULT_DIR, '*_rev.json')):
            try: d = json.load(open(fp, encoding='utf-8'))
            except Exception: continue
            if not isinstance(d, dict): continue
            for aid_s, val in d.items():
                if aid_s == '_meta' or not isinstance(val, dict) or not val.get('ok') or _is_empty_blue(val): continue
                aid_i = int(aid_s) if aid_s.isdigit() else 0
                nm = val.get('name') or xz_names.get(aid_i, '')
                if not nm or not (nk := sd.norm_q(nm)) or f"rv:{nk}" in mem: continue
                mem[f"rv:{nk}"] = {'ts': int(val.get('ts') or time.time()), 'val': {**val, 'ok': True, 'id': aid_i}}
                added += 1
        if added:
            if isinstance(st3, dict): st3['_DIRTY'] = True
            else: st3._DIRTY = True
            _g(st3, 'flush_all')(True)
            print(f"[VAULT] Подхвачено из постоянного хранилища: {added} оценок (0 HP)", flush=True)
    return added

def vault_quick_rev(st3, q, cc='RU', mode='vis'):
    qn, sd, dom = q.strip(), _g(st3, '_sd')(), _g(st3, 'DOM', _DOM_DEF)
    lock, c_get, c_set = _g(st3, '_LOCK'), _g(st3, '_c_get'), _g(st3, '_c_set')
    if not (nk := sd.norm_q(qn)): return {'ok': False, 'cached': True}
    with lock:
        pin, hit = c_get(f"pin:{nk}", 31536000), c_get(f"rv:{nk}", 1209600)
        if not pin and hit is not None and not _is_empty_blue(hit) and (not hit.get('ok') or 'tags' in hit):
            return {**hit, 'cached': True}
    aid = (pin.get('id') if isinstance(pin, dict) else None) or (hit.get('id') if isinstance(hit, dict) else None) or _resolve_aid(st3, qn, sd)
    if aid and (v_rev := vault_get_rev(aid)) and not _is_empty_blue(v_rev):
        val = {**v_rev, 'ok': True, 'id': int(aid), 'pinned': bool(pin)}
        with lock: c_set(f"rv:{nk}", val)
        return {**val, 'cached': True}
    if hasattr(sd, 'notify_user_activity'): sd.notify_user_activity(2, 2.5)
    if _g(st3, 'rate_stat')()['used'] >= (5 if mode == 'idle' else 120):
        return {**hit, 'cached': True} if hit else {'ok': False, 'cached': True, 'cap': True}
    if not aid:
        res_f = _g(st3, '_find_app_cand')(qn, 'US', sd, False)
        cand, net_err = res_f[0], (res_f[3] if len(res_f) > 3 else False)
        if net_err:
            return {'ok': False, 'net_err': True, 'cached': False}
        if not cand:
            with lock: c_set(f"rv:{nk}", {'ok': False})
            return {'ok': False, 'cached': False}
        aid = cand['id']
        if (v_rev := vault_get_rev(aid)) and not _is_empty_blue(v_rev):
            val = {**v_rev, 'ok': True, 'id': int(aid), 'pinned': bool(pin)}
            with lock: c_set(f"rv:{nk}", val)
            return {**val, 'cached': True}
    sp = sd.fetch_store_page(aid, dom) or {}
    if sp.get('err'):
        return {'ok': False, 'net_err': True, 'cached': False}
    val = {'ok': True, 'id': int(aid), 'name': qn, 'all': sp.get('rev') or (hit or {}).get('all'), 'tags': (sp.get('tags') or [])[:10], 'soon': bool(sp.get('soon')), 'pinned': bool(pin)}
    with lock: c_set(f"rv:{nk}", val)
    vault_set_rev(aid, val)
    return {**val, 'cached': False}
# === END BLOCK: core ===

# === BLOCK: sync ===
# BUILD: v2.5-unpack-search-net-err-in-main-card | DATE: 2026-12-11 08:47
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_vault_3_v25_unpacks_search_net_err_in_main_card_u8) — Unpacks 4-tuple from _find_app_cand in vault_main_card and avoids caching red misses on network failure

def vault_main_card(st3, q, cc='RU', force=False, pin_id=''):
    qn, cc, sd, dom = q.strip(), _g(st3, '_cc')(cc), _g(st3, '_sd')(), _g(st3, 'DOM', _DOM_DEF)
    lock, c_get, c_set = _g(st3, '_LOCK'), _g(st3, '_c_get'), _g(st3, '_c_set')
    nk, ck = sd.norm_q(qn), f"m:{cc}:{sd.norm_q(qn)}"
    if not qn: return {'ok': False, 'error': 'Пустой запрос'}
    if hasattr(sd, 'notify_user_activity'): sd.notify_user_activity(1, 5.0)
    new_pid = ''.join(c for c in str(pin_id or '') if c.isdigit())
    if new_pid:
        with lock: c_set(f"pin:{nk}", {'id': int(new_pid)})
    if not force and not new_pid:
        with lock:
            if isinstance(hit := c_get(ck), dict): return {**hit, 'fx': _safe_fx(st3), 'ms': 0, 'cached': True}
    pid = new_pid
    if not pid:
        with lock:
            pin = c_get(f"pin:{nk}", 31536000)
            if isinstance(pin, dict) and pin.get('id'): pid = str(pin['id'])
    if not pid and not force and (aid0 := _resolve_aid(st3, qn, sd)): pid = str(aid0)
    if pid and not force and (v_card := vault_get_card(pid)):
        res = {**v_card, 'ok': True, 'pinned': bool(new_pid or c_get(f"pin:{nk}", 31536000))}
        with lock:
            c_set(ck, res)
            c_set(f"rv:{nk}", {'ok': True, 'id': int(pid), 'all': (res.get('reviews') or {}).get('all'), 'tags': (res.get('tags') or [])[:10], 'soon': bool(res.get('soon')), 'pinned': res['pinned']})
        return {**res, 'fx': _safe_fx(st3), 'ms': 0, 'cached': True}
    t0, pick, used_cc, is_fb, net_err = time.time(), None, cc, False, False
    if pid: pick, used_cc = {'id': int(pid)}, cc
    else:
        res_f = _g(st3, '_find_app_cand')(qn, cc, sd, force)
        pick, used_cc, is_fb = res_f[0], res_f[1], res_f[2]
        net_err = res_f[3] if len(res_f) > 3 else False
    if net_err:
        return {'ok': False, 'net_err': True, 'error': 'Нет соединения со Steam'}
    if not isinstance(pick, dict) or not pick.get('id'):
        with lock: c_set(f"rv:{nk}", {'ok': False})
        return {'ok': False, 'error': f"Игра «{qn}» не найдена в Steam"}
    if not force and (v_card := vault_get_card(pick['id'])):
        res = {**v_card, 'ok': True, 'pinned': bool(pid)}
        with lock: c_set(ck, res)
        return {**res, 'fx': _safe_fx(st3), 'ms': 0, 'cached': True}
    det = _g(st3, 'app_details')(pick['id'], used_cc, force)
    if not isinstance(det, dict) or not det.get('ok') or not isinstance(det.get('data'), dict):
        return {'ok': False, 'error': (det or {}).get('error', 'Нет карточки')}
    dt = _io.fix_imgs(dict(det['data']))
    sp = sd.fetch_store_page(pick['id'], dom) or {}
    revs = {'all': sp['rev']} if sp.get('rev') else {}
    tags = sp.get('tags') or [g.get('description', '') for g in (dt.get('genres') or []) if isinstance(g, dict) and g.get('description')][:6]
    res = {'ok': True, 'cc': det.get('cc', used_cc), 'fallback': is_fb or bool(det.get('fallback')), 'pinned': bool(pid), 'soon': bool(sp.get('soon')), 'data': dt, 'reviews': revs, 'tags': tags}
    rv_rec = {'ok': True, 'id': int(pick['id']), 'name': dt.get('name') or qn, 'all': revs.get('all'), 'tags': tags[:10], 'soon': bool(sp.get('soon')), 'pinned': bool(pid)}
    with lock:
        c_set(ck, res)
        if not sp.get('err'): c_set(f"rv:{nk}", rv_rec)
    vault_set_card(pick['id'], res)
    if not sp.get('err'): vault_set_rev(pick['id'], rv_rec)
    return {**res, 'fx': _safe_fx(st3), 'ms': int((time.time() - t0) * 1000), 'cached': False}

def sync_vault_from_sources():
    os.makedirs(VAULT_DIR, exist_ok=True)
    step = _io.BUCKET_STEP
    app_names, rev_all, card_all = dict(_io.get_xz_names() or {}), {}, {}
    old_files = glob.glob(os.path.join(VAULT_DIR, '*.json'))
    for fp in old_files:
        try: d = json.load(open(fp, encoding='utf-8'))
        except Exception: continue
        if not isinstance(d, dict): continue
        target = card_all if fp.endswith('_card.json') else rev_all
        for k, v in d.items():
            if k != '_meta' and k.isdigit() and isinstance(v, dict) and not _is_empty_blue(v):
                target[int(k)] = v
                dt_v = v.get('data') if isinstance(v.get('data'), dict) else {}
                app_names.setdefault(int(k), v.get('name') or dt_v.get('name', ''))
    if os.path.exists(_io.CACHE_FP):
        try:
            for k, v in (json.load(open(_io.CACHE_FP, encoding='utf-8')) or {}).items():
                if not isinstance(v, dict): continue
                val = v.get('val') if isinstance(v.get('val'), dict) else v
                ts = int(v.get('ts') or time.time())
                if not isinstance(val, dict) or not val.get('ok') or _is_empty_blue(val): continue
                if k.startswith('rv:') and str(val.get('id', '')).isdigit():
                    aid_i = int(val['id'])
                    rev_all.setdefault(aid_i, {**val, 'ts': ts, 'name': val.get('name') or app_names.get(aid_i, '')})
                    app_names.setdefault(aid_i, rev_all[aid_i]['name'])
                elif k.startswith('m:') and isinstance(val.get('data'), dict) and str(val['data'].get('steam_appid', '')).isdigit():
                    aid_i = int(val['data']['steam_appid'])
                    card_all.setdefault(aid_i, {**val, 'ts': ts})
                    app_names.setdefault(aid_i, val['data'].get('name', ''))
        except Exception: pass
    buckets = {}
    for aid_i in sorted(app_names.keys()): buckets.setdefault(aid_i // step, []).append(aid_i)
    with _io._VLOCK:
        for fp in old_files:
            try: os.remove(fp)
            except OSError: pass
        for b_idx, aids in buckets.items():
            r_b, c_b = {'_meta': ''}, {'_meta': ''}
            for aid_i in aids:
                r_b[str(aid_i)] = rev_all.get(aid_i)
                c_b[str(aid_i)] = card_all.get(aid_i)
            _io.upd_meta(r_b, b_idx, 'rev'); _io.upd_meta(c_b, b_idx, 'card')
            _io.write_json(_io.b_path(b_idx * step, 'rev'), r_b)
            _io.write_json(_io.b_path(b_idx * step, 'card'), c_b)
        _io.clear_b_cache()
    return {'buckets': len(buckets), 'total_ids': len(app_names)}
# === END BLOCK: sync ===

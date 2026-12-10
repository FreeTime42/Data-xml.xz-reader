# BUILD: v1.4-support-globals-dict-in-steam-vault | DATE: 2026-12-10 19:16
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_vault_3_v14_supports_globals_dict_u8) — Adds _g() accessor in 3_steam_vault.py so globals() dict passed from dynamically loaded stm3_live works seamlessly for card opening, selection, and vault hydration

import datetime, glob, json, lzma, os, threading, time

BASE = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE, 'local_data', 'steam_vault')
XZ_FP = os.path.join(BASE, 'local_data', 'data', 'steam_clean.txt.xz')
CACHE_FP = os.path.join(BASE, 'local_data', 'steam_cache.json')
_DOM_DEF = "store" + "." + "steampowered" + "." + "com"
_VLOCK = threading.RLock()
_B_CACHE = {}
_XZ_BY_ID = None

def _g(st3, key, default=None):
    return st3.get(key, default) if isinstance(st3, dict) else getattr(st3, key, default)

def _now_s():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

def _b_path(aid, kind='rev'):
    return os.path.join(VAULT_DIR, f"{int(aid) // 1000}_{kind}.json")

def _write_json(fp, obj):
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    tmp = fp + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, fp)

def _upd_meta(data, b_idx, kind):
    slots = [k for k in data if k != '_meta']
    filled = sum(1 for k in slots if data[k] is not None)
    lbl = 'рейтинги' if kind == 'rev' else 'карточки'
    data['_meta'] = f"Бакет #{b_idx} ({lbl}) | AppID: {b_idx*1000}..{b_idx*1000+999} | Заполнено: {filled} / {len(slots)} | Обновлено: {_now_s()}"

def _load_bucket(b_idx, kind='rev'):
    key = (b_idx, kind)
    if key in _B_CACHE:
        return _B_CACHE[key]
    fp = _b_path(b_idx * 1000, kind)
    data = None
    if os.path.exists(fp):
        try:
            data = json.load(open(fp, encoding='utf-8'))
        except Exception:
            data = None
    if not isinstance(data, dict):
        data = {'_meta': ''}
        _upd_meta(data, b_idx, kind)
    _B_CACHE[key] = data
    return data

def _get_xz_names():
    global _XZ_BY_ID
    if _XZ_BY_ID is not None:
        return _XZ_BY_ID
    mp = {}
    if os.path.exists(XZ_FP):
        try:
            with lzma.open(XZ_FP, 'rt', encoding='utf-8') as f:
                for line in f:
                    if ' | ' in line:
                        a, n = line.rstrip('\r\n').split(' | ', 1)
                        if a.isdigit():
                            mp[int(a)] = n.strip()
        except Exception:
            pass
    _XZ_BY_ID = mp
    return mp

def _resolve_aid(st3, qn, sd):
    fn_idx = _g(st3, '_local_stm_idx')
    if callable(fn_idx) and (lidx := fn_idx()):
        nfn = _g(st3, '_STM_NORM_FN')
        fns = [f for f in (nfn, getattr(sd, 'norm_q', None)) if callable(f)]
        for sq in (qn, sd.strip_ed(qn)):
            for fn in fns:
                sk = fn(sq)
                if sk and sk in lidx:
                    return int(lidx[sk][0])
    return 0

def vault_get_rev(aid):
    with _VLOCK:
        val = _load_bucket(int(aid) // 1000, 'rev').get(str(int(aid)))
        return dict(val) if isinstance(val, dict) else None

def vault_set_rev(aid, val, flush=True):
    aid_i, b_idx = int(aid), int(aid) // 1000
    with _VLOCK:
        d = _load_bucket(b_idx, 'rev')
        rec = dict(val)
        rec.setdefault('ts', int(datetime.datetime.now().timestamp()))
        if not rec.get('name'):
            rec['name'] = _get_xz_names().get(aid_i, '')
        d[str(aid_i)] = rec
        _upd_meta(d, b_idx, 'rev')
        if flush:
            _write_json(_b_path(aid_i, 'rev'), d)

def vault_get_card(aid):
    with _VLOCK:
        val = _load_bucket(int(aid) // 1000, 'card').get(str(int(aid)))
        return dict(val) if isinstance(val, dict) else None

def vault_set_card(aid, val, flush=True):
    aid_i, b_idx = int(aid), int(aid) // 1000
    with _VLOCK:
        d = _load_bucket(b_idx, 'card')
        rec = dict(val)
        rec.setdefault('ts', int(datetime.datetime.now().timestamp()))
        d[str(aid_i)] = rec
        _upd_meta(d, b_idx, 'card')
        if flush:
            _write_json(_b_path(aid_i, 'card'), d)

def vault_preload_all_revs(st3):
    if not os.path.exists(VAULT_DIR):
        return 0
    sd = _g(st3, '_sd')()
    xz_names = _get_xz_names()
    added = 0
    lock = _g(st3, '_LOCK')
    with lock:
        _g(st3, '_c_get')('_init')
        mem = _g(st3, '_MEM')
        if not isinstance(mem, dict):
            return 0
        for fp in glob.glob(os.path.join(VAULT_DIR, '*_rev.json')):
            try:
                d = json.load(open(fp, encoding='utf-8'))
            except Exception:
                continue
            if not isinstance(d, dict):
                continue
            for aid_s, val in d.items():
                if aid_s == '_meta' or not isinstance(val, dict) or not val.get('ok'):
                    continue
                aid_i = int(aid_s) if aid_s.isdigit() else 0
                nm = val.get('name') or xz_names.get(aid_i, '')
                if not nm:
                    continue
                nk = sd.norm_q(nm)
                if not nk or f"rv:{nk}" in mem:
                    continue
                rec = {**val, 'ok': True, 'id': aid_i}
                mem[f"rv:{nk}"] = {'ts': int(val.get('ts') or time.time()), 'val': rec}
                added += 1
        if added:
            if isinstance(st3, dict):
                st3['_DIRTY'] = True
            else:
                st3._DIRTY = True
            _g(st3, 'flush_all')(True)
            print(f"[VAULT] Подхвачено из постоянного хранилища: {added} оценок (0 HP)", flush=True)
    return added

def vault_quick_rev(st3, q, cc='RU', mode='vis'):
    qn, sd = q.strip(), _g(st3, '_sd')()
    dom = _g(st3, 'DOM', _DOM_DEF)
    lock, c_get, c_set = _g(st3, '_LOCK'), _g(st3, '_c_get'), _g(st3, '_c_set')
    nk = sd.norm_q(qn)
    if not nk:
        return {'ok': False, 'cached': True}
    with lock:
        pin = c_get(f"pin:{nk}", 31536000)
        hit = c_get(f"rv:{nk}", 1209600)
        if not pin and hit is not None and (not hit.get('ok') or 'tags' in hit):
            return {**hit, 'cached': True}
    aid = (pin.get('id') if isinstance(pin, dict) else None) or (hit.get('id') if isinstance(hit, dict) else None) or _resolve_aid(st3, qn, sd)
    if aid and (v_rev := vault_get_rev(aid)):
        val = {**v_rev, 'ok': True, 'id': int(aid), 'pinned': bool(pin)}
        with lock:
            c_set(f"rv:{nk}", val)
        return {**val, 'cached': True}
    if hasattr(sd, 'notify_user_activity'):
        sd.notify_user_activity(2, 2.5)
    if _g(st3, 'rate_stat')()['used'] >= (5 if mode == 'idle' else 120):
        return {**hit, 'cached': True} if hit else {'ok': False, 'cached': True, 'cap': True}
    if not aid:
        cand, _, _ = _g(st3, '_find_app_cand')(qn, 'US', sd, False)
        if not cand:
            with lock:
                c_set(f"rv:{nk}", {'ok': False})
            return {'ok': False, 'cached': False}
        aid = cand['id']
        if v_rev := vault_get_rev(aid):
            val = {**v_rev, 'ok': True, 'id': int(aid), 'pinned': bool(pin)}
            with lock:
                c_set(f"rv:{nk}", val)
            return {**val, 'cached': True}
    sp = sd.fetch_store_page(aid, dom)
    val = {'ok': True, 'id': int(aid), 'name': qn, 'all': sp.get('rev') or (hit or {}).get('all'), 'tags': (sp.get('tags') or [])[:10], 'soon': bool(sp.get('soon')), 'pinned': bool(pin)}
    with lock:
        c_set(f"rv:{nk}", val)
    vault_set_rev(aid, val)
    return {**val, 'cached': False}

def vault_main_card(st3, q, cc='RU', force=False, pin_id=''):
    qn, cc, sd = q.strip(), _g(st3, '_cc')(cc), _g(st3, '_sd')()
    dom = _g(st3, 'DOM', _DOM_DEF)
    lock, c_get, c_set, get_fx = _g(st3, '_LOCK'), _g(st3, '_c_get'), _g(st3, '_c_set'), _g(st3, '_get_fx')
    nk = sd.norm_q(qn)
    ck = f"m:{cc}:{nk}"
    if not qn:
        return {'ok': False, 'error': 'Пустой запрос'}
    if hasattr(sd, 'notify_user_activity'):
        sd.notify_user_activity(1, 5.0)
    new_pid = ''.join(c for c in str(pin_id or '') if c.isdigit())
    if new_pid:
        with lock:
            c_set(f"pin:{nk}", {'id': int(new_pid)})
    if not force and not new_pid:
        with lock:
            if hit := c_get(ck):
                return {**hit, 'fx': get_fx(), 'ms': 0, 'cached': True}
    pid = new_pid
    if not pid:
        with lock:
            pin = c_get(f"pin:{nk}", 31536000)
            if isinstance(pin, dict) and pin.get('id'):
                pid = str(pin['id'])
    if not pid and not force:
        aid0 = _resolve_aid(st3, qn, sd)
        if aid0:
            pid = str(aid0)
    if pid and not force and (v_card := vault_get_card(pid)):
        res = {**v_card, 'ok': True, 'pinned': bool(new_pid or c_get(f"pin:{nk}", 31536000))}
        with lock:
            c_set(ck, res)
            c_set(f"rv:{nk}", {'ok': True, 'id': int(pid), 'all': (res.get('reviews') or {}).get('all'), 'tags': (res.get('tags') or [])[:10], 'soon': bool(res.get('soon')), 'pinned': res['pinned']})
        return {**res, 'fx': get_fx(), 'ms': 0, 'cached': True}
    t0, pick, used_cc, is_fb = time.time(), None, cc, False
    if pid:
        pick, used_cc = {'id': int(pid)}, cc
    else:
        pick, used_cc, is_fb = _g(st3, '_find_app_cand')(qn, cc, sd, force)
    if not pick:
        with lock:
            c_set(f"rv:{nk}", {'ok': False})
        return {'ok': False, 'error': f"Игра «{qn}» не найдена в Steam"}
    if not force and (v_card := vault_get_card(pick['id'])):
        res = {**v_card, 'ok': True, 'pinned': bool(pid)}
        with lock:
            c_set(ck, res)

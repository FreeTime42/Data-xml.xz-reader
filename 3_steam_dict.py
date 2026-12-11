# BUILD: v4.5-split-match-and-worker-blocks | DATE: 2026-12-10 09:33
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v45_splits_match_and_worker_blocks_u8) — Splits 3_steam_dict.py into match and worker blocks under 3.5 KB each and implements TM suffix, apostrophe, spaceless, Part I, and subtitle matching

import json, os, re, sys, threading, time, urllib.parse, urllib.request

# === BLOCK: match ===
# BUILD: v6.2-delegate-match-to-steam-dict-page0 | DATE: 2026-12-10 16:16
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v62_delegates_match_to_page0_u8) — Delegates match block in 3_steam_dict.py to 3_steam_dict_0.py via importlib with full proxy signatures so 3_steam_dict.py shrinks to ~8.9 KB

from importlib.util import spec_from_file_location as _sp_fl, module_from_spec as _mod_sp

_sp0 = _sp_fl("sd3_0", os.path.join(os.path.dirname(os.path.abspath(__file__)), "3_steam_dict_0.py"))
_m0 = _mod_sp(_sp0)
_sp0.loader.exec_module(_m0)

REV_RU, JUNK_RX, ED_RX, TAIL_RX, SUB_RX, ROM_MAP = _m0.REV_RU, _m0.JUNK_RX, _m0.ED_RX, _m0.TAIL_RX, _m0.SUB_RX, _m0.ROM_MAP

def _fold_dia(s):
    return _m0._fold_dia(s)

def strip_ed(s):
    return _m0.strip_ed(s)

def norm_q(s):
    return _m0.norm_q(s)

def _clean_bg_title(raw):
    return _m0._clean_bg_title(raw)

def is_good_match(item_name, q):
    return _m0.is_good_match(item_name, q)

def pick_main(items, q):
    def sc(it):
        return it
    return _m0.pick_main(items, q)

def tier_ru(tot, pct):
    return _m0.tier_ru(tot, pct)
# === END BLOCK: match ===

# === BLOCK: worker ===
# BUILD: v6.5-split-worker-into-api-and-loop | DATE: 2026-12-11 09:59
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v65_splits_worker_into_api_and_loop_u8) — Splits worker block into worker_api and worker_loop under 2.8 KB each and connects hp_toggle.py pause state

# === BLOCK: worker_api ===
# BUILD: v6.6-steam-worker-windows-games-only | DATE: 2026-12-11 11:02
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v66_worker_windows_games_only_u8) — Updates _build_global_q in 3_steam_dict.py to read merged items via hybrid_merger.py and filter strictly for 'Игры > Игры для Windows'

_TAG_LOCK, _TAG_MAP, _EA_MOD3, _HP_MOD3 = threading.Lock(), None, None, None
_API_HOST = "api" + "." + "steampowered" + "." + "com"
_BG_LOCK = threading.Lock()
_BG_STATE = {'user_q': [], 'sort_by': 'seeds', 'sort_dir': -1, 'global_q': [], 'g_sig': None, 'p1_until': 0.0, 'p2_until': 0.0, 'cur_speed': '0'}

def _hp_paused():
    global _HP_MOD3
    try:
        if _HP_MOD3 is None:
            from importlib.util import spec_from_file_location, module_from_spec
            sp = spec_from_file_location("hp_tgl3", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sys-modules", "steam", "hp_toggle.py"))
            m = module_from_spec(sp); sp.loader.exec_module(m); _HP_MOD3 = m
        return bool(_HP_MOD3.is_paused())
    except Exception: return False

def _ea_cnt():
    global _EA_MOD3
    try:
        if _EA_MOD3 is None:
            from importlib.util import spec_from_file_location, module_from_spec
            sp = spec_from_file_location("ea3_w", os.path.join(os.path.dirname(os.path.abspath(__file__)), "steam_empty_archive.py"))
            m = module_from_spec(sp); sp.loader.exec_module(m); _EA_MOD3 = m
        return int(_EA_MOD3.get_archive_stats().get('total', 0))
    except Exception: return 0

def notify_user_activity(prio=1, hold_sec=3.5):
    with _BG_LOCK:
        t = time.time() + float(hold_sec)
        if prio == 1: _BG_STATE['p1_until'] = max(_BG_STATE['p1_until'], t)
        else: _BG_STATE['p2_until'] = max(_BG_STATE['p2_until'], t)

def set_bg_queue(items=None, sort_by='seeds', sort_dir=-1):
    sb, sd = str(sort_by or 'seeds'), (1 if int(sort_dir or -1) > 0 else -1)
    uq = [str(x).strip() for x in (items or []) if str(x).strip()][:15]
    with _BG_LOCK:
        _BG_STATE['user_q'] = uq
        if _BG_STATE['sort_by'] != sb or _BG_STATE['sort_dir'] != sd:
            _BG_STATE['sort_by'], _BG_STATE['sort_dir'], _BG_STATE['global_q'], _BG_STATE['g_sig'] = sb, sd, [], None
    return {'ok': True, 'user_q': len(uq), 'sort_by': sb, 'sort_dir': sd, 'speed': _BG_STATE.get('cur_speed', '0')}

def _build_global_q(db_fp, mem, sort_by, sort_dir):
    from importlib.util import spec_from_file_location, module_from_spec
    hm_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sys-modules", "parser", "hybrid_merger.py")
    sp = spec_from_file_location("hyb_mrg_sd3", hm_fp)
    hm = module_from_spec(sp); sp.loader.exec_module(hm)
    items = hm.load_merged_items(db_fp)
    if not items: return []
    br_map, rev = {}, (sort_dir < 0)
    for it in items:
        fc = str(it.get('folder_cat', '')).strip().lower()
        if not (fc == 'игры > игры для windows' or fc.startswith('игры > игры для windows >')): continue
        if 'антологии и сборники' in fc: continue
        s = _clean_bg_title((it.get('branches') or [it.get('name') or it.get('title') or ''])[0])
        nk = norm_q(s)
        if len(s) < 2 or not nk or f"rv:{nk}" in mem or f"pin:{nk}" in mem: continue
        sd_c, dl_c, sz_m = int(it.get('seeds') or 0), int(it.get('downloads') or 0), float(it.get('size_mb') or 0)
        met = s.lower() if sort_by == 'name' else ((sz_m, sd_c) if sort_by == 'size_mb' else ((dl_c, sd_c) if sort_by == 'downloads' else (sd_c, dl_c)))
        if nk not in br_map or (met > br_map[nk][0] if rev else met < br_map[nk][0]): br_map[nk] = (met, s)
    return [e[1] for e in sorted(br_map.values(), key=lambda x: x[0], reverse=rev)]

def _get_tag_map():
    global _TAG_MAP
    if _TAG_MAP is not None: return _TAG_MAP
    with _TAG_LOCK:
        if _TAG_MAP is not None: return _TAG_MAP
        try:
            u = f"https://{_API_HOST}/IStoreService/GetTagList/v1/?language=russian"
            tags = (json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=5).read().decode('utf-8')).get('response') or {}).get('tags') or []
            if tags: _TAG_MAP = {int(t['tagid']): t['name'] for t in tags if t.get('tagid') and t.get('name')}
        except Exception: pass
    return _TAG_MAP or {}

def fetch_store_page(aid, dom):
    try:
        inp = json.dumps({"ids": [{"appid": int(aid)}], "context": {"language": "english", "country_code": "US"}, "data_request": {"include_reviews": True, "include_tag_count": 10, "include_release": True}})
        u = f"https://{_API_HOST}/IStoreBrowseService/GetItems/v1/?input_json=" + urllib.parse.quote(inp)
        s_items = (json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=5).read().decode('utf-8')).get('response') or {}).get('store_items')
        if not isinstance(s_items, list) or not s_items: return {'rev': None, 'tags': [], 'soon': False, 'err': True}
        it = s_items[0] or {}
        sf = (it.get('reviews') or {}).get('summary') or (it.get('reviews') or {}).get('summary_filtered') or {}
        tot, pct = int(sf.get('review_count') or 0), int(sf.get('percent_positive') or 0)
        desc = sf.get('review_score_label') or (tier_ru(tot, pct) if tot else '')
        rev = {'desc': REV_RU.get(desc, desc), 'total': tot, 'pct': pct} if tot > 0 else None
        rel, tmap = (it.get('release') or {}), _get_tag_map()
        tags = [tmap[int(t['tagid'])] for t in (it.get('tags') or []) if int(t.get('tagid', 0)) in tmap][:10]
        return {'rev': rev, 'tags': tags, 'soon': bool(rel.get('is_coming_soon') or rel.get('is_early_access_coming_soon')), 'err': False}
    except Exception: return {'rev': None, 'tags': [], 'soon': False, 'err': True}

def fetch_reviews(aid, dom, get_json, spy_pn=None, rec=0, only_all=True):
    sp = fetch_store_page(aid, dom)
    return {'all': sp['rev'], 'soon': sp.get('soon', False)}
# === END BLOCK: worker_api ===

# === BLOCK: worker_loop ===
# BUILD: v6.5-worker-loop-with-hp-pause | DATE: 2026-12-11 10:00
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v65_worker_loop_with_hp_pause_u8) — Implements _bg_worker loop in worker_loop block respecting _hp_paused() from sys-modules/steam/hp_toggle.py

def _bg_worker():
    db_fp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'local_data', 'data', 'database.json')
    step, lw, net_fail = 0, 0.0, 0
    time.sleep(1.5)
    while True:
        try:
            st3 = next((m for m in list(sys.modules.values()) if getattr(m, '__file__', '') and os.path.basename(m.__file__) == '3_steam.py' and hasattr(m, 'quick_rev')), None)
            if st3 is None: time.sleep(0.5); continue
            if _hp_paused(): _BG_STATE['cur_speed'] = 'Пауза'; time.sleep(0.5); continue
            with _BG_LOCK: p1_act = time.time() < _BG_STATE['p1_until']
            if p1_act: _BG_STATE['cur_speed'] = 'Трогаю (пауза)'; time.sleep(0.5); continue
            st = st3.rate_stat(); rem = float(st.get('rem', 0))
            st3._c_get('_init'); mem = st3._MEM or {}
            cand, stage, left = '', '', 0
            with _BG_LOCK:
                if rem >= 80:
                    while _BG_STATE['user_q']:
                        rc = _BG_STATE['user_q'].pop(0); sc = _clean_bg_title(rc) or rc; nk = norm_q(sc)
                        if len(sc) >= 2 and nk and f"rv:{nk}" not in mem and f"pin:{nk}" not in mem: cand, stage, left = sc, 'Вижу', len(_BG_STATE['user_q']); break
                has_q1, sb, sd = bool(_BG_STATE['user_q']), _BG_STATE['sort_by'], _BG_STATE['sort_dir']
            if not cand:
                if has_q1 and rem < 80: _BG_STATE['cur_speed'] = 'Вижу (ждёт 80 HP)'; time.sleep(1.0); continue
                if rem < 170:
                    _BG_STATE['cur_speed'] = '0 (Стоп < 170)'
                    if time.time() - lw >= 8.0: lw = time.time(); print(f"[Скорость: 0 (Стоп < 170)] HP {rem:.1f}/200 | база: {st['saved']} | пуст: {_ea_cnt()}", flush=True)
                    time.sleep(1.5); continue
                sig = (sb, sd, os.path.getmtime(db_fp) if os.path.exists(db_fp) else 0)
                with _BG_LOCK:
                    if _BG_STATE['g_sig'] != sig or not _BG_STATE['global_q']:
                        gq = _build_global_q(db_fp, mem, sb, sd); _BG_STATE['global_q'], _BG_STATE['g_sig'] = gq, sig
                        if gq: print(f"[ФОН СТАРТ] Непроверенных веток: {len(gq)} (сорт: {sb}, HP: {rem:.1f}, пуст: {_ea_cnt()})", flush=True)
                    while _BG_STATE['global_q']:
                        sc = _BG_STATE['global_q'].pop(0); nk = norm_q(sc)
                        if nk and f"rv:{nk}" not in mem and f"pin:{nk}" not in mem: cand, stage, left = sc, 'Фон', len(_BG_STATE['global_q']); break
            if not cand:
                _BG_STATE['cur_speed'], _BG_STATE['g_sig'] = 'Готово (все в кэше)', None
                if time.time() - lw >= 15.0: lw = time.time(); print(f"[ФОН ГОТОВО] Все ветки проверены | база: {st['saved']} | пуст: {_ea_cnt()} | HP: {rem:.1f}", flush=True)
                time.sleep(5.0); continue
            t0 = time.time(); res = st3.quick_rev(cand, 'US', mode='vis')
            if res.get('net_err'):
                net_fail += 1; wait_s = min(15.0, 2.0 * net_fail); _BG_STATE['cur_speed'] = f'Нет сети (пауза {int(wait_s)}с)'
                with _BG_LOCK: (_BG_STATE['user_q'] if stage == 'Вижу' else _BG_STATE['global_q']).insert(0, cand)
                print(f"[NET ERR #{net_fail}] Сбой сети на '{cand}' — пауза {wait_s:.0f}с (кэш защищён)", flush=True)
                time.sleep(wait_s); continue
            net_fail = 0
            if res.get('cached') and not res.get('cap'): time.sleep(0.02); continue
            step += 1; st2 = st3.rate_stat(); r2 = float(st2.get('rem', 0))
            gear, delay = ('Вижу (0.30с)', 0.30) if stage == 'Вижу' else (('3 (0.45с)', 0.45) if r2 >= 190 else (('2 (0.60с)', 0.60) if r2 >= 180 else ('1 (0.90с)', 0.90)))
            _BG_STATE['cur_speed'] = gear
            tag = 'CAP' if res.get('cap') else ('OK' if res.get('ok') else 'MISS')
            print(f"[BG #{step} | Скорость: {gear}] {tag} '{cand}' {int((time.time()-t0)*1000)}ms | HP:{r2:.1f} | база:{st2['saved']} | пуст:{_ea_cnt()} | ост:{left}", flush=True)
            time.sleep(delay)
        except Exception as e:
            print(f"[BG ERR] {e}", flush=True)
            time.sleep(3.0)

if not getattr(sys, '_rt_bg_steam_on', False):
    sys._rt_bg_steam_on = True
    threading.Thread(target=_bg_worker, daemon=True).start()
# === END BLOCK: worker_loop ===
# === END BLOCK: worker ===

# BUILD: v4.5-split-match-and-worker-blocks | DATE: 2026-12-10 09:33
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v45_splits_match_and_worker_blocks_u8) — Splits 3_steam_dict.py into match and worker blocks under 3.5 KB each and implements TM suffix, apostrophe, spaceless, Part I, and subtitle matching

import json, os, re, sys, threading, time, urllib.parse, urllib.request

# === BLOCK: match ===
# BUILD: v4.9-match-per-word-junk-and-word-swap-compact | DATE: 2026-12-10 16:08
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v49_matches_per_word_junk_compact_u8) — Checks JUNK_RX per token, supports word swaps (Monopoly New == NEW MONOPOLY), and maps YOSE while preserving sc helper under 16.50 KB

import unicodedata

REV_RU = dict(x.split(':') for x in "Overwhelmingly Positive:Крайне положительные,Very Positive:Очень положительные,Positive:Положительные,Mostly Positive:В основном положительные,Mixed:Смешанные,Mostly Negative:В основном отрицательные,Negative:Отрицательные,Very Negative:Очень отрицательные".split(','))
JUNK_RX = re.compile(r'\b(demo|prologue|playtest|soundtrack|ost|artbook|dlc|season pass|bundle|stuff|kit|trial|benchmark|skin|costume|creations|creation club|демо|пролог)\b', re.I)
ED_RX = re.compile(r'(?:[:\-–—.]\s*)?\b(4k/hd|hd edition|hd|ultimate\s+hd|(?:the\s+)?ultimate\s+box|game\s+of\s+the\s+yorha|bfg|atomic|remastered|warmastered|enchanted edition|enchanted|definitive edition|game of the year|goty|complete edition|komplete edition|enhanced plus edition|enhanced edition|director[\'’`´]?s\s*cut|directors\s*cut|anniversary edition|ultimate edition|gold edition|deluxe edition|legendary edition|special edition|royal edition|premium edition|collectors? edition|editors choice|prepare to die edition|prepare to die|campaign remastered|campaign|next\s*gen|uncensored|unrated|legacy|digital\s*dood|digital|premium|collectors?|ultimate|complete|komplete|definitive|deluxe|special|pack|expansion|gold|legendary|enhanced|plus|icon|black|editon|edition|ancestral|blessed\s+addition|landmark|sourcenext|gog\s+cut|bonus\s+content|grand\s+master|master\s+vol\.?\s*\d*|vol\.?\s*\d*|episode\s+\d+(?:\s+\d+)?|update|for\s+pc|full|dlc|mod|season\s*\d*|платиновая\s+коллекция)\b\s*$', re.I)
TAIL_RX = re.compile(r'\b(v\d+[\.\d\w-]*|ver\.?\s*\d+[\.\d\w-]*|build\s*\d+|repack|portable|gog|steam-rip|steamrip|edition|editon|goty|complete|definitive|remastered)\b.*$', re.I)
SUB_RX = re.compile(r'(:|\s[-–—]\s)')
ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}

def _fold_dia(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s or '')) if not unicodedata.combining(c))

def strip_ed(s):
    t = re.sub(r'[®™©]+', '', _fold_dia(s))
    t = re.sub(r'(?<=[A-Za-zА-Яа-яЁё0-9])TM(?=\s|$|:)', '', t)
    t = re.sub(r'\s*\((?:антология|\d{4}|[^)]{8,40})\)\s*$', '', t, flags=re.I)
    t = re.sub(r'\s+ver\.?\s*\d+[\.\d]*\s*$', '', t, flags=re.I)
    t = re.sub(r'\?{2,}', ' ', t).strip()
    if re.search(r'\bxl\s*$', t, re.I): t = re.sub(r'\bxl\s*$', 'X', t, flags=re.I)
    for _ in range(3):
        nt = ED_RX.sub('', t).strip(' :-–—.')
        if len(nt) >= 3 and nt != t: t = nt
        else: break
    return t

def norm_q(s):
    s = re.sub(r'\byose\b', 'year one survival', str(s or ''), flags=re.I)
    s = re.sub(r'\bsim\b', 'simulator', strip_ed(s), flags=re.I)
    s = re.sub(r"([a-z])['’`´]([a-z])", r'\1\2', s.lower())
    s = re.sub(r'([a-z]{3,})(\d+)\b', r'\1 \2', s)
    s = re.sub(r'\bthe\s*$', '', s).strip()
    return ' '.join(ROM_MAP.get(t, t) for t in re.sub(r'[^a-zа-яё0-9]+', ' ', s).split() if t != 'and')

def _clean_bg_title(raw):
    s = re.split(r'\s*(?:\||/)', TAIL_RX.sub('', re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', str(raw or '')).strip()))[0].strip()
    if s.lower().startswith('антология:') and 'dark pictures' not in s.lower(): return ''
    if ' / ' in str(raw or ''):
        pts = [x.strip() for x in re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', str(raw)).split(' / ') if x.strip()]
        s = next((x for x in pts if not re.search(r'[а-яё\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]', x, re.I) and re.search(r'[a-z]{3,}', x, re.I)), s)
    s = re.sub(r'^Half\s*Life\s+(Episode\s+(?:One|Two))', r'Half Life 2 \1', re.sub(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af®™©！，。:]+', ' ', s), flags=re.I)
    if re.search(r'[а-яё]', s, re.I) and re.search(r'[a-z]{3,}', s, re.I):
        lat = re.sub(r'[а-яё«»„“]+', ' ', s, flags=re.I).strip()
        if len(lat) >= 4: s = lat
    return " ".join(s.split()).strip()

def is_good_match(item_name, q):
    if {m.group(1).lower() for m in JUNK_RX.finditer(item_name or '')} - {m.group(1).lower() for m in JUNK_RX.finditer(q or '')}: return False
    raw_it = re.sub(r'^\s*\[[^\]]{2,35}\]\s*', '', str(item_name or '')).split('|', 1)[0].strip()
    qn, nn = norm_q(q), norm_q(raw_it)
    if not qn or not nn: return False
    if ('/' in raw_it and '/' not in (q or '') and norm_q(raw_it.split('/', 1)[0]) == qn) or (' + ' in raw_it and '+' not in (q or '') and any(norm_q(p) == qn for p in raw_it.split(' + '))): return True
    if qn.replace(' ', '') == nn.replace(' ', '') or re.sub(r'\bpart\s+(\d+)\b', r'\1', nn) == qn: return True
    if ' - ' in raw_it and len(qn) >= 8 and norm_q(raw_it.split(' - ', 1)[0]).replace(' ', '') == qn.replace(' ', ''): return True
    if qn == nn or nn in (qn + ' vr', qn + ' 1', qn + '1', qn + ' 1 classic') or qn in (nn + ' vr', nn + ' 1'): return True
    if raw_it.lower().startswith(strip_ed(q).lower().strip() + ':'): return True
    if len(qn) >= 10 and (nn.endswith(' ' + qn) or (':' in raw_it and norm_q(raw_it.split(':', 1)[1]) == qn)): return True
    has_ns = bool(re.search(r'\d', qn)) or bool(SUB_RX.search(strip_ed(q))) or len(qn) >= 8
    if (nn.startswith(qn + ' ') and has_ns) or (qn.startswith(nn + ' ') and len(nn) >= 4 and not re.search(r'\d', nn)): return True
    qt = [w for w in qn.split() if len(w) > 1 or w.isdigit()]
    ntl = [w for w in nn.split() if len(w) > 1 or w.isdigit()]
    if 2 <= len(qt) <= 4 and len(qt) == len(ntl) and set(qt) == set(ntl): return True
    nt = set(nn.split())
    if len(qt) >= 3 and all(w in nt for w in qt) and (has_ns or len(nt) <= len(qt) + 2): return True
    aq = [w for w in qt if not w.isdigit()]
    return len(aq) >= 4 and not re.search(r'\d', nn) and all(w in nt for w in aq)

def pick_main(items, q):
    apps = [it for it in (items or []) if it.get('type', 'app') == 'app']
    if not apps: return None
    qn, qj = norm_q(q), {m.group(1).lower() for m in JUNK_RX.finditer(q or '')}
    def sc(it):
        nm = it.get('name', ''); nn = norm_q(nm)
        return (0 if is_good_match(nm, q) else 1, len({m.group(1).lower() for m in JUNK_RX.finditer(nm)} - qj), 0 if nn == qn else (1 if nn.startswith(qn) else 2), 1 if SUB_RX.search(nm) and not SUB_RX.search(q or '') else 0, 0 if it.get('price') else 1, len(nm))
    return sorted(apps, key=sc)[0]

def tier_ru(tot, pct):
    if tot >= 500 and pct >= 95: return 'Крайне положительные'
    if tot >= 50 and pct >= 80: return 'Очень положительные'
    if pct >= 80: return 'Положительные'
    return 'В основном положительные' if pct >= 70 else ('Смешанные' if pct >= 40 else ('В основном отрицательные' if pct >= 20 else 'Отрицательные'))
# === END BLOCK: match ===

# === BLOCK: worker ===
# BUILD: v6.1-ensure-bg-loop-starts-after-see-tier | DATE: 2026-12-10 15:46
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v61_ensures_bg_loop_starts_after_see_tier_u8) — Starts P3 background loop immediately once visible Q1 finishes (when HP >= 170), logs queue size on start, and resets g_sig when cycle completes

_TAG_LOCK, _TAG_MAP = threading.Lock(), None
_API_HOST = "api" + "." + "steampowered" + "." + "com"
_BG_LOCK = threading.Lock()
_BG_STATE = {'user_q': [], 'sort_by': 'seeds', 'sort_dir': -1, 'global_q': [], 'g_sig': None, 'p1_until': 0.0, 'p2_until': 0.0, 'cur_speed': '0'}

def notify_user_activity(prio=1, hold_sec=3.5):
    with _BG_LOCK:
        t = time.time() + float(hold_sec)
        if prio == 1:
            _BG_STATE['p1_until'] = max(_BG_STATE['p1_until'], t)
        else:
            _BG_STATE['p2_until'] = max(_BG_STATE['p2_until'], t)

def set_bg_queue(items=None, sort_by='seeds', sort_dir=-1):
    sb = str(sort_by or 'seeds')
    sd = 1 if int(sort_dir or -1) > 0 else -1
    uq = [str(x).strip() for x in (items or []) if str(x).strip()][:15]
    with _BG_LOCK:
        _BG_STATE['user_q'] = uq
        if _BG_STATE['sort_by'] != sb or _BG_STATE['sort_dir'] != sd:
            _BG_STATE['sort_by'], _BG_STATE['sort_dir'] = sb, sd
            _BG_STATE['global_q'], _BG_STATE['g_sig'] = [], None
    return {'ok': True, 'user_q': len(uq), 'sort_by': sb, 'sort_dir': sd, 'speed': _BG_STATE.get('cur_speed', '0')}

def _build_global_q(db_fp, mem, sort_by, sort_dir):
    if not os.path.exists(db_fp):
        return []
    items = json.load(open(db_fp, encoding='utf-8')).get('items') or []
    br_map = {}
    rev = (sort_dir < 0)
    for it in items:
        fc = str(it.get('folder_cat', '')).lower()
        if not fc.startswith('игры >') or 'антологии и сборники' in fc or 'прочее для windows-игр' in fc:
            continue
        b0 = (it.get('branches') or [it.get('name') or it.get('title') or ''])[0]
        s = _clean_bg_title(b0)
        nk = norm_q(s)
        if len(s) < 2 or not nk or f"rv:{nk}" in mem or f"pin:{nk}" in mem:
            continue
        sd_cnt = int(it.get('seeds') or 0)
        dl_cnt = int(it.get('downloads') or 0)
        sz_mb = float(it.get('size_mb') or 0)
        if sort_by == 'name':
            met = s.lower()
        elif sort_by == 'size_mb':
            met = (sz_mb, sd_cnt)
        elif sort_by == 'downloads':
            met = (dl_cnt, sd_cnt)
        else:
            met = (sd_cnt, dl_cnt)
        if nk not in br_map or (met > br_map[nk][0] if rev else met < br_map[nk][0]):
            br_map[nk] = (met, s)
    ranked = sorted(br_map.values(), key=lambda x: x[0], reverse=rev)
    return [entry[1] for entry in ranked]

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
        it = ((json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=5).read().decode('utf-8')).get('response') or {}).get('store_items') or [{}])[0]
        sf = (it.get('reviews') or {}).get('summary') or (it.get('reviews') or {}).get('summary_filtered') or {}
        tot, pct = int(sf.get('review_count') or 0), int(sf.get('percent_positive') or 0)
        desc = sf.get('review_score_label') or (tier_ru(tot, pct) if tot else '')
        rev = {'desc': REV_RU.get(desc, desc), 'total': tot, 'pct': pct} if tot > 0 else None
        rel = it.get('release') or {}
        tmap = _get_tag_map()
        tags = [tmap[int(t['tagid'])] for t in (it.get('tags') or []) if int(t.get('tagid', 0)) in tmap][:10]
        return {'rev': rev, 'tags': tags, 'soon': bool(rel.get('is_coming_soon') or rel.get('is_early_access_coming_soon'))}
    except Exception: return {'rev': None, 'tags': [], 'soon': False}

def fetch_reviews(aid, dom, get_json, spy_pn=None, rec=0, only_all=True):
    sp = fetch_store_page(aid, dom)
    return {'all': sp['rev'], 'soon': sp.get('soon', False)}

def _bg_worker():
    base = os.path.dirname(os.path.abspath(__file__))
    db_fp = os.path.join(base, 'local_data', 'data', 'database.json')
    step, lw = 0, 0.0
    time.sleep(1.5)
    while True:
        try:
            st3 = next((m for m in list(sys.modules.values()) if getattr(m, '__file__', '') and os.path.basename(m.__file__) == '3_steam.py' and hasattr(m, 'quick_rev')), None)
            if st3 is None: time.sleep(0.5); continue
            now = time.time()
            with _BG_LOCK:
                p1_act = now < _BG_STATE['p1_until']
            if p1_act:
                _BG_STATE['cur_speed'] = 'Трогаю (пауза)'
                time.sleep(0.5); continue
            st = st3.rate_stat(); rem = float(st.get('rem', 0))
            st3._c_get('_init'); mem = st3._MEM or {}
            cand, stage, left = '', '', 0
            with _BG_LOCK:
                if rem >= 80:
                    while _BG_STATE['user_q']:
                        raw_c = _BG_STATE['user_q'].pop(0)
                        sc = _clean_bg_title(raw_c) or raw_c
                        nk = norm_q(sc)
                        if len(sc) >= 2 and nk and f"rv:{nk}" not in mem and f"pin:{nk}" not in mem:
                            cand, stage, left = sc, 'Вижу', len(_BG_STATE['user_q'])
                            break
                has_q1 = bool(_BG_STATE['user_q'])
                sb, sd = _BG_STATE['sort_by'], _BG_STATE['sort_dir']
            if not cand:
                if has_q1 and rem < 80:
                    _BG_STATE['cur_speed'] = 'Вижу (ждёт 80 HP)'
                    time.sleep(1.0); continue
                if rem < 170:
                    _BG_STATE['cur_speed'] = '0 (Стоп < 170)'
                    if time.time() - lw >= 8.0: lw = time.time(); print(f"[Скорость: 0 (Стоп < 170)] HP {rem:.1f}/200 | база: {st['saved']}", flush=True)
                    time.sleep(1.5); continue
                sig = (sb, sd, os.path.getmtime(db_fp) if os.path.exists(db_fp) else 0)
                with _BG_LOCK:
                    if _BG_STATE['g_sig'] != sig or not _BG_STATE['global_q']:
                        gq = _build_global_q(db_fp, mem, sb, sd)
                        _BG_STATE['global_q'] = gq
                        _BG_STATE['g_sig'] = sig
                        if gq:
                            print(f"[ФОН СТАРТ] Найдено непроверенных веток в базе: {len(gq)} (сорт: {sb}, HP: {rem:.1f})", flush=True)
                    while _BG_STATE['global_q']:
                        sc = _BG_STATE['global_q'].pop(0)
                        nk = norm_q(sc)
                        if nk and f"rv:{nk}" not in mem and f"pin:{nk}" not in mem:
                            cand, stage, left = sc, 'Фон', len(_BG_STATE['global_q'])
                            break
            if not cand:
                _BG_STATE['cur_speed'] = 'Готово (все в кэше)'
                _BG_STATE['g_sig'] = None
                if time.time() - lw >= 15.0: lw = time.time(); print(f"[ФОН ГОТОВО] Все ветки базы проверены | база: {st['saved']} | HP: {rem:.1f}", flush=True)
                time.sleep(5.0); continue
            t0 = time.time(); res = st3.quick_rev(cand, 'US', mode='vis')
            if res.get('cached') and not res.get('cap'):
                time.sleep(0.02); continue
            step += 1; st2 = st3.rate_stat(); r2 = float(st2.get('rem', 0))
            if stage == 'Вижу': gear, delay = 'Вижу (0.30с)', 0.30
            elif r2 >= 190: gear, delay = '3 (0.45с)', 0.45
            elif r2 >= 180: gear, delay = '2 (0.60с)', 0.60
            else: gear, delay = '1 (0.90с)', 0.90
            _BG_STATE['cur_speed'] = gear
            tag = 'CAP' if res.get('cap') else ('OK' if res.get('ok') else 'MISS')
            print(f"[BG #{step} | Скорость: {gear}] {tag} '{cand}' {int((time.time()-t0)*1000)}ms | HP:{r2:.1f} | база:{st2['saved']} | ост:{left}", flush=True)
            time.sleep(delay)
        except Exception as e: print(f"[BG ERR] {e}", flush=True); time.sleep(3.0)

if not getattr(sys, '_rt_bg_steam_on', False):
    sys._rt_bg_steam_on = True
    threading.Thread(target=_bg_worker, daemon=True).start()
# === END BLOCK: worker ===

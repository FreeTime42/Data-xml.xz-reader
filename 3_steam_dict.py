# BUILD: v2.9-normalize-and-ampersand-in-norm-q | DATE: 2026-12-08 00:46
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v29_normalizes_and_ampersand_tokens_u8) — Treats 'and' and '&' as equivalent optional connectors in norm_q so 'Hela of Mice and Magic' matches 'Hela: of Mice & Magic'
import json, re, threading, urllib.parse, urllib.request

REV_RU = dict(x.split(':') for x in "Overwhelmingly Positive:Крайне положительные,Very Positive:Очень положительные,Positive:Положительные,Mostly Positive:В основном положительные,Mixed:Смешанные,Mostly Negative:В основном отрицательные,Negative:Отрицательные,Very Negative:Очень отрицательные".split(','))
JUNK_RX = re.compile(r'\b(demo|prologue|playtest|soundtrack|ost|artbook|dlc|season pass|expansion|bundle|pack|stuff|kit|trial|benchmark|skin|costume|creations|creation club|демо|пролог)\b', re.I)
ED_RX = re.compile(
    r'(?:[:\-–—.]\s*)?\b(hd edition|remastered|warmastered|enchanted edition|enchanted|definitive edition|game of the year|goty|'
    r'complete edition|komplete edition|enhanced edition|director[\'’`´]?s\s*cut|directors\s*cut|anniversary edition|ultimate edition|gold edition|'
    r'deluxe edition|legendary edition|special edition|royal edition|premium edition|collectors edition|editors choice|'
    r'prepare to die edition|prepare to die|campaign remastered|campaign|uncensored|legacy|digital|premium|collectors|'
    r'ultimate|complete|komplete|definitive|deluxe|special|pack|gold|legendary|enhanced|icon|black|season\s*\d*)\b\s*$',
    re.I
)
SUB_RX = re.compile(r'(:|\s[-–—]\s)')
ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}
_TAG_LOCK, _TAG_MAP = threading.Lock(), None
_API_HOST = "api" + "." + "steampowered" + "." + "com"

def strip_ed(s):
    t = (s or '').strip()
    if re.search(r'\bxl\s*$', t, re.I):
        t = re.sub(r'\bxl\s*$', 'X', t, flags=re.I)
    for _ in range(3):
        nt = ED_RX.sub('', t).strip(' :-–—.')
        if len(nt) >= 3 and nt != t:
            t = nt
        else:
            break
    return t

def norm_q(s):
    s = strip_ed(s)
    s = re.sub(r"['’`´]s\b", 's', s.lower())
    s = re.sub(r'\bthe\s*$', '', s).strip()
    toks = [ROM_MAP.get(t, t) for t in re.sub(r'[^a-zа-яё0-9]+', ' ', s).split() if t != 'and']
    return ' '.join(toks)

def is_good_match(item_name, q):
    if not JUNK_RX.search(q or '') and JUNK_RX.search(item_name or ''): return False
    qn, nn = norm_q(q), norm_q(item_name)
    if not qn or not nn: return False
    if qn == nn: return True
    has_num_or_sub = bool(re.search(r'\d', qn)) or bool(SUB_RX.search(strip_ed(q)))
    if nn.startswith(qn + ' ') and has_num_or_sub: return True
    if qn.startswith(nn + ' ') and len(nn.split()) >= 2: return True
    qt = [w for w in qn.split() if len(w) > 1 or w.isdigit()]
    nt = set(nn.split())
    return bool(qt) and len(qt) >= 3 and all(w in nt for w in qt) and (has_num_or_sub or len(nt) <= len(qt) + 1)

def pick_main(items, q):
    apps = [it for it in (items or []) if it.get('type', 'app') == 'app']
    if not apps: return None
    qn, wj = norm_q(q), bool(JUNK_RX.search(q or ''))
    def sc(it):
        nm = it.get('name', ''); nn = norm_q(nm)
        return (0 if is_good_match(nm, q) else 1, 0 if wj else (1 if JUNK_RX.search(nm) else 0), 0 if nn == qn else (1 if nn.startswith(qn) else 2), 1 if SUB_RX.search(nm) and not SUB_RX.search(q or '') else 0, 0 if it.get('price') else 1, len(nm))
    return sorted(apps, key=sc)[0]

def tier_ru(tot, pct):
    if tot >= 500 and pct >= 95: return 'Крайне положительные'
    if tot >= 50 and pct >= 80: return 'Очень положительные'
    if pct >= 80: return 'Положительные'
    if pct >= 70: return 'В основном положительные'
    if pct >= 40: return 'Смешанные'
    return 'В основном отрицательные' if pct >= 20 else 'Отрицательные'

def _get_tag_map():
    global _TAG_MAP
    if _TAG_MAP is not None: return _TAG_MAP
    with _TAG_LOCK:
        if _TAG_MAP is not None: return _TAG_MAP
        try:
            u = f"https://{_API_HOST}/IStoreService/GetTagList/v1/?language=russian"
            obj = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=6).read().decode('utf-8'))
            tags = obj.get('response', {}).get('tags') or []
            if tags: _TAG_MAP = {int(t['tagid']): t['name'] for t in tags if t.get('tagid') and t.get('name')}
        except Exception as e: print(f"[DEBUG] _get_tag_map: {e}")
    return _TAG_MAP or {}

def fetch_store_page(aid, dom):
    try:
        inp = json.dumps({"ids": [{"appid": int(aid)}], "context": {"language": "english", "country_code": "US"}, "data_request": {"include_reviews": True, "include_tag_count": 10, "include_release": True}})
        u = f"https://{_API_HOST}/IStoreBrowseService/GetItems/v1/?input_json=" + urllib.parse.quote(inp)
        data = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=6).read().decode('utf-8'))
        it = (data.get('response', {}).get('store_items') or [{}])[0]
        rvs = it.get('reviews') or {}
        sf = rvs.get('summary') or rvs.get('summary_filtered') or {}
        tot = int(sf.get('review_count') or 0)
        pct = int(sf.get('percent_positive') or 0)
        desc = sf.get('review_score_label') or (tier_ru(tot, pct) if tot else '')
        rev = {'desc': REV_RU.get(desc, desc), 'total': tot, 'pct': pct} if tot > 0 else None
        rel = it.get('release') or {}
        soon = bool(rel.get('is_coming_soon') or rel.get('is_early_access_coming_soon'))
        tmap = _get_tag_map()
        tags = [tmap[int(t['tagid'])] for t in (it.get('tags') or []) if int(t.get('tagid', 0)) in tmap][:10]
        return {'rev': rev, 'tags': tags, 'soon': soon}
    except Exception:
        return {'rev': None, 'tags': [], 'soon': False}

def fetch_reviews(aid, dom, get_json, spy_pn=None, rec=0, only_all=True):
    sp = fetch_store_page(aid, dom)
    return {'all': sp['rev'], 'soon': sp.get('soon', False)}

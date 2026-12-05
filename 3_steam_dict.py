# BUILD: v1.6-global-reviews-only | DATE: 2026-12-05 21:55 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v16_fetches_only_global_reviews_for_all_views_u8) — Enforces global review summary (language=all) everywhere without regional review splits
import re

TAG_RU = dict(x.split(':') for x in "Action:Экшен,Adventure:Приключение,RPG:РПГ,Horror:Хоррор,Shooter:Шутер,FPS:От первого лица,Open World:Открытый мир,Story Rich:Глубокий сюжет,Atmospheric:Атмосферная,Sci-fi:Фантастика,Survival:Выживание,Strategy:Стратегия,Simulation:Симулятор,Indie:Инди,Multiplayer:Мультиплеер,Singleplayer:Одиночная,Co-op:Кооператив,Sandbox:Песочница,Cyberpunk:Киберпанк,Stealth:Стелс,Puzzle:Головоломка".split(','))
REV_RU = dict(x.split(':') for x in "Overwhelmingly Positive:Крайне положительные,Very Positive:Очень положительные,Positive:Положительные,Mostly Positive:В основном положительные,Mixed:Смешанные,Mostly Negative:В основном отрицательные,Negative:Отрицательные,Very Negative:Очень отрицательные".split(','))
JUNK_RX = re.compile(r'\b(demo|prologue|playtest|soundtrack|ost|artbook|dlc|season pass|expansion|bundle|pack|stuff|kit|демо|пролог)\b', re.I)
ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}

def norm_q(s):
    return ' '.join(ROM_MAP.get(t, t) for t in re.sub(r'[^a-zа-яё0-9]+', ' ', (s or '').lower()).split())

def is_exact_base(item_name, q):
    qn, nn = norm_q(q), norm_q(item_name)
    return bool(qn) and (qn == nn) and not JUNK_RX.search(item_name or '')

def is_good_match(item_name, q):
    qn, nn = norm_q(q), norm_q(item_name)
    if not qn or not nn: return False
    if qn == nn or nn.startswith(qn + ' ') or qn.startswith(nn + ' '): return True
    qt = [w for w in qn.split() if len(w) > 1 or w.isdigit()]
    return bool(qt) and all(w in set(nn.split()) for w in qt)

def pick_main(items, q):
    if not items: return None
    qn, wj = norm_q(q), bool(JUNK_RX.search(q or ''))
    def sc(it):
        nm = it.get('name', ''); nn = norm_q(nm)
        return (0 if is_good_match(nm, q) else 1, 0 if wj else (1 if JUNK_RX.search(nm) else 0), 0 if nn == qn else (1 if nn.startswith(qn) else 2), 1 if (' - ' in nm or (': ' in nm and ': ' not in q)) else 0, 0 if it.get('price') else 1, len(nm))
    return sorted(items, key=sc)[0]

def tier_ru(tot, pct):
    if tot >= 500 and pct >= 95: return 'Крайне положительные'
    if tot >= 50 and pct >= 80: return 'Очень положительные'
    if pct >= 80: return 'Положительные'
    if pct >= 70: return 'В основном положительные'
    if pct >= 40: return 'Смешанные'
    return 'В основном отрицательные' if pct >= 20 else 'Отрицательные'

def fetch_spy(aid, get_json, genres=None):
    gl = [g.get('description', '') for g in (genres or []) if g.get('description')][:6]
    try:
        obj = get_json("https://" + "steamspy" + ".com/api.php?request=appdetails&appid=" + str(aid), 7)
        td, pos, neg = obj.get('tags', {}), int(obj.get('positive') or 0), int(obj.get('negative') or 0)
        tags = [TAG_RU.get(k, k) for k in list(td.keys())[:8]] if isinstance(td, dict) and td else []
        if tags or pos or neg: return (tags or gl), (pos, neg)
    except Exception: pass
    return gl, None

def fetch_reviews(aid, dom, get_json, spy_pn=None, rec=0, only_all=True):
    out = {}
    try:
        qs = get_json(f"https://{dom}/appreviews/{aid}?json=1&language=all&purchase_type=all&num_per_page=1", 8).get('query_summary', {})
        d, tot, pos = qs.get('review_score_desc', ''), qs.get('total_reviews', 0), qs.get('total_positive', 0)
        if tot: out['all'] = {'desc': REV_RU.get(d, d), 'total': tot, 'pct': round(pos * 100 / tot)}
    except Exception: pass
    if not out.get('all') and spy_pn and (spy_pn[0] + spy_pn[1]) > 0:
        tot = spy_pn[0] + spy_pn[1]; pct = round(spy_pn[0] * 100 / tot)
        out['all'] = {'desc': tier_ru(tot, pct), 'total': tot, 'pct': pct}
    elif not out.get('all') and rec: out['all'] = {'desc': 'Рекомендуют', 'total': rec, 'pct': 0}
    return out

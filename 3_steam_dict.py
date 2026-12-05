# BUILD: v1.3-steam-dict-and-review-tiers | DATE: 2026-12-05 18:28 | ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_v13_adds_review_tier_helper_to_keep_steam_py_compact_u8) — Holds translation maps, main-game scoring, and review tier calculator to keep 3_steam.py under 4.5KB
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

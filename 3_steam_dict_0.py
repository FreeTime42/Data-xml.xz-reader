# BUILD: v1.1-preserve-cyrillic-y-yo-and-clean-prefixes | DATE: 2026-12-10 21:05
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_dict_3_0_v11_preserves_cyrillic_y_yo_and_cleans_prefixes_u8) — Preserves Russian й/ё during diacritic folding to avoid duplicate Cyrillic queries, strips T·/*·/√· prefixes and Crack/NoDVD tails, and normalizes trailing ', The'

import re, unicodedata

REV_RU = dict(x.split(':') for x in "Overwhelmingly Positive:Крайне положительные,Very Positive:Очень положительные,Positive:Положительные,Mostly Positive:В основном положительные,Mixed:Смешанные,Mostly Negative:В основном отрицательные,Negative:Отрицательные,Very Negative:Очень отрицательные".split(','))
JUNK_RX = re.compile(r'\b(demo|prologue|playtest|soundtrack|ost|artbook|dlc|season pass|bundle|stuff|kit|trial|benchmark|skin|costume|creations|creation club|демо|пролог)\b', re.I)
ED_RX = re.compile(r'(?:[:\-–—.]\s*)?\b(4k/hd|4k\s*hd|hd edition|hd|ultimate\s+hd|(?:the\s+)?ultimate\s+box|game\s+of\s+the\s+yorha|bfg|atomic|remastered|warmastered|enchanted edition|enchanted|definitive edition|game of the year|goty|complete edition|komplete edition|enhanced plus edition|enhanced edition|director[\'’`´]?s\s*cut|directors\s*cut|anniversary edition|ultimate edition|gold edition|deluxe edition|legendary edition|special edition|royal edition|premium edition|collectors? edition|editors choice|prepare to die edition|prepare to die|campaign remastered|campaign|next\s*gen|uncensored|unrated|legacy|digital\s*dood|digital|premium|collectors?|ultimate|complete|komplete|definitive|deluxe|special|pack|expansion|gold|legendary|enhanced|plus|icon|black|editon|edition|ancestral|blessed\s+addition|landmark|sourcenext|gog\s+cut|bonus\s+content|grand\s+master|master\s+vol\.?\s*\d*|vol\.?\s*\d*|episode\s+\d+(?:\s+\d+)?|update|for\s+pc|full|dlc|mod|season\s*\d*|crack|nodvd|nocd|платиновая\s+коллекция)\b\s*$', re.I)
TAIL_RX = re.compile(r'\b(v\d+[\.\d\w-]*|ver\.?\s*\d+[\.\d\w-]*|build\s*\d+|repack|portable|gog|steam-rip|steamrip|crack|nodvd|nocd|edition|editon|goty|complete|definitive|remastered)\b.*$', re.I)
SUB_RX = re.compile(r'(:|\s[-–—]\s)')
ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}

def _fold_dia(s):
    out = []
    for ch in str(s or ''):
        if ch in 'йЙёЁ':
            out.append(ch)
        else:
            out.extend(c for c in unicodedata.normalize('NFKD', ch) if not unicodedata.combining(c))
    return ''.join(out)

def strip_ed(s):
    t = re.sub(r'^\s*\[:\|+:\]\s*', '', _fold_dia(s))
    t = re.sub(r'^[\s√·•►▪■♦★☆»#T*\-–—]+', '', t)
    t = re.sub(r'[®™©]+', '', t)
    t = re.sub(r'(?<=[A-Za-zА-Яа-яЁё0-9])TM(?=\s|$|:)', '', t)
    t = re.sub(r'\s*\((?:антология|\d{4}|[^)]{8,40})\)\s*$', '', t, flags=re.I)
    t = re.sub(r'\s+ver\.?\s*\d+[\.\d]*\s*$', '', t, flags=re.I)
    t = re.sub(r'\?{2,}', ' ', t).strip()
    if re.search(r',\s*The$', t, re.I): t = "The " + re.sub(r',\s*The$', '', t, flags=re.I).strip()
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
    s = re.sub(r'\b(?:[a-z]\.){2,}[a-z]\.?', lambda m: m.group(0).replace('.', ''), s)
    s = re.sub(r'([a-z]{3,})(\d+)\b', r'\1 \2', s)
    s = re.sub(r'\bthe\s*$', '', s).strip()
    return ' '.join(ROM_MAP.get(t, t) for t in re.sub(r'[^a-zа-яё0-9]+', ' ', s).split() if t != 'and')

def _clean_bg_title(raw):
    s = re.sub(r'^\s*\[:\|+:\]\s*', '', str(raw or ''))
    s = re.sub(r'^[\s√·•►▪■♦★☆»#T*\-–—]+', '', s)
    s = re.split(r'\s*(?:\||/)', TAIL_RX.sub('', re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', s).strip()))[0].strip()
    if s.lower().startswith('антология:') and 'dark pictures' not in s.lower(): return ''
    if ' / ' in str(raw or ''):
        pts = [x.strip() for x in re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', str(raw)).split(' / ') if x.strip()]
        s = next((x for x in pts if not re.search(r'[а-яё\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]', x, re.I) and re.search(r'[a-z]{3,}', x, re.I)), s)
    s = re.sub(r'^Half\s*Life\s+(Episode\s+(?:One|Two))', r'Half Life 2 \1', re.sub(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af®™©！，。:]+', ' ', s), flags=re.I)
    if re.search(r'[а-яё]', s, re.I) and re.search(r'[a-z]{3,}', s, re.I):
        lat = re.sub(r'[а-яё«»„“]+', ' ', s, flags=re.I).strip()
        if len(lat) >= 4: s = lat
    s = " ".join(s.split()).strip(' -–—|:;,+/')
    if re.search(r',\s*The$', s, re.I): s = "The " + re.sub(r',\s*The$', '', s, flags=re.I).strip()
    return s

def is_good_match(item_name, q):
    if {m.group(1).lower() for m in JUNK_RX.finditer(item_name or '')} - {m.group(1).lower() for m in JUNK_RX.finditer(q or '')}: return False
    raw_it = re.sub(r'^\s*\[[^\]]{2,35}\]\s*', '', str(item_name or '')).split('|', 1)[0].strip()
    qn, nn = norm_q(q), norm_q(raw_it)
    if not qn or not nn: return False
    if ('/' in raw_it and norm_q(raw_it.split('/', 1)[0]) == qn) or ('/' in (q or '') and norm_q(str(q).split('/', 1)[0]) == nn): return True
    if ' + ' in raw_it and '+' not in (q or '') and any(norm_q(p) == qn for p in raw_it.split(' + ')): return True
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

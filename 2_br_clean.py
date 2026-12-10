# BUILD: v4.0-reject-letterless-and-digit-edition-stubs | DATE: 2026-12-10 11:05
# ENCODING: UTF-8 (no BOM)
# CODE: (br_clean_2_v40_rejects_letterless_and_digit_edition_stubs_u8) — Rejects letterless numeric stubs and leading digit edition fragments after cleaning

import re, unicodedata

RE_PREFIX = re.compile(r'^(?:[»√*!?#TТ]\s*·\s*|\[\s*Опрос\s*\]\s*|1[СC]\s+|авторская\s+(?:CD|DL)\s+|№\d+\.?\s+|[^A-Za-zА-Яа-яЁё0-9\[(]+)+', re.I)
RE_ED = re.compile(r'\b(?:definitive|enhanced|remastered|remaster|redux|game\s+of\s+the\s+year|goty|complete|(?<!for\s)(?<!White\s)(?<!Sunday\s)gold|deluxe|anniversary|classic|(?<!Stickmin\s)collection|(?<!Butterfly\s)(?<!Flower\s)collectors?(?:\'s)?|editon|edition|director\'?s\s*cut|directors\s*cut|next\s*gen|plus|soundtrack|ultimate\s+hd|(?:the\s+)?ultimate\s+box|game\s+of\s+the\s+yorha|bfg|atomic|upper\s+echelon|season\s+update|windows(?:\s+edition)?|windows[\s-]+native\s+версия|(?:золотое|серебряное|платиновое|коллекционное|полное|расширенное|подарочное|специальное)\s+издание)\b', re.I)
RE_LEAD_TAGS = re.compile(r'^(?:\[[^\]]+\]\s*|\[[A-Za-z]+\[)+')
RE_SEP = re.compile(r'\s*(?:\+|,(?!\d{3}\b))\s*')
RE_TAIL_VER = re.compile(r'(?:\s+(?:v?\.?\d+\.\d+(?:[\.\d\w-]*)?|build\s*\d+|update\s*\d+|gog|steam|версия|обновлено|version|ver|patch|v))+$', re.I)
RE_TAIL_LET = re.compile(r'(?<!\bof)\s+[RCLPG]$', re.I)
RE_CJK = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+')
_ROM_EQ = {'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10', 'xi': '11', 'xii': '12', 'xiii': '13', 'xiv': '14', 'xv': '15', 'xvi': '16'}
_AR_ROM = {'1': 'I', '2': 'II', '3': 'III', '4': 'IV', '5': 'V'}

_ABBR_RULES = (
    (r'\b(?:Warhammer\s+40[\s,.]?000|Warhammer\s+40k|W40k|Warhammer\s+DOW)\b', 'Warhammer 40,000'),
    (r'\bDoW\s+(Dark\s+Crusade|Soulstorm|Winter\s+Assault)\b', r'Warhammer 40,000 Dawn of War \1'),
    (r'\bH\.A\.W\.X\.?', 'HAWX'), (r'\bEnd\s+War\b', 'EndWar'),
    (r'^(Splinter Cell|Ghost Recon|Rainbow Six|EndWar|HAWX)\b', r"Tom Clancy's \1"),
    (r'\bTES\s*([1-5IVX]+)\b', r'The Elder Scrolls \1'), (r'(?<!The\s)(?<!An\s)\bElder\s+Scrolls\b', 'The Elder Scrolls'),
    (r'^Morrowind$', 'The Elder Scrolls III Morrowind'), (r'^Oblivion$', 'The Elder Scrolls IV Oblivion'), (r'^Skyrim$', 'The Elder Scrolls V Skyrim'),
    (r'^The\s+Elder\s+Scrolls\s+(?:III|3)$', 'The Elder Scrolls III Morrowind'), (r'^The\s+Elder\s+Scrolls\s+(?:IV|4)$', 'The Elder Scrolls IV Oblivion'),
    (r'^The\s+Elder\s+Scrolls\s+(?:V|5)(?:\s+Skyrim(?:\s+(?:Special|Legendary|SSE|SLE))?)?$', 'The Elder Scrolls V Skyrim'),
    (r'^(?:CS(?:\s+1\.6)?|Counter[\s-]+S(?:tr|rt)ike\s*1\.6)$', 'Counter-Strike 1.6'),
    (r'^(?:CS[\s:]*S|CSS|Counter[\s-]+Strike\s+Sour[sc]e)(?:\s+v?\.?\d+.*)?$', 'Counter-Strike Source'),
    (r'\bGTA\s*3\b', 'Grand Theft Auto III'), (r'\bGTA\s*4\b', 'Grand Theft Auto IV'),
    (r'\bGTA\s+SA\b', 'Grand Theft Auto San Andreas'), (r'\bGTA\s+VC\b', 'Grand Theft Auto Vice City'), (r'\bGTA\b', 'Grand Theft Auto'),
    (r'^(?:CoD\s*4|Call\s+of\s+Dury\s+4)(?:\s+Modern\s+Warfare)?$', 'Call of Duty 4 Modern Warfare'), (r'^CoD\b', 'Call of Duty'),
    (r'\bNFS\b', 'Need for Speed'), (r'^Speed\s+(?=(?:3\s+Hot|Hot\s+Pursuit|ProStreet|Shift|The\s+Run|Undercover|Underground|Carbon|Most\s+Wanted)\b)', 'Need for Speed '),
    (r'\bPro\s+Evoloution\s+Soccer\b', 'Pro Evolution Soccer'), (r'\beFootball\s+(?:PES|Pro\s+Evolution\s+Soccer)\b', 'Pro Evolution Soccer'),
    (r'\bPES\s*(0[5-9]|1[0-9])\b', r'Pro Evolution Soccer 20\1'), (r'\bPES\s*(20\d{2}|[56])\b', r'Pro Evolution Soccer \1'),
    (r'(?<!The\s)\b(?:Sims|Симс)\s*([234])\b', r'The Sims \1'), (r'\bThe\s+Sims\s*(?:II|2)\b', 'The Sims 2'), (r'\bThe\s+Sims\s*(?:III|3)\b', 'The Sims 3'), (r'\bThe\s+Sims\s*(?:IV|4)\b', 'The Sims 4'),
    (r'\b(?:S\.?T\.?A\.?L\.?K\.?E\.?R\.?|С\.?Т\.?А\.?Л\.?К\.?Е\.?Р\.?|Сталкер[а]?|Stalker)\s*(?:ТЧ|SHOC|Тен[ьи]\s+Чернобыля|Shado[vw]\s+of\s+[CS]hernobyl)\b', 'S.T.A.L.K.E.R. Shadow of Chernobyl'),
    (r'\b(?:S\.?T\.?A\.?L\.?K\.?E\.?R\.?|С\.?Т\.?А\.?Л\.?К\.?Е\.?Р\.?|Сталкер[а]?|Stalker)\s*(?:ЗП|COP|Зов\s+Припяти)\b', 'S.T.A.L.K.E.R. Call of Pripyat'),
    (r'\b(?:S\.?T\.?A\.?L\.?K\.?E\.?R\.?|С\.?Т\.?А\.?Л\.?К\.?Е\.?Р\.?|Сталкер[а]?|Stalker)\s*(?:ЧН|CS|Чистое\s+Небо)\b', 'S.T.A.L.K.E.R. Clear Sky'),
    (r'^(?:Stalker(?:\'?а)?|Сталкер[а]?|С\.?Т\.?А\.?Л\.?К\.?Е\.?Р\.?(?:\'?а)?|S\.?T\.?A\.?L\.?K\.?E\.?R\.?)$', 'S.T.A.L.K.E.R.'),
    (r'^Ведьмак(?:\s+([23]))?$', lambda m: f"The Witcher {m.group(1)}" if m.group(1) else 'The Witcher'),
    (r'\b(?:Command\s+and\s+Conquer|C&C|CNC)\b', 'Command & Conquer'), (r'\bMTW2\b|\bM2TW\b|\bMedieval\s+2\s+(?:TW|Total\s+War)\b', 'Medieval II Total War'),
    (r'\bCiv(?:ilisation)?\s*([345IVX]+)\b', r'Civilization \1'),
    (r'(?:^|\b)(?:HOMM|Геро[иев]+(?:\s+Меча\s+и\s+Магии)?)\s*([2-5IVX]+)\b', r'Heroes of Might and Magic \1'),
    (r'^Heroes\s*([2-5IVX]+)\b', r'Heroes of Might and Magic \1'),
    (r'^Warcraft\s+III\s+Reign\s+of\s+Chaos.*$', 'Warcraft III'), (r'\bWarCr(?:aw|a)ft\s*(?:3|III)\s*(?:TFT|Frozen\s+Throne)\b', 'Warcraft III The Frozen Throne'), (r'\bWarCr(?:aw|a)ft\s*3\b', 'Warcraft III'),
    (r'\bNWN\s*2\b', 'Neverwinter Nights 2'), (r'^NWN$', 'Neverwinter Nights'), (r'^FALLOUT\s*3$', 'Fallout 3'),
    (r'\bX3\s+Земной\s+конфликт\b', 'X3 Terran Conflict'), (r'\bMount\s*(?:&|and)\s*Blade\b', 'Mount & Blade'),
    (r'\b(?:ArmA\s*II|Armed\s+Assault\s*2)\b', 'Arma 2'), (r'\bArmA\s*3\b', 'Arma 3'), (r'\bBiohazard\b', 'Resident Evil'),
    (r'\bAliens\s+(?:versus\s+)?vs\.?\s+Predators?\b', 'Aliens vs. Predator'), (r'\bAliens\s+versus\s+Predators?\b', 'Aliens vs. Predator'),
    (r'^Railworks(?:\s*3)?$', 'Train Simulator'), (r'^WWF\s+Raw$', 'WWE Raw'), (r'^Gothic\s+I$', 'Gothic'), (r'^Gothic\s+2$', 'Gothic II'),
)

def pick_prim(head):
    head = re.sub(r'^[!\s/\\|]+', '', head or '')
    head = re.sub(r'^(?:[1-9]\d?)\.(?=\s*[A-Za-zА-Яа-яЁё])', '', head).strip()
    head = re.sub(r'^[1-9]\s+(?=[A-ZА-ЯЁ][a-zа-яё]{2,})', '', head).strip()
    if head.count(';') >= 2:
        head = head.split(';', 1)[0].strip()
    pts = [p.strip() for p in re.split(r'\s+(?:/|\|)\s+', head) if p.strip()]
    if len(pts) == 1 and '/' in pts[0] and not re.search(r'(?:\b\d+/\d+|\b4k/hd\b)', pts[0], re.I):
        sp = [p.strip() for p in pts[0].split('/') if len(p.strip()) >= 4]
        if len(sp) >= 2:
            pts = sp
    if len(pts) > 1:
        lat = next((p for p in pts if not RE_CJK.search(p) and not re.search(r'[А-Яа-яЁё]', p) and not re.match(r'^\?{2,}', p) and re.search(r'[A-Za-z]{2,}', p)), '')
        if lat: return lat
    return pts[0] if pts else head.strip()

def _norm_abbr(s):
    for pat, rep in _ABBR_RULES:
        s = re.sub(pat, rep, s, flags=re.I)
    s = re.sub(r'\bOf\b', 'of', s)
    s = re.sub(r'(?<!Live\s)\bFor\b', 'for', s)
    return re.sub(r'\b(The Elder Scrolls)\s+([1-5])\b', lambda m: f"{m.group(1)} {_AR_ROM[m.group(2)]}", s, flags=re.I)

def _dedup_tail_num(s):
    s = re.sub(r'^(.{8,35}?)\s+\1\b', r'\1', s, flags=re.I)
    if m := re.match(r'^(.+?)\s+([IVX]{1,4}|\d{1,2})\s+\1\s+([IVX]{1,4}|\d{1,2})(.*)$', s, re.I):
        n1, n2 = m.group(2).lower(), m.group(3).lower()
        if _ROM_EQ.get(n1, n1) == _ROM_EQ.get(n2, n2):
            s = f"{m.group(1)} {m.group(2).upper() if n1 in _ROM_EQ else m.group(3).upper()}{m.group(4)}"
    if m := re.match(r'^(.+?)\s+([IVX]{1,4}|\d{1,2})\s+([IVX]{1,4}|\d{1,2})$', s, re.I):
        n1, n2 = m.group(2).lower(), m.group(3).lower()
        if _ROM_EQ.get(n1, n1) == _ROM_EQ.get(n2, n2):
            return f"{m.group(1)} {m.group(2).upper() if n1 in _ROM_EQ else m.group(3).upper()}"
    return s

def clean_b(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[`’´]', "'", pick_prim(s)).lstrip('\\/! ')
    if not re.search(r'[A-Za-zА-Яа-яЁё]', s): return ''
    if re.match(r'^(?:авторская(?:\s+раздача)?|горячая|игр\s+о\s+мафии|занимательных\s+головоломок|\d{1,2}\s+(?:special|edition|remastered|collection))$', s, re.I): return ''
    s = RE_ED.sub('', re.sub(r'[®™©]+', '', s))
    if RE_CJK.search(s) and re.search(r'[A-Za-z]{3,}', s): s = RE_CJK.sub(' ', s)
    if re.search(r'[A-Za-z]{5,}', s) and re.search(r'[А-Яа-яЁё]{4,}', s): s = re.sub(r'[А-Яа-яЁё]+', ' ', s)
    s = re.sub(r'(?:\s+патчи\s+и\s+прочее.*|\s+\d+\s+в\s+1(?:\s+Pack)?.*|\s+и\s+т\.?\s*п\.?)$', '', s, flags=re.I)
    s = re.sub(r'\s*[-–—:]+\s*', ' ', re.sub(r'[()\[\]~～"«»]+', ' ', re.sub(r'\(\d{1,2}\)', ' ', re.sub(r'\?{2,}', ' ', s)))).strip(' -–—:,+.*?/#•·\\!')
    s = re.sub(r'(?:\s+ч\.?\s*\d+|\s+\'s|\s+the)+$', '', s, flags=re.I).strip(' -–—:,+.*?/#•·\\!')
    s = RE_TAIL_LET.sub('', RE_TAIL_VER.sub('', s).strip(' -–—:,+.*?/#•·\\!')).strip(' -–—:,+.*?/#•·\\!')
    s = re.sub(r'(\.[A-Za-z])(\d)', r'\1 \2', re.sub(r'\b(\d+)\s+(я|й|е|го|му)\b', r'\1-\2', s, flags=re.I))
    s = re.sub(r'\b(I{1,3}|IV|V|VI{0,3}|IX|X)\.(?=\s|$)', r'\1', s)
    s = re.sub(r'^([A-Z]{2,5})([2-9])\b', r'\1 \2', s)
    out = _dedup_tail_num(_norm_abbr(re.sub(r'\s{2,}', ' ', s).strip(' -–—:,+.*?/#•·\\!')))
    if not re.search(r'[A-Za-zА-Яа-яЁё]', out): return ''
    return out + '.' if re.search(r'(?:\.[A-Za-zА-Яа-яЁё]){2,}$', out) else out

def get_franchise(p0):
    c0 = clean_b(p0)
    if ':' in p0: return clean_b(p0.split(':', 1)[0])
    m_num = re.sub(r'\s+(?:\d+|I{1,3}|IV|V|VI{0,3}|IX|X)$', '', c0).strip()
    return m_num if (m_num and m_num != c0) else (re.sub(r'^(?:The\s+)?Ultimate\s+', '', c0, flags=re.I).strip() or c0)

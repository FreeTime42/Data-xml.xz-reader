# BUILD: v1.8-strip-hd-digital-classic-gold-update-the-game | DATE: 2026-12-11 13:40
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_game_core_v18_extra_tails_u8) — Strips trailing HD, Digital, Classic, Gold, Update, and The Game suffixes so releases merge into their main game branch

import re

_LEAD_SYM = re.compile(
    r'^(?:[\s\xa0]+|\[\s*(?:Опрос|DL|CD|DVD|ISO)\s*\]|[»√·•*!?#\-–—]+|[TТ](?=[\s\xa0]*[·•\-–—»√#]))+',
    re.I,
)
_STATUS_TAG = re.compile(
    r'(?:^|\s)\[\s*(?:В\s+разработке|Early\s+Access|Ранний\s+доступ|Некондиционная\s+раздача|Демоверсия|Demo)\s*\](?=\s|$)',
    re.I,
)
_PACK_TAG = re.compile(
    r'(?:^|\s)\[\s*(?:Антология|Сборник|Anthology|Collection)\s*\](?=\s|$)',
    re.I,
)
_PART_TAG = re.compile(
    r'\s*\[\s*ч\.?\s*\d+(?:\s*[-–—]\s*\d+)?\s*\]\s*',
    re.I,
)
_TAIL_START = re.compile(
    r'\s+(?:'
    r'\[(?:P|L|L2|D|RUS|ENG|JPN|MULTI|RePack|Portable|P2P|GOG|Scene|Steam|Rip|ISO|Update|Patch|DLC)[^\]]*\]'
    r'|\((?:19\d\d|20\d\d)(?:[\s—–-]+(?:19\d\d|20\d\d))?\s*,[^)]*\)'
    r'|\((?:v?\.?\d+(?:[.,]\d+)+|build\s*\d+|update\s*\d+)[^)]*\)'
    r')',
    re.I,
)
_TRAIL_BR = re.compile(
    r'\s*(?:\[[^\]]+\]|\((?:19\d\d|20\d\d)[^)]*\))\s*$',
    re.I,
)
_EDITION_SPACE = re.compile(
    r'(?:(?::|\s+[-–—])\s*|\s+)(?:'
    r'(?:Digital\s+Deluxe|Collector[\'\u2019]?s|Collectors|Deluxe|Gold|Complete|Platinum|Special|Enhanced|Ultimate|Premium|Game\s+of\s+the\s+Year|Definitive|Extended|Anniversary|Limited|Soundtrack|Supporter|Legendary|Save\s+the\s+World|Royal)\s+Edition'
    r'|Коллекционное\s+издание'
    r')\s*$',
    re.I,
)
_EDITION_DELIM = re.compile(
    r'(?::\s*|\s+[-–—]\s+)(?:'
    r'Director[\'\u2019]?s\s+Cut|The\s+Complete\s+Collection|Digital\s+Deluxe|Collection|Gold|Complete|Deluxe|Enhanced'
    r')\s*$',
    re.I,
)
_EXTRA_TAIL = re.compile(
    r'(?:(?::|\s+[-–—+])\s*|\s+)(?:'
    r'(?<!Remake\s)HD|Digital|Classic|Gold|Update|The\s+Game'
    r')\s*$',
    re.I,
)
_HAS_CYR = re.compile(r'[а-яё]', re.I)
_HAS_LAT = re.compile(r'[a-z]{2,}', re.I)

def _clean_part_and_ed(s):
    t = _PART_TAG.sub(' ', s).strip(' .,-–—:|/')
    for _ in range(4):
        nt = _TRAIL_BR.sub('', t).strip(' .,-–—:|/')
        nt = _EDITION_SPACE.sub('', nt).strip(' .,-–—:|/')
        nt = _EDITION_DELIM.sub('', nt).strip(' .,-–—:|/')
        nt = _EXTRA_TAIL.sub('', nt).strip(' .,-–—:|/')
        if nt and nt != t and len(nt) >= 3:
            t = nt
        else:
            break
    return t if len(t) >= 2 else s

def _split_bilingual(title):
    if ' / ' not in title:
        return [_clean_part_and_ed(title)]
    parts = [_clean_part_and_ed(p.strip(' -–—:|/')) for p in title.split(' / ') if p.strip(' -–—:|/')]
    if len(parts) < 2:
        return [_clean_part_and_ed(title)]
    en_p = next((p for p in parts if _HAS_LAT.search(p) and not _HAS_CYR.search(p)), None)
    if not en_p:
        en_p = parts[0]
    aliases = [en_p] + [p for p in parts if p.lower() != en_p.lower()]
    return aliases

def extract_standard_core(raw, fcat=''):
    t = (raw or '').replace('\xa0', ' ').strip()
    t = _LEAD_SYM.sub('', t).strip()
    fc_l = (fcat or '').lower()
    is_pack_cat = ('поиск предметов' in fc_l) or ('hidden object' in fc_l) or ('приключения и квесты' in fc_l) or ('антологии и сборники' in fc_l)
    is_pack = bool(_PACK_TAG.search(t)) or is_pack_cat
    t = _PACK_TAG.sub(' ', t)
    t = _STATUS_TAG.sub(' ', t)
    t = re.sub(r'\s{2,}', ' ', t).strip()
    m = _TAIL_START.search(t)
    if m and m.start() >= 2:
        t = t[:m.start()].strip()
    for _ in range(4):
        nt = _TRAIL_BR.sub('', t).strip()
        if nt and nt != t and len(nt) >= 2:
            t = nt
        else:
            break
    t = t.rstrip(' -–—:|/')
    if not t:
        return ['Без названия'], is_pack
    return _split_bilingual(t), is_pack

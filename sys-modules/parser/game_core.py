# BUILD: v1.0-standard-game-core-extractor | DATE: 2026-12-11 12:24
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_game_core_v10_u8) — Strips tracker status prefixes and technical release tails ([P], [L], language tags, (Year, Genre), [Portable]/[P2P]/[GOG]/[Scene]) while keeping edition names intact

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
_TAIL_START = re.compile(
    r'\s+(?:'
    r'\[(?:P|L|L2|D|RUS|ENG|JPN|MULTI|RePack|Portable|P2P|GOG|Scene|Steam|Rip|ISO|Update|Patch|DLC)[^\]]*\]'
    r'|\((?:19\d\d|20\d\d)(?:[\s—–-]+(?:19\d\d|20\d\d))?\s*,[^)]*\)'
    r'|\((?:v?\.?\d+(?:[.,]\d+)+|build\s*\d+|update\s*\d+)[^)]*\)'
    r')',
    re.I,
)
_TRAIL_BR = re.compile(
    r'\s*(?:\[(?:Portable|P2P|GOG|Scene|RePack|Steam|Rip|RUS|ENG)[^\]]*\]|\((?:19\d\d|20\d\d)[^)]*\))\s*$',
    re.I,
)

def extract_standard_core(raw, fcat=''):
    t = (raw or '').replace('\xa0', ' ').strip()
    t = _LEAD_SYM.sub('', t).strip()
    is_pack = bool(_PACK_TAG.search(t))
    t = _PACK_TAG.sub(' ', t)
    t = _STATUS_TAG.sub(' ', t)
    t = re.sub(r'\s{2,}', ' ', t).strip()
    m = _TAIL_START.search(t)
    if m and m.start() >= 2:
        t = t[:m.start()].strip()
    for _ in range(3):
        nt = _TRAIL_BR.sub('', t).strip()
        if nt and nt != t and len(nt) >= 2:
            t = nt
        else:
            break
    t = t.rstrip(' -–—:|/')
    if not t:
        return ['Без названия'], is_pack
    return [t], is_pack

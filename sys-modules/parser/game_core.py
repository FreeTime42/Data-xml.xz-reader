# BUILD: v1.1-bilingual-english-primary-and-alias | DATE: 2026-12-11 12:38
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_game_core_v11_bilingual_en_primary_u8) — Splits bilingual 'EN / RU' titles so English is primary for branch and Steam while localized alias remains in branches[1] for search and patch matching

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
_HAS_CYR = re.compile(r'[а-яё]', re.I)
_HAS_LAT = re.compile(r'[a-z]{2,}', re.I)

def _split_bilingual(title):
    if ' / ' not in title:
        return [title]
    parts = [p.strip(' -–—:|/') for p in title.split(' / ') if p.strip(' -–—:|/')]
    if len(parts) < 2:
        return [title]
    en_p = next((p for p in parts if _HAS_LAT.search(p) and not _HAS_CYR.search(p)), None)
    if not en_p:
        en_p = parts[0]
    aliases = [en_p] + [p for p in parts if p.lower() != en_p.lower()]
    return aliases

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
    return _split_bilingual(t), is_pack

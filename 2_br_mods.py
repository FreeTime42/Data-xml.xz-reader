# BUILD: v1.6-block-publisher-parens-and-addons-suffix | DATE: 2026-12-09 15:26
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v16_blocks_publisher_parens_and_addons_suffix_u8) — Ignores publisher/locale parentheses like (Акелла, ENG, NEM) and extracts base game from 'Game - Аддоны' in extract_mods_game()

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_sp = spec_from_file_location('br_clean2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2_br_clean.py'))
_bc = module_from_spec(_sp); _sp.loader.exec_module(_bc)
clean_b = _bc.clean_b

RE_TECH = re.compile(r'^(?:RUS|ENG|NEM|GER|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|SPA|ITA|P|L|DL|P2P|Scene|ISO|RIP|GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|NoCD|Update|Patch|Fixed\s+Patch|Официальн(?:ые|ый)\s+патч[и]?|DLC|Аддон(?:ы)?|Addons?|Maps?|PS3|PS4|PS5|Switch|Xbox|Guide|Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Other|Save|CODEX|PLAZA|RUNE|TENOKE|EMPRESS|FLT|DODI|FitGirl|Full|Space|Pack|Plugins?|Interface|BAIN\s*ready|NMM\s*версии|RELEASE\s*\d*|lite|ENBseries.*|Full\s+CarsPack|Windows|Linux|MacOS|DOS|нет|2D|3D)$', re.I)
RE_LANG_COMBO = re.compile(r'^(?:RUS|ENG|NEM|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA)(?:\s*[+/,]\s*(?:RUS|ENG|NEM|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA|\d+))+$', re.I)
RE_PUB_PAR = re.compile(r'(?:\b(?:Акелла|1[СC]|Бука|Новый\s+Диск|Руссобит(?:-М)?|Фаргус|Триада|7\s*Волк|Snowball|GSC|Nival|Larian|Ubisoft|EA|Valve)\b|\b(?:ENG|RUS|NEM|GER|FRA|SPA|ITA|MULTI)\b\s*,)', re.I)
RE_COUNT_TOK = re.compile(r'^(?:[<>~+]?\s*\d+\s*\+?\s*(?:maps?|карт[ыа]?|tracks?|трек(?:ов|и)|песен|skins?|скин(?:ов|ы)|cars?|авто|mods?|мод(?:ов|ы)|missions?|мисси[йя]|levels?|уровн(?:ей|и)|saves?|сейв(?:ов|ы))|[<>~]\s*\d+[a-zа-яё]*)$', re.I)

def pick_brackets(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if RE_TECH.match(inner) or RE_LANG_COMBO.match(inner) or re.match(r'^(?:v|b|r)?\d', inner, re.I) or re.match(r'^[A-ZА-ЯЁ]{2,4}$', inner) or re.search(r'\b(?:mod|мод|patch|патч|текст|звук|озвучка|release|bain|nmm|enb)\b', inner, re.I): continue
        for seg in re.split(r'\s*[,/]\s*', re.split(r'\s*[,/]\s*(?=\d|v?\d|b\d|build|upd|патч)', inner, maxsplit=1, flags=re.I)[0]):
            raw_s = seg.strip()
            if not raw_s or RE_COUNT_TOK.match(raw_s): continue
            cb = clean_b(raw_s) or raw_s
            if len(cb) >= 3 and not RE_TECH.match(cb) and not RE_LANG_COMBO.match(cb) and not RE_COUNT_TOK.match(cb) and cb.lower() != 'final' and not re.match(r'^(?:v|b|r)?[\d.]+$', cb, re.I) and not re.match(r'^[A-ZА-ЯЁ]{2,4}$', cb) and cb not in out: out.append(cb)
    return out[:6]

def _pick_parens(txt):
    for m_p in re.finditer(r'\(([^()]{4,140})\)', txt):
        inn = m_p.group(1).strip()
        if RE_TECH.match(inn) or RE_LANG_COMBO.match(inn) or RE_PUB_PAR.search(inn) or RE_COUNT_TOK.match(inn) or re.match(r'^(?:\d{4}|v?\d|b\d|beta|alpha|final|rus|eng|nem|space|ground|lite)', inn, re.I): continue
        if ' — ' in inn and '/' in inn:
            base, subs = inn.split(' — ', 1)
            return [f"{clean_b(base)} {clean_b(s)}" for s in subs.split('/') if len(clean_b(s)) >= 2][:4]
        cb = clean_b(inn)
        if len(cb) >= 4 and not RE_TECH.match(cb) and not RE_COUNT_TOK.match(cb) and not re.match(r'^\d+$', cb): return [cb]
    return []

def extract_mods_game(no_lead):
    if re.match(r'^Windows\s+7\s+Games\s+for\b', no_lead, re.I):
        return ['Windows 7 Games']
    no_lead = re.sub(r'^(?:\([^)]+\)\s*|(?:Аддон(?:ы)?|Addons?)\s+)+', '', no_lead, flags=re.I).strip()
    head = re.split(r'\s*(?:\(|\[|\\)', no_lead, maxsplit=1)[0].strip()
    if m_ad := re.match(r'^(.+?)\s+[-–—]\s+(?:Аддон(?:ы)?|Addons?|Мод(?:ы)?|Mods?)\b', head, re.I):
        cb = clean_b(m_ad.group(1))
        if len(cb) >= 3 and not RE_TECH.match(cb): return [cb]
    if ':' in head:
        left, right = head.split(':', 1)
        if not re.search(r'\b(?:mod|мод|pack|пак|сборник|patch|патч|maps?|карты|аддон|addon)\b', left, re.I) and re.search(r'\b(?:mod|мод|pack|пак|сборник|patch|патч|тачко|авто|cars|tracks|dlc)\b', right, re.I):
            cb = clean_b(left)
            if len(cb) >= 4: return [cb]
    if p_gs := _pick_parens(no_lead): return p_gs
    if b_gs := pick_brackets(no_lead): return b_gs
    if m_for := re.search(r'\b(?:Mod|Мод|дополнен(?:ие|ий)|модов|плагинов)\s+(?:for|для|на)\s+([^(\[\]]+)', no_lead, re.I):
        cb = clean_b(m_for.group(1))
        if len(cb) >= 3: return [cb]
    if len(m_sp := re.split(r'\s+(?:-|–|—|:)\s+', head, maxsplit=1)) == 2 and re.search(r'\b(?:mod|мод|v?\d+\.\d+)\b', m_sp[0], re.I):
        cb = clean_b(re.sub(r'\s+(?:v?\d+\.\d+.*|full|multi|beta|alpha)$', '', m_sp[1], flags=re.I))
        if len(cb) >= 3: return [cb]
    if m_emb := re.search(r'\b(?:Mod|Мод)\s+(?:v?[\d.X]+\s+)?((?:Star Wars|Warhammer|Resident Evil|Fallout|Elder Scrolls|Half[- ]Life|Grand Theft Auto|Call of Duty|Battlefield|Stalker|S\.T\.A\.L\.K\.E\.R\.)[^(\[\]\\]*)', head, re.I):
        cb = clean_b(re.sub(r'\s+(?:v?\d+\.\d+.*|full|multi|beta|alpha)$', '', m_emb.group(1), flags=re.I))
        if len(cb) >= 4: return [cb]
    return []

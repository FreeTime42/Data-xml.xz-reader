# BUILD: v1.3-block-os-bracket-tags-and-win7-pack | DATE: 2026-12-09 12:15
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v13_blocks_os_tags_in_brackets_and_groups_win7_pack_u8) — Adds OS/platform names (Windows, Linux, MacOS, DOS, JPN) to RE_TECH and keeps Windows 7 Games pack as a single branch

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_sp = spec_from_file_location('br_clean2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2_br_clean.py'))
_bc = module_from_spec(_sp); _sp.loader.exec_module(_bc)
clean_b = _bc.clean_b

RE_TECH = re.compile(r'^(?:RUS|ENG|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|GER|SPA|ITA|P|L|DL|P2P|Scene|ISO|RIP|GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|NoCD|Update|Patch|Fixed\s+Patch|Официальн(?:ые|ый)\s+патч[и]?|DLC|Maps?|PS3|PS4|PS5|Switch|Xbox|Guide|Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Other|Save|CODEX|PLAZA|RUNE|TENOKE|EMPRESS|FLT|DODI|FitGirl|Full|Space|Pack|Plugins?|Interface|BAIN\s*ready|NMM\s*версии|RELEASE\s*\d*|lite|ENBseries.*|Full\s+CarsPack|Windows|Linux|MacOS|DOS|нет|2D|3D)$', re.I)
RE_LANG_COMBO = re.compile(r'^(?:RUS|ENG|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA)(?:\s*[+/]\s*(?:RUS|ENG|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA|\d+))+$', re.I)

def pick_brackets(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if RE_TECH.match(inner) or RE_LANG_COMBO.match(inner) or re.match(r'^(?:v|b|r)?\d', inner, re.I) or re.match(r'^[A-ZА-ЯЁ]{2,4}$', inner) or re.search(r'\b(?:mod|мод|patch|патч|текст|звук|озвучка|release|bain|nmm|enb)\b', inner, re.I): continue
        for seg in re.split(r'\s*[,/]\s*', re.split(r'\s*[,/]\s*(?=\d|v?\d|b\d|build|upd|патч)', inner, maxsplit=1, flags=re.I)[0]):
            cb = clean_b(seg.strip()) or seg.strip()
            if len(cb) >= 3 and not RE_TECH.match(cb) and not RE_LANG_COMBO.match(cb) and cb.lower() != 'final' and not re.match(r'^(?:v|b|r)?[\d.]+$', cb, re.I) and not re.match(r'^[A-ZА-ЯЁ]{2,4}$', cb) and cb not in out: out.append(cb)
    return out[:6]

def _pick_parens(txt):
    for m_p in re.finditer(r'\(([^()]{4,140})\)', txt):
        inn = m_p.group(1).strip()
        if RE_TECH.match(inn) or RE_LANG_COMBO.match(inn) or re.match(r'^(?:\d{4}|v?\d|b\d|beta|alpha|final|rus|eng|space|ground|lite)', inn, re.I): continue
        if ' — ' in inn and '/' in inn:
            base, subs = inn.split(' — ', 1)
            return [f"{clean_b(base)} {clean_b(s)}" for s in subs.split('/') if len(clean_b(s)) >= 2][:4]
        cb = clean_b(inn)
        if len(cb) >= 4 and not RE_TECH.match(cb): return [cb]
    return []

def extract_mods_game(no_lead):
    if re.match(r'^Windows\s+7\s+Games\s+for\b', no_lead, re.I):
        return ['Windows 7 Games']
    head = re.split(r'\s*(?:\(|\[|\\)', no_lead, maxsplit=1)[0].strip()
    if ':' in head:
        left, right = head.split(':', 1)
        if not re.search(r'\b(?:mod|мод|pack|пак|сборник|patch|патч|maps?|карты)\b', left, re.I) and re.search(r'\b(?:mod|мод|pack|пак|сборник|patch|патч|тачко|авто|cars|tracks|dlc)\b', right, re.I):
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

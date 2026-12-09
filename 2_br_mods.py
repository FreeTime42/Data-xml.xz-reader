# BUILD: v1.0-mods-branch-extractor-module | DATE: 2026-12-09 11:30
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v10_extracts_base_games_from_mods_releases_u8) — Standalone <2KB module extracting target game branches from [Mods]/[Mod]/[Mods + Patches] release titles

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_sp = spec_from_file_location('br_clean2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2_br_clean.py'))
_bc = module_from_spec(_sp); _sp.loader.exec_module(_bc)
clean_b = _bc.clean_b

RE_TECH = re.compile(r'^(?:RUS|ENG|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|GER|SPA|ITA|P|L|DL|P2P|Scene|ISO|RIP|GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|NoCD|Update|Patch|Fixed\s+Patch|Официальн(?:ые|ый)\s+патч[и]?|DLC|Maps?|PS3|PS4|PS5|Switch|Xbox|Guide|Mods?(?:\s*\+\s*Patches)?|Other|Save|CODEX|PLAZA|RUNE|TENOKE|EMPRESS|FLT|DODI|FitGirl|Full|Space)$', re.I)

def pick_brackets(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if RE_TECH.match(inner) or re.match(r'^v?\d', inner, re.I) or re.search(r'\b(?:mod|мод|patch|патч|текст|звук|озвучка)\b', inner, re.I): continue
        for seg in re.split(r'\s*[,/]\s*', re.split(r'\s*,\s*(?=\d|v?\d|build|upd|патч)', inner, maxsplit=1, flags=re.I)[0]):
            cb = clean_b(seg.strip()) or seg.strip()
            if len(cb) >= 2 and not RE_TECH.match(cb) and cb.lower() != 'final' and not re.match(r'^v?[\d.]+$', cb, re.I) and cb not in out: out.append(cb)
    return out[:6]

def extract_mods_game(no_lead):
    if b_gs := pick_brackets(no_lead): return b_gs
    if m_for := re.search(r'\b(?:Mod|Мод)\s+(?:for|для)\s+([^(\[\]]+)', no_lead, re.I):
        cb = clean_b(m_for.group(1))
        if len(cb) >= 3: return [cb]
    for m_p in re.finditer(r'\(([^()]{4,140})\)', no_lead):
        inn = m_p.group(1).strip()
        if re.match(r'^(?:\d{4}|v?\d|beta|alpha|final|rus|eng|space|ground)', inn, re.I): continue
        if ' — ' in inn and '/' in inn:
            base, subs = inn.split(' — ', 1)
            return [f"{clean_b(base)} {clean_b(s)}" for s in subs.split('/') if len(clean_b(s)) >= 2][:4]
        cb = clean_b(inn)
        if len(cb) >= 3 and not RE_TECH.match(cb): return [cb]
    head = re.split(r'\s*(?:\(|\[|\\)', no_lead, maxsplit=1)[0].strip()
    if len(m_sp := re.split(r'\s+(?:-|–|—|:)\s+', head, maxsplit=1)) == 2 and re.search(r'\b(?:mod|мод|v?\d+\.\d+)\b', m_sp[0], re.I):
        cb = clean_b(re.sub(r'\s+(?:v?\d+\.\d+.*|full|multi|beta|alpha)$', '', m_sp[1], flags=re.I))
        if len(cb) >= 3: return [cb]
    if m_emb := re.search(r'\b(?:Mod|Мод)\s+(?:v?[\d.X]+\s+)?((?:Star Wars|Warhammer|Resident Evil|Fallout|Elder Scrolls|Half[- ]Life|Grand Theft Auto|Call of Duty|Battlefield|Stalker|S\.T\.A\.L\.K\.E\.R\.)[^(\[\]\\]*)', head, re.I):
        cb = clean_b(re.sub(r'\s+(?:v?\d+\.\d+.*|full|multi|beta|alpha)$', '', m_emb.group(1), flags=re.I))
        if len(cb) >= 4: return [cb]
    return []

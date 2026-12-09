# BUILD: v4.2-strip-alt-title-parens-in-single-releases | DATE: 2026-12-09 13:26
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v42_strips_alt_title_parens_in_single_releases_u8) — Strips parenthesized alternate regional titles in non-pack single releases so they merge cleanly with the primary game branch

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_DIR = os.path.dirname(os.path.abspath(__file__))
def _imp(fn, nm):
    sp = spec_from_file_location(nm, os.path.join(_DIR, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

_bc, _bm = _imp('2_br_clean.py', 'br_clean2'), _imp('2_br_mods.py', 'br_mods2')
RE_PREFIX, RE_ED, RE_LEAD_TAGS, RE_SEP, pick_prim, clean_b, get_franchise = _bc.RE_PREFIX, _bc.RE_ED, _bc.RE_LEAD_TAGS, _bc.RE_SEP, _bc.pick_prim, _bc.clean_b, _bc.get_franchise
RE_TECH_TAG, _pick_bracket_games, extract_mods_game = _bm.RE_TECH, _bm.pick_brackets, _bm.extract_mods_game

RE_VR_ONLY = re.compile(r'(?:\bvr\s*only\b|\bonly\s*vr\b|только\s*vr)', re.I)
RE_STUDIO_HEAD = re.compile(r'^(?:SynthvoiceRu|GamesVoice|Mechanics\s+VoiceOver|R\.?G\.?\s*MVO|Cool-Games|Strategic\s+Music|ElikaStudio)\b\s*[-—:–]?\s*', re.I)
RE_ADDON_HEAD = re.compile(r'^(?:Все\s+)?(?:Русификатор(?:\s+(?:текста|звука|озвучки|текста\s+и\s+звука))?|Озвучка(?:\s+от)?|Модификаци[яи]|Мод(?:ы|пак)?|Mod(?:\s+for)?|Сборник(?:и)?\s+(?:модов|карт|чартов|песен|треков|кампаний|дополнений)|Сборка\s+(?:модов|дополнений)|(?:\d+\s+(?:лучших\s+)?)?Дополнительн(?:ые|ая|ый|ых)\s+(?:карты|моды|сценарии|миссии|кампаний|компаний)|Набор(?:\s+[а-яё]+){0,3}|Карты|Скины|4К\s+HD\s+скины|High\s+Quality\s+Graphics|HD\s+Textures?|Сценарии|Столы|Руководство|Guide|Прохождение|Редактор(?:\s+сохранений)?|Утилита|Патч(?:\s*\+\s*Crack)?|Patch|Дополнение|Пак)\b', re.I)
RE_ADDON_TAIL = re.compile(r'(?:\s+[-–—]\s+(?:Пакет|Русификатор|Озвучка|Перевод|Текст|Звук|Мод|Сборка|Версия|Адаптация|игровые\s+материалы|v?\d|от\s)|\s+(?:с\s+[\d.]+\s+по\s+[\d.]+|v?\d+\.\d+[\.\d\w-]*|Текст|Звук|Озвучка|Benchmark|Правильный\s+Русификатор)\b|\.\s*(?:Fan\s+Map\s+Pack|Map\s+Pack|Набор\s+.*)).*$', re.I)
RE_BARE_NUM = re.compile(r'^(?:\d+|I{1,4}|IV|V|VI{0,3}|IX|X|EX)$', re.I)

def _extract_addon_game(clean):
    no_lead = RE_LEAD_TAGS.sub('', clean).strip()
    if re.match(r'^\[(?:Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Моды)\]', clean, re.I):
        if mg := extract_mods_game(no_lead): return mg
    if m_tmod := re.match(r'^(.+?)\s+(?:Adult\s+)?(?:Mods|Моды)\s*$', re.split(r'\s*(?:\[|\()', no_lead, maxsplit=1)[0].strip(), re.I):
        cb = clean_b(m_tmod.group(1))
        if len(cb) >= 3 and not RE_ADDON_HEAD.match(cb): return [cb]
    if re.match(r'^\[(?:Patch|Патч|Mod|Мод|DLC|Update|Maps?|Other)\]', clean, re.I) and not RE_ADDON_HEAD.match(no_lead):
        if b_gs := _pick_bracket_games(no_lead): return b_gs
        base_m = pick_prim(re.split(r'\s*(?:\[|\()', no_lead, maxsplit=1)[0].strip())
        if ' - ' in base_m and re.search(r'(?:Pack|DLC|Map|Versus|игровые\s+материалы)', base_m, re.I): base_m = base_m.split(' - ', 1)[0]
        cb = clean_b(RE_ADDON_TAIL.sub('', base_m).strip())
        if len(cb) >= 3 and not re.match(r'^v?[\d.]+$', cb, re.I) and not re.search(r'\b(?:mod|patch|патч)\b', cb, re.I): return [cb]
    if m_comp := re.match(r'^(.+?)\s+(?:PC\s+)?(?:Neat\s+)?Compilation\s+of\s+(?:Patches|Mods)\b', no_lead, re.I):
        cb = re.sub(r'\s+PC$', '', clean_b(m_comp.group(1)), flags=re.I).strip()
        if len(cb) >= 3: return [cb]
    if m_ice := re.match(r'^(.+?)\s+(?:iCEnhancer|ENB)\b', no_lead, re.I):
        cb = clean_b(m_ice.group(1))
        if len(cb) >= 3: return [cb]
    if m_md := re.match(r'^.+?\b(?:Mod|Мод|Pack|Пак)\b.*?\s+для\s+(.+)$', no_lead, re.I):
        if b_gs := _pick_bracket_games(no_lead): return b_gs
        cb = clean_b(re.split(r'\s*(?:\(|\[)', m_md.group(1), maxsplit=1)[0].strip())
        if len(cb) >= 3 and not RE_TECH_TAG.match(cb): return [cb]
    if RE_STUDIO_HEAD.match(no_lead):
        if b_gs := _pick_bracket_games(no_lead): return b_gs
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', RE_STUDIO_HEAD.sub('', no_lead)).strip(' -—:–'), flags=re.I).strip(), maxsplit=1)[0].strip())
        if len(cb) >= 2 and not RE_TECH_TAG.match(cb): return [cb]
    if m_qt := re.match(r'^["«]([^"»]{4,45})["»]\s*(?:от\s+[\d.]+\s+)?для\s+(.+)$', no_lead, re.I):
        if b_gs := _pick_bracket_games(no_lead): return b_gs
        cb = clean_b(re.split(r'\s*(?:\(|\[|\.\s+(?:Инсталлятор|Фикс|Правки|Обновления|Оригинал))', m_qt.group(2), maxsplit=1, flags=re.I)[0])
        if len(cb) >= 3: return [cb]
    if re.search(r'\[[^\]]*\b(?:mod|мод)\b[^\]]*\]', no_lead, re.I) and not RE_ADDON_HEAD.match(no_lead):
        cb = clean_b(pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', no_lead, maxsplit=1)[0].strip()))
        if len(cb) >= 2: return [cb]
    is_vr_only = bool(RE_VR_ONLY.search(no_lead))
    has_vr = (not is_vr_only) and bool(re.search(r'(?:\bVR\b|\[VR\]|\(VR\))', no_lead, re.I))
    is_addon = bool(RE_ADDON_HEAD.match(no_lead)) or bool(re.search(r'\b(?:мод|моды|модификация|русификатор|сборка\s+модов|патч|руководство|дополнение|треков\s+для|карт\s+с|компаний\s+для|кампаний\s+для|mod\s+v?\d|benchmark)\b', no_lead, re.I))
    if not is_addon and not has_vr: return []
    if b_games := _pick_bracket_games(no_lead): return b_games
    if m_par := re.search(r'\(([^()]{4,140})\)', no_lead):
        inn = m_par.group(1).strip()
        if not re.match(r'^(?:\d{4}|v?\d|rus|eng|multi)', inn, re.I):
            cb = clean_b(inn)
            if len(cb) >= 3 and not RE_TECH_TAG.match(cb): return [cb]
    if has_vr and not is_addon:
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'(?:\[VR\]|\(VR\)|\bVR\s*(?:Mod|Edition|Версия)?\b)', ' ', no_lead, flags=re.I), maxsplit=1)[0].strip())
        return [cb] if cb and cb.lower() != clean_b(no_lead).lower() else []
    rest = RE_ADDON_TAIL.sub('', re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', no_lead).strip(' -—:–'), flags=re.I).strip(), maxsplit=1)[0].strip()).strip()
    if ':' in rest and re.search(r'\b(?:Pack|Mod|Пак|Мод)\b', rest.split(':', 1)[1], re.I): rest = rest.split(':', 1)[0].strip()
    if re.match(r'^GRAW\s*2\s*:', rest, re.I): rest = rest.split(':', 1)[1].strip()
    if len(rest) < 2 or re.match(r'^v?[\d.]+$', rest, re.I): return []
    raw_parts = [p.strip() for p in RE_SEP.split(rest) if p.strip()]
    pref = get_franchise(raw_parts[0]) if len(raw_parts) > 1 else ''
    return [f"{pref} {clean_b(p)}" if (i > 0 and pref and pref.lower() not in (clean_b(p) or p).lower()) else (clean_b(p) or p) for i, p in enumerate(raw_parts[:6]) if len(clean_b(p) or p) >= 2 and not RE_TECH_TAG.match(clean_b(p) or p)]

def extract_branches(raw):
    clean = RE_PREFIX.sub('', raw).strip()
    if re.search(r'(?:\[Антология\]|\bАнтология\b|\bAnthology\b)', clean, re.I):
        no_a = re.sub(r'\[(?:Антология|Anthology|Scene|ISO|RIP|P2P|L|P|RUS|ENG|GOG|Steam)\]', ' ', clean, flags=re.I).strip()
        prim = pick_prim(re.split(r'\s*(?:\(|\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', no_a).strip(), maxsplit=1)[0].strip())
        base = clean_b(prim) or prim or raw.strip()
        sub = re.split(r'\s*(?:,|\+|I\s*,\s*II\b)', re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() if base.lower().startswith('антология') else prim, maxsplit=1, flags=re.I)[0].strip()
        fran = get_franchise(sub) if sub else ''
        return [f"Антология: {fran}" if len(fran) >= 3 else (base if base.lower().startswith('антология') else f"Антология: {base}")], False
    if addon_gs := _extract_addon_game(clean): return addon_gs, len(addon_gs) > 1
    is_pack = bool(re.search(r'\[(?:Сборник|Trilogy|Collection)\]', clean, re.I))
    prim = pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', clean).strip(), maxsplit=1)[0].strip())
    if not is_pack and '+' not in prim and re.match(r'^[^()]{6,}\([^()]{4,}\)', prim):
        prim = re.sub(r'\s*\([^()]{4,}\)', '', prim).strip()
    base = clean_b(prim) or prim or raw.strip()
    if re.match(r'^\d+\s*,\s*\d+\s*,\s*\d+\b', prim) or (not is_pack and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim)): return [base], False
    br = []
    if m_num := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s+(1\s*[+,]\s*2.*)$', prim):
        fran = get_franchise(m_num.group(1))
        for t in [x.strip(' -—:') for x in RE_SEP.split(RE_ED.sub('', m_num.group(2))) if x.strip()]: br.append(fran if t == '1' else f"{fran} {t}")
    elif m_par := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s*\(([^)]+)\)$', prim):
        fran = get_franchise(m_par.group(1))
        for t in [x.strip() for x in RE_SEP.split(m_par.group(2)) if x.strip()]: br.append(f"{fran} {clean_b(t)}")
    else:
        parts = [p.strip() for p in RE_SEP.split(prim) if p.strip()]
        pref = get_franchise(parts[0]) if parts else ''
        for i, p in enumerate(parts):
            cb = clean_b(p)
            if cb: br.append(f"{pref} {cb}" if (i > 0 and pref and pref.lower() not in cb.lower() and (not is_pack or RE_BARE_NUM.match(cb))) else cb)
    return list(dict.fromkeys(x for x in br if x)) or [base], True

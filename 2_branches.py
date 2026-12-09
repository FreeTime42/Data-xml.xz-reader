# BUILD: v3.8-clean-anthology-lists-and-tail-mods | DATE: 2026-12-09 11:20
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v38_cleans_anthology_lists_and_trailing_mods_u8) — Cleans Scene/ISO tags and comma lists in anthologies, filters official patch brackets, and links '<Game> ... Mods' to <Game>

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_sp = spec_from_file_location('br_clean2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2_br_clean.py'))
_bc = module_from_spec(_sp); _sp.loader.exec_module(_bc)
RE_PREFIX, RE_ED, RE_LEAD_TAGS, RE_SEP, pick_prim, clean_b, get_franchise = _bc.RE_PREFIX, _bc.RE_ED, _bc.RE_LEAD_TAGS, _bc.RE_SEP, _bc.pick_prim, _bc.clean_b, _bc.get_franchise

RE_VR_ONLY = re.compile(r'(?:\bvr\s*only\b|\bonly\s*vr\b|только\s*vr)', re.I)
RE_STUDIO_HEAD = re.compile(r'^(?:SynthvoiceRu|GamesVoice|Mechanics\s+VoiceOver|R\.?G\.?\s*MVO|Cool-Games|Strategic\s+Music|ElikaStudio)\b\s*[-—:–]?\s*', re.I)
RE_ADDON_HEAD = re.compile(r'^(?:Все\s+)?(?:Русификатор(?:\s+(?:текста|звука|озвучки|текста\s+и\s+звука))?|Озвучка(?:\s+от)?|Модификаци[яи]|Мод(?:ы|пак)?|Сборник(?:и)?\s+(?:модов|карт|чартов|песен|треков|кампаний|дополнений)|Сборка\s+(?:модов|дополнений)|(?:\d+\s+(?:лучших\s+)?)?Дополнительн(?:ые|ая|ый|ых)\s+(?:карты|моды|сценарии|миссии|кампаний|компаний)|Набор(?:\s+[а-яё]+){0,3}|Карты|Скины|4К\s+HD\s+скины|High\s+Quality\s+Graphics|HD\s+Textures?|Сценарии|Столы|Руководство|Guide|Прохождение|Редактор(?:\s+сохранений)?|Утилита|Патч(?:\s*\+\s*Crack)?|Дополнение|Пак)\b', re.I)
RE_ADDON_TAIL = re.compile(r'(?:\s+[-–—]\s+(?:Пакет|Русификатор|Озвучка|Перевод|Текст|Звук|Мод|Сборка|Версия|Адаптация|v?\d|от\s)|\s+(?:с\s+[\d.]+\s+по\s+[\d.]+|v?\d+\.\d+[\.\d\w-]*|Текст|Звук|Озвучка|Benchmark|Правильный\s+Русификатор)\b|\.\s*(?:Fan\s+Map\s+Pack|Map\s+Pack|Набор\s+.*)).*$', re.I)
RE_TECH_TAG = re.compile(r'^(?:RUS|ENG|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|GER|SPA|ITA|P|L|DL|P2P|Scene|ISO|RIP|GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|NoCD|Update|Patch|Fixed\s+Patch|Официальн(?:ые|ый)\s+патч[и]?|DLC|Maps?|PS3|PS4|PS5|Switch|Xbox|Guide|Mods?|Other|Save|CODEX|PLAZA|RUNE|TENOKE|EMPRESS|FLT|DODI|FitGirl)$', re.I)

def _pick_bracket_games(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if RE_TECH_TAG.match(inner) or re.match(r'^v?\d', inner, re.I) or re.search(r'\b(?:mod|мод|patch|патч|текст|звук|озвучка)\b', inner, re.I): continue
        for seg in re.split(r'\s*[,/]\s*', re.split(r'\s*,\s*(?=\d|v?\d|build|upd|патч)', inner, maxsplit=1, flags=re.I)[0]):
            cb = clean_b(seg.strip()) or seg.strip()
            if len(cb) >= 2 and not RE_TECH_TAG.match(cb) and cb.lower() != 'final' and not re.match(r'^v?[\d.]+$', cb, re.I) and cb not in out: out.append(cb)
    return out[:6]

def _extract_addon_game(clean):
    no_lead = RE_LEAD_TAGS.sub('', clean).strip()
    if m_tmod := re.match(r'^(.+?)\s+(?:Adult\s+)?(?:Mods|Моды)\s*$', re.split(r'\s*(?:\[|\()', no_lead, maxsplit=1)[0].strip(), re.I):
        cb = clean_b(m_tmod.group(1))
        if len(cb) >= 3 and not RE_ADDON_HEAD.match(cb): return [cb]
    if re.match(r'^\[(?:Patch|Патч|Mod|Мод|DLC|Update|Maps?)\]', clean, re.I) and not RE_ADDON_HEAD.match(no_lead):
        base_m = pick_prim(re.split(r'\s*(?:\[|\()', no_lead, maxsplit=1)[0].strip())
        if ' - ' in base_m and re.search(r'(?:Pack|DLC|Map|Versus)', base_m, re.I): base_m = base_m.split(' - ', 1)[0]
        cb = clean_b(RE_ADDON_TAIL.sub('', base_m).strip())
        if len(cb) >= 3: return [cb]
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
    if has_vr and not is_addon:
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'(?:\[VR\]|\(VR\)|\bVR\s*(?:Mod|Edition|Версия)?\b)', ' ', no_lead, flags=re.I), maxsplit=1)[0].strip())
        return [cb] if cb and cb.lower() != clean_b(no_lead).lower() else []
    rest = RE_ADDON_TAIL.sub('', re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', no_lead).strip(' -—:–'), flags=re.I).strip(), maxsplit=1)[0].strip()).strip()
    if re.match(r'^GRAW\s*2\s*:', rest, re.I): rest = rest.split(':', 1)[1].strip()
    if len(rest) < 2: return []
    raw_parts = [p.strip() for p in RE_SEP.split(rest) if p.strip()]
    pref = get_franchise(raw_parts[0]) if len(raw_parts) > 1 else ''
    return [f"{pref} {clean_b(p)}" if (i > 0 and pref and pref.lower() not in (clean_b(p) or p).lower()) else (clean_b(p) or p) for i, p in enumerate(raw_parts[:6]) if len(clean_b(p) or p) >= 2 and not RE_TECH_TAG.match(clean_b(p) or p)]

def extract_branches(raw):
    clean = RE_PREFIX.sub('', raw).strip()
    if re.search(r'(?:\[Антология\]|\bАнтология\b|\bAnthology\b)', clean, re.I):
        no_a = re.sub(r'\[(?:Антология|Anthology|Scene|ISO|RIP|P2P|L|P|RUS|ENG|GOG|Steam)\]', ' ', clean, flags=re.I).strip()
        prim = pick_prim(re.split(r'\s*(?:\(|\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', no_a).strip(), maxsplit=1)[0].strip())
        base = clean_b(prim) or prim
        sub = re.split(r'\s*(?:,|\+|I\s*,\s*II\b)', re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() if base.lower().startswith('антология') else prim, maxsplit=1, flags=re.I)[0].strip()
        fran = get_franchise(sub) if sub else ''
        return [f"Антология: {fran}" if len(fran) >= 3 else (base if base.lower().startswith('антология') else f"Антология: {base}")], False
    if addon_gs := _extract_addon_game(clean): return addon_gs, len(addon_gs) > 1
    is_pack = bool(re.search(r'\[(?:Сборник|Trilogy|Collection)\]', clean, re.I))
    prim = pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', clean).strip(), maxsplit=1)[0].strip())
    base = clean_b(prim) or prim
    if not is_pack and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim): return [base], False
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
            if cb: br.append(f"{pref} {cb}" if (i > 0 and pref and pref.lower() not in cb.lower() and not is_pack) else cb)
    return list(dict.fromkeys(x for x in br if x)) or [base], True

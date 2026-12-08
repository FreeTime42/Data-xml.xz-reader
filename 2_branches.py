# BUILD: v2.8-clean-leading-junk-cjk-and-quoted-mods | DATE: 2026-12-08 23:15
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v28_strips_leading_punctuation_cjk_and_links_quoted_mods_u8) — Strips leading punctuation/symbols and CJK prefixes before Latin titles, adds 'plus' to RE_ED, and links quoted mod releases like 'Народная солянка'

import re

RE_PREFIX = re.compile(r'^(?:[»√*!?#TТ]\s*·\s*|[^A-Za-zА-Яа-яЁё0-9\[(]+)+')
RE_ED = re.compile(r'\b(?:definitive|enhanced|remastered|redux|goty|complete|gold|deluxe|anniversary|classic|collection|collectors?|editon|edition|director\'?s\s*cut|next\s*gen|plus)\b', re.I)
RE_LEAD_TAGS = re.compile(r'^(?:\[[^\]]+\]\s*)+')
RE_SEP = re.compile(r'\s*(?:\+|,(?!\d{3}\b))\s*')
RE_TAIL_VER = re.compile(r'(?:\s+(?:v?\d+\.\d+(?:[\.\d\w-]*)?|build\s*\d+|gog|steam))+$', re.I)
RE_TAIL_LET = re.compile(r'(?<!\bof)\s+[RCLPG]$', re.I)
RE_CJK = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+')
RE_VR_ONLY = re.compile(r'(?:\bvr\s*only\b|\bonly\s*vr\b|только\s*vr)', re.I)
RE_ADDON_HEAD = re.compile(
    r'^(?:Все\s+)?(?:Русификатор(?:\s+(?:текста|звука|озвучки|текста\s+и\s+звука))?|'
    r'Озвучка(?:\s+от)?|Модификаци[яи]|Мод(?:ы|пак)?|Сборник(?:и)?\s+(?:модов|карт|чартов|песен|треков|кампаний|дополнений)|'
    r'Сборка\s+(?:модов|дополнений)|(?:\d+\s+(?:лучших\s+)?)?Дополнительн(?:ые|ая|ый|ых)\s+(?:карты|моды|сценарии|миссии|кампаний|компаний)|'
    r'Набор(?:\s+[а-яё]+){0,3}|Карты|Скины|4К\s+HD\s+скины|Сценарии|Столы|Руководство|Патч|Дополнение|Пак)\b',
    re.I
)
RE_ADDON_TAIL = re.compile(r'\s+[-–—]\s+(?:Пакет|Русификатор|Озвучка|Перевод|Текст|Звук|Мод|Сборка|Версия|Адаптация|v?\d|от\s)\b', re.I)
RE_TECH_TAG = re.compile(
    r'^(?:RUS|ENG|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|GER|SPA|ITA|P|L|DL|P2P|GOG|Steam|Origin|Uplay|Epic|EGS|'
    r'Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|Озвучка|VR|All\s+In\s+One|Online\s+Ready|'
    r'Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|NoCD|Update|Patch|DLC|PS3|PS4|PS5|Switch|Xbox)\b',
    re.I
)

def _pick_prim(head):
    pts = [p.strip() for p in head.split(' / ') if p.strip()]
    if not pts: return head.strip()
    if len(pts) > 1 and RE_CJK.search(pts[0]):
        lat = next((p for p in pts[1:] if not RE_CJK.search(p) and re.search(r'[A-Za-z]{3,}', p)), '')
        if lat: return lat
    return pts[0]

def clean_b(s):
    s = RE_ED.sub('', _pick_prim(s))
    if RE_CJK.search(s) and re.search(r'[A-Za-z]{3,}', s):
        s = RE_CJK.sub(' ', s)
    s = re.sub(r'\?{2,}', ' ', s)
    s = re.sub(r'\(\d{1,2}\)', ' ', s).strip()
    s = re.sub(r'[()\[\]~～"«»]+', ' ', s)
    s = re.sub(r'\s*[-—:]+\s*', ' ', s).strip(' -—:,+.*?/#•·')
    s = RE_TAIL_VER.sub('', s).strip(' -—:,+.*?/#•·')
    s = RE_TAIL_LET.sub('', s).strip(' -—:,+.*?/#•·')
    s = re.sub(r'\bThe\s*$', '', s, flags=re.I).strip()
    s = re.sub(r'^([A-Za-zА-Яа-яЁё]{3,})\s+\1\b', r'\1', s, flags=re.I)
    s = re.sub(r'^([A-Za-zА-Яа-яЁё]{3,})(\d+)\s+\1\s+\2\b', r'\1 \2', s, flags=re.I)
    return re.sub(r'\s{2,}', ' ', s).strip(' -—:,+.*?/#•·')

def get_franchise(p0):
    c0 = clean_b(p0)
    if ':' in p0: return clean_b(p0.split(':', 1)[0])
    m_num = re.sub(r'\s+(?:\d+|I{1,3}|IV|V)$', '', c0).strip()
    if m_num and m_num != c0: return m_num
    return re.sub(r'^(?:The\s+)?Ultimate\s+', '', c0, flags=re.I).strip() or c0

def _pick_bracket_games(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if RE_TECH_TAG.match(inner) or re.match(r'^\d', inner): continue
        g_part = re.split(r'\s*,\s*(?=\d|v?\d|build|upd|патч)', inner, maxsplit=1, flags=re.I)[0]
        for seg in re.split(r'\s*[,/]\s*', g_part):
            seg = seg.strip()
            if len(seg) < 2 or RE_TECH_TAG.match(seg) or re.match(r'^[\d.]+$', seg): continue
            cb = clean_b(seg) or seg
            if cb and not RE_TECH_TAG.match(cb) and cb not in out: out.append(cb)
    return out[:6]

def _extract_addon_game(clean):
    no_lead = RE_LEAD_TAGS.sub('', clean).strip()
    if m_qt := re.match(r'^["«]([^"»]{4,45})["»]\s*(?:от\s+[\d.]+\s+)?для\s+(.+)$', no_lead, re.I):
        b_gs = _pick_bracket_games(no_lead)
        if b_gs: return b_gs
        tgt = re.split(r'\s*(?:\(|\[|\.\s+(?:Инсталлятор|Фикс|Правки|Обновления|Оригинал))', m_qt.group(2), maxsplit=1, flags=re.I)[0]
        cb = clean_b(tgt)
        if cb and len(cb) >= 3: return [cb]
    is_vr_only = bool(RE_VR_ONLY.search(no_lead))
    has_vr = (not is_vr_only) and bool(re.search(r'(?:\bVR\b|\[VR\]|\(VR\))', no_lead, re.I))
    is_addon = bool(RE_ADDON_HEAD.match(no_lead)) or bool(re.search(r'\b(?:мод|моды|модификация|русификатор|сборка\s+модов|патч|руководство|дополнение|треков\s+для|карт\s+с|компаний\s+для|кампаний\s+для|mod\s+v?\d)\b', no_lead, re.I))
    if not is_addon and not has_vr: return []
    b_games = _pick_bracket_games(no_lead)
    if b_games: return b_games
    if has_vr and not is_addon:
        base_vr = re.sub(r'(?:\[VR\]|\(VR\)|\bVR\s*(?:Mod|Edition|Версия)?\b)', ' ', no_lead, flags=re.I)
        base_vr = re.split(r'\s*(?:\(|\[)', base_vr, maxsplit=1)[0].strip()
        cb = clean_b(base_vr)
        return [cb] if cb and cb.lower() != clean_b(no_lead).lower() else []
    rest = RE_ADDON_HEAD.sub('', no_lead).strip(' -—:–')
    rest = re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', rest, flags=re.I).strip()
    rest = re.split(r'\s*(?:\(|\[)', rest, maxsplit=1)[0].strip()
    rest = RE_ADDON_TAIL.split(rest, maxsplit=1)[0].strip()
    if len(rest) < 2: return []
    raw_parts = [p.strip() for p in RE_SEP.split(rest) if p.strip()]
    pref = get_franchise(raw_parts[0]) if len(raw_parts) > 1 else ''
    out = []
    for i, p in enumerate(raw_parts[:6]):
        cb = clean_b(p) or p
        if len(cb) < 2 or RE_TECH_TAG.match(cb): continue
        if i > 0 and pref and pref.lower() not in cb.lower() and not re.match(r'^(?:\d+|I{1,3}|IV|V)$', cb):
            cb = f"{pref}: {cb}"
        out.append(cb)
    return out

def extract_branches(raw):
    clean = RE_PREFIX.sub('', raw).strip()
    is_anth = bool(re.search(r'(?:\[Антология\]|\bАнтология\b|\bAnthology\b)', clean, re.I))
    if is_anth:
        head = RE_LEAD_TAGS.sub('', clean).strip()
        head = re.split(r'\s*(?:\(|\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', head, maxsplit=1)[0].strip()
        prim = _pick_prim(head)
        if ':' in prim:
            fran = get_franchise(prim)
            if len(fran) >= 3: return [f"Антология: {fran}"], False
        base = clean_b(prim) or prim
        return [f"Антология: {base}" if not base.lower().startswith('антология') else base], False
    if addon_gs := _extract_addon_game(clean):
        return addon_gs, len(addon_gs) > 1
    is_pack = bool(re.search(r'\[(?:Сборник|Trilogy|Collection)\]', clean, re.I))
    head = RE_LEAD_TAGS.sub('', clean).strip()
    head = re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', head, maxsplit=1)[0].strip()
    prim = _pick_prim(head)
    base = clean_b(prim) or prim
    if not is_pack and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim):
        return [base], False
    br = []
    if m_num := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s+(1\s*[+,]\s*2.*)$', prim):
        fran = get_franchise(m_num.group(1))
        for t in [x.strip(' -—:') for x in RE_SEP.split(RE_ED.sub('', m_num.group(2))) if x.strip()]:
            if t == '1': br.append(fran)
            elif re.match(r'^(?:\d+|I{1,3}|IV|V)$', t): br.append(f"{fran} {t}")
            else: br.append(f"{fran}: {t}")
    elif m_par := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s*\(([^)]+)\)$', prim):
        fran = get_franchise(m_par.group(1))
        for t in [x.strip() for x in RE_SEP.split(m_par.group(2)) if x.strip()]:
            br.append(f"{fran}: {clean_b(t)}")
    else:
        parts = [p.strip() for p in RE_SEP.split(prim) if p.strip()]
        pref = get_franchise(parts[0]) if parts else ''
        for i, p in enumerate(parts):
            cb = clean_b(p)
            if not cb: continue
            if i > 0 and pref and pref.lower() not in cb.lower():
                sep = ' ' if re.match(r'^(?:\d+|I{1,3}|IV|V)(?:\s+(?:\d+|I{1,3}|IV|V))*$', cb) else ': '
                cb = f"{pref}{sep}{cb}"
            br.append(cb)
    seen, out = set(), []
    for x in br:
        k = x.lower()
        if x and k not in seen: seen.add(k); out.append(x)
    return out or [base], True

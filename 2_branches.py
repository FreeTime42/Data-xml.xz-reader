# BUILD: v2.14-compact-all-4-gta-fixes | DATE: 2026-12-09 10:27
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v214_compact_all_four_branch_rules_u8) — Compact 2_branches.py (<5.8KB) including [Mod] bracket links, GTA/CoD/NFS/TES expansion, voiceover studio linking, and anthology normalization

import re

RE_PREFIX = re.compile(r'^(?:[»√*!?#TТ]\s*·\s*|[^A-Za-zА-Яа-яЁё0-9\[(]+)+')
RE_ED = re.compile(r'\b(?:definitive|enhanced|remastered|redux|goty|complete|gold|deluxe|anniversary|classic|collection|collectors?|editon|edition|director\'?s\s*cut|next\s*gen|plus)\b', re.I)
RE_LEAD_TAGS = re.compile(r'^(?:\[[^\]]+\]\s*)+')
RE_SEP = re.compile(r'\s*(?:\+|,(?!\d{3}\b))\s*')
RE_TAIL_VER = re.compile(r'(?:\s+(?:v?\d+\.\d+(?:[\.\d\w-]*)?|build\s*\d+|gog|steam))+$', re.I)
RE_TAIL_LET = re.compile(r'(?<!\bof)\s+[RCLPG]$', re.I)
RE_CJK = re.compile(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]+')
RE_VR_ONLY = re.compile(r'(?:\bvr\s*only\b|\bonly\s*vr\b|только\s*vr)', re.I)
RE_STUDIO_HEAD = re.compile(r'^(?:SynthvoiceRu|GamesVoice|Mechanics\s+VoiceOver|R\.?G\.?\s*MVO|Cool-Games|Strategic\s+Music|ElikaStudio)\b\s*[-—:–]?\s*', re.I)
RE_ADDON_HEAD = re.compile(r'^(?:Все\s+)?(?:Русификатор(?:\s+(?:текста|звука|озвучки|текста\s+и\s+звука))?|Озвучка(?:\s+от)?|Модификаци[яи]|Мод(?:ы|пак)?|Сборник(?:и)?\s+(?:модов|карт|чартов|песен|треков|кампаний|дополнений)|Сборка\s+(?:модов|дополнений)|(?:\d+\s+(?:лучших\s+)?)?Дополнительн(?:ые|ая|ый|ых)\s+(?:карты|моды|сценарии|миссии|кампаний|компаний)|Набор(?:\s+[а-яё]+){0,3}|Карты|Скины|4К\s+HD\s+скины|Сценарии|Столы|Руководство|Патч|Дополнение|Пак)\b', re.I)
RE_ADDON_TAIL = re.compile(r'\s+[-–—]\s+(?:Пакет|Русификатор|Озвучка|Перевод|Текст|Звук|Мод|Сборка|Версия|Адаптация|v?\d|от\s)\b', re.I)
RE_TECH_TAG = re.compile(r'^(?:RUS|ENG|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|GER|SPA|ITA|P|L|DL|P2P|GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|NoCD|Update|Patch|DLC|PS3|PS4|PS5|Switch|Xbox)\b', re.I)

def _pick_prim(head):
    pts = [p.strip() for p in head.split(' / ') if p.strip()]
    if not pts: return head.strip()
    if len(pts) > 1 and RE_CJK.search(pts[0]):
        lat = next((p for p in pts[1:] if not RE_CJK.search(p) and re.search(r'[A-Za-z]{3,}', p)), '')
        if lat: return lat
    return pts[0]

def _norm_abbr(s):
    for pat, rep in ((r'^GTA\b', 'Grand Theft Auto'), (r'^CoD\b', 'Call of Duty'), (r'^NFS\b', 'Need for Speed'), (r'^TES\b', 'The Elder Scrolls'), (r'^(Grand Theft Auto)\s+3\b', r'\1 III'), (r'^(Grand Theft Auto)\s+4\b', r'\1 IV'), (r'^(Grand Theft Auto)\s+5\b', r'\1 V')):
        s = re.sub(pat, rep, s, flags=re.I)
    return s

def clean_b(s):
    s = RE_ED.sub('', re.sub(r'[®™©]+', '', _pick_prim(s)))
    if RE_CJK.search(s) and re.search(r'[A-Za-z]{3,}', s): s = RE_CJK.sub(' ', s)
    s = re.sub(r'\s*[-—:]+\s*', ' ', re.sub(r'[()\[\]~～"«»]+', ' ', re.sub(r'\(\d{1,2}\)', ' ', re.sub(r'\?{2,}', ' ', s)))).strip(' -—:,+.*?/#•·')
    s = RE_TAIL_LET.sub('', RE_TAIL_VER.sub('', s).strip(' -—:,+.*?/#•·')).strip(' -—:,+.*?/#•·')
    s = re.sub(r'^([A-Za-zА-Яа-яЁё]{3,})(\d+)\s+\1\s+\2\b', r'\1 \2', re.sub(r'^([A-Za-zА-Яа-яЁё]{3,})\s+\1\b', r'\1', re.sub(r'\bThe\s*$', '', s, flags=re.I).strip(), flags=re.I), flags=re.I)
    return _norm_abbr(re.sub(r'\s{2,}', ' ', s).strip(' -—:,+.*?/#•·'))

def get_franchise(p0):
    c0 = clean_b(p0)
    if ':' in p0: return clean_b(p0.split(':', 1)[0])
    m_num = re.sub(r'\s+(?:\d+|I{1,3}|IV|V)$', '', c0).strip()
    return m_num if (m_num and m_num != c0) else (re.sub(r'^(?:The\s+)?Ultimate\s+', '', c0, flags=re.I).strip() or c0)

def _pick_bracket_games(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if RE_TECH_TAG.match(inner) or re.match(r'^\d', inner) or re.search(r'\b(?:mod|мод)\b', inner, re.I): continue
        for seg in re.split(r'\s*[,/]\s*', re.split(r'\s*,\s*(?=\d|v?\d|build|upd|патч)', inner, maxsplit=1, flags=re.I)[0]):
            seg = seg.strip()
            if len(seg) < 2 or RE_TECH_TAG.match(seg) or re.match(r'^[\d.]+$', seg): continue
            cb = clean_b(seg) or seg
            if cb and not RE_TECH_TAG.match(cb) and cb not in out: out.append(cb)
    return out[:6]

def _extract_addon_game(clean):
    no_lead = RE_LEAD_TAGS.sub('', clean).strip()
    if RE_STUDIO_HEAD.match(no_lead):
        if b_gs := _pick_bracket_games(no_lead): return b_gs
        rest_st = re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', RE_STUDIO_HEAD.sub('', no_lead)).strip(' -—:–'), flags=re.I).strip()
        cb = clean_b(re.split(r'\s*(?:\(|\[)', rest_st, maxsplit=1)[0].strip())
        if cb and len(cb) >= 2: return [cb]
    if m_qt := re.match(r'^["«]([^"»]{4,45})["»]\s*(?:от\s+[\d.]+\s+)?для\s+(.+)$', no_lead, re.I):
        if b_gs := _pick_bracket_games(no_lead): return b_gs
        cb = clean_b(re.split(r'\s*(?:\(|\[|\.\s+(?:Инсталлятор|Фикс|Правки|Обновления|Оригинал))', m_qt.group(2), maxsplit=1, flags=re.I)[0])
        if cb and len(cb) >= 3: return [cb]
    if re.search(r'\[[^\]]*\b(?:mod|мод)\b[^\]]*\]', no_lead, re.I) and not RE_ADDON_HEAD.match(no_lead):
        cb = clean_b(_pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', no_lead, maxsplit=1)[0].strip()))
        if cb and len(cb) >= 2: return [cb]
    is_vr_only = bool(RE_VR_ONLY.search(no_lead))
    has_vr = (not is_vr_only) and bool(re.search(r'(?:\bVR\b|\[VR\]|\(VR\))', no_lead, re.I))
    is_addon = bool(RE_ADDON_HEAD.match(no_lead)) or bool(re.search(r'\b(?:мод|моды|модификация|русификатор|сборка\s+модов|патч|руководство|дополнение|треков\s+для|карт\s+с|компаний\s+для|кампаний\s+для|mod\s+v?\d)\b', no_lead, re.I))
    if not is_addon and not has_vr: return []
    if b_games := _pick_bracket_games(no_lead): return b_games
    if has_vr and not is_addon:
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'(?:\[VR\]|\(VR\)|\bVR\s*(?:Mod|Edition|Версия)?\b)', ' ', no_lead, flags=re.I), maxsplit=1)[0].strip())
        return [cb] if cb and cb.lower() != clean_b(no_lead).lower() else []
    rest = RE_ADDON_TAIL.split(re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', no_lead).strip(' -—:–'), flags=re.I).strip(), maxsplit=1)[0].strip(), maxsplit=1)[0].strip()
    if len(rest) < 2: return []
    raw_parts = [p.strip() for p in RE_SEP.split(rest) if p.strip()]
    pref = get_franchise(raw_parts[0]) if len(raw_parts) > 1 else ''
    out = []
    for i, p in enumerate(raw_parts[:6]):
        cb = clean_b(p) or p
        if len(cb) < 2 or RE_TECH_TAG.match(cb): continue
        if i > 0 and pref and pref.lower() not in cb.lower() and not re.match(r'^(?:\d+|I{1,3}|IV|V)$', cb): cb = f"{pref}: {cb}"
        out.append(cb)
    return out

def extract_branches(raw):
    clean = RE_PREFIX.sub('', raw).strip()
    if re.search(r'(?:\[Антология\]|\bАнтология\b|\bAnthology\b)', clean, re.I):
        head = re.split(r'\s*(?:\(|\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', clean).strip(), maxsplit=1)[0].strip()
        prim = _pick_prim(head); base = clean_b(prim) or prim
        sub = re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() if base.lower().startswith('антология') else prim
        fran = get_franchise(sub) if sub else ''
        return [f"Антология: {fran}" if len(fran) >= 3 else (base if base.lower().startswith('антология') else f"Антология: {base}")], False
    if addon_gs := _extract_addon_game(clean): return addon_gs, len(addon_gs) > 1
    is_pack = bool(re.search(r'\[(?:Сборник|Trilogy|Collection)\]', clean, re.I))
    prim = _pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', clean).strip(), maxsplit=1)[0].strip())
    base = clean_b(prim) or prim
    if not is_pack and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim): return [base], False
    br = []
    if m_num := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s+(1\s*[+,]\s*2.*)$', prim):
        fran = get_franchise(m_num.group(1))
        for t in [x.strip(' -—:') for x in RE_SEP.split(RE_ED.sub('', m_num.group(2))) if x.strip()]:
            br.append(fran if t == '1' else (f"{fran} {t}" if re.match(r'^(?:\d+|I{1,3}|IV|V)$', t) else f"{fran}: {t}"))
    elif m_par := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s*\(([^)]+)\)$', prim):
        fran = get_franchise(m_par.group(1))
        for t in [x.strip() for x in RE_SEP.split(m_par.group(2)) if x.strip()]: br.append(f"{fran}: {clean_b(t)}")
    else:
        parts = [p.strip() for p in RE_SEP.split(prim) if p.strip()]
        pref = get_franchise(parts[0]) if parts else ''
        for i, p in enumerate(parts):
            cb = clean_b(p)
            if not cb: continue
            if i > 0 and pref and pref.lower() not in cb.lower():
                cb = f"{pref}{' ' if re.match(r'^(?:\d+|I{1,3}|IV|V)(?:\s+(?:\d+|I{1,3}|IV|V))*$', cb) else ': '}{cb}"
            br.append(cb)
    seen, out = set(), []
    for x in br:
        if x and x.lower() not in seen: seen.add(x.lower()); out.append(x)
    return out or [base], True

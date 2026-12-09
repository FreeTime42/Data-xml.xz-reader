# BUILD: v4.6-anthology-suffix-and-pub-parens-guard | DATE: 2026-12-09 15:28
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v46_formats_anthology_suffix_and_skips_pub_parens_u8) — Formats anthologies as 'Game (Антология)' for proper alphabetical sorting and skips publisher/locale parentheses in _extract_addon_game()

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_DIR = os.path.dirname(os.path.abspath(__file__))
def _imp(fn, nm):
    sp = spec_from_file_location(nm, os.path.join(_DIR, fn))
    m = module_from_spec(sp); sp.loader.exec_module(m); return m

_bc, _bm = _imp('2_br_clean.py', 'br_clean2'), _imp('2_br_mods.py', 'br_mods2')
RE_PREFIX, RE_ED, RE_LEAD_TAGS, RE_SEP = _bc.RE_PREFIX, _bc.RE_ED, _bc.RE_LEAD_TAGS, _bc.RE_SEP
pick_prim, clean_b, get_franchise = _bc.pick_prim, _bc.clean_b, _bc.get_franchise
RE_TECH_TAG, RE_PUB_PAR, _pick_bracket_games, extract_mods_game = _bm.RE_TECH, _bm.RE_PUB_PAR, _bm.pick_brackets, _bm.extract_mods_game

RE_VR_ONLY = re.compile(r'(?:\bvr\s*only\b|\bonly\s*vr\b|только\s*vr)', re.I)
RE_STUDIO_HEAD = re.compile(r'^(?:SynthvoiceRu|GamesVoice|Mechanics\s+VoiceOver|R\.?G\.?\s*MVO|Cool-Games|Strategic\s+Music|ElikaStudio)\b\s*[-—:–]?\s*', re.I)
RE_ADDON_HEAD = re.compile(r'^(?:Все\s+)?(?:Русификатор(?:\s+(?:текста|звука|озвучки|текста\s+и\s+звука))?|Озвучка(?:\s+от)?|Модификаци[яи]|Мод(?:ы|пак)?|Mod(?:\s+for)?|Аддон(?:ы)?|Addon(?:s)?|Сборник(?:и)?\s+(?:модов|карт|чартов|песен|треков|кампаний|дополнений)|Сборка\s+(?:модов|дополнений)|(?:\d+\s+(?:лучших\s+)?)?Дополнительн(?:ые|ая|ый|ых)\s+(?:карты|моды|сценарии|миссии|кампаний|компаний|текстуры)|Набор(?:\s+[а-яё]+){0,3}|Карты|Скины|4К\s+HD\s+скины|High\s+Quality\s+Graphics|HD\s+Textures?|Сценарии|Столы|Руководство|Guide|Прохождение|Редактор(?:\s+сохранений)?|Утилита|Патч(?:\s*\+\s*Crack)?|Patch|Дополнение|Пак)\b', re.I)
RE_ADDON_TAIL = re.compile(r'(?:\s+[-–—]\s+(?:Пакет|Русификатор|Озвучка|Перевод|Текст|Звук|Мод|Сборка|Версия|Адаптация|игровые\s+материалы|v?\d|от\s)|\s+(?:с\s+[\d.]+\s+по\s+[\d.]+|v?\d+\.\d+[\.\d\w-]*|Текст|Звук|Озвучка|Benchmark|Правильный\s+Русификатор)\b|\.\s*(?:Fan\s+Map\s+Pack|Map\s+Pack|Набор\s+.*)).*$', re.I)
RE_BARE_NUM = re.compile(r'^(?:\d+|I{1,4}|IV|V|VI{0,3}|IX|X|EX)$', re.I)
RE_JUNK_BR = re.compile(r'^(?:\d{4,}|[<>~+]?\d+\s*(?:maps?|карт[ыа]?|tracks?|трек(?:ов|и)|mods?|мод(?:ов|ы)))$', re.I)

def _clean_br(s):
    s = re.sub(r'^\d{4,}\s+(?=[A-Za-zА-Яа-яЁё]{3,})', '', (s or '').strip()).strip()
    return '' if RE_JUNK_BR.match(s) else s

def _extract_addon_game(clean):
    nl = re.sub(r'^\([^)]+\)\s*', '', RE_LEAD_TAGS.sub('', clean).strip()).strip()
    if re.match(r'^\[(?:Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Моды)\]', clean, re.I):
        if mg := extract_mods_game(nl): return mg
    if m := re.match(r'^(.+?)\s+(?:Adult\s+)?(?:Mods|Моды)\s*$', re.split(r'\s*(?:\[|\()', nl, 1)[0].strip(), re.I):
        if len(cb := clean_b(m.group(1))) >= 3 and not RE_ADDON_HEAD.match(cb): return [cb]
    if re.match(r'^\[(?:Patch|Патч|Mod|Мод|DLC|Update|Maps?|Other)\]', clean, re.I) and not RE_ADDON_HEAD.match(nl):
        if bg := _pick_bracket_games(nl): return bg
        bm = pick_prim(re.split(r'\s*(?:\[|\()', nl, 1)[0].strip())
        if ' - ' in bm and re.search(r'(?:Pack|DLC|Map|Versus|игровые\s+материалы)', bm, re.I): bm = bm.split(' - ', 1)[0]
        cb = clean_b(RE_ADDON_TAIL.sub('', bm).strip())
        if len(cb) >= 3 and not re.match(r'^v?[\d.]+$', cb, re.I) and not re.search(r'\b(?:mod|patch|патч)\b', cb, re.I): return [cb]
    if m := re.match(r'^(.+?)\s+(?:PC\s+)?(?:Neat\s+)?Compilation\s+of\s+(?:Patches|Mods)\b', nl, re.I):
        if len(cb := re.sub(r'\s+PC$', '', clean_b(m.group(1)), flags=re.I).strip()) >= 3: return [cb]
    if m := re.match(r'^(.+?)\s+(?:iCEnhancer|ENB)\b', nl, re.I):
        if len(cb := clean_b(m.group(1))) >= 3: return [cb]
    if m := re.match(r'^.+?\b(?:Mod|Мод|Pack|Пак|Аддон|Addon)\b.*?\s+для\s+(.+)$', nl, re.I):
        if bg := _pick_bracket_games(nl): return bg
        if len(cb := clean_b(re.split(r'\s*(?:\(|\[)', m.group(1), 1)[0].strip())) >= 3 and not RE_TECH_TAG.match(cb): return [cb]
    if RE_STUDIO_HEAD.match(nl):
        if bg := _pick_bracket_games(nl): return bg
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', RE_STUDIO_HEAD.sub('', nl)).strip(' -—:–'), flags=re.I).strip(), 1)[0].strip())
        if len(cb) >= 2 and not RE_TECH_TAG.match(cb): return [cb]
    if m := re.match(r'^(?:Аддон\s+|Addon\s+)?["«]([^"»]{4,45})["»]\s*(?:от\s+[\d.]+\s+)?для\s+(.+)$', nl, re.I):
        if bg := _pick_bracket_games(nl): return bg
        if len(cb := clean_b(re.split(r'\s*(?:\(|\[|\.\s+(?:Инсталлятор|Фикс|Правки|Обновления|Оригинал))', m.group(2), 1, flags=re.I)[0])) >= 3: return [cb]
    if re.search(r'\[[^\]]*\b(?:mod|мод)\b[^\]]*\]', nl, re.I) and not RE_ADDON_HEAD.match(nl):
        if len(cb := clean_b(pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', nl, 1)[0].strip()))) >= 2: return [cb]
    vr_only = bool(RE_VR_ONLY.search(nl))
    has_vr = (not vr_only) and bool(re.search(r'(?:\bVR\b|\[VR\]|\(VR\))', nl, re.I))
    is_ad = bool(RE_ADDON_HEAD.match(nl)) or bool(re.search(r'\b(?:мод|моды|модификация|аддон|русификатор|сборка\s+модов|патч|руководство|дополнение|треков\s+для|карт\s+с|компаний\s+для|кампаний\s+для|mod\s+v?\d|benchmark)\b', nl, re.I))
    if not is_ad and not has_vr: return []
    if bg := _pick_bracket_games(nl): return bg
    if mp := re.search(r'\(([^()]{4,140})\)', nl):
        inn = mp.group(1).strip()
        if not RE_PUB_PAR.search(inn) and not re.match(r'^(?:\d{4}|v?\d|rus|eng|nem|multi)', inn, re.I) and len(cb := clean_b(inn)) >= 3 and not RE_TECH_TAG.match(cb): return [cb]
    if has_vr and not is_ad:
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'(?:\[VR\]|\(VR\)|\bVR\s*(?:Mod|Edition|Версия)?\b)', ' ', nl, flags=re.I), 1)[0].strip())
        return [cb] if cb and cb.lower() != clean_b(nl).lower() else []
    rest = RE_ADDON_TAIL.sub('', re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из)\b\s*', '', RE_ADDON_HEAD.sub('', nl).strip(' -—:–'), flags=re.I).strip(), 1)[0].strip()).strip()
    if ':' in rest and re.search(r'\b(?:Pack|Mod|Пак|Мод)\b', rest.split(':', 1)[1], re.I): rest = rest.split(':', 1)[0].strip()
    if re.match(r'^GRAW\s*2\s*:', rest, re.I): rest = rest.split(':', 1)[1].strip()
    if len(rest) < 2 or re.match(r'^v?[\d.]+$', rest, re.I): return []
    rps = [p.strip() for p in RE_SEP.split(rest) if p.strip()]
    pref = get_franchise(rps[0]) if len(rps) > 1 else ''
    return [f"{pref} {clean_b(p)}" if (i > 0 and pref and pref.lower() not in (clean_b(p) or p).lower()) else (clean_b(p) or p) for i, p in enumerate(rps[:6]) if len(clean_b(p) or p) >= 2 and not RE_TECH_TAG.match(clean_b(p) or p)]

def extract_branches(raw):
    clean = RE_PREFIX.sub('', raw).strip()
    if re.search(r'(?:\[Антология\]|\bАнтология\b|\bAnthology\b)', clean, re.I):
        no_a = re.sub(r'\[(?:Антология|Anthology|Scene|ISO|RIP|P2P|L|P|RUS|ENG|GOG|Steam)\]', ' ', clean, flags=re.I).strip()
        prim = pick_prim(re.split(r'\s*(?:\(|\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', no_a).strip(), 1)[0].strip())
        base = clean_b(prim) or prim or raw.strip()
        sub = re.split(r'\s*(?:,|\+|I\s*,\s*II\b)', re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() if base.lower().startswith('антология') else prim, 1, flags=re.I)[0].strip()
        fran = get_franchise(sub) if sub else ''
        nm = fran if len(fran) >= 3 else (re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() or base)
        return [f"{nm} (Антология)"], False
    if ag := [x for x in (_clean_br(y) for y in _extract_addon_game(clean)) if x]: return ag, len(ag) > 1
    is_pk = bool(re.search(r'\[(?:Сборник|Trilogy|Collection)\]', clean, re.I))
    prim = pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', clean).strip(), 1)[0].strip())
    if not is_pk and '+' not in prim and re.match(r'^[^()]{6,}\([^()]{4,}\)', prim): prim = re.sub(r'\s*\([^()]{4,}\)', '', prim).strip()
    base = _clean_br(clean_b(prim)) or clean_b(prim) or prim or raw.strip()
    if re.match(r'^\d+\s*,\s*\d+\s*,\s*\d+\b', prim) or (not is_pk and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim)): return [base], False
    br = []
    if mn := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s+(1\s*[+,]\s*2.*)$', prim):
        fran = get_franchise(mn.group(1))
        for t in [x.strip(' -—:') for x in RE_SEP.split(RE_ED.sub('', mn.group(2))) if x.strip()]: br.append(fran if t == '1' else f"{fran} {t}")
    elif mp := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s*\(([^)]+)\)$', prim):
        fran = get_franchise(mp.group(1))
        for t in [x.strip() for x in RE_SEP.split(mp.group(2)) if x.strip()]: br.append(f"{fran} {clean_b(t)}")
    else:
        pts = [p.strip() for p in RE_SEP.split(prim) if p.strip()]
        pref = get_franchise(pts[0]) if pts else ''
        for i, p in enumerate(pts):
            if cb := clean_b(p): br.append(f"{pref} {cb}" if (i > 0 and pref and pref.lower() not in cb.lower() and (not is_pk or RE_BARE_NUM.match(cb))) else cb)
    return list(dict.fromkeys(x for x in (_clean_br(y) for y in br) if x)) or [base], True

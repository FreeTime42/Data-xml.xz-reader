# BUILD: v4.7-modular-blocks-and-sims-cheat-addon-rules | DATE: 2026-12-09 16:06
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v47_splits_blocks_and_cleans_cheat_object_addons_u8) — Splits 2_branches.py into addon and main blocks under 4.5 KB and handles Cheat, Sims objects/clothes/hair, and version parentheses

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

# === BLOCK: addon ===
# BUILD: v6.3-route-all-unattributed-addons-to-basket-and-filter-ru-stubs | DATE: 2026-12-09 17:09
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v63_routes_all_unattributed_addons_to_basket_u8) — Routes unattributed mods/cheats from any forum section to 'Прочее (моды и патчи)' and filters Russian compilation stub fragments in RE_JUNK_BR

RE_VR_ONLY = re.compile(r'(?:\bvr\s*only\b|\bonly\s*vr\b|только\s*vr)', re.I)
RE_STUDIO_HEAD = re.compile(r'^(?:SynthvoiceRu|GamesVoice|Mechanics\s+VoiceOver|R\.?G\.?\s*MVO|Cool-Games|Strategic\s+Music|ElikaStudio)\b\s*[-—:–]?\s*', re.I)
RE_LEAD_MOD_GAME = re.compile(r'^((?:The\s+)?(?:Sims|Симс)(?:\s*[234])?(?!\s*(?:Resource|Resours))|S\.?T\.?A\.?L\.?K\.?E\.?R\.?(?:\s*[:\-–—]?\s*(?:Shadow\s+of\s+Chernobyl|Call\s+of\s+Pripyat|Clear\s+Sky|Тени\s+Чернобыля|Зов\s+Припяти|Чистое\s+Небо|Anomaly))?|Fallout\s*(?:3|4|New\s+Vegas)|The\s+Elder\s+Scrolls\s*(?:III|IV|V|3|4|5)?\s*(?:Morrowind|Oblivion|Skyrim)?|Skyrim|Oblivion|Morrowind|Minecraft|Grand\s+Theft\s+Auto\s*(?:San\s+Andreas|Vice\s+City|IV|V|4|5)|GTA\s*(?:SA|VC|IV|V|4|5)|Euro\s+Truck\s+Simulator\s*2|American\s+Truck\s+Simulator|Farming\s+Simulator\s*\d{2,4}|Cities\s*[:\-–—]?\s*Skylines|Mount\s*&?\s*Blade(?:\s*[:\-–—]?\s*(?:Warband|Bannerlord))?|Garry\'?s\s+Mod|Assetto\s+Corsa|BeamNG\.?drive|Kerbal\s+Space\s+Program|RimWorld|Factorio|Hearts\s+of\s+Iron\s*IV|Europa\s+Universalis\s*IV|Crusader\s+Kings\s*(?:II|III|2|3)|Stellaris)(?=\s|[:\-–—(\[/.,]|$)', re.I)
RE_ADDON_HEAD = re.compile(r'^(?:Все\s+(?:официальные\s+)?|Второй\s+)?(?:Русификатор(?:\s+(?:текста|звука|озвучки|текста\s+и\s+звука))?|Озвучка(?:\s+от)?|Модификаци[яи]|Мод(?:ы|пак)?|Mod(?:\s+for)?|Аддон(?:ы)?|Addon(?:s)?|Чит(?:ы)?|Cheat(?:s)?|Объект(?:ы|ов)|Прическ[иа]|Одежд[аы]|Сборник(?:и)?\s+(?:модов|карт|чартов|песен|треков|кампаний|дополнений)|Сборка\s+(?:объектов|модов|дополнений)|(?:\d+\s+(?:лучших\s+)?)?Дополнительн(?:ые|ая|ый|ых)\s+(?:карты|моды|сценарии|миссии|кампаний|компаний|текстуры|объекты)|Набор(?:\s+[а-яё]+){0,3}|Карты|Скины|4К\s+HD\s+скины|High\s+Quality\s+Graphics|HD\s+Textures?|Сценарии|Столы|Руководство|Guide|Прохождение|Редактор(?:\s+сохранений)?|Утилита|Патч[и]?(?:\s*\+\s*Crack)?|Patch|Дополнение|Пак|Официальн(?:ый|ая|ое|ые)\s+(?:патч[и]?|обновлени[ея]|конверт)|Архив\s+патчей|Артбук|Artbook|Арты|Книга|Бонусн(?:ый|ые)\s+(?:диск|материалы)|Смешанное\s+содержимое|Эмулятор)\b', re.I)
RE_ADDON_TAIL = re.compile(r'(?:\s+[-–—]\s+(?:Пакет|Русификатор|Озвучка|Перевод|Текст|Звук|Мод|Сборка|Версия|Адаптация|игровые\s+материалы|\d+\s+построек|v?\d|от\s)|\s+(?:с\s+[\d.]+\s+по\s+[\d.]+|v?\d+\.\d+[\.\d\w-]*|Текст|Звук|Озвучка|Benchmark|Правильный\s+Русификатор|взрослой\s+направленности)\b|\.\s*(?:Fan\s+Map\s+Pack|Map\s+Pack|Набор\s+.*)|\s*\+.*$|,\s*(?:патч|утилит|программ).*).*$', re.I)
RE_BARE_NUM = re.compile(r'^(?:\d+|I{1,4}|IV|V|VI{0,3}|IX|X|EX)$', re.I)
RE_JUNK_BR = re.compile(r'^(?:\d{4,}|(?:v|b|r)?\.?\s*\d+(?:[.,]\d+)+.*|\d{1,2}[./]\d{1,2}[./]\d{2,4}|\d+\s*(?:dlc|шт|в\s+1|in\s+1|часть|модификаций|гб)\b|[<>~+]?\d+\s*(?:maps?|карт[ыа]?|tracks?|трек(?:ов|и)|mods?|мод(?:ов|ы))|любая|версия|альфа\s+версия|обновлен[оа]?|обновлени[ея]|модификац[ияи]|мод[ыа]?|модпак|модули|русификатор|официальн(?:ый|ые|ое|ая)|утилиты|патч[и]?|сборник(?:\s+модов)?|моды\s+и\s+патчи|английская|русская|немецкая|русский\s*\+\s*английский|адд\s*он|беременных|геймпадов|джойстиков|обучения|настройки|игры|игре|рестораны|сада|макияж|знаменитости|каталог|part\s*\d+|pt\.?\s*\d+|ним|томми|танки|звуки|карты|версии|версии\s+игры|полный\s+комплект|стандартная|профессиональный|обновляемая|сингл|клиент|серв|отдельно|мужская/женская|набор\s+реалистичных\s+линз|фракции|кричалки|осознание|основам|симс|7wolf|back|and\s+ritchie|and\s+roger|2d|3d|игр|книги|линия|бонусы|избранное|только\s+хиты|русских\s+игр|лучших\s+игр|самых\s+лучших|текстовых\s+стратегий|ужасов)$', re.I)

def _clean_br(s):
    s = re.sub(r'^\d{4,}\s+(?=[A-Za-zА-Яа-яЁё]{3,})', '', (s or '').strip()).strip()
    return '' if RE_JUNK_BR.match(s) else s

def _extract_addon_game(clean, cat_addon=False):
    nl = re.sub(r'^\([^)]+\)\s*', '', RE_LEAD_TAGS.sub('', clean).strip()).strip()
    if m_lg := RE_LEAD_MOD_GAME.match(nl):
        if len(cb := clean_b(m_lg.group(1))) >= 3: return [cb]
    if re.match(r'^\[(?:Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Моды|Cheat)\]', clean, re.I):
        if mg := extract_mods_game(nl): return mg
    is_ad = cat_addon or bool(RE_ADDON_HEAD.match(nl)) or bool(re.search(r'\b(?:мод|моды|модификация|аддон|чит|русификатор|сборка\s+модов|патч|руководство|дополнение|треков\s+для|карт\s+с|компаний\s+для|кампаний\s+для|mod\s+v?\d|benchmark)\b', nl, re.I))
    has_vr = (not RE_VR_ONLY.search(nl)) and bool(re.search(r'(?:\bVR\b|\[VR\]|\(VR\))', nl, re.I))
    if not is_ad and not has_vr: return []
    if bg := _pick_bracket_games(nl): return bg
    if pg := _bm._pick_parens(nl): return pg
    for m in reversed(list(re.finditer(r'\b(?:для\s+(?:сетевой\s+)?игры|к\s+играм|к\s+игре|к|для|for)\s+(?:игры\s+)?([^(\[\]]+)', nl, re.I))):
        tgt = RE_ADDON_TAIL.sub('', m.group(1).lstrip(': ')).strip()
        if not re.match(r'^(?:русск|английск|немецк|любой|любых|пираток|режима|глобальн|беременн|детей|подростк|студент|мужчин|женщин|симов|домов|всех\s+аддон|различным|геймпад|джойстик|обучен|настройк|игре\b|мануал|игр\s+линейки|линейки|движка|одиночной|рождеств|сборных|зс\+авн|и\s+the\s+sims|повышени|работы|создани|gog|v?\d)', tgt, re.I):
            rps = [p.strip() for p in RE_SEP.split(tgt) if p.strip()]
            res = [clean_b(p) for p in rps[:4] if len(clean_b(p)) >= 3 and len(clean_b(p).split()) <= 5 and (re.search(r'[A-Za-z]{3,}', clean_b(p)) or clean_b(p)[0].isupper()) and not RE_TECH_TAG.match(clean_b(p)) and not RE_JUNK_BR.match(clean_b(p))]
            if res: return res
    head_plain = re.split(r'\s*(?:\[|\()', nl, 1)[0].strip()
    if m_left := re.match(r'^(.+?)\s+[-–—]\s+(?:Аддон(?:ы)?|Addons?|Мод(?:ы)?|Mods?|Патч[и]?|Patch|Русификатор)\b', head_plain, re.I):
        if len(cb := clean_b(m_left.group(1))) >= 3 and not RE_ADDON_HEAD.match(cb) and not RE_JUNK_BR.match(cb): return [cb]
    if RE_STUDIO_HEAD.match(nl):
        cb = clean_b(re.split(r'\s*(?:\(|\[)', re.sub(r'^(?:текста|звука|озвучки|и\s+звука|для|на|к|по|из|игры)\b\s*', '', RE_ADDON_HEAD.sub('', RE_STUDIO_HEAD.sub('', nl)).strip(' -—:–'), flags=re.I).strip(), 1)[0].strip())
        if len(cb) >= 2 and not RE_TECH_TAG.match(cb) and not RE_JUNK_BR.match(cb): return [cb]
    if m_any := re.search(r'\b((?:The\s+)?(?:Sims|Симс)(?:\s*[234])?(?!\s*(?:Resource|Resours))|S\.?T\.?A\.?L\.?K\.?E\.?R\.?|Skyrim|Fallout\s*(?:3|4|New\s+Vegas)|Minecraft)\b', head_plain, re.I):
        if len(cb := clean_b(m_any.group(1))) >= 3: return [cb]
    return ['Прочее (моды и патчи)'] if is_ad else []
# === END BLOCK: addon ===

# === BLOCK: main ===
# BUILD: v5.0-extract-branches-accepts-folder-cat | DATE: 2026-12-09 16:04
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v50_passes_folder_cat_to_addon_extractor_u8) — Updates extract_branches(raw, fcat='') in BLOCK: main to detect add-on source folders ('прочее для windows-игр')

def extract_branches(raw, fcat=''):
    clean = RE_PREFIX.sub('', raw).strip()
    cat_addon = 'прочее для windows-игр' in (fcat or '').lower()
    if re.search(r'(?:\[Антология\]|\bАнтология\b|\bAnthology\b)', clean, re.I):
        no_a = re.sub(r'\[(?:Антология|Anthology|Scene|ISO|RIP|P2P|L|P|RUS|ENG|GOG|Steam)\]', ' ', clean, flags=re.I).strip()
        prim = pick_prim(re.split(r'\s*(?:\(|\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', no_a).strip(), 1)[0].strip())
        base = clean_b(prim) or prim or raw.strip()
        sub = re.split(r'\s*(?:,|\+|I\s*,\s*II\b)', re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() if base.lower().startswith('антология') else prim, 1, flags=re.I)[0].strip()
        fran = get_franchise(sub) if sub else ''
        nm = fran if len(fran) >= 3 else (re.sub(r'^антология\s*[:\-–—]?\s*', '', base, flags=re.I).strip() or base)
        return [f"{nm} (Антология)"], False
    if ag := [x for x in (_clean_br(y) for y in _extract_addon_game(clean, cat_addon=cat_addon)) if x]:
        return ag, len(ag) > 1
    is_pk = bool(re.search(r'\[(?:Сборник|Trilogy|Collection)\]', clean, re.I))
    prim = pick_prim(re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', RE_LEAD_TAGS.sub('', clean).strip(), 1)[0].strip())
    if not is_pk and '+' not in prim and re.match(r'^[^()]{6,}\([^()]{4,}\)', prim):
        prim = re.sub(r'\s*\([^()]{4,}\)', '', prim).strip()
    base = _clean_br(clean_b(prim)) or clean_b(prim) or prim or raw.strip()
    if re.match(r'^\d+\s*,\s*\d+\s*,\s*\d+\b', prim) or (not is_pk and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim)):
        return [base], False
    br = []
    if mn := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s+(1\s*[+,]\s*2.*)$', prim):
        fran = get_franchise(mn.group(1))
        for t in [x.strip(' -—:') for x in RE_SEP.split(RE_ED.sub('', mn.group(2))) if x.strip()]:
            br.append(fran if t == '1' else f"{fran} {t}")
    elif mp := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s*\(([^)]+)\)$', prim):
        fran = get_franchise(mp.group(1))
        for t in [x.strip() for x in RE_SEP.split(mp.group(2)) if x.strip()]:
            br.append(f"{fran} {clean_b(t)}")
    else:
        pts = [p.strip() for p in RE_SEP.split(prim) if p.strip()]
        pref = get_franchise(pts[0]) if pts else ''
        for i, p in enumerate(pts):
            if cb := clean_b(p):
                br.append(f"{pref} {cb}" if (i > 0 and pref and pref.lower() not in cb.lower() and (not is_pk or RE_BARE_NUM.match(cb))) else cb)
    return list(dict.fromkeys(x for x in (_clean_br(y) for y in br) if x)) or [base], True
# === END BLOCK: main ===

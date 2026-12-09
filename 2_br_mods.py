# BUILD: v1.8-modular-blocks-and-junk-parens-filter | DATE: 2026-12-09 16:02
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v18_splits_blocks_and_blocks_junk_parens_u8) — Splits 2_br_mods.py into blocks (tags, extract) under 4.5 KB and filters publisher/version noise in brackets and parentheses

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_sp = spec_from_file_location('br_clean2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2_br_clean.py'))
_bc = module_from_spec(_sp); _sp.loader.exec_module(_bc)
clean_b = _bc.clean_b

# === BLOCK: tags ===
# BUILD: v2.3-block-localization-studios-in-brackets | DATE: 2026-12-09 16:22
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v23_blocks_localization_studios_in_brackets_u8) — Adds voiceover and fan-localization teams to RE_PUB_PAR in BLOCK: tags of 2_br_mods.py

RE_TECH = re.compile(
    r'^(?:RUS|ENG|NEM|GER|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|SPA|ITA|P|L|DL|P2P|Scene|ISO|RIP|'
    r'GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|'
    r'Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|'
    r'NoCD|Update|Patch|Fixed\s+Patch|Официальн(?:ые|ый)\s+патч[и]?|DLC|Аддон(?:ы)?|Addons?|'
    r'Maps?|PS3|PS4|PS5|Switch|Xbox|Guide|Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Other|Save|'
    r'CODEX|PLAZA|RUNE|TENOKE|EMPRESS|FLT|DODI|FitGirl|Full|Space|Pack|Plugins?|Interface|'
    r'BAIN\s*ready|NMM\s*версии|RELEASE\s*\d*|lite|ENBseries.*|Full\s+CarsPack|Windows|Linux|'
    r'MacOS|DOS|нет|2D|3D|любая|любой|версия|обновленное\s+издание|online|runlimited)$',
    re.I,
)
RE_LANG_COMBO = re.compile(
    r'^(?:RUS|ENG|NEM|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA)'
    r'(?:\s*[+/,]\s*(?:RUS|ENG|NEM|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA|\d+))+$',
    re.I,
)
RE_PUB_PAR = re.compile(
    r'(?:\b(?:Акелла|1[СC]|Бука|Новый\s+Диск|Руссобит(?:-М)?|Фаргус|Триада|7\s*Волк|'
    r'Snowball|GSC|Nival|Larian|Ubisoft|EA|Electronic\s+Arts|Valve|Bethesda|Activision|'
    r'TTL\s*T\.?Community|COOL[\s-]GAMES|SynthVoice(?:Ru)?|GamesVoice|Mechanics\s+VoiceOver|'
    r'R\.?G\.?\s*MVO|Strategic\s+Music|ElikaStudio|Eloquence\s+Studio|Replika|Voice\s+of\s+Folk|'
    r'DreamVoice|ZoG(?:\s+Forum\s+Team)?|ENPY|Tolma4(?:\s+Team)?|Siberian\s+Studio|RUnlimited)\b|'
    r'\b(?:ENG|RUS|NEM|GER|FRA|SPA|ITA|MULTI)\b\s*,|'
    r'^(?:для\s+(?:русской|английской|немецкой|любой)\s+версии|поддерживаемая\s+версия|'
    r'фанатский\s+порт|версия\s+игры|оригинал\s+от))',
    re.I,
)
RE_COUNT_TOK = re.compile(
    r'^(?:[<>~+]?\s*\d+\s*\+?\s*(?:maps?|карт[ыа]?|tracks?|трек(?:ов|и)|песен|skins?|'
    r'скин(?:ов|ы)|cars?|авто|mods?|мод(?:ов|ы)|missions?|мисси[йя]|levels?|уровн(?:ей|и)|'
    r'saves?|сейв(?:ов|ы))|[<>~]\s*\d+[a-zа-яё]*)$',
    re.I,
)
# === END BLOCK: tags ===

# === BLOCK: extract ===
# BUILD: v2.6-skip-more-count-and-in-parens | DATE: 2026-12-09 16:28
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v26_skips_more_count_and_in_parens_u8) — Rejects '(более N ...)', '(бонус)', and '(в ...)' descriptive parentheses in _PAR_SKIP_RX

_PAR_SKIP_RX = re.compile(
    r'^(?:\d{4}|v?\d|b\d|beta|alpha|альфа|бета|final|rus|eng|nem|space|ground|lite|'
    r'для\s+|поддерживаем|верси|фанатск|обновлен|мод[ыаоу]?|mod[s]?\b|модул|'
    r'звук|текст|патч|patch|набор\s+|сборник\s+|официальн|русификатор|перевод|исправлен|'
    r'открыти[ея]|unofficial|любой\s+патч|powerpack|launcher|randomizer|artbook|'
    r'piggyback|futurepress|doublejump|versus\s+books|poker|roinfo\.ru|'
    r'криминальная\s+россия|тайные\s+тропы|архив\s+патчей|'
    r'directx|vcredist|xna|physx|openal|x86|nfo\s*,|'
    r'авторск(?:ая|ие)\s+работ|част[ьи]\s+\d|без\s+оригинала|md\s*revoice|'
    r'более\s+\d|бонус\b|в\s+(?:переводе|т\.?\s*ч|интернете|игре)\b)',
    re.I,
)

def pick_brackets(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = m.group(1).strip()
        if (RE_TECH.match(inner) or RE_LANG_COMBO.match(inner) or RE_PUB_PAR.search(inner)
                or _PAR_SKIP_RX.match(inner) or re.match(r'^(?:v|b|r)?\d', inner, re.I)
                or re.match(r'^[A-ZА-ЯЁ]{2,4}$', inner)
                or re.search(r'\b(?:mod|мод|modification|patch|патч|текст|звук|озвучка|release|bain|nmm|enb|port|online|revoice)\b', inner, re.I)):
            continue
        head_part = re.split(r'\s*(?:,(?!\d{3}\b)|/)\s*(?=\d|v?\d|b\d|build|upd|патч|верси)', inner, maxsplit=1, flags=re.I)[0]
        head_part = re.split(r'\s+[-–—]\s+(?=v?\d+\.\d+|\d+\s*dlc\b|episodes?\b)', head_part, maxsplit=1, flags=re.I)[0]
        segs = [s.strip() for s in re.split(r'\s*(?:,(?!\d{3}\b)|/)\s*', head_part) if s.strip()]
        if len(segs) == 2:
            if any(re.search(r'[А-Яа-яЁё]', x) for x in segs):
                lat = next((x for x in segs if not re.search(r'[А-Яа-яЁё]', x) and re.search(r'[A-Za-z]{2,}', x)), '')
                segs = [lat] if lat else segs[:1]
            elif '/' in head_part:
                segs = segs[:1]
        for raw_s in segs:
            if RE_COUNT_TOK.match(raw_s) or RE_PUB_PAR.search(raw_s) or _PAR_SKIP_RX.match(raw_s):
                continue
            cb = clean_b(raw_s) or raw_s
            if (len(cb) >= 3 and not RE_TECH.match(cb) and not RE_LANG_COMBO.match(cb)
                    and not RE_COUNT_TOK.match(cb) and not RE_PUB_PAR.search(cb) and not _PAR_SKIP_RX.match(cb)
                    and cb.lower() != 'final' and not re.match(r'^(?:v|b|r)?[\d.]+$', cb, re.I)
                    and not re.match(r'^[A-ZА-ЯЁ]{2,4}$', cb) and cb not in out):
                out.append(cb)
        if out:
            return out[:4]
    return out

def _pick_parens(txt):
    for m_p in re.finditer(r'\(([^()]{4,140})\)', txt):
        inn = m_p.group(1).strip()
        if RE_TECH.match(inn) or RE_LANG_COMBO.match(inn) or RE_PUB_PAR.search(inn) or RE_COUNT_TOK.match(inn) or _PAR_SKIP_RX.match(inn):
            continue
        if ' — ' in inn and '/' in inn:
            base, subs = inn.split(' — ', 1)
            return [f"{clean_b(base)} {clean_b(s)}" for s in subs.split('/') if len(clean_b(s)) >= 2][:4]
        cb = clean_b(inn)
        if len(cb) >= 4 and not RE_TECH.match(cb) and not RE_PUB_PAR.search(cb) and not RE_COUNT_TOK.match(cb) and not _PAR_SKIP_RX.match(cb) and not re.match(r'^\d+$', cb):
            return [cb]
    return []

def extract_mods_game(no_lead):
    if re.match(r'^Windows\s+7\s+Games\s+for\b', no_lead, re.I):
        return ['Windows 7 Games']
    no_lead = re.sub(r'^(?:\([^)]+\)\s*|(?:Аддон(?:ы)?|Addons?|Чит(?:ы)?|Cheats?|Модификаци[яи]|Мод(?:ы)?|Mods?)\s*[-–—:]?\s*)+', '', no_lead, flags=re.I).strip()
    if m_for := re.search(r'\b(?:Mod|Мод|дополнен(?:ие|ий)|модов|плагинов|объект(?:ы|ов)|прическ[иа]|одежд[аы])\s+(?:for|для|на)\s+(?:игры\s+)?([^(\[\]]+)', no_lead, re.I):
        cb = clean_b(m_for.group(1))
        if len(cb) >= 3 and not _PAR_SKIP_RX.match(cb):
            return [cb]
    head = re.split(r'\s*(?:\(|\[|\\)', no_lead, maxsplit=1)[0].strip()
    if m_ad := re.match(r'^(.+?)\s+[-–—]\s+(?:Аддон(?:ы)?|Addons?|Мод(?:ы)?|Mods?)\b', head, re.I):
        cb = clean_b(m_ad.group(1))
        if len(cb) >= 3 and not RE_TECH.match(cb):
            return [cb]
    if ':' in head:
        left, right = head.split(':', 1)
        if (not re.search(r'\b(?:mod|мод|pack|пак|сборник|patch|патч|maps?|карты|аддон|addon|чит|cheat)\b', left, re.I)
                and re.search(r'\b(?:mod|мод|pack|пак|сборник|patch|патч|тачко|авто|cars|tracks|dlc)\b', right, re.I)):
            cb = clean_b(left)
            if len(cb) >= 3:
                return [cb]
    if b_gs := pick_brackets(no_lead):
        return b_gs
    if p_gs := _pick_parens(no_lead):
        return p_gs
    return []
# === END BLOCK: extract ===

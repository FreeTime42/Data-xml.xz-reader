# BUILD: v1.8-modular-blocks-and-junk-parens-filter | DATE: 2026-12-09 16:02
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v18_splits_blocks_and_blocks_junk_parens_u8) — Splits 2_br_mods.py into blocks (tags, extract) under 4.5 KB and filters publisher/version noise in brackets and parentheses

import os, re
from importlib.util import spec_from_file_location, module_from_spec

_sp = spec_from_file_location('br_clean2', os.path.join(os.path.dirname(os.path.abspath(__file__)), '2_br_clean.py'))
_bc = module_from_spec(_sp); _sp.loader.exec_module(_bc)
clean_b = _bc.clean_b

# === BLOCK: tags ===
# BUILD: v3.4-block-blue-byte-and-sims-resource-tags | DATE: 2026-12-09 16:59
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v34_blocks_blue_byte_and_sims_resource_tags_u8) — Adds Blue Byte Software and The Sims Resource to RE_PUB_PAR in BLOCK: tags of 2_br_mods.py

RE_TECH = re.compile(
    r'^(?:RUS|ENG|NEM|GER|MULTI|JPN|CHI|KOR|ZHS|ZHT|FRA|SPA|ITA|P|L|DL|P2P|Scene|ISO|RIP|'
    r'GOG|Steam|Origin|Uplay|Epic|EGS|Portable|Repack|Demo|Alpha|Beta|Звук|Текст|Нейросеть|'
    r'Озвучка|VR|All\s+In\s+One|Online\s+Ready|Лицензия|Пиратка|Таблетка|Кряк|Crack|NoDVD|'
    r'NoCD|Update|Patch|Fixed\s+Patch|Официальн(?:ые|ый)\s+патч[и]?|DLC|Аддон(?:ы)?|Addons?|'
    r'Maps?|PS3|PS4|PS5|Switch|Xbox|Guide|Mods?(?:\s*\+\s*Patches|\s*/\s*Addon)?|Other|Save|'
    r'CODEX|PLAZA|RUNE|TENOKE|EMPRESS|FLT|DODI|FitGirl|SKIDROW|RELOADED|RAWLEX|REVOLT|'
    r'Full|Space|Pack|Plugins?|Interface|BAIN\s*ready|NMM\s*версии|RELEASE\s*\d*|lite|'
    r'ENBseries.*|Full\s+CarsPack|Windows|Linux|MacOS|DOS|нет|2D|3D|любая|любой|версия|'
    r'обновленное\s+издание|online|runlimited|финал|финальный\s+релиз|распакованный|'
    r'различные|неизвестно|не\s+требуется|не\s+важно|русский|все|vanilla|stable|server|serv|серв)$',
    re.I,
)
RE_LANG_COMBO = re.compile(
    r'^(?:RUS|ENG|NEM|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA)'
    r'(?:\s*[+/,]\s*(?:RUS|ENG|NEM|MULTI|JPN|CHI|KOR|FRA|GER|SPA|ITA|\d+))+$',
    re.I,
)
RE_PUB_PAR = re.compile(
    r'(?:\b(?:Акелла|1[СC]|Бука|Новый\s+Диск|Руссобит(?:-М)?|Фаргус|Триада|7\s*Волк|'
    r'СофтКлаб|Экс[Фф]орс|МедиаХауз|Медиа-Сервис|Snowball|GSC|Nival|Larian|Ubisoft|EA|'
    r'Electronic\s+Arts|Valve|Bethesda|Activision|Paradox\s+Interactive|Sega|Piranha\s+Bytes|'
    r'Blue\s+Byte(?:\s+Software)?|The\s+Sims\s+Resour[cs]e|'
    r'SCS\s+Software|TTL\s*T\.?Community|COOL[\s-]GAMES|SynthVoice(?:Ru)?|GamesVoice|'
    r'Mechanics\s+VoiceOver|R\.?G\.?\s*MVO|Strategic\s+Music|ElikaStudio|Eloquence\s+Studio|'
    r'Replika|Voice\s+of\s+Folk|DreamVoice|ZoG(?:\s+Forum\s+Team)?|ENPY|Tolma4(?:\s+Team)?|'
    r'Siberian\s+Studio|RUnlimited|САРМАТ|SARMAT)\b|\b(?:ENG|RUS|NEM|GER|FRA|SPA|ITA|MULTI)\b\s*,|'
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
# BUILD: v3.6-filter-tom11-20-descriptive-and-tech-brackets | DATE: 2026-12-09 19:41
# ENCODING: UTF-8 (no BOM)
# CODE: (br_mods_2_v36_filters_tom11_20_descriptive_brackets_u8) — Blocks remaining Russian descriptive and technical brackets ('от ...', 'convertion', 'singleplayer', 'разные', 'распаковывает') from snapshot parts 11-20

_PAR_SKIP_RX = re.compile(
    r'^(?:\d{4}|(?:v|b|r)\.?\s*\d|beta|alpha|альфа|бета|final|rus|eng|nem|space|ground|lite|'
    r'для\s+|поддерживаем|верси|фанатск|фан[\s-]мод|обновлен|обновл[её]н|мод[ыаоу]?|mod[s]?\b|модул|'
    r'звук|текст|патч|patch|набор\s+|сборник\s+|официальн|офиц\b|русификатор|перевод|исправлен|'
    r'открыти[ея]|unofficial|любой\s+патч|powerpack|launcher|randomizer|artbook|'
    r'piggyback|futurepress|doublejump|versus\s+books|poker|roinfo\.ru|'
    r'криминальная\s+россия|тайные\s+тропы|архив\s+патчей|'
    r'directx|vcredist|xna|physx|openal|x86|amd64|europe|nfo\s*,|'
    r'авторск(?:ая|ие)\s+работ|част[ьи]\s+\d|без\s+оригинала|md\s*revoice|mgvdub|'
    r'более\s+\d|бонус\b|bonus\b|в\s+(?:переводе|т\.?\s*ч|интернете|игре)\b|'
    r'подходят|подростк|цвета\s+кожи|объект|одежд|прическ|мебел|скин|skins|sounds|'
    r'эромод|упакован|продолжени|трейлер|школьник|track\s+pack|wineskin|uk\s+retail|'
    r'scens/|vista|works\s+on|отдельно|распакован|различн|неизвестно|не\s+требуется|не\s+важно|'
    r'by\s+|релиз\s+|capture\s+the\s+flag|death\s*match|assault|domination|campaigns|'
    r'fixed|hotfix|cracked|install|build\s*\d|ver\.?\s*\d|multi\d+|any\s*>|color\s+fix|'
    r'custom\s+(?:maps|tracks)|developer|outdated|multilanguage|mutliplayer|multiplayer\s+mod|'
    r'offline|none|package|no\s+cheats|not\s+audi|notes|navi\s+version|all\s+addons|add[\s-]?on|'
    r'gamedata|freight|passenger|iccup|cryengine|steam\s+workshop|эксклюзив|сборка|рсп|дополнение|'
    r'полный\s+комплект|стандартн|профессиональн|сингл\b|обновляем|winter\s+(?:pack|update)|'
    r'first\s+update|update\s+|title\s+update|wrapper|episodes?\s+\d|simulator\b|clone\s+hero|omod\b|'
    r'part\s*\d|только\s+\.|с\s+инсталлом|русификация\s+с|original\s*\+|внимание|работает|'
    r'pdf|png|mp4|cbr|cbz|epub|fb2|djvu|cartridge|complete\s+collections|'
    r'фракции|кричалки|осознание|основам|сервер\+клиент|сталкер\s+т|vinyls|vc:?mp|version\d+|remaking|rhl\d+|'
    r'от\s+|convertion|singleplayer|любительск|автономн|разные|распаковывает|решена\s+проблема|'
    r'русский/|графитки|карты\s+для|коллекция\s+трасс|подборка\s+картин|на\s+основе|cpma|navi|ragdoll|mansion|iso\s*\+|light\s+\d)',
    re.I,
)

def pick_brackets(txt):
    out = []
    for m in re.finditer(r'\[([^\[\]]{2,180})(?:\]|$)', txt):
        inner = re.sub(r'^(?:addon\s+for|for|a)\s+', '', m.group(1).strip(), flags=re.I).strip(' "«»')
        if (RE_TECH.match(inner) or RE_LANG_COMBO.match(inner) or RE_PUB_PAR.search(inner)
                or _PAR_SKIP_RX.match(inner) or re.match(r'^(?:v|b|r)\.?\s*\d', inner, re.I)
                or re.match(r'^[A-ZА-ЯЁ]{2,4}$', inner)
                or re.search(r'\b(?:mod|мод|modification|patch|патч|текст|звук|озвучка|release|bain|nmm|enb|port|online|revoice|sdk|kit)\b', inner, re.I)):
            continue
        head_part = re.split(r'\s*(?:,(?!\d{3}\b)|/)\s*(?=\d|v?\d|b\d|build|upd|патч|верси)', inner, maxsplit=1, flags=re.I)[0]
        head_part = re.split(r'\s+(?:[-–—]\s+(?=v?\d+(?:\.\d+)?|\d+\s*dlc\b|episodes?\b)|\+\s*\d*\s*dlc\b)', head_part, maxsplit=1, flags=re.I)[0]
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
                    and cb.lower() != 'final' and not re.match(r'^(?:v|b|r)\.?\s*[\d.,]+$', cb, re.I)
                    and not re.match(r'^[A-ZА-ЯЁ]{2,4}$', cb) and cb not in out):
                out.append(cb)
        if out:
            return out[:4]
    return out

def _pick_parens(txt):
    for m_p in re.finditer(r'\(([^()]{4,140})\)', txt):
        inn = re.sub(r'^(?:addon\s+for|for|a)\s+', '', m_p.group(1).strip(), flags=re.I).strip(' "«»')
        if RE_TECH.match(inn) or RE_LANG_COMBO.match(inn) or RE_PUB_PAR.search(inn) or RE_COUNT_TOK.match(inn) or _PAR_SKIP_RX.match(inn):
            continue
        if re.search(r'\bmodification\b', inn, re.I):
            continue
        if ' — ' in inn and '/' in inn:
            base, subs = inn.split(' — ', 1)
            return [f"{clean_b(base)} {clean_b(s)}" for s in subs.split('/') if len(clean_b(s)) >= 2][:4]
        if ',' in inn and not re.search(r'\b(?:I{1,3}|IV|V|2|3|4|40,000)\b', inn):
            continue
        if re.search(r'[а-яё]{3,}', inn) and not re.search(r'[A-Za-z]{3,}', inn) and len(inn.split()) >= 2:
            continue
        cb = clean_b(inn)
        if len(cb) >= 4 and not RE_TECH.match(cb) and not RE_PUB_PAR.search(cb) and not RE_COUNT_TOK.match(cb) and not _PAR_SKIP_RX.match(cb) and not re.match(r'^\d+$', cb):
            return [cb]
    return []

def extract_mods_game(no_lead):
    if re.match(r'^Windows\s+7\s+Games\s+for\b', no_lead, re.I):
        return ['Windows 7 Games']
    no_lead = re.sub(r'^(?:\([^)]+\)\s*|(?:Аддон(?:ы)?|Addons?|Чит(?:ы)?|Cheats?|Модификаци[яи]|Мод(?:ы)?|Mods?)\s*[-–—:]?\s*)+', '', no_lead, flags=re.I).strip()
    if b_gs := pick_brackets(no_lead):
        return b_gs
    if p_gs := _pick_parens(no_lead):
        return p_gs
    if m_for := re.search(r'\b(?:Mod|Мод|дополнен(?:ие|ий)|модов|плагинов|объект(?:ы|ов)|прическ[иа]|одежд[аы])\s+(?:for|для|на)\s+(?:игры\s+)?([^(\[\]+]+)', no_lead, re.I):
        cb = clean_b(m_for.group(1))
        if len(cb) >= 3 and not _PAR_SKIP_RX.match(cb) and len(cb.split()) <= 5 and (re.search(r'[A-Za-z]{3,}', cb) or cb[0].isupper()):
            return [cb]
    return []
# === END BLOCK: extract ===

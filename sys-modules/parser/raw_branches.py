# BUILD: v1.3-strip-leading-dl-cd-tags | DATE: 2026-12-11 11:28
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_raw_branches_v13_strip_dl_cd_tags_u8) — Strips leading carrier tags ([DL], [CD], [DVD], [ISO]) and status symbols from branch titles

import re

_LEAD_SYM = re.compile(
    r'^(?:[\s\xa0]+|\[\s*(?:Опрос|DL|CD|DVD|ISO)\s*\]|[»√·•*!?#\-–—]+|[TТ](?=[\s\xa0]*[·•\-–—»√#]))+',
    re.I,
)

def extract_raw_branch(raw, fcat=''):
    t = _LEAD_SYM.sub('', (raw or '').replace('\xa0', ' ').strip()).strip()
    if not t:
        return ['Без названия'], False
    return [t], False

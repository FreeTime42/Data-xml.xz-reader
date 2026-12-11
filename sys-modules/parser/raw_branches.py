# BUILD: v1.4-strip-in-dev-tag-from-branch-name | DATE: 2026-12-11 11:42
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_raw_branches_v14_strip_in_dev_u8) — Strips [В разработке] / [Early Access] from branch title so the status renders as a clean UI badge instead of polluting the branch name

import re

_LEAD_SYM = re.compile(
    r'^(?:[\s\xa0]+|\[\s*(?:Опрос|DL|CD|DVD|ISO)\s*\]|[»√·•*!?#\-–—]+|[TТ](?=[\s\xa0]*[·•\-–—»√#]))+',
    re.I,
)
_DEV_TAG = re.compile(
    r'(?:^|\s)\[\s*(?:В\s+разработке|Early\s+Access|Ранний\s+доступ)\s*\](?=\s|$)',
    re.I,
)

def extract_raw_branch(raw, fcat=''):
    t = _LEAD_SYM.sub('', (raw or '').replace('\xa0', ' ').strip()).strip()
    t = _DEV_TAG.sub(' ', t).strip()
    t = re.sub(r'\s{2,}', ' ', t).strip()
    if not t:
        return ['Без названия'], False
    return [t], False

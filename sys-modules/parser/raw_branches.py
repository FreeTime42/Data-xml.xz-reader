# BUILD: v1.0-raw-single-item-branches | DATE: 2026-12-11 11:14
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_raw_branches_v10_u8) — Creates raw_branches.py returning a single raw branch per torrent item without auto-merging

import re

_LEAD_SYM = re.compile(r'^(?:[»√*!?#TТ]\s*·\s*|\[\s*Опрос\s*\]\s*)+', re.I)

def extract_raw_branch(raw, fcat=''):
    t = _LEAD_SYM.sub('', (raw or '').strip()).strip()
    if not t:
        return ['Без названия'], False
    return [t], False

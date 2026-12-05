# BUILD: v1.3-raise-block-limit-to-15kb | DATE: 2026-12-05 23:25
# ENCODING: UTF-8 (no BOM)
# CODE: (chk_meta_0_v13_raises_max_bytes_limit_to_15kb_while_keeping_000_help_guard_u8) — Raises MAX_BYTES from 5KB to 15KB (15360 bytes) while keeping 000_help.py overwrite protection
import os, re

MOD_NAME = '0_chk_meta.py'
MAX_BYTES = 15360
PROTECTED = {'000_help.py'}

def check_hash(fn, body, bn=""):
    if fn in PROTECTED and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), fn)):
        return body, f"Файл {fn} защищён от перезаписи (аварийный спасатель)"
    if not bn:
        ls = [l.strip() for l in body.split('\n') if l.strip()]
        if len(ls) < 3 or not ls[0].startswith('# BUILD:') or not ls[1].startswith('# ENCODING:') or not ls[2].startswith('# CODE:'):
            return body, f"В {fn} не хватает шапки (# BUILD / # ENCODING / # CODE)"
    return body, ""

def check_size(fn, body):
    sz = len(body.encode('utf-8'))
    if sz > MAX_BYTES:
        return f"Размер {fn} ({sz/1024:.2f} КБ) превышает лимит {MAX_BYTES/1024:.2f} КБ"
    return ""

def apply_target(base, fn, bn, body):
    fp = os.path.join(base, fn)
    if not bn:
        hdr = "# -*- coding: utf-8 -*-\n" if fn == '1_console.py' else ""
        return fp, hdr + body.strip() + "\n", fn, ""
    if not os.path.exists(fp):
        return fp, "", "", f"Файл {fn} не найден для блока '{bn}'"
    old = open(fp, encoding='utf-8').read()
    rx = re.compile(rf'(^[ \t]*(?:#|//)\s*===\s*BLOCK:\s*{re.escape(bn)}\s*===[ \t]*\n)(.*?)(\n[ \t]*(?:#|//)\s*===\s*END BLOCK:\s*{re.escape(bn)}\s*===)', re.M | re.S)
    m = rx.search(old)
    if not m:
        return fp, "", "", f"Блок '{bn}' не найден в {fn}"
    new_code = old[:m.start(2)] + body.strip() + old[m.end(2):]
    return fp, new_code, f"{fn} -> '{bn}'", ""

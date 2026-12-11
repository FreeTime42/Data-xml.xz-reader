# BUILD: v1.0-updater-tail-and-checksum-guard | DATE: 2026-12-11 10:06
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_updater_tail_guard_v10_plugin_u8) — Validates # END_CHUNK marker/checksum and extracts exact truncated tail lines when SyntaxError occurs during update staging

import hashlib, re

_END_RX = re.compile(r'(?m)^#\s*END_CHUNK(?::([0-9a-fA-F]{4,16}))?\s*$')

def check_and_strip(body):
    lines = (body or '').splitlines()
    if not lines:
        return body, "Пустое тело куска"
    last_non_empty = next((ln.strip() for ln in reversed(lines) if ln.strip()), "")
    m = _END_RX.match(last_non_empty)
    clean_body = _END_RX.sub('', body).rstrip()
    if m and m.group(1):
        want = m.group(1).lower()
        got = hashlib.sha256(clean_body.encode('utf-8')).hexdigest()[:len(want)]
        if got != want:
            tail = " | ".join(x.strip() for x in clean_body.splitlines()[-4:] if x.strip())
            return clean_body, f"Контрольная сумма куска не совпала (ожидалось {want}, получено {got}; байт={len(clean_body.encode('utf-8'))}). Хвост: {tail}"
    return clean_body, ""

def format_syntax_err(fn, body, se):
    raw_lines = [ln for ln in (body or '').splitlines() if ln.strip()]
    tail = "\n".join(f"    {i}: {ln}" for i, ln in enumerate(raw_lines[-5:], max(1, len(raw_lines) - 4)))
    has_end = bool(_END_RX.search(body or ''))
    b_len = len((body or '').encode('utf-8'))
    end_note = "маркер # END_CHUNK найден" if has_end else "НЕТ маркера # END_CHUNK (возможен обрыв буфера!)"
    return (
        f"[0_update.py] Синтаксис {fn} (стр. {se.lineno}): {se.msg}\n"
        f"[TAIL-GUARD] Принято байт: {b_len} | {end_note}\n"
        f"[TAIL-GUARD] Последние строки куска:\n{tail}"
    )
# END_CHUNK

# BUILD: v1.13-validate-chain-and-provides-headers | DATE: 2026-12-09 15:49
# ENCODING: UTF-8 (no BOM)
# CODE: (chk_meta_0_v113_validates_chain_and_provides_headers_u8) — Validates # CHAIN: (PREV/NEXT file existence) and # PROVIDES: (declared symbols presence) in 0_chk_meta.py

import os, re

MOD_NAME = '0_chk_meta.py'
MAX_BYTES = 15360
PROTECTED = {'000_help.py'}
_LEGACY_RX = re.compile(r'^\d{1,3}_[A-Za-z0-9_]+\.[a-z]+$')
_SNAKE_FILE_RX = re.compile(r'^[a-z][a-z0-9]*(?:_[a-z0-9]+)*\.(?:py|js|json|html|css|sql|toml|yaml|yml)$')
_KEBAB_DOC_RX = re.compile(r'^(?:\d{4}-\d{2}-\d{2}_[a-z][a-z0-9]*_)?[a-z0-9]+(?:-[a-z0-9]+)*\.(?:md|txt)$')
_KEBAB_DIR_RX = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')

def check_naming(rel_path, base):
    norm_p = rel_path.replace('\\', '/').strip('/')
    if not norm_p or '..' in norm_p.split('/'):
        return f"Некорректный путь: {rel_path}"
    parts = norm_p.split('/')
    fn = parts[-1]
    if os.path.exists(os.path.join(base, *parts)) or _LEGACY_RX.match(fn):
        return ""
    for d in parts[:-1]:
        if d not in ('local_data', '000_Start_log') and not _KEBAB_DIR_RX.match(d):
            return f"Папка '{d}' нарушает стандарт (нужен kebab-case, пример: steam-tools/)"
    if fn.endswith(('.md', '.txt')):
        if not _KEBAB_DOC_RX.match(fn):
            return f"Документ '{fn}' нарушает стандарт (нужен kebab-case или ГГГГ-ММ-ДД_категория_суть.md)"
    elif not _SNAKE_FILE_RX.match(fn):
        return f"Файл кода '{fn}' нарушает стандарт (нужен snake_case без сокращений, пример: data_processor.py)"
    return ""

def check_chain(base, body):
    head = '\n'.join(body.split('\n')[:12])
    if m_ch := re.search(r'(?m)^#\s*CHAIN:\s*(.+)$', head):
        for ref in re.findall(r'\b(?:PREV|NEXT):\s*([A-Za-z0-9_./-]+\.(?:py|js))', m_ch.group(1)):
            if not os.path.exists(os.path.join(base, *ref.split('/'))):
                return f"В # CHAIN: указан несуществующий файл '{ref}'"
    if m_pr := re.search(r'(?m)^#[^\n]*\bPROVIDES:\s*([^\n|]+)', head):
        items = [x.strip() for x in m_pr.group(1).split(',') if x.strip() and x.strip() != '-']
        if items:
            declared = _extract_funcs(body) | set(re.findall(r'\b(?:let|const|var)\s+([A-Za-z0-9_$]+)\b', body))
            miss = [x for x in items if x not in declared and not re.search(rf'\b{re.escape(x)}\s*=', body)]
            if miss:
                return f"В # PROVIDES: заявлены отсутствующие символы: {', '.join(miss)}"
    return ""

def check_hash(fn, body, bn=""):
    base = os.path.dirname(os.path.abspath(__file__))
    bname = os.path.basename(fn)
    if bname in PROTECTED and os.path.exists(os.path.join(base, bname)):
        return body, f"Файл {bname} защищён от перезаписи (аварийный спасатель)"
    if not bn:
        if err := check_naming(fn, base):
            return body, err
        if fn.endswith('.py'):
            ls = [l.strip() for l in body.split('\n') if l.strip()]
            if len(ls) < 3 or not ls[0].startswith('# BUILD:') or not ls[1].startswith('# ENCODING:') or not ls[2].startswith('# CODE:'):
                return body, f"В {fn} не хватает шапки (# BUILD / # ENCODING / # CODE)"
        if err := check_chain(base, body):
            return body, err
    return body, ""

def check_size(fn, body):
    sz = len(body.encode('utf-8'))
    if sz > int(MAX_BYTES * 1.1):
        return f"Размер {fn} ({sz/1024:.2f} КБ) превышает жёсткий лимит {MAX_BYTES*1.1/1024:.2f} КБ"
    if sz > MAX_BYTES:
        print(f"  [WARN] {fn} близок к лимиту ({sz/1024:.2f} КБ > 15.00 КБ). Рекомендуется разбить.")
    return ""

def _extract_funcs(txt):
    py_f = re.findall(r'^[ \t]*def\s+([A-Za-z0-9_]+)\s*\(', txt, re.M)
    js_f = re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', txt)
    return set(py_f) | {a or b for a, b in js_f}

def apply_target(base, fn, bn, body):
    parts = [p for p in fn.replace('\\', '/').split('/') if p and p != '.']
    fp = os.path.join(base, *parts)
    rel_lbl = '/'.join(parts)
    if not bn:
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        hdr = "# -*- coding: utf-8 -*-\n" if rel_lbl == '1_console.py' else ""
        return fp, hdr + body.strip() + "\n", rel_lbl, ""
    if not os.path.exists(fp):
        return fp, "", "", f"Файл {rel_lbl} не найден для блока '{bn}'"
    old = open(fp, encoding='utf-8').read()
    rx = re.compile(rf'(^[ \t]*(?:#|//)\s*===\s*BLOCK:\s*{re.escape(bn)}\s*===[ \t]*\n)(.*?)(\n[ \t]*(?:#|//)\s*===\s*END BLOCK:\s*{re.escape(bn)}\s*===)', re.M | re.S)
    m = rx.search(old)
    if not m:
        return fp, "", "", f"Блок '{bn}' не найден в {rel_lbl}"
    old_f, new_f = _extract_funcs(m.group(2)), _extract_funcs(body)
    outside = old[:m.start(2)] + old[m.end(2):]
    outside_clean = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", '""', outside)
    outside_clean = re.sub(r'/\*[\s\S]*?\*/', '', outside_clean)
    outside_clean = re.sub(r'(?m)(?://|#).*$', '', outside_clean)
    lost = []
    for f in sorted(old_f - new_f):
        has_unused = bool(re.search(rf'(?:#|//)\s*UNUSED\s*:?\s*{re.escape(f)}\b', body))
        used_out = bool(re.search(rf'\b{re.escape(f)}\s*\(', outside_clean))
        if not has_unused or used_out:
            lost.append(f"{f} (вызывается снаружи)" if used_out else f)
    if lost:
        return fp, "", "", f"В блоке '{bn}' удалены существующие функции: {', '.join(lost)}"
    new_code = old[:m.start(2)] + body.strip() + old[m.end(2):]
    return fp, new_code, f"{rel_lbl} -> '{bn}'", ""

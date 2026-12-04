# -*- coding: utf-8 -*-
# TARGET: 2_branches.py
# BUILD: v1.6-safe-thousands-comma | DATE: 2026-12-04 23:26 | ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v16_ignore_thousands_separator_comma_u8) — Prevents splitting numbers like 40,000 while keeping list splitting intact
import re

RE_PREFIX = re.compile(r'^(?:[»√*!?#TТ]\s*·\s*|[^A-Za-zА-Яа-яЁё0-9\[(]+)+')
RE_ED = re.compile(r'\b(?:definitive|enhanced|remastered|redux|goty|complete|gold|deluxe|anniversary|classic|collection|edition|director\'?s\s*cut)\b', re.I)
RE_LEAD_TAGS = re.compile(r'^(?:\[[^\]]+\]\s*)+')
RE_SEP = re.compile(r'\s*(?:\+|,(?!\d{3}\b))\s*')

def clean_b(s):
    s = RE_ED.sub('', s.split(' / ')[0])
    s = re.sub(r'\(\d{1,2}\)', ' ', s).strip()
    return re.sub(r'\s{2,}', ' ', re.sub(r'\s*[-—:]+\s*', ' ', s)).strip(' -—:,+')

def get_franchise(p0):
    c0 = clean_b(p0)
    if ':' in p0: return clean_b(p0.split(':', 1)[0])
    m_num = re.sub(r'\s+(?:\d+|I{1,3}|IV|V)$', '', c0).strip()
    if m_num and m_num != c0: return m_num
    return re.sub(r'^(?:The\s+)?Ultimate\s+', '', c0, flags=re.I).strip() or c0

def extract_branches(raw):
    clean = RE_PREFIX.sub('', raw).strip()
    is_pack = bool(re.search(r'\[(?:Антология|Сборник|Trilogy|Collection)\]', clean, re.I))
    head = RE_LEAD_TAGS.sub('', clean).strip()
    head = re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', head, maxsplit=1)[0].strip()
    prim = head.split(' / ')[0].strip()
    base = clean_b(prim) or prim
    if not is_pack and not re.search(r'(?:\d\s*(?:\+|,(?!\d{3}\b))\s*\d|\+\s*[A-ZА-ЯЁ0-9])', prim):
        return [base], False
    br = []
    if m_num := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s+(1\s*[+,]\s*2.*)$', prim):
        fran = get_franchise(m_num.group(1))
        for t in [x.strip(' -—:') for x in RE_SEP.split(RE_ED.sub('', m_num.group(2))) if x.strip()]:
            if t == '1': br.append(fran)
            elif re.match(r'^(?:\d+|I{1,3}|IV|V)$', t): br.append(f"{fran} {t}")
            else: br.append(f"{fran}: {t}")
    elif m_par := re.match(r'^([A-Za-zА-Яа-яЁё0-9\'\s:-]+?)\s*\(([^)]+)\)$', prim):
        fran = get_franchise(m_par.group(1))
        for t in [x.strip() for x in RE_SEP.split(m_par.group(2)) if x.strip()]:
            br.append(f"{fran}: {clean_b(t)}")
    else:
        parts = [p.strip() for p in RE_SEP.split(prim) if p.strip()]
        pref = get_franchise(parts[0]) if parts else ''
        for i, p in enumerate(parts):
            cb = clean_b(p)
            if not cb: continue
            if i > 0 and pref and pref.lower() not in cb.lower():
                sep = ' ' if re.match(r'^(?:\d+|I{1,3}|IV|V)(?:\s+(?:\d+|I{1,3}|IV|V))*$', cb) else ': '
                cb = f"{pref}{sep}{cb}"
            if re.match(r'^.+\s+1$', cb): br.append(re.sub(r'\s+1$', '', cb))
            br.append(cb)
    seen, out = set(), []
    for b in br:
        k = re.sub(r'[^a-zа-яё0-9]+', '', b.lower())
        if k and k not in seen: seen.add(k); out.append(b)
    return (out or [base]), True

# -*- coding: utf-8 -*-
# TARGET: 2_test_parse.py
# BUILD: v3.2-extract-replies-metric | DATE: 2026-12-04 22:45 | ENCODING: UTF-8 (no BOM)
# CODE: (prs_2testparse_v32_extracts_forum_activity_replies_u8) — Extracts real topic replies/activity count before size line when post-leech download count is absent
import csv, json, os, re, sys
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
TEXT_DIR = os.path.join(BASE, 'local_data', 'textData')
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
os.makedirs(TEXT_DIR, exist_ok=True); os.makedirs(DATA_DIR, exist_ok=True)

sp = spec_from_file_location("br2", os.path.join(BASE, "2_branches.py"))
br2 = module_from_spec(sp); sp.loader.exec_module(br2)

RE_SIZE = re.compile(r'^(\d+(?:\.\d+)?)\s*(TB|GB|MB|KB)$', re.I)
RE_PIPE = re.compile(r'^(\d+)\s*\|\s*(\d+)$')
RE_AUTHOR_LINE = re.compile(r'^[A-Za-zА-Яа-яЁё0-9_.\- ]{2,32}\s*\[\s*\d+\s*\.\..*\]$')
RE_JUNK = re.compile(r'^(?:Страница\s+\d+|Пред\.|След\.|Список\s+форумов|Правила|Помощь|Поиск|Трекер|ЛС|Профиль|Выход|Тема|Торрент|Автор|Ответов|Последнее|Модераторы|Подфорумы|Прилеплены|Темы\s+форума|T|Т|√|»|\*|!|\?|#)$', re.I)

def to_mb(val, unit):
    v = float(val); u = unit.upper()
    return v * 1048576 if u == 'TB' else (v * 1024 if u == 'GB' else (v if u == 'MB' else v / 1024))

def guess_group(title):
    for m in reversed(re.findall(r'\[([^\]]{2,35})\]', title)):
        t = m.strip()
        if not re.match(r'^(?:P|L|RUS|ENG|MULTI\d*|DL|CD|DVD|GOG|Steam|RePack|Portable|Rip|Mod|VR|Антология|Сборник|Опрос|В разработке|Демоверсия|\d+\s*\.\..*)$', t, re.I): return t
    return ''

def is_author_cand(s):
    return bool(RE_AUTHOR_LINE.match(s)) or (len(s) <= 32 and not re.search(r'\(\d{4}\)|\[RUS|\[ENG|\[P\]|\[L\]|\[GOG\]|\[Steam\]|:|/', s, re.I))

def parse_file(fp, folder_cat):
    raw = open(fp, 'r', encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
    lines = [l.strip() for l in raw.split('\n') if l.strip()]
    items = []
    for i, l in enumerate(lines):
        m_sz = RE_SIZE.match(l)
        if not m_sz or i < 1 or i + 2 >= len(lines): continue
        if not (lines[i+1].isdigit() and lines[i+2].isdigit()): continue
        seeds, leeches = int(lines[i+1]), int(lines[i+2])
        dl = int(lines[i+3]) if (i + 3 < len(lines) and lines[i+3].isdigit()) else 0
        ft, author = '', ''
        for back in range(1, 6):
            if i - back < 0: break
            c = lines[i - back]
            if mp := RE_PIPE.match(c):
                if not dl: dl = int(mp.group(1))
                continue
            if c.isdigit():
                if not dl and int(c) < 500000: dl = int(c)
                continue
            if RE_JUNK.match(c) or RE_SIZE.match(c): continue
            if not author and is_author_cand(c):
                author = re.sub(r'\[\s*\d+\s*\.\..*?\]', '', c).strip(); continue
            if len(c) >= 5: ft = c; break
        if not ft: continue
        if not author: author = guess_group(ft)
        brs, is_pk = br2.extract_branches(ft)
        items.append({'full_title': ft, 'name': brs[0], 'branches': brs, 'is_pack': is_pk, 'folder_cat': folder_cat, 'author': author[:45], 'size': f"{m_sz.group(1)} {m_sz.group(2).upper()}", 'size_mb': round(to_mb(m_sz.group(1), m_sz.group(2)), 2), 'seeds': seeds, 'leeches': leeches, 'downloads': dl})
    return items

all_items, files_cnt = [], 0
for root, _, fs in os.walk(TEXT_DIR):
    rel = os.path.relpath(root, TEXT_DIR)
    fcat = 'Без раздела' if rel == '.' else ' > '.join(rel.split(os.sep))
    for fn in sorted(fs):
        if fn.endswith('.txt'): files_cnt += 1; all_items.extend(parse_file(os.path.join(root, fn), fcat))

if not all_items and files_cnt > 0:
    print("[ОШИБКА] Распознано 0 раздач — перезапись базы заблокирована!"); sys.exit(1)

open(os.path.join(DATA_DIR, 'database.json'), 'w', encoding='utf-8').write(json.dumps({'items': all_items}, ensure_ascii=False))
with open(os.path.join(DATA_DIR, 'database.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['Название', 'Ветка', 'Автор', 'Раздел', 'Размер', 'Сиды', 'Личи', 'Активность'])
    for x in all_items: w.writerow([x['full_title'], x['name'], x['author'], x['folder_cat'], x['size'], x['seeds'], x['leeches'], x['downloads']])

print(f"[OK] Файлов: {files_cnt} | Раздач в базе: {len(all_items)} (с активностью: {sum(1 for x in all_items if x['downloads'] > 0)})")

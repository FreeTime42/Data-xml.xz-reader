# -*- coding: utf-8 -*-
# TARGET: 2_test_parse.py
# BUILD: v3.5-modular-short-titles | DATE: 2026-12-04 23:55 | ENCODING: UTF-8 (no BOM)
# CODE: (prs_2testparse_v35_splits_blocks_and_allows_2char_titles_u8) — Modular parser/builder blocks (<5KB), allows 2-char titles, uses with-open
import csv, datetime, json, os, re, sys
from importlib.util import spec_from_file_location, module_from_spec
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
TEXT_DIR, DATA_DIR = os.path.join(BASE, 'local_data', 'textData'), os.path.join(BASE, 'local_data', 'data')
os.makedirs(TEXT_DIR, exist_ok=True); os.makedirs(DATA_DIR, exist_ok=True)
sp = spec_from_file_location("br2", os.path.join(BASE, "2_branches.py"))
br2 = module_from_spec(sp); sp.loader.exec_module(br2)

# === BLOCK: parser ===
RE_SIZE = re.compile(r'^(\d+(?:[.,]\d+)?)\s*(TB|GB|MB|KB)$', re.I)
RE_PIPE = re.compile(r'^(\d+)\s*\|\s*(\d+)$')
RE_DATE = re.compile(r'^(?:\d{4}-\d{2}-\d{2}|\d{1,2}-[А-Яа-яЁёA-Za-z]{3}-\d{2,4})')
RE_AUTHOR = re.compile(r'^[A-Za-zА-Яа-яЁё0-9_.\- ]{2,32}\s*\[\s*\d+\s*\.\..*\]$')
RE_JUNK = re.compile(r'^(?:Страница\s+\d+|Пред\.|След\.|Список\s+форумов|Правила|Помощь|Поиск|Трекер|ЛС|Профиль|Выход|Тема|Торрент|Автор|Ответов|Последнее|Модераторы|Подфорумы|Прилеплены|Темы\s+форума|T|Т|√|»|\*|!|\?|#)$', re.I)

def p_int(s):
    s = (s or '').strip()
    if s in ('-', '—', '–'): return 0
    d = re.sub(r'[\s,\xa0]', '', s)
    return int(d) if d.isdigit() else None

def to_mb(val, u):
    v, u = float(val.replace(',', '.')), u.upper()
    return v * 1048576 if u == 'TB' else (v * 1024 if u == 'GB' else (v if u == 'MB' else v / 1024))

def guess_group(t):
    for m in reversed(re.findall(r'\[([^\]]{2,35})\]', t)):
        x = m.strip()
        if not re.match(r'^(?:P|L|RUS|ENG|MULTI\d*|DL|CD|DVD|GOG|Steam|RePack|Portable|Rip|Mod|VR|Антология|Сборник|Опрос|В разработке|Демоверсия|\d+\s*\.\..*)$', x, re.I): return x
    return ''

def is_author(s):
    return bool(RE_AUTHOR.match(s)) or (len(s) <= 32 and not re.search(r'\(\d{4}\)|\[RUS|\[ENG|\[P\]|\[L\]|\[GOG\]|\[Steam\]|:|/', s, re.I))

def parse_file(fp, fcat):
    with open(fp, 'r', encoding='utf-8', errors='replace') as f:
        lines = [l.strip() for l in f.read().replace('\r\n', '\n').split('\n') if l.strip()]
    items = []
    for i, l in enumerate(lines):
        m_sz = RE_SIZE.match(l)
        if not m_sz or i < 1 or i + 2 >= len(lines): continue
        v1, v2 = p_int(lines[i+1]), p_int(lines[i+2])
        if v1 is None or v2 is None: continue
        v3 = p_int(lines[i+3]) if i + 3 < len(lines) else None
        seeds = v1
        leeches, downloads = (v2, v3) if v3 is not None else (0, v2)
        ft, author, pre_nums = '', '', []
        for back in range(1, 10):
            if i - back < 0: break
            c = lines[i - back]
            if RE_DATE.match(c) or RE_JUNK.match(c) or RE_SIZE.match(c): continue
            if mp := RE_PIPE.match(c): pre_nums.extend([int(mp.group(2)), int(mp.group(1))]); continue
            if (nv := p_int(c)) is not None: pre_nums.append(nv if nv < 500000 else 0); continue
            if not author and is_author(c): author = re.sub(r'\[\s*\d+\s*\.\..*?\]', '', c).strip(); continue
            if len(c) >= 2: ft = c; break
        if not ft: continue
        if v3 is None and pre_nums: leeches = pre_nums[0]
        author = author or guess_group(ft)
        brs, is_pk = br2.extract_branches(ft)
        items.append({'full_title': ft, 'name': brs[0], 'branches': brs, 'is_pack': is_pk, 'folder_cat': fcat, 'author': author[:45], 'size': f"{m_sz.group(1).replace(',', '.')} {m_sz.group(2).upper()}", 'size_mb': round(to_mb(m_sz.group(1), m_sz.group(2)), 2), 'seeds': seeds, 'leeches': leeches, 'downloads': downloads})
    return items
# === END BLOCK: parser ===

# === BLOCK: builder ===
all_items, files_cnt = [], 0
for root, _, fs in os.walk(TEXT_DIR):
    rel = os.path.relpath(root, TEXT_DIR)
    fcat = 'Без раздела' if rel == '.' else ' > '.join(rel.split(os.sep))
    for fn in sorted(fs):
        if fn.endswith('.txt'): files_cnt += 1; all_items.extend(parse_file(os.path.join(root, fn), fcat))

if not all_items and files_cnt > 0:
    print("[ОШИБКА] Распознано 0 раздач — перезапись базы заблокирована!"); sys.exit(1)

ts = datetime.datetime.now().strftime('%d.%m.%Y %H:%M')
with open(os.path.join(DATA_DIR, 'database.json'), 'w', encoding='utf-8') as f:
    json.dump({'updated_at': ts, 'items': all_items}, f, ensure_ascii=False)
with open(os.path.join(DATA_DIR, 'database.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['Название', 'Ветка', 'Автор', 'Раздел', 'Размер', 'Сиды', 'Личи', 'Активность'])
    for x in all_items: w.writerow([x['full_title'], x['name'], x['author'], x['folder_cat'], x['size'], x['seeds'], x['leeches'], x['downloads']])

print(f"[OK] [{ts}] Файлов: {files_cnt} | Раздач в базе: {len(all_items)} (с автором: {sum(1 for x in all_items if x.get('author'))})")
# === END BLOCK: builder ===

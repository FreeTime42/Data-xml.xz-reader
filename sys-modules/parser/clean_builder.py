# BUILD: v1.0-clean-readonly-database-builder | DATE: 2026-12-11 10:18
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_clean_builder_v10_u8) — Pure read-only textData scanner and database.json builder without file deletion, XML enrichment, or CSV export

import datetime, json, os, re
from importlib.util import spec_from_file_location, module_from_spec

RE_SIZE = re.compile(r'^(\d+(?:[.,]\d+)?)\s*(TB|GB|MB|KB)$', re.I)
RE_PIPE = re.compile(r'^([\d\s,\xa0]+)\s*\|\s*([\d\s,\xa0]+)$')
RE_DATE = re.compile(r'^(?:\d{4}-\d{2}-\d{2}|\d{1,2}-[А-Яа-яЁёA-Za-z]{3}-\d{2,4})')
RE_AUTHOR = re.compile(r'^.{1,45}?\s*\[\s*\d+(?:\s*(?:,|\.\.)\s*\d+)+\s*\]$')
RE_JUNK = re.compile(r'^(?:Страница\s+\d+|Пред\.|След\.|Список\s+форумов|Правила|Помощь|Поиск|Трекер|ЛС|Профиль|Выход|Тема|Торрент|Автор|Ответов|Последнее|Модераторы|Подфорумы|Прилеплены|Темы\s+форума|T|Т|√|»|\*|!|\?|#)$', re.I)

def _p_int(s):
    s = (s or '').strip()
    if s in ('-', '—', '–'): return 0
    d = re.sub(r'[\s,\xa0]', '', s)
    return int(d) if d.isdigit() else None

def _to_mb(val, u):
    v, u = float(val.replace(',', '.')), u.upper()
    return v * 1048576 if u == 'TB' else (v * 1024 if u == 'GB' else (v if u == 'MB' else v / 1024))

def _guess_group(t):
    for m in reversed(re.findall(r'\[([^\]]{2,35})\]', t)):
        x = m.strip()
        if not re.match(r'^(?:P|L|RUS|ENG|MULTI\d*|DL|CD|DVD|GOG|Steam|RePack|Portable|Rip|Mod|VR|Антология|Сборник|Опрос|В разработке|Демоверсия|\d+\s*\.\..*)$', x, re.I): return x
    return ''

def _is_author(s):
    if RE_AUTHOR.match(s): return True
    if any(ch in s for ch in '[]»:/') or re.search(r'\(\d{4}\)', s): return False
    return 1 <= len(s) <= 32

def parse_text_file(fp, fcat, extract_fn):
    with open(fp, 'r', encoding='utf-8', errors='replace') as f:
        lines = [l.strip() for l in f.read().replace('\r\n', '\n').split('\n') if l.strip()]
    items = []
    for i, l in enumerate(lines):
        m_sz = RE_SIZE.match(l)
        if not m_sz or i < 1 or i + 2 >= len(lines): continue
        v1, v2 = _p_int(lines[i + 1]), _p_int(lines[i + 2])
        if v1 is None or v2 is None: continue
        seeds, leeches, downloads = None, None, v2
        ft, author = '', ''
        for back in range(1, 10):
            if i - back < 0: break
            c = lines[i - back]
            if RE_DATE.match(c) or RE_JUNK.match(c) or RE_SIZE.match(c): continue
            if mp := RE_PIPE.match(c):
                seeds, leeches = _p_int(mp.group(1)) or 0, _p_int(mp.group(2)) or 0; continue
            if _p_int(c) is not None: continue
            if not author and _is_author(c):
                author = re.sub(r'\s*\[\s*\d+(?:\s*(?:,|\.\.)\s*\d+)+\s*\]$', '', c).strip(); continue
            if len(c) >= 2: ft = c; break
        if not ft: continue
        if seeds is None: seeds, leeches = v1, 0
        author = author or _guess_group(ft)
        brs, is_pk = extract_fn(ft, fcat)
        items.append({'full_title': ft, 'name': brs[0], 'branches': brs, 'is_pack': is_pk, 'folder_cat': fcat, 'author': author[:45], 'size': f"{m_sz.group(1).replace(',', '.')} {m_sz.group(2).upper()}", 'size_mb': round(_to_mb(m_sz.group(1), m_sz.group(2)), 2), 'seeds': seeds, 'leeches': leeches, 'downloads': downloads})
    return items

def build_clean_db(base_dir):
    text_dir = os.path.join(base_dir, 'local_data', 'textData')
    data_dir = os.path.join(base_dir, 'local_data', 'data')
    os.makedirs(text_dir, exist_ok=True); os.makedirs(data_dir, exist_ok=True)
    sp = spec_from_file_location('br2_clean_bld', os.path.join(base_dir, '2_branches.py'))
    br2 = module_from_spec(sp); sp.loader.exec_module(br2)
    best_map, files_cnt, raw_cnt = {}, 0, 0
    for root, _, fs in os.walk(text_dir):
        rel = os.path.relpath(root, text_dir)
        fcat = 'Без раздела' if rel == '.' else ' > '.join(rel.split(os.sep))
        if rel.endswith('_updates'): fcat = ' > '.join(rel.split(os.sep)[:-1])
        is_perm = 0 if 'новинки' in fcat.lower() else 1
        for fn in sorted(fs):
            if not fn.endswith('.txt') or fn.startswith('_tmp'): continue
            fp = os.path.join(root, fn); files_cnt += 1; mt = int(os.path.getmtime(fp))
            for it in parse_text_file(fp, fcat, br2.extract_branches):
                raw_cnt += 1; k = (it['full_title'], it['size'])
                score = (is_perm, mt, it['downloads'], it['seeds'])
                if k not in best_map or score > best_map[k][0]: best_map[k] = (score, it)
    all_items = [v[1] for v in best_map.values()]
    if not all_items and files_cnt > 0:
        return False, "[ОШИБКА] Распознано 0 раздач — перезапись базы заблокирована!"
    ts = datetime.datetime.now().strftime('%d.%m.%Y %H:%M')
    db_fp = os.path.join(data_dir, 'database.json')
    with open(db_fp + '.tmp', 'w', encoding='utf-8') as f:
        json.dump({'updated_at': ts, 'items': all_items}, f, ensure_ascii=False)
    os.replace(db_fp + '.tmp', db_fp)
    return True, f"[OK] [{ts}] Чистая сборка: файлов {files_cnt}, строк {raw_cnt}, уникальных раздач {len(all_items)}"

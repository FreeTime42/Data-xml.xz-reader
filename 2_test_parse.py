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
# BUILD: v3.6-pass-folder-cat-to-extract-branches | DATE: 2026-12-09 16:05
# ENCODING: UTF-8 (no BOM)
# CODE: (prs_2testparse_v36_passes_folder_cat_to_extract_branches_u8) — Passes source category fcat to br2.extract_branches(ft, fcat) inside BLOCK: parser of 2_test_parse.py

RE_SIZE = re.compile(r'^(\d+(?:[.,]\d+)?)\s*(TB|GB|MB|KB)$', re.I)
RE_PIPE = re.compile(r'^([\d\s,\xa0]+)\s*\|\s*([\d\s,\xa0]+)$')
RE_DATE = re.compile(r'^(?:\d{4}-\d{2}-\d{2}|\d{1,2}-[А-Яа-яЁёA-Za-z]{3}-\d{2,4})')
RE_AUTHOR = re.compile(r'^.{1,45}?\s*\[\s*\d+(?:\s*(?:,|\.\.)\s*\d+)+\s*\]$')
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
    if RE_AUTHOR.match(s): return True
    if any(ch in s for ch in '[]»:/') or re.search(r'\(\d{4}\)', s): return False
    return 1 <= len(s) <= 32

def parse_file(fp, fcat):
    with open(fp, 'r', encoding='utf-8', errors='replace') as f:
        lines = [l.strip() for l in f.read().replace('\r\n', '\n').split('\n') if l.strip()]
    items = []
    for i, l in enumerate(lines):
        m_sz = RE_SIZE.match(l)
        if not m_sz or i < 1 or i + 2 >= len(lines): continue
        v1, v2 = p_int(lines[i+1]), p_int(lines[i+2])
        if v1 is None or v2 is None: continue
        seeds, leeches, downloads = None, None, v2
        ft, author = '', ''
        for back in range(1, 10):
            if i - back < 0: break
            c = lines[i - back]
            if RE_DATE.match(c) or RE_JUNK.match(c) or RE_SIZE.match(c): continue
            if mp := RE_PIPE.match(c):
                seeds, leeches = p_int(mp.group(1)) or 0, p_int(mp.group(2)) or 0; continue
            if p_int(c) is not None: continue
            if not author and is_author(c):
                author = re.sub(r'\s*\[\s*\d+(?:\s*(?:,|\.\.)\s*\d+)+\s*\]$', '', c).strip(); continue
            if len(c) >= 2: ft = c; break
        if not ft: continue
        if seeds is None: seeds, leeches = v1, 0
        author = author or guess_group(ft)
        brs, is_pk = br2.extract_branches(ft, fcat)
        items.append({'full_title': ft, 'name': brs[0], 'branches': brs, 'is_pack': is_pk, 'folder_cat': fcat, 'author': author[:45], 'size': f"{m_sz.group(1).replace(',', '.')} {m_sz.group(2).upper()}", 'size_mb': round(to_mb(m_sz.group(1), m_sz.group(2)), 2), 'seeds': seeds, 'leeches': leeches, 'downloads': downloads})
    return items
# === END BLOCK: parser ===

# === BLOCK: builder ===
# BUILD: v4.4-safe-steam-matryoshka-addon-recovery | DATE: 2026-12-09 21:05
# ENCODING: UTF-8 (no BOM)
# CODE: (prs_2testparse_v44_safe_steam_matryoshka_addon_recovery_u8) — Adds multi-word (>=2 words, >=10 chars) Steam title substring recovery in BLOCK: builder for unlinked addons without false single-word matches

import glob, hashlib, html, lzma

def _nk_info(s):
    return re.sub(r'[^a-zа-яё0-9]+', '', html.unescape(s or '').lower())

def _cap_rank(s):
    up = len(re.findall(r'[A-ZА-ЯЁ]', s))
    lo = len(re.findall(r'[a-zа-яё]', s))
    return -50 if (up > 3 and lo == 0) else (up * 2 + (4 if '.' in s else 0))

def _get_steam_canon_map():
    xz_fp = os.path.join(DATA_DIR, 'steam_clean.txt.xz')
    raw_fp = os.path.join(BASE, 'local_data', 'steam_applist.json')
    try:
        sp_c = spec_from_file_location("stm_cln", os.path.join(BASE, "3_steam_clean.py"))
        mc = module_from_spec(sp_c); sp_c.loader.exec_module(mc)
        if not os.path.exists(xz_fp) and os.path.exists(raw_fp):
            mc.clean_steam_applist(raw_fp, xz_fp, remove_raw=True)
        if not os.path.exists(xz_fp) and sys.stdin and sys.stdin.isatty():
            print("\033[93m[?] Справочник игр Steam не обнаружен. Скачать и сжать сейчас (~1.4 МБ)?\033[0m")
            ans = input("    [1] Да, скачать и сжать сейчас  |  [2] Нет, продолжить без него (Enter): ").strip()
            if ans == '1':
                sp_f = spec_from_file_location("stm_fch", os.path.join(BASE, "3_steam_fetch.py"))
                mf = module_from_spec(sp_f); sp_f.loader.exec_module(mf)
                if mf.fetch_steam_applist(raw_fp):
                    mc.clean_steam_applist(raw_fp, xz_fp, remove_raw=True)
        if not os.path.exists(xz_fp):
            return {}, "отсутствует (работа без словаря)"
        idx = mc.load_steam_index(xz_fp)
        return idx, f"ОК ({len(idx):,} игр)" if idx else "файл пуст или повреждён"
    except Exception as e:
        return {}, f"ошибка чтения ({e})"

def _unify_branch_names(items, stm_idx=None):
    stats = {}
    for it in items:
        is_m = 0 if 'прочее для windows-игр' in (it.get('folder_cat') or '').lower() else 1
        for b in (it.get('branches') or []):
            sk = _nk_info(b)
            if len(sk) < 3: continue
            v = stats.setdefault(sk, {}).setdefault(b, [0, 0])
            v[0] += is_m; v[1] += 1
    canon = {}
    for sk, variants in stats.items():
        stm_nm = stm_idx[sk][1] if (stm_idx and sk in stm_idx) else ''
        if stm_nm:
            for v_name in variants:
                if v_name != stm_nm: canon[v_name] = stm_nm
        elif len(variants) > 1:
            best = max(variants.items(), key=lambda kv: (kv[1][0], kv[1][1], _cap_rank(kv[0])))[0]
            for v_name in variants:
                if v_name != best: canon[v_name] = best
    if not canon: return 0
    merged = 0
    for it in items:
        brs = it.get('branches') or []
        nb = list(dict.fromkeys(canon.get(b, b) for b in brs))
        if nb != brs:
            it['branches'] = nb; it['name'] = nb[0]; merged += 1
    return merged

def _match_steam_matryoshka(items, stm_idx):
    if not stm_idx: return 0
    main_g, cores = {}, {}
    for it in items:
        if 'прочее для windows-игр' not in (it.get('folder_cat') or '').lower():
            for b in (it.get('branches') or []):
                k = _nk_info(b)
                if len(k) >= 3: main_g.setdefault(k, b)
                if k in stm_idx and len(b) >= 10 and len(b.split()) >= 2:
                    cores.setdefault(b, re.compile(r'(?<![a-zа-яё0-9])' + re.escape(b) + r'(?![a-zа-яё0-9])', re.I))
    if not cores: return 0
    pats = sorted(cores.items(), key=lambda x: -len(x[0]))
    fixed = 0
    for it in items:
        if 'прочее для windows-игр' in (it.get('folder_cat') or '').lower():
            if not any(_nk_info(b) in main_g for b in (it.get('branches') or [])):
                ft = it.get('full_title') or ''
                for real_b, rx in pats:
                    if rx.search(ft):
                        it['branches'] = [real_b]; it['name'] = real_b; fixed += 1; break
    return fixed

def _enrich_basket_from_info(items):
    main_g, unlinked = {}, {}
    for it in items:
        if 'прочее для windows-игр' not in (it.get('folder_cat') or '').lower():
            for b in (it.get('branches') or []):
                if len(k := _nk_info(b)) >= 3: main_g.setdefault(k, b)
    for it in items:
        if 'прочее для windows-игр' in (it.get('folder_cat') or '').lower() and not any(_nk_info(b) in main_g for b in (it.get('branches') or [])):
            if len(k := _nk_info(it.get('full_title', ''))) >= 6: unlinked.setdefault(k, []).append(it)
    if not unlinked or not main_g: return 0
    xzs = [p for p in glob.glob(os.path.join(glob.escape(os.path.join(BASE, 'local_data')), '**', '*.xml.xz'), recursive=True) if any(w in os.path.basename(p).lower() for w in ('prochee', 'mody', 'igry')) and '20261128' not in os.path.basename(p)]
    rx_t, rx_c = re.compile(r'<title>(.*?)</title>', re.S | re.I), re.compile(r'<content>(.*?)</content>', re.S | re.I)
    rx_g = re.compile(r'(?:\[b\])?\s*(?:Название\s+игры|Требуемая\s+игра|Установленная\s+игра|Оригинальная\s+игра)\s*(?:\[/b\])?\s*[:\-–—]\s*([^\r\n\[]+)', re.I)
    fixed = 0
    for xp in xzs:
        try:
            with lzma.open(xp, 'rt', encoding='utf-8', errors='replace') as f:
                buf = ''
                for ch in iter(lambda: f.read(1048576), ''):
                    buf += ch; pts = buf.split('</torrent>'); buf = pts.pop()
                    for pt in pts:
                        if not (mt := rx_t.search(pt)) or (k := _nk_info(mt.group(1))) not in unlinked: continue
                        if not (mc := rx_c.search(pt)) or not (mg := rx_g.search(html.unescape(mc.group(1)))): continue
                        raw_g = re.sub(r'\s+(?:v?\d+\.\d+.*|\(.*|\[.*)$', '', mg.group(1)).strip(' .:-–—"\'«»')
                        cands = [raw_g] + br2.extract_branches(raw_g, 'Моды, дополнения, утилиты, патчи')[0]
                        if hit := next((main_g[_nk_info(c)] for c in cands if _nk_info(c) in main_g), ''):
                            for it in unlinked.pop(k): it['branches'] = [hit]; it['name'] = hit; fixed += 1
        except Exception as e: print(f"[DEBUG] info_enrich {os.path.basename(xp)}: {e}")
    return fixed

old_exact, old_names = {}, set()
if os.path.exists(jp_old := os.path.join(DATA_DIR, 'database.json')):
    try:
        for x in json.load(open(jp_old, encoding='utf-8')).get('items', []):
            old_exact[(x.get('full_title', ''), x.get('size', ''))] = x.get('folder_cat', '')
            if x.get('name'): old_names.add(x['name'].lower().strip())
    except Exception: pass

cleaned_cnt, renamed_cnt = 0, 0
for root, _, fs in os.walk(TEXT_DIR):
    for fn in sorted(fs):
        if m := re.match(r'^page_(\d+)\.txt$', fn, re.I):
            src, dst = os.path.join(root, fn), os.path.join(root, f"{int(m.group(1)):04d}.txt")
            if os.path.exists(dst):
                os.replace(src, dst) if os.path.getmtime(src) > os.path.getmtime(dst) else os.remove(src)
                cleaned_cnt += 1
            else: os.rename(src, dst); renamed_cnt += 1
    seen_hashes = {}
    for fn in sorted(os.listdir(root)):
        fp = os.path.join(root, fn)
        if not fn.endswith('.txt') or not os.path.isfile(fp) or fn.startswith('_tmp'): continue
        with open(fp, 'rb') as f: h = hashlib.md5(f.read()).hexdigest()
        if h in seen_hashes: os.remove(fp); cleaned_cnt += 1
        else: seen_hashes[h] = fp

best_map, files_cnt, raw_cnt = {}, 0, 0
for root, _, fs in os.walk(TEXT_DIR):
    rel = os.path.relpath(root, TEXT_DIR)
    fcat = 'Без раздела' if rel == '.' else ' > '.join(rel.split(os.sep))
    if rel.endswith('_updates'): fcat = ' > '.join(rel.split(os.sep)[:-1])
    is_perm = 0 if 'новинки' in fcat.lower() else 1
    for fn in sorted(fs):
        if fn.endswith('.txt') and not fn.startswith('_tmp'):
            files_cnt += 1; fp = os.path.join(root, fn); mt = int(os.path.getmtime(fp))
            for it in parse_file(fp, fcat):
                raw_cnt += 1; k = (it['full_title'], it['size'])
                score = (is_perm, mt, it['downloads'], it['seeds'])
                if k not in best_map or score > best_map[k][0]: best_map[k] = (score, it)

all_items = [v[1] for v in best_map.values()]
if not all_items and files_cnt > 0:
    print("[ОШИБКА] Распознано 0 раздач — перезапись базы заблокирована!"); sys.exit(1)

stm_idx, stm_rep = _get_steam_canon_map()
info_fixed = _enrich_basket_from_info(all_items) + _match_steam_matryoshka(all_items, stm_idx)
unif_cnt = _unify_branch_names(all_items, stm_idx=stm_idx)
ts = datetime.datetime.now().strftime('%d.%m.%Y %H:%M')
with open(os.path.join(DATA_DIR, 'database.json'), 'w', encoding='utf-8') as f:
    json.dump({'updated_at': ts, 'items': all_items}, f, ensure_ascii=False)
with open(os.path.join(DATA_DIR, 'database.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter=';')
    w.writerow(['Название', 'Ветка', 'Автор', 'Раздел', 'Размер', 'Сиды', 'Личи', 'Активность'])
    for x in all_items: w.writerow([x['full_title'], x['name'], x['author'], x['folder_cat'], x['size'], x['seeds'], x['leeches'], x['downloads']])

print(f"[OK] [{ts}] Файлов: {files_cnt} (дублей: {cleaned_cnt}, переим.: {renamed_cnt}) | Справочник Steam: {stm_rep}")
print(f"     В базе: {len(all_items)} | Из Info/Steam: +{info_fixed} | Выровнено имён: +{unif_cnt} | Дублей: {raw_cnt - len(all_items)}")
# === END BLOCK: builder ===

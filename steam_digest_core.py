# BUILD: v1.6-split-50kb-strictly-by-whole-branches | DATE: 2026-12-10 16:04
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_digest_core_v16_splits_50kb_strictly_by_whole_branches_u8) — Splits digest volumes at ~50 KB strictly between whole branch blocks so no branch is ever truncated or split mid-entry

import glob, json, lzma, os, re, unicodedata
from collections import defaultdict

MAX_PART_BYTES = 50000
ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}
ED_RX = re.compile(r'(?:[:\-–—.]\s*)?\b(4k/hd|hd edition|hd|remastered|definitive edition|goty|complete edition|enhanced edition|ultimate edition|gold edition|deluxe edition|special edition|collectors? edition|ultimate|complete|definitive|deluxe|special|pack|expansion|gold|enhanced|plus|edition|for\s+pc|full|dlc|mod)\b\s*$', re.I)

def _fold(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', str(s or '')) if not unicodedata.combining(c))

def strip_ed(s):
    t = re.sub(r'[®™©]+', '', _fold(s))
    t = re.sub(r'(?<=[A-Za-zА-Яа-яЁё0-9])TM(?=\s|$|:)', '', t)
    t = re.sub(r'\s*\((?:антология|\d{4}|[^)]{8,40})\)\s*$', '', t, flags=re.I)
    for _ in range(3):
        nt = ED_RX.sub('', t).strip(' :-–—.')
        if len(nt) >= 3 and nt != t: t = nt
        else: break
    return t

def norm_q(s):
    s = re.sub(r'\bsim\b', 'simulator', strip_ed(s), flags=re.I)
    s = re.sub(r"([a-z])['’`´]([a-z])", r'\1\2', s.lower())
    s = re.sub(r'\bthe\s*$', '', s).strip()
    return ' '.join(ROM_MAP.get(t, t) for t in re.sub(r'[^a-zа-яё0-9]+', ' ', s).split() if t != 'and')

def norm_key(s):
    s = re.sub(r'\b(ii|iii|iv|v|vi|vii|viii|ix|x)\b', lambda m: ROM_MAP[m.group(1)], _fold(s).lower())
    return re.sub(r'[^a-zа-яё0-9]+', '', s)

def short_cat(raw):
    s = str(raw or '').strip()
    s = re.sub(r'^Игры\s*>\s*Игры для Windows\s*>\s*', '', s, flags=re.I)
    return re.sub(r'^Игры\s*>\s*', '', s, flags=re.I)

def load_xz_keys(xz_path):
    keys = set()
    if os.path.exists(xz_path):
        with lzma.open(xz_path, 'rt', encoding='utf-8') as f:
            for line in f:
                if ' | ' not in line: continue
                nm = line.rstrip('\r\n').split(' | ', 1)[1]
                k = norm_key(nm)
                if k: keys.add(k)
                if ':' in nm:
                    bk = norm_key(nm.split(':', 1)[0])
                    if len(bk) >= 5: keys.add(bk)
    return keys

def save_volumes(out_dir, prefix, title, blocks):
    for old in glob.glob(os.path.join(out_dir, f"*{prefix}*.md")):
        try: os.remove(old)
        except OSError: pass
    parts, cur, cur_sz = [], [], 0
    for blk in blocks:
        bsz = len(blk.encode('utf-8')) + 2
        if cur and cur_sz + bsz > MAX_PART_BYTES:
            parts.append("\n\n".join(cur))
            cur, cur_sz = [blk], bsz
        else:
            cur.append(blk)
            cur_sz += bsz
    if cur:
        parts.append("\n\n".join(cur))
    tot = len(parts)
    saved = []
    for idx, body in enumerate(parts, 1):
        fn = f"{prefix}-part-{idx}-of-{tot}.md"
        fp = os.path.join(out_dir, fn)
        full = f"[{title} | Часть {idx}/{tot}]\n\n{body}\n\n[END OF PART {idx}/{tot}]\n"
        with open(fp + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(full)
        os.replace(fp + '.tmp', fp)
        saved.append(fn)
    return saved

def collect_branches(base, color='1'):
    sc_p = os.path.join(base, 'local_data', 'steam_cache.json')
    db_p = os.path.join(base, 'local_data', 'data', 'database.json')
    xz_p = os.path.join(base, 'local_data', 'data', 'steam_clean.txt.xz')
    if not os.path.exists(db_p):
        print("[ERR] Не найден database.json")
        return None
    lkeys = load_xz_keys(xz_p)
    sc = json.load(open(sc_p, 'r', encoding='utf-8')) if os.path.exists(sc_p) else {}
    raw_db = json.load(open(db_p, 'r', encoding='utf-8'))
    items = raw_db.get('items', raw_db) if isinstance(raw_db, dict) else raw_db

    rv_map, s_items = {}, {}
    ok_tot, bad_tot = 0, 0
    for k, v in sc.items():
        if not isinstance(v, dict): continue
        val = v.get('val') if 'val' in v else v
        if not isinstance(val, dict): continue
        if k.startswith('rv:'):
            is_ok = bool(val.get('ok'))
            if is_ok: ok_tot += 1
            else: bad_tot += 1
            rv_map[k[3:]] = val
        elif k.startswith('s:') and val.get('ok'):
            qp = k.split(':', 3)[-1]
            try:
                arr = [x.get('name', '') for x in (json.loads(val.get('raw') or '{}').get('items') or [])[:3]]
                if arr: s_items[norm_q(qp)] = arr
            except Exception: pass

    br_rels, br_disp = defaultdict(list), {}
    for it in items:
        fc_full = str(it.get('folder_cat') or '').strip()
        if not fc_full.lower().startswith('игры >'): continue
        orig_full = str(it.get('full_title') or it.get('raw_title') or it.get('orig_title') or it.get('title') or it.get('name') or '').strip()
        clean_nm = str(it.get('title') or it.get('name') or orig_full).strip()
        meta_s = f"tid:{it.get('topic_id') or it.get('id') or '-'} | авт:{it.get('author') or '-'} | {it.get('size_mb') or 0}MB | dl:{it.get('downloads') or 0}"
        for b in (it.get('branches') or [clean_nm]):
            bs = str(b or '').strip()
            if not bs: continue
            nk = norm_q(bs)
            if not nk: continue
            val = rv_map.get(nk)
            if color == '1' and (not val or val.get('ok')): continue
            if color == '2' and (not val or not val.get('ok')): continue
            br_disp.setdefault(nk, bs)
            br_rels[nk].append((int(it.get('seeds') or 0), clean_nm, orig_full, short_cat(fc_full), fc_full, meta_s))

    groups, gray_tot = defaultdict(list), 0
    for nk, disp in br_disp.items():
        val = rv_map.get(nk)
        rels = sorted(br_rels[nk], key=lambda x: -x[0])
        sd_sum = sum(x[0] for x in rels)
        stm_ret = s_items.get(nk, [])
        fcats = " | ".join(x[3].lower() for x in rels)
        if val is None:
            gray_tot += 1
            rv_info = "Steam Store: не проверялось (серая ветка)"
            grp = "6. Серые: ещё не проверялись в Steam"
        elif val.get('ok'):
            tgs = ", ".join((val.get('tags') or [])[:5]) or "без тегов"
            rv_info = f"Steam: {val.get('desc') or 'OK'} ({val.get('total', 0)}) | Теги: {tgs}"
            grp = "0. Зелёные / синие ветки (найдены в Steam)"
        else:
            rv_info = f"Steam Store: {', '.join(stm_ret)}" if stm_ret else "Steam Store: нет ответа"
            if norm_key(strip_ed(disp)) in lkeys: grp = "1. Красные: есть в локальном индексе steam_clean.txt.xz"
            elif stm_ret: grp = "2. Красные: отклонено фильтром совпадений"
            elif any(w in fcats for w in ('для некондиционных раздач', 'новинки')): grp = "3. Красные: некондиция / невышедшие / консольные"
            elif re.search(r'[а-яё]{3,}', disp, re.I): grp = "4. Красные: кириллические / локализованные"
            else: grp = "5. Красные: вне-Steam / ретро / снятые с продажи"
        groups[grp].append((sd_sum, disp, rels, rv_info))

    return {'ok_tot': ok_tot, 'bad_tot': bad_tot, 'gray_tot': gray_tot, 'matched': len(br_disp), 'groups': groups}

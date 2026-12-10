# BUILD: v1.0-standalone-red-digest-exporter | DATE: 2026-12-10 10:12
# ENCODING: UTF-8 (no BOM)
# CODE: (red_digest_exporter_v10_standalone_v1_v2_exporter_u8) — Self-contained module that classifies red Steam cache branches and exports <=45KB v1 (branches) and v2 (branches + inner releases) digests into 000_Start_log/

import glob, json, lzma, os, re, unicodedata
from collections import defaultdict
from datetime import datetime

MAX_PART_BYTES = 44000
ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}
ED_RX = re.compile(r'(?:[:\-–—.]\s*)?\b(4k/hd|hd edition|hd|remastered|definitive edition|goty|complete edition|enhanced edition|ultimate edition|gold edition|deluxe edition|special edition|collectors? edition|ultimate|complete|definitive|deluxe|special|pack|expansion|gold|enhanced|plus|edition|for\s+pc|full|dlc|mod)\b\s*$', re.I)

def _fold_ascii(s):
    nfkd = unicodedata.normalize('NFKD', str(s or ''))
    return ''.join(c for c in nfkd if not unicodedata.combining(c))

def _strip_ed(s):
    t = re.sub(r'[®™©]+', '', _fold_ascii(s))
    t = re.sub(r'(?<=[A-Za-zА-Яа-яЁё0-9])TM(?=\s|$|:)', '', t)
    t = re.sub(r'\s*\((?:антология|\d{4}|[^)]{8,40})\)\s*$', '', t, flags=re.I)
    for _ in range(3):
        nt = ED_RX.sub('', t).strip(' :-–—.')
        if len(nt) >= 3 and nt != t: t = nt
        else: break
    return t

def _norm_q(s):
    s = re.sub(r'\bsim\b', 'simulator', _strip_ed(s), flags=re.I)
    s = re.sub(r"([a-z])['’`´]([a-z])", r'\1\2', s.lower())
    s = re.sub(r'\bthe\s*$', '', s).strip()
    return ' '.join(ROM_MAP.get(t, t) for t in re.sub(r'[^a-zа-яё0-9]+', ' ', s).split() if t != 'and')

def _norm_key(s):
    s = re.sub(r'\b(ii|iii|iv|v|vi|vii|viii|ix|x)\b', lambda m: ROM_MAP[m.group(1)], _fold_ascii(s).lower())
    return re.sub(r'[^a-zа-яё0-9]+', '', s)

def _load_xz_keys(xz_path):
    keys = set()
    if os.path.exists(xz_path):
        with lzma.open(xz_path, 'rt', encoding='utf-8') as f:
            for line in f:
                if ' | ' not in line: continue
                nm = line.rstrip('\r\n').split(' | ', 1)[1]
                k = _norm_key(nm)
                if k: keys.add(k)
                if ':' in nm:
                    bk = _norm_key(nm.split(':', 1)[0])
                    if len(bk) >= 5: keys.add(bk)
    return keys

def _save_volumes(out_dir, prefix, title, blocks):
    for old in glob.glob(os.path.join(out_dir, f"*{prefix}*.md")):
        try: os.remove(old)
        except OSError: pass
    parts, cur, cur_sz = [], [], 0
    for blk in blocks:
        bsz = len(blk.encode('utf-8')) + 2
        if cur and cur_sz + bsz > MAX_PART_BYTES:
            parts.append("\n\n".join(cur)); cur, cur_sz = [blk], bsz
        else:
            cur.append(blk); cur_sz += bsz
    if cur: parts.append("\n\n".join(cur))
    tot = len(parts)
    saved = []
    for idx, body in enumerate(parts, 1):
        fn = f"{prefix}-part-{idx}-of-{tot}.md"
        fp = os.path.join(out_dir, fn)
        full = f"# {title} | Часть {idx}/{tot}\n\n{body}\n\n[END OF PART {idx}/{tot}]\n"
        with open(fp + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(full)
        os.replace(fp + '.tmp', fp)
        saved.append(fn)
    return saved

def export_red_digest(mode='2', base_dir=None):
    base = base_dir or os.path.dirname(os.path.abspath(__file__))
    sc_p = os.path.join(base, 'local_data', 'steam_cache.json')
    db_p = os.path.join(base, 'local_data', 'data', 'database.json')
    xz_p = os.path.join(base, 'local_data', 'data', 'steam_clean.txt.xz')
    out_dir = os.path.join(base, '000_Start_log')
    os.makedirs(out_dir, exist_ok=True)
    if not os.path.exists(sc_p) or not os.path.exists(db_p):
        print("[ERR] Не найдены steam_cache.json или database.json")
        return []

    lkeys = _load_xz_keys(xz_p)
    sc = json.load(open(sc_p, 'r', encoding='utf-8'))
    raw_db = json.load(open(db_p, 'r', encoding='utf-8'))
    items = raw_db.get('items', raw_db) if isinstance(raw_db, dict) else raw_db

    rv_ok, rv_bad, s_items = 0, {}, {}
    for k, v in sc.items():
        if not isinstance(v, dict): continue
        val = v.get('val') if 'val' in v else v
        if not isinstance(val, dict): continue
        if k.startswith('rv:'):
            if val.get('ok'): rv_ok += 1
            else: rv_bad[k[3:]] = val
        elif k.startswith('s:') and val.get('ok'):
            qp = k.split(':', 3)[-1]
            try:
                arr = [x.get('name', '') for x in (json.loads(val.get('raw') or '{}').get('items') or [])[:3]]
                if arr: s_items[_norm_q(qp)] = arr
            except Exception: pass

    br_rels, br_disp = defaultdict(list), {}
    for it in items:
        r_name = str(it.get('name') or it.get('title') or '').strip()
        for b in (it.get('branches') or [r_name]):
            bs = str(b or '').strip()
            if not bs: continue
            nk = _norm_q(bs)
            if nk in rv_bad:
                br_disp.setdefault(nk, bs)
                br_rels[nk].append((int(it.get('seeds') or 0), r_name, str(it.get('folder_cat') or '').strip()))

    groups = defaultdict(list)
    for nk, disp in br_disp.items():
        rels = sorted(br_rels[nk], key=lambda x: -x[0])
        sd_sum = sum(x[0] for x in rels)
        stm_ret = s_items.get(nk, [])
        fcats = " | ".join(x[2].lower() for x in rels)
        if _norm_key(_strip_ed(disp)) in lkeys: grp = "1. Есть в локальном индексе steam_clean.txt.xz"
        elif stm_ret: grp = "2. Отклонено фильтром совпадений (есть ответ Steam Store)"
        elif any(w in fcats for w in ('для некондиционных раздач', 'новинки')): grp = "3. Некондиция / невышедшие релизы / консольные порты"
        elif re.search(r'[а-яё]{3,}', disp, re.I): grp = "4. Кириллические / локализованные названия"
        else: grp = "5. Вне-Steam / ретро / снятые с продажи / прочие"
        groups[grp].append((sd_sum, disp, rels, stm_ret))

    iso_d = datetime.now().strftime('%Y-%m-%d')
    head = [
        f"## Сводка по красным веткам ({datetime.now().strftime('%Y-%m-%d %H:%M')})\n"
        f"- Синих в кэше (`ok=True`): **{rv_ok}** | Красных (`ok=False`): **{len(rv_bad)}** (в БД: **{len(br_disp)}**)\n"
        + "\n".join(f"- **{g}**: `{len(arr)}` веток" for g, arr in sorted(groups.items()))
    ]
    res_files = []
    if mode in ('1', '3'):
        b1 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b1.append(f"## {g} ({len(arr)} веток)\n" + "\n".join(f"{i}. `{d}` (сидов: {sd}, тем: {len(r)})" for i, (sd, d, r, _) in enumerate(arr, 1)))
        res_files += _save_volumes(out_dir, f"{iso_d}_audit_red_v1_digest", "Выжимка красных веток v1 (только ветки)", b1)
    if mode in ('2', '3'):
        b2 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b2.append(f"## {g} ({len(arr)} веток)")
            for i, (sd, d, r, stm) in enumerate(arr, 1):
                ls = [f"### {i}. `{d}` (сидов: {sd}, тем: {len(r)})"]
                if stm: ls.append(f"- *Steam Store:* `{', '.join(stm)}`")
                for sd1, rn, fc in r[:4]: ls.append(f"- `{rn}` | *{fc}* | sd:{sd1}")
                if len(r) > 4: ls.append(f"- *...и ещё {len(r)-4} тем*")
                b2.append("\n".join(ls))
        res_files += _save_volumes(out_dir, f"{iso_d}_audit_red_v2_digest", "Выжимка красных веток v2 (ветки + темы)", b2)
    for fn in res_files: print(f"[SAVED] 000_Start_log/{fn}")
    return res_files

def run_interactive(base_dir=None):
    print("\n--- ВЫЖИМКА КРАСНЫХ ВЕТОК STEAM -> 000_Start_log/ ---")
    print("  [1] v1 — Только ветки (сгруппировано по причинам)")
    print("  [2] v2 — Ветки + темы внутри (полный разбор)")
    print("  [3] Оба варианта (v1 + v2)")
    ch = input("Выберите вариант [1/2/3, Enter=2]: ").strip() or '2'
    if ch not in ('1', '2', '3'): ch = '2'
    export_red_digest(ch, base_dir=base_dir)

if __name__ == '__main__':
    run_interactive()

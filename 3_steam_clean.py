# BUILD: v1.1-roman-numerals-and-base-keys-index | DATE: 2026-12-10 09:20
# ENCODING: UTF-8 (no BOM)
# CODE: (stm_3steamclean_v11_adds_roman_numerals_and_base_keys_u8) — Normalizes Roman numerals I..X to digits in norm_steam_key and indexes both full and pre-colon base titles in load_steam_index

import json, lzma, os, re, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
LOCAL_DIR = os.path.join(BASE, 'local_data')
DATA_DIR = os.path.join(LOCAL_DIR, 'data')
SRC_FP = os.path.join(LOCAL_DIR, 'steam_applist.json')
OUT_XZ_FP = os.path.join(DATA_DIR, 'steam_clean.txt.xz')

ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}

BAD_APP_RX = re.compile(
    r'\b(?:dedicated\s+server|soundtrack|ost\b|artbook|art\s+book|demo\b|playtest|'
    r'sdk\b|tool\b|trailer|teaser|dlc\b|season\s+pass|supporter\s+pack|upgrade\s+pack|'
    r'starter\s+pack|founder\'?s\s+pack|bonus\s+content|wallpapers?|coloring\s+book|'
    r'digital\s+book|comic|original\s+score|voice\s+pack|skin\s+pack|costume\s+pack|'
    r'weapon\s+pack|map\s+pack|music\s+pack|expansion\s+pass|beta\s+test|server)\b',
    re.I,
)

def norm_steam_key(name):
    s = re.sub(r'[®™©’`´]+', '', (name or '').lower())
    s = re.sub(r'\b(ii|iii|iv|v|vi|vii|viii|ix|x)\b', lambda m: ROM_MAP[m.group(1)], s)
    return re.sub(r'[^a-zа-яё0-9]+', '', s)

def clean_steam_applist(src_path=SRC_FP, out_xz_path=OUT_XZ_FP, remove_raw=False):
    if not os.path.exists(src_path):
        print(f"[ERR] Исходный файл не найден: {src_path}")
        return 0
    os.makedirs(os.path.dirname(out_xz_path), exist_ok=True)
    with open(src_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    apps = data if isinstance(data, list) else (data.get('applist', {}).get('apps') or [])
    seen, rows = set(), []
    for item in apps:
        aid = int(item.get('appid') or 0)
        nm = ' '.join(str(item.get('name') or '').split()).strip()
        if aid <= 0 or len(nm) < 2 or len(nm) > 90 or BAD_APP_RX.search(nm):
            continue
        if re.search(r'[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]', nm) and not re.search(r'[A-Za-zА-Яа-яЁё]{2,}', nm):
            continue
        k = norm_steam_key(nm)
        if len(k) < 2 or k in seen:
            continue
        seen.add(k)
        rows.append((aid, nm))
    rows.sort(key=lambda x: x[0])
    text = '\n'.join(f"{aid} | {nm}" for aid, nm in rows) + '\n'
    tmp_fp = out_xz_path + '.tmp'
    with lzma.open(tmp_fp, 'wt', encoding='utf-8', preset=6) as f:
        f.write(text)
    os.replace(tmp_fp, out_xz_path)
    if remove_raw:
        try:
            os.remove(src_path)
        except OSError as e:
            print(f"[DEBUG] remove_raw: {e}")
    mb = os.path.getsize(out_xz_path) / 1048576
    print(f"[OK] Очищено игр: {len(rows):,} из {len(apps):,} -> {os.path.relpath(out_xz_path, BASE)} ({mb:.2f} МБ)")
    return len(rows)

def load_steam_index(xz_path=OUT_XZ_FP):
    idx = {}
    if os.path.exists(xz_path):
        with lzma.open(xz_path, 'rt', encoding='utf-8') as f:
            for line in f:
                if ' | ' not in line:
                    continue
                aid_s, nm = line.rstrip('\r\n').split(' | ', 1)
                aid = int(aid_s)
                k = norm_steam_key(nm)
                if k and k not in idx:
                    idx[k] = (aid, nm)
                if ':' in nm:
                    base_nm = nm.split(':', 1)[0].strip()
                    bk = norm_steam_key(base_nm)
                    if len(bk) >= 5 and bk not in idx:
                        idx[bk] = (aid, nm)
    return idx

if __name__ == '__main__':
    clean_steam_applist()

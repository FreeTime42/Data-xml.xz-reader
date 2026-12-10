# BUILD: v1.4-read-steam-applist-json-and-pack-xz | DATE: 2026-12-10 21:00
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_clean_3_v14_reads_steam_applist_json_and_packs_xz_u8) — Updates 3_steam_clean.py to read local_data/steam_applist.json (205k apps) and pack into local_data/data/steam_clean.txt.xz

import json, lzma, os, re, unicodedata
from importlib.util import spec_from_file_location, module_from_spec

ROM_MAP = {'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10'}

def norm_steam_key(s):
    s = ''.join(c for c in unicodedata.normalize('NFKD', str(s or '')) if not unicodedata.combining(c)).lower()
    s = re.sub(r'[®™©]+', '', s)
    s = re.sub(r'\b(ii|iii|iv|v|vi|vii|viii|ix|x)\b', lambda m: ROM_MAP[m.group(1)], s)
    s = re.sub(r'\b(?:[a-z]\.){2,}[a-z]\.?', lambda m: m.group(0).replace('.', ''), s)
    return re.sub(r'[^a-zа-яё0-9]+', '', s)

def clean_and_pack(raw_json_path, out_xz_path):
    base = os.path.dirname(os.path.abspath(__file__))
    candidates = [raw_json_path, os.path.join(base, 'local_data', 'steam_applist.json'), os.path.join(base, 'local_data', 'data', 'steam_raw.json')]
    src_path = next((p for p in candidates if p and os.path.exists(p)), '')
    if not src_path:
        print(f"[ERR] Файл не найден: {raw_json_path}")
        return 0
    print(f"[2/2] Очистка списка ({os.path.basename(src_path)}) и упаковка в .xz...", flush=True)
    with open(src_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    apps = []
    if isinstance(data, dict):
        apps = (data.get('response') or {}).get('apps') or (data.get('applist') or {}).get('apps') or []
    elif isinstance(data, list):
        apps = data

    seen_ids = set()
    lines = []
    for app in apps:
        if not isinstance(app, dict):
            continue
        aid = app.get('appid')
        name = str(app.get('name') or '').strip()
        if not aid or aid in seen_ids or len(name) < 1:
            continue
        low = name.lower()
        if any(w in low for w in ('dedicated server', 'soundtrack', 'artbook', 'playtest', 'sdk', 'benchmark')):
            continue
        seen_ids.add(aid)
        lines.append(f"{aid} | {name}\n")

    lines.sort(key=lambda x: int(x.split(' | ', 1)[0]))
    os.makedirs(os.path.dirname(out_xz_path), exist_ok=True)
    tmp = out_xz_path + '.tmp'
    with lzma.open(tmp, 'wt', encoding='utf-8', preset=6) as f:
        f.writelines(lines)
    os.replace(tmp, out_xz_path)

    mb = os.path.getsize(out_xz_path) / (1024 * 1024)
    print(f"[OK] Сохранено {len(lines)} игр Steam -> {os.path.basename(out_xz_path)} ({mb:.2f} МБ)", flush=True)

    v_fp = os.path.join(base, '3_steam_vault.py')
    if os.path.exists(v_fp):
        try:
            sp = spec_from_file_location("sv3_sync", v_fp)
            mv = module_from_spec(sp)
            sp.loader.exec_module(mv)
            st = mv.sync_vault_from_sources()
            print(f"[OK] Хранилище steam_vault обновлено: {st['buckets']} бакетов ({st['total_ids']} AppID)", flush=True)
        except Exception as e:
            print(f"[DEBUG] sync_vault_from_sources: {e}", flush=True)
    return len(lines)

def load_steam_index(xz_path):
    idx = {}
    if not os.path.exists(xz_path):
        return idx
    with lzma.open(xz_path, 'rt', encoding='utf-8') as f:
        for line in f:
            if ' | ' not in line:
                continue
            aid_s, name = line.rstrip('\r\n').split(' | ', 1)
            k = norm_steam_key(name)
            if k and k not in idx:
                idx[k] = (int(aid_s), name)
            if ':' in name:
                base_k = norm_steam_key(name.split(':', 1)[0])
                if len(base_k) >= 5 and base_k not in idx:
                    idx[base_k] = (int(aid_s), name)
    return idx

if __name__ == '__main__':
    base = os.path.dirname(os.path.abspath(__file__))
    raw_p = os.path.join(base, 'local_data', 'steam_applist.json')
    xz_p = os.path.join(base, 'local_data', 'data', 'steam_clean.txt.xz')
    clean_and_pack(raw_p, xz_p)

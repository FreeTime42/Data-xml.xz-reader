# BUILD: v1.0-standalone-steam-applist-fetcher | DATE: 2026-12-09 20:09
# ENCODING: UTF-8 (no BOM)
# CODE: (stm_3steamfetch_v10_downloads_raw_applist_json_u8) — Standalone module that solely downloads static Steam app list JSON into local_data/steam_applist.json

import json, os, sys, urllib.request

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
LOCAL_DIR = os.path.join(BASE, 'local_data')
OUT_FP = os.path.join(LOCAL_DIR, 'steam_applist.json')

_GH_RAW = 'https://' + 'raw.' + 'githubusercontent' + '.com/'
MIRRORS = (
    _GH_RAW + 'jsnli/steamappidlist/master/data/games_appid.json',
    _GH_RAW + 'dgibbs64/SteamCMD-AppID-List/main/steamcmd_appid.json',
)

def fetch_steam_applist(out_path=OUT_FP):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    for url in MIRRORS:
        try:
            print(f"[INFO] Загрузка каталога Steam: {url}", flush=True)
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            raw = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', errors='replace')
            obj = json.loads(raw)
            apps = obj if isinstance(obj, list) else (obj.get('applist', {}).get('apps') or [])
            if len(apps) >= 10000:
                tmp_fp = out_path + '.tmp'
                with open(tmp_fp, 'w', encoding='utf-8') as f:
                    f.write(raw)
                os.replace(tmp_fp, out_path)
                mb = os.path.getsize(out_path) / 1048576
                print(f"[OK] Сохранено: {os.path.relpath(out_path, BASE)} ({mb:.2f} МБ, записей: {len(apps):,})")
                return out_path
        except Exception as e:
            print(f"[DEBUG] Зеркало недоступно ({url}): {e}")
    print("[ERR] Не удалось скачать каталог Steam ни с одного зеркала.")
    return ''

if __name__ == '__main__':
    fetch_steam_applist()

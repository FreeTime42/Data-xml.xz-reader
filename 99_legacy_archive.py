# BUILD: v1.0-legacy-functions-archive-and-proxy | DATE: 2026-12-10 12:03
# ENCODING: UTF-8 (no BOM)
# CODE: (legacy_archive_99_v10_stores_archived_functions_and_proxy_u8) — Archives deprecated functions from 3_marks.py, 3_srv_exit.py, and 3_steam_dict.py with transparent call_legacy() fallback dispatcher

import importlib.util, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
SAVES_DIR = os.path.join(BASE, 'local_data', 'saves')

# [АРХИВ из 3_marks.py v2.1 | перенесено 2026-12-10]
def delete_save(name):
    s = re.sub(r'[\\/:*?"<>|]+', '_', str(name or '')).strip(' .')
    if s.lower().endswith('.json'): s = s[:-5].strip(' .')
    sn = s[:64] or 'save_unnamed'
    fp = os.path.join(SAVES_DIR, sn + '.json')
    if os.path.exists(fp): os.remove(fp)
    return {'ok': True}

# [АРХИВ из 3_srv_exit.py v1.5 | перенесено 2026-12-10]
def touch_ping():
    sp = importlib.util.spec_from_file_location("srv_ex_leg", os.path.join(BASE, "3_srv_exit.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    m._BYE_TS = 0.0

# [АРХИВ из 3_srv_exit.py v1.5 | перенесено 2026-12-10]
def mark_bye():
    import time
    sp = importlib.util.spec_from_file_location("srv_ex_leg", os.path.join(BASE, "3_srv_exit.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    m._BYE_TS = time.time()

# [АРХИВ из 3_steam_dict.py v4.5 | перенесено 2026-12-10]
def fetch_reviews(aid, dom, get_json, spy_pn=None, rec=0, only_all=True):
    sp = importlib.util.spec_from_file_location("sd3_leg", os.path.join(BASE, "3_steam_dict.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    res = m.fetch_store_page(aid, dom)
    return {'all': res.get('rev'), 'soon': res.get('soon', False)}

ARCHIVE_MAP = {
    'delete_save': delete_save,
    'touch_ping': touch_ping,
    'mark_bye': mark_bye,
    'fetch_reviews': fetch_reviews,
}

def call_legacy(func_name, *args, **kwargs):
    fn = ARCHIVE_MAP.get(func_name)
    if fn is None:
        raise AttributeError(f"[LEGACY] Архивная функция '{func_name}' не найдена в 99_legacy_archive.py")
    print(f"[LEGACY] Вызов архивной функции '{func_name}' -> 99_legacy_archive.py", flush=True)
    return fn(*args, **kwargs)

# BUILD: v1.1-track-category-moves-from-novinki | DATE: 2026-12-05 21:15 | ENCODING: UTF-8 (no BOM)
# CODE: (grab_diff_2_v11_detects_topic_category_migration_from_novinki_u8) — Tracks folder_cat per (full_title, size) so topics moved out of Novinki update their forum category instead of being skipped as duplicates
import json, os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))

def load_state():
    jp = os.path.join(BASE, 'local_data', 'data', 'database.json')
    exact, names = {}, set()
    if os.path.exists(jp):
        try:
            for x in json.load(open(jp, encoding='utf-8')).get('items', []):
                exact[(x.get('full_title', ''), x.get('size', ''))] = x.get('folder_cat', '')
                if x.get('name'): names.add(x['name'].lower().strip())
        except Exception as e: print(f"[DEBUG] load_state: {e}")
    sp = spec_from_file_location("prs2_live", os.path.join(BASE, "2_test_parse.py"))
    m = module_from_spec(sp); sp.loader.exec_module(m)
    return exact, names, m

def check_page(fd, raw_txt, fcat, state):
    exact, names, prs = state
    new_c, ver_c, dup_c = 0, 0, 0
    tmp = os.path.join(fd, '_tmp_chk.txt')
    try:
        with open(tmp, 'w', encoding='utf-8', errors='replace') as f: f.write(raw_txt)
        for it in prs.parse_file(tmp, fcat):
            k = (it['full_title'], it['size'])
            nm = (it.get('name') or '').lower().strip()
            if k in exact:
                if exact[k] != fcat and 'новинки' not in fcat.lower():
                    ver_c += 1; exact[k] = fcat
                else:
                    dup_c += 1
            elif nm and nm in names:
                ver_c += 1; exact[k] = fcat
            else:
                new_c += 1; exact[k] = fcat
                if nm: names.add(nm)
    except Exception as e: print(f"[DEBUG] check_page: {e}")
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return new_c, ver_c, dup_c

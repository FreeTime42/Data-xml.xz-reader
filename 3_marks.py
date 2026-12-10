# BUILD: v2.2-proxy-delete-save-to-legacy-archive | DATE: 2026-12-10 12:05
# ENCODING: UTF-8 (no BOM)
# CODE: (marks_3_v22_proxies_delete_save_to_legacy_archive_u8) — Delegates archived delete_save() function to 99_legacy_archive.py via call_legacy proxy

import datetime, importlib.util, json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
SAVES_DIR = os.path.join(BASE, 'local_data', 'saves')
MARKS_PATH = os.path.join(DATA_DIR, 'user_marks.json')

DEFAULT_TAGS = [
    {"id": "t1", "name": "Скачано", "color": "#2f855a"},
    {"id": "t2", "name": "В очередь", "color": "#2b6cb0"},
    {"id": "t3", "name": "Пройдено", "color": "#805ad5"},
]
FALLBACK_COLS = ['#2f855a', '#2b6cb0', '#805ad5', '#c05621', '#c53030', '#2c7a7b', '#b7791f', '#4a5568']

def _safe_name(name):
    s = re.sub(r'[\\/:*?"<>|]+', '_', str(name or '')).strip(' .')
    if s.lower().endswith('.json'): s = s[:-5].strip(' .')
    return s[:64] or datetime.datetime.now().strftime('save_%Y-%m-%d_%H-%M')

def _normalize(d):
    if not isinstance(d, dict): d = {}
    tags = d.get('tags') if isinstance(d.get('tags'), list) else list(DEFAULT_TAGS)
    meta = dict(d.get('tag_meta') or {})
    clean_tags, by_id = [], {}
    for t in tags:
        if not isinstance(t, dict) or not t.get('id'): continue
        tid = str(t['id'])
        col = str(t.get('color') or (meta.get(tid) or {}).get('color') or '#4a5568')
        raw_nm = str(t.get('name') or '')
        nm = raw_nm[:24] if raw_nm.strip() else '     '
        item = {'id': tid, 'name': nm, 'color': col}
        clean_tags.append(item); by_id[tid] = item
        meta[tid] = {'name': nm, 'color': col}
    item_tags = d.get('item_tags') if isinstance(d.get('item_tags'), dict) else {}
    clean_items = {}
    for k, tids in item_tags.items():
        if not isinstance(tids, list): continue
        valid = []
        for tid in tids:
            sid = str(tid)
            if not sid: continue
            if sid not in by_id:
                col = (meta.get(sid) or {}).get('color') or (sid if re.match(r'^#[0-9a-fA-F]{3,6}$', sid) else FALLBACK_COLS[len(by_id) % len(FALLBACK_COLS)])
                stub = {'id': sid, 'name': '     ', 'color': col}
                clean_tags.append(stub); by_id[sid] = stub; meta[sid] = {'name': '     ', 'color': col}
            if sid not in valid: valid.append(sid)
        if valid: clean_items[str(k)] = valid
    hidden = list(dict.fromkeys(str(x) for x in (d.get('hidden') or []) if x))
    return {'tags': clean_tags, 'tag_meta': meta, 'hidden': hidden, 'item_tags': clean_items}

def load_marks():
    if os.path.exists(MARKS_PATH):
        try:
            with open(MARKS_PATH, 'r', encoding='utf-8') as f: return _normalize(json.load(f))
        except Exception as e: print(f"[ERR] load_marks: {e}")
    return _normalize({})

def save_marks(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    clean = _normalize(data)
    tmp = MARKS_PATH + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(clean, f, ensure_ascii=False, indent=2)
    os.replace(tmp, MARKS_PATH)
    return True

def list_saves():
    os.makedirs(SAVES_DIR, exist_ok=True)
    res = []
    files = [fn for fn in os.listdir(SAVES_DIR) if fn.lower().endswith('.json')]
    for fn in sorted(files, key=lambda x: os.path.getmtime(os.path.join(SAVES_DIR, x)), reverse=True):
        fp = os.path.join(SAVES_DIR, fn)
        try:
            with open(fp, 'r', encoding='utf-8') as f: d = json.load(f)
            dt = datetime.datetime.fromtimestamp(os.path.getmtime(fp)).strftime('%d.%m.%Y %H:%M')
            res.append({'name': fn[:-5], 'file': fn, 'mtime': dt, 'kb': round(os.path.getsize(fp)/1024, 1),
                        'hidden_cnt': len(d.get('hidden') or []), 'tagged_cnt': len(d.get('item_tags') or {}), 'tags_cnt': len(d.get('tags') or [])})
        except Exception as e: print(f"[ERR] list_saves: {e}")
    return res

def save_named(name, data):
    os.makedirs(SAVES_DIR, exist_ok=True)
    sn = _safe_name(name)
    clean = _normalize(data)
    payload = {'format': 'rt_marks_v1', 'name': sn, 'saved_at': datetime.datetime.now().strftime('%d.%m.%Y %H:%M'), **clean}
    fp = os.path.join(SAVES_DIR, sn + '.json')
    tmp = fp + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp, fp)
    save_marks(clean)
    return {'ok': True, 'name': sn, 'file': sn + '.json'}

def load_named(name=None, raw_data=None):
    if raw_data is None:
        sn = _safe_name(name)
        fp = os.path.join(SAVES_DIR, sn + '.json')
        if not os.path.exists(fp): return {'ok': False, 'error': 'Файл сохранения не найден'}
        with open(fp, 'r', encoding='utf-8') as f: raw_data = json.load(f)
    clean = _normalize(raw_data)
    save_marks(clean)
    return {'ok': True, 'marks': clean}

def delete_save(name):
    sp = importlib.util.spec_from_file_location("leg99", os.path.join(BASE, "99_legacy_archive.py"))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m.call_legacy('delete_save', name)

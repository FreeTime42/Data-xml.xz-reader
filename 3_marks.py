# TARGET: 3_marks.py
# BUILD: v1.0-user-marks-storage | DATE: 2026-12-05 10:02 | ENCODING: UTF-8 (no BOM)
# CODE: (marks_3_v10_persistent_json_storage_for_tags_and_hidden_u8) — Atomic JSON storage for custom user tags, item tags, and hidden releases
import json, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
MARKS_PATH = os.path.join(DATA_DIR, 'user_marks.json')

DEFAULT_TAGS = [
    {"id": "t1", "name": "Скачано", "color": "#2f855a"},
    {"id": "t2", "name": "В очередь", "color": "#2b6cb0"},
    {"id": "t3", "name": "Пройдено", "color": "#805ad5"},
]

def load_marks():
    if os.path.exists(MARKS_PATH):
        try:
            with open(MARKS_PATH, 'r', encoding='utf-8') as f:
                d = json.load(f)
            if isinstance(d, dict):
                d.setdefault('tags', list(DEFAULT_TAGS))
                d.setdefault('hidden', [])
                d.setdefault('item_tags', {})
                return d
        except Exception:
            pass
    return {'tags': list(DEFAULT_TAGS), 'hidden': [], 'item_tags': {}}

def save_marks(data):
    os.makedirs(DATA_DIR, exist_ok=True)
    clean = {
        'tags': data.get('tags', list(DEFAULT_TAGS)),
        'hidden': list(dict.fromkeys(data.get('hidden', []))),
        'item_tags': data.get('item_tags', {}),
    }
    tmp = MARKS_PATH + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(clean, f, ensure_ascii=False, indent=2)
    os.replace(tmp, MARKS_PATH)
    return True

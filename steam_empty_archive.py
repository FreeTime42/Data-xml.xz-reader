# BUILD: v1.1-steam-empty-commands-archive | DATE: 2026-12-10 20:15
# ENCODING: UTF-8 (no BOM)
# CODE: (steam_empty_archive_v11_outgoing_http200_empty_commands_u8) — Thread-safe persistent archive for outgoing Steam search commands that returned HTTP 200 with empty items=[] so identical commands are never re-sent

import datetime, json, os, threading, time

BASE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE_FP = os.path.join(BASE, 'local_data', 'steam_empty_queries.json')
_LOCK = threading.RLock()
_MEM = None

def _norm(q):
    return " ".join(str(q or '').strip().lower().split())

def _fmt_ts(ts):
    return datetime.datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')

def _load():
    global _MEM
    if _MEM is not None:
        return _MEM
    data = None
    if os.path.exists(ARCHIVE_FP):
        try:
            data = json.load(open(ARCHIVE_FP, encoding='utf-8'))
        except Exception:
            data = None
    if not isinstance(data, dict):
        data = {'_meta': ''}
    _MEM = data
    return _MEM

def _save(data):
    os.makedirs(os.path.dirname(ARCHIVE_FP), exist_ok=True)
    cnt = sum(1 for k in data if k != '_meta')
    now_s = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    data['_meta'] = f"Архив пустых команд Steam (HTTP 200, items=[]) | Записей: {cnt} | Обновлено: {now_s}"
    tmp = ARCHIVE_FP + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, ARCHIVE_FP)

def is_known_empty(cmd_key, max_age_sec=2592000):
    nk = _norm(cmd_key)
    if not nk:
        return False
    with _LOCK:
        rec = _load().get(nk)
        if not isinstance(rec, dict):
            return False
        if max_age_sec and (time.time() - float(rec.get('last_seen', 0))) > max_age_sec:
            return False
        return True

def record_empty_query(cmd_key, source='storesearch', cc='US', raw_query=''):
    nk = _norm(cmd_key)
    if not nk:
        return False
    now = int(time.time())
    now_s = _fmt_ts(now)
    rq = str(raw_query or cmd_key).strip()
    with _LOCK:
        data = _load()
        prev = data.get(nk)
        if isinstance(prev, dict):
            prev['attempts'] = int(prev.get('attempts') or 1) + 1
            prev['last_seen'] = now
            prev['last_seen_str'] = now_s
            prev['source'] = source
            prev['cc'] = cc
            if rq:
                prev['raw_query'] = rq
        else:
            data[nk] = {
                'raw_query': rq,
                'source': source,
                'cc': cc,
                'attempts': 1,
                'first_seen': now,
                'first_seen_str': now_s,
                'last_seen': now,
                'last_seen_str': now_s,
            }
        _save(data)
    return True

def record_empty_batch(items):
    added = 0
    now = int(time.time())
    now_s = _fmt_ts(now)
    with _LOCK:
        data = _load()
        for it in (items or []):
            q = it.get('q', '') if isinstance(it, dict) else str(it)
            src = it.get('source', 'batch') if isinstance(it, dict) else 'batch'
            cc = it.get('cc', 'US') if isinstance(it, dict) else 'US'
            nk = _norm(q)
            if not nk:
                continue
            prev = data.get(nk)
            if isinstance(prev, dict):
                prev['attempts'] = int(prev.get('attempts') or 1) + 1
                prev['last_seen'] = now
                prev['last_seen_str'] = now_s
            else:
                data[nk] = {
                    'raw_query': str(q).strip(),
                    'source': src,
                    'cc': cc,
                    'attempts': 1,
                    'first_seen': now,
                    'first_seen_str': now_s,
                    'last_seen': now,
                    'last_seen_str': now_s,
                }
            added += 1
        if added:
            _save(data)
    return added

def remove_empty_query(cmd_key):
    nk = _norm(cmd_key)
    if not nk:
        return False
    with _LOCK:
        data = _load()
        if nk in data:
            data.pop(nk, None)
            _save(data)
            return True
    return False

def filter_unarchived(queries, max_age_sec=2592000):
    with _LOCK:
        data = _load()
        now = time.time()
        out = []
        for q in (queries or []):
            nk = _norm(q)
            rec = data.get(nk) if nk else None
            if isinstance(rec, dict) and (not max_age_sec or now - float(rec.get('last_seen', 0)) <= max_age_sec):
                continue
            out.append(q)
        return out

def get_archive_stats():
    with _LOCK:
        data = _load()
        cnt = sum(1 for k in data if k != '_meta')
        return {'total': cnt, 'meta': data.get('_meta', '')}

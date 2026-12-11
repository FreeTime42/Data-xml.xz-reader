# BUILD: v1.0-hybrid-games-info-and-forum-merger | DATE: 2026-12-11 10:33
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_hybrid_merger_v10_u8) — Merges offline games_info.json with fresh database.json by normalized title and size without requiring database.json to exist

import json, os, re

def _norm_key(s):
    s = re.sub(r'^[^A-Za-zА-Яа-яЁё0-9\[(]+', '', s or '')
    s = re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', s, maxsplit=1)[0]
    return re.sub(r'[^a-zа-яё0-9]+', ' ', re.sub(r'\[[^\]]+\]', ' ', s).lower()).strip()

def load_merged_items(json_path):
    data_dir = os.path.dirname(os.path.abspath(json_path))
    info_path = os.path.join(data_dir, 'games_info.json')
    info_items, forum_items = [], []
    if os.path.exists(info_path):
        try:
            info_items = json.load(open(info_path, encoding='utf-8')).get('items') or []
        except Exception as e:
            print(f"[DEBUG] hybrid_merger info: {e}")
    if os.path.exists(json_path):
        try:
            forum_items = json.load(open(json_path, encoding='utf-8')).get('items') or []
        except Exception as e:
            print(f"[DEBUG] hybrid_merger forum: {e}")
    if not info_items:
        return [dict(x) for x in forum_items]
    if not forum_items:
        return [dict(x) for x in info_items]

    merged = [dict(x) for x in info_items]
    idx = {}
    for i, it in enumerate(merged):
        k = _norm_key(it.get('full_title', '')) or _norm_key(it.get('name', ''))
        if k:
            idx.setdefault(k, []).append(i)

    for fit in forum_items:
        k = _norm_key(fit.get('full_title', '')) or _norm_key(fit.get('name', ''))
        cands = idx.get(k) or []
        if cands:
            f_sz = float(fit.get('size_mb') or 0)
            bi = min(cands, key=lambda i: abs(float(merged[i].get('size_mb') or 0) - f_sz))
            tgt = merged[bi]
            tgt['seeds'] = int(fit.get('seeds') or tgt.get('seeds') or 0)
            tgt['leeches'] = int(fit.get('leeches') or tgt.get('leeches') or 0)
            tgt['downloads'] = int(fit.get('downloads') or tgt.get('downloads') or 0)
            if fit.get('author'):
                tgt['author'] = fit['author']
            if fit.get('branches'):
                tgt['branches'] = fit['branches']
                tgt['name'] = fit['branches'][0]
                tgt['is_pack'] = bool(fit.get('is_pack'))
        else:
            merged.append(dict(fit))
    return merged

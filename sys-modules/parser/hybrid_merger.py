# BUILD: v1.1-preserve-magnet-and-unify-branches-on-merge | DATE: 2026-12-11 11:02
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_hybrid_merger_v11_u8) — Preserves magnet hash from games_info.json during merge and recalculates branches uniformly from the freshest title

import json, os, re
from importlib.util import spec_from_file_location, module_from_spec

def _norm_key(s):
    s = re.sub(r'^[^A-Za-zА-Яа-яЁё0-9\[(]+', '', s or '')
    s = re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', s, maxsplit=1)[0]
    return re.sub(r'[^a-zа-яё0-9]+', ' ', re.sub(r'\[[^\]]+\]', ' ', s).lower()).strip()

def _load_extract_fn(base_dir):
    fp = os.path.join(base_dir, '2_branches.py')
    if not os.path.exists(fp): return None
    sp = spec_from_file_location('br2_hyb_mrg', fp)
    m = module_from_spec(sp); sp.loader.exec_module(m)
    return m.extract_branches

def load_merged_items(json_path):
    data_dir = os.path.dirname(os.path.abspath(json_path))
    base_dir = os.path.dirname(os.path.dirname(data_dir))
    info_path = os.path.join(data_dir, 'games_info.json')
    info_items, forum_items = [], []
    if os.path.exists(info_path):
        try: info_items = json.load(open(info_path, encoding='utf-8')).get('items') or []
        except Exception as e: print(f"[DEBUG] hybrid_merger info: {e}")
    if os.path.exists(json_path):
        try: forum_items = json.load(open(json_path, encoding='utf-8')).get('items') or []
        except Exception as e: print(f"[DEBUG] hybrid_merger forum: {e}")

    ext_fn = _load_extract_fn(base_dir)
    merged = [dict(x) for x in info_items]
    idx = {}
    for i, it in enumerate(merged):
        k = _norm_key(it.get('full_title', '')) or _norm_key(it.get('name', ''))
        if k: idx.setdefault(k, []).append(i)

    for fit in forum_items:
        k = _norm_key(fit.get('full_title', '')) or _norm_key(fit.get('name', ''))
        cands = idx.get(k) or []
        if cands:
            f_sz = float(fit.get('size_mb') or 0)
            bi = min(cands, key=lambda i: abs(float(merged[i].get('size_mb') or 0) - f_sz))
            tgt = merged[bi]
            keep_hash, keep_forum, keep_arc = tgt.get('hash', ''), tgt.get('db_forum', ''), bool(tgt.get('has_arc'))
            tgt['seeds'] = int(fit.get('seeds') or tgt.get('seeds') or 0)
            tgt['leeches'] = int(fit.get('leeches') or tgt.get('leeches') or 0)
            tgt['downloads'] = int(fit.get('downloads') or tgt.get('downloads') or 0)
            if fit.get('full_title'): tgt['full_title'] = fit['full_title']
            if fit.get('author'): tgt['author'] = fit['author']
            if keep_hash: tgt['hash'] = keep_hash
            if keep_forum: tgt['db_forum'] = keep_forum
            if keep_arc: tgt['has_arc'] = True
        else:
            merged.append(dict(fit))

    if ext_fn:
        for it in merged:
            brs, is_pk = ext_fn(it.get('full_title', ''), it.get('folder_cat', ''))
            it['branches'], it['name'], it['is_pack'] = brs, brs[0], is_pk
    return merged

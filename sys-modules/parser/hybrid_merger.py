# BUILD: v1.2-exact-title-merge-and-raw-branches | DATE: 2026-12-11 11:12
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_hybrid_merger_v12_u8) — Merges games_info.json and database.json strictly by normalized full title and assigns raw 1-to-1 branches

import json, os
from importlib.util import spec_from_file_location, module_from_spec

def _exact_key(s):
    return " ".join((s or "").lower().split())

def _load_raw_branch_fn(base_dir):
    fp = os.path.join(base_dir, 'sys-modules', 'parser', 'raw_branches.py')
    if not os.path.exists(fp): return None
    sp = spec_from_file_location('raw_br_hm', fp)
    m = module_from_spec(sp); sp.loader.exec_module(m)
    return m.extract_raw_branch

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

    raw_fn = _load_raw_branch_fn(base_dir)
    merged = [dict(x) for x in info_items]
    idx = {}
    for i, it in enumerate(merged):
        k = _exact_key(it.get('full_title', ''))
        if k: idx.setdefault(k, []).append(i)

    for fit in forum_items:
        k = _exact_key(fit.get('full_title', ''))
        cands = idx.get(k) or []
        if cands:
            f_sz = float(fit.get('size_mb') or 0)
            bi = min(cands, key=lambda i: abs(float(merged[i].get('size_mb') or 0) - f_sz))
            tgt = merged[bi]
            keep_hash, keep_forum, keep_arc = tgt.get('hash', ''), tgt.get('db_forum', ''), bool(tgt.get('has_arc'))
            tgt['seeds'] = int(fit.get('seeds') or tgt.get('seeds') or 0)
            tgt['leeches'] = int(fit.get('leeches') or tgt.get('leeches') or 0)
            tgt['downloads'] = int(fit.get('downloads') or tgt.get('downloads') or 0)
            if fit.get('author'): tgt['author'] = fit['author']
            if keep_hash: tgt['hash'] = keep_hash
            if keep_forum: tgt['db_forum'] = keep_forum
            if keep_arc: tgt['has_arc'] = True
        else:
            merged.append(dict(fit))

    if raw_fn:
        for it in merged:
            brs, is_pk = raw_fn(it.get('full_title', ''), it.get('folder_cat', ''))
            it['branches'], it['name'], it['is_pack'] = brs, brs[0], is_pk
    return merged

# BUILD: v1.4-exclude-kids-archive-chess-categories | DATE: 2026-12-11 13:48
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_hybrid_merger_v14_exclude_cats_u8) — Drops 'Для самых маленьких', 'Архив (Игры)', and 'Шахматы' categories from merged items so they never enter the table or Steam queue

import html, json, os, re
from importlib.util import spec_from_file_location, module_from_spec

_PREF_RX = re.compile(r'^(?:[»√*!?#TТ]\s*·\s*|\[\s*Опрос\s*\]\s*)+', re.I)
_VER_TAIL_RX = re.compile(r'\s*(?:\((?:v?\.?\d+(?:[.,]\d+)+|build\s*\d+|update\s*\d+|gog|steam|repack|portable|rip)[^)]*\)|\[(?:v?\.?\d+(?:[.,]\d+)+|build\s*\d+|update\s*\d+)[^\]]*\]|\bv?\.?\d+\.\d+(?:[\.\d\w-]*)?)\s*$', re.I)
_EXCL_CATS = ('для самых маленьких', 'архив (игры)', 'шахматы')

def _is_excluded_cat(fc):
    s = (fc or '').lower()
    return any(x in s for x in _EXCL_CATS)

def _clean_exact(s):
    t = html.unescape(s or '').replace('\xa0', ' ')
    t = _PREF_RX.sub('', t.strip())
    return " ".join(t.lower().split())

def _base_release_key(s):
    t = _clean_exact(s)
    for _ in range(3):
        nt = _VER_TAIL_RX.sub('', t).strip()
        if nt and nt != t: t = nt
        else: break
    return re.sub(r'[^a-zа-яё0-9]+', ' ', t).strip()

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
        try: info_items = [x for x in (json.load(open(info_path, encoding='utf-8')).get('items') or []) if not _is_excluded_cat(x.get('folder_cat'))]
        except Exception as e: print(f"[DEBUG] hybrid_merger info: {e}")
    if os.path.exists(json_path):
        try: forum_items = [x for x in (json.load(open(json_path, encoding='utf-8')).get('items') or []) if not _is_excluded_cat(x.get('folder_cat'))]
        except Exception as e: print(f"[DEBUG] hybrid_merger forum: {e}")

    raw_fn = _load_raw_branch_fn(base_dir)
    merged = [dict(x) for x in info_items]
    idx_exact, idx_base = {}, {}
    for i, it in enumerate(merged):
        ft = it.get('full_title', '')
        ke = _clean_exact(ft)
        kb = _base_release_key(ft)
        if ke: idx_exact.setdefault(ke, []).append(i)
        if kb: idx_base.setdefault(kb, []).append(i)

    for fit in forum_items:
        ft = fit.get('full_title', '')
        ke, kb = _clean_exact(ft), _base_release_key(ft)
        f_sz = float(fit.get('size_mb') or 0)
        cands = idx_exact.get(ke) or []
        if not cands and kb:
            b_cands = idx_base.get(kb) or []
            if len(b_cands) == 1:
                cands = b_cands
            elif b_cands and f_sz > 0:
                near = [i for i in b_cands if abs(float(merged[i].get('size_mb') or 0) - f_sz) <= max(5.0, f_sz * 0.05)]
                if near: cands = near
        if cands:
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

    if raw_fn:
        for it in merged:
            brs, is_pk = raw_fn(it.get('full_title', ''), it.get('folder_cat', ''))
            it['branches'], it['name'], it['is_pack'] = brs, brs[0], is_pk
    return merged

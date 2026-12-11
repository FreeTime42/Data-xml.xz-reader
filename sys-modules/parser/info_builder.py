# BUILD: v1.0-stream-games-info-archive-builder | DATE: 2026-12-11 10:32
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_info_builder_v10_u8) — Streams local_data/xml/archives/Игры/**/*.xml.xz, skips <del />, extracts branches, and builds local_data/data/games_info.json

import datetime, glob, html, json, lzma, os, re, xml.etree.ElementTree as ET
from importlib.util import spec_from_file_location, module_from_spec

def _fmt_size(b_val):
    mb = b_val / 1048576.0
    if mb >= 1048576: return f"{mb / 1048576:.2f} TB", round(mb, 2)
    if mb >= 1024: return f"{mb / 1024:.2f} GB", round(mb, 2)
    if mb >= 1: return f"{mb:.2f} MB", round(mb, 2)
    return f"{b_val / 1024:.0f} KB", round(mb, 2)

def _iter_torrents(xz_fp):
    buf = []
    in_t = False
    with lzma.open(xz_fp, 'rt', encoding='utf-8', errors='replace') as f:
        for line in f:
            s = line.lstrip()
            if not in_t:
                if s.startswith('<torrent '):
                    in_t = True
                    buf = [line]
                    if s.rstrip().endswith('</torrent>'):
                        yield ''.join(buf)
                        in_t = False; buf = []
            else:
                buf.append(line)
                if '</torrent>' in line:
                    yield ''.join(buf)
                    in_t = False; buf = []

def build_games_info(base_dir):
    arc_games = os.path.join(base_dir, 'local_data', 'xml', 'archives', 'Игры')
    data_dir = os.path.join(base_dir, 'local_data', 'data')
    os.makedirs(data_dir, exist_ok=True)
    if not os.path.isdir(arc_games):
        return False, "[ОШИБКА] Папка local_data/xml/archives/Игры не найдена!"
    xzs = sorted(glob.glob(os.path.join(glob.escape(arc_games), '**', '*.xml.xz'), recursive=True))
    if not xzs:
        return False, "[ОШИБКА] В local_data/xml/archives/Игры нет файлов .xml.xz!"
    sp = spec_from_file_location('br2_info_bld', os.path.join(base_dir, '2_branches.py'))
    br2 = module_from_spec(sp); sp.loader.exec_module(br2)
    items, seen_ids, skipped_del = [], set(), 0
    for fp in xzs:
        rel = os.path.relpath(fp, os.path.join(base_dir, 'local_data', 'xml', 'archives'))
        fallback_cat = ' > '.join(os.path.splitext(os.path.splitext(rel)[0])[0].split(os.sep))
        for raw_xml in _iter_torrents(fp):
            try:
                el = ET.fromstring(raw_xml)
            except ET.ParseError:
                continue
            if el.find('del') is not None:
                skipped_del += 1; continue
            tid = el.get('id') or ''
            if tid and tid in seen_ids: continue
            if tid: seen_ids.add(tid)
            t_el = el.find('title')
            ft = html.unescape((t_el.text or '').strip()) if t_el is not None else ''
            if not ft or ft.startswith('[УДАЛЕНО]'):
                skipped_del += 1; continue
            f_el = el.find('forum')
            f_raw = html.unescape((f_el.text or '').strip()) if f_el is not None else ''
            fcat = ' > '.join(p.strip() for p in f_raw.split(' - ') if p.strip()) if f_raw else fallback_cat
            if not fcat.lower().startswith('игры'): continue
            tr_el = el.find('torrent')
            thash = (tr_el.get('hash') or '').strip() if tr_el is not None else ''
            sz_b = int(el.get('size') or 0)
            sz_s, sz_mb = _fmt_size(sz_b)
            brs, is_pk = br2.extract_branches(ft, fcat)
            items.append({
                'id': tid, 'full_title': ft, 'name': brs[0], 'branches': brs, 'is_pack': is_pk,
                'folder_cat': fcat, 'db_forum': f_raw, 'hash': thash, 'has_arc': True,
                'author': '', 'size': sz_s, 'size_mb': sz_mb, 'seeds': 0, 'leeches': 0, 'downloads': 0,
                'reg_at': el.get('registred_at') or '', 'from_info': True,
            })
    ts = datetime.datetime.now().strftime('%d.%m.%Y %H:%M')
    out_fp = os.path.join(data_dir, 'games_info.json')
    with open(out_fp + '.tmp', 'w', encoding='utf-8') as f:
        json.dump({'updated_at': ts, 'items': items}, f, ensure_ascii=False)
    os.replace(out_fp + '.tmp', out_fp)
    return True, f"[OK] [{ts}] Сборка Info: архивов {len(xzs)}, игр {len(items):,} (удалённых пропущено: {skipped_del:,})"

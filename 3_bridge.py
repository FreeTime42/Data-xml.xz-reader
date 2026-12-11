# BUILD: v2.1-modular-bridge-router-in-sys-modules | DATE: 2026-12-11 10:52
# ENCODING: UTF-8 (no BOM)
# CODE: (brg_3bridge_v21_modular_router_in_sys_modules_u8) — Shrinks 3_bridge.py from 19.7 KB to ~1.5 KB by delegating to sys-modules/bridge/ modules

import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))

def _ld_brg(tag, fn):
    sp = spec_from_file_location(tag, os.path.join(BASE, 'sys-modules', 'bridge', fn))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

_BC = _ld_brg('brg_m_core', 'bridge_core.py')
_BS = _ld_brg('brg_m_slide', 'bridge_slide.py')
_BQ = _ld_brg('brg_m_search', 'bridge_search.py')

XML_DIR = _BC.XML_DIR
ARC_DIR = _BC.ARC_DIR
SNAP_F = _BQ.SNAP_F
SLIDE_CSS = _BS.SLIDE_CSS

get_db_path = _BC.get_db_path
norm_core = _BC.norm_core
norm_words = _BC.norm_words
cfn = _BC.cfn
arc_path_for = _BC.arc_path_for
get_forum_rows = _BC.get_forum_rows
get_enriched_payload = _BC.get_enriched_payload

linkify = _BS.linkify
extract_all_images = _BS.extract_all_images
get_live_and_peers = _BS.get_live_and_peers
parse_meta_and_spoilers = _BS.parse_meta_and_spoilers
_lookup_db_by_title = _BS.lookup_db_by_title
find_arc_info = _BS.find_arc_info
_peers_html = _BS.peers_html
render_slide_page = _BS.render_slide_page

_read_cats_snap = _BQ.read_cats_snap
_write_cats_snap = _BQ.write_cats_snap
_mod_dbs_for = _BQ.mod_dbs_for
_fmt_read_vol = _BQ.fmt_read_vol
api_cats = _BQ.api_cats
api_search = _BQ.api_search

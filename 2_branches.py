# BUILD: v7.0-route-branches-to-raw-single-item | DATE: 2026-12-11 11:12
# ENCODING: UTF-8 (no BOM)
# CODE: (br_2_v70_routes_to_raw_single_item_u8) — Delegates extract_branches() to sys-modules/parser/raw_branches.py so each torrent stays an unmerged single branch

import os
from importlib.util import spec_from_file_location, module_from_spec

_DIR = os.path.dirname(os.path.abspath(__file__))

def _ld_raw():
    sp = spec_from_file_location('raw_br_m', os.path.join(_DIR, 'sys-modules', 'parser', 'raw_branches.py'))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

_RB = _ld_raw()

def extract_branches(raw, fcat=''):
    return _RB.extract_raw_branch(raw, fcat)

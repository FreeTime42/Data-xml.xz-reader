# BUILD: v2.0-route-to-standard-game-core | DATE: 2026-12-11 12:25
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_parser_raw_branches_v20_u8) — Delegates branch extraction to sys-modules/parser/game_core.py for standard tail stripping without touching editions

import os
from importlib.util import spec_from_file_location, module_from_spec

_DIR = os.path.dirname(os.path.abspath(__file__))

def _ld_core():
    sp = spec_from_file_location('game_core_m', os.path.join(_DIR, 'game_core.py'))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

_GC = _ld_core()

def extract_raw_branch(raw, fcat=''):
    return _GC.extract_standard_core(raw, fcat)

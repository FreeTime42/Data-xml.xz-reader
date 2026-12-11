# BUILD: v5.0-delegate-to-clean-readonly-builder | DATE: 2026-12-11 10:18
# ENCODING: UTF-8 (no BOM)
# CODE: (prs_2testparse_v50_delegates_to_clean_readonly_builder_u8) — Delegates database.json build to sys-modules/parser/clean_builder.py while preserving parse_file() for unit tests

import os, sys
from importlib.util import spec_from_file_location, module_from_spec

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))

def _load_mod(tag, rel_path):
    sp = spec_from_file_location(tag, os.path.join(BASE, rel_path))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

_CB = _load_mod("clean_bld_m", os.path.join("sys-modules", "parser", "clean_builder.py"))
_BR = _load_mod("br2_proxy_m", "2_branches.py")

def parse_file(fp, fcat):
    return _CB.parse_text_file(fp, fcat, _BR.extract_branches)

if __name__ == '__main__':
    ok, msg = _CB.build_clean_db(BASE)
    print(msg, flush=True)
    if not ok:
        sys.exit(1)

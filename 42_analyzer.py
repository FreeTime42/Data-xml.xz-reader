# BUILD: v2.96-inspect-3-parser-branches | DATE: 2026-12-06 10:28
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v296_inspects_3_parser_branches_u8) — Prints 3_parser.py to see how title branches are split on '/' vs '|'
import os

BASE = os.path.dirname(os.path.abspath(__file__))
print(open(os.path.join(BASE, '3_parser.py'), encoding='utf-8').read()[:2600])

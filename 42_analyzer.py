# BUILD: v3.19-inspect-readme-and-help | DATE: 2026-12-06 11:21
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v319_inspects_readme_and_help_u8) — Reads README.md and 99_help.py to update project documentation
import os

BASE = os.path.dirname(os.path.abspath(__file__))
for fn in ('README.md', '99_help.py', '000_help.py'):
    p = os.path.join(BASE, fn)
    if os.path.exists(p):
        print("===", fn, "===")
        print(open(p, encoding='utf-8').read())

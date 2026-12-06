# BUILD: v3.99-show-console-helpers-block | DATE: 2026-12-06 21:26
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v399_shows_console_helpers_block_u8) — Prints block helpers of 1_console.py for clean block-level patching
import os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(BASE, '42_analyzer.py'), '--show-block', '1_console.py', 'helpers'])

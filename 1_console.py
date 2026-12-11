# -*- coding: utf-8 -*-
# BUILD: v7.5-route-console-to-sys-modules | DATE: 2026-12-11 09:47
# ENCODING: UTF-8 (no BOM)
# CODE: (console_1_v75_routes_console_to_sys_modules_u8) — Routes 1_console.py to sys-modules/console/1_console_1.py and 1_console_2.py and cleans up obsolete root copies

import os, sys
from importlib.util import spec_from_file_location, module_from_spec

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))

for _old in ('1_console_1.py', '1_console_2.py'):
    _fp = os.path.join(BASE, _old)
    if os.path.exists(_fp):
        try:
            os.remove(_fp)
        except OSError:
            pass

def _load_sub(tag, rel_path):
    sp = spec_from_file_location(tag, os.path.join(BASE, rel_path))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

_C1 = _load_sub("con1_m1", os.path.join("sys-modules", "console", "1_console_1.py"))
_C2 = _load_sub("con1_m2", os.path.join("sys-modules", "console", "1_console_2.py"))

DATA_DIR = _C1.DATA_DIR
STATE_F = _C1.STATE_F
PAL = _C1.PAL
clr = _C1.clr
get_upd_hist = _C1.get_upd_hist
fmt_upd_and_task = _C1.fmt_upd_and_task
db_status_line = _C1.db_status_line
stop_server = _C1.stop_server
run_py = _C2.run_py
pause = _C2.pause
read_cmd = _C2.read_cmd
main_loop = _C2.main_loop

if __name__ == '__main__':
    main_loop()

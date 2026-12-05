# -*- coding: utf-8 -*-
# TARGET: 3_viewer.py
# BUILD: v2.9-auto-aligned-diag-table | DATE: 2026-12-05 09:40 | ENCODING: UTF-8 (no BOM)
# CODE: (viewer_3_v29_auto_aligns_diagnostic_columns_u8) — Modular diag/routes blocks (<5KB) with dynamic column alignment
import glob, json, os, re, sys, threading, time, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.util import spec_from_file_location, module_from_spec
from urllib.parse import parse_qs, urlparse

if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH, STATE_PATH = os.path.join(DATA_DIR, 'database.json'), os.path.join(DATA_DIR, '_viewer.json')

# === BLOCK: diag ===
import hashlib

def read_ver(fp):
    try:
        with open(fp, 'r', encoding='utf-8', errors='replace') as f:
            for _ in range(6):
                if m := re.search(r'#\s*BUILD:\s*([^\s|]+)', f.readline()): return m.group(1)
    except Exception: pass
    return 'без версии'

def file_crc(fp):
    try:
        with open(fp, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()[:8]
    except Exception: return '--------'

print("=== ДИАГНОСТИКА МОДУЛЕЙ ===")
rows = [
    (
        os.path.basename(p),
        read_ver(p),
        f"{os.path.getsize(p)/1024:4.1f} КБ",
        time.strftime('%d.%m.%Y %H:%M', time.localtime(os.path.getmtime(p))),
        file_crc(p)
    )
    for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py')))
]
w1, w2 = max([18] + [len(r[0]) for r in rows]), max([34] + [len(r[1]) for r in rows])
for fn, ver, sz, dt, crc in rows:
    print(f"  {fn.ljust(w1)} | {ver.ljust(w2)} | {sz} | {dt} | {crc}")

print("\n--- Проверка модулей ---")
mods = {}
for k, fn in [("css3", "3_ui_css.py"), ("js3", "3_ui_js.py"), ("ui3", "3_ui.py"), ("brg", "3_bridge.py"), ("xm3", "3_xml_mgr.py")]:
    p = os.path.join(BASE, fn)
    if not os.path.exists(p): print(f"  [ОШИБКА] Нет: {fn}"); input("Enter..."); sys.exit(1)
    sp = spec_from_file_location(k, p); m = module_from_spec(sp); sp.loader.exec_module(m); mods[k] = m
    print(f"  [OK] {fn}{' [!] ОБРЕЗАН' if (k == 'js3' and 'loadMain();' not in getattr(m, 'JS', '')) else ''}")

ui3, brg, xm3 = mods["ui3"], mods["brg"], mods["xm3"]
xm3.get_status()
j_ok = f"OK ({os.path.getsize(DB_PATH)//1024} КБ)" if os.path.exists(DB_PATH) else "НЕТ ([4])"
x_db = brg.get_db_path()
print(f"  [БАЗА] database.json: {j_ok} | SQLite: {'OK (' + os.path.basename(x_db) + ')' if x_db else 'НЕТ'}")
# === END BLOCK: diag ===

# === BLOCK: routes ===
_MOD_CACHE = {}
def _ld_sub(name, fn):
    fp = os.path.join(BASE, fn); mt = os.path.getmtime(fp); hit = _MOD_CACHE.get(fn)
    if hit and hit[0] == mt: return hit[1]
    sp = spec_from_file_location(name, fp); m = module_from_spec(sp); sp.loader.exec_module(m)
    _MOD_CACHE[fn] = (mt, m); return m

mrk3, ex3 = _ld_sub("mrk3", "3_marks.py"), _ld_sub("ex3", "3_srv_exit.py")

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, ctype, data, code=200):
        self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def _json(self, obj, code=200):
        self._send('application/json; charset=utf-8', json.dumps(obj, ensure_ascii=False).encode('utf-8'), code)
    def do_GET(self):
        u = urlparse(self.path); qs = parse_qs(u.query); t0 = time.time(); q = lambda k, d='': qs.get(k, [d])[0]
        try:
            if u.path == '/favicon.ico': self.send_response(204); self.end_headers()
            elif u.path == '/api/ping': ex3.touch_ping(); self._json({'ok': True})
            elif u.path == '/api/data':
                d = brg.get_enriched_payload(DB_PATH)
                print(f"  [/api/data] {len(d.get('items', []))} ({int((time.time()-t0)*1000)}ms)", flush=True); self._json(d)
            elif u.path == '/api/marks': self._json(mrk3.load_marks())
            elif u.path == '/api/saves': self._json({'items': mrk3.list_saves()})
            elif u.path.startswith('/api/steam_'):
                stm = _ld_sub("stm3_live", "3_steam.py")
                if u.path == '/api/steam_lim': self._json(stm.rate_stat())
                elif u.path == '/api/steam_revs_all': self._json(stm.get_all_cached_revs())
                elif u.path == '/api/steam_raw': self._json(stm.search_raw(q('q'), q('cc', 'RU')))
                elif u.path == '/api/steam_app': self._json(stm.app_details(q('id'), q('cc', 'RU')))
                elif u.path == '/api/steam_rev': self._json({**stm.quick_rev(q('q'), q('cc', 'RU'), q('mode', 'vis')), 'lim': stm.rate_stat()})
                elif u.path == '/api/steam_main': self._json({**stm.main_game_card(q('q'), q('cc', 'RU'), q('force') == '1'), 'lim': stm.rate_stat()})
            elif u.path == '/api/xml_st': self._json(xm3.get_status())
            elif u.path == '/api/cats':
                res = brg.api_cats(json.loads(q('path', '[]')), xm3.slice_state)
                print(f"  [/api/cats] {len(res.get('items', []))} ({int((time.time()-t0)*1000)}ms)", flush=True); self._json(res)
            elif u.path == '/api/search':
                res = brg.api_search(q('q'), json.loads(q('path', '[]')))
                print(f"  [/api/search] {len(res.get('items', []))} ({int((time.time()-t0)*1000)}ms)", flush=True); self._json(res)
            elif u.path == '/slide': self._send('text/html; charset=utf-8', brg.render_slide_page(q('hash'), q('forum'), q('title')).encode('utf-8'))
            else: self._send('text/html; charset=utf-8', _ld_sub("ui3_live", "3_ui.py").HTML.encode('utf-8'))
        except Exception as e:
            print(f"  [ERR] {u.path}: {e}", flush=True); self._json({'ok': False, 'error': str(e)}, 500)
    def do_POST(self):
        if self.path == '/api/bye': ex3.mark_bye(); self._json({'ok': True}); return
        try:
            ln = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(ln).decode('utf-8')) if ln else {}
            if self.path == '/api/shutdown': self._json({'ok': True}); threading.Thread(target=ex3.graceful_stop, args=(_MOD_CACHE, STATE_PATH, srv), daemon=True).start()
            elif self.path == '/api/js_err': print(f"  [JS ERR] {body.get('msg', '')}", flush=True); self._json({'ok': True})
            elif self.path == '/api/perf': print(f"  [TAB {body.get('tab', '?')}] {body.get('ms', 0)}ms", flush=True); self._json({'ok': True})
            elif self.path == '/api/marks': self._json({'ok': mrk3.save_marks(body)})
            elif self.path == '/api/saves':
                act = body.get('action')
                if act == 'save': self._json(mrk3.save_named(body.get('name', ''), body.get('data', {})))
                elif act == 'load': self._json(mrk3.load_named(name=body.get('name', '')))
                elif act == 'import': self._json(mrk3.load_named(raw_data=body.get('raw', {})))
                elif act == 'delete': self._json(mrk3.delete_save(body.get('name', '')))
                else: self._json({'ok': False, 'error': 'Unknown action'}, 400)
            elif self.path == '/api/xml_run': self._json({'ok': xm3.start_build(body.get('mode', 'db'), body.get('targets', []))})
            elif self.path == '/api/xml_reset': self._json({'ok': xm3.reset_xml_data()})
            else: self._json({'ok': False, 'error': 'Not found'}, 404)
        except Exception as e:
            print(f"  [POST ERR] {self.path}: {e}", flush=True); self._json({'ok': False, 'error': str(e)}, 500)

threading.Timer(0.1, lambda: ex3.watch_double_key(_MOD_CACHE, STATE_PATH, srv)).start()
# === END BLOCK: routes ===

srv = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
url = f"http://127.0.0.1:{srv.server_address[1]}/"
with open(STATE_PATH, 'w', encoding='utf-8') as f: json.dump({'pid': os.getpid(), 'url': url}, f)
print(f"\n=== ОБОЛОЧКА: {url} ===\nЗакройте окно для остановки.\n", flush=True)
threading.Timer(0.3, lambda: webbrowser.open(url)).start()
srv.serve_forever()

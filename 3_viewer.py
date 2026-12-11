# BUILD: v3.0-restore-watch-double-key-exit | DATE: 2026-12-06 09:12
# ENCODING: UTF-8 (no BOM)
# CODE: (viewer_3_v30_restores_watch_double_key_auto_exit_u8) — Restores background watch_double_key thread in 3_viewer.py so server saves cache and exits 0.5s after browser tab closes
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

_MOD_CACHE = {}
def _ld_sub(name, fn):
    fp = os.path.join(BASE, fn)
    mt = os.path.getmtime(fp)
    hit = _MOD_CACHE.get(name)
    if hit and hit[0] == mt: return hit[1]
    sp = spec_from_file_location(name, fp)
    m = module_from_spec(sp); sp.loader.exec_module(m)
    _MOD_CACHE[name] = (mt, m)
    return m

mrk3 = _ld_sub("mrk3", "3_marks.py")
ex3 = _ld_sub("ex3", "3_srv_exit.py")

def read_ver(fp):
    try:
        with open(fp, 'r', encoding='utf-8', errors='replace') as f:
            for _ in range(6):
                if m := re.search(r'#\s*BUILD:\s*([^\s|]+)', f.readline()): return m.group(1)
    except Exception as e: print(f"[DEBUG] read_ver: {e}")
    return 'без версии'

def print_diag():
    files = sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py')))
    print("\n=== ДИАГНОСТИКА МОДУЛЕЙ ОБОЛОЧКИ ===")
    for fp in files:
        fn = os.path.basename(fp)
        sz = f"{os.path.getsize(fp)/1024:.1f} КБ"
        print(f"  {fn:<20} | {sz:<8} | {read_ver(fp)}")
    print("=" * 48, flush=True)
# === END BLOCK: diag ===

# === BLOCK: routes ===
# BUILD: v3.8-mount-steam-hp-toggle-plugin | DATE: 2026-12-11 10:00
# ENCODING: UTF-8 (no BOM)
# CODE: (viewer_3_v38_mounts_steam_hp_toggle_plugin_u8) — Adds /api/steam_bg_toggle route and injects JS_PLUGIN from sys-modules/steam/hp_toggle.py into served HTML

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, ctype, data, code=200):
        try:
            self.send_response(code); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(data)))
            self.end_headers(); self.wfile.write(data)
        except Exception: pass
    def _json(self, obj, code=200):
        self._send('application/json; charset=utf-8', json.dumps(obj, ensure_ascii=False).encode('utf-8'), code)
    def do_GET(self):
        u = urlparse(self.path); qs = parse_qs(u.query); t0 = time.time(); q = lambda k, d='': qs.get(k, [d])[0]
        try:
            if u.path == '/favicon.ico': self.send_response(204); self.end_headers()
            elif u.path == '/api/ping': self._json({'ok': True})
            elif u.path == '/api/data':
                d = _ld_sub("brg3", "3_bridge.py").get_enriched_payload(DB_PATH)
                print(f"  [/api/data] {len(d.get('items', []))} ({int((time.time()-t0)*1000)}ms)", flush=True); self._json(d)
            elif u.path == '/api/marks': self._json(mrk3.load_marks())
            elif u.path == '/api/saves': self._json({'items': mrk3.list_saves()})
            elif u.path == '/api/preview': self._json(_ld_sub("prv3", "3_preview.py").get_preview(_ld_sub("stm3_live", "3_steam.py"), _ld_sub("brg3", "3_bridge.py"), q('q'), q('hash'), q('forum'), q('title')))
            elif u.path.startswith('/api/steam_'):
                stm = _ld_sub("stm3_live", "3_steam.py")
                if u.path == '/api/steam_lim': self._json(stm.rate_stat())
                elif u.path == '/api/steam_bg_toggle':
                    hp_m = _ld_sub("hp_tgl3", os.path.join("sys-modules", "steam", "hp_toggle.py"))
                    self._json({'ok': True, 'paused': hp_m.is_paused()} if q('peek') == '1' else hp_m.set_paused())
                elif u.path == '/api/steam_revs_all': self._json(stm.get_all_cached_revs())
                elif u.path == '/api/steam_purge': self._json(stm.purge_revs(q('kind', 'red')))
                elif u.path == '/api/steam_raw': self._json(stm.search_raw(q('q'), q('cc', 'RU'), q('force') == '1'))
                elif u.path == '/api/steam_app': self._json(stm.app_details(q('id'), q('cc', 'RU')))
                elif u.path == '/api/steam_rev': self._json({**stm.quick_rev(q('q'), q('cc', 'RU'), q('mode', 'vis')), 'lim': stm.rate_stat()})
                elif u.path == '/api/steam_main': self._json({**stm.main_game_card(q('q'), q('cc', 'RU'), q('force') == '1', q('pin_id')), 'lim': stm.rate_stat()})
            elif u.path == '/api/xml_st': self._json(_ld_sub("xm3", "3_xml_mgr.py").get_status())
            elif u.path == '/api/cats':
                xm = _ld_sub("xm3", "3_xml_mgr.py")
                self._json(_ld_sub("brg3", "3_bridge.py").api_cats(json.loads(q('path', '[]')), xm.slice_state))
            elif u.path == '/api/search': self._json(_ld_sub("brg3", "3_bridge.py").api_search(q('q'), json.loads(q('path', '[]'))))
            elif u.path == '/slide': self._send('text/html; charset=utf-8', _ld_sub("brg3", "3_bridge.py").render_slide_page(DB_PATH, q('hash'), q('forum'), q('title')).encode('utf-8'))
            else:
                html = _ld_sub("ui3", "3_ui.py").HTML
                try:
                    hp_js = _ld_sub("hp_tgl3", os.path.join("sys-modules", "steam", "hp_toggle.py")).JS_PLUGIN
                    html = html.replace('</body>', f'<script>{hp_js}</script></body>') if '</body>' in html else (html + f'<script>{hp_js}</script>')
                except Exception: pass
                self._send('text/html; charset=utf-8', html.encode('utf-8'))
        except Exception as e: self._json({'error': str(e)}, 500)
    def do_POST(self):
        u = urlparse(self.path); ln = int(self.headers.get('Content-Length', 0)); body = self.rfile.read(ln) if ln else b'{}'
        try:
            d = json.loads(body.decode('utf-8')) if body else {}
            if u.path == '/api/marks': mrk3.save_marks(d); self._json({'ok': True})
            elif u.path == '/api/save_as': mrk3.save_named(d.get('name', ''), d.get('data', {})); self._json({'ok': True})
            elif u.path == '/api/load_save': self._json({'ok': True, 'data': mrk3.load_named(d.get('name', ''))})
            elif u.path == '/api/preview': self._json(_ld_sub("prv3", "3_preview.py").get_preview(_ld_sub("stm3_live", "3_steam.py"), _ld_sub("brg3", "3_bridge.py"), d.get('q', ''), items=d.get('items')))
            elif u.path == '/api/steam_bg_q':
                sd3 = _ld_sub("sd3_bg", "3_steam_dict.py")
                self._json(sd3.set_bg_queue(d.get('items'), d.get('sort_by', 'seeds'), d.get('sort_dir', -1)))
            elif u.path == '/api/steam_purge':
                stm = _ld_sub("stm3_live", "3_steam.py"); nks = set(d.get('nks') or [])
                with stm._LOCK:
                    stm._c_get('_init'); rm = 0
                    for nk in nks:
                        if not nk or stm._MEM.get('pin:' + nk): continue
                        if stm._MEM.pop('rv:' + nk, None) is not None: rm += 1
                        for sk in [x for x in stm._MEM if x.startswith(('m:', 's:')) and x.endswith(':' + nk)]: stm._MEM.pop(sk, None)
                    if rm: stm.flush_all(True)
                self._json({'ok': True, 'cnt': rm})
            elif u.path == '/api/xml_run': _ld_sub("xm3", "3_xml_mgr.py").start_build(d.get('mode', ''), d.get('targets', [])); self._json({'ok': True})
            elif u.path == '/api/xml_reset': _ld_sub("xm3", "3_xml_mgr.py").reset_xml_data(); self._json({'ok': True})
            elif u.path == '/api/perf': print(f"  [TAB {d.get('tab')}] {d.get('ms')}ms", flush=True); self._json({'ok': True})
            elif u.path == '/api/js_err': print(f"\033[91m  [JS ERR] {d.get('msg')}\033[0m", flush=True); self._json({'ok': True})
            elif u.path == '/api/bye': self._json({'ok': True})
            elif u.path == '/api/shutdown': self._json({'ok': True}); threading.Thread(target=lambda: ex3.graceful_stop(_MOD_CACHE, STATE_PATH, srv), daemon=True).start()
            else: self._json({'error': '404'}, 404)
        except Exception as e: self._json({'error': str(e)}, 500)
# === END BLOCK: routes ===

print_diag()
srv = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
url = f"http://127.0.0.1:{srv.server_address[1]}/"
with open(STATE_PATH, 'w', encoding='utf-8') as f: json.dump({'pid': os.getpid(), 'url': url}, f)
print(f"\n=== ОБОЛОЧКА: {url} ===", flush=True)
threading.Thread(target=ex3.watch_double_key, args=(_MOD_CACHE, STATE_PATH, srv), daemon=True).start()
threading.Timer(0.3, lambda: webbrowser.open(url)).start()
srv.serve_forever()

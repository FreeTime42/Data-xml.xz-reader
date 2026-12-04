# -*- coding: utf-8 -*-
# TARGET: 3_viewer.py
# BUILD: v2.7-local-data-paths | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (viewer_3_v27_uses_ignored_local_data_dir_u8) — Points viewer server DB_PATH and STATE_PATH to ignored local_data/data
import glob, json, os, re, sys, threading, time, traceback, urllib.parse, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.util import spec_from_file_location, module_from_spec
from urllib.parse import parse_qs, urlparse

if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, 'local_data', 'data')
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, 'database.json')
STATE_PATH = os.path.join(DATA_DIR, '_viewer.json')

def read_build_ver(fpath):
    try:
        with open(fpath, 'r', encoding='utf-8', errors='replace') as f:
            for _ in range(6):
                if m := re.search(r'#\s*BUILD:\s*([^\s|]+)', f.readline()): return m.group(1)
    except Exception: pass
    return 'без версии'

print("=== ДИАГНОСТИКА ВЕРСИЙ И МОДУЛЕЙ ПРОЕКТА ===")
for p in sorted(glob.glob(os.path.join(BASE, '*.py'))):
    fn = os.path.basename(p)
    print(f"  {fn.ljust(18)} | {read_build_ver(p).ljust(28)} | {os.path.getsize(p)/1024:4.1f} КБ")

print("\n--- Проверка модулей веб-оболочки ---")
mods = {}
for key, fn in [("css3", "3_ui_css.py"), ("js3", "3_ui_js.py"), ("ui3", "3_ui.py"), ("brg", "3_bridge.py"), ("xm3", "3_xml_mgr.py")]:
    p = os.path.join(BASE, fn)
    if not os.path.exists(p): print(f"  [ОШИБКА] Не найден файл: {fn}"); input("Enter..."); sys.exit(1)
    sp = spec_from_file_location(key, p); m = module_from_spec(sp); sp.loader.exec_module(m); mods[key] = m
    warn = " [!] ОБРЕЗАН КОД" if (key == "js3" and "loadMain();" not in getattr(m, "JS", "")) else ""
    print(f"  [OK] {fn}{warn}")

ui3, brg, xm3 = mods["ui3"], mods["brg"], mods["xm3"]
xm3.get_status()
j_ok = f"OK ({os.path.getsize(DB_PATH)//1024} КБ)" if os.path.exists(DB_PATH) else "НЕТ (выполните [4])"
x_db = brg.get_db_path()
print(f"  [БАЗА] local_data/data/database.json: {j_ok} | SQLite XML: {'OK (' + os.path.basename(x_db) + ')' if x_db else 'НЕТ'}")

# === BLOCK: routes ===
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _send(self, ctype, data):
        self.send_response(200); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
    def _json(self, obj):
        self._send('application/json; charset=utf-8', json.dumps(obj, ensure_ascii=False).encode('utf-8'))
    def do_GET(self):
        u = urlparse(self.path); qs = parse_qs(u.query); t0 = time.time()
        try:
            if u.path == '/api/data':
                d = brg.get_enriched_payload(DB_PATH)
                print(f"  [/api/data] Записей: {len(d.get('items', []))} за {int((time.time()-t0)*1000)} мс", flush=True)
                self._json(d)
            elif u.path == '/api/xml_st': self._json(xm3.get_status())
            elif u.path == '/api/cats': self._json(brg.api_cats(json.loads(qs.get('path', ['[]'])[0]), xm3.slice_state))
            elif u.path == '/api/search': self._json(brg.api_search(qs.get('q', [''])[0], json.loads(qs.get('path', ['[]'])[0])))
            elif u.path == '/api/steam_cover':
                q_raw = qs.get('q', [''])[0].strip()
                q_clean = re.split(r'\s*(?:/|\+|complete|collection|goty|gold|edition|антология|сборник)\b', q_raw, maxsplit=1, flags=re.I)[0].strip()
                img = ''
                if q_clean:
                    try:
                        su = 'https://steampowered.com?' + urllib.parse.urlencode({'term': q_clean[:60], 'l': 'english', 'cc': 'US'})
                        with urllib.request.urlopen(urllib.request.Request(su, headers={'User-Agent': 'Mozilla/5.0'}), timeout=4) as r:
                            raw_b = r.read().decode('utf-8', errors='ignore').strip()
                            if raw_b.startswith('{'):
                                it = json.loads(raw_b).get('items', [])
                                if it: img = f"https://steamstatic.com{it[0]['id']}/library_600x900.jpg"
                    except Exception: pass
                self._json({'img': img})
            elif u.path == '/slide': self._send('text/html; charset=utf-8', brg.render_slide_page(qs.get('hash', [''])[0], qs.get('forum', [''])[0], qs.get('title', [''])[0]).encode('utf-8'))
            else: self._send('text/html; charset=utf-8', ui3.HTML.encode('utf-8'))
        except Exception as e:
            print(f"  [ОШИБКА] {u.path}: {e}", flush=True); traceback.print_exc()
    def do_POST(self):
        ln = int(self.headers.get('Content-Length', 0))
        body = json.loads(self.rfile.read(ln).decode('utf-8')) if ln else {}
        if self.path == '/api/js_err': print(f"  [JS ОШИБКА] {body.get('msg', '')}", flush=True); self._json({'ok': True})
        elif self.path == '/api/xml_run': self._json({'ok': xm3.start_build(body.get('mode', 'db'), body.get('targets', []))})
        elif self.path == '/api/xml_reset': self._json({'ok': xm3.reset_xml_data()})
# === END BLOCK: routes ===

srv = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
url = f"http://127.0.0.1:{srv.server_address[1]}/"
open(STATE_PATH, 'w', encoding='utf-8').write(json.dumps({'pid': os.getpid(), 'url': url}))
print(f"\n=== ОБОЛОЧКА ЗАПУЩЕНА: {url} ===\nЗакройте это окно, чтобы остановить сервер.\n", flush=True)
threading.Timer(0.3, lambda: webbrowser.open(url)).start()
srv.serve_forever()

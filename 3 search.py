# -*- coding: utf-8 -*-
# TARGET: 3 search.py
# BUILD: v5.7-web-slide-link | DATE: 2026-12-03 15:40 | ENCODING: UTF-8 (no BOM)
# CODE: (web_ui_3search_v57_compact_link_to_4slide_new_tab_u8) — Compact <5.8KB Web UI + 'Info' link opening 4 slide.py in new tab
import sys, traceback
try:
    import glob, importlib.util, json, os, re, sqlite3, threading, time, webbrowser
    from datetime import datetime
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, urlparse

    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    BASE = os.path.dirname(os.path.abspath(__file__))
    DATA = os.path.join(BASE, 'data'); LOG = os.path.join(DATA, 'log.txt')
    os.makedirs(DATA, exist_ok=True)

    dbs = glob.glob(os.path.join(DATA, '*.db'))
    if not dbs: input(f"Нет базы .db в {DATA}. Enter..."); sys.exit()
    DB_PATH = max(dbs, key=os.path.getmtime)

    def get_hist():
        if not os.path.exists(LOG): return []
        with open(LOG, 'r', encoding='utf-8', errors='replace') as f:
            return [l.split(" | ", 1)[1].strip() for l in f if " | " in l and l.split(" | ", 1)[1].strip()][-5:][::-1]

    def save_log(q):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        lines = [l.strip() for l in open(LOG, 'r', encoding='utf-8', errors='replace') if " | " in l and l.split(" | ", 1)[1].strip().lower() != q.lower()] if os.path.exists(LOG) else []
        lines.append(f"{now} | {q}")
        with open(LOG, 'w', encoding='utf-8') as f: f.write("\n".join(lines) + "\n"); f.flush()

    def norm_text(s): return re.sub(r'[^\w]+', ' ', (s or '').lower()).replace('_', ' ')

    def call_slide(h, forum, title):
        sp = os.path.join(BASE, '4 slide.py')
        if not os.path.exists(sp): return "<h3>Файл '4 slide.py' не найден.</h3>"
        spec = importlib.util.spec_from_file_location("slide_mod", sp)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        return mod.render_slide(h, forum, title)

    conn = sqlite3.connect(DB_PATH); cur = conn.cursor()
    cur.execute("SELECT forum, COUNT(*) FROM torrents GROUP BY forum")
    ALL_FORUMS = cur.fetchall(); conn.close()

    HTML = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>RuTracker Search</title>
<style>body{font-family:system-ui,sans-serif;background:#121212;color:#e0e0e0;max-width:1100px;margin:0 auto;padding:16px}.box{background:#1e1e1e;padding:14px;border-radius:8px;margin-bottom:12px;border:1px solid #333}.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}input{flex:1;padding:10px;font-size:15px;border-radius:6px;border:1px solid #444;background:#2a2a2a;color:#fff;min-width:220px}button{padding:9px 14px;font-size:14px;border-radius:6px;border:none;cursor:pointer;background:#2b6cb0;color:#fff;font-weight:600}.cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px;margin-top:10px}.cat{background:#262626;padding:8px 10px;border-radius:6px;cursor:pointer;display:flex;justify-content:space-between;border:1px solid #333;font-size:13px}.cat:hover{background:#2d3748}.cat-active{background:#1e3a5f;border-color:#3182ce}.cnt{color:#90cdf4;font-size:12px}.chip{background:#2d3748;padding:3px 9px;border-radius:12px;font-size:12px;cursor:pointer}.item{background:#1e1e1e;padding:10px 14px;border-radius:6px;margin-bottom:6px;border:1px solid #2d2d2d;display:flex;justify-content:space-between;align-items:center;gap:12px}.title{font-size:14px;font-weight:600;color:#fff}.meta{font-size:12px;color:#a0aec0}.acts{display:flex;gap:6px;flex-shrink:0}.btn-i{background:#2d3748;text-decoration:none;color:#cbd5e0;padding:7px 12px;border-radius:5px;font-size:13px}.btn-i:hover{background:#4a5568}.dl{background:#2f855a;text-decoration:none;color:#fff;padding:7px 12px;border-radius:5px;font-size:13px;font-weight:600}</style></head><body>
<div class="box"><div class="row" style="margin-bottom:8px"><button id="backBtn" onclick="goBack()" style="display:none;background:#4a5568">Назад</button><strong id="crumb" style="color:#90cdf4">Все категории</strong></div><div class="cats" id="cats"></div></div>
<div class="box"><div class="row"><input id="q" placeholder="Слова через пробел в любом порядке..." autofocus onkeydown="if(event.key==='Enter')doSearch()"><button onclick="doSearch()">Найти</button></div><div class="row" id="hist" style="margin-top:8px"></div></div>
<div id="stat" style="margin-bottom:8px;color:#a0aec0;font-size:13px"></div><div id="res"></div>
<script>let path=[],hitCats=new Set();
async function loadCats(){const r=await fetch('/api/cats?path='+encodeURIComponent(JSON.stringify(path)));const d=await r.json();document.getElementById('backBtn').style.display=path.length?'inline-block':'none';document.getElementById('crumb').textContent=path.length?path.join(' > '):'Все категории';const b=document.getElementById('cats');b.innerHTML='';d.items.forEach(it=>{const e=document.createElement('div');e.className='cat'+(hitCats.has(it.name)?' cat-active':'');e.innerHTML=`<span>${it.name}</span><span class="cnt">${it.count.toLocaleString()}</span>`;e.onclick=()=>{path.push(it.name);loadCats()};b.appendChild(e)})}
function goBack(){if(path.length){path.pop();loadCats()}}
async function loadHist(){const r=await fetch('/api/hist');const h=await r.json();const b=document.getElementById('hist');b.innerHTML=h.length?'<span style="font-size:12px;color:#718096">Недавние:</span>':'';h.forEach(q=>{const s=document.createElement('span');s.className='chip';s.textContent=q;s.onclick=()=>{document.getElementById('q').value=q;doSearch()};b.appendChild(s)})}
async function doSearch(){const q=document.getElementById('q').value.trim();if(!q)return;document.getElementById('stat').textContent='Поиск...';const r=await fetch(`/api/search?q=${encodeURIComponent(q)}&path=${encodeURIComponent(JSON.stringify(path))}`);const d=await r.json();loadHist();hitCats=new Set(d.hit_cats||[]);loadCats();document.getElementById('stat').textContent=`Найдено: ${d.rows.length} за ${d.ms} мс`;const res=document.getElementById('res');res.innerHTML='';d.rows.forEach(x=>{const div=document.createElement('div');div.className='item';const iu=`/slide?hash=${encodeURIComponent(x.hash)}&forum=${encodeURIComponent(x.forum)}&title=${encodeURIComponent(x.title)}`;div.innerHTML=`<div><div class="title">${x.title}</div><div class="meta">${x.size} - ${x.forum}</div></div><div class="acts"><a class="btn-i" href="${iu}" target="_blank">Info</a><a class="dl" href="magnet:?xt=urn:btih:${x.hash}&tr=http://retracker.local">Magnet</a></div>`;res.appendChild(div)})}
loadCats();loadHist();</script></body></html>"""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def send_html(self, s):
            b = s.encode('utf-8'); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def send_json(self, obj):
            data = json.dumps(obj, ensure_ascii=False).encode('utf-8')
            self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
        def do_GET(self):
            u = urlparse(self.path); qs = parse_qs(u.query)
            if u.path == '/': self.send_html(HTML)
            elif u.path == '/slide': self.send_html(call_slide(qs.get('hash', [''])[0], qs.get('forum', [''])[0], qs.get('title', [''])[0]))
            elif u.path == '/api/cats':
                path = json.loads(qs.get('path', ['[]'])[0]); d = len(path); counts = {}
                for f_str, cnt in ALL_FORUMS:
                    fp = [p.strip() for p in f_str.split(' - ') if p.strip()]
                    if fp[:d] == path and len(fp) > d: counts[fp[d]] = counts.get(fp[d], 0) + cnt
                self.send_json({'items': [{'name': k, 'count': v} for k, v in sorted(counts.items(), key=lambda x: x[1], reverse=True)]})
            elif u.path == '/api/hist': self.send_json(get_hist())
            elif u.path == '/api/search':
                q = qs.get('q', [''])[0].strip(); path = json.loads(qs.get('path', ['[]'])[0])
                words = [w for w in norm_text(q).split() if w]
                if not words: self.send_json({'rows': [], 'ms': 0, 'hit_cats': []}); return
                save_log(q); t0 = time.time(); anchor = max(words, key=len)
                conds, params = ["title_lower LIKE ?"], [f"%{anchor}%"]
                if path:
                    conds.append("main_cat = ?"); params.append(path[0])
                    if len(path) > 1: px = " - ".join(path); conds.append("(forum = ? OR forum LIKE ?)"); params.extend([px, f"{px} - %"])
                c = sqlite3.connect(DB_PATH); cur = c.cursor()
                cur.execute(f"SELECT title, forum, size, hash FROM torrents WHERE {' AND '.join(conds)}", params)
                rows, hit_cats = [], set()
                for r in cur:
                    if all(w in norm_text(r[0]) for w in words):
                        for p in (r[1] or '').split(' - '):
                            if p.strip(): hit_cats.add(p.strip())
                        rows.append({'title': r[0], 'forum': r[1], 'size': f"{r[2]/(1024**3):.2f} ГБ" if r[2] else "0 ГБ", 'hash': r[3]})
                        if len(rows) >= 500: break
                c.close(); self.send_json({'rows': rows, 'ms': int((time.time() - t0) * 1000), 'hit_cats': list(hit_cats)})

    srv = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    url = f"http://127.0.0.1:{srv.server_port}/"
    print(f"База: data\\{os.path.basename(DB_PATH)}\nВеб-поисковик запущен: {url}")
    threading.Timer(0.3, lambda: webbrowser.open(url)).start()
    srv.serve_forever()
except Exception:
    print("\n" + "!" * 50); traceback.print_exc(); print("!" * 50)


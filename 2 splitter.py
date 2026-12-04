# -*- coding: utf-8 -*-
# TARGET: 2 splitter.py
# BUILD: v4.8.1-web-splitter | DATE: 2026-12-03 16:04 | ENCODING: UTF-8 (no BOM)
# CODE: (web_mgr_2splitter_v481_plus_check_icons_u8) — Replaces circles with clear '+' (unsliced) and '✓' (sliced) indicators
import sys, traceback
try:
    import glob, json, os, re, sqlite3, subprocess, threading, webbrowser
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import parse_qs, urlparse

    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    BASE = os.path.dirname(os.path.abspath(__file__))
    DATA = os.path.join(BASE, 'data'); OUT_ARC = os.path.join(DATA, 'archives')
    STATE_F = os.path.join(DATA, 'db_state.json'); STAT_F = os.path.join(DATA, 'split_stat.json'); WORK_F = os.path.join(BASE, '2_data1.py')
    os.makedirs(DATA, exist_ok=True); os.makedirs(OUT_ARC, exist_ok=True)

    xzs = glob.glob(os.path.join(BASE, '*.xml.xz')) + glob.glob(os.path.join(DATA, '*.xml.xz'))
    ARC = max(xzs, key=os.path.getmtime) if xzs else ""
    ARC_NAME = os.path.basename(ARC) if ARC else "Не найден"

    def rj(p):
        try: return json.load(open(p, 'r', encoding='utf-8')) if os.path.exists(p) else {}
        except Exception: return {}

    def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or "NoCat"

    def is_sl(pl):
        if not pl: return False
        cp = [cfn(p) for p in pl]; pd = os.path.join(OUT_ARC, *cp)
        pf = os.path.join(OUT_ARC, *cp[:-1], f"{cp[-1]}.xml.xz") if len(cp) > 1 else os.path.join(OUT_ARC, cp[0], f"{cp[0]}.xml.xz")
        return os.path.exists(pf) or (os.path.isdir(pd) and any(fs for _, _, fs in os.walk(pd)))

    dbs = glob.glob(os.path.join(DATA, '*.db'))
    ALL_FORUMS = []
    if dbs:
        c = sqlite3.connect(max(dbs, key=os.path.getmtime)); cur = c.cursor()
        cur.execute("SELECT forum, COUNT(*) FROM torrents GROUP BY forum"); ALL_FORUMS = cur.fetchall(); c.close()

    HTML = """<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Splitter Manager</title>
<style>body{font-family:system-ui,sans-serif;background:#121212;color:#e0e0e0;max-width:1100px;margin:0 auto;padding:16px}.box{background:#1e1e1e;padding:15px;border-radius:8px;margin-bottom:12px;border:1px solid #333}.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:space-between}button{padding:8px 13px;font-size:13px;border-radius:6px;border:none;cursor:pointer;background:#2b6cb0;color:#fff;font-weight:600}button:disabled{opacity:0.4}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px;margin-top:12px}.cat{background:#262626;padding:9px 11px;border-radius:6px;display:flex;justify-content:space-between;align-items:center;border:1px solid #333;font-size:13px}.ok{border-color:#2f855a;background:#1c3326}.cl{display:flex;align-items:center;gap:8px;cursor:pointer;flex:1;margin-left:6px}.pbar{height:8px;background:#2d3748;border-radius:4px;overflow:hidden;margin-top:10px}.pf{height:100%;background:#38a169;width:0%;transition:0.3s}.chip{background:#2d3748;padding:4px 10px;border-radius:12px;font-size:12px;cursor:pointer}</style></head><body>
<div class="box"><div class="row"><strong id="st" style="color:#90cdf4;font-size:14px"></strong><div class="row"><button style="background:#b7791f" id="b1" onclick="run('db',1,1)">Обновить БД поиска</button><button id="b2" onclick="run('arc',1,1)">Нарезать ВСЁ</button></div></div><div class="pbar"><div class="pf" id="pf"></div></div><div id="pm" style="font-size:12px;color:#a0aec0;margin-top:6px"></div></div>
<div class="box"><div class="row"><strong style="color:#90cdf4">Выбрано для 1 прогона (<span id="sc">0</span>):</strong><div class="row"><button style="background:#4a5568" onclick="sel.clear();rSel();load()">Очистить</button><button style="background:#2f855a" id="b3" onclick="run('arc',1,0)">Нарезать выбранное (быстро)</button><button style="background:#2f855a" id="b4" onclick="run('arc',6,0)">Плотно</button></div></div><div id="ch" style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px"></div></div>
<div class="box"><div class="row"><div><button id="bk" onclick="if(path.length){path.pop();load()}" style="display:none;background:#4a5568;margin-right:8px">Назад</button><strong id="cr" style="color:#90cdf4">Все категории</strong></div><button style="background:#2d3748" onclick="cur.forEach(i=>{let a=[...path,i.name];sel.set(JSON.stringify(a),a)});rSel();load()">Выбрать все в разделе</button></div><div class="grid" id="cs"></div></div>
<script>let path=[],sel=new Map(),cur=[];
function rSel(){document.getElementById('sc').textContent=sel.size;let c=document.getElementById('ch');c.innerHTML='';sel.forEach((a,k)=>{let s=document.createElement('span');s.className='chip';s.textContent=a.join(' > ')+' x';s.onclick=()=>{sel.delete(k);rSel();load()};c.appendChild(s)})}
function tog(a){let k=JSON.stringify(a);sel.has(k)?sel.delete(k):sel.set(k,a);rSel()}
async function load(){let r=await fetch('/api/cats?path='+encodeURIComponent(JSON.stringify(path))),d=await r.json();cur=d.items;document.getElementById('bk').style.display=path.length?'inline-block':'none';document.getElementById('cr').textContent=path.length?path.join(' > '):'Все категории';let b=document.getElementById('cs');b.innerHTML='';d.items.forEach(it=>{let f=[...path,it.name],k=JSON.stringify(f),e=document.createElement('div');e.className='cat'+(it.sliced?' ok':'');let ic=it.sliced?'<b style="color:#48bb78">✓</b>':'<b style="color:#63b3ed">+</b>';e.innerHTML=`<input type="checkbox" ${sel.has(k)?'checked':''} onchange='tog(${k})'><div class="cl" onclick='path.push(${JSON.stringify(it.name)});load()'><span>${ic} ${it.name}</span><span style="color:#90cdf4;font-size:12px">${it.count.toLocaleString()}</span></div>`;b.appendChild(e)})}
async function run(mode,preset,all){let targets=all?[]:Array.from(sel.values());if(mode==='arc'&&!all&&!targets.length)return alert('Отметьте разделы галочками!');await fetch('/api/run',{method:'POST',body:JSON.stringify({mode,targets,preset})});poll()}
async function poll(){let r=await fetch('/api/st'),d=await r.json();document.getElementById('st').textContent=`Дамп: ${d.arc} | БД поиска: ${d.db?'ОК':'Нет'} | Нарезано файлов: ${d.ac}`;document.getElementById('pf').style.width=d.pct+'%';document.getElementById('pm').textContent=d.msg;['b1','b2','b3','b4'].forEach(i=>document.getElementById(i).disabled=d.busy);if(d.busy)setTimeout(poll,600);else load()}
load();poll();</script></body></html>"""

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def sjson(self, o):
            b = json.dumps(o, ensure_ascii=False).encode('utf-8')
            self.send_response(200); self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            u = urlparse(self.path); qs = parse_qs(u.query)
            if u.path == '/':
                b = HTML.encode('utf-8'); self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
            elif u.path == '/api/cats':
                path = json.loads(qs.get('path', ['[]'])[0]); d = len(path); cnts = {}
                for fs, c in ALL_FORUMS:
                    fp = [p.strip() for p in fs.split(' - ') if p.strip()]
                    if fp[:d] == path and len(fp) > d: cnts[fp[d]] = cnts.get(fp[d], 0) + c
                self.sjson({'items': [{'name': k, 'count': v, 'sliced': is_sl(path + [k])} for k, v in sorted(cnts.items(), key=lambda x: x[1], reverse=True)]})
            elif u.path == '/api/st':
                st = rj(STATE_F); sp = rj(STAT_F); dbs = glob.glob(os.path.join(DATA, '*.db'))
                ac = sum(len(fs) for _, _, fs in os.walk(OUT_ARC))
                self.sjson({'busy': sp.get('busy', False), 'pct': sp.get('pct', 0), 'msg': sp.get('msg', 'Готов'), 'arc': ARC_NAME, 'db': st.get('search_db_dump') == ARC_NAME and bool(dbs), 'ac': ac})
        def do_POST(self):
            if self.path == '/api/run' and not rj(STAT_F).get('busy'):
                if not os.path.exists(WORK_F):
                    self.sjson({'ok': False}); return
                ln = int(self.headers.get('Content-Length', 0)); body = json.loads(self.rfile.read(ln).decode('utf-8'))
                cfg_f = os.path.join(DATA, '_cfg.json')
                open(cfg_f, 'w', encoding='utf-8').write(json.dumps({'arc': ARC, 'data': DATA, 'out_a': OUT_ARC, 'st_f': STATE_F, 'sp_f': STAT_F, **body}))
                open(STAT_F, 'w', encoding='utf-8').write(json.dumps({'busy': True, 'pct': 0, 'msg': 'Запуск 2_data1.py...'}))
                subprocess.Popen([sys.executable, WORK_F, cfg_f])
                self.sjson({'ok': True})

    srv = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    url = f"http://127.0.0.1:{srv.server_port}/"
    print(f"Менеджер баз: {url}")
    threading.Timer(0.3, lambda: webbrowser.open(url)).start()
    srv.serve_forever()
except Exception:
    print("\n" + "!" * 50); traceback.print_exc(); print("!" * 50)
    input("\nНажмите Enter...")


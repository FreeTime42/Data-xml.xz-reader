# -*- coding: utf-8 -*-
# TARGET: 3_bridge.py
# BUILD: v1.7-fixed-getmtime-blocks | DATE: 2026-12-04 20:05 | ENCODING: UTF-8 (no BOM)
# CODE: (brg_3bridge_v17_fix_getmtime_and_add_blocks_u8) — Fixes os.path.getmtime typo and splits file into named blocks
import glob, html, json, lzma, os, re, sqlite3, time

BASE = os.path.dirname(os.path.abspath(__file__))
XML_DIR = os.path.join(BASE, 'xml')
ARC_DIR = os.path.join(XML_DIR, 'archives')
_CAT_CACHE = {'key': None, 'rows': []}
_DATA_CACHE = {'key': None, 'payload': None}

# === BLOCK: helpers ===
XML_DIR = os.path.join(BASE, 'local_data', 'xml')
ARC_DIR = os.path.join(XML_DIR, 'archives')

def get_db_path():
    dbs = glob.glob(os.path.join(XML_DIR, '*.db')) + glob.glob(os.path.join(BASE, 'local_data', 'data', '*.db'))
    return max(dbs, key=os.path.getmtime) if dbs else ''

def norm_core(s):
    s = re.sub(r'^[^A-Za-zА-Яа-яЁё0-9\[(]+', '', s or '')
    s = re.split(r'\s*(?:\[P\]|\[L\]|\[RUS|\[ENG|\(\d{4})', s, maxsplit=1)[0]
    return re.sub(r'[^a-zа-яё0-9]+', ' ', re.sub(r'\[[^\]]+\]', ' ', s).lower()).strip()

def norm_words(s): return re.sub(r'[^\w]+', ' ', (s or '').lower()).replace('_', ' ')
def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'

def arc_path_for(forum):
    ps = [cfn(p) for p in (forum or '').split(' - ') if p.strip()] or ['NoCat']
    sd = os.path.join(ARC_DIR, ps[0]) if len(ps) == 1 else os.path.join(ARC_DIR, *ps[:-1])
    return os.path.join(sd, f"{ps[-1]}.xml.xz")

def get_forum_rows(dbp):
    key = (dbp, os.path.getmtime(dbp))
    if _CAT_CACHE['key'] == key: return _CAT_CACHE['rows']
    c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
    cur.execute("SELECT forum, COUNT(*) FROM torrents GROUP BY forum")
    rows = [([p.strip() for p in (fs or '').split(' - ') if p.strip()], cnt) for fs, cnt in cur]
    c.close()
    _CAT_CACHE['key'], _CAT_CACHE['rows'] = key, rows
    return rows
# === END BLOCK: helpers ===

# === BLOCK: enrich ===
def get_enriched_payload(json_path):
    dbp = get_db_path()
    j_mt = os.path.getmtime(json_path) if os.path.exists(json_path) else 0
    d_mt = os.path.getmtime(dbp) if (dbp and os.path.exists(dbp)) else 0
    ac_cnt = sum(len(fs) for _, _, fs in os.walk(ARC_DIR)) if os.path.isdir(ARC_DIR) else 0
    key = (json_path, j_mt, dbp, d_mt, ac_cnt)
    if _DATA_CACHE['key'] == key and _DATA_CACHE['payload'] is not None: return _DATA_CACHE['payload']
    d = json.load(open(json_path, 'r', encoding='utf-8')) if j_mt else {'items': []}
    items = d.get('items', []); d['has_db'] = bool(d_mt)
    if d_mt and items:
        idx, arc_ok = {}, {}
        try:
            c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
            cur.execute("SELECT title, size, hash, forum FROM torrents WHERE main_cat = 'Игры'")
            rows = cur.fetchall() or cur.execute("SELECT title, size, hash, forum FROM torrents WHERE main_cat LIKE '%Игр%'").fetchall()
            for t, sz, h, fm in rows:
                k = norm_core(t)
                if k: idx.setdefault(k, []).append((sz or 0, h, fm, t))
            c.close()
            for it in items:
                k = norm_core(it.get('full_title', '')) or norm_core(it.get('name', ''))
                if cands := idx.get(k):
                    best = min(cands, key=lambda r: abs(r[0] - it.get('size_mb', 0) * 1048576))
                    fm = best[2]
                    if fm not in arc_ok: arc_ok[fm] = os.path.exists(arc_path_for(fm))
                    it['hash'], it['db_forum'], it['db_title'], it['info_ready'] = best[1], fm, best[3], arc_ok[fm]
        except Exception: pass
    _DATA_CACHE['key'], _DATA_CACHE['payload'] = key, d
    return d
# === END BLOCK: enrich ===

# === BLOCK: slide ===
import urllib.parse

def linkify(raw_txt):
    saved = []
    def _save_bb(m):
        u, lbl = m.group(1).strip(), re.sub(r'\[/?[^\]]+\]', '', m.group(2)).strip()
        if not u.startswith(('http://', 'https://')): return lbl
        saved.append(f'<a href="{html.escape(u)}" target="_blank" title="{html.escape(u)}" style="color:#63b3ed;text-decoration:none;border-bottom:1px dashed #4299e1">{html.escape(lbl or u)}</a>')
        return f"__LNK{len(saved)-1}__"
    s = re.sub(r'\[/?[a-z*]+(?:=[^\]]*)?\]', '', re.sub(r'\[url=([^\]]+)\](.*?)\[/url\]', _save_bb, raw_txt, flags=re.I | re.S), flags=re.I)
    def _auto_url(m):
        u = html.unescape(m.group(0))
        dec = urllib.parse.unquote(u).replace('https://', '').replace('http://', '')
        return f'<a href="{html.escape(u)}" target="_blank" title="{html.escape(u)}" style="color:#63b3ed;text-decoration:none;border-bottom:1px dashed #4299e1">{html.escape((dec[:55] + "…") if len(dec) > 58 else dec)} ↗</a>'
    esc = re.sub(r'https?://[^\s<>"\'\]]+', _auto_url, html.escape(s))
    for i, a_html in enumerate(saved): esc = esc.replace(f"__LNK{i}__", a_html)
    return esc

def extract_all_images(raw_txt):
    urls = re.findall(r'\[img(?:=[^\]]*)?\]\s*(https?://[^\s\[]+?)\s*\[/img\]', raw_txt, re.I)
    for u in re.findall(r'https?://[^\s<>"\'\]]+', raw_txt, re.I):
        if m := re.match(r'https?://imageban\.ru/show/(\d{4}/\d{2}/\d{2}/[a-z0-9]+)/([a-z0-9]+)', u, re.I):
            urls.append(f"https://imageban.ru{m.group(1)}.{m.group(2)}")
        elif m := re.match(r'https?://fastpic\.(?:ru|org)/view/(\d+)/(\d{4}/\d{2}\d{2})/([a-z0-9]+)\.([a-z]+)\.html', u, re.I):
            h = m.group(3); urls.append(f"https://i{m.group(1)}.fastpic.org/big/{m.group(2)}/{h[-2:]}/{h}.{m.group(4)}")
        elif re.search(r'\.(?:jpg|jpeg|png|webp)(?:\?.*)?$', u, re.I): urls.append(u)
    return list(dict.fromkeys(u.strip() for u in urls if not re.search(r'(?:vndb|jlist|getchu|banner|button|logo|icon|flag|rutracker\.org/forum)', u, re.I)))

def get_live_and_peers(title, h):
    jp = os.path.join(BASE, 'data', 'database.json')
    if not os.path.exists(jp): return None, []
    try:
        items = get_enriched_payload(jp).get('items', []); k = norm_core(title)
        cands = [x for x in items if k and norm_core(x.get('full_title', '')) == k]
        live = next((x for x in items if h and x.get('hash') == h), None) or (cands[0] if cands else None)
        bn = norm_core(live['name']) if live else k
        seen, peers = {(live or {}).get('full_title', '')}, []
        for x in items:
            ft = x.get('full_title', '')
            if ft in seen: continue
            brs = [norm_core(b) for b in (x.get('branches') or [x.get('name', '')])]
            if bn and bn in brs:
                seen.add(ft); peers.append(x)
        peers.sort(key=lambda x: (x.get('is_pack', False), -x.get('seeds', 0)))
        return live, peers[:25]
    except Exception: return None, []

# === BLOCK: slide_view ===
def parse_meta_and_spoilers(raw_txt):
    imgs = extract_all_images(raw_txt); spoilers = []
    def _strip_img(s):
        s = re.sub(r'\[img(?:=[^\]]*)?\].*?\[/img\]', '', s, flags=re.I | re.S)
        s = re.sub(r'https?://(?:imageban\.ru/show/|fastpic\.(?:ru|org)/view/|imgbb\.com/)[^\s<>"\'\]]+', '', s, flags=re.I)
        return re.sub(r'\[url=[^\]]*\]\s*\[/url\]', '', s, flags=re.I)
    def _sp(m):
        sb = _strip_img(m.group(2)).strip()
        if len(sb) > 3: spoilers.append((re.sub(r'\[/?[^\]]+\]', '', m.group(1) or 'Спойлер').strip()[:70], sb[:8000]))
        return '\n'
    txt = re.sub(r'\[/?spoiler(?:=[^\]]*)?\]', '\n', _strip_img(re.sub(r'\[spoiler(?:=([^\]]*))?\](.*?)\[/spoiler\]', _sp, raw_txt, flags=re.I | re.S)), flags=re.I)
    txt = re.sub(r'\[b\]([^\[\r\n]{2,55}?)\[/b\]', r'\n\1', txt, flags=re.I)
    plain = re.sub(r'\[/?[a-z*]+(?:=[^\]]*)?\]', '', re.sub(r'\[url=[^\]]*\](.*?)\[/url\]', r'\1', txt, flags=re.I | re.S), flags=re.I)
    meta = {k: m.group(1).strip()[:180] for k in ('Год выпуска', 'Жанр', 'Разработчик', 'Издатель', 'Версия', 'Тип издания', 'Язык интерфейса', 'Язык озвучки', 'Таблетка', 'Автор репака', 'Автор сборки') if (m := re.search(rf'(?m)^{k}\s*:\s*([^\r\n]+)', plain, re.I))}
    return imgs[0] if imgs else '', imgs[1:31], meta, spoilers, '\n'.join(l.strip() for l in txt.split('\n') if len(l.strip()) > 1)[:20000]

def find_arc_info(h, forum):
    if not h or not forum or not os.path.exists(fp := arc_path_for(forum)): return None
    hb = h.strip().encode('ascii'); hu, hl = hb.upper(), hb.lower(); buf, found = bytearray(), False
    try:
        with lzma.open(fp, 'rb') as f:
            for line in f:
                if not found and (hu in line or hl in line): found = True
                if found:
                    buf.extend(line)
                    if line.strip().endswith(b'</torrent>'): break
    except Exception: return None
    if not found: return None
    raw = buf.decode('utf-8', errors='replace')
    mc = re.search(r'<content>(.*?)</content>', raw, re.S)
    p, sh, mt, sp, ct = parse_meta_and_spoilers(html.unescape(html.unescape(mc.group(1))) if mc else '')
    tid = (re.search(r'<torrent\b[^>]*?\bid="(\d+)"', raw) or [None, '-'])[1]
    dt = (re.search(r'registred_at="([^"]+)"', raw) or [None, '-'])[1]
    return {'id': tid, 'date': dt, 'poster': p, 'shots': sh, 'meta': mt, 'spoilers': sp, 'text': ct}

def render_slide_page(h, forum, title):
    t, f = html.escape(title or 'Без названия'), html.escape(forum or '')
    info = find_arc_info(h, forum); live, peers = get_live_and_peers(title, h)
    au = (live or {}).get('author', '')
    au_h = f'<span style="background:#242936;color:#d6bcfa;border:1px solid #553c9a;padding:4px 9px;border-radius:6px">Автор: <b>{html.escape(au)}</b></span>' if au else ''
    st = '<div style="display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;font-size:12px">' + (f'<span style="background:#162b22;color:#5cdb95;border:1px solid #276749;padding:4px 9px;border-radius:6px">Сиды: <b>{live["seeds"]}</b></span><span style="background:#2f191e;color:#ff7675;border:1px solid #822727;padding:4px 9px;border-radius:6px">Личи: <b>{live["leeches"]}</b></span><span style="background:#172536;color:#74b9ff;border:1px solid #2b6cb0;padding:4px 9px;border-radius:6px">Скачано: <b>{live["downloads"]:,}</b></span><span style="background:#23272e;border:1px solid #3a3f47;padding:4px 9px;border-radius:6px">Размер: <b>{html.escape(live["size"])}</b></span>{au_h}' if live else au_h)
    if info and info.get('text'):
        tid = info['id']; tl = f'<a href="https://rutracker.org{tid}" target="_blank" style="background:#2d3748;color:#e2e8f0;padding:4px 10px;border-radius:6px;text-decoration:none;font-weight:600">Тема #{tid}</a>' if tid.isdigit() else ''
        ml = f'<a href="magnet:?xt=urn:btih:{html.escape(h)}&tr=http://retracker.local" style="background:#6b46c1;color:#fff;padding:4px 10px;border-radius:6px;text-decoration:none;font-weight:600">Magnet</a>' if h else ''
        dt_h = f'<span style="background:#23272e;border:1px solid #3a3f47;padding:4px 9px;border-radius:6px">Дата: <b>{html.escape(info["date"])}</b></span>' if info['date'] != '-' else ''
        st += f'{dt_h}{ml}{tl}</div>'
        mh = ''.join(f'<span style="background:#23272e;border:1px solid #323741;padding:4px 8px;border-radius:5px;font-size:12px"><span style="color:#9aa0a6">{html.escape(k)}:</span> <b>{html.escape(v)}</b></span>' for k, v in info['meta'].items())
        mb = f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">{mh}</div>' if mh else ''
        ph = f'<details style="margin-bottom:12px;background:#181c22;padding:8px 12px;border-radius:6px;border:1px solid #2d323b"><summary style="cursor:pointer;color:#f6ad55;font-size:13px;font-weight:600">Другие варианты в этой ветке ({len(peers)})</summary><div style="display:grid;gap:5px;margin-top:8px">' + ''.join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:#15181c;border-radius:4px;font-size:12px"><a href="/slide?hash={html.escape(p.get("hash",""))}&forum={html.escape(p.get("db_forum",p["folder_cat"]))}&title={html.escape(p["full_title"])}" style="color:#8ab4f8;text-decoration:none">{html.escape(p["full_title"])}</a><span style="white-space:nowrap;margin-left:10px;font-variant-numeric:tabular-nums"><span style="color:#cbd5e0">{p["size"]}</span> &nbsp;|&nbsp; <b style="color:#5cdb95">S:{p["seeds"]}</b> &nbsp;|&nbsp; <b style="color:#ff7675">L:{p["leeches"]}</b> &nbsp;|&nbsp; <b style="color:#74b9ff">DL:{p["downloads"]:,}</b></span></div>' for p in peers) + '</div></details>' if peers else ''
        sph = ''.join(f'<details style="margin-top:8px;background:#15181c;padding:8px 12px;border-radius:6px;border:1px solid #2a2e35"><summary style="cursor:pointer;color:#8ab4f8;font-size:13px;font-weight:600">{html.escape(s)}</summary><div style="white-space:pre-wrap;font-size:13px;line-height:1.45;margin:8px 0 0;color:#cbd5e0">{linkify(b)}</div></details>' for s, b in info['spoilers'])
        pu = html.escape(info['poster'])
        p_img = f'<div id="pbox" style="width:260px;flex-shrink:0;display:{"block" if pu else "none"}"><img id="pst" src="{pu}" style="width:100%;border-radius:6px;border:1px solid #2d323b" onload="document.getElementById(\'pbox\').style.display=\'block\'" onerror="trySteam()"></div>'
        sh = f'<div id="shbox" style="margin-top:14px"><div style="color:#8ab4f8;font-size:13px;font-weight:600;margin-bottom:8px">Скриншоты:</div><div id="shgrid" style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px">' + ''.join(f'<a href="{html.escape(u)}" target="_blank"><img src="{html.escape(u)}" style="width:100%;height:135px;object-fit:cover;border-radius:5px;border:1px solid #2d323b" onerror="rmShot(this)"></a>' for u in info['shots']) + '</div></div>' if info.get('shots') else ''
        body = f'{st}{mb}{ph}<div style="display:flex;gap:16px;align-items:flex-start"><div style="flex:1;white-space:pre-wrap;font-size:14px;line-height:1.45;background:#15181c;padding:14px;border-radius:6px">{linkify(info["text"])}</div>{p_img}</div>{sph}{sh}'
    else:
        body = f'{st}</div><div style="color:#9aa0a6;padding:14px;background:#15181c;border-radius:6px;border:1px dashed #3a3f47;margin-top:12px">{"Совпадение в базе xml/*.db не найдено (нейтральный статус)." if not h else "Раздел ещё не выгружен кнопкой «2. Загрузить Info для выбранных»."}</div>'
    js = f'<script>let stTried=false;function rmShot(im){{im.parentElement.remove();const g=document.getElementById("shgrid");if(g&&!g.children.length)document.getElementById("shbox").remove();}}function trySteam(){{const bx=document.getElementById("pbox");if(bx)bx.style.display="none";if(stTried)return;stTried=true;fetch("/api/steam_cover?q={html.escape(norm_core(title))}").then(r=>r.json()).then(d=>{{const im=document.getElementById("pst");if(d.img&&im){{im.src=d.img;if(bx)bx.style.display="block";}}}});}}if(!document.getElementById("pst")?.getAttribute("src"))trySteam();</script>'
    return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>{t}</title></head><body style="font-family:Segoe UI,sans-serif;background:#121417;color:#e4e6eb;max-width:1140px;margin:20px auto;padding:16px"><div style="background:#1c1f24;padding:18px;border-radius:8px;border:1px solid #2d323b"><h3 style="margin:0 0 6px">{t}</h3><div style="color:#8ab4f8;font-size:13px">{f}</div>{body}</div>{js}</body></html>'
# === END BLOCK: slide_view ===
# === END BLOCK: slide ===

# === BLOCK: search ===
def api_cats(path, state_fn=None):
    dbp = get_db_path()
    if not dbp: return {'items': [], 'has_db': False}
    d, counts, subs = len(path), {}, {}
    for fp, cnt in get_forum_rows(dbp):
        if fp[:d] == path and len(fp) > d:
            k = fp[d]; counts[k] = counts.get(k, 0) + cnt
            if len(fp) > d + 1: subs.setdefault(k, set()).add(fp[d + 1])
    return {'has_db': True, 'items': [{'name': k, 'count': v, 'st': state_fn(path + [k], len(subs.get(k, ()))) if state_fn else ''} for k, v in sorted(counts.items(), key=lambda x: x[1], reverse=True)]}

def api_search(q, path):
    dbp = get_db_path(); words = [w for w in norm_words(q).split() if w]
    if not dbp or not words: return {'rows': [], 'ms': 0}
    t0 = time.time(); anchor = max(words, key=len); conds, params = ["title_lower LIKE ?"], [f"%{anchor}%"]
    if path:
        conds.append("main_cat = ?"); params.append(path[0])
        if len(path) > 1: px = " - ".join(path); conds.append("(forum = ? OR forum LIKE ?)"); params.extend([px, f"{px} - %"])
    c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
    cur.execute(f"SELECT title, forum, size, hash FROM torrents WHERE {' AND '.join(conds)}", params)
    rows = []
    for r in cur:
        if all(w in norm_words(r[0]) for w in words):
            rows.append({'title': r[0], 'forum': r[1], 'size': f"{r[2]/(1024**3):.2f} ГБ" if r[2] else "0 ГБ", 'hash': r[3], 'info_ready': os.path.exists(arc_path_for(r[1]))})
            if len(rows) >= 400: break
    c.close()
    return {'rows': rows, 'ms': int((time.time() - t0) * 1000)}
# === END BLOCK: search ===

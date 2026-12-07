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
    dbs = glob.glob(os.path.join(glob.escape(XML_DIR), '*.db')) + glob.glob(os.path.join(glob.escape(BASE), 'local_data', 'data', '*.db'))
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
    if j_mt:
        with open(json_path, 'r', encoding='utf-8') as f: d = json.load(f)
    else: d = {'items': []}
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
        except Exception as e: print(f"[DEBUG] get_enriched_payload: {e}")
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
        saved.append(f'<a href="{html.escape(u)}" target="_blank" title="{html.escape(u)}" class="lnk">{html.escape(lbl or u)}</a>')
        return f"__LNK{len(saved)-1}__"
    s = re.sub(r'\[/?[a-z*]+(?:=[^\]]*)?\]', '', re.sub(r'\[url=([^\]]+)\](.*?)\[/url\]', _save_bb, raw_txt, flags=re.I | re.S), flags=re.I)
    def _auto_url(m):
        u = html.unescape(m.group(0))
        dec = urllib.parse.unquote(u).replace('https://', '').replace('http://', '')
        return f'<a href="{html.escape(u)}" target="_blank" title="{html.escape(u)}" class="lnk">{html.escape((dec[:55] + "…") if len(dec) > 58 else dec)} ↗</a>'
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
    jp = os.path.join(BASE, 'local_data', 'data', 'database.json')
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

# === BLOCK: slide_meta ===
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
    meta, body = {}, []
    for ln in plain.split('\n'):
        ln = re.sub(r'\s+', ' ', ln).strip(' \t:-•*')
        if not ln: continue
        m = re.match(r'^([А-ЯЁA-Z][а-яёa-zA-Z0-9\s/()-]{1,28}):\s*(.+)$', ln)
        if m and len(m.group(2)) < 90 and len(meta) < 12: meta[m.group(1).strip()] = m.group(2).strip()
        else: body.append(ln)
    return (imgs[0] if imgs else ''), imgs[1:13], meta, spoilers, '\n'.join(body)[:6000]

def _lookup_db_by_title(title, forum=''):
    dbp = get_db_path()
    core = norm_core(title)
    if not dbp or len(core) < 3: return '', forum
    ws = [w for w in core.split() if len(w) >= 3][:4]
    if not ws: return '', forum
    try:
        c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
        sql = "SELECT hash, forum, title FROM torrents WHERE " + " AND ".join(["LOWER(title) LIKE ?"] * len(ws)) + " LIMIT 25"
        rows = cur.execute(sql, [f"%{w}%" for w in ws]).fetchall()
        c.close()
        best = next((r for r in rows if norm_core(r[2]) == core), rows[0] if rows else None)
        if best: return best[0], best[1]
    except Exception as e: print(f"[DEBUG] _lookup_db_by_title: {e}")
    return '', forum

def find_arc_info(h, forum, title=''):
    if (not h or not os.path.exists(arc_path_for(forum))) and title:
        fh, ff = _lookup_db_by_title(title, forum)
        if fh: h, forum = fh, ff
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
    return {'id': tid, 'date': dt, 'poster': p, 'shots': sh, 'meta': mt, 'spoilers': sp, 'text': ct, 'hash': h}
# === END BLOCK: slide_meta ===

# === BLOCK: slide_css ===
SLIDE_CSS = """
body{font-family:Segoe UI,sans-serif;background:#121417;color:#e4e6eb;max-width:1140px;margin:20px auto;padding:16px}
.card{background:#1c1f24;padding:18px;border-radius:8px;border:1px solid #2d323b}
.badges{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;font-size:12px}
.bg{padding:4px 9px;border-radius:6px;background:#23272e;border:1px solid #3a3f47}
.bs{background:#162b22;color:#5cdb95;border-color:#276749}.bl{background:#2f191e;color:#ff7675;border-color:#822727}
.bd{background:#172536;color:#74b9ff;border-color:#2b6cb0}.ba{background:#242936;color:#d6bcfa;border-color:#553c9a}
.btn{padding:4px 10px;border-radius:6px;text-decoration:none;font-weight:600}
.bm{background:#6b46c1;color:#fff}.bt{background:#2d3748;color:#e2e8f0}
.lnk{color:#63b3ed;text-decoration:none;border-bottom:1px dashed #4299e1}
.meta{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px}
.mi{background:#23272e;border:1px solid #323741;padding:4px 8px;border-radius:5px;font-size:12px}
.det{margin-top:8px;background:#15181c;padding:8px 12px;border-radius:6px;border:1px solid #2a2e35}
.prow{display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:#1c1f24;border-radius:4px;font-size:12px}
.desc{flex:1;white-space:pre-wrap;font-size:14px;line-height:1.45;background:#15181c;padding:14px;border-radius:6px}
.sgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}
.sgrid img{width:100%;height:135px;object-fit:cover;border-radius:5px;border:1px solid #2d323b}
"""
# === END BLOCK: slide_css ===

# === BLOCK: slide_view ===
def _peers_html(peers):
    if not peers: return ''
    rows = []
    for x in peers:
        pt = html.escape(x.get('full_title', ''))
        sz = html.escape(x.get('size', ''))
        sd = x.get('seeds', 0)
        iu = f"/slide?hash={urllib.parse.quote(x.get('hash', ''))}&forum={urllib.parse.quote(x.get('db_forum') or x.get('folder_cat', ''))}&title={urllib.parse.quote(x.get('db_title') or x.get('full_title', ''))}"
        rows.append(f'<div class="prow"><span style="flex:1;min-width:0;padding-right:8px">{pt}</span><span style="white-space:nowrap;color:#9aa0a6">{sz} • <b style="color:#68d391">{sd}</b> сид. <a href="{iu}" style="color:#63b3ed;margin-left:6px">Info</a></span></div>')
    return f'<details class="det" style="margin-bottom:12px"><summary style="cursor:pointer;color:#90cdf4;font-weight:600">Другие раздачи этой ветки ({len(peers)} шт.)</summary><div style="display:flex;flex-direction:column;gap:4px;margin-top:8px">{"".join(rows)}</div></details>'

def render_slide_page(*args):
    h, forum, title = args[-3:] if len(args) >= 3 else ('', '', '')
    t, f = html.escape(title or 'Без названия'), html.escape(forum or '')
    info = find_arc_info(h, forum, title); live, peers = get_live_and_peers(title, h)
    if info and info.get('hash') and not h: h = info['hash']
    au = (live or {}).get('author', '')
    au_h = f'<span class="bg ba">Автор: <b>{html.escape(au)}</b></span>' if au else ''
    st = '<div class="badges">' + (f'<span class="bg bs">Сиды: <b>{live["seeds"]}</b></span><span class="bg bl">Личи: <b>{live["leeches"]}</b></span><span class="bg bd">Отв./Ск.: <b>{live["downloads"]:,}</b></span><span class="bg">Размер: <b>{html.escape(live["size"])}</b></span>{au_h}' if live else au_h)
    peers_h = _peers_html(peers)
    if info and info.get('text'):
        tid = info['id']
        rt_u = "https://" + "rutracker.org" + f"/forum/viewtopic.php?t={tid}"
        tl = f'<a href="{rt_u}" target="_blank" class="btn bt">Тема #{tid}</a>' if tid.isdigit() else ''
        ml = f'<a href="magnet:?xt=urn:btih:{html.escape(h)}&tr=http://retracker.local" class="btn bm">Magnet</a>' if h else ''
        dt_h = f'<span class="bg">Дата: <b>{html.escape(info["date"])}</b></span>' if info['date'] != '-' else ''
        st += f'{dt_h}{ml}{tl}</div>'
        mh = ''.join(f'<span class="mi"><span style="color:#9aa0a6">{html.escape(k)}:</span> <b>{html.escape(v)}</b></span>' for k, v in info['meta'].items())
        mb = f'<div class="meta">{mh}</div>' if mh else ''
        ph = f'<img src="{html.escape(info["poster"])}" style="width:230px;border-radius:6px;flex-shrink:0">' if info['poster'] else ''
        sh = f'<h3 style="margin:14px 0 8px">Скриншоты ({len(info["shots"])})</h3><div class="sgrid">' + ''.join(f'<a href="{html.escape(u)}" target="_blank"><img src="{html.escape(u)}"></a>' for u in info['shots']) + '</div>' if info['shots'] else ''
        sp = ''.join(f'<details class="det"><summary style="cursor:pointer;color:#90cdf4;font-weight:600">{html.escape(k)}</summary><div style="margin-top:6px;white-space:pre-wrap;font-size:13px">{linkify(v)}</div></details>' for k, v in info['spoilers'])
        body = f'{mb}<div style="display:flex;gap:16px;align-items:flex-start"><div class="desc">{linkify(info["text"])}</div>{ph}</div>{sp}{sh}'
    else:
        st += '</div>'
        msg = 'Описание для этого раздела ещё не распаковано в архив.' if not os.path.exists(arc_path_for(forum)) else 'Раздача не найдена в распакованном архиве (возможно, она новее дампа).'
        body = f'<p style="color:#9aa0a6">{msg}</p>'
    return f'<!doctype html><html><head><meta charset="utf-8"><title>{t}</title><style>{SLIDE_CSS}</style></head><body><div class="card"><h2 style="margin:0 0 4px">{t}</h2><div style="color:#8b95a5;font-size:13px">{f}</div>{st}{peers_h}{body}</div></body></html>'
# === END BLOCK: slide_view ===
# === END BLOCK: slide ===

# === BLOCK: search ===
SNAP_F = os.path.join(XML_DIR, '_cats_snap.json')

def _mod_dbs_for(path):
    if not os.path.isdir(ARC_DIR): return []
    if not path:
        res = []
        for root, _, fs in os.walk(ARC_DIR):
            for f in fs:
                if f.endswith('.db'): res.append(os.path.join(root, f))
        return res
    cp = [cfn(p) for p in path if p]
    if not cp: return []
    pf = os.path.join(ARC_DIR, cp[0], f"{cp[0]}.db") if len(cp) == 1 else os.path.join(ARC_DIR, *cp[:-1], f"{cp[-1]}.db")
    pd = os.path.join(ARC_DIR, *cp)
    res = [pf] if os.path.exists(pf) else []
    if os.path.isdir(pd):
        for root, _, fs in os.walk(pd):
            for f in fs:
                if f.endswith('.db'):
                    fp = os.path.join(root, f)
                    if fp not in res: res.append(fp)
    return res

def _fmt_read_vol(n_bytes):
    mb = n_bytes / (1024 ** 2)
    gb = n_bytes / (1024 ** 3)
    return f"{mb:.1f} МБ ({gb:.3f} ГБ)"

def _read_cats_snap(dbp, mtime):
    try:
        if not os.path.exists(SNAP_F): return None
        d = json.load(open(SNAP_F, 'r', encoding='utf-8'))
        if d.get('db') == os.path.basename(dbp) and d.get('mtime') == mtime:
            return d.get('raw')
    except Exception as e:
        print(f"[DEBUG] _read_cats_snap: {e}")
    return None

def _write_cats_snap(dbp, mtime, raw_items):
    try:
        os.makedirs(XML_DIR, exist_ok=True)
        tmp = f"{SNAP_F}.{os.getpid()}.tmp"
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'db': os.path.basename(dbp), 'mtime': mtime, 'raw': raw_items}, f, ensure_ascii=False)
        os.replace(tmp, SNAP_F)
    except Exception as e:
        print(f"[DEBUG] _write_cats_snap: {e}")

def api_cats(path, state_fn=None):
    dbp = get_db_path()
    if not dbp:
        if os.path.exists(SNAP_F):
            try: os.remove(SNAP_F)
            except Exception as e: print(f"[DEBUG] rm snap: {e}")
        return {'items': [], 'has_db': False}
    if not path:
        mt = os.path.getmtime(dbp)
        snap = _read_cats_snap(dbp, mt)
        if snap is None:
            counts, subs = {}, {}
            for fp, cnt in get_forum_rows(dbp):
                if fp:
                    k = fp[0]; counts[k] = counts.get(k, 0) + cnt
                    if len(fp) > 1: subs.setdefault(k, set()).add(fp[1])
            snap = [{'name': k, 'count': v, 'sub_cnt': len(subs.get(k, ()))} for k, v in sorted(counts.items(), key=lambda x: x[1], reverse=True)]
            _write_cats_snap(dbp, mt, snap)
        return {'has_db': True, 'items': [{'name': it['name'], 'count': it['count'], 'st': state_fn([it['name']], it['sub_cnt']) if state_fn else ''} for it in snap]}
    d, counts, subs = len(path), {}, {}
    for fp, cnt in get_forum_rows(dbp):
        if fp[:d] == path and len(fp) > d:
            k = fp[d]; counts[k] = counts.get(k, 0) + cnt
            if len(fp) > d + 1: subs.setdefault(k, set()).add(fp[d + 1])
    return {'has_db': True, 'items': [{'name': k, 'count': v, 'st': state_fn(path + [k], len(subs.get(k, ()))) if state_fn else ''} for k, v in sorted(counts.items(), key=lambda x: x[1], reverse=True)]}

def api_search(q, path):
    words = [w for w in norm_words(q).split() if w]
    if not words: return {'rows': [], 'ms': 0, 'src': '', 'read_txt': '0.0 МБ (0.000 ГБ)'}
    t0 = time.time(); anchor = max(words, key=len)
    mod_dbs = _mod_dbs_for(path)
    rows, read_b, opened = [], 0, 0
    if mod_dbs:
        for mdb in mod_dbs:
            try:
                read_b += os.path.getsize(mdb); opened += 1
                c = sqlite3.connect(mdb, timeout=2.0); cur = c.cursor()
                cur.execute("SELECT title, forum, size, hash FROM torrents WHERE title_lower LIKE ?", (f"%{anchor}%",))
                for r in cur:
                    if all(w in norm_words(r[0]) for w in words):
                        rows.append({'title': r[0], 'forum': r[1], 'size': f"{r[2]/(1024**3):.2f} ГБ" if r[2] else "0 ГБ", 'hash': r[3], 'info_ready': os.path.exists(arc_path_for(r[1]))})
                        if len(rows) >= 400: break
                c.close()
            except Exception as e:
                print(f"[ERR] api_search mod {os.path.basename(mdb)}: {e}")
            if len(rows) >= 400: break
        return {'rows': rows, 'ms': int((time.time() - t0) * 1000), 'src': f"модули: {opened}/{len(mod_dbs)} .db", 'read_txt': _fmt_read_vol(read_b)}
    dbp = get_db_path()
    if not dbp: return {'rows': [], 'ms': 0, 'src': 'нет БД', 'read_txt': '0.0 МБ (0.000 ГБ)'}
    read_b = os.path.getsize(dbp)
    conds, params = ["title_lower LIKE ?"], [f"%{anchor}%"]
    if path:
        conds.append("main_cat = ?"); params.append(path[0])
        if len(path) > 1: px = " - ".join(path); conds.append("(forum = ? OR forum LIKE ?)"); params.extend([px, f"{px} - %"])
    c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
    cur.execute(f"SELECT title, forum, size, hash FROM torrents WHERE {' AND '.join(conds)}", params)
    for r in cur:
        if all(w in norm_words(r[0]) for w in words):
            rows.append({'title': r[0], 'forum': r[1], 'size': f"{r[2]/(1024**3):.2f} ГБ" if r[2] else "0 ГБ", 'hash': r[3], 'info_ready': os.path.exists(arc_path_for(r[1]))})
            if len(rows) >= 400: break
    c.close()
    return {'rows': rows, 'ms': int((time.time() - t0) * 1000), 'src': 'основная БД', 'read_txt': _fmt_read_vol(read_b)}
# === END BLOCK: search ===

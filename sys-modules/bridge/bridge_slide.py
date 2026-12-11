# BUILD: v1.0-bridge-slide-renderer | DATE: 2026-12-11 10:52
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_bridge_slide_v10_u8) — Extracts BB-code meta/spoilers/images parser, .xml.xz lookup, and /slide HTML renderer into sys-modules/bridge/bridge_slide.py

import html, lzma, os, re, sqlite3, urllib.parse
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_sp = spec_from_file_location('brg_core_s', os.path.join(BASE, 'sys-modules', 'bridge', 'bridge_core.py'))
_BC = module_from_spec(_sp); _sp.loader.exec_module(_BC)

SLIDE_CSS = (
    "body{font-family:Segoe UI,sans-serif;background:#121417;color:#e4e6eb;max-width:1140px;margin:20px auto;padding:16px}"
    ".card{background:#1c1f24;padding:18px;border-radius:8px;border:1px solid #2d323b}"
    ".badges{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0;font-size:12px}"
    ".bg{padding:4px 9px;border-radius:6px;background:#23272e;border:1px solid #3a3f47}"
    ".bs{background:#162b22;color:#5cdb95;border-color:#276749}.bl{background:#2f191e;color:#ff7675;border-color:#822727}"
    ".bd{background:#172536;color:#74b9ff;border-color:#2b6cb0}.ba{background:#242936;color:#d6bcfa;border-color:#553c9a}"
    ".btn{padding:4px 10px;border-radius:6px;text-decoration:none;font-weight:600}"
    ".bm{background:#6b46c1;color:#fff}.bt{background:#2d3748;color:#e2e8f0}"
    ".lnk{color:#63b3ed;text-decoration:none;border-bottom:1px dashed #4299e1}"
    ".meta{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px}"
    ".mi{background:#23272e;border:1px solid #323741;padding:4px 8px;border-radius:5px;font-size:12px}"
    ".det{margin-top:8px;background:#15181c;padding:8px 12px;border-radius:6px;border:1px solid #2a2e35}"
    ".prow{display:flex;justify-content:space-between;align-items:center;padding:5px 8px;background:#1c1f24;border-radius:4px;font-size:12px}"
    ".desc{flex:1;white-space:pre-wrap;font-size:14px;line-height:1.45;background:#15181c;padding:14px;border-radius:6px}"
    ".sgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px}"
    ".sgrid img{width:100%;height:135px;object-fit:cover;border-radius:5px;border:1px solid #2d323b}"
)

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
    ip = os.path.join(BASE, 'local_data', 'data', 'games_info.json')
    if not os.path.exists(jp) and not os.path.exists(ip): return None, []
    try:
        items = _BC.get_enriched_payload(jp).get('items', []); k = _BC.norm_core(title)
        cands = [x for x in items if k and _BC.norm_core(x.get('full_title', '')) == k]
        live = next((x for x in items if h and x.get('hash') == h), None) or (cands[0] if cands else None)
        bn = _BC.norm_core(live['name']) if live else k
        seen, peers = {(live or {}).get('full_title', '')}, []
        for x in items:
            ft = x.get('full_title', '')
            if ft in seen: continue
            brs = [_BC.norm_core(b) for b in (x.get('branches') or [x.get('name', '')])]
            if bn and bn in brs: seen.add(ft); peers.append(x)
        peers.sort(key=lambda x: (x.get('is_pack', False), -x.get('seeds', 0)))
        return live, peers[:25]
    except Exception: return None, []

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

def lookup_db_by_title(title, forum=''):
    dbp = _BC.get_db_path(); core = _BC.norm_core(title)
    if not dbp or len(core) < 3: return '', forum
    ws = [w for w in core.split() if len(w) >= 3][:4]
    if not ws: return '', forum
    try:
        c = sqlite3.connect(dbp, timeout=2.0); cur = c.cursor()
        sql = "SELECT hash, forum, title FROM torrents WHERE " + " AND ".join(["LOWER(title) LIKE ?"] * len(ws)) + " LIMIT 25"
        rows = cur.execute(sql, [f"%{w}%" for w in ws]).fetchall(); c.close()
        best = next((r for r in rows if _BC.norm_core(r[2]) == core), rows[0] if rows else None)
        if best: return best[0], best[1]
    except Exception as e: print(f"[DEBUG] lookup_db_by_title: {e}")
    return '', forum

def find_arc_info(h, forum, title=''):
    if (not h or not os.path.exists(_BC.arc_path_for(forum))) and title:
        fh, ff = lookup_db_by_title(title, forum)
        if fh: h, forum = fh, ff
    if not h or not forum or not os.path.exists(fp := _BC.arc_path_for(forum)): return None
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

def peers_html(peers):
    if not peers: return ''
    rows = []
    for x in peers:
        pt, sz, sd = html.escape(x.get('full_title', '')), html.escape(x.get('size', '')), x.get('seeds', 0)
        iu = f"/slide?hash={urllib.parse.quote(x.get('hash', ''))}&forum={urllib.parse.quote(x.get('db_forum') or x.get('folder_cat', ''))}&title={urllib.parse.quote(x.get('db_title') or x.get('full_title', ''))}"
        rows.append(f'<div class="prow"><span style="flex:1;min-width:0;padding-right:8px">{pt}</span><span style="white-space:nowrap;color:#9aa0a6">{sz} • <b style="color:#68d391">{sd}</b> сид. <a href="{iu}" style="color:#63b3ed;margin-left:6px">Info</a></span></div>')
    return f'<details class="det" style="margin-bottom:12px"><summary style="cursor:pointer;color:#90cdf4;font-weight:600">Другие раздачи этой ветки ({len(peers)} шт.)</summary><div style="display:flex;flex-direction:column;gap:4px;margin-top:8px">{"".join(rows)}</div></details>'
def render_slide_page(*args):
    h, forum, title = args[-3:] if len(args) >= 3 else ('', '', '')
    inf = find_arc_info(h, forum, title) or {}
    if not h and inf.get('hash'): h = inf['hash']
    if not h and title:
        fh, ff = lookup_db_by_title(title, forum)
        if fh: h = fh
        if ff and not forum: forum = ff
    live, peers = get_live_and_peers(title, h)
    live = live if isinstance(live, dict) else {}
    t_show = html.escape(live.get('full_title') or title or 'Карточка раздачи')
    f_show = html.escape(live.get('folder_cat') or forum or 'Игры')
    sz = html.escape(live.get('size') or '-')
    sd = live.get('seeds', 0)
    lc = live.get('leeches', 0)
    dl = live.get('downloads', 0)
    au = html.escape(live.get('author') or '')
    tid = html.escape(str(inf.get('id') or live.get('id') or ''))
    dt = html.escape(str(inf.get('date') or '-'))
    mag = f"magnet:?xt=urn:btih:{urllib.parse.quote(h)}&dn={urllib.parse.quote(title or h)}" if h else ''
    rt_url = f"https://rutracker.org{tid}" if tid and tid.isdigit() else ''

    bdgs = [f'<span class="bg">{f_show}</span>', f'<span class="bg bd">Размер: <b>{sz}</b></span>', f'<span class="bg bs">Сиды: <b>{sd}</b></span>', f'<span class="bg bl">Личи: <b>{lc}</b></span>']
    if dl: bdgs.append(f'<span class="bg">Скачано: <b>{dl}</b></span>')
    if dt and dt != '-': bdgs.append(f'<span class="bg">Дата: <b>{dt}</b></span>')
    if au: bdgs.append(f'<span class="bg ba">Автор: <b>{au}</b></span>')

    acts = []
    if mag: acts.append(f'<a class="btn bm" href="{mag}">🧲 Magnet</a>')
    if rt_url: acts.append(f'<a class="btn bt" href="{rt_url}" target="_blank" rel="noopener">🌐 Тема #{tid}</a>')

    poster = inf.get('poster') or ''
    p_html = f'<div style="flex-shrink:0;max-width:260px"><img src="{html.escape(poster)}" style="width:100%;border-radius:6px;border:1px solid #2d323b" loading="lazy"></div>' if poster else ''

    meta = inf.get('meta') or {}
    m_items = meta.items() if isinstance(meta, dict) else meta
    m_html = '<div class="meta">' + ''.join(f'<span class="mi"><b style="color:#90cdf4">{html.escape(str(k))}:</b> {linkify(str(v))}</span>' for k, v in m_items) + '</div>' if m_items else ''

    shots = inf.get('shots') or []
    sh_html = ''
    if shots:
        imgs = ''.join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener"><img src="{html.escape(u)}" style="height:140px;border-radius:5px;border:1px solid #2d323b" loading="lazy"></a>' for u in shots[:24])
        sh_html = f'<details class="det" open><summary style="cursor:pointer;color:#90cdf4;font-weight:600">Скриншоты ({len(shots)})</summary><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">{imgs}</div></details>'

    spoilers = inf.get('spoilers') or []
    sp_html = ''.join(f'<details class="det"><summary style="cursor:pointer;color:#cbd5e0;font-weight:600">{html.escape(st or "Спойлер")}</summary><div style="margin-top:8px;white-space:pre-wrap;font-size:13px;line-height:1.5">{linkify(sb)}</div></details>' for st, sb in spoilers)

    desc = inf.get('text') or ''
    d_html = f'<div style="margin-top:10px;white-space:pre-wrap;font-size:13.5px;line-height:1.55;color:#d8dee9">{linkify(desc)}</div>' if desc else ('<div style="color:#8f98a0;margin-top:8px">Подробное описание в архиве .xml.xz не найдено для этой раздачи.</div>' if not meta and not shots else '')

    return (
        f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>{t_show}</title><style>{SLIDE_CSS}</style></head><body>'
        f'<div class="card"><div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap">'
        f'<h2 style="margin:0;font-size:19px;color:#fff;flex:1">{t_show}</h2><div style="display:flex;gap:8px">{"".join(acts)}</div></div>'
        f'<div class="badges">{"".join(bdgs)}</div>{peers_html(peers)}'
        f'<div style="display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap;margin-top:10px">{p_html}<div style="flex:1;min-width:260px">{m_html}{d_html}</div></div>'
        f'{sh_html}{sp_html}</div></body></html>'
    )

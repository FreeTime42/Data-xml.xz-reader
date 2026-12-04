# -*- coding: utf-8 -*-
# TARGET: 4 slide.py
# BUILD: v1.2-slide-poster | DATE: 2026-12-03 16:16 | ENCODING: UTF-8 (no BOM)
# CODE: (slide_mod_4slide_v12_extract_first_img_poster_layout_u8) — Extracts first [img] URL from description and renders standard side poster
import html, lzma, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
ARC_DIR = os.path.join(BASE, 'data', 'archives')

def clean_fn(s):
    return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or "Без раздела"

def get_arc_path(forum_text):
    parts = [clean_fn(p) for p in (forum_text or '').split(' - ') if p.strip()] or ["Без раздела"]
    sub = os.path.join(ARC_DIR, parts[0]) if len(parts) == 1 else os.path.join(ARC_DIR, *parts[:-1])
    return os.path.join(sub, f"{parts[-1]}.xml.xz")

def parse_content(raw_xml_text):
    txt = html.unescape(raw_xml_text or '')
    m_img = re.search(r'\[img(?:=[^\]]*)?\]\s*(https?://[^\s\[]+?)\s*\[/img\]', txt, flags=re.I)
    poster = m_img.group(1).strip() if m_img else ''
    txt = re.sub(r'\[img(?:=[^\]]*)?\].*?\[/img\]', '', txt, flags=re.I | re.S)
    txt = re.sub(r'\[/?[a-z*]+(?:=[^\]]*)?\]', '', txt, flags=re.I)
    txt = re.sub(r'\n{3,}', '\n\n', txt).strip()
    return poster, txt

def find_in_archive(hex_hash, forum_text):
    fpath = get_arc_path(forum_text)
    if not hex_hash or not os.path.exists(fpath):
        return None
    hb = hex_hash.strip().encode('ascii')
    h_up, h_lo = hb.upper(), hb.lower()
    buf = bytearray(); found = False
    try:
        with lzma.open(fpath, 'rb') as f:
            for line in f:
                if not found:
                    if h_up in line or h_lo in line:
                        found = True; buf.extend(line)
                        if line.strip().endswith(b'</torrent>'): break
                else:
                    buf.extend(line)
                    if line.strip().endswith(b'</torrent>'): break
    except Exception:
        return None
    if not found:
        return None
    raw = buf.decode('utf-8', errors='replace')
    m_id = re.search(r'<torrent[^>]*\bid="(\d+)"', raw)
    m_dt = re.search(r'registred_at="([^"]+)"', raw)
    m_cnt = re.search(r'<content>(.*?)</content>', raw, re.S)
    poster, desc = parse_content(m_cnt.group(1)) if m_cnt else ('', '')
    return {
        'id': m_id.group(1) if m_id else '-',
        'date': m_dt.group(1) if m_dt else '-',
        'poster': poster,
        'text': desc[:25000]
    }

def render_slide(hex_hash, forum, title):
    t = html.escape(title or 'Без названия')
    f = html.escape(forum or '')
    h = html.escape(hex_hash or '')
    info = find_in_archive(hex_hash, forum)

    if info and info.get('text'):
        dt = html.escape(info['date'])
        tid = html.escape(info['id'])
        p_url = html.escape(info.get('poster', ''))
        poster_html = f'<div class="pcol"><a href="{p_url}" target="_blank"><img src="{p_url}" alt="Постер" onerror="this.parentNode.parentNode.style.display=\'none\'"></a></div>' if p_url else ''
        body_html = f"""<div class="sub">Дата публикации: <b>{dt}</b> | ID темы: <b>{tid}</b> | <a href="https://rutracker.org{tid}" target="_blank">Открыть на форуме</a></div>
        <div class="wrap"><div class="desc">{html.escape(info['text'])}</div>{poster_html}</div>"""
    else:
        body_html = """<div class="stub">Дополнительное описание для этого раздела пока не нарезано в <code>data\\archives\\</code> (оставлена заглушка).</div>"""

    return f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>{t}</title>
<style>body{{font-family:system-ui,sans-serif;background:#121212;color:#e0e0e0;max-width:1040px;margin:24px auto;padding:20px}}.box{{background:#1e1e1e;padding:22px;border-radius:8px;border:1px solid #333}}h2{{margin-top:0;color:#fff;font-size:18px;line-height:1.4}}.meta{{color:#90cdf4;font-size:13px;margin-bottom:10px}}.sub{{color:#a0aec0;font-size:13px;margin-bottom:16px;padding-bottom:12px;border-bottom:1px solid #333}}.sub a{{color:#63b3ed;text-decoration:none}}.wrap{{display:flex;gap:18px;align-items:flex-start}}.desc{{flex:1;white-space:pre-wrap;font-size:14px;line-height:1.55;color:#e2e8f0;background:#161616;padding:16px;border-radius:6px;border:1px solid #2d2d2d;min-width:0}}.pcol{{width:260px;flex-shrink:0}}.pcol img{{width:100%;border-radius:6px;border:1px solid #333;display:block}}.stub{{color:#718096;font-size:14px;padding:16px;background:#161616;border-radius:6px;border:1px dashed #333}}</style>
</head><body><div class="box"><h2>{t}</h2><div class="meta">Раздел: {f} | Hash: {h}</div>{body_html}</div></body></html>"""


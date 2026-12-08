# BUILD: v1.5-clean-regex-anchors | DATE: 2026-12-08 12:03
# ENCODING: UTF-8 (no BOM)
# CODE: (bootstrap_project_report_generator_v15_fixes_regex_end_anchor_u8) — Removes backslash before '\$' in regex patterns so _live_role and JS function scanners match properly
import datetime, glob, json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE, '000_Start_log')
SOFT_BYTES = 8192

def _sigs_in_chunk(chunk):
    out = []
    for m in re.finditer(r'(?m)^[ \t]*def\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)', chunk):
        out.append(f"{m.group(1)}({m.group(2).strip()})")
    clean_js = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", '""', chunk)
    for m in re.finditer(r'(?m)^[ \t]*function\s+([A-Za-z0-9_\$]+)\s*\(([^)]*)\)', clean_js):
        out.append(f"{m.group(1)}({m.group(2).strip()})")
    return out

def _calls_and_apis(chunk):
    clean = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", '""', chunk)
    skip = {'if', 'for', 'while', 'return', 'print', 'len', 'int', 'str', 'dict', 'list', 'set', 'round', 'max', 'min', 'sum', 'any', 'all', 'open', 'isinstance', 'getattr', 'hasattr', 'function', 'catch', 'typeof', 'Number', 'String', 'Boolean', 'Array', 'Map', 'Set', 'Date', 'Math', 'JSON', 'Promise', 'RegExp', 'fetch'}
    calls = sorted({m.group(1) for m in re.finditer(r'\b([A-Za-z_][A-Za-z0-9_\$]{2,})\s*\(', clean) if m.group(1) not in skip})
    apis = sorted(set(re.findall(r'/api/[a-z0-9_]+', chunk)))
    return calls[:25], apis

def _parse_blocks_and_sigs(txt):
    rx = re.compile(r'(?m)^[ \t]*(?:#|//)\s*===\s*BLOCK:\s*([^\s=]+)\s*===[ \t]*\n(.*?)\n[ \t]*(?:#|//)\s*===\s*END BLOCK:\s*\1\s*===', re.S)
    blk_map, pos, outside = [], 0, []
    for m in rx.finditer(txt):
        outside.append(txt[pos:m.start()])
        blk_map.append((m.group(1), m.group(2), _sigs_in_chunk(m.group(2))))
        pos = m.end()
    outside.append(txt[pos:])
    out_txt = "\n".join(outside)
    return blk_map, out_txt, _sigs_in_chunk(out_txt)

def _live_role(txt, fallback=''):
    m_code = re.search(r'(?m)^#\s*CODE:\s*(?:[^\n—]+—\s*)?(.+)\$', txt[:600])
    return m_code.group(1).strip() if m_code else fallback

def _recent_files(lim=5):
    vf = os.path.join(BASE, '00_block_versions.json')
    if not os.path.exists(vf): return []
    flat = [(inf.get('date', ''), fn) for fn, blks in json.load(open(vf, encoding='utf-8')).items() for inf in (blks or {}).values()]
    flat.sort(key=lambda x: x[0], reverse=True)
    seen, out = set(), []
    for _, fn in flat:
        if fn not in seen and fn.endswith('.py'):
            seen.add(fn); out.append(fn)
        if len(out) >= lim: break
    return out

def _module_entries(manifest, level='basic', focus=None):
    m_files = (manifest or {}).get('files') or {}
    paths = sorted(glob.glob(os.path.join(BASE, '*.py')))
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in sorted(dirs) if not d.startswith('.') and d not in ('__pycache__', 'local_data', '000_Start_log')]
        if root == BASE: continue
        for fn in sorted(files):
            if fn.endswith('.py'): paths.append(os.path.join(root, fn))
    eff_focus = focus if focus else (_recent_files(5) if level == 'large' else None)
    fset = {x.replace('\\', '/').strip('/') for x in (eff_focus or [])}
    entries = []
    for fp in paths:
        rel = os.path.relpath(fp, BASE).replace('\\', '/')
        if fset and rel not in fset and os.path.basename(rel) not in fset: continue
        txt = open(fp, encoding='utf-8', errors='replace').read()
        kb = round(os.path.getsize(fp) / 1024, 1)
        mb = re.search(r'(?m)^#\s*BUILD:\s*([^\s|]+)', txt)
        ver = mb.group(1) if mb else 'no-build'
        role = _live_role(txt, (m_files.get(rel) or m_files.get(os.path.basename(rel)) or {}).get('role', ''))
        blk_map, out_txt, top_sigs = _parse_blocks_and_sigs(txt)
        lines = [f"### `{rel}` ({ver} | {kb} КБ)"]
        if role: lines.append(f"- Назначение: {role}")
        if top_sigs: lines.append(f"- Вне блоков: `{', '.join(top_sigs)}`")
        for bn, bbody, bsigs in blk_map:
            lines.append(f"- Блок `{bn}`: `{', '.join(bsigs) if bsigs else '(разметка/стили)'}`")
            if level in ('medium', 'large'):
                calls, apis = _calls_and_apis(bbody)
                if calls: lines.append(f"  - Вызовы `{bn}`: `{', '.join(calls)}`")
                if apis: lines.append(f"  - API `{bn}`: `{', '.join(apis)}`")
        if level in ('medium', 'large') and not blk_map:
            calls, apis = _calls_and_apis(out_txt)
            if calls: lines.append(f"- Вызовы: `{', '.join(calls)}`")
            if apis: lines.append(f"- API: `{', '.join(apis)}`")
        if level == 'large':
            lines.append(f"```python\n{txt.strip()}\n```")
        entries.append("\n".join(lines))
    return entries

def _header_sections(level='basic'):
    ld = os.path.join(BASE, 'local_data')
    db_fp, sc_fp, sr_fp = os.path.join(ld, 'data', 'database.json'), os.path.join(ld, 'steam_cache.json'), os.path.join(ld, 'steam_rate.json')
    db_info = f"{len(json.load(open(db_fp, encoding='utf-8')).get('items') or [])} зап." if os.path.exists(db_fp) else "нет"
    sc_info, hp_info = "нет", "нет"
    if os.path.exists(sc_fp):
        d = json.load(open(sc_fp, encoding='utf-8'))
        ok = sum(1 for k, v in d.items() if k.startswith('rv:') and isinstance(v, dict) and (v.get('val') or {}).get('ok'))
        sc_info = f"{ok}/{sum(1 for k in d if k.startswith('rv:'))}"
    if os.path.exists(sr_fp): hp_info = f"hp={json.load(open(sr_fp, encoding='utf-8')).get('hp')}"
    vf, hist = os.path.join(BASE, '00_block_versions.json'), []
    if os.path.exists(vf):
        flat = [(inf.get('date', ''), fn, bn, inf.get('version', ''), inf.get('desc', '')) for fn, blks in json.load(open(vf, encoding='utf-8')).items() for bn, inf in (blks or {}).items()]
        flat.sort(key=lambda x: x[0], reverse=True)
        hist = [f"- `{dt}` **{fn}** [{bn}] ({ver}): {desc}" for dt, fn, bn, ver, desc in flat[:10]]
    s1 = "\n".join([
        f"## 1. Контекст и правила (режим чёрного ящика: `{level.upper()}`)",
        "- **Стандарт имён:** новый код -> `snake_case`, папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. `0_`..`99_` — легаси.",
        "- **Буфер `0_update.py`:** патч <= **5.5 КБ**; после правок `.py` в `# NEXT:` писать `[ЗАПУСТИТЬ] Сервер [2]`.",
        "- **Вкладки (`3_ui.py`):** `1: Игры` (`3_ui_tab3.py`), `2: Тест 1` (`3_ui_tab1.py`), `3: Тест 2` (`3_ui_tab5.py`), `4: Поиск` (`3_ui_tab4.py`), `5: База XML` (`3_ui_tab2.py`).",
        f"- **Базы:** `database.json` = {db_info} | `steam_cache.json` = {sc_info} | `steam_rate.json` = {hp_info} (пороги 15/80/190).",
        "- **JS-глобалы:** `RAW[]`, `GPS3[]`, `REV_M`, `MRK`, `STM_USED`.",
    ])
    return [s1, "## 2. Последние 10 изменений\n" + ("\n".join(hist) if hist else "- нет")]

def generate_start_reports(ver_tag="v1.5", level="basic", focus=None):
    os.makedirs(LOG_DIR, exist_ok=True)
    for old in glob.glob(os.path.join(LOG_DIR, '*')):
        if os.path.isfile(old): os.remove(old)
    mf = os.path.join(BASE, '00_manifest.json')
    manifest = json.load(open(mf, encoding='utf-8')) if os.path.exists(mf) else {}
    blocks = _header_sections(level) + [f"## 3. Реестр модулей (`level={level}`)"] + _module_entries(manifest, level=level, focus=focus)
    now, iso_d = datetime.datetime.now(), datetime.datetime.now().strftime('%Y-%m-%d')
    parts, cur, cur_sz = [], [], 0
    for blk in blocks:
        b_sz = len(blk.encode('utf-8')) + 2
        if cur and cur_sz >= SOFT_BYTES:
            parts.append("\n\n".join(cur)); cur, cur_sz = [blk], b_sz
        else:
            cur.append(blk); cur_sz += b_sz
    if cur: parts.append("\n\n".join(cur))
    saved, tot = [], len(parts)
    for idx, body in enumerate(parts, 1):
        fn = f"{iso_d}_report_blackbox-{level}-{ver_tag}-part-{idx}-of-{tot}.md"
        fp = os.path.join(LOG_DIR, fn)
        full = f"# Чёрный ящик проекта ({now.strftime('%Y-%m-%d %H:%M')}) | {level.upper()} | Часть {idx}/{tot}\n\n" + body.strip() + f"\n\n[END OF PART {idx}/{tot}]\n"
        with open(fp + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(full)
        os.replace(fp + '.tmp', fp)
        saved.append((fn, round(len(full.encode('utf-8')) / 1024, 2)))
    return saved

if __name__ == '__main__':
    for fn, kb in generate_start_reports():
        print(f"[SAVED] 000_Start_log/{fn} ({kb} КБ)")

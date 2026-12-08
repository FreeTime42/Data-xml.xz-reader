# BUILD: v1.2-live-code-header-roles | DATE: 2026-12-08 11:46
# ENCODING: UTF-8 (no BOM)
# CODE: (bootstrap_project_report_generator_v12_reads_live_code_header_roles_u8) — Extracts live module descriptions directly from each file's # CODE: header instead of stale manifest entries
import datetime, glob, json, os, re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE, '000_Start_log')
SOFT_BYTES = 8192

def _sigs_in_chunk(chunk):
    out = []
    for m in re.finditer(r'(?m)^[ \t]*def\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)', chunk):
        out.append(f"{m.group(1)}({m.group(2).strip()})")
    clean_js = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", '""', chunk)
    for m in re.finditer(r'(?m)^[ \t]*function\s+([A-Za-z0-9_$]+)\s*\(([^)]*)\)', clean_js):
        out.append(f"{m.group(1)}({m.group(2).strip()})")
    return out

def _parse_blocks_and_sigs(txt):
    rx = re.compile(r'(?m)^[ \t]*(?:#|//)\s*===\s*BLOCK:\s*([^\s=]+)\s*===[ \t]*\n(.*?)\n[ \t]*(?:#|//)\s*===\s*END BLOCK:\s*\1\s*===', re.S)
    blk_map, pos, outside = [], 0, []
    for m in rx.finditer(txt):
        outside.append(txt[pos:m.start()])
        blk_map.append((m.group(1), _sigs_in_chunk(m.group(2))))
        pos = m.end()
    outside.append(txt[pos:])
    return blk_map, _sigs_in_chunk("\n".join(outside))

def _live_role(txt, fallback=''):
    m_code = re.search(r'(?m)^#\s*CODE:\s*(?:[^\n—]+—\s*)?(.+)$', txt[:600])
    if m_code: return m_code.group(1).strip()
    return fallback

def _module_entries(manifest):
    m_files = (manifest or {}).get('files') or {}
    paths = sorted(glob.glob(os.path.join(BASE, '*.py')))
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in sorted(dirs) if not d.startswith('.') and d not in ('__pycache__', 'local_data', '000_Start_log')]
        if root == BASE: continue
        for fn in sorted(files):
            if fn.endswith('.py'): paths.append(os.path.join(root, fn))
    entries = []
    for fp in paths:
        rel = os.path.relpath(fp, BASE).replace('\\', '/')
        txt = open(fp, encoding='utf-8', errors='replace').read()
        kb = round(os.path.getsize(fp) / 1024, 1)
        mb = re.search(r'(?m)^#\s*BUILD:\s*([^\s|]+)', txt)
        ver = mb.group(1) if mb else 'no-build'
        fb = (m_files.get(rel) or m_files.get(os.path.basename(rel)) or {}).get('role', '')
        role = _live_role(txt, fb)
        blk_map, top_sigs = _parse_blocks_and_sigs(txt)
        lines = [f"### `{rel}` ({ver} | {kb} КБ)"]
        if role: lines.append(f"- Назначение: {role}")
        if top_sigs: lines.append(f"- Вне блоков: `{', '.join(top_sigs)}`")
        for bn, bsigs in blk_map:
            lines.append(f"- Блок `{bn}`: `{', '.join(bsigs) if bsigs else '(разметка/стили)'}`")
        entries.append("\n".join(lines))
    return entries

def _header_sections():
    ld = os.path.join(BASE, 'local_data')
    db_fp, sc_fp, sr_fp = os.path.join(ld, 'data', 'database.json'), os.path.join(ld, 'steam_cache.json'), os.path.join(ld, 'steam_rate.json')
    db_info = "нет"
    if os.path.exists(db_fp):
        try: cnt = len(json.load(open(db_fp, encoding='utf-8')).get('items') or [])
        except Exception: cnt = -1
        db_info = f"{cnt} записей ({round(os.path.getsize(db_fp)/1048576, 1)} МБ)"
    sc_info = "нет"
    if os.path.exists(sc_fp):
        try:
            d = json.load(open(sc_fp, encoding='utf-8'))
            ok = sum(1 for k, v in d.items() if k.startswith('rv:') and isinstance(v, dict) and (v.get('val') or {}).get('ok'))
            tot = sum(1 for k in d if k.startswith('rv:'))
            sc_info = f"{ok} найдено / {tot} проверено ({round(os.path.getsize(sc_fp)/1048576, 2)} МБ)"
        except Exception: sc_info = "ошибка чтения"
    hp_info = "нет"
    if os.path.exists(sr_fp):
        try: hp_info = f"hp={json.load(open(sr_fp, encoding='utf-8')).get('hp')} (пороги 15/80/190)"
        except Exception: pass
    vf, hist = os.path.join(BASE, '00_block_versions.json'), []
    if os.path.exists(vf):
        flat = [(inf.get('date', ''), fn, bn, inf.get('version', ''), inf.get('desc', '')) for fn, blks in json.load(open(vf, encoding='utf-8')).items() for bn, inf in (blks or {}).items()]
        flat.sort(key=lambda x: x[0], reverse=True)
        hist = [f"- `{dt}` **{fn}** [{bn}] ({ver}): {desc}" for dt, fn, bn, ver, desc in flat[:10]]
    s1 = "\n".join([
        "## 1. Правила, конвейер и стандарт именования",
        "- **Стандарт имён:** новый код -> `snake_case` без сокращений (`data_processor.py`), папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. Существующие `0_`..`99_` — легаси.",
        "- **Буфер вставки `0_update.py`:** патч <= **5.5 КБ** на один `# [КУСОК #NN]`; после правок `.py` в `# NEXT:` писать `[ЗАПУСТИТЬ] Сервер [2]`.",
        "- **Валидаторы:** не удалять существующие `def`/`function`, без глухого `except: pass`, шапка `# BUILD / # ENCODING / # CODE` для новых `.py`.",
        "",
        "## 2. Архитектура, контракты данных и глобальные переменные",
        "- **Вкладки (`3_ui.py`):** `1: Игры` (`3_ui_tab3.py`), `2: Тест 1` (`3_ui_tab1.py`), `3: Тест 2` (`3_ui_tab5.py`), `4: Поиск` (`3_ui_tab4.py`), `5: База XML / Настройки` (`3_ui_tab2.py`).",
        "- **Сервер (`3_viewer.py` + `3_bridge.py`):** `/api/data`, `/api/search`, `/api/steam_lim`, `/api/steam_rev`, `/api/steam_revs_all`, `/api/steam_card`, `/api/steam_purge`.",
        f"- **Базы:** `database.json` = {db_info} | `steam_cache.json` = {sc_info} | `steam_rate.json` = {hp_info}.",
        "- **Схема `database.json['items'][i]`:** `{full_title, name, branches[], is_pack, folder_cat, author, size, size_mb, seeds, leeches, downloads}`.",
        "- **Схема `steam_cache.json['rv:<norm_q>']`:** `{ts, val: {ok, id, all:{desc,total,pct}, tags[], soon, pinned}}`.",
        "- **JS-глобалы:** `RAW[]` (все раздачи), `GPS3[]` (ветки вкладки 1), `REV_M` (Map кэша Steam), `MRK` (`{tags,hidden,item_tags}`), `STM_USED` (`200 - hp`).",
    ])
    return [s1, "## 3. Последние 10 изменений (`00_block_versions.json`)\n" + ("\n".join(hist) if hist else "- нет записей")]

def generate_start_reports(ver_tag="v1.2"):
    os.makedirs(LOG_DIR, exist_ok=True)
    for old in glob.glob(os.path.join(LOG_DIR, '*')):
        if os.path.isfile(old): os.remove(old)
    mf = os.path.join(BASE, '00_manifest.json')
    manifest = json.load(open(mf, encoding='utf-8')) if os.path.exists(mf) else {}
    blocks = _header_sections() + ["## 4. Реестр модулей, блоков и сигнатур функций"] + _module_entries(manifest)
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
        fn = f"{iso_d}_report_start-context-{ver_tag}-part-{idx}-of-{tot}.md"
        fp = os.path.join(LOG_DIR, fn)
        full = f"# Стартовый отчёт проекта ({now.strftime('%Y-%m-%d %H:%M')}) | {ver_tag} | Часть {idx}/{tot}\n\n" + body.strip() + f"\n\n[END OF PART {idx}/{tot}]\n"
        with open(fp + '.tmp', 'w', encoding='utf-8', newline='\n') as f: f.write(full)
        os.replace(fp + '.tmp', fp)
        saved.append((fn, round(len(full.encode('utf-8')) / 1024, 2)))
    return saved

if __name__ == '__main__':
    for fn, kb in generate_start_reports():
        print(f"[SAVED] 000_Start_log/{fn} ({kb} КБ)")

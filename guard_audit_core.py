# BUILD: v1.5-show-block-versions-in-root-dump | DATE: 2026-12-10 12:11
# ENCODING: UTF-8 (no BOM)
# CODE: (guard_audit_core_v15_shows_block_versions_in_root_dump_u8) — Reads 00_block_versions.json to display actual block versions alongside file header build tags in the root directory snapshot

import ast, glob, hashlib, json, os, re, subprocess, sys, time
from datetime import datetime

JS_IGN = {'if', 'for', 'while', 'switch', 'return', 'function', 'Number', 'String', 'Boolean', 'Math', 'Date', 'JSON', 'Array', 'Object', 'Set', 'Map', 'RegExp', 'parseInt', 'parseFloat', 'encodeURIComponent', 'decodeURIComponent', 'alert', 'confirm', 'prompt', 'setTimeout', 'clearTimeout'}
HOOKS = {'check_hash', 'check_size', 'apply_target', 'check_code', 'run_with_trace', 'build_manifest', 'show_map', 'analyze_file', 'run_health', 'run_full_audit', 'call_legacy'}

def _fmt_sz(sz):
    return f"{sz / 1048576:.1f} МБ" if sz >= 1048576 else f"{sz / 1024:.1f} КБ"

def _scan_funcs(txt):
    py_f, js_f = [], []
    try: py_f = [n.name for n in ast.parse(txt).body if isinstance(n, ast.FunctionDef)]
    except Exception: pass
    for a, b in re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', txt):
        nm = a or b
        if nm and nm not in js_f: js_f.append(nm)
    return py_f, js_f

def _steam_summary(base):
    ld = os.path.join(base, 'local_data')
    rf, cf = os.path.join(ld, 'steam_rate.json'), os.path.join(ld, 'steam_cache.json')
    hp_s = "HP: нет данных"
    if os.path.exists(rf):
        try:
            d = json.load(open(rf, encoding='utf-8'))
            cur = min(200.0, max(15.0, float(d.get('hp', 200.0)) + max(0.0, time.time() - float(d.get('ts', time.time()))) * (185.0 / 300.0)))
            hp_s = f"HP: `{cur:.1f}/200`"
        except Exception: pass
    if not os.path.exists(cf): return f"- **Steam статус:** {hp_s} | кэш отсутствует"
    try:
        sc = json.load(open(cf, encoding='utf-8'))
        ok_c = sum(1 for k, v in sc.items() if k.startswith('rv:') and isinstance(v, dict) and (v.get('val') or {}).get('ok'))
        bad_c = sum(1 for k, v in sc.items() if k.startswith('rv:') and isinstance(v, dict) and not (v.get('val') or {}).get('ok'))
        return f"- **Steam статус:** {hp_s} | в кэше: зелёных `{ok_c}`, красных `{bad_c}`, записей `{len(sc)}`"
    except Exception as e:
        return f"- **Steam статус:** {hp_s} | ошибка кэша: {e}"

def build_audit_parts(base_dir):
    base = base_dir or os.path.dirname(os.path.abspath(__file__))
    cnt, findings = {'g': 0, 'y': 0, 'r': 0}, []
    def add(lvl, tag, msg):
        cnt[lvl] += 1
        if lvl != 'g': findings.append((0 if lvl == 'r' else 1, f"- **[{tag}]** {msg}"))

    rm = subprocess.run([sys.executable, os.path.join(base, '0_map.py'), '--check'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if rm.returncode != 0: add('r', 'КРС', f"Манифест сломан: {(rm.stderr or rm.stdout).strip()}")
    else: add('g', 'ЗЕЛ', "0_map.py --check OK")

    mp, vp = os.path.join(base, '00_manifest.json'), os.path.join(base, '00_block_versions.json')
    man = json.load(open(mp, encoding='utf-8')).get('files', {}) if os.path.exists(mp) else {}
    bvers = json.load(open(vp, encoding='utf-8')) if os.path.exists(vp) else {}
    py_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(base), '*.py')))
    srcs = {fn: open(os.path.join(base, fn), encoding='utf-8', errors='replace').read() for fn in py_files}
    local_mods = {fn[:-3] for fn in py_files}
    all_callables = set()

    for fn in py_files:
        txt = srcs[fn]
        py_f, js_f = _scan_funcs(txt)
        all_callables.update(py_f); all_callables.update(js_f)
        mi = man.get(fn)
        if not mi: add('r', 'КРС', f"{fn}: отсутствует в манифесте")
        else:
            exp = len(mi.get('functions', []))
            if abs(exp - len(py_f)) > 1 and abs(exp - (len(py_f) + len(js_f))) > 1:
                add('r', 'КРС', f"{fn}: расхождение функций (код={len(py_f)}+{len(js_f)}js, манифест={exp})")
            else: add('g', 'ЗЕЛ', f"{fn}: манифест OK")
        try:
            tree = ast.parse(txt)
            for nd in ast.walk(tree):
                if isinstance(nd, ast.ImportFrom) and nd.level == 0 and nd.module:
                    m0 = nd.module.split('.')[0]
                    if m0[:1].isdigit() and m0 not in local_mods: add('r', 'КРС', f"{fn}: битый импорт '{m0}'")
        except Exception as e:
            add('r', 'КРС', f"{fn}: ошибка синтаксиса {e}")

    leg_names = set(man.get('99_legacy_archive.py', {}).get('functions', []))
    stripped = {fn: re.sub(r'(?:^[ \t]*def\s+|function\s+|const\s+)[A-Za-z0-9_$]+', '__DEF__', txt, flags=re.M) for fn, txt in srcs.items()}
    tokens = set(re.findall(r'\b([A-Za-z_$][A-Za-z0-9_$]*)\b', "\n".join(stripped.values())))
    for fn, info in sorted(man.items()):
        if info.get('legacy'): continue
        for f in info.get('functions', []):
            if f not in HOOKS and f not in leg_names and not f.startswith('_') and f not in tokens:
                add('y', 'ОРН', f"Мёртвая функция `{f}` в `{fn}`")

    for fn, txt in srcs.items():
        for h1, h2 in re.findall(r'\b(?:onclick|onchange|oninput)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', txt):
            for m in re.finditer(r'(?<![.\w$])([A-Za-z_$][A-Za-z0-9_$]*)\s*\(', h1 or h2):
                if m.group(1) not in JS_IGN and m.group(1) not in all_callables:
                    add('r', 'КРС', f"{fn}: HTML-вызов `{m.group(1)}()` не найден")

    dd, xd = os.path.join(base, 'local_data', 'data'), os.path.join(base, 'local_data', 'xml')
    xzs, dbs = glob.glob(os.path.join(glob.escape(xd), '*.xml.xz')), glob.glob(os.path.join(glob.escape(xd), '*.db'))
    db_rows = []
    for lbl, fp in [
        ('database.json', os.path.join(dd, 'database.json')),
        ('user_marks.json', os.path.join(dd, 'user_marks.json')),
        ('steam_cache.json', os.path.join(base, 'local_data', 'steam_cache.json')),
        ('steam_clean.txt.xz', os.path.join(dd, 'steam_clean.txt.xz')),
        ('rutracker.xml.xz', max(xzs, key=os.path.getmtime) if xzs else os.path.join(xd, 'rutracker.xml.xz')),
        ('rutracker.db', max(dbs, key=os.path.getmtime) if dbs else os.path.join(xd, 'rutracker.db')),
    ]:
        if not os.path.exists(fp) or os.path.getsize(fp) == 0:
            add('r', 'КРС', f"База `{lbl}` отсутствует или пуста")
            db_rows.append(f"- `{lbl}`: **ОТСУТСТВУЕТ**")
        else:
            st = os.stat(fp)
            add('g', 'ЗЕЛ', f"{lbl} OK")
            db_rows.append(f"- `{lbl}`: `{_fmt_sz(st.st_size)}` | `{datetime.fromtimestamp(st.st_mtime).strftime('%d.%m.%Y %H:%M')}`")

    findings.sort(key=lambda x: x[0])
    st_lbl = "ВСЁ ОТЛИЧНО" if (cnt['r'] == 0 and cnt['y'] == 0) else ("ЕСТЬ ПРЕДУПРЕЖДЕНИЯ" if cnt['r'] == 0 else "ANTI-LIE: ОБНАРУЖЕНЫ ОШИБКИ")
    top = [
        f"### Итог здоровья и Anti-Lie ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n",
        f"- **Статус:** `{cnt['g']} ЗЕЛ` | `{cnt['y']} ОРН` | `{cnt['r']} КРС` — **{st_lbl}**",
        _steam_summary(base),
        "\n#### Предупреждения и ошибки (по критичности)\n" + ("\n".join(x[1] for x in findings[:30]) if findings else "- *(ошибок и предупреждений нет)*"),
        "\n#### Состояние баз данных\n" + "\n".join(db_rows),
    ]

    root_files = []
    for fn in os.listdir(base):
        fp = os.path.join(base, fn)
        if not os.path.isfile(fp): continue
        raw = open(fp, 'rb').read()
        st = os.stat(fp)
        bv = bvers.get(fn)
        if isinstance(bv, dict) and any(k != 'full' for k in bv):
            ver = ", ".join(f"{k}:{v.get('version')}" for k, v in bv.items() if k != 'full' and isinstance(v, dict))
        else:
            ver = m.group(1) if (m := re.search(r'#\s*BUILD:\s*([^\s|]+)', raw[:500].decode('utf-8', errors='replace'))) else '-'
        root_files.append((st.st_mtime, fn, st.st_size, ver, hashlib.sha256(raw).hexdigest()[:8]))
    root_files.sort(key=lambda x: -x[0])
    bottom = f"#### Файлы главного каталога ({len(root_files)} шт., по дате изменения)\n" + "\n".join(
        f"- `{datetime.fromtimestamp(mt).strftime('%Y-%m-%d %H:%M:%S')}` | `{fn}` ({_fmt_sz(sz)}) | `{ver}` | `{crc}`"
        for mt, fn, sz, ver, crc in root_files
    )
    return "\n".join(top), bottom

def run_full_audit(base_dir):
    top, bottom = build_audit_parts(base_dir)
    return f"{top}\n\n{bottom}"

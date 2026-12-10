# BUILD: v1.0-unified-sysinfo-and-health-audit-core | DATE: 2026-12-10 11:46
# ENCODING: UTF-8 (no BOM)
# CODE: (guard_audit_core_v10_unifies_sysinfo_and_health_check_u8) — Combines 96_sys_info root/module snapshot and 97_health_check 3-level Anti-Lie integrity audit into a reusable module for task_guard.py

import ast, glob, hashlib, json, os, re, subprocess, sys
from datetime import datetime

JS_IGN = {'if', 'for', 'while', 'switch', 'return', 'function', 'Number', 'String', 'Boolean', 'Math', 'Date', 'JSON', 'Array', 'Object', 'Set', 'Map', 'RegExp', 'parseInt', 'parseFloat', 'encodeURIComponent', 'decodeURIComponent', 'alert', 'confirm', 'prompt', 'setTimeout', 'clearTimeout'}
HOOKS = {'check_hash', 'check_size', 'apply_target', 'check_code', 'run_with_trace', 'build_manifest', 'show_map', 'analyze_file', 'run_health', 'run_full_audit'}

def _fmt_sz(sz):
    return f"{sz / 1048576:.1f} МБ" if sz >= 1048576 else f"{sz / 1024:.1f} КБ"

def _count_funcs(txt):
    funcs = []
    try:
        funcs = [n.name for n in ast.parse(txt).body if isinstance(n, ast.FunctionDef)]
    except Exception:
        pass
    for a, b in re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', txt):
        nm = a or b
        if nm and nm not in funcs: funcs.append(nm)
    return funcs

def run_full_audit(base_dir):
    base = base_dir or os.path.dirname(os.path.abspath(__file__))
    cnt = {'g': 0, 'y': 0, 'r': 0}
    issues = []
    def add(lvl, tag, msg):
        cnt[lvl] += 1
        if lvl != 'g':
            issues.append(f"- **[{tag}]** {msg}")

    rm = subprocess.run([sys.executable, os.path.join(base, '0_map.py'), '--check'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if rm.returncode != 0: add('r', 'КРС', f"Манифест сломан: {(rm.stderr or rm.stdout).strip()}")
    else: add('g', 'ЗЕЛ', "0_map.py --check OK")

    mp, vp = os.path.join(base, '00_manifest.json'), os.path.join(base, '00_block_versions.json')
    man = json.load(open(mp, encoding='utf-8')).get('files', {}) if os.path.exists(mp) else {}
    vers = json.load(open(vp, encoding='utf-8')) if os.path.exists(vp) else {}
    py_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(base), '*.py')))
    srcs = {fn: open(os.path.join(base, fn), encoding='utf-8', errors='replace').read() for fn in py_files}
    local_mods = {fn[:-3] for fn in py_files}
    all_js = set()

    for fn in py_files:
        txt = srcs[fn]
        rf = _count_funcs(txt); all_js.update(rf)
        mi = man.get(fn)
        if not mi: add('r', 'КРС', f"{fn}: отсутствует в манифесте")
        elif abs(len(mi.get('functions', [])) - len(rf)) > 2:
            add('r', 'КРС', f"{fn}: расхождение функций (код={len(rf)}, манифест={len(mi.get('functions', []))})")
        else: add('g', 'ЗЕЛ', f"{fn}: манифест OK")
        try:
            tree = ast.parse(txt)
            for nd in ast.walk(tree):
                if isinstance(nd, ast.ImportFrom) and nd.level == 0 and nd.module:
                    m0 = nd.module.split('.')[0]
                    if m0[:1].isdigit() and m0 not in local_mods: add('r', 'КРС', f"{fn}: битый импорт '{m0}'")
        except Exception as e:
            add('r', 'КРС', f"{fn}: ошибка синтаксиса {e}")

    stripped = {fn: re.sub(r'(?:^[ \t]*def\s+|function\s+|const\s+)[A-Za-z0-9_$]+', '__DEF__', txt, flags=re.M) for fn, txt in srcs.items()}
    tokens = set(re.findall(r'\b([A-Za-z_$][A-Za-z0-9_$]*)\b', "\n".join(stripped.values())))
    for fn, info in sorted(man.items()):
        for f in info.get('functions', []):
            if f not in HOOKS and not f.startswith('_') and f not in tokens:
                add('y', 'ОРН', f"Мёртвая функция `{f}` в `{fn}`")

    for fn, txt in srcs.items():
        for h1, h2 in re.findall(r'\b(?:onclick|onchange|oninput)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', txt):
            for m in re.finditer(r'(?<![.\w$])([A-Za-z_$][A-Za-z0-9_$]*)\s*\(', h1 or h2):
                if m.group(1) not in JS_IGN and m.group(1) not in all_js:
                    add('r', 'КРС', f"{fn}: HTML-вызов `{m.group(1)}()` не найден в JS")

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
            dt_s = datetime.fromtimestamp(st.st_mtime).strftime('%d.%m.%Y %H:%M')
            add('g', 'ЗЕЛ', f"{lbl} OK")
            db_rows.append(f"- `{lbl}`: `{_fmt_sz(st.st_size)}` | `{dt_s}`")

    root_files = []
    for fn in os.listdir(base):
        fp = os.path.join(base, fn)
        if not os.path.isfile(fp): continue
        raw = open(fp, 'rb').read()
        st = os.stat(fp)
        ver = m.group(1) if (m := re.search(r'#\s*BUILD:\s*([^\s|]+)', raw[:500].decode('utf-8', errors='replace'))) else '-'
        crc = hashlib.sha256(raw).hexdigest()[:8]
        root_files.append((st.st_mtime, fn, st.st_size, ver, crc))
    root_files.sort(key=lambda x: -x[0])

    st_lbl = "ВСЁ ОТЛИЧНО" if (cnt['r'] == 0 and cnt['y'] == 0) else ("ЕСТЬ ПРЕДУПРЕЖДЕНИЯ" if cnt['r'] == 0 else "ANTI-LIE: ОБНАРУЖЕНЫ ОШИБКИ")
    out = [
        f"### Авто-аудит здоровья и слепок проекта ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})\n",
        f"- **Итог Anti-Lie:** `{cnt['g']} ЗЕЛ` | `{cnt['y']} ОРН` | `{cnt['r']} КРС` — **{st_lbl}**",
    ]
    if issues:
        out.append("\n#### Предупреждения и ошибки\n" + "\n".join(issues[:25]))
    out.append("\n#### Состояние баз данных\n" + "\n".join(db_rows))
    out.append(f"\n#### Файлы главного каталога ({len(root_files)} шт., по дате изменения)\n" + "\n".join(
        f"- `{datetime.fromtimestamp(mt).strftime('%Y-%m-%d %H:%M:%S')}` | `{fn}` ({_fmt_sz(sz)}) | `{ver}` | `{crc}`"
        for mt, fn, sz, ver, crc in root_files
    ))
    return "\n".join(out)

# BUILD: v2.0-anti-lie-3-level-guard | DATE: 2026-12-06 18:27
# ENCODING: UTF-8 (no BOM)
# CODE: (health_check_97_v20_anti_lie_3_level_system_u8) — Implements Level 1 dead-code scan, Level 2 0_map.py --check integrity verification, Level 3 broken imports/onclick check, and Anti-Lie red flag alert
import ast, datetime, glob, importlib.util, json, msvcrt, os, re, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
G, Y, R, C, Z = '\033[92m', '\033[93m', '\033[91m', '\033[96m', '\033[0m'
JS_IGNORE = {'if', 'for', 'while', 'switch', 'return', 'function', 'Number', 'String', 'Boolean', 'Math', 'Date', 'JSON', 'Array', 'Object', 'Set', 'Map', 'RegExp', 'parseInt', 'parseFloat', 'encodeURIComponent', 'decodeURIComponent', 'alert', 'confirm', 'prompt', 'setTimeout', 'clearTimeout'}
HOOK_FUNCS = {'check_hash', 'check_size', 'apply_target', 'check_code', 'run_with_trace', 'build_manifest', 'show_map', 'analyze_file', 'run_health'}

def _count_funcs(txt):
    funcs = []
    try:
        tree = ast.parse(txt)
        funcs = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    except Exception:
        pass
    js_f = re.findall(r'(?:function\s+([A-Za-z0-9_$]+)\s*\(|const\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>)', txt)
    for a, b in js_f:
        nm = a or b
        if nm and nm not in funcs: funcs.append(nm)
    return funcs

def _copy_clip(txt):
    try:
        sp = importlib.util.spec_from_file_location("updio", os.path.join(BASE, "0_upd_io.py"))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        m.to_clip(txt)
        return True
    except Exception:
        return False

def _check_dead_code(srcs, man, add):
    stripped = {}
    for fn, txt in srcs.items():
        s = re.sub(r'^[ \t]*def\s+[A-Za-z0-9_]+\s*\(', 'def __DEF__(', txt, flags=re.M)
        s = re.sub(r'function\s+[A-Za-z0-9_$]+\s*\(', 'function __DEF__(', s)
        s = re.sub(r'const\s+[A-Za-z0-9_$]+\s*=\s*(?:async\s*)?(?:\([^)]*\)|[A-Za-z0-9_$]+)\s*=>', 'const __DEF__ =', s)
        stripped[fn] = s
    corpus = "\n".join(stripped.values())
    tokens = set(re.findall(r'\b([A-Za-z_$][A-Za-z0-9_$]*)\b', corpus))
    dead = []
    for fn, info in sorted(man.items()):
        for f in info.get('functions', []):
            if f in HOOK_FUNCS or f.startswith('_'): continue
            if f not in tokens:
                dead.append((fn, f))
    if not dead:
        add('g', 'ЗЕЛ', "Мёртвых функций не обнаружено (все функции из манифеста используются)")
    else:
        for fn, f in dead[:15]:
            add('y', 'ОРН', f"Функция {f} ({fn}): не вызывается (возможный мёртвый код)")

def _check_html_and_imports(srcs, py_files, all_js_funcs, add):
    local_mods = {fn[:-3] for fn in py_files}
    bad_imp, total_links, bad_links = 0, 0, 0
    for fn in py_files:
        txt = srcs[fn]
        try:
            compile(txt, fn, 'exec')
            tree = ast.parse(txt)
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    m0 = node.module.split('.')[0]
                    if m0[:1].isdigit() and m0 not in local_mods:
                        bad_imp += 1
                        add('r', 'КРС', f"{fn:<20} | Импорт '{m0}' не найден")
        except Exception as e:
            bad_imp += 1
            add('r', 'КРС', f"{fn:<20} | СБОЙ: {type(e).__name__}: {e}")
        handlers = re.findall(r'\b(?:onclick|onchange|oninput)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')', txt)
        f_links, f_bad = 0, 0
        for h1, h2 in handlers:
            code = h1 or h2
            for m in re.finditer(r'(?<![.\w$])([A-Za-z_$][A-Za-z0-9_$]*)\s*\(', code):
                callee = m.group(1)
                if callee in JS_IGNORE: continue
                f_links += 1; total_links += 1
                if callee not in all_js_funcs:
                    f_bad += 1; bad_links += 1
                    add('r', 'КРС', f"{fn:<20} | Ссылка onclick=\"{callee}\" не найдена в JS")
        if f_links > 0 and f_bad == 0:
            add('g', 'ЗЕЛ', f"{fn:<20} | все {f_links} HTML-ссылок (onclick/onchange) корректны")
    if bad_imp == 0:
        add('g', 'ЗЕЛ', f"Все {len(py_files)} модулей прошли проверку синтаксиса и локальных импортов")

def run_health():
    now_s = datetime.datetime.now().strftime('%d.%m.%Y %H:%M:%S')
    p_lines, cnt = [], {'g': 0, 'y': 0, 'r': 0}

    def pr(c_txt, p_txt=None):
        print(c_txt, flush=True)
        p_lines.append(c_txt if p_txt is None else p_txt)

    def add(lvl, tag, msg):
        cnt[lvl] += 1
        col = G if lvl == 'g' else (Y if lvl == 'y' else R)
        pr(f"  {col}[{tag}]{Z} {msg}", f"  [{tag}] {msg}")

    pr(f"{C}=== ЗДОРОВЬЕ ПРОЕКТА И ANTI-LIE АУДИТ ({now_s}) ==={Z}", f"=== ЗДОРОВЬЕ ПРОЕКТА И ANTI-LIE АУДИТ ({now_s}) ===")
    pr(f"\n{C}[УРОВЕНЬ 1] ЦЕЛОСТНОСТЬ МАНИФЕСТА (0_map.py --check)...{Z}", "\n[УРОВЕНЬ 1: ЦЕЛОСТНОСТЬ МАНИФЕСТА]")
    res_map = subprocess.run([sys.executable, os.path.join(BASE, '0_map.py'), '--check'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if res_map.returncode != 0:
        add('r', 'КРС', f"МАНИФЕСТ СЛОМАН: build_manifest() вернул ошибку: {(res_map.stderr or res_map.stdout).strip()}")
    else:
        add('g', 'ЗЕЛ', "0_map.py --check выполнен успешно (манифест валиден)")

    mp, vp = os.path.join(BASE, '00_manifest.json'), os.path.join(BASE, '00_block_versions.json')
    man = json.load(open(mp, encoding='utf-8')).get('files', {}) if os.path.exists(mp) else {}
    vers = json.load(open(vp, encoding='utf-8')) if os.path.exists(vp) else {}
    py_files = sorted(os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(BASE), '*.py')))
    srcs = {fn: open(os.path.join(BASE, fn), encoding='utf-8', errors='replace').read() for fn in py_files}
    all_js_funcs = set()

    for fn in py_files:
        real_f = _count_funcs(srcs[fn])
        all_js_funcs.update(real_f)
        m_info = man.get(fn)
        v_map = vers.get(fn, {})
        v_str = ", ".join(f"{k}:{v.get('version')}" for k, v in v_map.items()) if v_map else "база"
        if not m_info:
            add('r', 'КРС', f"{fn:<20} | НЕТ В МАНИФЕСТЕ")
            continue
        exp_f = m_info.get('functions', [])
        diff = abs(len(exp_f) - len(real_f))
        if diff == 0:
            add('g', 'ЗЕЛ', f"{fn:<20} | блоков: {len(m_info.get('blocks', []))} | функций: {len(real_f)} | {v_str} | OK")
        elif diff <= 2:
            add('y', 'ОРН', f"{fn:<20} | функций: {len(real_f)} (в манифесте {len(exp_f)}) | {v_str} | WARN")
        else:
            add('r', 'КРС', f"{fn:<20} | Манифест устарел: в коде {len(real_f)} функций, в манифесте {len(exp_f)}")

    pr(f"\n{C}[УРОВЕНЬ 2] ПОИСК МЁРТВЫХ ФУНКЦИЙ (DEAD CODE)...{Z}", "\n[УРОВЕНЬ 2: МЁРТВЫЕ ФУНКЦИИ]")
    _check_dead_code(srcs, man, add)

    pr(f"\n{C}[УРОВЕНЬ 3] ИМПОРТЫ, HTML-ССЫЛКИ И БАЗЫ ДАННЫХ...{Z}", "\n[УРОВЕНЬ 3: ИМПОРТЫ, HTML-ССЫЛКИ И БАЗЫ]")
    _check_html_and_imports(srcs, py_files, all_js_funcs, add)

    xd, dd = os.path.join(BASE, 'local_data', 'xml'), os.path.join(BASE, 'local_data', 'data')
    xzs = glob.glob(os.path.join(glob.escape(xd), '*.xml.xz'))
    dbs = glob.glob(os.path.join(glob.escape(xd), '*.db'))
    targets = [
        ('database.json', os.path.join(dd, 'database.json')),
        ('user_marks.json', os.path.join(dd, 'user_marks.json')),
        ('steam_cache.json', os.path.join(BASE, 'local_data', 'steam_cache.json')),
        ('rutracker.xml.xz', max(xzs, key=os.path.getmtime) if xzs else os.path.join(xd, 'rutracker.xml.xz')),
        ('rutracker.db', max(dbs, key=os.path.getmtime) if dbs else os.path.join(xd, 'rutracker.db')),
    ]
    now_ts = datetime.datetime.now().timestamp()
    for lbl, fp in targets:
        if not os.path.exists(fp):
            add('r', 'КРС', f"{lbl:<20} | НЕТ ФАЙЛА ({os.path.basename(fp)})")
            continue
        sz = os.path.getsize(fp)
        if sz == 0:
            add('r', 'КРС', f"{lbl:<20} | ПУСТОЙ ФАЙЛ (0 КБ)")
            continue
        mt = os.path.getmtime(fp)
        days = int((now_ts - mt) // 86400)
        dt_s = datetime.datetime.fromtimestamp(mt).strftime('%d.%m.%Y')
        sz_s = f"{sz / 1048576:.1f} МБ" if sz >= 1048576 else f"{sz / 1024:.1f} КБ"
        if days > 7:
            add('y', 'ОРН', f"{lbl:<20} | УСТАРЕЛ ({days} дн.) | {sz_s} | {dt_s}")
        else:
            add('g', 'ЗЕЛ', f"{lbl:<20} | OK ({sz_s}, {dt_s})")

    st_col = G if cnt['r'] == 0 and cnt['y'] == 0 else (Y if cnt['r'] == 0 else R)
    st_txt = "ВСЁ ОТЛИЧНО" if (cnt['r'] == 0 and cnt['y'] == 0) else ("ЕСТЬ ПРЕДУПРЕЖДЕНИЯ" if cnt['r'] == 0 else "ТРЕБУЕТСЯ ВНИМАНИЕ")
    summary = f"[ИТОГ]: {cnt['g']} ЗЕЛ, {cnt['y']} ОРН, {cnt['r']} КРС — {st_txt}"
    pr(f"\n{st_col}{summary}{Z}", f"\n{summary}")
    if cnt['r'] > 0:
        lie_msg = f"ОБМАН ОБНАРУЖЕН: ИИ сказал что всё работает, но есть {cnt['r']} красных флагов"
        pr(f"{R}{lie_msg}{Z}", lie_msg)
    if _copy_clip("\n".join(p_lines)):
        print(f"\n{C}[📋] Отчёт скопирован в буфер обмена (можно вставить в чат через Ctrl+V).{Z}", flush=True)

if __name__ == '__main__':
    run_health()
    while msvcrt.kbhit(): msvcrt.getch()
    print("\nНажмите ПРОБЕЛ или ENTER, чтобы вернуться в меню...", flush=True)
    while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

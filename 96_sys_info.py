# BUILD: v1.5-crash-proof-report | DATE: 2026-12-05 11:19 | ENCODING: UTF-8 (no BOM)
# CODE: (sys_info_96_v15_adds_top_level_traceback_guard_and_safe_io_u8) — Compact (<5KB) report generator with traceback guard so console window never closes silently on error
import datetime, glob, hashlib, json, msvcrt, os, re, subprocess, sys, traceback
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR, XML_DIR, TXT_DIR = os.path.join(BASE, 'local_data', 'data'), os.path.join(BASE, 'local_data', 'xml'), os.path.join(BASE, 'local_data', 'textData')
REP_FILE = os.path.join(BASE, 'local_data', 'sys_report.txt')

def safe_sz(p):
    try: return os.path.getsize(p)
    except OSError: return 0

def fmt_sz(sz): return f"{sz/1048576:.1f} МБ" if sz >= 1048576 else f"{sz/1024:.1f} КБ"

def f_info(p):
    try: dt = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%d.%m %H:%M')
    except OSError: dt = '--.-- --:--'
    return f"{os.path.basename(p)} ({fmt_sz(safe_sz(p))}, {dt})"

def build_dir():
    out, skip = ["\n[СТРУКТУРА ПАПОК И ФАЙЛОВ]"], {'.git', '__pycache__', '.vscode'}
    for nm in sorted(os.listdir(BASE)):
        if nm in skip: continue
        p = os.path.join(BASE, nm)
        out.append(f"  [FILE] {nm:<24} {fmt_sz(safe_sz(p))}" if os.path.isfile(p) else f"  [DIR]  {nm}/")
    loc = os.path.join(BASE, 'local_data')
    if os.path.exists(loc):
        for root, dirs, files in os.walk(loc):
            dirs[:] = sorted(d for d in dirs if d not in skip)
            rel = os.path.relpath(root, loc)
            ind = "    " * ((0 if rel == '.' else rel.count(os.sep) + 1) + 1)
            if rel != '.':
                tot = sum(safe_sz(os.path.join(root, f)) for f in files)
                out.append(f"{ind}[DIR] {os.path.basename(root)}/ ({len(files)} ф., {fmt_sz(tot)})")
            oth = sorted(f for f in files if not f.endswith('.txt'))
            for f in oth[:20]: out.append(f"{ind}  - {f:<26} {fmt_sz(safe_sz(os.path.join(root, f)))}")
            if len(oth) > 20: out.append(f"{ind}  ... ещё: {len(oth) - 20}")
    return out

def build_report():
    ts = datetime.datetime.now().strftime('%d.%m.%Y %H:%M:%S')
    out = [f"=== ОТЧЁТ ПРОЕКТА ({ts}) | Python {sys.version.split()[0]} ===", "\n[МОДУЛИ]"]
    for p in sorted(glob.glob(os.path.join(glob.escape(BASE), '*.py'))):
        with open(p, 'rb') as f: raw = f.read()
        txt = raw.decode('utf-8', errors='replace')
        ver = m.group(1) if (m := re.search(r'#\s*BUILD:\s*([^\s|]+)', txt[:500])) else '-'
        crc = hashlib.sha256(raw).hexdigest()[:8]
        blks = re.findall(r'(?m)^[ \t]*(?:#|//)\s*===\s*BLOCK:\s*([^\s=]+)', txt)
        out.append(f"  {os.path.basename(p):<18} | {ver:<32} | {len(raw)/1024:4.1f} КБ | {crc}" + (f" | {','.join(blks)}" if blks else ""))
    out.append("\n[БАЗЫ И ДАННЫЕ]")
    for pat, lbl in [('*.xml.xz', 'Архив XML'), ('*.db', 'SQLite БД')]:
        fs = glob.glob(os.path.join(glob.escape(XML_DIR), pat))
        out.append(f"  {lbl:<12}: " + (", ".join(f_info(x) for x in fs) if fs else "нет"))
    jp, mp = os.path.join(DATA_DIR, 'database.json'), os.path.join(DATA_DIR, 'user_marks.json')
    if os.path.exists(jp):
        try:
            with open(jp, 'r', encoding='utf-8') as f: jd = json.load(f)
            out.append(f"  database.json: {len(jd.get('items', []))} зап. | {jd.get('updated_at', '-')} ({safe_sz(jp)//1024} КБ)")
        except Exception as e: out.append(f"  database.json: ОШИБКА ({e})")
    if os.path.exists(mp):
        try:
            with open(mp, 'r', encoding='utf-8') as f: md = json.load(f)
            out.append(f"  user_marks  : тегов={len(md.get('tags', []))}, скрыто={len(md.get('hidden', []))}, помечено={len(md.get('item_tags', {}))}")
        except Exception as e: out.append(f"  user_marks  : ОШИБКА ({e})")
    txt_cnt = sum(len([x for x in fs if x.endswith('.txt')]) for _, _, fs in os.walk(TXT_DIR)) if os.path.exists(TXT_DIR) else 0
    out.append(f"  textData    : {txt_cnt} файлов .txt")
    out.extend(build_dir())
    out.append("\n=== КОНЕЦ ОТЧЁТА ===")
    return "\n".join(out)

try:
    rep = build_report()
    print(rep)
    os.makedirs(os.path.dirname(REP_FILE), exist_ok=True)
    with open(REP_FILE, 'w', encoding='utf-8') as f: f.write(rep)
    try: subprocess.run(['clip'], input=rep.encode('utf-16le'), check=True); print(f"\n\033[92m[✔ OK] В буфере (Ctrl+V) и в {REP_FILE}\033[0m")
    except Exception as e: print(f"\n[!] Сохранено в {REP_FILE}: {e}")
except Exception:
    print(f"\033[91m[ОШИБКА 96]\n{traceback.format_exc()}\033[0m")

while msvcrt.kbhit(): msvcrt.getch()
print("\nНажмите ПРОБЕЛ или ENTER, чтобы закрыть окно...", flush=True)
while msvcrt.getch() not in (b' ', b'\r', b'\n'): pass

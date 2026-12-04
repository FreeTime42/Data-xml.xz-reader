# -*- coding: utf-8 -*-
# TARGET: 2_grab.py
# BUILD: v3.1-compact-under-5kb | DATE: 2026-12-04 23:28 | ENCODING: UTF-8 (no BOM)
# CODE: (grab_2_v31_compacts_code_below_5kb_limit_u8) — Fits under 5 KB while keeping UTF-8 byte check and with-open
import ctypes, hashlib, msvcrt, os, re, subprocess, sys, time
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
os.system('')

G, O, R, C, X = '\033[92m', '\033[38;5;208m', '\033[91m', '\033[96m', '\033[0m'
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_ROOT = os.path.join(BASE, 'local_data', 'textData')
os.makedirs(DATA_ROOT, exist_ok=True)

u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
u32.OpenClipboard.argtypes = [ctypes.c_void_p]
u32.GetClipboardData.argtypes = [ctypes.c_uint]; u32.GetClipboardData.restype = ctypes.c_void_p
k32.GlobalLock.argtypes = [ctypes.c_void_p]; k32.GlobalLock.restype = ctypes.c_void_p
k32.GlobalUnlock.argtypes = [ctypes.c_void_p]

def get_clip():
    if not u32.OpenClipboard(None): return ''
    try:
        if not (h := u32.GetClipboardData(13)) or not (p := k32.GlobalLock(h)): return ''
        try: return ctypes.wstring_at(p).encode('utf-8', 'replace').decode('utf-8')
        finally: k32.GlobalUnlock(h)
    finally: u32.CloseClipboard()

def clean_fn(s):
    s = re.sub(r'[\x00-\x1f\\/*?:"<>|]', ' ', re.sub(r'^Новая\s+тема\s*', '', s or '', flags=re.I))
    return re.sub(r'\s+', ' ', s).strip()[:60].rstrip(' .') or 'Без_названия'

def is_forum(t):
    if any(k in t.lstrip()[:300] for k in ('# TARGET:', '# -*- coding:', 'import ', 'def ')): return False, 'Код Python'
    if len(t) < 1800: return False, f'Короткий ({len(t)})'
    if sum(1 for w in ('Главная', 'Трекер', 'Поиск', 'Правила', 'FAQ', 'Список форумов') if w in t) < 3 or '»' not in t: return False, 'Нет шапки'
    if not (('Торрент' in t and ('Отв.' in t or 'Посл. сообщение' in t)) or all(w in t for w in ('Размер', 'Сиды', 'Личи'))): return False, 'Нет колонок'
    if not re.search(r'Страницы:|Страница\s+\d+\s+из\s+\d+|След\.|Пред\.', t): return False, 'Нет низа'
    return True, ''

def folder_st(fd, tot=0):
    ns = sorted(int(fn[:4]) for fn in os.listdir(fd) if re.match(r'^\d{4}\.txt$', fn))
    if not ns: return ''
    mx = max(ns[-1], tot); ms = [str(i) for i in range(1, mx + 1) if i not in set(ns)]
    if not ms: return f"Собрано: {len(ns)}/{mx} | ВСЕ СТРАНИЦЫ!"
    sh = ', '.join(ms[:12]) + (f' ... (+{len(ms)-12})' if len(ms) > 12 else '')
    return f"Собрано: {len(ns)}/{mx} | Осталось ({len(ms)}): {sh}"

def save_pg(t):
    if len(re.findall(r'\b\d+(?:\.\d+)?\s*(?:MB|GB|KB)\b', t)) < 3: return 'ERR', 'Мало раздач'
    cr, pg, tot = [], 1, 0
    for l in (x.strip() for x in t.replace('\r\n', '\n').split('\n') if x.strip()):
        if not cr and '»' in l and len(l) < 220 and not any(c in l for c in '=()[]'):
            pts = [clean_fn(p) for p in l.split('»') if p.strip() and not re.search(r'Список форумов|Трекер|Главная', p, re.I)]
            if len(pts) >= 2: cr = pts
        if m := re.search(r'Страница\s+(\d+)\s+из\s+(\d+)', l): pg, tot = int(m.group(1)), int(m.group(2))
    if not cr: return 'ERR', 'Нет ветки'
    fd = os.path.join(DATA_ROOT, *cr); os.makedirs(fd, exist_ok=True)
    fp = os.path.join(fd, f"{pg:04d}.txt")
    if os.path.exists(fp) and len(t.encode('utf-8', 'replace')) < os.path.getsize(fp) * 0.5: return 'ERR', f'Короче {pg:04d}.txt'
    upd = os.path.exists(fp)
    with open(fp, 'w', encoding='utf-8', errors='replace') as f: f.write(t)
    return 'OK', ('/'.join(cr), f"{pg:04d}.txt", folder_st(fd, tot), upd)

print(f"{C}=== ПЕРЕХВАТ RUTRAKER (2_grab.py v3.1) ==={X}\n{G}Зелёный = новая{X} | {O}Оранжевый = обновлена{X} | {R}Красный = ошибка{X}\n", flush=True)
lh, cnt = hashlib.md5(get_clip().encode('utf-8', 'ignore')).hexdigest(), 0
while True:
    try:
        if msvcrt.kbhit() and msvcrt.getwch() in (' ', '\x1b', '\r', '\n'): break
        raw = get_clip()
        if raw and (h := hashlib.md5(raw.encode('utf-8', 'ignore')).hexdigest()) != lh:
            lh = h; ok, why = is_forum(raw)
            if not ok: print(f"{R}[ПРОПУСК] {why}{X}", flush=True)
            else:
                st, d = save_pg(raw)
                if st == 'OK':
                    cnt += 1; clr, tag = (O, "ОБНОВЛЕНО") if d[3] else (G, "СОХРАНЕНО")
                    print(f"{clr}[+{cnt} {tag}] {d[0]} -> {d[1]}{X}\n    {C}{d[2]}{X}\a", flush=True)
                else: print(f"{R}[ОТКЛОНЕНО] {d}{X}\a", flush=True)
    except Exception as e: print(f"{R}[ОШИБКА] {e}{X}", flush=True)
    time.sleep(0.25)
print(f"\n{C}Сбор завершён. Обработано: {cnt}.{X}")
if cnt > 0: subprocess.run([sys.executable, os.path.join(BASE, '2_test_parse.py')])

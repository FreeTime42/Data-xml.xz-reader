# -*- coding: utf-8 -*-
# TARGET: 2_grab.py
# BUILD: v3.6-tab-split-modular | DATE: 2026-12-05 08:35 | ENCODING: UTF-8 (no BOM)
# CODE: (grab_2_v36_splits_tabs_and_uses_small_blocks_u8) — Modular skeleton + clip/worker blocks (<3.5KB each) with tab-splitting for breadcrumbs
import ctypes, hashlib, msvcrt, os, re, subprocess, sys, time
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8', errors='replace')
os.system('')

G, O, R, C, X = '\033[92m', '\033[38;5;208m', '\033[91m', '\033[96m', '\033[0m'
BASE = os.path.dirname(os.path.abspath(__file__))
DATA_ROOT = os.path.join(BASE, 'local_data', 'textData')
os.makedirs(DATA_ROOT, exist_ok=True)

# === BLOCK: clip ===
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
    s = re.sub(r'[\x00-\x1f\\/*?:"<>|]', ' ', re.sub(r'^[\s»•·]*Новая\s+тема\s*', '', s or '', flags=re.I))
    return re.sub(r'\s+', ' ', s).strip()[:60].rstrip(' .') or 'Без_названия'
# === END BLOCK: clip ===

# === BLOCK: worker ===
from importlib.util import spec_from_file_location as _sfl, module_from_spec as _mfs

Y = '\033[93m'
def _ld_diff():
    sp = _sfl("gd2", os.path.join(BASE, "2_grab_diff.py"))
    m = _mfs(sp); sp.loader.exec_module(m); return m

def is_forum(t):
    if any(k in t.lstrip()[:300] for k in ('# TARGET:', '# -*- coding:', 'import ', 'def ', '<!doctype', '<html')): return False, 'Код в буфере'
    if len(t) < 1200: return False, f'Коротко ({len(t)} симв.)'
    tl = t.lower()
    if '»' not in t or not any(w in tl for w in ('rutracker', 'торрент', 'трекер', 'список форумов')): return False, 'Не страница RuTracker'
    if not any(w in tl for w in ('отв.', 'посл. сообщение', 'размер', 'сиды')): return False, 'Нет таблицы раздач'
    if not re.search(r'страниц|след\.|пред\.', tl): return False, 'Нет низа страницы'
    return True, ''

def folder_st(fd, tot=0):
    ns = sorted(int(fn[:4]) for fn in os.listdir(fd) if re.match(r'^\d{4}\.txt$', fn))
    if not ns: return ''
    mx = max(ns[-1], tot); ms = [str(i) for i in range(1, mx + 1) if i not in set(ns)]
    if not ms: return f"Собрано: {len(ns)}/{mx} | ВСЕ СТРАНИЦЫ!"
    sh = ', '.join(ms[:12]) + (f' ... (+{len(ms)-12})' if len(ms) > 12 else '')
    return f"Собрано: {len(ns)}/{mx} | Осталось ({len(ms)}): {sh}"

def save_pg(t, gd, st_db):
    if not re.search(r'\b\d+(?:[.,]\d+)?\s*(?:TB|GB|MB|KB)\b', t, re.I): return 'ERR', 'Нет раздач'
    cr, pg, tot = [], 1, 0
    for l in (x.strip() for x in re.split(r'[\r\n\t]+', t) if x.strip()):
        if not cr and '»' in l and not l.startswith(('»', 'Страниц')) and len(l) < 220 and not any(c in l for c in '=[]{}'):
            if not re.search(r'выберите форум|https?://', l, re.I):
                pts = [p for p in (clean_fn(x) for x in l.split('»') if x.strip()) if p and not re.search(r'^(?:список форумов|трекер|главная)$', p, re.I)]
                if len(pts) >= 2: cr = pts
        if m := re.search(r'Страница\s+(\d+)\s+из\s+(\d+)', l, re.I): pg, tot = int(m.group(1)), int(m.group(2))
    if not cr: return 'ERR', 'Нет ветки'
    fd = os.path.join(DATA_ROOT, *cr); os.makedirs(fd, exist_ok=True)
    fp = os.path.join(fd, f"{pg:04d}.txt")
    if os.path.exists(fp) and len(t.encode('utf-8', 'replace')) < os.path.getsize(fp) * 0.5: return 'ERR', f'Короче {pg:04d}.txt'
    upd = os.path.exists(fp)
    if upd:
        ud = os.path.join(fd, '_updates'); os.makedirs(ud, exist_ok=True)
        with open(os.path.join(ud, f"{pg:04d}_{int(time.time())}.txt"), 'w', encoding='utf-8', errors='replace') as f: f.write(t)
    else:
        with open(fp, 'w', encoding='utf-8', errors='replace') as f: f.write(t)
    counts = gd.check_page(fd, t, ' > '.join(cr), st_db)
    return 'OK', ('/'.join(cr), f"{pg:04d}.txt", folder_st(fd, tot), upd, counts)

GD_MOD = _ld_diff(); ST_DB = GD_MOD.load_state()
print(f"{C}=== УМНЫЙ ПЕРЕХВАТ RUTRAKER (2_grab.py v3.7 | В базе: {len(ST_DB[0])} раздач) ==={X}\n{G}Зелёный = новая{X} | {O}Оранжевый = докачка{X} | {Y}Жёлтый = стоп (одни дубли){X}\n", flush=True)
init_c = get_clip()
lh, cnt = (hashlib.md5(init_c.encode('utf-8', 'ignore')).hexdigest() if '# TARGET:' in init_c[:150] else ''), 0
while True:
    try:
        if msvcrt.kbhit() and msvcrt.getwch() in (' ', '\x1b', '\r', '\n'): break
        raw = get_clip()
        if raw and (h := hashlib.md5(raw.encode('utf-8', 'ignore')).hexdigest()) != lh:
            lh = h; ok, why = is_forum(raw)
            if not ok: print(f"{R}[ПРОПУСК] {why}{X}", flush=True)
            else:
                st, d = save_pg(raw, GD_MOD, ST_DB)
                if st == 'OK':
                    cnt += 1; nc, vc, dc = d[4]; clr, tag = (O, "ДОКАЧКА") if d[3] else (G, "СОХРАНЕНО")
                    print(f"{clr}[+{cnt} {tag}] {d[0]} -> {d[1]}{X}\n    {G}Новых: +{nc}{X} | {O}Версий: +{vc}{X} | {C}Дублей: {dc} | {d[2]}{X}\a", flush=True)
                    if nc == 0 and vc == 0 and dc > 0:
                        print(f"    {Y}[СТОП-СИГНАЛ] На странице только дубли — дальше листать не нужно!{X}", flush=True)
                else: print(f"{R}[ОТКЛОНЕНО] {d}{X}\a", flush=True)
    except Exception as e: print(f"{R}[ОШИБКА] {e}{X}", flush=True)
    time.sleep(0.25)
print(f"\n{C}Сбор завершён. Обработано страниц: {cnt}.{X}")
if cnt > 0: subprocess.run([sys.executable, os.path.join(BASE, '2_test_parse.py')])
# === END BLOCK: worker ===

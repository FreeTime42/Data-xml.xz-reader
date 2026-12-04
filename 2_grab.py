# -*- coding: utf-8 -*-
# TARGET: 2_grab.py
# BUILD: v2.9-local-data-textdir | DATE: 2026-12-04 22:25 | ENCODING: UTF-8 (no BOM)
# CODE: (grab_2_v29_saves_pages_to_ignored_local_data_u8) — Saves grabbed forum pages into local_data/textData/ so repository root stays clean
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

def get_clip_fast():
    if not u32.OpenClipboard(None): return ''
    try:
        h = u32.GetClipboardData(13)
        if not h: return ''
        p = k32.GlobalLock(h)
        if not p: return ''
        try: return ctypes.wstring_at(p).encode('utf-8', 'replace').decode('utf-8')
        finally: k32.GlobalUnlock(h)
    finally: u32.CloseClipboard()

def clean_fn(s):
    s = re.sub(r'^Новая\s+тема\s*', '', s or '', flags=re.I)
    s = re.sub(r'[\x00-\x1f\\/*?:"<>|]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()[:60].rstrip(' .') or 'Без_названия'

def is_target_forum(txt):
    head = txt.lstrip()[:300]
    if any(k in head for k in ('# TARGET:', '# -*- coding:', 'import ', 'def ')):
        return False, 'В буфере код Python (игнорируется)'
    if len(txt) < 1800:
        return False, f'Слишком короткий текст ({len(txt)} симв.)'
    if sum(1 for w in ('Главная', 'Трекер', 'Поиск', 'Правила', 'FAQ', 'Список форумов') if w in txt) < 3 or '»' not in txt:
        return False, 'Чужой сайт: нет шапки навигации форума'
    if not (('Торрент' in txt and ('Отв.' in txt or 'Посл. сообщение' in txt)) or all(w in txt for w in ('Размер', 'Сиды', 'Личи'))):
        return False, 'Не страница раздела: нет колонок таблицы'
    if not re.search(r'Страницы:|Страница\s+\d+\s+из\s+\d+|След\.|Пред\.', txt):
        return False, 'Неполное копирование: не захвачен низ страницы (Ctrl+A)'
    return True, ''

def folder_status(fdir, tot_hint=0):
    nums = sorted(int(fn[:4]) for fn in os.listdir(fdir) if re.match(r'^\d{4}\.txt$', fn))
    if not nums: return ''
    mx = max(nums[-1], tot_hint); miss = [str(i) for i in range(1, mx + 1) if i not in set(nums)]
    if not miss: return f"Собрано: {len(nums)} из {mx} | ВСЕ СТРАНИЦЫ СОБРАНЫ!"
    show = ', '.join(miss[:12]) + (f' ... (+{len(miss)-12})' if len(miss) > 12 else '')
    return f"Собрано: {len(nums)} из {mx} | Осталось ({len(miss)}): {show}"

def parse_and_save(txt):
    if len(re.findall(r'\b\d+(?:\.\d+)?\s*(?:MB|GB|KB)\b', txt)) < 3: return 'ERR', 'Мало раздач в таблице'
    lines = [l.strip() for l in txt.replace('\r\n', '\n').split('\n') if l.strip()]
    crumbs, pg, tot = [], 1, 0
    for l in lines:
        if not crumbs and '»' in l and len(l) < 220 and not any(c in l for c in ('=', '(', ')', '[', ']')):
            parts = [clean_fn(p) for p in l.split('»') if p.strip() and not re.search(r'Список форумов|Трекер|Главная', p, re.I)]
            if len(parts) >= 2: crumbs = parts
        if m := re.search(r'Страница\s+(\d+)\s+из\s+(\d+)', l): pg, tot = int(m.group(1)), int(m.group(2))
    if not crumbs: return 'ERR', 'Не определена ветка раздела'
    fdir = os.path.join(DATA_ROOT, *crumbs); os.makedirs(fdir, exist_ok=True)
    fp = os.path.join(fdir, f"{pg:04d}.txt")
    if os.path.exists(fp) and len(txt) < os.path.getsize(fp) * 0.5: return 'ERR', f'Защита от обрезания: короче {pg:04d}.txt'
    is_upd = os.path.exists(fp)
    open(fp, 'w', encoding='utf-8', errors='replace').write(txt)
    return 'OK', ('/'.join(crumbs), f"{pg:04d}.txt", folder_status(fdir, tot), is_upd)

print(f"{C}=== ПЕРЕХВАТ СТРАНИЦ RUTRAKER (2_grab.py v2.9 -> local_data/textData) ==={X}")
print(f"Цвета: {G}Зелёный = новая{X} | {O}Оранжевый = обновлена{X} | {R}Красный = пропуск/ошибка{X}\n", flush=True)
last_h, saved_cnt = hashlib.md5(get_clip_fast().encode('utf-8', errors='ignore')).hexdigest(), 0
while True:
    try:
        if msvcrt.kbhit() and msvcrt.getwch() in (' ', '\x1b', '\r', '\n'): break
        raw = get_clip_fast()
        if raw and (h := hashlib.md5(raw.encode('utf-8', errors='ignore')).hexdigest()) != last_h:
            last_h = h; ok, why = is_target_forum(raw)
            if not ok: print(f"{R}[ПРОПУСК] {why}{X}", flush=True)
            else:
                st, data = parse_and_save(raw)
                if st == 'OK':
                    saved_cnt += 1; clr, tag = (O, "ОБНОВЛЕНО") if data[3] else (G, "СОХРАНЕНО")
                    print(f"{clr}[+{saved_cnt} {tag}] {data[0]} -> {data[1]}{X}\n    {C}{data[2]}{X}\a", flush=True)
                else: print(f"{R}[ОТКЛОНЕНО] {data}{X}\a", flush=True)
    except Exception as e: print(f"{R}[ОШИБКА БУФЕРА] {e}{X}", flush=True)
    time.sleep(0.25)
print(f"\n{C}Сбор завершён. Обработано: {saved_cnt}.{X}")
if saved_cnt > 0: subprocess.run([sys.executable, os.path.join(BASE, '2_test_parse.py')])

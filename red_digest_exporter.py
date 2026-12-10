# BUILD: v2.4-merge-duplicate-release-lines-with-multi-sd | DATE: 2026-12-10 13:30
# ENCODING: UTF-8 (no BOM)
# CODE: (red_digest_exporter_v24_merges_duplicate_release_lines_u8) — Groups identical (title | category) release entries inside a branch into one line listing all seed tags (sd:X, sd:Y)

import msvcrt, os, time
from datetime import datetime
from importlib.util import spec_from_file_location, module_from_spec

COLOR_META = {
    '1': ('red', 'Красные ветки'),
    '2': ('green', 'Зелёные ветки'),
    '3': ('all', 'Все ветки (красные + зелёные)'),
}

def _load_core(base):
    sp = spec_from_file_location("stm_dig_core", os.path.join(base, "steam_digest_core.py"))
    m = module_from_spec(sp)
    sp.loader.exec_module(m)
    return m

def _ask_choice(prompt, default='1', valid=('1', '2', '3'), max_len=3):
    while True:
        while msvcrt.kbhit():
            msvcrt.getch()
        print(prompt, end='', flush=True)
        buf = []
        pasted = False
        while True:
            ch = msvcrt.getwch()
            if ch in ('\x16', '\x1b', '\x03'):
                time.sleep(0.05)
                while msvcrt.kbhit():
                    msvcrt.getch()
                print("\n[INFO] Вставка / отмена отклонена.")
                return None if ch in ('\x1b', '\x03') else '__RETRY__'
            if msvcrt.kbhit():
                time.sleep(0.05)
                while msvcrt.kbhit():
                    msvcrt.getch()
                pasted = True
                break
            if ch in ('\r', '\n'):
                print()
                break
            if ch == '\b':
                if buf:
                    buf.pop()
                    print('\b \b', end='', flush=True)
                continue
            if ch.isprintable():
                if len(buf) >= max_len:
                    time.sleep(0.05)
                    while msvcrt.kbhit():
                        msvcrt.getch()
                    pasted = True
                    break
                buf.append(ch)
                print(ch, end='', flush=True)
        if pasted:
            print(f"\n[!] Превышен лимит ввода ({max_len} симв.) — случайная вставка заблокирована.")
            continue
        val = ''.join(buf).strip() or default
        if val in valid:
            return val
        print(f"[!] Неверная команда '{val}'. Допустимо: {', '.join(valid)} (или Enter={default}).")

def _merge_rel_lines(rels):
    grouped, order = {}, []
    for sd1, rn, fc in rels:
        key = (rn, fc)
        if key not in grouped:
            grouped[key] = []
            order.append(key)
        grouped[key].append(f"sd:{sd1}")
    return [f"  - {rn} | {fc} | {', '.join(grouped[(rn, fc)])}" for rn, fc in order]

def export_steam_digest(color='1', mode='2', base_dir=None):
    base = base_dir or os.path.dirname(os.path.abspath(__file__))
    core = _load_core(base)
    res = core.collect_branches(base, color=color)
    if not res:
        return []
    out_dir = os.path.join(base, '000_Start_log')
    os.makedirs(out_dir, exist_ok=True)
    slug, label = COLOR_META.get(color, COLOR_META['1'])
    iso_d = datetime.now().strftime('%Y-%m-%d')
    groups = res['groups']

    head = [
        f"Сводка: {label} ({datetime.now().strftime('%Y-%m-%d %H:%M')})\n"
        f"- В кэше: зелёных {res['ok_tot']} | красных {res['bad_tot']} | в БД: {res['matched']}\n"
        + "\n".join(f"- {g}: {len(arr)}" for g, arr in sorted(groups.items()))
    ]
    saved = []
    if mode in ('1', '3'):
        b1 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b1.append(
                f"=== {g} ({len(arr)}) ===\n"
                + "\n".join(f"{i}. {d} (sd:{sd}, тем:{len(r)})" for i, (sd, d, r, _) in enumerate(arr, 1))
            )
        saved += core.save_volumes(out_dir, f"{iso_d}_audit_{slug}_v1_digest", f"Выжимка ({label}) v1 — ветки", b1)
    if mode in ('2', '3'):
        b2 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b2.append(f"=== {g} ({len(arr)}) ===")
            for i, (sd, d, r, info) in enumerate(arr, 1):
                ls = [f"{i}. {d} (sd:{sd}, тем:{len(r)})"]
                if info:
                    ls.append(f"  - {info}")
                merged = _merge_rel_lines(r)
                ls.extend(merged[:4])
                if len(merged) > 4:
                    ls.append(f"  - ...ещё {len(merged) - 4}")
                b2.append("\n".join(ls))
        saved += core.save_volumes(out_dir, f"{iso_d}_audit_{slug}_v2_digest", f"Выжимка ({label}) v2 — ветки + темы", b2)

    for fn in saved:
        print(f"[SAVED] 000_Start_log/{fn}")
    return saved

def run_interactive(base_dir=None):
    print("\n--- УРОВЕНЬ 1: ВЫБОР ЦВЕТА ВЕТОК ---")
    print("  [1] Красные (не найдены в Steam)")
    print("  [2] Зелёные (найдены в Steam)")
    print("  [3] Все (красные + зелёные)")
    c = _ask_choice("Выберите цвет [1/2/3, Enter=1]: ", default='1')
    if not c or c == '__RETRY__':
        return

    print("\n--- УРОВЕНЬ 2: ФОРМАТ ВЫЖИМКИ -> 000_Start_log/ ---")
    print("  [1] v1 — Только ветки (сгруппировано)")
    print("  [2] v2 — Ветки + темы внутри (полный разбор)")
    print("  [3] Оба варианта (v1 + v2)")
    m = _ask_choice("Выберите формат [1/2/3, Enter=2]: ", default='2')
    if not m or m == '__RETRY__':
        return
    export_steam_digest(color=c, mode=m, base_dir=base_dir)

if __name__ == '__main__':
    run_interactive()

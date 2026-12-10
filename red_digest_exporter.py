# BUILD: v2.6-three-digest-modes-base-analysis-full-raw | DATE: 2026-12-10 15:18
# ENCODING: UTF-8 (no BOM)
# CODE: (red_digest_exporter_v26_three_digest_modes_base_analysis_full_raw_u8) — Implements 3 digest modes (1=Base branch names, 2=Branch analysis with Steam responses, 3=Full verbatim original release titles) across Red, Green, or All DB games

import msvcrt, os, time
from datetime import datetime
from importlib.util import spec_from_file_location, module_from_spec

COLOR_META = {
    '1': ('red', 'Красные ветки'),
    '2': ('green', 'Зелёные ветки'),
    '3': ('all', 'Все ветки БД (красные + зелёные + серые)'),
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

def _fmt_sd_list(sds):
    top = ", ".join(str(x) for x in sds[:5])
    return f"sd:{top}" if len(sds) <= 5 else f"sd:{top} (+{len(sds) - 5} тем)"

def _merge_analysis_lines(rels):
    grouped, order = {}, []
    for sd1, clean_nm, _orig, short_fc, _full_fc in rels:
        key = (clean_nm, short_fc)
        if key not in grouped:
            grouped[key] = []
            order.append(key)
        grouped[key].append(sd1)
    return [f"  - {nm} | {fc} | {_fmt_sd_list(grouped[(nm, fc)])}" for nm, fc in order]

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
        f"- В кэше Steam: зелёных {res['ok_tot']} | красных {res['bad_tot']} | серых в выборке: {res.get('gray_tot', 0)} | всего в выжимке: {res['matched']}\n"
        + "\n".join(f"- {g}: {len(arr)}" for g, arr in sorted(groups.items()))
    ]
    saved = []
    if mode == '1':
        b1 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b1.append(
                f"=== {g} ({len(arr)}) ===\n"
                + "\n".join(f"{i}. {d} | sd:{sd} | тем:{len(r)}" for i, (sd, d, r, _) in enumerate(arr, 1))
            )
        saved += core.save_volumes(out_dir, f"{iso_d}_audit_{slug}_base_digest", f"Выжимка ({label}) — Базовый (имена веток)", b1)
    elif mode == '2':
        b2 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b2.append(f"=== {g} ({len(arr)}) ===")
            for i, (sd, d, r, info) in enumerate(arr, 1):
                ls = [f"{i}. {d} | sd:{sd} | тем:{len(r)}", f"  - {info}"]
                merged = _merge_analysis_lines(r)
                ls.extend(merged[:5])
                if len(merged) > 5:
                    ls.append(f"  - ...ещё {len(merged) - 5} групп")
                b2.append("\n".join(ls))
        saved += core.save_volumes(out_dir, f"{iso_d}_audit_{slug}_analysis_digest", f"Выжимка ({label}) — Анализ-Веток", b2)
    elif mode == '3':
        b3 = list(head)
        for g in sorted(groups.keys()):
            arr = sorted(groups[g], key=lambda x: -x[0])
            b3.append(f"=== {g} ({len(arr)}) ===")
            for i, (sd, d, r, info) in enumerate(arr, 1):
                ls = [f"{i}. {d} | sd:{sd} | тем:{len(r)}", f"  - {info}"]
                for sd1, _cn, orig_full, _sfc, full_fc in r:
                    ls.append(f"  * [sd:{sd1}] {orig_full} || Раздел: {full_fc}")
                b3.append("\n".join(ls))
        saved += core.save_volumes(out_dir, f"{iso_d}_audit_{slug}_full_digest", f"Выжимка ({label}) — Полный (оригиналы от и до)", b3)

    for fn in saved:
        print(f"[SAVED] 000_Start_log/{fn}")
    return saved

def run_interactive(base_dir=None):
    print("\n--- УРОВЕНЬ 1: ВЫБОР СОСТОЯНИЯ ИГР ---")
    print("  [1] Красный (не найдены в Steam)")
    print("  [2] Зелёный (найдены в Steam)")
    print("  [3] Всё (все игры из БД: красные + зелёные + серые)")
    c = _ask_choice("Выберите состояние [1/2/3, Enter=1]: ", default='1')
    if not c or c == '__RETRY__':
        return

    print("\n--- УРОВЕНЬ 2: ТИП ВЫЖИМКИ -> 000_Start_log/ ---")
    print("  [1] Базовый (только чистые имена веток)")
    print("  [2] Анализ-Веток (ветка + Steam + сгруппированные имена)")
    print("  [3] Полный (оригинальные названия раздач от и до)")
    m = _ask_choice("Выберите тип выжимки [1/2/3, Enter=2]: ", default='2')
    if not m or m == '__RETRY__':
        return
    export_steam_digest(color=c, mode=m, base_dir=base_dir)

if __name__ == '__main__':
    run_interactive()

# -*- coding: utf-8 -*-
# TARGET: 1 new.py
# BUILD: v3.3-new-auto | DATE: 2026-12-03 16:01 | ENCODING: UTF-8 (no BOM)
# CODE: (upd_1new_v33_add_2data_targets_double_space_u8) — Auto-updates 1 new.py / 2 splitter.py / 2_data1.py / 2_data2.py / 3 search.py / 4 slide.py via '# TARGET:'
import msvcrt, os, re, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))
ALLOWED = ('1 new.py', '2 splitter.py', '2_data1.py', '2_data2.py', '3 search.py', '4 slide.py')

def get_clip():
    r = subprocess.run(
        ['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[System.Text.Encoding]::UTF8;Get-Clipboard -Raw'],
        capture_output=True, text=True, encoding='utf-8', errors='replace'
    )
    return r.stdout

print("=== АВТО-ОБНОВЛЯТОР КОДА (1 new.py v3.3) ===")
print("1-й ПРОБЕЛ — записать код из буфера по тегу # TARGET:")
print("2-й ПРОБЕЛ — закрыть окно\n")

while True:
    ch = msvcrt.getwch()
    if ch in ('\x16', ' ', '\r', '\n') or ch.isprintable():
        while msvcrt.kbhit(): msvcrt.getwch()
        code = get_clip()
        if not code or not code.strip():
            print("[ОШИБКА] Буфер обмена пуст!"); break
        clean = code.replace('\r\n', '\n')
        m = re.search(r'^#\s*TARGET:\s*([^\r\n]+)', clean, re.MULTILINE)
        if not m:
            print("[ОШИБКА] Не найден тег '# TARGET: ...'!"); break
        target_name = m.group(1).strip()
        if target_name not in ALLOWED:
            print(f"[ОШИБКА] Неизвестный файл в теге: '{target_name}'"); break
        with open(os.path.join(BASE, target_name), 'w', encoding='utf-8') as f:
            f.write(clean)
        print(f"[УСПЕШНО] Файл '{target_name}' записан! (Символов: {len(clean):,})")
        break

print("\nНажмите ПРОБЕЛ для выхода...")
while True:
    if msvcrt.getwch() in (' ', '\r', '\n', '\x1b'): break


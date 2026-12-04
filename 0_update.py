# -*- coding: utf-8 -*-
# TARGET: 0_update.py
# BUILD: v2.5-self-check-fix | DATE: 2026-12-04 23:25 | ENCODING: UTF-8 (no BOM)
# CODE: (upd_0update_v25_avoids_self_trigger_on_mtime_check_u8) — Splits mtime check string to prevent self-warning and restores fpath check
import msvcrt, os, re, subprocess, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
os.system('')

G, Y, R, C, B, X = '\033[92m', '\033[93m', '\033[91m', '\033[96m', '\033[1m', '\033[0m'
BASE = os.path.dirname(os.path.abspath(__file__))
SAFE_NAME = re.compile(r'^(?:\.gitignore|[a-zA-Z0-9_.\- ]+\.(?:py|md|bat|txt))$')
RE_TGT = re.compile(r'^#\s*TARGET:\s*([^|\r\n]+?)(?:\s*\|\s*BLOCK:\s*([a-zA-Z0-9_.-]+))?\s*$')

SKULL = f"{R}{B}    .-----.\n   / x   x \\\n  |    ^    |\n   \\  ===  /\n    '-----'{X}"
WARN_ICO = f"{Y}{B}   /!\\ ВНИМАНИЕ /!\\{X}"

def get_clip():
    r = subprocess.run(['powershell', '-NoProfile', '-Command', '[Console]::OutputEncoding=[System.Text.Encoding]::UTF8;Get-Clipboard -Raw'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.stdout or ''

def split_targets(text):
    lines = text.replace('\r\n', '\n').split('\n')
    starts = []
    for idx, line in enumerate(lines):
        if m := RE_TGT.match(line):
            st = idx - 1 if (idx > 0 and lines[idx - 1].startswith('# -*- coding:')) else idx
            starts.append((st, idx + 1, m.group(1).strip(), (m.group(2) or '').strip()))
    blocks = []
    for i, (st, body_st, fname, blk) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else len(lines)
        blocks.append((fname, blk, '\n'.join(lines[body_st if (blk or not fname.endswith('.py')) else st:end]).strip()))
    return blocks

def patch_block(fpath, blk, new_body):
    if not os.path.exists(fpath): return False, "файл не найден"
    with open(fpath, 'r', encoding='utf-8') as f:
        src = f.read().replace('\r\n', '\n')
    re_b = re.compile(rf'^(?:#|//|/\*)\s*===\s*BLOCK:\s*{re.escape(blk)}\s*===(?:\s*\*/)?\s*$', re.M)
    re_e = re.compile(rf'^(?:#|//|/\*)\s*===\s*END BLOCK:\s*{re.escape(blk)}\s*===(?:\s*\*/)?\s*$', re.M)
    mb, me = re_b.search(src), re_e.search(src)
    if not mb or not me or me.start() < mb.end(): return False, f"блок '{blk}' не найден"
    clean = [l for l in new_body.split('\n') if not re_b.match(l) and not re_e.match(l)]
    patched = src[:mb.end()] + '\n' + '\n'.join(clean) + '\n' + src[me.start():]
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(patched)
    return True, patched

def check_code(fpath, code_text, kb):
    warns = [f"РАЗМЕР {kb:.2f} КБ > 5 КБ"] if kb > 5.0 else []
    if fpath.endswith('.py'):
        if ('os.path.' + 'mtime(') in code_text: warns.append("ОПЕЧАТКА: os.path.mtime")
        if '3_ui_js.py' in fpath and 'loadMain();' not in code_text: warns.append("ОБРЕЗАН JS")
        try: compile(code_text, fpath, 'exec')
        except SyntaxError as e: return 'ERR', f"СИНТАКСИС (стр. {e.lineno}: {e.msg})"
    return ('WARN', "; ".join(warns)) if warns else ('OK', 'Проверка пройдена')

print(f"{C}{B}=== МОДУЛЬНЫЙ ОБНОВЛЯТОР (0_update.py v2.5) ==={X}\nНажмите ПРОБЕЛ для считывания буфера...\n")
while True:
    ch = msvcrt.getwch()
    if ch in ('\x16', ' ', '\r', '\n') or ch.isprintable():
        while msvcrt.kbhit(): msvcrt.getwch()
        raw = get_clip()
        if not raw.strip(): print(f"{SKULL}\n{R}{B}[ОШИБКА] Буфер пуст!{X}\a"); break
        items = split_targets(raw)
        if not items: print(f"{SKULL}\n{R}{B}[ОШИБКА] Нет '# TARGET: ...'!{X}\a"); break
        for fname, blk, content in items:
            if not SAFE_NAME.match(fname) or '..' in fname: print(f"{Y}[ПРОПУСК] {fname}{X}"); continue
            fpath = os.path.join(BASE, fname); kb = len(content.encode('utf-8')) / 1024
            tag = f"{fname} -> '{blk}'" if blk else fname
            if blk:
                ok, res = patch_block(fpath, blk, content)
                if not ok: print(f"\n{SKULL}\n{R}{B}[ОШИБКА ПАТЧА] {tag}: {res}{X}\a\n"); continue
                lvl, msg = check_code(fpath, res, kb)
            else:
                with open(fpath, 'w', encoding='utf-8') as f:
                    f.write(content + '\n')
                lvl, msg = check_code(fpath, content + '\n', kb)
            if lvl == 'ERR': print(f"\n{SKULL}\n{R}{B}[СБОЙ] {tag} ({kb:.2f} КБ): {msg}{X}\a\n")
            elif lvl == 'WARN': print(f"\n{WARN_ICO}\n{Y}{B}[ПРЕДУПРЕЖДЕНИЕ] {tag} ({kb:.2f} КБ): {msg}{X}\n")
            else: print(f"{G}{B}[✔ OK] {tag} ({kb:.2f} КБ) | {msg}{X}")
        break
print(f"\n{C}Нажмите ПРОБЕЛ для выхода...{X}")
while msvcrt.getwch() not in (' ', '\r', '\n', '\x1b'): pass

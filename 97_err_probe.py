# BUILD: v1.0-auto-error-probe | DATE: 2026-12-05 10:36 | ENCODING: UTF-8 (no BOM)
# CODE: (err_probe_97_v10_extracts_exact_error_context_and_blocks_u8) — Inspects broken target file for block map, Python SyntaxError lines, and line-by-line JS bracket/backtick leaks
import hashlib, os, re, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

BASE = os.path.dirname(os.path.abspath(__file__))

def _js_line_probe(js_text, base_line):
    lines = js_text.split('\n')
    st = []
    pairs = {')': '(', '}': '{', ']': '['}
    for idx, raw_l in enumerate(lines, start=base_line):
        if raw_l.count('`') % 2 != 0:
            return f"Нечётная обратная кавычка (`) в стр. {idx}: {raw_l.strip()[:90]}"
        s = re.sub(r'//[^\n]*', '', raw_l)
        s = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", '""', s)
        for ch in s:
            if ch in '({[': st.append((ch, idx, raw_l.strip()[:70]))
            elif ch in ')}]':
                if not st or st[-1][0] != pairs[ch]:
                    return f"Лишняя '{ch}' в стр. {idx}: {raw_l.strip()[:90]}"
                st.pop()
    if st:
        ch, ln, txt = st[-1]
        return f"Незакрытая '{ch}' открыта в стр. {ln}: {txt}"
    return ""

def analyze_file(fn, err_msg=""):
    fp = fn if os.path.isabs(fn) else os.path.join(BASE, os.path.basename(fn))
    if not os.path.exists(fp):
        return f"[97_PROBE] Файл не найден: {os.path.basename(fp)}"
    with open(fp, 'r', encoding='utf-8', errors='replace') as f:
        code = f.read()
    lines = code.split('\n')
    crc = hashlib.sha256(code.encode('utf-8')).hexdigest()[:8]
    kb = len(code.encode('utf-8')) / 1024
    out = [f"--- ДИАГНОСТИКА ОШИБКИ: {os.path.basename(fp)} ({kb:.2f} КБ, {len(lines)} стр., CRC:{crc}) ---"]
    if err_msg:
        out.append(f"Причина: {err_msg}")
    blocks = []
    for i, l in enumerate(lines, 1):
        if m := re.match(r'^[ \t]*(?:#|//)\s*===\s*(END\s+)?BLOCK:\s*([^\s=]+)', l):
            blocks.append(f"{'END ' if m.group(1) else ''}{m.group(2)}@{i}")
    out.append("Блоки: " + (", ".join(blocks) if blocks else "нет"))
    try:
        compile(code, os.path.basename(fp), 'exec')
    except SyntaxError as e:
        out.append(f"Python SyntaxError стр.{e.lineno}: {e.msg}")
        for ln in range(max(1, (e.lineno or 1) - 2), min(len(lines), (e.lineno or 1) + 2) + 1):
            mark = ">>>" if ln == e.lineno else "   "
            out.append(f"  {mark} {ln}: {lines[ln-1][:100]}")
    for m in re.finditer(r'(?:^|\n)\s*JS\s*=\s*r?"""([\s\S]*?)"""', code):
        start_ln = code[:m.start(1)].count('\n') + 1
        if jerr := _js_line_probe(m.group(1), start_ln):
            out.append(f"JS деталь: {jerr}")
    out.append("--- КОНЕЦ ВЫЖИМКИ (скопируйте в чат) ---")
    return "\n".join(out)

if __name__ == '__main__':
    target = sys.argv[1] if len(sys.argv) > 1 else ''
    hint = ' '.join(sys.argv[2:]) if len(sys.argv) > 2 else ''
    if target:
        print(analyze_file(target, hint))

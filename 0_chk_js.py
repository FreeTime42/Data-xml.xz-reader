# BUILD: v1.0-js-balance-validator | DATE: 2026-12-05 11:08 | ENCODING: UTF-8 (no BOM)
# CODE: (chk_js_0_v10_validates_embedded_js_brackets_and_quotes_u8) — External validator module checking embedded JS blocks for unclosed quotes, regexes, and brackets with line numbers
import re

MOD_NAME = "0_chk_js.py"

def _scan_js(js, start_line):
    st, pairs = [], {')': '(', '}': '{', ']': '['}
    i, n, state, esc, prev, ln = 0, len(js), 'code', False, '', start_line
    while i < n:
        ch = js[i]
        if ch == '\n':
            ln += 1
        if state in ('s1', 's2', 'tpl', 'rx'):
            if esc: esc = False
            elif ch == '\\': esc = True
            elif state == 'rx' and ch == '[': state = 'rx_cls'
            elif (state == 's1' and ch == "'") or (state == 's2' and ch == '"') or (state == 'tpl' and ch == '`') or (state == 'rx' and ch == '/'):
                state = 'code'; prev = 'val'
        elif state == 'rx_cls':
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == ']': state = 'rx'
        elif state == 'lc':
            if ch == '\n': state = 'code'
        elif state == 'bc':
            if ch == '*' and i + 1 < n and js[i + 1] == '/': state = 'code'; i += 1
        else:
            if ch == '/' and i + 1 < n and js[i + 1] == '/': state = 'lc'; i += 1
            elif ch == '/' and i + 1 < n and js[i + 1] == '*': state = 'bc'; i += 1
            elif ch == "'": state = 's1'
            elif ch == '"': state = 's2'
            elif ch == '`': state = 'tpl'
            elif ch == '/' and prev in ('', 'op'): state = 'rx'
            elif ch in '({[': st.append((ch, ln)); prev = 'op'
            elif ch in ')}]':
                if not st or st[-1][0] != pairs[ch]:
                    return f"Лишняя или непарная скобка '{ch}' (стр. {ln})"
                st.pop(); prev = 'val'
            elif ch in '=(,:[!&|?;+-*%^~<>': prev = 'op'
            elif not ch.isspace(): prev = 'val'
        i += 1
    if state in ('s1', 's2', 'tpl'):
        return f"Незакрытая кавычка в JS (до стр. {ln})"
    if st:
        return f"Незакрытая скобка '{st[-1][0]}' (открыта в стр. {st[-1][1]})"
    return ""

def check_code(fn, code):
    if not fn.endswith('.py'):
        return ""
    for m in re.finditer(r'(?:^|\n)\s*JS\s*=\s*r?"""([\s\S]*?)"""', code):
        start_ln = code[:m.start(1)].count('\n') + 1
        if err := _scan_js(m.group(1), start_ln):
            return err
    return ""

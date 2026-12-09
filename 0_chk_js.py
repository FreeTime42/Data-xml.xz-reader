# BUILD: v1.3-support-fstring-js-prefixes | DATE: 2026-12-09 14:28
# ENCODING: UTF-8 (no BOM)
# CODE: (chk_js_0_v13_matches_fstring_and_raw_js_blocks_u8) — Updates check_code regex in 0_chk_js.py to match JS = (?:[rRfF]{0,2})?""" so f-string JS blocks are validated too

import re

MOD_NAME = "0_chk_js.py"

def _scan_js(js, start_line):
    st, pairs, fns, cur_fn = [], {')': '(', '}': '{', ']': '['}, [], None
    i, n, state, esc, prev, ln, max_d, max_ln = 0, len(js), 'code', False, '', start_line, 0, start_line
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
            elif ch in '({[':
                if ch == '{' and not st:
                    m_fn = re.search(r'function\s+([A-Za-z0-9_$]+)\s*\([^)]*\)\s*$', js[max(0, i - 120):i])
                    if m_fn: cur_fn = (m_fn.group(1), ln)
                st.append((ch, ln)); prev = 'op'
                if ch == '{':
                    d = sum(1 for x, _ in st if x == '{')
                    if d > max_d: max_d, max_ln = d, ln
            elif ch in ')}]':
                if not st or st[-1][0] != pairs[ch]:
                    return f"Лишняя или непарная скобка '{ch}' (стр. {ln})"
                st.pop(); prev = 'val'
                if ch == '}' and not st and cur_fn:
                    fns.append((cur_fn[0], cur_fn[1], ln - cur_fn[1] + 1)); cur_fn = None
            elif ch in '=(,:[!&|?;+-*%^~<>': prev = 'op'
            elif not ch.isspace(): prev = 'val'
        i += 1
    if state in ('s1', 's2', 'tpl'):
        return f"Незакрытая кавычка в JS (до стр. {ln})"
    if st:
        return f"Незакрытая скобка '{st[-1][0]}' (открыта в стр. {st[-1][1]})"
    for fn_name, fn_ln, fn_len in fns:
        if fn_len > 150:
            return f"JS-функция '{fn_name}' (стр. {fn_ln}) слишком длинная ({fn_len} стр. > 150) — разбейте на подфункции"
        if fn_len > 75:
            print(f"  [WARN] JS-функция '{fn_name}' ({fn_len} стр.) — рекомендуется разбить на подфункции.")
    if max_d > 5:
        print(f"  [WARN] Глубокая вложенность JS ({max_d} уровней на стр. {max_ln}) — рекомендуется разбить на подфункции.")
    return ""

def check_code(fn, code):
    if not fn.endswith('.py'):
        return ""
    for m in re.finditer(r'(?:^|\n)\s*JS\s*=\s*(?:[rRfF]{0,2})?"""([\s\S]*?)"""', code):
        start_ln = code[:m.start(1)].count('\n') + 1
        if err := _scan_js(m.group(1), start_ln):
            return err
    return ""

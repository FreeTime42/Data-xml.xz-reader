# BUILD: v1.0-python-ast-validator | DATE: 2026-12-05 11:08 | ENCODING: UTF-8 (no BOM)
# CODE: (chk_py_0_v10_validates_python_syntax_via_compile_u8) — External validator module checking Python syntax before disk write

MOD_NAME = "0_chk_py.py"

def check_code(fn, code):
    if not fn.endswith('.py'):
        return ""
    try:
        compile(code, fn, 'exec')
        return ""
    except SyntaxError as e:
        return f"Синтаксическая ошибка Python (стр. {e.lineno}): {e.msg}"

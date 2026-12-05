# BUILD: v1.0-meta-and-block-validator | DATE: 2026-12-05 11:08 | ENCODING: UTF-8 (no BOM)
# CODE: (chk_meta_0_v10_validates_hash_size_and_target_blocks_u8) — External validator module checking SHA-256 hash, 5KB size limit, file existence, and block markers
import hashlib, os, re

MOD_NAME = "0_chk_meta.py"

def check_hash(fn, body):
    m_h = re.search(r'(?m)^#\s*HASH:\s*([0-9a-fA-F]{6,16})\s*$', body)
    if not m_h:
        return body, ""
    exp_h = m_h.group(1).lower()
    clean = re.sub(r'(?m)^#\s*HASH:\s*[0-9a-fA-F]{6,16}\s*\n?', '', body).strip()
    real_h = hashlib.sha256(clean.encode('utf-8')).hexdigest()[:len(exp_h)]
    if real_h != exp_h:
        return clean, f"Не совпал хэш для {fn}: ожидался {exp_h}, получен {real_h}"
    return clean, ""

def check_size(fn, body):
    kb = len(body.encode('utf-8')) / 1024
    if kb > 5.0:
        return f"Размер {fn} ({kb:.2f} КБ) превышает лимит 5.00 КБ"
    return ""

def apply_target(base_dir, fn, bn, body):
    fp = os.path.join(base_dir, fn)
    if not bn:
        return fp, body + '\n', fn, ""
    if not os.path.exists(fp):
        return fp, "", f"{fn} -> '{bn}'", f"Целевой файл {fn} не найден"
    with open(fp, 'r', encoding='utf-8') as f:
        cur = f.read()
    pat = re.compile(
        rf'(^[ \t]*(?:#|//)\s*===\s*BLOCK:\s*{re.escape(bn)}\s*===\s*\n)[\s\S]*?(^[ \t]*(?:#|//)\s*===\s*END BLOCK:\s*{re.escape(bn)}\s*===)',
        re.M
    )
    if not pat.search(cur):
        return fp, "", f"{fn} -> '{bn}'", f"Блок '{bn}' не найден в файле {fn}"
    new_code = pat.sub(lambda m: m.group(1) + body + '\n' + m.group(2), cur, count=1)
    return fp, new_code, f"{fn} -> '{bn}'", ""

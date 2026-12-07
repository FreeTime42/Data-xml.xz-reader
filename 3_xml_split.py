# BUILD: v1.1-fix-ordereddict-pool-popitem | DATE: 2026-12-07 22:32
# ENCODING: UTF-8 (no BOM)
# CODE: (xml_3xmlsplit_v11_uses_ordereddict_for_db_connection_pool_u8) — Uses collections.OrderedDict for LRU connection pool so popitem(last=False) works properly
import json, os, re, sqlite3, subprocess, sys, time
from collections import OrderedDict

with open(sys.argv[1], 'r', encoding='utf-8') as f: cfg = json.load(f)
db_src, arc_dir, stat_f = cfg['db'], cfg['arc_dir'], cfg['stat_f']
targets = cfg.get('targets', [])
MY_PID = os.getpid()

try:
    if os.path.exists(stat_f):
        old_pid = int(json.load(open(stat_f, 'r', encoding='utf-8')).get('pid', 0))
        if old_pid > 0 and old_pid != MY_PID:
            subprocess.run(['taskkill', '/F', '/PID', str(old_pid)], capture_output=True)
except Exception: pass

def cfn(s): return re.sub(r'[\\/*?:"<>|]', '', (s or '')).strip()[:55].rstrip(' .') or 'NoCat'

def ws(b, p, m, err=False):
    payload = json.dumps({'busy': b, 'pct': p, 'msg': m, 'pid': MY_PID if b else 0, 'err': err}, ensure_ascii=False)
    for _ in range(10):
        try:
            with open(stat_f, 'w', encoding='utf-8') as f: f.write(payload)
            return
        except PermissionError:
            time.sleep(0.02)

def path_for_parts(parts):
    cp = [cfn(x) for x in parts if x]
    if not cp: cp = ['NoCat']
    if len(cp) == 1:
        return os.path.join(arc_dir, cp[0], f"{cp[0]}.db")
    return os.path.join(arc_dir, *cp[:-1], f"{cp[-1]}.db")

def match_target(parts, t_list):
    if not t_list: return True
    for tp in t_list:
        if len(parts) >= len(tp) and parts[:len(tp)] == tp:
            return True
    return False

def run_slice():
    t0 = lt = time.time()
    if not db_src or not os.path.exists(db_src):
        ws(False, 0, 'Ошибка: основной файл .db не найден (сначала нажмите 1. База данных)', True)
        return
    os.makedirs(arc_dir, exist_ok=True)
    src = sqlite3.connect(db_src)
    sc = src.cursor()
    total = sc.execute("SELECT COUNT(*) FROM torrents").fetchone()[0]
    if not total:
        ws(False, 0, 'Основная база .db пуста — нечего нарезать', True)
        src.close()
        return

    ws(True, 1, f'Подготовка нарезки {total:,} записей в модульные .db...')
    pool, bufs = OrderedDict(), {}
    done = saved = files_cnt = 0

    def flush_db(out_p):
        rows = bufs.get(out_p)
        if not rows: return
        entry = pool.get(out_p)
        if entry is None:
            if len(pool) >= 24:
                _, (old_c, old_cur) = pool.popitem(last=False)
                old_c.commit(); old_cur.execute("CREATE INDEX IF NOT EXISTS idx_hash ON torrents(hash)"); old_c.commit(); old_c.close()
            os.makedirs(os.path.dirname(out_p), exist_ok=True)
            c = sqlite3.connect(out_p); cur = c.cursor()
            cur.execute("PRAGMA journal_mode=OFF"); cur.execute("PRAGMA synchronous=OFF")
            cur.execute("CREATE TABLE IF NOT EXISTS torrents (id INTEGER PRIMARY KEY,title TEXT,title_lower TEXT,main_cat TEXT,forum TEXT,size INTEGER,hash TEXT)")
            pool[out_p] = (c, cur)
        else:
            c, cur = pool.pop(out_p)
            pool[out_p] = (c, cur)
        cur.executemany("INSERT OR REPLACE INTO torrents VALUES (?,?,?,?,?,?,?)", rows)
        rows.clear()

    created = set()
    sc.execute("SELECT id, title, title_lower, main_cat, forum, size, hash FROM torrents")
    for row in sc:
        done += 1
        parts = [p.strip() for p in (row[3] or '').split(' > ') if p.strip()]
        if row[4] and (not parts or parts[-1] != row[4].strip()):
            parts.append(row[4].strip())
        if match_target(parts, targets):
            out_p = path_for_parts(parts)
            if out_p not in created:
                if os.path.exists(out_p): os.remove(out_p)
                created.add(out_p); files_cnt += 1
            b = bufs.get(out_p)
            if b is None:
                b = []; bufs[out_p] = b
            b.append(row)
            saved += 1
            if len(b) >= 4000:
                flush_db(out_p)
        if done % 25000 == 0 or (time.time() - lt) >= 0.6:
            lt = time.time()
            pct = min(98, int(done * 100 / total))
            ws(True, pct, f'Нарезка .db: {done:,}/{total:,} • Модулей: {files_cnt} • Записано: {saved:,}')

    for out_p in list(bufs.keys()):
        flush_db(out_p)
    for out_p, (c, cur) in pool.items():
        c.commit(); cur.execute("CREATE INDEX IF NOT EXISTS idx_hash ON torrents(hash)"); c.commit(); c.close()
    src.close()

    dt = time.time() - t0
    ws(False, 100, f'Готово! Нарезано {files_cnt} модульных .db ({saved:,} записей) в archives/ за {dt:.1f} с')

try:
    run_slice()
except Exception as e:
    print(f"[ERR] 3_xml_split: {e}")
    ws(False, 0, f'Ошибка нарезки .db: {e}', True)

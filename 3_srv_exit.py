# BUILD: v1.5-beacon-only-exit-no-bg-freeze-kill | DATE: 2026-12-05 23:25
# ENCODING: UTF-8 (no BOM)
# CODE: (srv_exit_3_v15_closes_only_on_unload_beacon_or_double_key_u8) — Closes server 0.5s after tab unload beacon (POST /api/bye) or double Space/Enter, never killing server when browser freezes background tab
import msvcrt, os, threading, time

_BYE_TS, _STOPPING = 0.0, False

def touch_ping():
    global _BYE_TS
    _BYE_TS = 0.0

def mark_bye():
    global _BYE_TS
    _BYE_TS = time.time()

def graceful_stop(mod_cache, state_path, srv_ref):
    global _STOPPING
    if _STOPPING: return
    _STOPPING = True
    try:
        if 'stm3_live' in mod_cache: mod_cache['stm3_live'][1].flush_all(True)
    except Exception: pass
    try:
        if os.path.exists(state_path): os.remove(state_path)
    except Exception: pass
    print("\n\033[92m[✔] Вкладка закрыта: кэш сохранён. Выход...\033[0m", flush=True)
    time.sleep(0.05)
    os._exit(0)

def watch_double_key(mod_cache, state_path, srv_ref):
    srv_ref.daemon_threads = True
    print("Автозакрытие за 0.5 сек при закрытии вкладки (или дважды ПРОБЕЛ / ENTER).\n", flush=True)
    last_t = 0.0
    while not _STOPPING:
        now = time.time()
        if _BYE_TS > 0 and now - _BYE_TS > 0.5:
            graceful_stop(mod_cache, state_path, srv_ref)
            return
        if msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in (' ', '\r', '\n'):
                if now - last_t <= 3.0:
                    graceful_stop(mod_cache, state_path, srv_ref)
                    return
                last_t = now
                print("\n\033[93m[!] Нажмите ПРОБЕЛ или ENTER ещё раз в течение 3 сек. для выхода...\033[0m", flush=True)
        time.sleep(0.08)

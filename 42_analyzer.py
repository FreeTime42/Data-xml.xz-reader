# BUILD: v4.60-test-vault-main-card-with-pause | DATE: 2026-12-10 19:38
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v460_tests_vault_main_card_with_pause_u8) — Runs direct smoke test of 3_steam.main_game_card('Halo Infinite', pin_id='1240440') and pauses before exit so console output remains visible

import os, traceback
from importlib.util import spec_from_file_location, module_from_spec

if __name__ == '__main__':
    base = os.path.dirname(os.path.abspath(__file__))
    try:
        sp = spec_from_file_location("stm3_test", os.path.join(base, "3_steam.py"))
        m = module_from_spec(sp)
        sp.loader.exec_module(m)
        res = m.main_game_card("Halo Infinite", cc="RU", pin_id="1240440")
        print("\n[TEST OK]", {k: v for k, v in res.items() if k != 'data'})
        if isinstance(res.get('data'), dict):
            print("[CARD DATA]", res['data'].get('steam_appid'), res['data'].get('name'))
    except Exception:
        traceback.print_exc()
    input("\nНажмите Enter, чтобы вернуться в меню...")

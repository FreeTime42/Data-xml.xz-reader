# Стартовый отчёт проекта (2026-12-08 11:22) | v1.1 | Часть 2/3

### `2_grab.py` (v3.6-tab-split-modular | 6.4 КБ)
- Назначение: Modular skeleton + clip/worker blocks (<3.5KB each) with tab-splitting for breadcrumbs
- Блок `clip`: `get_clip(), clean_fn(s)`
- Блок `worker`: `_ld_diff(), is_forum(t), folder_st(fd, tot=0), save_pg(t, gd, st_db)`

### `2_grab_diff.py` (v1.1-track-category-moves-from-novinki | 2.0 КБ)
- Назначение: Tracks folder_cat per (full_title, size) so topics moved out of Novinki update their forum category instead of being skipped as duplicates
- Вне блоков: `load_state(), check_page(fd, raw_txt, fcat, state)`

### `2_test_parse.py` (v3.5-modular-short-titles | 7.6 КБ)
- Назначение: Modular parser/builder blocks (<5KB), allows 2-char titles, uses with-open
- Блок `parser`: `p_int(s), to_mb(val, u), guess_group(t), is_author(s), parse_file(fp, fcat)`
- Блок `builder`: `(разметка/стили)`

### `3_bridge.py` (v1.7-fixed-getmtime-blocks | 19.7 КБ)
- Назначение: Fixes os.path.getmtime typo and splits file into named blocks
- Блок `helpers`: `get_db_path(), norm_core(s), norm_words(s), cfn(s), arc_path_for(forum), get_forum_rows(dbp)`
- Блок `enrich`: `get_enriched_payload(json_path)`
- Блок `slide`: `linkify(raw_txt), _save_bb(m), _auto_url(m), extract_all_images(raw_txt), get_live_and_peers(title, h), parse_meta_and_spoilers(raw_txt), _strip_img(s), _sp(m), _lookup_db_by_title(title, forum=''), find_arc_info(h, forum, title=''), _peers_html(peers), render_slide_page(*args)`
- Блок `search`: `_read_cats_snap(*a), _write_cats_snap(*a), _mod_dbs_for(path), _fmt_read_vol(n_bytes), api_cats(path, state_fn=None), api_search(q, path)`

### `3_marks.py` (v2.1-original-tag-names-and-saves | 5.1 КБ)
- Назначение: Stores original tag names in local_data/saves/*.json and falls back to colored stubs only for unnamed or missing tags
- Вне блоков: `_safe_name(name), _normalize(d), load_marks(), save_marks(data), list_saves(), save_named(name, data), load_named(name=None, raw_data=None), delete_save(name)`

### `3_slots.py` (v1.0-tab-slots-and-widgets-engine | 2.2 КБ)
- Назначение: Core JS registry for mounting configurable widgets into fixed tab containers and nesting widgets
- Блок `core`: `registerWidget(widgetId, defOpts, mountFn), _buildWidgetCtx(hostEl, addr, title, opts, depth), mountNested(hostEl, addr, title, widgetId, opts, depth), mountWidget(tabNum, widgetId, opts), getTabSlots()`

### `3_srv_exit.py` (v1.5-beacon-only-exit-no-bg-freeze-kill | 1.9 КБ)
- Назначение: Closes server 0.5s after tab unload beacon (POST /api/bye) or double Space/Enter, never killing server when browser freezes background tab
- Вне блоков: `touch_ping(), mark_bye(), graceful_stop(mod_cache, state_path, srv_ref), watch_double_key(mod_cache, state_path, srv_ref)`

### `3_steam.py` (v2.3-restore-v20-structure-with-working-bg-worker | 14.9 КБ)
- Назначение: Restores cache block and api block markers in 3_steam.py
- Блок `cache`: `_sd(), flush_all(force=False), _on_win_ctrl(sig), _c_get(k, ttl=604800), _c_set(k, val), rate_stat(add_hit=False), _get_fx(), _get_json(url, timeout=10)`
- Блок `api`: `_tr_ru(txt), _find_app_cand(qn, cc, sd, force=False), get_all_cached_revs(), purge_revs(kind='red'), search_raw(q, cc='RU', force=False), app_details(appid, cc='RU', force=False), quick_rev(q, cc='RU', mode='vis'), main_game_card(q, cc='RU', force=False, pin_id=''), _build_bg_queue()`

### `3_steam_dict.py` (v4.0-bg-worker-190hp-bypass-195-cap | 9.8 КБ)
- Назначение: Calls quick_rev with mode='vis' whenever rem >= 191 so it is never blocked by the old 195 HP idle cap while strictly respecting the 190 HP floor
- Вне блоков: `strip_ed(s), norm_q(s), _clean_bg_title(raw), is_good_match(item_name, q), pick_main(items, q), sc(it), tier_ru(tot, pct), _get_tag_map(), fetch_store_page(aid, dom), fetch_reviews(aid, dom, get_json, spy_pn=None, rec=0, only_all=True), _bg_worker()`

### `3_steam_idle.py` (v4.1-sync-selected-edition-words-js | 9.6 КБ)
- Назначение: Adds Director's Cut, Special, Definitive Edition, Pack, Deluxe to JS _ED_JS so frontend cache keys match Python norm_q
- Вне блоков: `normStmK(s)`

### `3_steam_pop.py` (v1.3-split-dual-steam-popup | 17.3 КБ)
- Назначение: Splits dual Steam popup (Block 2 left + Block 1 right) into core, left, and right blocks (<4.5KB total)
- Блок `core`: `isGameCat(c), cleanStm(raw), normStmK(s), paintStmBtn(btn,miss,pin), applyRevInline(q,res), schedRevVis(), clsStmPop(), togStmPick()`
- Блок `left`: `gradColor(val,maxV,midV), fmtRevInline(v), popPrice(d,fx), popRev(r), fixPopImg(img), buildPopLeft(res)`
- Блок `right`: `buildPopRight(res)`

### `3_ui.py` (v4.24-floor-visible-hp-integer | 7.3 КБ)
- Назначение: Uses Math.floor(200 - STM_USED) in the HP tooltip so 199.60 displays as 199 while internal data retains precision
- Вне блоков: `_ld(fn)`

### `3_ui_css.py` (v2.5-browser-tabs-and-blocks | 5.8 КБ)
- Назначение: Uses # === BLOCK: markers in 3_ui_css.py so 0_chk_meta.py recognizes all 4 CSS sections
- Блок `base`: `(разметка/стили)`
- Блок `tabs`: `(разметка/стили)`
- Блок `table`: `(разметка/стили)`
- Блок `xml_cats`: `(разметка/стили)`

### `3_ui_js.py` (v1.9-split-col-res-and-copy-btn | 21.6 КБ)
- Назначение: Splits col_res from helpers so every block is <4.3KB and adds copy buttons to tab 1
- Блок `helpers`: `(разметка/стили)`
- Блок `col_res`: `initColResize()`
- Блок `branches`: `pickCat(v), togCMenu(e), renderCMenu(), loadMain()`
- Блок `render_tbl`: `render(rst), renderTbl(grps,tot)`
- Блок `xml_api`: `updSelCnt(), togCat(k,f,cnt), selAllCats(), renderCats(hasDb,stTxt)`

### `3_ui_tab1.py` (v2.0-clean-empty-test1 | 0.5 КБ)
- Назначение: Empty garage v1 (Тест 1) ready for experiments
- Блок `html`: `(разметка/стили)`
- Блок `main`: `(разметка/стили)`

### `3_ui_tab2.py` (v2.6-remove-column-width-panel | 3.6 КБ)
- Назначение: Restores clean База XML / Настройки layout without column width controls

### `3_ui_tab3.py` (v2.7-split-save-and-tag-dialogs | 46.0 КБ)
- Назначение: Splits tag_dlg (<2KB) and save_dlg (<2.3KB) into independent blocks
- Блок `html`: `(разметка/стили)`
- Блок `tags`: `getStmStat3(t,c), paintSumBtn3(), togSumCol3(col), passStmFlt3(t,c), togStmOnly3(m), setM3(m), renderTagBar3(), togHide3(k), unhideGrp3(r), togItemTag3(k,id), badgesHtml3(tids,rk)`
- Блок `tag_dlg`: `mkBox3(w,el), openTagPop3(ev,rk), moveTag3(tid,dir), openTagDlg3(tid,el)`
- Блок `save_dlg`: `(разметка/стили)`
- Блок `helpers_tbl_actions`: `cpBtn3(txt,tip), isGameCat(c), cleanStm(raw), actPair3(cpTxt,stmQ,tip,cat), rowLinks3(it), cpRow3(btn), addonKind3(it), isMmo3(it), moveJunkEnd(ft)`
- Блок `helpers_tbl_status`: `stmCell3(), stCell3(tids,rawK,multi,st,allKs), setGrpStyle3(tr,opn), mkSub3(it), _parseFldrChips3(raw), _renderFldrTags3(td,sq), _moveStmToStatusCol3()`
- Блок `render`: `paintColHdr3(), onSelSort3(v), togColSort3(col), ak3(it), makeTr3(g,ix), paintWin3(s,e,keepPos), jumpWin3(dir), checkScroll3(now), filterItems3(qw), buildGroups3(flt,sk,iCmp), render3(rst)`

### `3_ui_tab4.py` (v5.9-remove-tree-progress-counter | 6.8 КБ)
- Назначение: Removes percentage progress bar and DB elapsed time badge from Поиск category tree header
- Блок `html`: `(разметка/стили)`
- Блок `main`: `_setTreeProg(), _fmtDbStat(), _getCatsSnap(), _saveCatsSnap(d), stepSearchTree(idx), renderSearchTreeCrumbs(), renderSearchTree(items,hasDb), initTab4()`

### `3_ui_tab5.py` (v1.2-rename-placeholder-to-test2 | 0.5 КБ)
- Назначение: Updates placeholder text inside #v5 to Тест 2
- Блок `html`: `(разметка/стили)`
- Блок `main`: `(разметка/стили)`

### `3_viewer.py` (v3.0-restore-watch-double-key-exit | 6.8 КБ)
- Назначение: Restores background watch_double_key thread in 3_viewer.py so server saves cache and exits 0.5s after browser tab closes
- Блок `diag`: `_ld_sub(name, fn), read_ver(fp), print_diag()`
- Блок `routes`: `log_message(self, *a), _send(self, ctype, data, code=200), _json(self, obj, code=200), do_GET(self), do_POST(self)`

[END OF PART 2/3]

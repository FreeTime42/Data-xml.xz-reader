# Стартовый отчёт проекта (2026-12-08 11:22) | v1.1 | Часть 3/3

### `3_xml_mgr.py` (v2.0-separate-db-and-info-states | 6.2 КБ)
- Назначение: Returns 'ok' (green) when Info .xml.xz exists and 'part' (blue) when modular .db exists, plus separate counts in get_status
- Вне блоков: `cfn(s), pid_alive(pid), clean_tmp(), auto_hide_xml(), get_paths(), read_stat(), write_stat(busy, pct, msg, pid=0, err=False), get_status(), slice_state(pl, sub_total=0), reset_xml_data(), start_build(mode, targets)`

### `3_xml_split.py` (v1.2-align-forum-dash-split-with-bridge | 4.9 КБ)
- Назначение: Splits forum column by ' - ' so modular .db paths in archives/ match 3_bridge.py category tree
- Вне блоков: `cfn(s), ws(b, p, m, err=False), path_for_parts(parts), match_target(parts, t_list), run_slice(), flush_db(out_p)`

### `3_xml_work.py` (v1.6-fast-bulk-info-500k-no-hang | 5.8 КБ)
- Назначение: Uses preset=0, 256KB per-file write buffers, and periodic gc.collect so extracting 500k+ records never hangs or spikes RAM
- Вне блоков: `cfn(s), ws(b, p, m, err=False), write_arc(out_p, raw_bytes), flush_one(out_p)`

### `42_analyzer.py` (v1.1-clean-draft-and-rebuild-start-reports | 0.9 КБ)
- Назначение: Prints block helpers of 1_console.py for clean block-level patching

### `4_clean.py` (v1.4-protect-marks-and-saves | 2.0 КБ)
- Назначение: Cleans cache, temp reports, and parsed database files while strictly preserving local_data/saves and user_marks.json

### `5_stats.py` (v1.2-safe-json-and-empty-hints | 1.9 КБ)
- Назначение: Wraps database.json read in with-open/try-except and shows clear messages when folders are empty

### `96_sys_info.py` (v1.5-crash-proof-report | 5.0 КБ)
- Назначение: Compact (<5KB) report generator with traceback guard so console window never closes silently on error
- Вне блоков: `safe_sz(p), fmt_sz(sz), f_info(p), build_dir(), build_report()`

### `97_health_check.py` (v2.0-anti-lie-3-level-guard | 10.3 КБ)
- Назначение: Implements Level 1 dead-code scan, Level 2 0_map.py --check integrity verification, Level 3 broken imports/onclick check, and Anti-Lie red flag alert
- Вне блоков: `_count_funcs(txt), _copy_clip(txt), _check_dead_code(srcs, man, add), _check_html_and_imports(srcs, py_files, all_js_funcs, add), run_health(), pr(c_txt, p_txt=None), add(lvl, tag, msg)`

### `98_github_prep.py` (v1.6-keep-block-versions-json | 3.2 КБ)
- Назначение: Adds 00_block_versions.json to ALLOWED_FIXED alongside 00_manifest.json

### `99_help.py` (v3.1-help-steam-4tabs-and-modal-info | 2.3 КБ)
- Назначение: Updates 99_help.py console guide for 4 tabs, Steam integration, modal Info, and column sorting
- Вне блоков: `show_help()`

### `bootstrap/project_report_generator.py` (v1.1-block-mapped-sigs-and-data-contracts | 8.0 КБ)
- Вне блоков: `_sigs_in_chunk(chunk), _parse_blocks_and_sigs(txt), _module_entries(manifest), _header_sections(), generate_start_reports(ver_tag="v1.1")`

[END OF PART 3/3]

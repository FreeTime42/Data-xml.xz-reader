# BUILD: v2.5-browser-tabs-and-blocks | DATE: 2026-12-05 15:18 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_css_3_v25_uses_hash_block_markers_for_meta_validator_u8) — Uses # === BLOCK: markers in 3_ui_css.py so 0_chk_meta.py recognizes all 4 CSS sections

CSS = (
# === BLOCK: base ===
r"""
body{font-family:system-ui,-apple-system,sans-serif;background:#0f1115;color:#e4e6eb;margin:0;padding:0 14px 14px;font-size:13px}
.panel{background:#181c22;border:1px solid #2a303c;border-radius:8px;padding:10px 12px}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
input,select{background:#12151a;border:1px solid #303744;color:#e4e6eb;padding:6px 10px;border-radius:6px;font-size:13px}
input{flex:1;min-width:220px}
.stat{color:#9aa5b4;font-size:12px}
.pill{display:inline-block;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600}
.pg{background:#1e3a2f;color:#68d391}.pn{background:#262c36;color:#cbd5e0}
.btn{display:inline-block;padding:4px 9px;border-radius:5px;font-size:12px;font-weight:600;text-decoration:none;border:none;cursor:pointer;white-space:nowrap}
.btn:disabled{opacity:.45;cursor:not-allowed}
.bb{background:#2b6cb0;color:#fff}.bg{background:#2f855a;color:#fff}.bm{background:#6b46c1;color:#fff}.bd{background:#9b2c2c;color:#fff}
.bstub{background:#262c36;color:#718096;border:1px solid #303744;cursor:pointer}
.acts{display:flex;gap:4px;justify-content:flex-end;align-items:center}
"""
# === END BLOCK: base ===
+
# === BLOCK: tabs ===
r"""
.tabs{display:flex;align-items:flex-end;gap:4px;margin:0 -14px 12px;padding:6px 14px 0;background:#12151a;border-bottom:1px solid #303744}
.tab{background:#181c23;color:#9aa5b4;border:1px solid #262c36;border-bottom:1px solid #303744;padding:7px 14px;border-radius:8px 8px 0 0;cursor:pointer;font-size:13px;font-weight:600;margin-bottom:-1px;transition:.12s}
.tab:hover{color:#e2e8f0;background:#1e232c}
.tab.act{background:#0f1115;color:#fff;border-color:#303744;border-top:2px solid #4299e1;border-bottom-color:#0f1115}
.tabs .pill{margin-bottom:6px}
"""
# === END BLOCK: tabs ===
+
# === BLOCK: table ===
# BUILD: v3.6-remove-top-hp-duplicate-keep-sticky-table-hp | DATE: 2026-12-09 13:22
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_css_3_v36_hides_top_hp_duplicate_and_keeps_sticky_table_hp_u8) — Hides redundant top #stmLoad pill across all viewports so tabs and filters align cleanly while keeping sticky #stm_tbl_hp in table header

# === BLOCK: table ===
# BUILD: v3.6-remove-top-hp-duplicate-keep-sticky-table-hp | DATE: 2026-12-09 13:22
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_css_3_v36_hides_top_hp_duplicate_and_keeps_sticky_table_hp_u8) — Hides redundant top #stmLoad pill across all viewports so tabs and filters align cleanly while keeping sticky #stm_tbl_hp in table header

r"""
table{width:100%;border-collapse:collapse;table-layout:fixed}
th,td{padding:7px 9px;border-bottom:1px solid #2b3342;border-right:2px solid #2d3646;text-align:left;vertical-align:middle;overflow-wrap:break-word;word-break:normal}
th:last-child,td:last-child{border-right:none}
th{background:#1d222b;color:#a0aec0;position:sticky;top:0;z-index:2;font-weight:600;user-select:none;border-right:2px solid #414d63;border-bottom:2px solid #414d63;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.col-res{position:absolute;top:0;right:-5px;width:10px;height:100%;cursor:col-resize;z-index:5}
.col-res::after{content:'';position:absolute;top:12%;bottom:12%;left:4px;width:2px;background:#4a5870;transition:.1s}
th:hover .col-res::after,.col-res:hover::after,.col-res.act::after{background:#4299e1;top:0;bottom:0;width:3px}
.col-guide{position:fixed;top:0;bottom:0;width:3px;background:#4299e1;z-index:999;pointer-events:none;box-shadow:0 0 8px #4299e1}
tr.sub{display:none;background:#13161c}tr.sub.open{display:table-row}
tr.sub td:first-child>div{flex-wrap:wrap!important;gap:4px 8px!important}
tr.sub td:first-child>div>div:first-child{flex:1 1 160px;min-width:120px;line-height:1.35}
.gbox{position:relative;padding-left:16px;min-width:0;flex:1}
.ico{position:absolute;left:0;top:1px;width:14px;color:#63b3ed;font-weight:700}
.badge{display:inline-block;white-space:nowrap;vertical-align:middle;background:#2b6cb0;color:#fff;padding:1px 6px;border-radius:10px;font-size:11px;margin-left:6px}
.pack{background:#975a16;color:#fefcbf;padding:1px 5px;border-radius:4px;font-size:10px;font-weight:700;margin-right:5px}
.tag{background:#2c3340;color:#90cdf4;padding:1px 5px;border-radius:4px;font-size:11px;margin-left:5px}
.num{text-align:right;white-space:nowrap;padding-left:6px;padding-right:6px}.s{color:#68d391;font-weight:600}.dl{color:#63b3ed}
.fldr{color:#8b95a5;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ftags-box{max-height:29px!important}
.ftags-box span{font-size:10px!important;line-height:12px!important}
#stmLoad{display:none!important}
@media (max-width:1320px){
  span[data-rq]>div>div:first-child:not(:last-child){display:none!important}
  #v3 th:nth-child(3){width:146px!important}
  #v3 th:nth-child(4){width:76px!important}
  #v3 th:nth-child(5){width:56px!important}
  #v3 th:nth-child(6){width:68px!important}
  #lbl_sz3{font-size:0}#lbl_sz3::after{content:'Рзм';font-size:12px}
  #lbl_sd3{font-size:0}#lbl_sd3::after{content:'▲';font-size:11px}
  #lbl_dl3{font-size:0}#lbl_dl3::after{content:'⬇';font-size:11px}
}
@media (max-width:1180px){
  body{padding:0 8px 10px;font-size:12.5px}
  .tabs{flex-wrap:wrap;align-items:flex-end;margin:0 -8px 8px;padding:6px 8px 4px;gap:4px}
  .tabs>.tab{flex-shrink:0;padding:5px 10px;font-size:12px}
  #stmTopWrap{flex:1 1 auto;margin-left:auto!important;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:4px 6px}
  #stmTopTools{flex:0 1 auto;margin-left:0!important;flex-wrap:wrap!important;gap:4px 6px;justify-content:flex-end}
  #stm_tbl_hp{display:inline-flex!important;min-width:0!important;max-width:128px!important;padding:1px 6px!important;font-size:10.5px!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:clip!important}
  #v3 .bar>div>div:has(#b_add_t3){flex:1 1 auto!important;margin-left:0!important;padding-right:0!important;border-right:none!important;justify-content:flex-end}
  #stm_tri_cnt{width:auto!important;flex:1 1 140px!important;margin-left:0!important}
  #srch3_bar{position:static!important;height:auto!important;min-height:40px;flex-wrap:wrap!important;padding:5px 0!important;gap:6px!important}
  #v3 thead th{top:0!important}
  #q3{flex:1 1 200px!important;min-width:120px!important}
  #s3{flex:0 1 auto}
  #st3{margin-left:auto;white-space:nowrap}
  th,td{padding:5px 6px}
}
@media (max-width:820px){
  input{min-width:80px}
  #stmTopWrap{flex-basis:100%;padding-top:4px;border-top:1px solid #21262d;justify-content:flex-start}
  #stmTopTools{justify-content:flex-start}
  #v3 table{table-layout:fixed!important;width:100%!important}
  #v3 th:nth-child(5),#v3 td:nth-child(5),#v3 th:nth-child(6),#v3 td:nth-child(6){display:none}
  #v3 th:first-child{width:40%!important}
  #v3 th:nth-child(2){width:24%!important}
  #v3 th:nth-child(2) input{min-width:28px!important;width:100%!important;padding:2px 4px!important;font-size:11px!important}
  #v3 th:nth-child(3){width:22%!important}
  #v3 td:nth-child(3)>div{flex-wrap:wrap!important;gap:3px!important;justify-content:flex-end}
  #v3 th:nth-child(4){width:14%!important}
  .ftags-box span{font-size:9px!important;padding:0 4px!important}
}
@media (max-width:640px){
  .tabs>.tab{padding:4px 6px;font-size:11px;white-space:nowrap}
  #v3 th:nth-child(2),#v3 td:nth-child(2){display:none}
  #v3 th:first-child{width:54%!important}
  #v3 th:nth-child(3){width:30%!important}
  #v3 th:nth-child(4){width:16%!important}
}
"""
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
# === END BLOCK: table ===
+
# === BLOCK: xml_cats ===
r"""
.cwrap{position:relative}.cbtn{background:#12151a;border:1px solid #303744;color:#e4e6eb;padding:6px 10px;border-radius:6px;cursor:pointer;font-size:13px;white-space:nowrap}
.cbtn.act{border-color:#4299e1;color:#90cdf4}
.cmenu{display:none;position:absolute;top:100%;left:0;margin-top:4px;width:360px;max-height:380px;overflow:auto;background:#181c22;border:1px solid #3b4454;border-radius:8px;z-index:20;box-shadow:0 8px 24px rgba(0,0,0,.65)}
.cmenu.open{display:block}.chd{padding:7px 10px;background:#1d222b;border-bottom:1px solid #2a303c;font-size:11px;color:#9aa5b4;display:flex;justify-content:space-between;align-items:center}
.csel{color:#68d391;cursor:pointer;font-weight:600}.crow{display:flex;align-items:center;border-bottom:1px solid #222731;padding:6px 10px;cursor:pointer}
.crow:hover{background:#242b38}.cname{flex:1;display:flex;justify-content:space-between;gap:8px}.cnav{color:#63b3ed;padding:0 6px;font-weight:700}
.pbar{height:8px;background:#12151a;border-radius:4px;overflow:hidden;border:1px solid #2a303c}
.pf{height:100%;background:#3182ce;width:0%;transition:width .25s}
.cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px;max-height:36vh;overflow:auto;margin-top:8px}
.cat{display:flex;align-items:center;gap:6px;background:#12151a;border:1px solid #262c36;padding:6px 8px;border-radius:6px;cursor:pointer}
.cat.ok{border-color:#2f855a;background:#13241c}.cat.part{border-color:#3182ce;background:#141e2b}.cat.sel{box-shadow:inset 0 0 0 1px #63b3ed}
.cat input{flex:0;min-width:auto;margin:0;cursor:pointer}.cl{flex:1;display:flex;justify-content:space-between;gap:6px;overflow:hidden}
.cl span:first-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sitem{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:7px 8px;border-bottom:1px solid #242933}
"""
# === END BLOCK: xml_cats ===
)

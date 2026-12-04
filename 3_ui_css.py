# -*- coding: utf-8 -*-
# TARGET: 3_ui_css.py
# BUILD: v2.3-styled-select-level-btn | DATE: 2026-12-04 20:55 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_css_3_v23_green_select_level_button_u8) — Styles 'Select current level' as a crisp green action button matching .cnav

CSS = """
*{box-sizing:border-box}
body{font-family:Segoe UI,Arial,sans-serif;background:#121417;color:#e4e6eb;margin:0;padding:10px}
.nav{display:flex;gap:8px;margin-bottom:10px;align-items:center;flex-wrap:wrap}
.tab{background:#1c1f24;color:#a8b3cf;border:1px solid #2d323b;padding:7px 13px;border-radius:6px;cursor:pointer;font-size:13px;font-weight:600}
.tab.act{background:#2b6cb0;color:#fff;border-color:#3182ce}
.box{background:#1c1f24;padding:12px;border-radius:8px;margin-bottom:10px;border:1px solid #2a2e35}
.bar{display:flex;gap:8px;flex-wrap:wrap;background:#1c1f24;padding:9px 11px;border-radius:8px;margin-bottom:10px;align-items:center}
input,select{background:#262a30;color:#fff;border:1px solid #3a3f47;padding:6px 8px;border-radius:5px;font-size:13px}
input{flex:1;min-width:160px}
.cpick{position:relative;display:inline-block}
.cbtn{background:#262a30;color:#fff;border:1px solid #3a3f47;padding:6px 11px;border-radius:5px;font-size:13px;cursor:pointer;max-width:340px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:left}
.cbtn.act{border-color:#3182ce;background:#1a2738;color:#90cdf4}
.cmenu{display:none;position:absolute;top:calc(100% + 5px);left:0;width:380px;max-height:400px;overflow-y:auto;background:#181c22;border:1px solid #3a3f47;border-radius:8px;box-shadow:0 12px 28px rgba(0,0,0,.85);z-index:999;padding:6px}
.cmenu.open{display:block}
.chd{display:flex;justify-content:space-between;align-items:center;padding:6px 8px;background:#23272e;border-radius:6px;margin-bottom:6px;font-size:12px;color:#8ab4f8;gap:8px}
.crow{display:flex;align-items:center;justify-content:space-between;border-radius:5px;font-size:12.5px;margin-bottom:3px;gap:4px}
.crow:hover{background:#23272e}
.cname{flex:1;padding:6px 10px;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:10px;min-width:0;border-radius:5px}
.cname span:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cnav,.csel{padding:4px 10px;border-radius:5px;font-size:12px;font-weight:700;cursor:pointer;white-space:nowrap;user-select:none}
.cnav{background:#1f3652;color:#90cdf4;border:1px solid #3182ce}.cnav:hover{background:#2b6cb0;color:#fff}
.csel{background:#1a3629;color:#68d391;border:1px solid #2f855a;max-width:220px;overflow:hidden;text-overflow:ellipsis}.csel:hover{background:#2f855a;color:#fff}
.stat{font-size:12px;color:#9aa0a6;margin-left:auto;white-space:nowrap}
.pill{display:inline-block;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;margin-left:4px}
.pg{background:#1a2e24;color:#68d391;border:1px solid #2f855a}
.pb{background:#1a2738;color:#63b3ed;border:1px solid #2b6cb0}
.pn{background:#23272e;color:#a0aec0;border:1px solid #3a3f47}
.wrap{width:100%;background:#1c1f24;border-radius:8px;overflow:hidden}
table{width:100%;table-layout:fixed;border-collapse:collapse}
th,td{padding:7px 5px;border-bottom:1px solid #2a2e35;text-align:left;font-size:12.5px;overflow-wrap:break-word;word-break:normal;vertical-align:middle}
th{background:#23272e;white-space:nowrap;font-size:11.5px}
th:nth-child(1){width:36%;padding-left:20px}th:nth-child(2){width:19%}th:nth-child(3){width:11%}
th:nth-child(4){width:5%}th:nth-child(5){width:5%}th:nth-child(6){width:8%}th:nth-child(7){width:16%}
td:nth-child(1){padding-left:20px;position:relative}
tr.grp{cursor:pointer;background:#1c1f24}tr.grp:hover{background:#252930}
tr.sub{background:#15181c;display:none}tr.sub.open{display:table-row}
.ico{position:absolute;left:6px;top:8px;width:13px;color:#8ab4f8;user-select:none}
.badge,.pack,.tag{display:inline-block;vertical-align:middle;white-space:nowrap;border-radius:4px;font-size:10.5px;line-height:1.3}
.badge{background:#2f3640;padding:1px 5px;border-radius:10px;color:#8ab4f8;margin-left:5px}
.pack{background:#3d2f1e;color:#f6ad55;padding:1px 5px;margin-right:5px}
.tag{background:#243447;color:#7ec8e3;padding:1px 5px;margin-left:5px}
.fldr{color:#a8b3cf;font-size:11.5px}
.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums;font-size:11.5px}
.s{color:#5cdb95;font-weight:600}.l{color:#ff7675}.dl{color:#74b9ff}
.acts{display:flex;gap:4px;justify-content:flex-end;white-space:nowrap}
.btn{display:inline-block;padding:3px 7px;border-radius:4px;font-size:11px;text-decoration:none;font-weight:600;white-space:nowrap;cursor:pointer;border:none}
.bg{background:#2f855a;color:#fff}.bg:hover{background:#38a169}
.bb{background:#2b6cb0;color:#fff}.bb:hover{background:#3182ce}
.bm{background:#6b46c1;color:#fff}.bm:hover{background:#805ad5}
.bd{background:#9b2c2c;color:#fff}.bd:hover{background:#c53030}
.bstub{background:#22262c;color:#718096;border:1px dashed #3a3f47}
.pbar{height:7px;background:#262a30;border-radius:4px;overflow:hidden;margin:8px 0 4px}
.pf{height:100%;background:#38a169;width:0%;transition:0.25s}
.cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:6px;margin-top:8px}
.cat{background:#23272e;padding:7px 9px;border-radius:6px;display:flex;align-items:center;gap:7px;border:1px solid #3a3f47;font-size:12px;color:#cbd5e0}
.cat.ok{border-color:#2f855a;background:#1a2e24;color:#9ae6b4}
.cat.part{border-color:#2b6cb0;background:#1a2738;color:#90cdf4}
.cat.sel{box-shadow:0 0 0 2px #f6ad55}
.cat input{flex:none;min-width:auto;margin:0;cursor:pointer}
.cl{display:flex;justify-content:space-between;flex:1;cursor:pointer;gap:6px}
.sitem{background:#1c1f24;padding:9px 12px;border-radius:6px;margin-bottom:6px;border:1px solid #2a2e35;display:flex;justify-content:space-between;align-items:center;gap:10px}
"""

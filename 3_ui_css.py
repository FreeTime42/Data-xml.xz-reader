# -*- coding: utf-8 -*-
# TARGET: 3_ui_css.py
# BUILD: v2.4-modular-compact-css | DATE: 2026-12-04 23:37 | ENCODING: UTF-8 (no BOM)
# CODE: (ui_css_3_v24_splits_css_blocks_and_compacts_under_5kb_u8) — Adds .btn:disabled, splits CSS into layout/components blocks, and fits under 5 KB

CSS = """
/* === BLOCK: layout === */
*{box-sizing:border-box}
body{font-family:Segoe UI,Arial,sans-serif;background:#121417;color:#e4e6eb;margin:0;padding:10px}
.nav,.bar,.acts,.chd,.crow,.cname,.cl,.sitem,.cat{display:flex;align-items:center}
.chd,.crow,.cname,.cl,.sitem{justify-content:space-between}
.nav,.bar,.box{margin-bottom:10px}.nav,.bar{gap:8px;flex-wrap:wrap}
.tab,.box,.bar,.wrap,.sitem{background:#1c1f24}
.box,.bar,.wrap,.cmenu{border-radius:8px}
.tab,.cbtn,.cname,.cnav,.csel,tr.grp,.btn,.cat input,.cl{cursor:pointer}
.tab{color:#a8b3cf;border:1px solid #2d323b;padding:7px 13px;border-radius:6px;font-size:13px;font-weight:600}
.tab.act,.bb:hover,.cnav:hover{background:#2b6cb0;color:#fff;border-color:#3182ce}
.box,.sitem,.cmenu{border:1px solid #2a2e35}.box{padding:12px}.bar{padding:9px 11px}
input,select,.cbtn{background:#262a30;color:#fff;border:1px solid #3a3f47;padding:6px 8px;border-radius:5px;font-size:13px}
input{flex:1;min-width:160px}.cpick{position:relative;display:inline-block}
.cbtn{padding:6px 11px;max-width:340px;text-align:left}
.cbtn,.cname span:first-child,.csel{overflow:hidden;text-overflow:ellipsis}
.cbtn,.cnav,.csel,.stat,th,.badge,.pack,.tag,.num,.acts,.btn{white-space:nowrap}
.cbtn.act,.cat.part{border-color:#3182ce;background:#1a2738;color:#90cdf4}
.cmenu{display:none;position:absolute;top:calc(100% + 5px);left:0;width:380px;max-height:400px;overflow-y:auto;background:#181c22;border-color:#3a3f47;box-shadow:0 12px 28px rgba(0,0,0,.85);z-index:999;padding:6px}
.cmenu.open{display:block}
.chd,.crow,.cname,.cnav,.csel,.cat,.sitem{border-radius:5px}
.chd{padding:6px 8px;background:#23272e;margin-bottom:6px;font-size:12px;color:#8ab4f8;gap:8px}
.crow{font-size:12.5px;margin-bottom:3px;gap:4px}.crow:hover{background:#23272e}
.cname{flex:1;padding:6px 10px;gap:10px;min-width:0}
.cnav,.csel{padding:4px 10px;font-size:12px;font-weight:700;user-select:none}
.cnav{background:#1f3652;color:#90cdf4;border:1px solid #3182ce}
.csel{background:#1a3629;color:#68d391;border:1px solid #2f855a;max-width:220px}.csel:hover{background:#2f855a;color:#fff}
/* === END BLOCK: layout === */
/* === BLOCK: components === */
.stat{font-size:12px;color:#9aa0a6;margin-left:auto}
.pill,.badge,.pack,.tag,.btn{display:inline-block}
.pill{padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;margin-left:4px}
.pg,.cat.ok{background:#1a2e24;border:1px solid #2f855a}.pg{color:#68d391}
.pb{background:#1a2738;color:#63b3ed;border:1px solid #2b6cb0}.pn{background:#23272e;color:#a0aec0;border:1px solid #3a3f47}
.wrap{width:100%;overflow:hidden}
table{width:100%;table-layout:fixed;border-collapse:collapse}
th,td{padding:7px 5px;border-bottom:1px solid #2a2e35;text-align:left;font-size:12.5px;overflow-wrap:break-word;vertical-align:middle}
th{background:#23272e;font-size:11.5px}
th:nth-child(1),td:nth-child(1){padding-left:20px}
th:nth-child(1){width:36%}th:nth-child(2){width:19%}th:nth-child(3){width:11%}
th:nth-child(4),th:nth-child(5){width:5%}th:nth-child(6){width:8%}th:nth-child(7){width:16%}
td:nth-child(1){position:relative}
tr.grp:hover{background:#252930}
tr.sub{background:#15181c;display:none}tr.sub.open{display:table-row}
.ico{position:absolute;left:6px;top:8px;width:13px;color:#8ab4f8;user-select:none}
.badge,.pack,.tag{vertical-align:middle;border-radius:4px;font-size:10.5px;line-height:1.3}
.badge{background:#2f3640;padding:1px 5px;border-radius:10px;color:#8ab4f8;margin-left:5px}
.pack{background:#3d2f1e;color:#f6ad55;padding:1px 5px;margin-right:5px}
.tag{background:#243447;color:#7ec8e3;padding:1px 5px;margin-left:5px}
.fldr{color:#a8b3cf;font-size:11.5px}
.num{text-align:right;font-variant-numeric:tabular-nums;font-size:11.5px}
.s{color:#5cdb95;font-weight:600}.l{color:#ff7675}.dl{color:#74b9ff}
.acts{display:flex;align-items:center;gap:4px;justify-content:flex-end}
.btn{padding:3px 7px;border-radius:4px;font-size:11px;text-decoration:none;font-weight:600;border:none;color:#fff}
.btn:disabled{opacity:.45;cursor:not-allowed}
.bg{background:#2f855a}.bg:hover,.pf{background:#38a169}.bb{background:#2b6cb0}.bm{background:#6b46c1}.bm:hover{background:#805ad5}.bd{background:#9b2c2c}.bd:hover{background:#c53030}
.bstub{background:#22262c;color:#718096;border:1px dashed #3a3f47}
.pbar{height:7px;background:#262a30;border-radius:4px;overflow:hidden;margin:8px 0 4px}.pf{height:100%;width:0%;transition:.25s}
.cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:6px;margin-top:8px}
.cat{display:flex;align-items:center;background:#23272e;padding:7px 9px;gap:8px;border:1px solid #3a3f47;font-size:12px;color:#cbd5e0;min-width:0}
.cat.ok{color:#9ae6b4}.cat.sel{box-shadow:0 0 0 2px #f6ad55}
.cat input{flex:none;width:auto;min-width:0;margin:0;cursor:pointer}
.cl{display:flex;align-items:center;justify-content:space-between;flex:1;gap:8px;min-width:0;cursor:pointer}
.cl span:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.cl span:last-child{flex-shrink:0;color:#8ab4f8;font-variant-numeric:tabular-nums}
.sitem{display:flex;align-items:center;justify-content:space-between;padding:9px 12px;margin-bottom:6px;gap:10px}
/* === END BLOCK: components === */
"""

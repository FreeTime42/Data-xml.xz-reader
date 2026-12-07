# BUILD: v5.0-tab3-sqlite-search | DATE: 2026-12-07 22:02
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab4_3_v50_mounts_sqlite_search_in_tab3_u8) — Embeds SQLite archive search panel inside 3rd tab (#v4) renamed to Поиск

HTML = (
# === BLOCK: html ===
r"""
<div id="v4" style="display:none">
  <div class="panel">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px">
      <b style="font-size:13.5px;color:#e6edf3">Поиск по базе SQLite</b>
      <span id="sscope" class="pill pn" style="font-size:11.5px">Область: вся база SQLite</span>
    </div>
    <div class="bar" style="margin-bottom:8px">
      <input id="sq" placeholder="Поиск по всей базе SQLite (или внутри выбранного раздела)..." onkeydown="if(event.key==='Enter')doSearch()">
      <button class="btn bb" onclick="doSearch()">Найти</button>
      <span id="sst" class="stat"></span>
    </div>
    <div id="sres"></div>
  </div>
</div>
"""
# === END BLOCK: html ===
)

JS = r"""
// === BLOCK: main ===
function syncSearchScope(){
  const sc=document.getElementById('sscope');
  if(!sc)return;
  sc.textContent=spath.length?('Раздел: '+spath.join(' > ')):'Область: вся база SQLite';
}
document.addEventListener('click',function(e){
  if(e.target&&e.target.id==='t4')syncSearchScope();
});
// === END BLOCK: main ===
"""

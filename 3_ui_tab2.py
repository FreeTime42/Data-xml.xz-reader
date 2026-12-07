# BUILD: v1.7-sync-slot2-disabled-state | DATE: 2026-12-07 22:35
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab2_3_v17_syncs_button2_disabled_state_via_observer_u8) — Automatically enables/disables button 2 (2. Модули) based on database presence and busy state

HTML = r"""
<div id="v2" style="display:none">
  <div class="panel" style="margin-bottom:12px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
      <div id="xst" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px">Проверка папки xml/...</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button id="xb1" class="btn bb" onclick="runTab2Db()">1. База данных</button>
        <button id="xb_slot2" class="btn bb" onclick="runTab2Slot2()">2. Модули</button>
        <button id="xb2" class="btn bg" onclick="runXml('info',true)">3. Скачать Info (<span id="sc">0</span>)</button>
        <button id="xb4" class="btn bd" onclick="rstXml()">4. Сбросить</button>
      </div>
    </div>
    <div class="pbar"><div id="xpf" class="pf"></div></div>
    <div id="xmsg" class="fldr" style="margin-top:6px"></div>
  </div>
  <div class="panel">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #2a2e35">
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
        <button id="bk" class="btn bb" style="display:none" onclick="spath.pop();loadCats()">◂ Назад</button>
        <div id="crumb" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px">Разделы в SQLite</div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button class="btn bb" onclick="selAllCats()">Выбрать все</button>
        <button class="btn bd" onclick="sel.clear();updSelCnt();renderCats(true)">Снять галочки</button>
      </div>
    </div>
    <div id="cats" class="cats"></div>
  </div>
</div>
<script>
function runTab2Db(){
  if(confirm('Запустить сборку / обновление основного файла базы данных (.db)?')){
    runXml('db',false);
  }
}
function runTab2Slot2(){
  const scope=sel.size?('выбранные разделы ('+sel.size+' шт.)'):'ВСЮ базу данных';
  if(confirm('Нарезать '+scope+' на отдельные файлы .db по папкам в local_data/xml/archives/?')){
    runXml('split_db',sel.size>0);
  }
}
(function(){
  const xst=document.getElementById('xst'),s2=document.getElementById('xb_slot2'),b1=document.getElementById('xb1');
  if(!xst||!s2||!b1)return;
  const sync=()=>{s2.disabled=b1.disabled||xst.textContent.indexOf('SQLite: нет')>=0;};
  new MutationObserver(sync).observe(xst,{childList:true,subtree:true,characterData:true});
  new MutationObserver(sync).observe(b1,{attributes:true,attributeFilter:['disabled']});
})();
</script>
"""

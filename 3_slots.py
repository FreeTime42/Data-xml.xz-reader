# BUILD: v1.0-tab-slots-and-widgets-engine | DATE: 2026-12-07 22:15
# ENCODING: UTF-8 (no BOM)
# CODE: (slots_3_v10_composable_tab_slots_and_widgets_u8) — Core JS registry for mounting configurable widgets into fixed tab containers and nesting widgets

JS = r"""
// === BLOCK: core ===
// EXPORTS: registerWidget, mountWidget, mountNested, getTabSlots
const UI_WIDGETS = {};
const TAB_SLOTS = {
  3: {pos: 1, addr: 'v3', title: 'Игры', widget: null},
  1: {pos: 2, addr: 'v1', title: 'Тест 1', widget: null},
  5: {pos: 3, addr: 'v5', title: 'Тест 2', widget: null},
  4: {pos: 4, addr: 'v4', title: 'Поиск', widget: null},
  2: {pos: 5, addr: 'v2', title: 'База XML / Поиск архива', widget: null}
};

function registerWidget(widgetId, defOpts, mountFn){
  UI_WIDGETS[widgetId] = {id: widgetId, defOpts: defOpts || {}, mount: mountFn};
}

function _buildWidgetCtx(hostEl, addr, title, opts, depth){
  return {
    el: hostEl,
    addr: addr,
    title: title,
    opts: opts || {},
    depth: depth || 0,
    mountInSlot(slotSelector, childWidgetId, childOpts){
      const subHost = hostEl.querySelector(slotSelector);
      if(!subHost){ console.warn('[SLOTS] Слот не найден:', slotSelector); return null; }
      return mountNested(subHost, addr + '->' + slotSelector, title, childWidgetId, childOpts, (depth || 0) + 1);
    }
  };
}

function mountNested(hostEl, addr, title, widgetId, opts, depth){
  const w = UI_WIDGETS[widgetId];
  if(!w){
    hostEl.innerHTML = '<div class="panel" style="color:#feb2b2">Виджет «' + esc(widgetId) + '» не зарегистрирован</div>';
    return null;
  }
  const merged = Object.assign({}, w.defOpts, opts || {});
  hostEl.innerHTML = '';
  const ctx = _buildWidgetCtx(hostEl, addr, title, merged, depth || 0);
  w.mount(ctx);
  return ctx;
}

function mountWidget(tabNum, widgetId, opts){
  const slot = TAB_SLOTS[tabNum];
  if(!slot) return null;
  const host = document.getElementById(slot.addr);
  if(!host) return null;
  slot.widget = {id: widgetId, opts: opts || {}};
  return mountNested(host, slot.addr, slot.title, widgetId, opts, 0);
}

function getTabSlots(){
  return JSON.parse(JSON.stringify(TAB_SLOTS));
}
// === END BLOCK: core ===
"""

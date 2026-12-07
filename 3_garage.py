# BUILD: v1.0-garage-car-composition-engine | DATE: 2026-12-07 21:32
# ENCODING: UTF-8 (no BOM)
# CODE: (garage_3_v10_composable_garages_and_cars_engine_u8) — Core JS registry for parking configurable cars into fixed tab garages and nesting cars inside cars

JS = r"""
// === BLOCK: core ===
// EXPORTS: registerCar, parkCar, parkNested, getGarageState
const GARAGE_CARS = {};
const GARAGE_SLOTS = {
  3: {pos: 1, addr: 'v3', owner: 'Игры', car: null},
  1: {pos: 2, addr: 'v1', owner: 'Тест 1', car: null},
  4: {pos: 3, addr: 'v4', owner: 'Тест 2', car: null},
  5: {pos: 4, addr: 'v5', owner: 'Тест 3', car: null},
  2: {pos: 5, addr: 'v2', owner: 'База XML / Поиск архива', car: null}
};

function registerCar(carId, defSpec, mountFn){
  GARAGE_CARS[carId] = {id: carId, defSpec: defSpec || {}, mount: mountFn};
}

function _buildCarCtx(hostEl, addr, owner, spec, depth){
  return {
    el: hostEl,
    addr: addr,
    owner: owner,
    spec: spec || {},
    depth: depth || 0,
    parkInSlot: function(slotSelector, childCarId, childSpec){
      const subHost = hostEl.querySelector(slotSelector);
      if(!subHost){ console.warn('[GARAGE] Слот не найден:', slotSelector); return null; }
      return parkNested(subHost, addr + '->' + slotSelector, owner, childCarId, childSpec, (depth || 0) + 1);
    }
  };
}

function parkNested(hostEl, addr, owner, carId, spec, depth){
  const car = GARAGE_CARS[carId];
  if(!car){
    hostEl.innerHTML = '<div class="panel" style="color:#feb2b2">Машина «' + esc(carId) + '» не зарегистрирована</div>';
    return null;
  }
  const merged = Object.assign({}, car.defSpec, spec || {});
  hostEl.innerHTML = '';
  const ctx = _buildCarCtx(hostEl, addr, owner, merged, depth || 0);
  car.mount(ctx);
  return ctx;
}

function parkCar(garageNum, carId, spec){
  const g = GARAGE_SLOTS[garageNum];
  if(!g) return null;
  const host = document.getElementById(g.addr);
  if(!host) return null;
  g.car = {id: carId, spec: spec || {}};
  return parkNested(host, g.addr, g.owner, carId, spec, 0);
}

function getGarageState(){
  return JSON.parse(JSON.stringify(GARAGE_SLOTS));
}
// === END BLOCK: core ===

// === BLOCK: demo_cars ===
// UNUSED: empty_bay, mini_widget — демо-машины убраны, гаражи Тест 1 / Тест 2 / Тест 3 оставлены пустыми
// === END BLOCK: demo_cars ===
"""

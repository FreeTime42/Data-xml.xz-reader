# BUILD: v1.2-add-in-dev-badge-to-sub-row | DATE: 2026-12-11 11:44
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_3_3_v12_adds_in_dev_badge_to_sub_row_u8) — Adds 'В РАЗРАБОТКЕ' badge to individual release rows in mkSub3 and splits 3_ui_tab3_3.py into sub_row and col_tags blocks
# CHAIN: 3_ui_tab3.py [4/6] | PREV: 3_ui_tab3_2.py | NEXT: 3_ui_tab3_4.py
# REQUIRES: MRK, M3, key3, badgesHtml3, addonKind3, isMmo3, rowLinks3, cpBtn3, moveJunkEnd, REV_M, normStmK, esc | PROVIDES: stmCell3, stCell3, setGrpStyle3, mkSub3, _renderFldrTags3, _moveStmToStatusCol3

JS_PART = r"""
function stmCell3(){return '';}
function stCell3(tids,rawK,multi,st,allKs){
  let act='';
  if(!st){
    const isH=MRK.hidden.includes(rawK);
    act='<button class="btn '+(isH?'bg':'bd')+'" style="padding:1px 6px;font-size:10.5px" data-k="'+esc(rawK)+'" onclick="event.stopPropagation();togHide3(this.dataset.k)">'+(isH?'Вернуть':'Скрыть')+'</button>';
  }else if(M3==='hid'||((allKs||[]).length&&allKs.every(function(x){return MRK.hidden.includes(x);}))){
    act='<button class="btn bg" style="padding:1px 6px;font-size:10.5px" data-ks="'+esc(JSON.stringify(allKs||[]))+'" onclick="event.stopPropagation();unhideGrp3(this.dataset.ks)">'+(multi?'Вернуть все':'Вернуть')+'</button>';
  }
  const pls=st?'':'<span style="color:#63b3ed;cursor:pointer;font-weight:700;font-size:12px;line-height:1;padding:0 5px;display:inline-flex;align-items:center;justify-content:center;border:1px dashed #2d3748;border-radius:4px" data-k="'+esc(rawK)+'" onclick="event.stopPropagation();openTagPop3(event,this.dataset.k)" title="Добавить или изменить тег">+</span>';
  const hasTags=(tids&&tids.length)||!st;
  const tagBox=hasTags?'<div style="display:flex;flex-wrap:wrap;gap:2px 3px;align-items:center">'+badgesHtml3(tids,st?'':esc(rawK))+pls+'</div>':'';
  const left='<div class="st-left" style="display:flex;align-items:center;gap:4px;flex-wrap:wrap;min-width:0;flex:1">'+tagBox+'</div>';
  const right='<div class="st-right" style="margin-left:auto;flex-shrink:0;display:flex;align-items:center;justify-content:flex-end;gap:5px">'+act+'</div>';
  return '<div style="display:flex;align-items:center;gap:4px;width:100%">'+left+right+'</div>';
}
function setGrpStyle3(tr,opn){
  const ic=tr.querySelector('.ico');
  if(ic)ic.textContent=opn?'▾':'▸';
  tr.style.background=opn?'#1b2432':'';
}
function mkSub3(it){
  const sr=document.createElement('tr'),rk=key3(it),au=it.author?'<div style="color:#b794f4;font-size:11px">Автор: '+esc(it.author)+'</div>':'';
  sr.className='sub open';sr.style.display='table-row';sr.style.background='#12161d';
  const kd=addonKind3(it);
  const kdBdg=kd===1?'<span class="pack" style="background:#2b6cb0;color:#ebf8ff;margin-right:0">РУС</span>':(kd===2?'<span class="pack" style="background:#553c9a;color:#e9d8fd;margin-right:0">МОД</span>':(kd===3?'<span class="pack" style="background:#2c7a7b;color:#e6fffa;margin-right:0">ГАЙД</span>':(kd===4?'<span class="pack" style="background:#0987a0;color:#e6fffa;margin-right:0">VR</span>':'')));
  const ft0=String(it.full_title||'');const nekBdg=/\[\s*Некондиционная\s+раздача\s*\]/i.test(ft0)?'<span class="pack" style="background:#742a2a;color:#fed7d7;border:1px solid #c53030;margin-right:0">НЕК.Р.</span>':'';const demBdg=/\[\s*(?:Демоверсия|Demo)\s*\]/i.test(ft0)?'<span class="pack" style="background:#234e52;color:#b2f5ea;border:1px solid #319795;margin-right:0">ДЕМО</span>':'';const devBdg=nekBdg+demBdg+(/\[\s*(?:В\s+разработке|Early\s+Access|Ранний\s+доступ)\s*\]/i.test(ft0)?'<span class="pack" style="background:#744210;color:#fefcbf;border:1px solid #b7791f;margin-right:0">В РАЗРАБОТКЕ</span>':'');
  const mmoBdg=(typeof isMmo3==='function'&&isMmo3(it))?'<span class="pack" style="background:#702459;color:#fed7e2;margin-right:0">MMO</span>':'';
  const pk=it.is_pack?'<span class="pack" style="margin-right:0">СБОРНИК</span>':'';
  const rBtns='<div style="display:flex;align-items:center;gap:4px;flex-shrink:0">'+devBdg+mmoBdg+kdBdg+pk+rowLinks3(it)+cpBtn3(it.full_title,'Скопировать название')+'</div>';
  const tit='<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:6px"><div>'+moveJunkEnd(it.full_title)+'</div>'+rBtns+'</div>';
  sr.innerHTML='<td style="padding:2px 6px 2px 22px;box-shadow:inset 3px 0 0 #3182ce;color:#e2e8f0">'+tit+'</td><td class="fldr" style="padding-top:2px;padding-bottom:2px" title="'+esc(it.folder_cat)+'">'+esc(it.folder_cat)+au+'</td><td style="padding-top:2px;padding-bottom:2px">'+stCell3(MRK.item_tags[rk]||[],rk,false,false)+'</td><td class="num" style="padding-top:2px;padding-bottom:2px">'+it.size+'</td><td class="num s" style="padding-top:2px;padding-bottom:2px">'+it.seeds+'</td><td class="num dl" style="padding-top:2px;padding-bottom:2px">'+it.downloads.toLocaleString()+'</td>';
  return sr;
}

function _parseFldrChips3(raw){
  const paths=String(raw||'').split(',').map(x=>x.trim()).filter(Boolean);
  const deep=[],plat=[];
  paths.forEach(p=>{
    const segs=p.split('>').map(x=>x.trim()).filter(Boolean);
    if(segs.length>=2&&!plat.includes(segs[1]))plat.push(segs[1]);
    let leaf=segs[segs.length-1]||'';
    const pm=leaf.match(/\(([^)]+)\)/);
    if(pm)leaf=pm[1].trim();
    if(leaf&&!deep.includes(leaf))deep.push(leaf);
  });
  return {deep,plat};
}
function _renderFldrTags3(td,sq){
  td.style.whiteSpace='normal';
  if(!td.dataset.rawCat){td.dataset.rawCat=td.getAttribute('title')||td.textContent||'';td.removeAttribute('title');}
  const rawCat=td.dataset.rawCat;
  const rv=sq?(REV_M.get(sq)||REV_M.get(normStmK(sq))):null;
  const stmTags=(rv&&Array.isArray(rv.tags))?rv.tags:[];
  const sig=(stmTags.length?'S:'+stmTags.join('|'):'F:'+rawCat);
  if(td.dataset.tgSig===sig)return;
  td.dataset.tgSig=sig;
  td.textContent='';
  const box=document.createElement('div');
  box.className='ftags-box';
  box.style.cssText='position:relative;display:flex;flex-wrap:wrap;gap:2px 3px;max-height:27px;overflow:hidden;padding-right:15px;align-items:center';
  td.appendChild(box);
  const mkChip=(txt,isStm)=>'<span style="background:'+(isStm?'#1a293a':'#1e2430')+';color:'+(isStm?'#66c0f4':'#cbd5e0')+';border:1px solid '+(isStm?'#2a475e':'#374151')+';border-radius:3px;padding:0 4px;font-size:9.5px;line-height:11px;white-space:nowrap">'+esc(txt)+'</span>';
  if(stmTags.length){
    box.innerHTML=stmTags.map(t=>mkChip(t,true)).join('');
    box.onmouseenter=()=>{if(typeof showStmTip==='function')showStmTip(box,'<b style="color:#66c0f4">Метки Steam:</b><br>'+stmTags.map(esc).join(', ')+'<div style="margin-top:5px;padding-top:4px;border-top:1px solid #2d3748;color:#8b95a5;font-size:11px">'+esc(rawCat)+'</div>');};
  }else{
    const {deep,plat}=_parseFldrChips3(rawCat);
    box.innerHTML=deep.map(t=>mkChip(t,false)).join('');
    if(plat.length){
      const extra=document.createElement('span');
      extra.innerHTML=mkChip(plat[0],false);
      const chipEl=extra.firstChild;
      box.appendChild(chipEl);
      if(box.scrollHeight>box.clientHeight+1)chipEl.remove();
    }
    box.onmouseenter=()=>{if(typeof showStmTip==='function')showStmTip(box,'<b style="color:#e2e8f0">Раздел трекера:</b><br>'+esc(rawCat));};
  }
  box.onmouseleave=()=>{if(typeof hideStmTip==='function')hideStmTip();};
  requestAnimationFrame(()=>{
    if(box.scrollHeight>box.clientHeight+1&&!box.querySelector('.ftags-more')){
      const d=document.createElement('span');
      d.className='ftags-more';
      d.textContent='...';
      d.style.cssText='position:absolute;right:0;bottom:0;background:#1a293a;color:#90cdf4;border:1px solid #2a475e;border-radius:3px;padding:0 3px;font-size:9.5px;line-height:11px;font-weight:700';
      box.appendChild(d);
    }
  });
}
function _moveStmToStatusCol3(){
  const tb=document.getElementById('tb3');if(!tb)return;
  const tbl=tb.closest('table');
  if(tbl){
    const ths=tbl.querySelectorAll('th'),hp=tbl.querySelector('#stm_tbl_hp');
    if(ths[0]&&hp&&!ths[0].contains(hp)){
      const res=ths[0].querySelector('.col-res');
      const wrap=document.createElement('div');
      wrap.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;padding-right:6px';
      const lbl=document.createElement('span');lbl.textContent='Игра / Ветка';
      wrap.append(lbl,hp);ths[0].textContent='';ths[0].appendChild(wrap);
      if(res)ths[0].appendChild(res);
    }
    ths.forEach(th=>{
      const tx=th.textContent.trim();
      if(tx==='Раздел')th.textContent='Метки';
      if(tx.startsWith('Статус')){const fl=th.querySelector('div');if(fl){fl.style.justifyContent='flex-end';fl.style.gap='8px';}else th.style.textAlign='right';}
    });
  }
  tb.querySelectorAll('tr.grp').forEach(tr=>{
    const tds=tr.children;if(tds.length<3)return;
    for(let i=0;i<tds.length;i++){tds[i].style.paddingTop='2px';tds[i].style.paddingBottom='2px';}
    const cp=tds[0].querySelector('button[data-cp]'),pk=tds[0].querySelector('.gbox .pack');
    if(pk&&cp){pk.style.marginRight='0';cp.before(pk);}
    if(cp&&!tds[0].querySelector('.mmo-bdg')){
      const gi=Number(tr.dataset.gi),g=(typeof GPS3!=='undefined'&&GPS3[gi])||null;
      const hasMmo=g?g.items.some(isMmo3):isMmo3({folder_cat:tds[1].title||tds[1].textContent,full_title:tds[0].textContent});
      if(hasMmo){const sp=document.createElement('span');sp.className='pack mmo-bdg';sp.style.cssText='background:#702459;color:#fed7e2;margin-right:0';sp.textContent='MMO';cp.before(sp);}
    }
    const rq=tds[0].querySelector('span[data-rq]')||tds[2].querySelector('span[data-rq]');
    _renderFldrTags3(tds[1],rq?rq.dataset.rq:'');
    const btn=tds[0].querySelector('button[data-sq]');if(!btn)return;
    const dst=tds[2].querySelector('.st-right')||tds[2];
    if(rq)dst.prepend(rq);if(rq)rq.after(btn);else dst.prepend(btn);
  });
}
setTimeout(()=>{const tb=document.getElementById('tb3');if(tb)new MutationObserver(_moveStmToStatusCol3).observe(tb,{childList:true});_moveStmToStatusCol3();setInterval(_moveStmToStatusCol3,900);},80);
"""

# BUILD: v1.1-add-chain-and-provides-markers | DATE: 2026-12-09 15:52
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab3_2_3_v11_adds_chain_and_provides_headers_u8) — Adds CHAIN (3/6: 3_ui_tab3_1.py <-> 3_ui_tab3_3.py) and PROVIDES markers to 3_ui_tab3_2.py
# CHAIN: 3_ui_tab3.py [3/6] | PREV: 3_ui_tab3_1.py | NEXT: 3_ui_tab3_3.py
# REQUIRES: REV_M, REV_IN, normStmK, esc, mkInfoLinks, openStmPop | PROVIDES: cpBtn3, isGameCat, cleanStm, actPair3, rowLinks3, cpRow3, addonKind3, isMmo3, moveJunkEnd

JS_PART = r"""
function cpBtn3(txt,tip){
  return '<button class="btn pn" style="padding:1px 5px;font-size:11px;flex-shrink:0" data-cp="'+esc(txt)+'" onclick="event.stopPropagation();cpRow3(this)" title="'+esc(tip||'Скопировать')+'">⧉</button>';
}
function isGameCat(c){
  const s=String(c||'').trim().toLowerCase();
  return s.startsWith('игры >')&&!s.includes('антологии и сборники')&&!s.includes('прочее для windows-игр');
}
function cleanStm(raw){
  let s=String(raw||'').trim();
  while(s.startsWith('[')){const e=s.indexOf(']');if(e<0)break;s=s.slice(e+1).trim();}
  for(const sep of [' [P]',' [L]',' [RUS',' [ENG',' | ',' (19',' (20']){
    const p=s.indexOf(sep);if(p>0)s=s.slice(0,p);
  }
  const hasCyr=t=>/[а-яё]/i.test(t),hasLat=t=>/[a-z]{3,}/i.test(t);
  if(s.includes(' / ')){
    const parts=s.split(' / ').map(x=>x.trim()).filter(Boolean);
    s=parts.find(x=>!hasCyr(x)&&!/[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]/.test(x)&&hasLat(x))||parts[0];
  }
  s=s.replace(/[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af®™©！，。]+/g,' ').trim();
  s=s.replace(/^Антология:\s*/i,'').replace(/^Half\s*Life:\s*(Episode\s+(?:One|Two))/i,'Half Life 2 $1');
  if(s.includes(': ')){
    const [L,R]=s.split(/:\s+/,2);
    if(hasCyr(L)&&!hasCyr(R)&&hasLat(R))s=R;
    else if(!hasCyr(L)&&!hasCyr(R)&&L.split(/\s+/).length>=3&&R.split(/\s+/).length>=3)s=L;
    else if(!hasCyr(L)&&!hasCyr(R))s=L+' '+R;
  }
  if(hasCyr(s)&&hasLat(s)){
    const latOnly=s.replace(/[а-яё«»„“]+/gi,' ').replace(/\s{2,}/g,' ').trim();
    if(latOnly.length>=4)s=latOnly;
  }
  return s.replace(/[()\[\].]+/g,' ').replace(/\bThe\s*$/i,'').replace(/\s{2,}/g,' ').trim();
}
function actPair3(cpTxt,stmQ,tip,cat){
  const sq=cleanStm(stmQ),nk=normStmK(sq);
  const cached=REV_M.get(sq)||REV_M.get(nk);
  const inQ=typeof REV_IN!=='undefined'&&(REV_IN.has(sq)||REV_IN.has(nk));
  const noStm=cached&&cached.ok===false,lit=(cached&&cached.ok)||inQ;
  const st=noStm?'background:#4a1c24;color:#feb2b2;border:1px solid #9b2c2c':(lit?'background:#1b4d89;color:#fff;border:1px solid #4299e1':'background:#181c22;color:#718096;border:1px solid #2d3748');
  const sb=isGameCat(cat)?'<button class="btn" style="padding:1px 5px;font-size:10.5px;flex-shrink:0;'+st+'" data-sq="'+esc(sq)+'" onclick="event.stopPropagation();openStmPop(this.dataset.sq)">Steam</button>':'';
  return sb+cpBtn3(cpTxt,tip);
}
function rowLinks3(it){
  const mg=it.hash?('<a class="btn bm" style="padding:1px 6px;font-size:10.5px" href="magnet:?xt=urn:btih:'+it.hash+'&tr=http://retracker.local" onclick="event.stopPropagation()">Magnet</a>'):'<span class="btn bstub" style="padding:1px 5px;font-size:10.5px">Нет Magnet</span>';
  return mkInfoLinks(it)+mg;
}
function cpRow3(btn){
  const t=btn.dataset.cp||'';
  if(navigator.clipboard)navigator.clipboard.writeText(t).catch(function(){});
  else{
    const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();
  }
  btn.textContent='✓';btn.style.background='#2f855a';btn.style.color='#fff';
  setTimeout(function(){btn.textContent='⧉';btn.style.background='';btn.style.color='';},900);
}
function addonKind3(it){
  const f=((it.folder_cat||'')+' '+(it.full_title||'')).toLowerCase();
  if(f.includes('русификатор'))return 1;
  if(/(?:\bvr\b|\[vr\]|\(vr\))/.test(f))return 4;
  if(/модификац|\bмод(?:ы|пак)?\b|дополнен|карты|скины|сценарии|столы|треков\s+для/.test(f))return 2;
  if(/руководств|\bгайд/.test(f))return 3;
  return 0;
}
function isMmo3(it){
  const f=((it.folder_cat||'')+' '+(it.full_title||'')).toLowerCase();
  if(f.includes('peggle'))return false;
  return /(?:\bmmorpg\b|\bmmo\b|\[mmo\]|\(mmo\)|онлайн-игр|онлайн игр|сервер\s+аллод|world\s+of\s+warcraft|lineage\s*ii|genshin\s+impact|honkai:\s*star\s+rail)/.test(f);
}
function moveJunkEnd(ft){
  let s=String(ft||'').trim(),front=[],junk=[];
  const okLang=t=>/^(?:RUS|ENG)$/i.test(t);
  const specRx=/^(?:JPN|JAP|CHN|CHI|KOR|ZHS|ZHT|SPA|FRA|GER|ITA|POL|UKR|MULTI\d*|Японский|Китайский|Корейский|Eroge|Visual\s*Novel|VN|Doujin|Galge|Nukige|Otome|Bishoujo|Hentai|Uncensored|Decensored|Mosaic|Ren'?Py|RPG\s*Maker|KiriKiri|NScripter|DLsite|Fanza|DMM|RJ\d+)$/i;
  while(s.startsWith('[')){
    const e=s.indexOf(']');if(e<0)break;
    const raw=s.slice(1,e).trim();s=s.slice(e+1).trim();
    const parts=raw.split(/\s*[\/,+]\s*/).map(x=>x.trim()).filter(Boolean);
    if(parts.length&&parts.some(okLang)){
      const keep=parts.filter(okLang),drop=parts.filter(x=>!okLang(x));
      if(keep.length)front.push('['+keep.join(' / ')+']');
      if(drop.length)junk.push('['+drop.join(' / ')+']');
    }else junk.push('['+raw+']');
  }
  s=s.replace(/\[([^\]]+)\]/g,(m,inner)=>{
    const parts=inner.split(/\s*[\/,+]\s*/).map(x=>x.trim()).filter(Boolean);
    if(parts.length&&parts.some(okLang)){
      const keep=parts.filter(okLang),drop=parts.filter(x=>!okLang(x));
      if(drop.length)junk.push('['+drop.join(' / ')+']');
      return keep.length?('['+keep.join(' / ')+']'):'';
    }
    if(parts.length&&parts.every(x=>specRx.test(x))){junk.push('['+inner.trim()+']');return '';}
    return m;
  });
  s=s.replace(/\(([^)]+)\)/g,(m,inner)=>{
    const parts=inner.split(/\s*[\/,+]\s*/).map(x=>x.trim()).filter(Boolean);
    if(parts.length&&parts.every(x=>specRx.test(x))){junk.push('('+inner.trim()+')');return '';}
    return m;
  });
  s=s.replace(/\s{2,}/g,' ').trim();
  const head=front.length?(front.join(' ')+' '+s):s;
  return junk.length?(esc(head)+' '+esc(junk.join(' '))):esc(head);
}
"""

# BUILD: v2.3-parallel-info-image-prober | DATE: 2026-12-09 10:31
# ENCODING: UTF-8 (no BOM)
# CODE: (preview_3_v23_probes_up_to_60_info_images_in_6_parallel_workers_u8) — Collects up to 60 candidate .info images across 12 releases and probes them with 6 parallel workers until 13 live frames are found

def get_preview(stm, brg, q, hash_str='', forum='', title='', items=None):
    nk = stm._sd().norm_q(q or title)
    imgs, src, aid = [], '', ''
    if nk:
        with stm._LOCK:
            stm._c_get('_init')
            aid = str(((stm._MEM.get('pin:' + nk) or {}).get('id')) or ((stm._MEM.get('rv:' + nk) or {}).get('val') or {}).get('id') or '')
            if aid:
                for ak in (f"a:RU:{aid}", f"a:US:{aid}", f"a:KZ:{aid}"):
                    dt = ((stm._MEM.get(ak) or {}).get('val') or {}).get('data') or {}
                    if dt:
                        if dt.get('header_image'): imgs.append(dt['header_image'])
                        imgs.extend(s.get('path_thumbnail') for s in (dt.get('screenshots') or [])[:12] if s.get('path_thumbnail'))
                        src = 'Steam (кэш)'; break
    if not imgs and not aid:
        cands = items if isinstance(items, list) and items else [{'hash': hash_str, 'forum': forum, 'title': title or q}]
        cands = sorted(cands, key=lambda x: (0 if x.get('ready') else 1))
        for it in cands[:12]:
            inf = brg.find_arc_info(it.get('hash', ''), it.get('forum', ''), it.get('title', '') or q) or {}
            if inf.get('poster'): imgs.append(inf['poster'])
            imgs.extend(inf.get('shots') or [])
            if len(dict.fromkeys(imgs)) >= 60: break
        if imgs: src = 'Info раздачи'
    return {'ok': bool(imgs or aid), 'src': src, 'aid': aid, 'imgs': list(dict.fromkeys(imgs))[:60]}

JS = r"""
(function(){
  let tm=null,curK='',cache=new Map();
  const SEL='#tb3 tr.grp .gbox b, #tb3 tr.grp button[data-sq]';
  function box(){
    let el=document.getElementById('stm_prv_card');
    if(!el){
      el=document.createElement('div');el.id='stm_prv_card';
      el.style.cssText='position:fixed;z-index:2200;width:480px;background:#131820;border:1px solid #3b4b64;border-radius:8px;padding:8px;box-shadow:0 12px 32px rgba(0,0,0,.85);pointer-events:none;display:none;color:#e2e8f0;font-size:12px';
      document.body.appendChild(el);
    }
    return el;
  }
  function hide(){clearTimeout(tm);curK='';const el=document.getElementById('stm_prv_card');if(el)el.style.display='none';}
  function place(tr){
    const el=box(),rc=tr.getBoundingClientRect(),h=el.offsetHeight||390;
    const left=Math.min(window.innerWidth-496,Math.max(12,rc.left+260));
    const top=Math.max(8,Math.min(window.innerHeight-h-8,(rc.bottom+h+10<=window.innerHeight)?(rc.bottom+4):(rc.top-h-4)));
    el.style.left=left+'px';el.style.top=top+'px';
  }
  function status(tr,title,msg,col){
    const el=box();
    el.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><b style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#fff">'+esc(title)+'</b><span style="color:'+(col||'#90cdf4')+';font-size:11px;flex-shrink:0">'+esc(msg)+'</span></div>';
    el.style.display='block';place(tr);
  }
  function probeImg(url){
    return new Promise(res=>{
      const im=new Image();let done=false;
      const fin=ok=>{if(done)return;done=true;clearTimeout(to);res(ok&&(im.naturalWidth>=90&&im.naturalHeight>=50)?url:null);};
      const to=setTimeout(()=>{im.src='';fin(false);},1100);
      im.onload=()=>fin(true);im.onerror=()=>fin(false);im.src=url;
    });
  }
  function paint(el,tr,title,src,imgs){
    const bg=src.startsWith('Steam')?'#1b3654':'#3b2654',fg=src.startsWith('Steam')?'#90cdf4':'#d6bcfa';
    const topImg='<img src="'+esc(imgs[0])+'" style="width:100%;height:172px;object-fit:cover;border-radius:5px;border:1px solid #263142;display:block">';
    const sub=imgs.slice(1,13),cols=Math.min(4,sub.length);
    const grid=sub.length?('<div style="display:grid;grid-template-columns:repeat('+cols+',1fr);gap:5px;margin-top:5px">'+sub.map(u=>'<img src="'+esc(u)+'" style="width:100%;height:56px;object-fit:cover;border-radius:4px;border:1px solid #263142;display:block">').join('')+'</div>'):'';
    el.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px"><b style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#fff">'+esc(title)+'</b><span style="background:'+bg+';color:'+fg+';padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;flex-shrink:0">'+esc(src)+'</span></div>'+topImg+grid;
    el.style.display='block';place(tr);
  }
  function pickItems(g){
    const all=(g&&Array.isArray(g.items))?g.items:[];
    if(all.length<=1)return all;
    const base=all.filter(it=>typeof addonKind3==='function'?addonKind3(it)===0:true);
    return base.length?base:all;
  }
  async function showFor(tr){
    const gi=Number(tr.dataset.gi),g=(typeof GPS3!=='undefined'&&GPS3[gi])||null;if(!g)return;
    const rels=pickItems(g),it0=rels[0]||{};
    const q=cleanStm(g.title),k=q+'|'+(it0.hash||'')+'|'+rels.length;
    curK=k;
    if(cache.has(k)){
      const c=cache.get(k);
      if(c.imgs&&c.imgs.length)paint(box(),tr,g.title,c.src,c.imgs);
      else status(tr,g.title,'Нет живых картинок','#8f98a0');
      return;
    }
    status(tr,g.title,'Проверка превью...','#90cdf4');
    const sl=String.fromCharCode(47);
    const payload={
      q:q,
      items:rels.slice(0,12).map(it=>({hash:it.hash||'',forum:it.db_forum||'',title:it.db_title||it.full_title||g.title,ready:Boolean(it.info_ready)}))
    };
    try{
      const r=await fetch(['','api','preview'].join(sl),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
      const d=await r.json();
      if(curK!==k)return;
      if(d.imgs&&d.imgs.length&&d.src==='Steam (кэш)'){
        cache.set(k,d);paint(box(),tr,g.title,d.src,d.imgs);return;
      }
      if(d.aid){
        status(tr,g.title,'Загрузка из Steam (1 HP)...','#63b3ed');
        const ad=await (await fetch(['','api','steam_app'].join(sl)+'?cc=RU&id='+encodeURIComponent(d.aid))).json();
        if(curK!==k)return;
        const dt=(ad&&ad.data)||{},imgs=[dt.header_image,...(dt.screenshots||[]).slice(0,12).map(s=>s.path_thumbnail)].filter(Boolean);
        const res={ok:Boolean(imgs.length),src:ad.cached?'Steam (кэш)':'Steam',aid:d.aid,imgs:imgs};
        cache.set(k,res);
        if(imgs.length)paint(box(),tr,g.title,res.src,imgs);
        else status(tr,g.title,'В Steam нет скриншотов','#8f98a0');
        return;
      }
      const urls=d.imgs||[],live=[];let idx=0,checked=0;
      if(urls.length)status(tr,g.title,'Проверка Info (0/'+urls.length+')...','#d6bcfa');
      await Promise.all(Array.from({length:Math.min(6,urls.length)},async()=>{
        while(idx<urls.length&&live.length<13&&curK===k){
          const u=urls[idx++];
          const ok=await probeImg(u);
          checked++;
          if(curK!==k)return;
          if(ok&&live.length<13&&!live.includes(ok)){
            live.push(ok);
            paint(box(),tr,g.title,'Info раздачи',live);
          }else if(!live.length){
            status(tr,g.title,'Проверка Info ('+checked+'/'+urls.length+')...','#d6bcfa');
          }
        }
      }));
      cache.set(k,{ok:Boolean(live.length),src:'Info раздачи',imgs:live});
      if(curK===k&&!live.length)status(tr,g.title,'Нет живых картинок в Info ('+urls.length+' пров.)','#8f98a0');
    }catch(e){if(curK===k)status(tr,g.title,'Ошибка загрузки превью','#feb2b2');}
  }
  document.addEventListener('mouseover',e=>{
    const el=e.target.closest(SEL);
    if(!el)return;
    const tr=el.closest('tr.grp');if(!tr)return;
    clearTimeout(tm);tm=setTimeout(()=>showFor(tr),350);
  });
  document.addEventListener('mouseout',e=>{
    const el=e.target.closest(SEL);
    if(el&&(!e.relatedTarget||!el.contains(e.relatedTarget)))hide();
  });
  window.addEventListener('scroll',hide,true);
})();
"""

# BUILD: v1.0-standalone-hover-preview | DATE: 2026-12-08 22:22
# ENCODING: UTF-8 (no BOM)
# CODE: (preview_3_v10_serves_and_renders_hover_screenshots_u8) — Standalone module providing get_preview() from Steam cache / .info and hover card JS with 1.5s dead-image timeout

def get_preview(stm, brg, q, hash_str='', forum='', title=''):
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
                        imgs.extend(s.get('path_thumbnail') for s in (dt.get('screenshots') or [])[:6] if s.get('path_thumbnail'))
                        src = 'Steam (кэш)'; break
                if not imgs:
                    imgs.append(f"https://steamstatic.com{aid}/header.jpg")
                    src = 'Steam + Info'
    if len(imgs) < 4:
        inf = brg.find_arc_info(hash_str, forum, title or q) or {}
        if inf.get('poster'): imgs.append(inf['poster'])
        imgs.extend(inf.get('shots') or [])
        if not src and imgs: src = 'Info раздачи'
    return {'ok': bool(imgs), 'src': src, 'aid': aid, 'imgs': list(dict.fromkeys(imgs))[:14]}

JS = r"""
(function(){
  let tm=null,curK='',cache=new Map();
  function box(){
    let el=document.getElementById('stm_prv_card');
    if(!el){
      el=document.createElement('div');el.id='stm_prv_card';
      el.style.cssText='position:fixed;z-index:2200;width:376px;background:#131820;border:1px solid #3b4b64;border-radius:8px;padding:8px;box-shadow:0 12px 32px rgba(0,0,0,.85);pointer-events:none;display:none;color:#e2e8f0;font-size:12px';
      document.body.appendChild(el);
    }
    return el;
  }
  function hide(){clearTimeout(tm);curK='';const el=document.getElementById('stm_prv_card');if(el)el.style.display='none';}
  function place(tr){
    const el=box(),rc=tr.getBoundingClientRect(),h=el.offsetHeight||250;
    const left=Math.min(window.innerWidth-390,Math.max(12,rc.left+260));
    const top=(rc.bottom+h+10<=window.innerHeight)?(rc.bottom+4):Math.max(8,rc.top-h-4);
    el.style.left=left+'px';el.style.top=top+'px';
  }
  function probeImg(url){
    return new Promise(res=>{
      const im=new Image();let done=false;
      const fin=ok=>{if(done)return;done=true;clearTimeout(to);res(ok&&(im.naturalWidth>=90&&im.naturalHeight>=50)?url:null);};
      const to=setTimeout(()=>{im.src='';fin(false);},1500);
      im.onload=()=>fin(true);im.onerror=()=>fin(false);im.src=url;
    });
  }
  async function fill(k,tr,title,d){
    if(curK!==k)return;
    const el=box(),live=[];
    for(const u of (d.imgs||[])){
      if(curK!==k||live.length>=4)break;
      const ok=await probeImg(u);
      if(ok&&!live.includes(ok)){
        live.push(ok);
        if(curK===k)paint(el,tr,title,d.src||'Превью',live);
      }
    }
    if(curK===k&&live.length<2&&d.aid&&(typeof STM_USED==='undefined'||STM_USED<150)){
      const sl=String.fromCharCode(47);
      try{
        const r=await fetch(['','api','steam_app'].join(sl)+'?cc=RU&id='+encodeURIComponent(d.aid));
        const ad=await r.json(),dt=(ad&&ad.data)||{};
        const ex=[dt.header_image,...(dt.screenshots||[]).slice(0,5).map(s=>s.path_thumbnail)].filter(Boolean);
        for(const u of ex){
          if(curK!==k||live.length>=4)break;
          if(!live.includes(u)){live.push(u);paint(el,tr,title,ad.cached?'Steam (кэш)':'Steam',live);}
        }
        if(live.length)cache.set(k,{ok:true,src:'Steam (кэш)',aid:d.aid,imgs:live});
      }catch(e){void 0;}
    }
  }
  function paint(el,tr,title,src,imgs){
    const bg=src.startsWith('Steam')?'#1b3654':'#3b2654',fg=src.startsWith('Steam')?'#90cdf4':'#d6bcfa';
    const topImg='<img src="'+esc(imgs[0])+'" style="width:100%;height:166px;object-fit:cover;border-radius:5px;border:1px solid #263142;display:block">';
    const sub=imgs.slice(1,4);
    const grid=sub.length?('<div style="display:grid;grid-template-columns:repeat('+sub.length+',1fr);gap:5px;margin-top:5px">'+sub.map(u=>'<img src="'+esc(u)+'" style="width:100%;height:64px;object-fit:cover;border-radius:4px;border:1px solid #263142;display:block">').join('')+'</div>'):'';
    el.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px"><b style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:#fff">'+esc(title)+'</b><span style="background:'+bg+';color:'+fg+';padding:1px 6px;border-radius:4px;font-size:10px;font-weight:700;flex-shrink:0">'+esc(src)+'</span></div>'+topImg+grid;
    el.style.display='block';place(tr);
  }
  async function showFor(tr){
    const gi=Number(tr.dataset.gi),g=(typeof GPS3!=='undefined'&&GPS3[gi])||null;if(!g)return;
    const it0=(g.items&&g.items[0])||{},q=cleanStm(g.title),k=q+'|'+(it0.hash||'');
    curK=k;
    if(cache.has(k)){const c=cache.get(k);if(c.imgs&&c.imgs.length)paint(box(),tr,g.title,c.src,c.imgs);return;}
    const sl=String.fromCharCode(47);
    const u=['','api','preview'].join(sl)+'?q='+encodeURIComponent(q)+'&hash='+encodeURIComponent(it0.hash||'')+'&forum='+encodeURIComponent(it0.db_forum||'')+'&title='+encodeURIComponent(it0.db_title||g.title);
    try{
      const d=await (await fetch(u)).json();
      cache.set(k,d);
      if(curK===k)fill(k,tr,g.title,d);
    }catch(e){void 0;}
  }
  document.addEventListener('mouseover',e=>{
    const b=e.target.closest('#tb3 tr.grp .gbox b');
    if(!b)return;
    const tr=b.closest('tr.grp');if(!tr)return;
    clearTimeout(tm);
    tm=setTimeout(()=>showFor(tr),350);
  });
  document.addEventListener('mouseout',e=>{
    const b=e.target.closest('#tb3 tr.grp .gbox b');
    if(b&&(!e.relatedTarget||!b.contains(e.relatedTarget)))hide();
  });
  window.addEventListener('scroll',hide,true);
})();
"""

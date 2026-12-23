(() => {
  const $ = s => document.querySelector(s);
  const csrf = $('meta[name=csrf]').content;
  const chat = $('#chat'), msgs = $('#msgs'), input = $('#chatInput');
  const inr = n => '₹' + Math.round(n).toLocaleString('en-IN');
  const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const post = (url, body) => fetch(url, {method:'POST', headers:{'X-CSRFToken':csrf,'Content-Type':'application/json'}, body: JSON.stringify(body||{})});

  function toast(t){ const el=$('#toast'); el.textContent=t; el.hidden=false; clearTimeout(toast.t); toast.t=setTimeout(()=>el.hidden=true,2400); }
  function bubble(t, who){ const d=document.createElement('div'); d.className='m '+who; d.textContent=t; msgs.append(d); msgs.scrollTop=msgs.scrollHeight; return d; }
  function cards(list){
    const w=document.createElement('div'); w.className='pcards';
    w.innerHTML=list.map((p,i)=>`<div class="pc" style="--h:${p.hue};animation-delay:${i*90}ms">
      <a class="mini" href="${p.url}"><svg class="pimg" viewBox="0 0 200 160"><use href="#a-${p.art}"/></svg></a>
      <div class="grow"><a href="${p.url}"><b>${esc(p.title)}</b></a><small>${esc(p.reason)}</small><span class="pr">${inr(p.price)}</span></div>
      <button class="btn" data-add="${p.id}">Add</button></div>`).join('');
    msgs.append(w); msgs.scrollTop=msgs.scrollHeight;
  }
  function open(){ chat.hidden=false; $('#chatFab').style.display='none'; if(!msgs.children.length) bubble("Hi! 👋 I'm ShopSense. Tell me what you're looking for — a category, a budget, or what you'll use it for.",'bot'); setTimeout(()=>input.focus(),50); }
  function close(){ chat.hidden=true; $('#chatFab').style.display=''; }

  async function ask(text){
    text=text.trim(); if(!text) return; open(); bubble(text,'me'); $('#chips').style.display='none';
    const t=bubble('','bot'); t.className='m bot typing'; t.innerHTML='<i></i><i></i><i></i>';
    try {
      const r=await post(window.URLS.chat,{message:text}); const d=await r.json();
      await new Promise(r=>setTimeout(r,450)); t.remove(); bubble(d.reply,'bot'); if(d.products&&d.products.length) cards(d.products);
    } catch(e){ t.remove(); bubble('Sorry, something went wrong. Please try again.','bot'); }
  }

  async function addToCart(id, btn){
    const old=btn.textContent; btn.disabled=true;
    const r=await post(`/cart/add/${id}/`);
    if(r.status===401){ const d=await r.json(); toast('Please log in to add items to your cart'); setTimeout(()=>location.href=d.login,900); return; }
    const d=await r.json();
    if(r.ok){ const b=$('#cartBadge'); if(b){b.textContent=d.count;b.hidden=false;} toast('✓ Added: '+d.title); btn.textContent='Added ✓'; setTimeout(()=>{btn.textContent=old;btn.disabled=false},1200); }
    else { toast(d.error||'Could not add'); btn.disabled=false; }
  }

  document.addEventListener('click', e=>{
    const a=e.target.closest('[data-add]'); if(a){ e.preventDefault(); addToCart(a.dataset.add,a); }
    const q=e.target.closest('[data-ask]'); if(q) ask(q.dataset.ask);
    if(e.target.closest('#chips button')) ask(e.target.textContent);
  });
  $('#chatFab').onclick=open; $('#chatClose').onclick=close;
  $('#chatForm').onsubmit=e=>{ e.preventDefault(); const v=input.value; input.value=''; ask(v); };
  const hf=$('#heroForm'); if(hf){
    hf.onsubmit=e=>{ e.preventDefault(); const i=$('#heroInput'); ask(i.value||i.placeholder); i.value=''; };
    const ex=['a laptop under 50,000 for coding and travel','best running shoes under 3000','smartphone under 15000 with good rating','noise cancelling headphones under 5000','a smartwatch for fitness'];
    let k=0; setInterval(()=>{ const i=$('#heroInput'); if(!i.value) i.placeholder=ex[++k%ex.length]; },2800);
  }
})();

/* ===== v2 interactions ===== */
(() => {
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  // theme toggle
  const t=$('#theme'), paint=()=>t&&(t.textContent=document.documentElement.dataset.theme==='dark'?'☀️':'🌙'); paint();
  t&&(t.onclick=()=>{const d=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=d;try{localStorage.setItem('theme',d)}catch(e){}paint();});
  // scroll reveal
  const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
  $$('.rv').forEach((el,i)=>{el.style.transitionDelay=(i%4)*70+'ms';io.observe(el)});
  // count-up
  $$('[data-count]').forEach(el=>{const n=+el.dataset.count;let v=0;const s=Math.max(1,Math.ceil(n/30));const iv=setInterval(()=>{v=Math.min(n,v+s);el.textContent=v+'+';if(v>=n)clearInterval(iv)},30)});
  // wishlist (kept in memory + localStorage)
  let w=[];try{w=JSON.parse(localStorage.getItem('wish')||'[]')}catch(e){}
  $$('[data-heart]').forEach(b=>{if(w.includes(b.dataset.heart)){b.classList.add('on');b.textContent='♥'}});
  document.addEventListener('click',e=>{const h=e.target.closest('[data-heart]');if(!h)return;const id=h.dataset.heart,on=h.classList.toggle('on');h.textContent=on?'♥':'♡';w=on?[...new Set([...w,id])]:w.filter(x=>x!==id);try{localStorage.setItem('wish',JSON.stringify(w))}catch(e){}});
  // sidebar filters (price + rating), instant
  const pr=$('#pr'),pv=$('#pv');let minR=0;
  const apply=()=>{let n=0;$$('#pgrid .card').forEach(c=>{const ok=+c.dataset.price<=+pr.value&&+c.dataset.rating>=minR;c.hidden=!ok;if(ok)n++});$('#shown').textContent=n;pv.textContent='₹'+(+pr.value).toLocaleString('en-IN')};
  if(pr){pr.oninput=apply;$$('.rbtns button').forEach(b=>b.onclick=()=>{$$('.rbtns button').forEach(x=>x.classList.remove('on'));b.classList.add('on');minR=+b.dataset.r;apply()})}
})();

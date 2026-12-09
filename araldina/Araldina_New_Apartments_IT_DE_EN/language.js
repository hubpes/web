(()=>{
  const supported=['it','de','en'];
  const key='araldina-classic-language';
  const query=new URLSearchParams(location.search).get('lang');
  let stored;try{stored=localStorage.getItem(key)}catch(e){}
  const browser=(navigator.language||'').slice(0,2).toLowerCase();
  const initial=[query,stored,browser,'it'].find(l=>supported.includes(l));
  function apply(lang){
    if(!supported.includes(lang))return;
    document.documentElement.lang=lang;
    document.querySelectorAll('[data-it][data-de][data-en]').forEach(el=>{el.textContent=el.getAttribute('data-'+lang)});
    for(const attr of ['alt','aria-label'])document.querySelectorAll('[data-'+attr+'-'+lang+']').forEach(el=>el.setAttribute(attr,el.getAttribute('data-'+attr+'-'+lang)));
    document.querySelectorAll('.language-switch button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.lang===lang)));
    try{localStorage.setItem(key,lang)}catch(e){}
    // Carry language explicitly in links, including when localStorage is unavailable.
    document.querySelectorAll('a[href]').forEach(a=>{
      const href=a.getAttribute('href');
      if(!/^(?:index|classic-\d+)\.html(?:[?#]|$)/.test(href))return;
      const parts=href.split('#');const base=parts[0].split('?')[0];
      a.setAttribute('href',base+'?lang='+lang+(parts.length>1?'#'+parts[1]:''));
    });
    try{const u=new URL(location.href);u.searchParams.set('lang',lang);history.replaceState(null,'',u.href)}catch(e){}
    // Keep an open lightbox's alternative text consistent with the chosen language.
    const dialog=document.querySelector('dialog[open]');
    if(dialog){const img=dialog.querySelector('img');const original=[...document.querySelectorAll('.gallery img')].find(x=>x.src===img.src);if(original)img.alt=original.alt;}
  }
  document.querySelectorAll('.language-switch button').forEach(b=>b.addEventListener('click',()=>apply(b.dataset.lang)));
  apply(initial);
})();

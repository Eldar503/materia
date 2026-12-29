(()=>{
 'use strict';
 const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
 const M=window.MATERIA,Q=window.Quote;
 const base=M.base;
 const here=document.body.dataset.key;
 const header=$('.header'),burger=$('#burger');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 const safeImage=src=>src.startsWith('https://')?src:base+src;
 const group=id=>M.categories.find(c=>c.id===id);
 const isHome=document.body.classList.contains('home');
 function skin(){header.classList.toggle('solid',!isHome||window.scrollY>46||header.classList.contains('menu-open'))}
 function menu(open){
   header.classList.toggle('menu-open',open);
   burger.setAttribute('aria-expanded',String(open));
   burger.setAttribute('aria-label',open?"Мәзірді жабу":"Мәзірді ашу");
   skin();
 }
 skin();
 window.addEventListener('scroll',skin,{passive:true});
 window.addEventListener('pageshow',e=>{skin();if(e.persisted&&Q.sync)Q.sync()});
 burger.onclick=e=>{
   const open=!header.classList.contains('menu-open');
   menu(open);
   if(open&&!e.detail)$('#navigation a').focus();
 };
 document.addEventListener('focusin',e=>{if(!header.contains(e.target)&&header.classList.contains('menu-open'))menu(false)});
 document.addEventListener('click',e=>{if(header.classList.contains('menu-open')&&!burger.contains(e.target))menu(false)});
 window.addEventListener('resize',()=>{if(innerWidth>1070&&header.classList.contains('menu-open'))menu(false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('menu-open')){menu(false);burger.focus()}});
 all('[data-quote]').forEach(el=>el.onclick=()=>Q.open());
 all('[data-project]').forEach(el=>el.onclick=()=>Q.project());
 all('[data-interest]').forEach(el=>el.onclick=()=>{Q.add(el.dataset.interest);Q.open()});
 all('[data-filter],[data-audience]').forEach(el=>el.onclick=()=>Q.type(Number(el.dataset.filter||el.dataset.audience)));
 all('[data-d]').forEach(el=>{
   const value=M[el.dataset.d];
   if(typeof value==='string')el.textContent=value;
   if(el.closest('[data-optional]'))el.closest('[data-optional]').hidden=!value;
 });
 all('[data-cat-title]').forEach(el=>{
   const c=group(el.dataset.catTitle);
   if(c)el.textContent=c.title;
   else (el.closest('.card')||el).hidden=true;
 });
 all('[data-cat-img]').forEach(el=>{
   const c=group(el.dataset.catImg);
   if(c)el.src=safeImage(c.image);
 });
 if(M.caseImage&&$('[data-case-image]')){
   const img=$('[data-case-image]');
   img.src=safeImage(M.caseImage);img.alt=M.caseTitle;img.nextElementSibling.hidden=true;
 }
 if(here&&group(here)){
   const c=group(here);
   $('[data-description]').textContent=c.description;
   $('[data-tips]').textContent=c.tips;
   const list=$('.options');
   list.textContent='';
   for(const [index,x] of c.items.entries()){
     const row=document.createElement('div');
     row.className='option-row';
     const path=M.local+'item.html?section='+c.id+'&item='+index;
     const itemLink=link(row,path,x);itemLink.className='item-name';
     const button=document.createElement('button'),label=document.createElement('span');
     label.textContent="Өтінімге қосу";
     button.append(label,document.createElement('i'));
     button.dataset.item=x;
     button.onclick=()=>Q.toggle(x);
     row.append(button);list.append(row);
   }
 }
 function selected(c){return Q.has(c.title)||c.items.some(x=>Q.has(x))}
 function sync(){
   const type=Q.type();
   all('[data-filter]').forEach(el=>el.setAttribute('aria-pressed',String(Number(el.dataset.filter)===type)));
   all('[data-number]').forEach(el=>{el.textContent=Q.count();el.hidden=el.parentElement.classList.contains('project')&&!Q.count()});
   $('.project').setAttribute('aria-label',"Менің жобам, таңдалғаны "+Q.count());
   all('[data-book]').forEach(el=>{
     const c=group(el.dataset.book);if(!c)return;
     const active=selected(c);
     el.setAttribute('aria-pressed',String(active));
     if(el.classList.contains('full-category')){
       el.nextElementSibling.hidden=active;
       el.firstChild.textContent=active?"Жобамды ашу ":"Бүкіл бөлімді қосу ";
     }else{
       el.setAttribute('aria-label',(active?"Жобада — ":"Жобаға қосу — ")+c.title);
       el.title=active?"Жобамды ашу":"Жобама қосу";
     }
   });
   const excluded=type===1?["Лобби аймақтары","Қонақүй нөмірлері","Мейрамханаға арналған отырғыштар"]:type===3?["Гардероб бөлмелері","Ас үстелі мен орындықтар жиынтығы"]:[];
   all('[data-item]').forEach(el=>{
     el.setAttribute('aria-pressed',String(Q.has(el.dataset.item)));
     const active=Q.has(el.dataset.item);
     const title=active?"Өтінімнен алып тастау":"Өтінімге қосу";
     el.setAttribute('aria-label',title+' — '+el.dataset.item);
     el.title=title;
     el.closest('.option-row').hidden=excluded.includes(el.dataset.item)&&!active;
   });
   const gallery=$('.gallery');
   if(gallery){
     const guide=$('#selection-guide');
     const copy=[
       "Бөлімді бетбелгімен сақтаңыз немесе жеке бұйымдарды таңдау үшін ашыңыз.",
       "Үй үшін алдымен қонақ бөлме мен жатын бөлме жиһазын көрсетеміз. Таңдауыңызды өтінімде ескереміз.",
       "Дизайн жобасы үшін алдымен әрлеу материалдары мен шамдарды көрсетеміз. Таңдауыңызды өтінімде ескереміз.",
       "Коммерциялық нысан үшін алдымен үстелдерді, орындықтарды және шамдарды көрсетеміз. Таңдауыңызды өтінімде ескереміз."
     ][type];
     if(guide.textContent!==copy)guide.textContent=copy;
     const ids=['sofas','tables','beds','lights','finishes','bath'];
     const priority=[ids, ['sofas','beds','tables','lights','bath','finishes'],['finishes','lights','bath','sofas','tables','beds'],['tables','lights','sofas','finishes','beds','bath']][type]||ids;
     const order=priority.map(id=>document.getElementById(id)).filter(Boolean);
     order.forEach((el,i)=>{if(gallery.children[i]!==el)gallery.insertBefore(el,gallery.children[i])});
   }
 }
 all('[data-book]').forEach(el=>el.onclick=()=>{
   const c=group(el.dataset.book);if(!c)return;
   if(selected(c)){Q.project();return}
   Q.add(c.title);
   if(el.classList.contains('full-category'))Q.project();
 });
 document.addEventListener('projectchange',sync);
 sync();

 if(isHome){
   const scenes=all('.slide'),hero=$('.hero'),play=$('#play');
   const target=$('.object-link'),stage=$('.scenes');
   function updateTarget(i){
     const key=['sofas','tables','beds','bath'][i], cat=group(key);
     target.hidden=!cat;
     if(!cat)return;
     target.href=M.local+'catalog/'+key+'.html';
     target.setAttribute('aria-label',"Бөлімді ашу «"+cat.title+'»');
     $('#scene-product').textContent=cat.title;
   }
   updateTarget(0);
   let current=0,timer,paused=reduce.matches,visible=true,hover=false;
   function schedule(){
     clearTimeout(timer);
     if(!paused&&!hover&&visible&&!document.hidden&&!$('dialog[open]'))timer=setTimeout(()=>show(current+1),11200);
   }
   function show(n){
     const next=(n+scenes.length)%scenes.length;
     if(!scenes[next].naturalWidth){
       const requested=scenes[next];
       if(!requested.complete){
         requested.fetchPriority='high';
         requested.onload=()=>{requested.onload=null;show(next)};
       }
       schedule();return
     }
     scenes.forEach(img=>img.onload=null);
     current=next;
     stage.dataset.slide=String(current);
     updateTarget(current);
     scenes.forEach((img,i)=>{img.classList.toggle('current',i===current);img.setAttribute('aria-hidden',String(i!==current))});
     $('#num').textContent='0'+(current+1);
     $('#room').textContent=["Қонақ бөлме","Асхана","Жатын бөлме","Жуынатын бөлме"][current];
     $('.meter i').style.transform='translateX('+(current*100)+'%)';
     schedule();
   }
   function pause(on){
     paused=on;hero.classList.toggle('paused',on);
     play.setAttribute('aria-label',on?"Слайдтарды қосу":"Слайдтарды тоқтату");
     schedule();
   }
   pause(paused);
   function hold(on){hover=on;schedule()}
   target.addEventListener('mouseenter',()=>hold(true));
   target.addEventListener('mouseleave',()=>hold(false));
   target.addEventListener('focus',()=>hold(true));
   target.addEventListener('blur',()=>hold(false));
   if(reduce.addEventListener)reduce.addEventListener('change',e=>{if(e.matches)pause(true)});
   let touch=null;
   stage.addEventListener('touchstart',e=>{touch=e.touches.length===1?e.touches[0]:null},{passive:true});
   stage.addEventListener('touchend',e=>{
     if(!touch)return;
     const dx=e.changedTouches[0].clientX-touch.clientX,dy=e.changedTouches[0].clientY-touch.clientY;
     if(Math.abs(dx)>48 && Math.abs(dx)>Math.abs(dy)*1.8)show(current+(dx<0?1:-1));
     touch=null;
   },{passive:true});
   $('#prev').onclick=()=>show(current-1);
   $('#next').onclick=()=>show(current+1);
   play.onclick=()=>pause(!paused);
   document.addEventListener('visibilitychange',schedule);
   document.addEventListener('quoteopen',schedule);
   $('.mq-dialog').addEventListener('close',schedule);
   if(window.IntersectionObserver){
     const observer=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;schedule()});
     observer.observe(hero);

   }
 }
 function tick(){
   const now=new Date(Date.now()+8*3600000);
   $('#time').textContent=now.toISOString().slice(11,16);
   setTimeout(tick,60100-Date.now()%60000);
 }
 tick();
 function link(node,href,text){
   const a=document.createElement('a');a.href=href;a.textContent=text;node.append(a);return a;
 }
 if(Object.values(M.contacts).some(Boolean))$('[data-reach]').textContent="Байланыс";
 const channels=[['instagram','Instagram'],['telegram','Telegram'],['bot',"Telegram-бот"],['whatsapp','WhatsApp']].filter(([key])=>/^https:\/\//.test(M.contacts[key]));
 all('[data-contacts]').forEach(el=>{
   const c=M.contacts;
   if(c.address){const addr=document.createElement('p');addr.textContent=c.address;el.append(addr)}
   if(c.email)link(el,'mailto:'+c.email,c.email);
   if(c.phone)link(el,'tel:'+c.phone.replace(/[^+\d]/g,''),c.phone);
   channels.forEach(([key,title])=>link(el,c[key],title));
   if(c.legal){const legal=document.createElement('p');legal.textContent=c.legal;el.append(legal)}
 });
 if(isHome){
   if(M.reviews.length){
     $('#reviews').hidden=false;
     M.reviews.forEach(r=>{
       const div=document.createElement('div'),p=document.createElement('p'),name=document.createElement('strong');
       p.textContent=r.quote;name.textContent=r.author;div.append(p,name);$('.reviews').append(div);
     });
   }
   if(M.posts.length||channels.length){
     $('#social').hidden=false;
     M.posts.slice(0,6).forEach(p=>{
       const a=link($('.posts'),p.url,p.title),img=new Image();
       img.src=safeImage(p.image);img.alt=p.title;img.loading='lazy';a.prepend(img);
     });
     channels.forEach(([k,t])=>link($('.socials'),M.contacts[k],t));
   }
 }
 if(M.endpoint&&$('[data-transfer]'))$('[data-transfer]').textContent="Келісім беріп, форманы жіберген соң компания сұрауыңызды өңдеп, сізбен байланысу үшін өтінім деректерін, тіркелген файлды және бет мекенжайын алады. Қызметкерлер өтінімдерге қорғалған жеке кабинет арқылы қол жеткізеді.";
 const languages=$('.languages');
 function languageUrls(){
   for(const anchor of all('.languages a')){
     const url=new URL(anchor.href,document.baseURI);
     url.search=location.search;
     url.hash=location.hash;
     anchor.href=url.href;
   }
 }
 languageUrls();
 window.addEventListener('hashchange',languageUrls);
 languages.addEventListener('toggle',()=>{if(languages.open)menu(false)});
 const hideLanguages=e=>{if(!languages.contains(e.target))languages.open=false};
 document.addEventListener('click',hideLanguages);
 document.addEventListener('focusin',hideLanguages);
 document.addEventListener('keydown',e=>{
   if(e.key==='Escape'&&languages.open){languages.open=false;languages.querySelector('summary').focus()}
 });
 if($('[data-receipt]')){
   try{
     const receipt=sessionStorage.getItem('materiaReceipt');
     if(/^[1-9]\d{0,18}$/.test(receipt)){
       $('[data-reference]').textContent='№'+receipt;
       $('[data-receipt]').hidden=false;
       $('[data-pending]').hidden=true;
     }
   }catch{}
 }
 const params=new URLSearchParams(location.search);
 function put(sel,value){
   if(typeof value==='string'&&value)$(sel).textContent=value;
 }
 function detail(title,image){
   $('[data-unknown]').hidden=true;
   $('.product').hidden=false;
   $('h1').textContent=title;
   document.title=title+' — MATERIA';
   $('.item-photo img').src=safeImage(image);
   $('.item-photo img').alt=title;
 }
 if($('[data-specification]')){
   const c=group(params.get('section')),idx=params.get('item');
   if(c&&/^(0|[1-9]\d{0,3})$/.test(idx)&&c.items[idx]){
     const title=c.items[idx],spec=(M.specs||{})[c.id+'-'+idx]||{};
     detail(title,spec.image||c.image);
     // Bundled scenes are illustrations. Only staff photos replace this caption.
     if(spec.image&&!spec.image.startsWith('assets/'))$('.item-photo p').hidden=true;
     const focus={'verde.webp':'95%','dinner.webp':'86%','bathing.webp':'80%'};
     if(spec.image&&spec.image.startsWith('assets/')){
       const position=focus[spec.image.slice(7)];
       if(position)$('.item-photo img').style.objectPosition=position+' 50%';
     }
     $('[data-up]').href=M.local+'catalog/'+c.id+'.html';
     put('[data-up] span',c.title);
     put('[data-group]',c.title);
     put('[data-copy]',spec.description||c.tips);
     put('[data-material]',spec.material||M.materials[c.id][0]);
     put('[data-size]',spec.size||M.materials[c.id][1]);
     put('[data-minimum]',spec.minimum);
     put('[data-period]',spec.period);
     const pick=$('[data-pick]');
     function reflect(){
       const chosen=Q.has(title);
       pick.setAttribute('aria-pressed',String(chosen));
       put('[data-pick] span',chosen?"Өтінімнен алып тастау":"Өтінімге қосу");
     }
     pick.onclick=()=>Q.toggle(title);
     reflect();
     document.addEventListener('projectchange',reflect);
     const request=$('.description [data-quote]');
     request.onclick=()=>{if(!Q.has(title))Q.add(title);Q.open()};
   }
 }
 if($('[data-work]')){
   const work=M.projects.find(p=>p.id===params.get('id'));
   if(work){
     detail(work.title,work.image);
     put('[data-city-name]',work.city);
     put('[data-task]',work.task);
     for(const key of ['volume','duration','result']){
       if(!work[key])$('[data-'+key+']').parentElement.hidden=true;
       else put('[data-'+key+']',work[key]);
     }
   }
 }
 if(isHome&&M.projects&&M.projects.length){
   const parent=$('.more-cases');parent.hidden=false;
   for(const project of M.projects){
     const a=link(parent,M.local+'project.html?id='+encodeURIComponent(project.id),project.title);
     const img=new Image();img.src=safeImage(project.image);img.alt='';img.loading='lazy';a.prepend(img);
     const label=document.createElement('small');label.textContent=project.city;a.append(label);
   }
 }
 const ga=/^G-[A-Z0-9]+$/.test(M.analyticsId)?M.analyticsId:null;
 const ymId=/^[1-9]\d{1,10}$/.test(M.metrikaId)?Number(M.metrikaId):null;
 if(ga||ymId){
   const control=document.createElement('button');
   let allowed=false;
   try{allowed=localStorage.getItem('materiaAnalytics')==='yes'}catch{}
   const script=src=>{const tag=document.createElement('script');tag.src=src;tag.async=true;document.head.append(tag)};
   if(allowed){
     const page=location.origin+location.pathname;
     if(ga){
       window.dataLayer=window.dataLayer||[];
       window.gtag=function(){window.dataLayer.push(arguments)};
       window.gtag('js',new Date());
       window.gtag('config',ga,{page_location:page,allow_google_signals:false,allow_ad_personalization_signals:false});
       script('https://www.googletagmanager.com/gtag/js?id='+ga);
     }
     if(ymId){
       window.ym=window.ym||function(){(window.ym.a=window.ym.a||[]).push(arguments)};
       window.ym.l=Date.now();
       window.ym(ymId,'init',{clickmap:false,webvisor:false,trackLinks:false,accurateTrackBounce:true,url:page});
       script('https://mc.yandex.ru/metrika/tag.js');
     }
     function event(name){
       if(ga)window.gtag('event',name,{language:M.language});
       if(ymId)window.ym(ymId,'reachGoal',name);
     }
     for(const [key,name] of Object.entries({selectionadded:'add_to_project',quoteopen:'begin_quote',quotesent:'generate_lead'})){
       document.addEventListener(key,()=>event(name));
     }
     document.addEventListener('click',e=>{
       const anchor=e.target.closest('a');if(!anchor)return;
       if(anchor.protocol==='tel:')event('click_call');
       else if(/^(t\.me|telegram\.me)$/i.test(anchor.hostname))event('click_telegram');
       else if(/^(www\.)?instagram\.com$/i.test(anchor.hostname))event('click_instagram');
     });
   }
   if($('[data-privacy-analytics]'))$('[data-privacy-analytics]').hidden=false;
   control.textContent=allowed?"Аналитиканы өшіру":"Аналитикаға рұқсат беру";
   control.onclick=()=>{
     try{localStorage.setItem('materiaAnalytics',allowed?'no':'yes');location.reload()}catch{}
   };
   $('.footcols>div:last-child').append(control);
 }
})();

;(() => {
  const section = document.querySelector('#about.company');
  if (!section) return;
  const controls = section.querySelectorAll('[data-city]');
  const details = section.querySelectorAll('[data-place]');
  const pins = section.querySelectorAll('[data-cities]');
  controls.forEach(button => button.addEventListener('click', () => {
    const city = button.dataset.city;
    controls.forEach(control => control.setAttribute('aria-pressed', String(control.dataset.city === city)));
    details.forEach(detail => { detail.hidden = detail.dataset.place !== city; });
    pins.forEach(pin => pin.classList.toggle('is-selected', pin.dataset.cities.split(' ').includes(city)));
  }));
})();

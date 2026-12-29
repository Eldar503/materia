(() => {
  'use strict';
  const {categories, base = '', local = base, endpoint} = window.MATERIA;
  const language=(document.documentElement.lang||'ru').toLowerCase().split('-')[0];
  const languages=['ru','kk','en'];
  const locale=languages.includes(language)?language:'ru';
  const words={
    headings:[
      ['Мой проект','Расскажите об объекте','Что нужно подобрать?','Как с вами связаться?','Спасибо за заявку'],
      ['Менің жобам','Нысан туралы айтып беріңіз','Не таңдау керек?','Сізбен қалай хабарласамыз?','Өтініміңізге рақмет'],
      ['My project','Tell us about your project','What do you need?','How can we reach you?','Thank you for your request']
    ],
    types:[
      ['Квартира или дом','Дизайн-проект','Коммерческий объект'],
      ['Пәтер немесе үй','Дизайн жобасы','Коммерциялық нысан'],
      ['Apartment or house','Design project','Commercial space']
    ],
    budgets:[
      ['Пока не знаю','До $10 000','$10 000 – 50 000','$50 000 – 150 000','Свыше $150 000'],
      ['Әлі білмеймін','$10 000 дейін','$10 000 – 50 000','$50 000 – 150 000','$150 000 астам'],
      ['Not sure yet','Up to $10,000','$10,000 – 50,000','$50,000 – 150,000','Over $150,000']
    ],
    tour:['Тур в Китай','Қытайға сапар','China tour'],
    online:['Онлайн-подбор','Онлайн іріктеу','Online sourcing'],
    cinema:['Кресла для кинотеатра','Кинотеатрға арналған креслолар','Cinema seating'],
    close:['Закрыть','Жабу','Close'],
    toCatalog:['Перейти в каталог','Каталогқа өту','Browse catalogue'],
    project:['Тип проекта','Жоба түрі','Project type'],
    deadline:['Желаемый срок','Қалаған мерзім','Target date'],
    dateHint:['Например, к сентябрю','Мысалы, қыркүйекке дейін','For example, by September'],
    comment:['Комментарий','Пікір','Notes'],
    commentHint:['Стиль, размеры, пожелания','Стиль, өлшемдер, тілектер','Style, dimensions, preferences'],
    offlineIntro:[
      'В конце скачайте или скопируйте заявку и отправьте её менеджеру в мессенджере.',
      'Соңында өтінімді жүктеп алыңыз немесе көшіріп, менеджерге мессенджер арқылы жіберіңіз.',
      'At the end, download or copy your request and send it to your project manager.'
    ],
    categories:['Категории','Санаттар','Categories'],
    undo:['Вернуть удалённое','Қалпына келтіру','Undo removal'],
    budget:['Бюджет','Бюджет','Budget'],
    attach:['Прикрепить проект','Жоба файлын тіркеу','Attach project file'],
    formats:[
      'PDF, Word, Excel, DWG, JPG, PNG или ZIP до 50 МБ',
      'PDF, Word, Excel, DWG, JPG, PNG немесе ZIP, 50 МБ дейін',
      'PDF, Word, Excel, DWG, JPG, PNG or ZIP up to 50 MB'
    ],
    detach:['Убрать вложение','Файлды алып тастау','Remove attachment'],
    name:['Имя','Аты-жөніңіз','Name'],
    nameHint:['Как к вам обращаться','Сізге қалай жүгінейік?','Your name'],
    city:['Город объекта','Нысан орналасқан қала','Project city'],
    cityHint:['Например, Алматы','Мысалы, Алматы','For example, Almaty'],
    contact:['Телефон или мессенджер','Телефон немесе мессенджер','Phone or messaging handle'],
    contactHint:['Номер с кодом страны или @имя','Ел коды бар нөмір немесе @атыңыз','Country code and number or @handle'],
    website:['Сайт','Сайт','Website'],
    consentStart:['Даю согласие на ','Жоба құнын есептеу үшін ','I agree to the '],
    consentLink:['обработку персональных данных','дербес деректерімді өңдеуге','processing of my personal data'],
    consentEnd:[' для расчёта проекта.',' келісім беремін.',' to prepare a quote.'],
    offlineEnd:[
      'Заявка останется у вас. Передайте её менеджеру в удобном мессенджере. Контакты хранятся до закрытия вкладки.',
      'Өтінім өзіңізде қалады. Оны менеджерге мессенджер арқылы жіберіңіз. Байланыс деректері қойынды жабылғанша сақталады.',
      'Send your completed request to your project manager. Your contact details stay in this tab until you close it.'
    ],
    accepted:['Заявка принята.','Өтінім қабылданды.','Request received.'],
    acceptedNumber:['Заявка № {0} принята.','№ {0} өтінім қабылданды.','Request #{0} received.'],
    followUp:[
      'Менеджер свяжется с вами по указанному контакту.',
      'Менеджер сіз көрсеткен байланыс деректері арқылы хабарласады.',
      'A project manager will contact you using the details you provided.'
    ],
    confirmation:['Открыть подтверждение','Растауды көру','View confirmation'],
    back:['Назад','Артқа','Back'],
    copy:['Скопировать','Көшіру','Copy'],
    share:['Поделиться','Бөлісу','Share'],
    selected:['{0}, выбрано {1} из {2}','{0}, {2} нұсқаның {1} нұсқасы таңдалды','{0}, {1} of {2} selected'],
    edit:['Изменить','Өзгерту','Edit'],
    browse:['Выбрать позиции в каталоге','Каталогтан таңдау','Choose from the catalogue'],
    byBrief:['Подбор по описанию','Сипаттама бойынша таңдау','Based on your brief'],
    empty:[
      'Добавьте категории или отдельные позиции из каталога. Если ещё не определились, начните с описания объекта.',
      'Каталогтан санаттарды немесе жеке тауарларды қосыңыз. Әлі таңдамаған болсаңыз, нысанды сипаттаудан бастаңыз.',
      'Add categories or individual items from the catalogue. If you are unsure, start by describing your project.'
    ],
    remove:['Убрать из проекта — {0}','Жобадан алып тастау — {0}','Remove {0} from my project'],
    resume:['Продолжить','Жалғастыру','Continue'],
    quote:['Получить расчёт','Есеп сұрау','Get a quote'],
    submit:['Отправить заявку','Өтінімді жіберу','Send request'],
    archive:['Скачать ZIP','ZIP жүктеп алу','Download ZIP'],
    download:['Скачать заявку','Өтінімді жүктеп алу','Download request'],
    next:['Далее','Келесі','Next'],
    step:['Шаг {0} из 3','3 қадамның {0}-қадамы','Step {0} of 3'],
    removed:['Из проекта убрано позиций — {0}.','Жобадан {0} тауар алынып тасталды.','Items removed from your project — {0}.'],
    added:['В проект добавлен раздел «{0}».','Жобаға «{0}» бөлімі қосылды.','Added “{0}” to your project.'],
    restored:['Выбор восстановлен.','Таңдау қалпына келтірілді.','Selection restored.'],
    badFormat:[
      'Этот формат не подходит. Выберите файл из списка выше.',
      'Бұл форматқа қолдау жоқ. Жоғарыда көрсетілген форматтардың бірін таңдаңыз.',
      'Unsupported file type. Choose a format listed above.'
    ],
    badSize:['Выберите непустой файл размером до 50 МБ.','Бос емес, көлемі 50 МБ дейінгі файлды таңдаңыз.','Choose a non-empty file up to 50 MB.'],
    missingName:['Введите имя','Аты-жөніңізді енгізіңіз','Enter your name'],
    missingCity:['Укажите город','Қаланы көрсетіңіз','Enter the project city'],
    missingContact:['Введите номер телефона или @имя','Телефон нөмірін немесе @атыңызды енгізіңіз','Enter a phone number or @handle'],
    invalidContact:['Проверьте номер или укажите @имя','Нөмірді тексеріңіз немесе @атыңызды көрсетіңіз','Check your phone number or enter an @handle'],
    unspecified:['Не указан','Көрсетілмеген','Not specified'],
    subject:['Заявка на расчёт','Есеп сұрауға өтінім','Quote request'],
    selection:['Подбор','Таңдау','Items'],
    toConfirm:['по согласованию','келісім бойынша','to be confirmed'],
    file:['Вложение','Тіркелген файл','Attachment'],
    ready:[
      'Файл подготовлен. Прикрепите его к сообщению менеджеру.',
      'Файл дайын. Оны менеджерге жіберетін хабарламаңызға тіркеңіз.',
      'Your file is ready. Attach it to your message to the project manager.'
    ],
    consentRequired:[
      'Подтвердите согласие на обработку данных.',
      'Деректерді өңдеуге келісіміңізді растаңыз.',
      'Please consent to the processing of your data.'
    ],
    sending:['Отправляем заявку…','Өтінім жіберілуде…','Sending your request…'],
    packing:['Готовим архив…','Архив дайындалуда…','Preparing ZIP…'],
    copiedFile:['Текст скопирован. Приложите файл отдельно.','Мәтін көшірілді. Файлды бөлек тіркеңіз.','Text copied. Attach your file separately.'],
    copiedText:[
      'Заявка скопирована. Вставьте её в сообщение менеджеру.',
      'Өтінім көшірілді. Оны менеджерге жіберетін хабарламаңызға қойыңыз.',
      'Request copied. Paste it into your message to the project manager.'
    ],
    shareClosed:['Меню отправки закрыто.','Бөлісу мәзірі жабылды.','Sharing menu closed.'],
    sendError:[
      'Не удалось подтвердить отправку. Данные сохранены. Повторите попытку.',
      'Өтінімнің жіберілгенін растау мүмкін болмады. Деректер сақталды. Қайта көріңіз.',
      'We could not confirm delivery. Your details are saved. Please try again.'
    ],
    exportError:['Не удалось подготовить файл. Попробуйте ещё раз.','Файлды дайындау мүмкін болмады. Қайта көріңіз.','Could not prepare the file. Please try again.'],
    denied:['Браузер не разрешил действие. Скачайте заявку.','Браузер бұл әрекетке рұқсат бермеді. Өтінімді жүктеп алыңыз.','Your browser blocked this action. Download the request instead.'],
    rejectedFile:['Не удалось принять файл. Проверьте формат или выберите другой файл.','Файл қабылданбады. Форматын тексеріңіз немесе басқа файлды таңдаңыз.','We could not accept this file. Check the format or choose a different file.'],
    rateLimit:['Слишком много попыток. Повторите позже.','Сұрау тым көп. Кейінірек қайталаңыз.','Too many requests. Please try again later.']
  };
  const t=Object.fromEntries(Object.entries(words).map(([key,variants])=>[key,variants[languages.indexOf(locale)]]));
  const format=(text,...args)=>text.replace(/\{(\d+)\}/g,(_,index)=>args[index]);
  const {types:labels,budgets}=t;
  const formats=['pdf','doc','docx','xls','xlsx','dwg','jpg','jpeg','png','zip'];
  // Only stable category IDs and item positions cross language boundaries.
  // A previous release stored Russian item titles, so migrate those on read.
  const legacy={
    sofas:['Мягкая мебель','Диваны','Кресла','Модульные системы','Лобби-зоны'],
    tables:['Столы и стулья','Обеденные группы','Стулья','Столы','Посадка для ресторана'],
    beds:['Спальни и гардеробные','Кровати','Шкафы','Гардеробные','Номерной фонд'],
    lights:['Освещение','Люстры','Бра','Декоративный свет'],
    finishes:['Отделочные материалы','Полы','Двери','Плитка','Панели','Камень'],
    bath:['Сантехника','Ванны','Раковины','Смесители']
  };
  const titleByKey=new Map(),keyByTitle=new Map();
  categories.forEach(c=>{
    [c.title,...c.items].forEach((title,n)=>{
      const key='cat:'+c.id+(n?':'+(n-1):'');
      titleByKey.set(key,title);
      keyByTitle.set(title,key);
      if(legacy[c.id]&&legacy[c.id][n])keyByTitle.set(legacy[c.id][n],key);
    });
  });
  for(const code of ['tour','online','cinema']){
    titleByKey.set(code,t[code]);
    words[code].forEach(translated=>keyByTitle.set(translated,code));
  }
  const localized=item=>titleByKey.get(keyByTitle.get(item)||item);
  const getSelection=saved=>{
    const names=Array.isArray(saved.keys)?saved.keys:saved.items;
    return Array.isArray(names)?names.map(localized).filter(Boolean):[];
  };
  const read = (store,key) => {
    try {return JSON.parse(window[store].getItem(key)) || {}} catch {return {}}
  };
  function attribution(){
    const previous=read('sessionStorage','materiaEntry');
    const url=new URL(location.href);
    const tags={};
    for(const [name,value] of url.searchParams){
      const key=name.toLowerCase();
      if(!/^utm_[a-z0-9_]{1,32}$/.test(key))continue;
      const next=value.slice(0,240);
      if(JSON.stringify({...tags,[key]:next}).length<=2000)tags[key]=next;
    }
    if(!Object.keys(tags).length && typeof previous.source==='string' && typeof previous.utm==='string')return previous;
    // Keep a clean landing URL and whitelisted campaign tags, never token query parameters.
    url.search='';url.hash='';
    const first={source:url.href.slice(0,2048),utm:Object.keys(tags).length?JSON.stringify(tags):''};
    try{sessionStorage.setItem('materiaEntry',JSON.stringify(first))}catch{}
    return first;
  }
  const entry=attribution();
  const saved=read('localStorage','materia');
  const items=new Set(getSelection(saved));
  const draft=read('sessionStorage','materiaDraft');
  let type = [1,2,3].includes(saved.type) ? saved.type : 0;
  let step = 0, fromList = false, editing = false, file = null, busy = false, opener, downOutside = false;
  let removed = [];
  let id = typeof draft.id==='string' ? draft.id : '', sent = false;
  const dialog = document.createElement('dialog');
  dialog.className = 'mq-dialog';
  dialog.setAttribute('aria-labelledby','mq-title');
  dialog.setAttribute('aria-modal','true');
  const icons = [
    'M3 12 14 3l11 9M6 10v14h16V10M12 24v-8h5v8',
    'M4 24l1-6L20 3l5 5-15 15-6 1ZM17 6l5 5M5 18l5 5M15 24h10',
    'M3 24h22M6 24V4h12v20M18 11h5v13M10 8h4m-4 5h4m-4 5h4'
  ];
  const icon = d => '<svg aria-hidden="true" viewBox="0 0 28 28" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"><path d="'+d+'"/></svg>';
  const cross = icon('M7 7l14 14M21 7 7 21');
  const arrow = icon('M4 14h20m-7-7 7 7-7 7');
  const input = (key,title,hint,auto='',required=false) => '<label class="mq-field">'+title+(required?' *':'')+
      '<input name="'+key+'" autocomplete="'+(auto||'off')+'" placeholder="'+hint+'" maxlength="120" '+(required?'required':'')+' aria-describedby="mq-error-'+key+'">'+
      '<small id="mq-error-'+key+'"></small></label>';
  dialog.innerHTML = `
    <form class="mq-wrap" novalidate method="dialog">
      <div class="mq-top">
        <div><span>MATERIA</span><span class="mq-steps"></span></div>
        <button type="button" class="mq-close" aria-label="${t.close}">${cross}</button>
      </div>
      <div class="mq-progress" aria-hidden="true"><i></i></div>
      <div class="mq-page">
        <h2 id="mq-title" tabindex="-1" autofocus></h2>
        <div data-mq="0">
          <div class="mq-list"></div>
          <a class="mq-link" href="${local}index.html#catalog">${t.toCatalog} ${arrow}</a>
        </div>
        <div data-mq="1">
          <div class="mq-types" role="group" aria-label="${t.project}">
            ${labels.map((label,i)=>'<button type="button">'+icon(icons[i])+label+'<i></i></button>').join('')}
          </div>
          <div class="mq-pair">
            ${input('deadline',t.deadline,t.dateHint)}
            <label class="mq-field">${t.comment}<textarea name="comment" rows="1" maxlength="4000" placeholder="${t.commentHint}"></textarea></label>
          </div>
          ${endpoint ? '' : '<p class="mq-note mq-local">'+t.offlineIntro+'</p>'}
        </div>
        <div data-mq="2">
          <div class="mq-cats" role="group" aria-label="${t.categories}">
            ${categories.map(c=>'<button type="button"><i></i>'+c.title.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'<small class="mq-quantity" hidden></small></button>').join('')}
          </div>
          <button type="button" class="mq-edit"></button>
          <button type="button" class="mq-undo" hidden>${t.undo}</button>
          <p class="mq-label">${t.budget}</p>
          <div class="mq-prices" role="group" aria-label="${t.budget}">
            ${budgets.map(b=>'<button type="button">'+b+'</button>').join('')}
          </div>
          <input type="file" id="mq-attachment" hidden accept="${formats.map(f=>'.'+f).join(',')}">
          <div class="mq-file">
            <button type="button" class="mq-attach">${icon('M10 16 19 7a3 3 0 0 1 4 4L11 23a5 5 0 1 1-7-7L17 3M8 20l12-12')}<span>${t.attach}</span></button>
            <small>${t.formats}</small>
            <button type="button" class="mq-remove" aria-label="${t.detach}" hidden>${cross}</button>
          </div>
        </div>
        <div data-mq="3">
          <div class="mq-pair">
            ${input('name',t.name,t.nameHint,'name',true)}
            ${input('city',t.city,t.cityHint,'address-level2',true)}
          </div>
          ${input('contact',t.contact,t.contactHint,'tel',true)}
          <p class="mq-summary"></p>
          <label class="mq-hp" aria-hidden="true">${t.website}<input name="website" tabindex="-1" autocomplete="off"></label>
          ${'<label class="mq-consent"><input name="consent" type="checkbox" required><span>'+t.consentStart+'<a style="text-decoration:underline" href="'+local+'privacy.html" target="_blank" rel="noopener">'+t.consentLink+'</a>'+t.consentEnd+'</span></label>'}
          ${endpoint?'':'<p class="mq-note">'+t.offlineEnd+'</p>'}
        </div>
        <div data-mq="4"><p class="mq-note">${t.accepted} ${t.followUp}</p><a class="mq-link mq-receipt" hidden href="${local}thanks.html">${t.confirmation} ${arrow}</a></div>
      </div>
      <div class="mq-foot">
        <div class="mq-state" aria-live="polite" role="status"></div>
        <div class="mq-actions">
          <button type="button" class="mq-back">${t.back}</button>
          <button type="button" class="mq-copy">${t.copy}</button>
          <button type="button" class="mq-share">${t.share}</button>
          <button type="submit" class="mq-next"><span></span>${arrow}</button>
        </div>
      </div>
    </form>`;
  document.body.append(dialog);
  const $ = selector=>dialog.querySelector(selector);
  const all = selector=>Array.from(dialog.querySelectorAll(selector));
  const form=$('form'), fields=form.elements;
  const status = (message='',error=false)=>{
    $('.mq-state').textContent=message;
    $('.mq-state').classList.toggle('mq-error',error);
  };
  let budget=budgets[draft.budgetIndex]||budgets[words.budgets[0].indexOf(draft.budget)]||budgets[0];
  const keys=['deadline','comment','name','city','contact'];
  for (const k of keys) if(typeof draft[k]==='string') fields.namedItem(k).value=draft[k];
  function persistDraft(){
    const data={budget,id,budgetIndex:budgets.indexOf(budget)};
    for(const k of keys) data[k]=fields.namedItem(k).value;
    try {sessionStorage.setItem('materiaDraft',JSON.stringify(data))} catch {}
  }
  function edited(){
    id='';
    sent=false;
    status();
    persistDraft();
  }
  function projectChange(){
    try {localStorage.setItem('materia',JSON.stringify({items:[...items],keys:Array.from(items,x=>keyByTitle.get(x)),type}))} catch {}
    edited();
    if(dialog.open)update();
    document.dispatchEvent(new Event('projectchange'));
  }
  const included = c => items.has(c.title)||c.items.some(x=>items.has(x));
  function select(item,force=false){
    item=localized(item);
    if(!item||busy||sent)return;
    const group=categories.find(c=>c.title===item);
    if(group&&included(group)){
      if(force)return;
      group.items.forEach(x=>items.delete(x));
      items.delete(item);
    }else if(items.has(item)){
      if(force)return;
      items.delete(item);
    }else{
      categories.forEach(c=>{if(c.items.includes(item))items.delete(c.title)});
      items.add(item);
      document.dispatchEvent(new Event('selectionadded'));
    }
    projectChange();
  }
  function setType(index){
    if(index===undefined)return type;
    if(!busy&&!sent&&index!==type&&[0,1,2,3].includes(index)){type=index;projectChange()}
  }
  const countText=()=> t.headings[0]+' ('+items.size+')';
  function update(){
    all('.mq-types button').forEach((b,i)=>b.setAttribute('aria-pressed',String(type===i+1)));
    all('.mq-prices button').forEach((b,i)=>b.setAttribute('aria-pressed',String(budget===budgets[i])));
    all('.mq-cats button').forEach((b,i)=>{
      const group=categories[i], count=group.items.filter(x=>items.has(x)).length;
      const badge=b.querySelector('.mq-quantity');
      badge.hidden=!count;
      badge.textContent=count?count+'/'+group.items.length:'';
      b.setAttribute('aria-pressed',String(included(group)));
      b.setAttribute('aria-label',count?format(t.selected,group.title,count,group.items.length):group.title);
    });
    $('.mq-undo').hidden=!removed.length;
    $('.mq-edit').textContent=items.size?countText()+' · '+t.edit:t.browse;
    $('.mq-attach span').textContent=file?file.name:t.attach;
    $('.mq-remove').hidden=!file;
    $('.mq-file small').hidden=!!file;
    $('.mq-summary').textContent=[labels[type-1],items.size?countText():t.byBrief,budget,file&&file.name].filter(Boolean).join(' · ');
    if(step===0){
      $('.mq-list').textContent='';
      if(!items.size) $('.mq-list').textContent=t.empty;
      Array.from(items).forEach((item,index)=>{
        const entry=document.createElement('div');
        const remove=document.createElement('button');
        remove.type='button';
        remove.innerHTML=cross;
        remove.setAttribute('aria-label',format(t.remove,item));
        remove.onclick=()=>{
          select(item);
          const buttons=all('.mq-list button');
          (buttons[Math.min(index,buttons.length-1)]||$('.mq-link')).focus({preventScroll:true});
        };
        entry.append(item,remove);
        $('.mq-list').append(entry);
      });
    }
    const manual=step===3&&!endpoint;
    $('.mq-next span').textContent=step===0?(editing?t.resume:t.quote):step===3?(endpoint?t.submit:file?t.archive:t.download):step===4?t.close:t.next;
    $('.mq-back').hidden=step===4||(step===0&&!editing)||(step===1&&!fromList);
    $('.mq-copy').hidden=!manual||!navigator.clipboard;
    $('.mq-share').hidden=!manual||!navigator.share||(file&&(!navigator.canShare||!navigator.canShare({files:[file]})));
  }
  function page(n){
    step=n;
    removed=[];
    dialog.classList.toggle('mq-wizard', n>=1&&n<=3);
    $('.mq-steps').textContent=n>=1&&n<=3?format(t.step,n):'';
    $('.mq-progress i').style.width=Math.min(n||3,3)*100/3+'%';
    $('#mq-title').textContent=t.headings[n];
    all('[data-mq]').forEach(section=>section.hidden=Number(section.dataset.mq)!==n);
    update();
    status();
    if(!dialog.open){
      opener=document.activeElement;
      document.documentElement.classList.add('mq-lock');
      dialog.showModal();
      document.dispatchEvent(new Event('quoteopen'));
    }
    $('.mq-page').scrollTop=0;
    $('#mq-title').focus({preventScroll:true});
  }
  function start(n=1){
    if(busy)return;
    fromList=n===0;
    editing=false;
    page(sent?4:[0,1,2,3].includes(n)?n:1);
  }
  function close(){
    if(busy)return;
    fields.namedItem('consent').checked=false;
    dialog.close();
    document.documentElement.classList.remove('mq-lock');
    if(sent){
      sent=false;
      items.clear();
      type=0;
      projectChange();
      try {sessionStorage.removeItem('materiaDraft')} catch {}
    }
    if(opener&&opener.isConnected)opener.focus({preventScroll:true});
  }
  $('.mq-close').onclick=close;
  $('.mq-link').onclick=()=>{if(!local&&document.getElementById('catalog')){$('.mq-link').href='#catalog'}close()};
  $('.mq-receipt').onclick=close;
  dialog.addEventListener('cancel',e=>{e.preventDefault();close()});
  dialog.addEventListener('pointerdown',e=>{downOutside=e.target===dialog});
  dialog.addEventListener('click',e=>{if(e.target===dialog&&downOutside)close()});
  $('.mq-back').onclick=()=>{
    if(step===0){editing=false;page(2)}
    else if(step===1)page(0);
    else page(step-1);
  };
  $('.mq-edit').onclick=()=>{editing=true;page(0)};
  all('.mq-types button').forEach((b,i)=>b.onclick=()=>setType(i+1));
  all('.mq-cats button').forEach((b,i)=>b.onclick=()=>{
    const group=categories[i];
    removed=[group.title,...group.items].filter(x=>items.has(x));
    select(group.title);
    status(removed.length?format(t.removed,removed.length):format(t.added,group.title));
  });
  $('.mq-undo').onclick=()=>{
    const group=categories.findIndex(c=>removed.some(x=>c.title===x||c.items.includes(x)));
    removed.forEach(x=>items.add(x));
    removed=[];
    projectChange();
    status(t.restored);
    if(group>=0)all('.mq-cats button')[group].focus({preventScroll:true});
  };
  all('.mq-prices button').forEach((b,i)=>b.onclick=()=>{budget=budgets[i];edited();update()});
  form.addEventListener('input',e=>{
    if(e.target.type==='file'||busy||sent)return;
    if(e.target.name==='consent'){status();return}
    edited();
    if(e.target.getAttribute('aria-invalid'))validate(e.target);
  });
  const attach=$('#mq-attachment');
  $('.mq-attach').onclick=()=>attach.click();
  $('.mq-remove').onclick=()=>{file=null;attach.value='';edited();update();$('.mq-attach').focus()};
  attach.onchange=()=>{
    const candidate=attach.files[0];
    attach.value='';
    if(!candidate)return;
    if(!candidate.name.includes('.')||!formats.includes(candidate.name.split('.').pop().toLowerCase()))return status(t.badFormat,true);
    if(!candidate.size||candidate.size>50*1024*1024)return status(t.badSize,true);
    file=candidate;
    edited();
    update();
  };
  function validate(el){
    let error='';
    const value=el.value.trim();
    if(!value)error={name:t.missingName,city:t.missingCity,contact:t.missingContact}[el.name];
    else if(el.name==='contact'&&!/^\+?\d{5,15}$/.test(value.replace(/[\s().-]/g,''))&&!/^@[\p{L}\p{N}_.-]+$/u.test(value))error=t.invalidContact;
    el.setAttribute('aria-invalid',String(!!error));
    $('#mq-error-'+el.name).textContent=error;
    return !error;
  }
  function data(){
    const result={type:labels[type-1]||t.unspecified,items:Array.from(items),budget};
    for(const k of keys) result[k]=fields.namedItem(k).value.trim();
    return result;
  }
  function summary(){
    const d=data();
    const line=(label,value)=>value&&label+' — '+value;
    return [
      'MATERIA — '+t.subject,line(t.project,d.type),line(t.selection,d.items.join(', ')||t.toConfirm),
      line(t.budget,d.budget),line(t.deadline,d.deadline),line(t.comment,d.comment),
      line(t.name,d.name),line(t.city,d.city),line(t.contact,d.contact),file&&line(t.file,file.name)
    ].filter(Boolean).join('\n');
  }
  // Two stored files, processed in small chunks so a large attachment never blocks the page.
  async function pack(text,attachment){
    const chunks=[],directory=[],enc=new TextEncoder();
    let pos=0,central=0;
    const table=Array.from({length:256},(_,i)=>{
      for(let j=0;j<8;j++)i=(i>>>1)^((i&1)?0xedb88320:0);
      return i;
    });
    const now=new Date(),day=((now.getFullYear()-1980)<<9)|((now.getMonth()+1)<<5)|now.getDate();
    for(const [path,blob] of [['MATERIA.txt',text],['project-'+attachment.name.replace(/[\\/:*?"<>|]/g,'_'),attachment]]){
      let crc=-1;
      for(let i=0;i<blob.size;i+=524288){
        const bytes=new Uint8Array(await blob.slice(i,i+524288).arrayBuffer());
        for(let k=0;k<bytes.length;k++)crc=(crc>>>8)^table[(crc^bytes[k])&255];
      }
      const name=enc.encode(path);
      const head=new DataView(new ArrayBuffer(30));
      head.setUint32(0,0x04034b50,true);
      head.setUint16(4,20,true);
      head.setUint16(6,0x800,true);
      head.setUint16(12,day,true);
      head.setUint32(14,~crc,true);
      head.setUint32(18,blob.size,true);
      head.setUint32(22,blob.size,true);
      head.setUint16(26,name.length,true);
      chunks.push(head,name,blob);
      const entry=new DataView(new ArrayBuffer(46));
      entry.setUint32(0,0x02014b50,true);
      entry.setUint16(4,20,true);
      new Uint8Array(entry.buffer,6).set(new Uint8Array(head.buffer,4));
      entry.setUint32(42,pos,true);
      directory.push(entry,name);
      pos+=30+name.length+blob.size;
      central+=46+name.length;
    }
    const end=new DataView(new ArrayBuffer(22));
    end.setUint32(0,0x06054b50,true);
    end.setUint16(8,2,true);end.setUint16(10,2,true);
    end.setUint32(12,central,true);end.setUint32(16,pos,true);
    return new Blob([...chunks,...directory,end],{type:'application/zip'});
  }
  async function download(){
    let content=new Blob(['\uFEFF',summary()],{type:'text/plain;charset=utf-8'});
    if(file)content=await pack(content,file);
    const link=document.createElement('a');
    link.download=file?'MATERIA.zip':'MATERIA.txt';
    link.href=URL.createObjectURL(content);
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
    status(t.ready);
  }
  async function send(){
    if(!id)id=crypto.randomUUID ? crypto.randomUUID() : '10000000-1000-4000-8000-100000000000'.replace(/[018]/g,c=>(Number(c)^crypto.getRandomValues(new Uint8Array(1))[0]&15>>Number(c)/4).toString(16));
    persistDraft();
    const payload=new FormData();
    const d=data();
    Object.entries({...d,id,items:JSON.stringify(d.items),source:entry.source,page:location.pathname.slice(0,2048),utm:entry.utm,language:locale,consent:'yes',website:fields.namedItem('website').value}).forEach(([k,v])=>payload.set(k,v));
    if(file)payload.set('file',file);
    const controller=new AbortController();
    const timer=setTimeout(()=>controller.abort(),90000);
    try{
      const response=await fetch(endpoint,{method:'POST',body:payload,signal:controller.signal});
      if(response.status===429)throw Error('rate');
      if(response.status===413||response.status===415)throw Error('attachment');
      const receipt=await response.json();
      if(!response.ok||!receipt.ok||![200,201].includes(response.status)||!Number.isInteger(receipt.number)||receipt.number<=0)throw Error('response');
      $('.mq-receipt').hidden=true;
      $('[data-mq="4"] p').textContent=(Number.isInteger(receipt.number)?format(t.acceptedNumber,receipt.number):t.accepted)+' '+t.followUp;
      try{
        sessionStorage.setItem('materiaReceipt',String(receipt.number));
        $('.mq-receipt').hidden=false;
      }catch{}
    }finally{clearTimeout(timer)}
    sent=true;document.dispatchEvent(new Event('quotesent'));
    try{sessionStorage.removeItem('materiaDraft')}catch{}
    form.reset();file=null;id='';budget=budgets[0];
    page(4);
  }
  async function finish(action){
    if(busy||step!==3||sent)return;
    const invalid=all('.mq-field input[required]').filter(el=>!validate(el));
    if(invalid.length){invalid[0].focus();return}
    if(!fields.namedItem('consent').checked){
      status(t.consentRequired,true);
      fields.namedItem('consent').focus();return;
    }
    busy=true;
    form.setAttribute('aria-busy','true');
    form.inert=true;
    status(endpoint?t.sending:action==='download'&&file?t.packing:'');
    try{
      if(endpoint)await send();
      else if(action==='copy'){
        await navigator.clipboard.writeText(summary());
        status(file?t.copiedFile:t.copiedText);
      }else if(action==='share'){
        const text=summary();
        await navigator.share(file?{text,files:[file]}:{text});
        status(t.shareClosed);
      }else await download();
    }catch(error){
      if(!endpoint&&error.name==='AbortError')status();
      else if(endpoint&&error.message==='rate')status(t.rateLimit,true);
      else if(endpoint&&error.message==='attachment')status(t.rejectedFile,true);
      else status(endpoint?t.sendError:action==='download'?t.exportError:t.denied,true);
    }finally{
      form.inert=false;form.removeAttribute('aria-busy');busy=false;
      if(sent)$('#mq-title').focus({preventScroll:true});
    }
  }
  $('.mq-copy').onclick=()=>finish('copy');
  $('.mq-share').onclick=()=>finish('share');
  form.onsubmit=e=>{
    e.preventDefault();
    if(busy)return;
    if(!step){
      if(editing){editing=false;page(2)}
      else page(1);
    }else if(step<3)page(step+1);
    else if(step===3)finish('download');
    else close();
  };
  function sync(){
    const value=read('localStorage','materia');
    if(!busy&&!sent&&Array.isArray(value.items)){
      removed=[];
      items.clear();
      getSelection(value).forEach(x=>items.add(x));
      type=[1,2,3].includes(value.type)?value.type:0;
      if(dialog.open)update();
      document.dispatchEvent(new Event('projectchange'));
    }
  }
  window.addEventListener('storage',e=>{if(e.key==='materia')sync()});
  window.Quote={sync,open:start,project:()=>start(0),add:item=>select(item,true),toggle:select,has:item=>items.has(localized(item)),type:setType,count:()=>items.size};
})();


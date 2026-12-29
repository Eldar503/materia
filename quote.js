(() => {
  'use strict';
  const {categories, base = '', endpoint} = window.MATERIA;
  const labels = ['Квартира или дом','Дизайн-проект','Коммерческий объект'];
  const budgets = ['Пока не знаю','До $10 000','$10 000 – 50 000','Свыше $50 000'];
  const formats = ['pdf','doc','docx','xls','xlsx','dwg','jpg','jpeg','png','zip'];
  const known = new Set([...categories.flatMap(c => [c.title,...c.items]), 'Тур в Китай','Онлайн-подбор','Кресла для кинотеатра']);
  const read = (store,key) => {
    try {return JSON.parse(window[store].getItem(key)) || {}} catch {return {}}
  };
  const saved = read('localStorage','materia');
  const items = new Set(Array.isArray(saved.items) ? saved.items.filter(x => known.has(x)) : []);
  const draft = read('sessionStorage','materiaDraft');
  let type = [1,2,3].includes(saved.type) ? saved.type : 0;
  let step = 0, fromList = false, editing = false, file = null, busy = false, opener, downOutside = false;
  let removed = [];
  let id = draft.id || '', sent = false;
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
        <button type="button" class="mq-close" aria-label="Закрыть">${cross}</button>
      </div>
      <div class="mq-progress" aria-hidden="true"><i></i></div>
      <div class="mq-page">
        <h2 id="mq-title" tabindex="-1" autofocus></h2>
        <div data-mq="0">
          <div class="mq-list"></div>
          <a class="mq-link" href="${base}index.html#catalog">Перейти в каталог ${arrow}</a>
        </div>
        <div data-mq="1">
          <div class="mq-types" role="group" aria-label="Тип проекта">
            ${labels.map((label,i)=>'<button type="button">'+icon(icons[i])+label+'<i></i></button>').join('')}
          </div>
          <div class="mq-pair">
            ${input('deadline','Желаемый срок','Например, к сентябрю')}
            <label class="mq-field">Комментарий<textarea name="comment" rows="1" maxlength="4000" placeholder="Стиль, размеры, пожелания"></textarea></label>
          </div>
          ${endpoint ? '' : '<p class="mq-note mq-local">В конце скачайте или скопируйте заявку и отправьте её менеджеру в мессенджере.</p>'}
        </div>
        <div data-mq="2">
          <div class="mq-cats" role="group" aria-label="Категории">
            ${categories.map(c=>'<button type="button"><i></i>'+c.title.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'<small class="mq-quantity" hidden></small></button>').join('')}
          </div>
          <button type="button" class="mq-edit"></button>
          <button type="button" class="mq-undo" hidden>Вернуть удалённое</button>
          <p class="mq-label">Бюджет</p>
          <div class="mq-prices" role="group" aria-label="Бюджет">
            ${budgets.map(b=>'<button type="button">'+b+'</button>').join('')}
          </div>
          <input type="file" id="mq-attachment" hidden accept="${formats.map(f=>'.'+f).join(',')}">
          <div class="mq-file">
            <button type="button" class="mq-attach">${icon('M10 16 19 7a3 3 0 0 1 4 4L11 23a5 5 0 1 1-7-7L17 3M8 20l12-12')}<span>Прикрепить проект</span></button>
            <small>PDF, Word, Excel, DWG, JPG, PNG или ZIP до 50 МБ</small>
            <button type="button" class="mq-remove" aria-label="Убрать вложение" hidden>${cross}</button>
          </div>
        </div>
        <div data-mq="3">
          <div class="mq-pair">
            ${input('name','Имя','Как к вам обращаться','name',true)}
            ${input('city','Город объекта','Например, Алматы','address-level2',true)}
          </div>
          ${input('contact','Телефон или мессенджер','Номер с кодом страны или @имя','tel',true)}
          <p class="mq-summary"></p>
          <label class="mq-hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
          ${endpoint ? '<label class="mq-consent"><input name="consent" type="checkbox" required><span>Согласен на <a style="text-decoration:underline" href="'+base+'privacy.html" target="_blank" rel="noopener">обработку данных</a> для расчёта проекта</span></label>' : '<p class="mq-note">Заявка останется у вас. Передайте её менеджеру в удобном мессенджере. Контакты хранятся до закрытия вкладки.</p>'}
        </div>
        <div data-mq="4"><p class="mq-note">Заявка принята. Менеджер свяжется с вами по указанному контакту.</p></div>
      </div>
      <div class="mq-foot">
        <div class="mq-state" aria-live="polite" role="status"></div>
        <div class="mq-actions">
          <button type="button" class="mq-back">Назад</button>
          <button type="button" class="mq-copy">Скопировать</button>
          <button type="button" class="mq-share">Поделиться</button>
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
  let budget=budgets.includes(draft.budget)?draft.budget:budgets[0];
  const keys=['deadline','comment','name','city','contact'];
  for (const k of keys) if(typeof draft[k]==='string') fields.namedItem(k).value=draft[k];
  function persistDraft(){
    const data={budget,id};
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
    try {localStorage.setItem('materia',JSON.stringify({items:[...items],type}))} catch {}
    edited();
    if(dialog.open)update();
    document.dispatchEvent(new Event('projectchange'));
  }
  const included = c => items.has(c.title)||c.items.some(x=>items.has(x));
  function select(item,force=false){
    if(!known.has(item)||busy)return;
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
    }
    projectChange();
  }
  function setType(index){
    if(index===undefined)return type;
    if(!busy&&[0,1,2,3].includes(index)){type=index;projectChange()}
  }
  const countText=()=> 'Мой проект ('+items.size+')';
  function update(){
    all('.mq-types button').forEach((b,i)=>b.setAttribute('aria-pressed',String(type===i+1)));
    all('.mq-prices button').forEach((b,i)=>b.setAttribute('aria-pressed',String(budget===budgets[i])));
    all('.mq-cats button').forEach((b,i)=>{
      const group=categories[i], count=group.items.filter(x=>items.has(x)).length;
      const badge=b.querySelector('.mq-quantity');
      badge.hidden=!count;
      badge.textContent=count?count+'/'+group.items.length:'';
      b.setAttribute('aria-pressed',String(included(group)));
      b.setAttribute('aria-label',count?group.title+', выбрано '+count+' из '+group.items.length:group.title);
    });
    $('.mq-undo').hidden=!removed.length;
    $('.mq-edit').textContent=items.size?countText()+' · Изменить':'Выбрать позиции в каталоге';
    $('.mq-attach span').textContent=file?file.name:'Прикрепить проект';
    $('.mq-remove').hidden=!file;
    $('.mq-file small').hidden=!!file;
    $('.mq-summary').textContent=[labels[type-1],items.size?countText():'Подбор по описанию',budget,file&&file.name].filter(Boolean).join(' · ');
    if(step===0){
      $('.mq-list').textContent='';
      if(!items.size) $('.mq-list').textContent='Добавьте категории или отдельные позиции из каталога. Если ещё не определились, начните с описания объекта.';
      Array.from(items).forEach((item,index)=>{
        const entry=document.createElement('div');
        const remove=document.createElement('button');
        remove.type='button';
        remove.innerHTML=cross;
        remove.setAttribute('aria-label','Убрать из проекта — '+item);
        remove.onclick=()=>{
          select(item);
          const buttons=all('.mq-list button');
          (buttons[Math.min(index,buttons.length-1)]||$('.mq-link')).focus({preventScroll:true});
        };
        entry.append(item,remove);
        $('.mq-list').append(entry);
      });
    }
    const local=step===3&&!endpoint;
    $('.mq-next span').textContent=step===0?(editing?'Продолжить':'Получить расчёт'):step===3?(endpoint?'Отправить заявку':file?'Скачать ZIP':'Скачать заявку'):step===4?'Закрыть':'Далее';
    $('.mq-back').hidden=step===4||(step===0&&!editing)||(step===1&&!fromList);
    $('.mq-copy').hidden=!local||!navigator.clipboard;
    $('.mq-share').hidden=!local||!navigator.share||(file&&(!navigator.canShare||!navigator.canShare({files:[file]})));
  }
  function page(n){
    step=n;
    removed=[];
    dialog.classList.toggle('mq-wizard', n>=1&&n<=3);
    $('.mq-steps').textContent=n>=1&&n<=3?'Шаг '+n+' из 3':'';
    $('.mq-progress i').style.width=Math.min(n||3,3)*100/3+'%';
    $('#mq-title').textContent=['Мой проект','Расскажите об объекте','Что нужно подобрать?','Как с вами связаться?','Спасибо за заявку'][n];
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
  $('.mq-link').onclick=()=>{if(!base&&document.getElementById('catalog')){$('.mq-link').href='#catalog'}close()};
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
    status(removed.length?'Из проекта убрано позиций — '+removed.length+'.':'В проект добавлен раздел «'+group.title+'».');
  });
  $('.mq-undo').onclick=()=>{
    const group=categories.findIndex(c=>removed.some(x=>c.title===x||c.items.includes(x)));
    removed.forEach(x=>items.add(x));
    removed=[];
    projectChange();
    status('Выбор восстановлен.');
    if(group>=0)all('.mq-cats button')[group].focus({preventScroll:true});
  };
  all('.mq-prices button').forEach((b,i)=>b.onclick=()=>{budget=budgets[i];edited();update()});
  form.addEventListener('input',e=>{
    if(e.target.type==='file')return;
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
    if(!formats.includes(candidate.name.split('.').pop().toLowerCase()))return status('Этот формат не подходит. Выберите файл из списка выше.',true);
    if(!candidate.size||candidate.size>50*1024*1024)return status('Выберите непустой файл размером до 50 МБ.',true);
    file=candidate;
    edited();
    update();
  };
  function validate(el){
    let error='';
    const value=el.value.trim();
    if(!value)error={name:'Введите имя',city:'Укажите город',contact:'Введите номер телефона или @имя'}[el.name];
    else if(el.name==='contact'&&!/^\+?\d{5,15}$/.test(value.replace(/[\s().-]/g,''))&&!/^@[\p{L}\p{N}_.-]+$/u.test(value))error='Проверьте номер или укажите @имя';
    el.setAttribute('aria-invalid',String(!!error));
    $('#mq-error-'+el.name).textContent=error;
    return !error;
  }
  function data(){
    const result={type:labels[type-1]||'Не указан',items:Array.from(items),budget};
    for(const k of keys) result[k]=fields.namedItem(k).value.trim();
    return result;
  }
  function summary(){
    const d=data();
    return ['MATERIA — заявка на расчёт',d.type,'Подбор — '+(d.items.join(', ')||'по согласованию'),'Бюджет — '+d.budget,d.deadline&&'Срок — '+d.deadline,d.comment,d.name,d.city,d.contact,file&&'Вложение — '+file.name].filter(Boolean).join('\n');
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
    status('Файл подготовлен. Прикрепите его к сообщению менеджеру.');
  }
  async function send(){
    if(!id)id=crypto.randomUUID ? crypto.randomUUID() : '10000000-1000-4000-8000-100000000000'.replace(/[018]/g,c=>(Number(c)^crypto.getRandomValues(new Uint8Array(1))[0]&15>>Number(c)/4).toString(16));
    persistDraft();
    const payload=new FormData();
    const d=data();
    Object.entries({...d,id,items:JSON.stringify(d.items),source:location.href,consent:'yes',website:fields.namedItem('website').value}).forEach(([k,v])=>payload.set(k,v));
    if(file)payload.set('file',file);
    const controller=new AbortController();
    const timer=setTimeout(()=>controller.abort(),90000);
    try{
      const response=await fetch(endpoint,{method:'POST',body:payload,signal:controller.signal});
      const receipt=await response.json();
      if(!response.ok||!receipt.ok)throw Error('response');
      if(Number.isInteger(receipt.number))$('.mq-dialog [data-mq="4"] p').textContent='Заявка № '+receipt.number+' принята. Менеджер свяжется с вами по указанному контакту.';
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
    if(endpoint&&!fields.namedItem('consent').checked){
      status('Подтвердите согласие на обработку данных.',true);
      fields.namedItem('consent').focus();return;
    }
    busy=true;
    form.setAttribute('aria-busy','true');
    form.inert=true;
    status(endpoint?'Отправляем заявку…':action==='download'&&file?'Готовим архив…':'');
    try{
      if(endpoint)await send();
      else if(action==='copy'){
        await navigator.clipboard.writeText(summary());
        status(file?'Текст скопирован. Приложите файл отдельно.':'Заявка скопирована. Вставьте её в сообщение менеджеру.');
      }else if(action==='share'){
        const text=summary();
        await navigator.share(file?{text,files:[file]}:{text});
        status('Меню отправки закрыто.');
      }else await download();
    }catch(error){
      if(!endpoint&&error.name==='AbortError')status();
      else status(endpoint?'Не удалось подтвердить отправку. Данные сохранены. Повторите попытку.':action==='download'?'Не удалось подготовить файл. Попробуйте ещё раз.':'Браузер не разрешил действие. Скачайте заявку.',true);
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
    if(Array.isArray(value.items)){
      removed=[];
      items.clear();
      value.items.forEach(x=>{if(known.has(x))items.add(x)});
      type=[1,2,3].includes(value.type)?value.type:0;
      if(dialog.open)update();
      document.dispatchEvent(new Event('projectchange'));
    }
  }
  window.addEventListener('storage',e=>{if(e.key==='materia')sync()});
  window.Quote={sync,open:start,project:()=>start(0),add:item=>select(item,true),toggle:select,has:item=>items.has(item),type:setType,count:()=>items.size};
})();

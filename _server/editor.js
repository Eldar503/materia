/* MATERIA staff editor. The server revalidates every change. */
(()=>{
 'use strict';
 const $=id=>document.getElementById(id);
 const form=$('editor'),raw=$('raw'),notice=$('notice'),root=$('groups');
 const shared=form.dataset.locale==='ru';
 let data,dirty=false,uploads=0;
 try{data=JSON.parse(raw.value)}catch{return}
 if(!data||!Array.isArray(data.categories)||!data.specs||!data.contacts||!Array.isArray(data.projects))return;
 const dom=(parent,tag,text='',cls='')=>{
   const n=document.createElement(tag);
   if(text)n.textContent=text;
   if(cls)n.className=cls;
   parent.append(n);return n;
 };
 function action(parent,title,callback){
   const b=dom(parent,'button',title);b.type='button';b.onclick=callback;
 }
 function changed(){
   dirty=true;
   raw.value=JSON.stringify(data,null,2);
   notice.textContent='Есть несохранённые изменения';
 }
 function section(parent,title){
   const n=dom(parent,'details');dom(n,'summary',title);return n;
 }
 function field(parent,obj,key,title,kind='line',required=false){
   const label=dom(parent,'label',title+(required?' *':''));
   const input=dom(label,kind==='long'?'textarea':'input');
   input.value=obj[key]||'';input.required=required;
   input.oninput=()=>{obj[key]=input.value;changed()};
   if(kind==='photo'){
     const upload=dom(parent,'input');upload.type='file';upload.accept='image/png,image/jpeg';upload.setAttribute('aria-label','Загрузить фотографию');
     dom(parent,'small','JPG или PNG до 11 МБ. При загрузке файл станет общедоступным. Выбирайте только разрешённые фотографии без личных данных и геометок.');
     const img=dom(parent,'img');img.alt='Просмотр';
     function preview(){
       const path=input.value;
       img.hidden=!/^(?:media|assets)\/[\w.-]+\.(?:jpg|jpeg|webp|png|avif)$/i.test(path);
       if(!img.hidden)img.src='/'+path;
     }
     preview();input.onchange=preview;
     upload.onchange=async()=>{
       const file=upload.files[0];if(!file)return;
       if(file.size>11*1024*1024){notice.textContent='Файл больше 11 МБ';return}
       uploads++;$('save').disabled=true;upload.disabled=true;notice.textContent='Проверяем фотографию…';
       const body=new FormData();body.append('photo',file);
       try{
         const response=await fetch('/admin/photo',{method:'POST',body,headers:{'X-CSRF':form.elements.csrf.value}});
         if(response.status!==201)throw Error();
         const result=await response.json();
         input.value=result.url;input.oninput();preview();
       }catch{notice.textContent='Загрузка не удалась. Проверьте формат и подключение.'}
       finally{upload.disabled=false;upload.value='';uploads--;$('save').disabled=!!uploads}
     };
   }
   return input;
 }
 function fields(parent,obj,entries){
   for(const [k,title,kind,required] of entries)field(parent,obj,k,title,kind,required);
 }
 const intro=section(root,'Главная и компания');
 fields(intro,data,[['intro','Первый экран','long',true],['officeText','Офис в Гуанчжоу','long',true]]);
 if(shared)fields(intro,data,[['fact20','Лет в Гуанчжоу'],['fact16','Специалистов'],['fact400','Площадь офиса в м²'],['fact2','Складов']]);
 const cats=section(root,'Каталог');
 dom(cats,'p','Для одного и того же товара используйте одинаковое место в списке на трёх языках. Позиции добавляются в конец раздела.');
 for(const c of data.categories){
   const cat=section(cats,c.title);
   fields(cat,c,[['title','Раздел','line',true],['description','Описание','long',true],['tips','Что нужно для расчёта','long',true],['image','Главная фотография','photo',true]]);
   const items=dom(cat,'div');
   function item(i,fresh=false){
     const row=section(items,c.items[i]||'Новая позиция');
     const name=field(row,c.items,i,'Название','line',true);
     name.maxLength=160;
     name.onchange=()=>{row.querySelector('summary').textContent=name.value};
     const id=c.id+'-'+i,spec=data.specs[id]||(data.specs[id]={});
     fields(row,spec,[['image','Фотография позиции','photo'],['description','Описание','long'],['material','Материал'],['size','Размеры'],['minimum','Минимальный заказ'],['period','Срок производства']]);
     if(fresh){
       row.open=true;name.focus();
       action(row,'Отменить добавление',()=>{
         if(i!==c.items.length-1){notice.textContent='Сначала отмените добавление последней позиции';return}
         c.items.pop();delete data.specs[id];row.remove();changed();
       });
     }
   }
   c.items.forEach((_,i)=>item(i));
   action(cat,'Добавить позицию',()=>{c.items.push('');item(c.items.length-1,true);changed()});
 }
 const trip=section(root,'Тур в Китай');
 fields(trip,data,[['tourTitle','Заголовок'],['tourDate','Дата'],['tourText','Анонс','long'],['tourPlan','Программа','long'],['tourTerms','Условия','long']]);
 const cinema=section(root,'Кинотеатр в Бишкеке');
 fields(cinema,data,[['caseTitle','Название'],['caseCity','Город'],['caseText','Рассказ о проекте','long'],['caseImage','Подтверждённая фотография','photo'],['caseVolume','Объём'],['caseDuration','Срок'],['caseSavings','Экономия']]);
 function many(key,title,add,definition){
   const container=section(root,title),list=dom(container,'div');
   function edit(obj,fresh=false){
     const group=dom(list,'div','','editor-group');
     fields(group,obj,definition);
     action(group,'Убрать из списка',()=>{if(confirm('Убрать запись при следующем сохранении?')){data[key].splice(data[key].indexOf(obj),1);group.remove();changed()}});
     if(fresh){group.querySelector('input,textarea').focus();changed()}
   }
   data[key].forEach(x=>edit(x));
   action(container,add,()=>{const obj={};if(key==='projects')obj.id='case-'+(data[key].length+1);data[key].push(obj);edit(obj,true)});
 }
 many('projects','Другие реализованные проекты','Добавить проект',[
   ['id','Общий адрес для трёх языков, латиницей без пробелов','line',true],['title','Название','line',true],
   ['city','Город','line',true],['task','Задача','long',true],['volume','Объём'],['duration','Срок'],['result','Результат','long',true],['image','Фотография проекта','photo',true]]);
 many('posts','Публикации','Добавить публикацию',[['title','Заголовок','line',true],['url','Ссылка на публикацию','line',true],['image','Обложка','photo',true]]);
 many('reviews','Отзывы','Добавить отзыв',[['author','Автор','line',true],['quote','Текст отзыва','long',true]]);
 const reach=section(root,'Контакты и реквизиты');
 fields(reach,data.contacts,[['address','Адрес'],['legal','Реквизиты','long']]);
 if(shared){
   fields(reach,data.contacts,[['phone','Телефон'],['email','Электронная почта'],['telegram','Канал Telegram'],['bot','Ссылка на Telegram-бота'],['instagram','Instagram'],['whatsapp','WhatsApp']]);
   const traffic=section(root,'Аналитика');
   fields(traffic,data,[['analyticsId','Идентификатор GA4, G-…'],['metrikaId','Номер счётчика Яндекс Метрики']]);
 }
 $('source').open=false;
 raw.readOnly=true;
 raw.value=JSON.stringify(data,null,2);
 form.addEventListener('invalid',e=>{
   for(let el=e.target.parentElement;el;el=el.parentElement)if(el.tagName==='DETAILS')el.open=true;
   notice.textContent='Заполните обязательные поля.';
 },true);
 form.onsubmit=e=>{
   if(uploads){e.preventDefault();return}
   dirty=false;$('save').disabled=true;
 };
 window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}});
})();

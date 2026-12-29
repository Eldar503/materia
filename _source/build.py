"""Build the static storefront from the content file. Run with Python 3.10+."""
from pathlib import Path
import json,html,hashlib
root=Path(__file__).resolve().parent
out=root.parent if root.name=='_source' else root/'site'
data=json.loads((out/'content.json').read_text())
cats=data['categories']
e=html.escape
origin='https://eldar503.github.io/materia/'
def svg(path,cls='icon',vb='0 0 24 24'):
 return f'<svg class="{cls}" viewBox="{vb}" width="24" height="24" aria-hidden="true" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.55"><path d="{path}"/></svg>'
ne=svg('M5 19 19 5M5 5h14v14')
right=svg('M3 12h18m-7-7 7 7-7 7')
arr=svg('M12 2v19m-7-7 7 7 7-7')
bookmark=svg('M5 3h14v18l-7-5-7 5z')
logo=(root/'masthead.svg').read_text()
def cta(txt='Получить расчёт',attrs='data-quote',cl=''):
 return f'<button class="action {cl}" {attrs}>{txt} {ne}</button>'
nav=[('catalog','Каталог'),('projects','Проекты'),('about','О компании'),('tour','Туры в Китай'),('contacts','Контакты')]
(out/'config.js').write_text('(()=>{const base=document.body.dataset.base;const data=window.MATERIA_LIVE||'+json.dumps(data,ensure_ascii=False)+'; window.MATERIA={...data,base,endpoint:window.MATERIA_SERVER?base+"api/leads":""}})();')
(out/'assets/icon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#233A32"/><path stroke="#F7F5F1" stroke-width="7" fill="none" d="M13 52V13L32 43 51 13V52"/></svg>')
for a,b in [('theme.css','style.css'),('main.js','app.js')]:
 if (root/a).exists():
  (out/b).write_text((root/a).read_text()+'\n'+(root/('company.'+b.split('.')[-1])).read_text())

def page(file,title,desc,content,image='verde',t=''):
 home=file=='index.html'
 prefix='../'*file.count('/')
 main='' if home else prefix+'index.html'
 links=''.join(f'<a href="{main}#{i}">{name}</a>' for i,name in nav)
 catlinks=''.join(f'<a href="{prefix}catalog/{c["id"]}.html" data-cat-title="{c["id"]}">{e(c["title"])}</a>' for c in cats)
 head=f'''<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}"><meta name="theme-color" content="#F7F5F1">
<link rel="canonical" href="{origin+file.replace('index.html','')}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{origin}assets/{image}.webp">
<meta property="og:type" content="website"><link rel="icon" href="{prefix}assets/icon.svg?v=3">
<link rel="preload" href="{prefix}assets/prata.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{prefix}assets/onest.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}style.css"><link rel="stylesheet" href="{prefix}quote.css">
<script defer src="{prefix}api/runtime.js"></script>
<script defer src="{prefix}config.js"></script><script defer src="{prefix}quote.js"></script><script defer src="{prefix}app.js"></script>
</head><body id="top" class="{'home' if home else 'inner'}" data-base="{prefix}" data-key="{t}">
<a class="skip" href="#main-content">К содержанию</a><header class="header">
<div class="hwrap"><a class="brand" href="{main}#top" aria-label="MATERIA, главная">{logo}</a>
<nav aria-label="Основное меню" id="navigation">{links}</nav>
<div class="tools">
<button class="project" data-project aria-label="Мой проект">{bookmark}<span>Мой проект</span><b data-number hidden>0</b></button>
{cta(attrs='data-quote aria-label="Получить расчёт"',cl='short')}
<button id="burger" aria-label="Меню" aria-controls="navigation" aria-expanded="false"><i></i><i></i></button>
</div></div></header>'''
 foot=f'''<footer id="contacts">
<div class="wrap">
<div class="final" id="ask"><h2>Начнём ваш проект?</h2>{cta(cl='light')}</div>
<div class="footcols">
<div class="offices"><p class="eyebrow">Команда в Китае</p><p>Офис в Гуанчжоу<br>Склады в Фошане и Иу</p>
<div class="localtime"><i></i> Гуанчжоу <time id="time"></time></div>{skyline}</div>
<div><p class="eyebrow">Компания</p>{links.replace(f'<a href="{main}#contacts">Контакты</a>', '')}
<a href="{main}#steps">Как работаем</a><a href="{main}#faq">Вопросы и ответы</a></div>
<div><p class="eyebrow">Каталог</p>{catlinks}</div>
<div><p class="eyebrow" data-reach>Заявка</p><div data-contacts></div><button data-quote>Заявка на расчёт {ne}</button>
<button data-project>Мой проект <span data-number></span></button>
<a href="{prefix}privacy.html">Обработка данных</a></div>
</div>
<div class="fine"><span>© 2026 MATERIA Interior Sourcing</span><a href="#top">Наверх {arr}</a></div>
<div class="wordmark">{logo}</div>
</div></footer></body></html>'''
 for asset in ('quote.css','quote.js','style.css','app.js','config.js'):
  if (out/asset).exists():
   v=hashlib.sha256((out/asset).read_bytes()).hexdigest()[:10]
   head=head.replace(prefix+asset+'"',prefix+asset+'?v='+v+'"')
 path=out/file;path.parent.mkdir(exist_ok=True,parents=True);path.write_text(head+'<main id="main-content">'+content+'</main>'+foot)
skyline=(root/'skyline.svg').read_text()
slides=''.join(f'<img class="slide {"current" if i==0 else ""}" alt="{name}" src="assets/{key}.webp" aria-hidden="{str(bool(i)).lower()}" decoding="async" fetchpriority="{"high" if not i else "low"}">' for i,(key,name) in enumerate([('verde','Кресло из тёмно-зелёного бархата под дугой торшера'),('dinner','Деревянный стол и стулья у окна'),('rest','Кровать с мягким изголовьем в спальне'),('bathing','Ванна из светлого камня у окна в сад')]))
arrowlong=svg('M1 10h36m-9-9 9 9-9 9','long','0 0 39 20')
plus=svg('M4 12h16M12 4v16')
hero=f'''<div class="hero" role="region" aria-roledescription="карусель" aria-label="Интерьеры">
<div class="scenes">{slides}
<a class="object-link" href="catalog/sofas.html" aria-label="Открыть раздел «Мягкая мебель»">
<span class="target">{plus}</span><span class="designation"><span id="scene-product">Мягкая мебель</span>{ne}</span>
</a></div>
<div class="hero-body wrap">
<h1>Интерьеры<br>из Китая</h1>
<p class="lead">Подбираем мебель, свет и материалы на&nbsp;фабриках Китая. Доставляем заказы в&nbsp;Казахстан и&nbsp;Кыргызстан.</p>
<div class="cover-actions">{cta(cl='explore')}<a class="line-link" href="#catalog">Смотреть каталог</a></div>
</div>
<div class="wrap hero-foot">
<div class="indicator">
<button aria-label="Предыдущий интерьер" id="prev">{arrowlong}</button>
<span id="num">01</span><span class="meter"><i></i></span><span class="total">04</span>
<button aria-label="Следующий интерьер" id="next">{arrowlong}</button>
<button id="play" aria-label="Остановить смену кадров">{svg('M9 5v14M15 5v14')}{svg('M6 4l13 8-13 8z')}</button>
</div>
<div class="scene-note"><span id="room">Гостиная</span><a class="down" href="#facts" aria-label="Перейти к информации о компании">{arr}</a></div>
</div></div>'''
stats='<section id="facts" aria-label="Компания в цифрах"><div class="wrap facts">'+''.join(f'<div><strong><span data-n="{n}">{n}</span>{unit}</strong><p>{desc}</p></div>' for n,unit,desc in [(20,'+','лет работаем в Гуанчжоу'),(16,'','специалистов в Китае'),(400,'+ м²','площадь нашего офиса'),(2,'','склада в Фошане и Иу')])+'</div></section>'
audience=[('Квартира или дом','Подберём мебель и материалы по вашим фотографиям, размерам и бюджету.'),('Дизайн-проект','Найдём аналоги, подготовим спецификацию и согласуем образцы.'),('Бизнес и HoReCa','Укомплектуем отель, ресторан, жилой комплекс или офис по ведомости.')]
clients='<section id="clients"><div class="wrap split"><div class="manifesto"><h2>Ваш интерьер.<br>Фабрики Китая.<br>Одна команда.</h2></div><div class="audiences">'+''.join(f'<a class="audience" href="#catalog" data-audience="{i}"><div><h3>{label}</h3><p>{detail}</p></div>{arrowlong}</a>' for i,(label,detail) in enumerate(audience,1))+'</div></div></section>'
cards=''.join(f'''<article id="{c['id']}" class="card">
<a href="catalog/{c['id']}.html"><div class="photo"><img loading="lazy" width="834" height="468" src="{c["image"]}" data-cat-img="{c['id']}" alt="">{ne}</div>
<div class="caption"><h3 data-cat-title="{c['id']}">{c["title"]}</h3></div></a>
<button data-book="{c['id']}" aria-label="Добавить в проект — {c['title']}" aria-pressed="false">{bookmark}</button></article>''' for c in cats)
catalog=f'''<section id="catalog"><div class="wrap">
<div class="heading"><h2>Каталог</h2><button data-project class="line-link">{bookmark} Мой проект <span data-number>0</span></button></div>
<div class="filters" role="group" aria-label="Порядок разделов по типу объекта">{''.join(f'<button data-filter="{i}">{name}</button>' for i,name in enumerate(['Все объекты','Дом или квартира','Дизайн-проект','Бизнес и HoReCa']))}</div>
<p id="selection-guide" aria-live="polite">Сохраните раздел закладкой или откройте его, чтобы выбрать отдельные предметы.</p>
<div class="gallery">{cards}</div>
<div class="catalog-end"><p>Работаем под заказ. На фотографиях — примеры интерьеров.</p><button class="line-link" data-project>Открыть мой проект {right}</button></div></div></section>'''
def casephoto(path=''):
 return f'<figure class="case-photo"><img loading="lazy" src="{path}assets/cinema.webp" alt="Иллюстрация ряда кресел в кинозале" data-case-image><figcaption>Иллюстрация</figcaption></figure>'
projects=f'''<section id="projects"><div class="wrap split">{casephoto()}<div class="feature">
<p class="location" data-d="caseCity">{data['caseCity']}</p><h2 data-d="caseTitle">{data["caseTitle"]}</h2>
<p data-d="caseText">{data['caseText']}</p><div class="ctas"><a class="line-link" href="projects/cinema.html">Смотреть проект {ne}</a>
<button class="line-link" data-interest="Кресла для кинотеатра">Рассчитать похожий проект</button></div></div></div></section>'''
work=[('Заявка','Расскажите о задаче, городе, сроках и бюджете. Менеджер уточнит детали.'),('Подбор и смета','Сравним предложения фабрик и подготовим смету по позициям.'),('Согласование','Утвердим спецификацию и образцы материалов, подпишем договор.'),('Контроль на фабрике','Проверим готовые изделия и покажем фотографии до отгрузки.'),('Доставка','Соберём покупки с разных фабрик на складе и доставим на объект.')]
draft=(root/'chair.svg').read_text()
steps='<section id="steps"><div class="wrap split"><div><h2>От подбора<br>до доставки</h2>'+draft+'</div><ol class="steps">'+''.join(f'<li><span>0{i}</span><div><h3>{title}</h3><p>{text}</p></div></li>' for i,(title,text) in enumerate(work,1))+'</ol></div></section>'
tour=f'''<section id="tour"><div class="wrap"><img loading="lazy" src="assets/tour.webp" alt="Пример интерьерного шоурума"><div class="feature">
<div><p class="date" data-d="tourDate">{data['tourDate']}</p><h2 data-d="tourTitle">{data['tourTitle']}</h2></div>
<div><p data-d="tourText">{data['tourText']}</p><div class="ctas">{cta('Узнать о туре','data-interest="Тур в Китай"')}<button class="line-link" data-interest="Онлайн-подбор">Подобрать онлайн {ne}</button></div></div></div></div></section>'''
faqs=[('Что нужно для первого расчёта?','Укажите город, тип объекта и контакты. Приложите план, смету или фотографии, если они уже есть. Можно начать с короткого описания.'),('Можно заказать только мебель или свет?','Да. В каталоге можно выбрать одно направление, отдельные позиции или комплектацию всего объекта.'),('Нужно ли ехать в Китай?','Нет. Команда в Гуанчжоу подберёт варианты и согласует образцы дистанционно. Для личного выбора мы также планируем туры на фабрики и в шоурумы.'),('Как вы проверяете качество?','Сверяем готовые изделия с согласованной спецификацией на фабрике. До отгрузки отправляем клиенту фотографии.'),('Сколько стоит доставка и какие сроки?','Сроки зависят от производства, состава заказа и города доставки. После подбора фабрик менеджер уточнит маршрут и включит расходы в смету.')]
faq='<section id="faq"><div class="wrap split"><h2>Частые вопросы</h2><div>'+''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faqs)+'</div></div></section>'
reviews='<section id="reviews" hidden><div class="wrap"><h2>Отзывы клиентов</h2><div class="reviews"></div></div></section>'
social='<section id="social" hidden><div class="wrap"><h2>Следите за нашей работой в Китае</h2><div class="posts"></div><div class="socials"></div></div></section>'
page('index.html','MATERIA — комплектация интерьеров из Китая','Мебель, свет и отделочные материалы напрямую с фабрик Китая для домов, отелей и коммерческих объектов в Казахстане и Кыргызстане.',hero+stats+clients+catalog+steps+projects+(root/'company.html').read_text()+tour+reviews+faq+social)
for i,c in enumerate(cats):
 key=c['id'];title=e(c['title']);d=e(c['description'])
 subcats=''.join(f'<button data-item="{e(x)}" aria-pressed="false"><span>{e(x)}</span><i></i></button>' for x in c['items'])
 nxt=cats[(i+1)%len(cats)]
 detail=f'''<section class="detail wrap"><a href="../index.html#catalog" class="return">{right} Каталог</a>
 <div class="product">
 <div class="photos"><img src="../{c['image']}" data-cat-img="{key}" alt="{title}"><img src="../assets/{key}-detail.webp" alt="{title} в интерьере"><small>Изображения приведены для примера. Подберём варианты под ваш проект.</small></div>
 <div class="description"><p class="eyebrow">Раздел 0{i+1} &nbsp; из &nbsp; 0{len(cats)}</p>
 <h1 data-cat-title="{key}">{title}</h1><p data-description>{d}</p><div class="options">{subcats}</div>
 <div class="ctas">{cta('Весь раздел в проект',f'data-book="{key}"','full-category')}<button data-project class="line-link">Мой проект <span data-number></span></button></div>
 <details open><summary>Что пригодится для расчёта</summary><p data-tips>{e(c["tips"])}</p></details>
 <button class="line-link" data-quote>Получить расчёт {ne}</button></div></div>
 <div class="next-cat"><p class="eyebrow">Следующий раздел</p><a href="{nxt["id"]}.html"><span data-cat-title="{nxt['id']}">{e(nxt['title'])}</span> {right}</a></div></section>'''
 page('catalog/'+key+'.html',title+' из Китая под заказ — MATERIA',c['description'],detail,key,key)
case=f'''<section class="wrap detail"><a class="return" href="../index.html#projects">{right} Реализованные проекты</a>
<div class="product"><div>{casephoto('../')}</div>
<div class="description"><p class="eyebrow location-name" data-d="caseCity">{data['caseCity']}</p><h1 data-d="caseTitle">{data['caseTitle']}</h1>
<p data-d="caseText">{data["caseText"]}</p>
<dl><div><dt>Объект</dt><dd>Кинотеатр</dd></div><div><dt>Задача</dt><dd>Выбрать и поставить кресла для зрительного зала</dd></div>
<div data-optional hidden><dt>Объём</dt><dd data-d="caseVolume"></dd></div><div data-optional hidden><dt>Срок</dt><dd data-d="caseDuration"></dd></div><div data-optional hidden><dt>Экономия</dt><dd data-d="caseSavings"></dd></div>
<div><dt>Услуги</dt><dd>Подбор, закупка и доставка</dd></div><div><dt>Результат</dt><dd>Кресла переданы заказчику в Бишкеке</dd></div></dl>
{cta('Рассчитать похожий проект','data-interest="Кресла для кинотеатра"')}</div></div></section>'''
page('projects/cinema.html',data['caseTitle']+' в Бишкеке — MATERIA',data['caseText'],case,'cinema')
policy=f'''<section class="wrap detail prose"><a class="return" href="index.html">{right} Главная</a><h1>Данные заявки</h1>
<h3>Что сохраняет браузер</h3><p>Тип объекта и выбранные позиции остаются в этом браузере, чтобы вы могли вернуться к проекту. Удалить позиции можно в разделе «Мой проект». Очистка данных сайта удалит сохранённый выбор.</p>
<p>Имя, город, контакт, срок, бюджет и комментарий сохраняются в черновике в пределах текущей вкладки. Приложенный файл доступен только до перезагрузки страницы или перехода на другую страницу.</p>
<h3>Кому передаются данные</h3><p data-transfer>Сайт формирует заявку на вашем устройстве. При скачивании или копировании заявка не передаётся в MATERIA. Если вы используете функцию «Поделиться», вы сами выбираете приложение и получателя.</p>
<p data-privacy-analytics hidden>При вашем согласии Google Analytics получает информацию о действиях на сайте без содержимого формы. Отозвать согласие можно в настройках аналитики внизу страницы.</p>
<div data-contacts></div><button class="line-link" data-project>Мой проект {right}</button></section>'''
page('privacy.html','Данные заявки — MATERIA','Как хранится информация о проекте.',policy)
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join('<url><loc>'+origin+str(p.relative_to(out)).replace('index.html','')+'</loc></url>' for p in sorted([out/'index.html',out/'privacy.html',*out.glob('catalog/*.html'),*out.glob('projects/*.html')]))+'\n</urlset>')
(out/'404.html').write_text(f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Страница не найдена — MATERIA</title>
<link rel="stylesheet" href="{origin}style.css"></head>
<body class="missing"><main class="wrap"><a class="brand" href="{origin}" aria-label="MATERIA">{logo}</a>
<div><p>404</p><h1>Страница не найдена</h1><a class="line-link" href="{origin}">Вернуться на главную {right}</a></div></main></body></html>""")

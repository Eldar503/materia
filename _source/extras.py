"""Supplemental pages, editable copy and translations."""
from html import escape

def extra_pages(page,cta,ne,right,data):
    back=f'<a href="index.html" class="return">{right} Главная</a>'
    title=escape(data["tourTitle"])
    page('tour.html', 'Мебельный тур в Китай — MATERIA', data['tourText'],f'''
<section class="detail wrap itinerary">{back}
<div class="split tour-heading"><h1 data-d="tourTitle">{title}</h1>
<div><p class="date" data-d="tourDate">{escape(data["tourDate"])}</p>
{cta('Узнать о туре','data-interest="Тур в Китай"')}</div></div>
<img class="tour-wide" src="assets/tour.webp" alt="Пример интерьерного шоурума">
<div class="split itinerary-copy"><h2>Программа и условия</h2>
<ol class="steps">
<li><span>01</span><div><h3>Перед поездкой</h3><p>Пришлите план помещения, фотографии и список покупок. Обсудим размеры, материалы и бюджет.</p></div></li>
<li><span>02</span><div><h3>На месте</h3><p data-d="tourPlan">{escape(data["tourPlan"])}</p></div></li>
<li><span>03</span><div><h3>Условия участия</h3><p data-d="tourTerms">{escape(data["tourTerms"])}</p></div></li>
</ol></div>
<div class="split online"><h2>Выбор без поездки</h2><div><p>Сравним предложения фабрик и согласуем образцы дистанционно. Пришлите проект или несколько примеров того, что вам нравится.</p>
<div class="ctas">{cta('Подобрать онлайн','data-interest="Онлайн-подбор"')}</div></div></div></section>''','tour')
    page('contacts.html','Контакты — MATERIA','Офис MATERIA в Гуанчжоу, склады в Фошане и Иу. Заявка на комплектацию интерьера.', f'''
<section class="detail wrap reach">{back}
<div class="split reach-main"><div><h1>Контакты</h1>
<p>Работаем с заказчиками в Казахстане и Кыргызстане. В заявке укажите город объекта, чтобы мы учли доставку.</p>
<div class="contact-list" data-contacts></div>
<div class="ctas">{cta()}<button class="line-link" data-project>Мой проект {right}</button></div></div>
<div class="location-sheet"><h2>Команда в Китае</h2><dl><div><dt>Офис</dt><dd>Гуанчжоу</dd></div><div><dt>Склады</dt><dd>Фошань и Иу</dd></div></dl><a class="line-link" href="index.html#about">О компании {right}</a></div>
</div></section>''')
    page('thanks.html','Статус заявки — MATERIA','Проверка результата отправки заявки на расчёт.',f'''
<section class="detail wrap prose message-page">{back}
<div data-pending><h1>Заявка на расчёт</h1><p>Здесь появится номер после отправки заявки менеджеру. Сохранённые позиции доступны в разделе «Мой проект».</p>
<div class="ctas"><button class="action" data-project>Мой проект {ne}</button></div></div>
<div data-receipt hidden><h1>Заявка принята</h1><p>Номер заявки <strong data-reference></strong></p>
<p>Сохраните номер. Менеджер свяжется с вами по указанному контакту.</p></div></section>''')
    page('404.html','Страница не найдена — MATERIA','Запрошенная страница недоступна.',f'''
<section class="wrap detail prose message-page"><p class="eyebrow">404</p><h1>Страница не найдена</h1>
<div class="ctas"><a class="action" href="index.html">Вернуться на главную {right}</a><a class="line-link" href="index.html#catalog">Смотреть каталог</a></div></section>''')
    page('item.html','Подбор по параметрам — MATERIA','Материалы, размеры, минимальный заказ и сроки производства.',f'''
<section class="detail wrap" data-specification>
<a href="index.html#catalog" class="return" data-up>{right} <span>Каталог</span></a>
<div class="product" hidden>
<div class="item-photo"><img alt=""><p>Изображение для примера</p></div>
<div class="description"><p class="eyebrow" data-group></p><h1></h1><p data-copy></p>
<dl><div><dt>Материалы</dt><dd data-material></dd></div><div><dt>Размеры</dt><dd data-size></dd></div>
<div><dt>Мин. заказ</dt><dd data-minimum>Зависит от фабрики и модели</dd></div>
<div><dt>Срок производства</dt><dd data-period>Уточним на фабрике до заказа</dd></div></dl>
<div class="ctas"><button class="action" data-pick aria-pressed="false"><span>В заявку</span>{ne}</button><button class="line-link" data-quote>Получить расчёт {right}</button></div>
</div></div><div data-unknown class="prose"><h1>Выберите позицию в каталоге</h1></div></section>''')
    page('project.html','Проект — MATERIA','Реализованные проекты MATERIA.',f'''
<section class="wrap detail" data-work><a class="return" href="index.html#projects">{right} Реализованные проекты</a>
<div class="product" hidden><div class="item-photo"><img alt=""></div><div class="description"><p class="eyebrow" data-city-name></p><h1></h1><p data-task></p>
<dl><div><dt>Объём</dt><dd data-volume></dd></div><div><dt>Срок</dt><dd data-duration></dd></div><div><dt>Результат</dt><dd data-result></dd></div></dl>
{cta('Рассчитать похожий проект')}</div></div><div data-unknown class="prose"><h1>Реализованные проекты</h1><a href="index.html#projects" class="line-link">Смотреть проект {right}</a></div></section>''')

# Russian, Kazakh, English. Only requirements to discuss, never fictitious factory specifications.
MATERIALS = {
 'sofas': ('Ткань, наполнение и отделка каркаса','Ширина, глубина и высота посадки'),
 'beds': ('Отделка, обивка и фурнитура','Габариты мебели и свободные проходы'),
 'tables': ('Отделка, опоры и обивка','Габариты и количество мест'),
 'bath': ('Материал, покрытие и цвет','Габариты и расположение выводов воды'),
 'lights': ('Корпус, плафон и покрытие','Габариты, высота и точки крепления'),
 'finishes': ('Основа, фактура и цвет образца','Площадь, формат и толщина')
}
EXTRA={
 'Программа тура':('Сапар бағдарламасы','Tour itinerary'),
 'Программа и условия':('Бағдарлама мен шарттар','Itinerary and terms'),
 'Мебельный тур в Китай — MATERIA':('Қытайға жиһаз таңдауға сапар — MATERIA','Furniture sourcing tour in China — MATERIA'),
 'Перед поездкой':('Сапарға дейін','Before your trip'),
 'Пришлите план помещения, фотографии и список покупок. Обсудим размеры, материалы и бюджет.':('Бөлменің жоспарын, фотосуреттерін және сатып алатын заттар тізімін жіберіңіз. Өлшемдерді, материалдарды және бюджетті талқылаймыз.','Send a floor plan, photos and a shopping list. We’ll discuss measurements, materials and your budget.'),
 'На месте':('Сапар кезінде','In China'),
 'Маршрут составим под ваш проект. На фабриках и в шоурумах можно сравнить мебель, посмотреть отделку и выбрать образцы.':('Бағытты жобаңызға қарай жоспарлаймыз. Фабрикалар мен көрме залдарында жиһазды салыстырып, әрлеу түрлерін көріп, үлгілерді таңдай аласыз.','We’ll plan the route around your project. Compare furniture, see finishes and choose samples at factories and showrooms.'),
 'Условия участия':('Қатысу шарттары','Joining the tour'),
 'Даты поездки, стоимость участия и состав услуг уточняются. Укажите интересующие категории в заявке, чтобы обсудить поездку с менеджером.':('Сапар күндері, қатысу құны мен қызметтер тізімі әлі нақтылануда. Сапарды менеджермен талқылау үшін өтінімде қажет санаттарды көрсетіңіз.','Dates, fees and included services are still being confirmed. Select the categories you’re interested in so the team can discuss the trip with you.'),
 'Выбор без поездки':('Қашықтан таңдау','Choose from home'),
 'Сравним предложения фабрик и согласуем образцы дистанционно. Пришлите проект или несколько примеров того, что вам нравится.':('Фабрикалардың ұсыныстарын салыстырып, үлгілерді қашықтан келісеміз. Жобаңызды немесе ұнаған бірнеше мысалды жіберіңіз.','We can compare factory quotes and agree on samples remotely. Send us your plans or a few examples of what you like.'),
 'Контакты — MATERIA':('Байланыс — MATERIA','Contact — MATERIA'),
 'Офис MATERIA в Гуанчжоу, склады в Фошане и Иу. Заявка на комплектацию интерьера.':('MATERIA кеңсесі Гуанчжоуда, қоймалары Фошань мен Иуда. Интерьерді жабдықтауға өтінім беру.','MATERIA’s Guangzhou office and warehouses in Foshan and Yiwu. Request a sourcing quote.'),
 'Работаем с заказчиками в Казахстане и Кыргызстане. В заявке укажите город объекта, чтобы мы учли доставку.':('Қазақстан мен Қырғызстандағы тапсырыс берушілермен жұмыс істейміз. Жеткізу құнын ескеру үшін өтінімде нысан орналасқан қаланы көрсетіңіз.','We work with clients in Kazakhstan and Kyrgyzstan. Include the city in your request so we can account for delivery.'),
 'Офис':('Кеңсе','Office'),'Склады':('Қоймалар','Warehouses'),'Фошань и Иу':('Фошань мен Иу','Foshan and Yiwu'),
 'Статус заявки — MATERIA':('Өтінім күйі — MATERIA','Request status — MATERIA'),
 'Проверка результата отправки заявки на расчёт.':('Өтінімнің жіберілгенін тексеру.','Check your quote request.'),
 'Здесь появится номер после отправки заявки менеджеру. Сохранённые позиции доступны в разделе «Мой проект».':('Өтінім менеджерге жіберілгеннен кейін нөмірі осында көрсетіледі. Сақталған заттар «Менің жобам» бөлімінде.','Your reference will appear here once your request reaches the team. Find your saved items under My project.'),
 'Заявка принята':('Өтінім қабылданды','Request received'),'Номер заявки':('Өтінім нөмірі','Reference'),
 'Сохраните номер. Менеджер свяжется с вами по указанному контакту.':('Нөмірді сақтаңыз. Менеджер сіз көрсеткен байланыс деректері арқылы хабарласады.','Keep this reference. A member of the team will contact you using the details you provided.'),
 'Страница не найдена — MATERIA':('Бет табылмады — MATERIA','Page not found — MATERIA'),
 'Запрошенная страница недоступна.':('Сұралған бет қолжетімсіз.','This page is unavailable.'),
 'Подбор по параметрам — MATERIA':('Сипаттамалар бойынша таңдау — MATERIA','Item specifications — MATERIA'),
 'Материалы, размеры, минимальный заказ и сроки производства.':('Материалдар, өлшемдер, ең аз тапсырыс көлемі және өндіріс мерзімі.','Materials, dimensions, minimum order and lead time.'),
 'Изображение для примера':('Сурет үлгі ретінде берілген','Illustrative image'),
 'Материалы':('Материалдар','Materials'),'Размеры':('Өлшемдер','Dimensions'),
 'Мин. заказ':('Ең аз тапсырыс','Minimum order'),'Зависит от фабрики и модели':('Фабрика мен үлгіге байланысты','Depends on the factory and model'),
 'Срок производства':('Өндіріс мерзімі','Lead time'),'Уточним на фабрике до заказа':('Тапсырысқа дейін фабрикадан нақтылаймыз','Confirmed with the factory before ordering'),
 'В заявку':('Өтінімге қосу','Add to request'),'Убрать из заявки':('Өтінімнен алып тастау','Remove from request'),
 'Выберите позицию в каталоге':('Каталогтан тауар таңдаңыз','Choose an item from the catalogue'),
 'Проект — MATERIA':('Жоба — MATERIA','Project — MATERIA'),'Реализованные проекты MATERIA.':('MATERIA іске асырған жобалар.','Projects delivered by MATERIA.'),
 'Ткань, наполнение и отделка каркаса':('Мата, толтырма және қаңқаның әрленуі','Fabric, filling and frame finish'),
 'Ширина, глубина и высота посадки':('Орындықтың ені, тереңдігі мен биіктігі','Seat width, depth and height'),
 'Отделка, обивка и фурнитура':('Әрлеу, қаптама және фурнитура','Finishes, upholstery and fittings'),
 'Габариты мебели и свободные проходы':('Жиһаз өлшемдері мен өтуге бос орын','Overall dimensions and clearances'),
 'Отделка, опоры и обивка':('Әрлеу, тіректер және қаптама','Finish, legs and upholstery'),
 'Габариты и количество мест':('Өлшемдері мен орын саны','Overall dimensions and seating capacity'),
 'Материал, покрытие и цвет':('Материал, жабын және түс','Material, coating and colour'),
 'Габариты и расположение выводов воды':('Өлшемдері мен су құбырларының орны','Dimensions and plumbing connections'),
 'Корпус, плафон и покрытие':('Корпус, плафон және жабын','Body, shade and finish'),
 'Габариты, высота и точки крепления':('Өлшемдері, биіктігі мен бекіту нүктелері','Dimensions, height and mounting points'),
 'Основа, фактура и цвет образца':('Негізі, фактурасы мен үлгінің түсі','Base, texture and sample colour'),
 'Площадь, формат и толщина':('Ауданы, пішімі және қалыңдығы','Area, format and thickness'),
 'Разрешить аналитику':('Аналитикаға рұқсат беру','Allow analytics'),
 'Telegram-бот':('Telegram-бот','Telegram bot'),
 'При вашем согласии Google Analytics и Яндекс Метрика могут получать события на сайте без содержимого формы. Отозвать согласие можно в настройках аналитики внизу страницы.':('Келісіміңізбен Google Analytics және Яндекс Метрика сайттағы әрекеттер туралы мәліметтерді ала алады. Өтінім мазмұны жіберілмейді. Келісімді беттің төменгі жағында қайтарып алуға болады.','With your permission, Google Analytics and Yandex Metrica may receive site events without your form entries. Withdraw permission at the bottom of the page.'),
}

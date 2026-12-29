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

# Individual sourcing prompts and dimensions for item cards.
EXTRA.update({
    'Укажите длину дивана, число мест и материал обивки. Для угловой модели отметьте угол на плане.': ('Диванның ұзындығын, орын санын және қаптама материалын жазыңыз. Бұрыштық диванды жоспарда белгілеңіз.', 'Share the sofa length, seat count and upholstery material. For a corner sofa, mark the corner on your plan.'),
    'Укажите ширину кресла и глубину сиденья. Можно приложить фото кресла, в котором вам удобно.': ('Креслоның ені мен отырғыштың тереңдігін көрсетіңіз. Өзіңізге ыңғайлы креслоның суретін қоса аласыз.', 'Give the armchair width and seat depth. A photo of a chair you find comfortable also helps.'),
    'Пришлите схему расстановки модулей с размерами. Отметьте, где нужны спинки и подлокотники.': ('Модульдердің орналасу сызбасын өлшемдерімен жіберіңіз. Арқалық пен шынтақша қажет жерлерді белгілеңіз.', 'Send a layout with module dimensions. Mark where you’d like backrests and armrests.'),
    'На плане лобби отметьте проходы и зоны ожидания. Сколько мест нужно в каждой зоне?': ('Холл жоспарында өткелдер мен күту аймақтарын белгілеңіз. Әр аймаққа қанша орын қажет?', 'Mark walkways and waiting areas on the lobby plan. How many seats does each area need?'),
    'Сколько человек будет за столом? Укажите размеры обеденной зоны и желаемую форму стола.': ('Үстел басына қанша адам отырады? Ас ішетін жердің өлшемдерін және үстелдің қалаған пішінін жазыңыз.', 'How many people should the table seat? Share the dining area dimensions and preferred table shape.'),
    'Укажите количество стульев, высоту сиденья и материал обивки. Нужны ли подлокотники?': ('Орындық санын, отырғыш биіктігін және қаптама материалын көрсетіңіз. Шынтақша қажет пе?', 'Specify the number of chairs, seat height and upholstery material. Do you need armrests?'),
    'Укажите длину и ширину столешницы или её диаметр, если стол круглый. Какой материал предпочитаете?': ('Үстел бетінің ұзындығы мен енін, ал дөңгелек болса, диаметрін жазыңыз. Қандай материалды қалайсыз?', 'Give the tabletop length and width, or the diameter for a round table. Which material do you prefer?'),
    'Пришлите план зала с размерами столов и шириной проходов. Укажите число мест за каждым столом.': ('Зал жоспарында үстел өлшемдерін, өткелдердің енін және әр үстелдегі орын санын көрсетіңіз.', 'Send a floor plan showing table sizes, aisle widths and the number of seats at each table.'),
    'Укажите размер матраса и высоту изголовья. Если рядом есть розетки, отметьте их на чертеже.': ('Матрастың өлшемін және кереует басының биіктігін жазыңыз. Маңайдағы розеткаларды сызбада белгілеңіз.', 'Specify the mattress size and headboard height. Mark any nearby outlets on the drawing.'),
    'Укажите высоту, ширину и глубину шкафа. Вам нужны распашные или раздвижные двери?': ('Шкафтың биіктігін, енін және тереңдігін көрсетіңіз. Қай есік ыңғайлы, ашпалы ма, әлде жылжымалы ма?', 'Share the wardrobe height, width and depth. Would you like hinged or sliding doors?'),
    'Приложите план гардеробной с размерами стен и проёмов. Отметьте места для полок, штанг и ящиков.': ('Гардероб жоспарында қабырға мен ойық өлшемдерін, сөре, киім ілгіш және тартпа орындарын көрсетіңіз.', 'Send a closet plan with wall and opening dimensions. Mark where you need shelves, rails and drawers.'),
    'Для каждой категории номеров укажите их количество, размеры кроватей и список мебели на один номер.': ('Әр санат бойынша нөмірлер санын, кереует өлшемдерін және бір нөмірге қажет жиһаз тізімін беріңіз.', 'For each room type, list the room count, bed sizes and furniture needed per room.'),
    'Укажите высоту потолка и размеры комнаты. Если люстра будет над столом, добавьте длину стола.': ('Төбенің биіктігі мен бөлменің өлшемдерін жазыңыз. Люстраны үстел үстіне ілсеңіз, оның ұзындығын қосыңыз.', 'Share the ceiling height and room dimensions. For a chandelier over a table, add the table length.'),
    'На какой высоте хотите повесить бра? Отметьте на фото стены, где выведен провод.': ('Шамды қандай биіктікке ілгіңіз келеді? Қабырға суретінде сым шығатын жерді белгілеңіз.', 'How high should the sconce sit? Mark where the wire comes out on a photo of the wall.'),
    'Что хотите подсветить? Пришлите фото этой зоны с размерами и пример желаемого освещения.': ('Нені жарықтандырғыңыз келеді? Сол жердің өлшемдерін, фотосын және ұнаған жарық үлгісін жіберіңіз.', 'What would you like to highlight? Send a photo, the dimensions of the area and a lighting reference.'),
    'Укажите площадь пола в каждой комнате и тип покрытия. Будет ли пол с подогревом?': ('Әр бөлменің еден ауданын және жабын түрін жазыңыз. Еден жылытыла ма?', 'List the floor area of each room, your preferred flooring and whether you have underfloor heating.'),
    'Для каждой двери нужны ширина и высота проёма, толщина стены и направление открывания.': ('Әр есік ойығының ені мен биіктігін, қабырға қалыңдығын және есіктің қай жаққа ашылатынын көрсетіңіз.', 'For each door, give the opening width and height, wall thickness and which way the door should open.'),
    'Сколько м² плитки нужно для стен и пола по отдельности? Добавьте желаемый размер плитки.': ('Қабырға мен еденге қанша м² тақташа керек екенін бөлек жазыңыз. Қалаған өлшемін де көрсетіңіз.', 'Give the wall and floor areas separately in m² and tell us which tile size you prefer.'),
    'Пришлите размеры каждой стены. На схеме отметьте окна, двери и розетки.': ('Әр қабырғаның өлшемдерін жіберіңіз. Сызбада терезелерді, есіктерді және розеткаларды белгілеңіз.', 'Send the dimensions of each wall. Mark windows, doors and sockets on a sketch.'),
    'Где планируете использовать камень? Укажите размеры и толщину деталей, отметьте вырезы на чертеже.': ('Тасты қай жерде қолданасыз? Әр бөлшектің өлшемі мен қалыңдығын жазып, сызбада ойықтарды белгілеңіз.', 'Where will the stone go? Give the size and thickness of each piece and mark cutouts on a drawing.'),
    'Ванна будет у стены или отдельно? Укажите доступную длину и ширину, отметьте место слива.': ('Ванна қабырғаға тіреліп тұра ма, әлде бөлек пе? Орынның ұзындығы мен енін, су ағызатын жерді көрсетіңіз.', 'Will the tub sit against a wall or stand alone? Give the available length and width and mark the drain.'),
    'Уточните ширину и глубину тумбы. Раковина будет накладной, врезной или подвесной?': ('Тумбаның ені мен тереңдігін көрсетіңіз. Қолжуғыш үстіне қойыла ма, кіріктіріле ме, әлде қабырғаға іліне ме?', 'Share the vanity width and depth. Will the sink sit on top, be inset or hang on the wall?'),
    'Куда крепится смеситель? Укажите число монтажных отверстий и расстояние между их центрами.': ('Су араластырғыш қайда бекітіледі? Бекіту тесіктерінің санын және орталықтарының арақашықтығын жазыңыз.', 'Where will the faucet be mounted? Give the number of mounting holes and the spacing between their centers.'),
    'Фасады, корпус и фурнитура': ('Қасбеттер, корпус және фурнитура', 'Fronts, frames and hardware'),
    'Высота, ширина и глубина секций': ('Бөлімдердің биіктігі, ені және тереңдігі', 'Section height, width and depth'),
    'Столешница и основание': ('Үстел беті мен тұғыры', 'Tabletop and base'),
    'Форма, ширина, длина и высота': ('Пішіні, ені, ұзындығы және биіктігі', 'Shape, width, length and height'),
    'Каркас и обивка': ('Қаңқа және қаптама', 'Frame and upholstery'),
    'Ширина, глубина и высота сиденья': ('Отырғыштың ені, тереңдігі және биіктігі', 'Seat width, depth and height'),
    'Полотно, покрытие и фурнитура': ('Есік тақтасы, жабыны және фурнитурасы', 'Door leaf, finish and hardware'),
    'Ширина и высота проёма, толщина стены': ('Ойықтың ені мен биіктігі, қабырға қалыңдығы', 'Opening width and height, wall thickness'),
    'Корпус и покрытие': ('Корпус пен жабын', 'Body and finish'),
    'Высота и длина излива': ('Шүмектің биіктігі мен ұзындығы', 'Spout height and reach'),
    'Площадь и число посадочных мест': ('Ауданы мен орын саны', 'Floor area and seat count'),
})

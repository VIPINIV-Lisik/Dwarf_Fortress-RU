from common import *
def apply(t):
    t.lines("""
Select a game type to begin!|Выберите режим игры
Adventurer|Приключения
adventurer|искатель приключений
adventurers|искатели приключений
Adventure|Приключения
Adventure mode|Режим приключений
Adventure awaits|Время приключений!
Adventure awaits!  The party:|В путь! Состав отряда
Go!|В путь!
Adventure Move|Передвижение
Background|Биография
Randomize background|Случайная биография
Accept background|Принять биографию
Adventurer, choose your destiny!|Выберите судьбу своего героя
Chosen|Избранник
Ordinary|Странник
Include tutorial|Пройти обучение
Interactive tutorial|Обучение
Normal difficulty|Обычно
Back to difficulty selection|Назад к выбору сложности
(wipes any character data!)|(Все изменения пропадут!)
(Any unretired characters in your party will be unaffected.)|(На героев, вернувшихся в отряд, это не повлияет.)
Difficulty only affects starting skills and equipment.|Сложность влияет лишь на начальные навыки и снаряжение.
Chosen mode is only available in worlds with developed religions.  There are no temples available.  Try an older world.|Для пути избранника нужен храм. В этом мире храмов ещё нет. Выберите мир постарше.
For the most direction.  You'll have a supernatural parent or patron who is always involved.|Вас ведёт по жизни божественный родитель или покровитель.
For adventure.  Information and followers are easier to obtain, and a compass guides you.|Проще узнать новости и найти спутников. Компас укажет путь.
For the most freedom.  All features are accessible but you'll receive no direction.|Полная свобода. Вам доступно всё. Куда идти, решаете сами.
You are a newly-minted |Вы только что вступили в должность. Вы — 
 of the great | на службе у правителя по имени 
Welcome adventurer!|Добро пожаловать, странник!
You can also unretire characters directly if they are still alive.  |Можно вернуться к игре за прежних героев, если они ещё живы.  
Retirement|Отставка
Retire at this location (or rest a while)|Осесть здесь или немного отдохнуть
Retire the fortress (for the time being)|На время оставить крепость
Abandon the fortress to ruin|Бросить крепость на произвол судьбы
Abandon|Бросить
Delayed repeat|Повтор с паузой
Your fortress has settled into the rhythm of day-to-day living, beyond your meticulous concern.|Жизнь в крепости вошла в привычную колею. Теперь жители управятся и без вашей опеки.
Quit|Выход
Portable mode|Переносной режим
Portable |Локально. 
Active save|Текущая игра
Range: |Допустимо от 
Finalizing creatures...|Завершаем создание существ...
Finalizing languages...|Завершаем создание языков...
Advancing sites|Развитие поселений
Historical figure marriages|Свадьбы исторических личностей
Choose origin civilization|Родная цивилизация
Find embark location|Поиск места
Aquifer (Light)|Слабый водонос
Aquifer (Heavy)|Мощный водонос
Handling light aquifers|Слабые водоносные слои
Heavy aquifer|Мощный водоносный слой
You have selected an area with a heavy aquifer.|Здесь залегает мощный водоносный слой.
You have selected an area with a light aquifer.|Здесь залегает слабый водоносный слой.
Savagery|Дикость
Rain|Осадки
Drainage|Дренаж
Light combat|Лёгкая схватка
Heavy combat|Жаркий бой
On your own!|Выбор места вручную
Click the map to zoom in and choose your embark location.|Нажмите на карту, чтобы приблизить её и выбрать место для крепости.
To recenter, press |Чтобы сдвинуть карту, нажмите 
Autosave the game after embark|Автосохранение после высадки
Confirmation window for all embarks|Всегда подтверждать высадку
Prepare carefully embark confirmation|Подтверждать высадку после ручной подготовки
Enable temperature|Расчёт температуры
Enable weather|Погода
Enable cave-ins|Обвалы
Graphical FPS cap (default 50)|Частота кадров (по умолчанию 50)
Game frames-per-second cap (default 100)|Скорость игры в тактах в секунду (по умолчанию 100)
Maximum interface percentage (not counting minimap/elevation)|Ширина интерфейса без мини-карты и шкалы высот, %
Change it to [SOUND:YES] for audio.|Чтобы включить звук, задайте [SOUND:YES].
Check data/init/init_default.txt and prefs/init.txt for [SOUND:NO] or similar.|Проверьте настройку [SOUND:NO] в data/init/init_default.txt и prefs/init.txt.
Created By|Создатели игры
This version of DF uses SDL: Simple DirectMedia Layer,|Игра использует SDL (Simple DirectMedia Layer),
See the SDL folder for license information.|Условия лицензии находятся в папке SDL.
Artwork|Художники
Audio Director|Звукорежиссёр
Music By|Музыка
Lead Audio Programmer|Ведущий программист звука
Lead Sound Designer|Ведущий звукорежиссёр
Welcome to Dwarf Fortress|Добро пожаловать в Dwarf Fortress
The game is open-ended and you can do whatever you choose.  If you'd like a goal, try to join a village hearth and improve your reputation.|В Dwarf Fortress вы сами выбираете свой путь. Для начала можно примкнуть к сельской общине и заслужить уважение соседей.
The game is open-ended and you can do whatever you choose.  If you'd like a goal, try to become a barony, then a Mountainhome.|В Dwarf Fortress вы сами ставите себе цели. Попробуйте превратить поселение в баронство, а затем основать Горную обитель.
The game is open-ended and you can do whatever you choose.  If you'd like a goal, try to join a village hearth and improve your reputation. |В Dwarf Fortress вы сами выбираете свой путь. Для начала можно примкнуть к сельской общине и заслужить уважение соседей. 
The game is open-ended and you can do whatever you choose.  If you'd like a goal, try to become a barony, then a Mountainhome. |В Dwarf Fortress вы сами ставите себе цели. Попробуйте превратить поселение в баронство, а затем основать Горную обитель. 
based on the [C:3:0:1]Leadership[C:7:0:0] skill and the [C:2:0:1]Social Awareness[C:7:0:0] attribute.|зависит от навыка [C:3:0:1]лидерства[C:7:0:0] и [C:2:0:1]умения понимать других[C:7:0:0].
] or [C:2:0:1]roll the mouse wheel[C:7:0:0].  Hold shift to move faster.|] или [C:2:0:1]вращайте колёсико мыши[C:7:0:0]. Чтобы двигаться быстрее, удерживайте Shift.
Before you begin your travels, we'll familiarize you with the basic controls.|Перед дорогой освоим основы управления.
Your view is focused on one elevation at a time.  To move the camera around, hold the middle mouse button and drag the view.|Камера показывает один уровень за раз. Чтобы сдвинуть её, зажмите колёсико мыши и ведите мышь в нужную сторону.
Your view is focused on one elevation at a time.  To move the camera around, press |Камера показывает один уровень за раз. Чтобы сдвинуть её, нажмите 
To change the camera's elevation, [C:2:0:1]roll the mouse wheel[C:7:0:0].|Чтобы сменить уровень, [C:2:0:1]прокрутите колёсико мыши[C:7:0:0].
To change the camera's elevation, press |Чтобы сменить уровень, нажмите 
When your view is in the air above other tiles, you can usually see them below.  If you are indoors or in a cavern, your view might be blocked by the ceiling.|С высоты обычно видно, что внизу. В помещении или пещере обзор может закрывать потолок.
When your view is in the air above other tiles, you can see them below, but you can only interact with objects in your current elevation.|С высоты видно, что внизу. Взаимодействовать с предметами можно лишь на текущем уровне.
Move the camera up|Поднимите камеру
Move the camera down|Опустите камеру
Move the camera|Сдвиньте камеру
You've finally got your equipment together, such as it is.  Now it's time for action and adventure!  |Ну вот, вы собрали всё, что удалось раздобыть. Пора в путь!  
  A foolhardy soul might try to rescue the |  Если хватит отваги, попробуйте спасти 
  Perhaps some of your friends here can remind you.|  Может, кто-нибудь из местных друзей вам напомнит.
  Perhaps some of your friends here have ideas.|  Спросите у друзей. Вдруг они что-нибудь подскажут?
Export XML|Экспорт XML
Chronicles by age|Летописи по эпохам
Never Married|Браков не было
No Children|Детей нет
, *** Original Line|, *** Начало династии
, *** New Line|, *** Новая династия
Worshipped |Прежнее божество — 
Worships |Божество — 
Worship List|Почитаемые божества
Parent Civ: |Цивилизация: 
 of them| из них
 -- Ages|. Возраст
 at death| на момент смерти
 (b.| (род. 
 d. | ум. 
 List| — правители
Sieger Mill|Мельница Зигера
*Trained*|*Обучен*
willpower|сила воли
kinesthetic sense|координация движений
Kinesthetic Sense|Координация
""")
    # Keep controls and syntax intact; support the actual line chunks from narrow UI columns.
    t.lines("""
N/A|Любое
d. *|ум. *
b. *|род. *
* event|* соб.
* events|* соб.
* событие|* соб.
* событиеs|* соб.
* события|* соб.
* событий|* соб.
From *|Родина — *
Выбрать дварф|Выбрать дварфа
Выбрать эльф|Выбрать эльфа
Выбрать гоблин|Выбрать гоблина
Выбрать человек|Выбрать человека
Выбрать кобольд|Выбрать кобольда
Выбрать Дварф|Выбрать дварфа
Выбрать Человек|Выбрать человека
Выбрать Гоблин|Выбрать гоблина
Выбрать Эльф|Выбрать эльфа
мужского пола дварф|дварф
женского пола дварф|дварфийка
мужского пола человек|мужчина
женского пола человек|женщина
мужского пола эльф|эльф
женского пола эльф|эльфийка
мужского пола гоблин|гоблин
женского пола гоблин|гоблинка
Dark fortress|Тёмная крепость
dark fortress|тёмная крепость
тёмный крепость|тёмная крепость
Дварфийский крепость|Дварфийская крепость
дварфийский крепость|дварфийская крепость
Above average *|Выше нормы — *
Below average *|Ниже нормы — *
Mwheel up|Колесо вверх
Mwheel down|Колесо вниз
Leftbracket|[
Rightbracket|]
Equals|=
Minus|-
Numpad Enter|Enter (цифр.)
Ctrl+Mwheel up|Ctrl+колесо вверх
Ctrl+Mwheel down|Ctrl+колесо вниз
Alt+Equals|Alt+=
Alt+Minus|Alt+-
Shift+Numpad Enter|Shift+Enter (цифр.)
""",'ui')
    for en,ru in [('From ','Родина — '),('  You are a','  Ваша вера —'),('You are a ','Вы — '),('N/A','Любое'),('male ','(м.) '),('female ','(ж.) '),(' event',' соб.'),(' events',' соб.'),('d. ','ум. '),('b. ','род. ')]:t.term(en,ru)
    # The origin buttons are pre-wrapped to 15 columns, sometimes retaining a space.
    for a,b in [
        ('Chosen mode is|only available|in worlds with|developed|religions.|There are no|temples|available.  Try|an older world.',
         'Избраннику|нужен мир,|в котором уже|развиты|религии.|Здесь нет|храмов.|Выберите мир|постарше.'),
        ('For the most|freedom.  All|features are|accessible but|you\'ll receive|no direction.',
         'Вам доступно|всё. Куда идти|и чем заняться,|решаете сами.|Подсказок о|цели не будет.'),
        ('Difficulty only|affects|starting skills|and equipment.',
         'Сложность|влияет на|навыки и вещи|в начале игры.')]:
        for en,ru in zip(a.split('|'),b.split('|')):
            for suffix in ('',' ','  '):
                t.term(en+suffix,ru+suffix,'ui')
    for c,trans in [('N','С'),('S','Ю'),('W','З'),('E','В')]:
        for x in ('','N','S','E','W'):
            for y in ('','N','S','E','W'):
                k=x+y+c
                if k in ['NNW','NNE','WNW','WSW','ENE','ESE','SSW','SSE','NE','NW','SE','SW']:
                    t.term(k,k.translate(str.maketrans('NSEW','СЮВЗ')),'ui')
    # Preserve the credit names, legal strings, copyrights and marker format.
    c=read(t.original/'data/credits.txt')
    credit={
    '*Created By':'*Авторы игры','*Artwork':'*Художники','*Audio Director':'*Звукорежиссёр','*Music By':'*Музыка',
    '*Lead Audio Programmer':'*Ведущий программист звука','*Lead Sound Designer':'*Ведущий звукорежиссёр',
    '*Programmer':'*Программирование','*Captain':'*Руководство','*Commmunications':'*Связи с общественностью','*Illustrator':'*Иллюстрации','*Trailers':'*Трейлеры','*Initial Playtesting':'*Первые испытания игры',
    '*Lots of HTML/IT stuff':'*Сайт и техническая поддержка','*First Mac port':'*Первая версия для Mac','*SDL port, additional changes':'*Переход на SDL и другие доработки','*OpenGL upgrade to this millenium, additional changes':'*Обновление OpenGL и другие доработки','*Additional changes for the SDL Port':'*Доработка версии для SDL','*DF 2010 Playtesting':'*Тестирование версии 2010 года','*Bug Tracker Managers':'*Ведение журнала ошибок','*Premium DF Playtesting':'*Тестирование графической версии','*UX Advisor':'*Консультации по интерфейсу','*Special Thanks':'*Особая благодарность',
    'Thank you to all of our supporters over the years,':'Спасибо всем, кто поддерживал нас все эти годы,',
    'and everybody who has helped out on the forum and':'помогал на форуме и за его пределами.',
    'elsewhere to keep the project afloat these two':'Благодаря вам проект живёт',
    'decades.':'вот уже два десятилетия.'}
    t.updatefile('data/credits.txt','\n'.join(credit.get(l,l) for l in c.split('\n')))

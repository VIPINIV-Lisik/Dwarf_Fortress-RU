"""Fortress Mode. Keep the native labels and the announcement history in sync."""
import re
from common import to_tsv


# Indices in the pinned 53.18 exe_dict, including the short fragments DF
# uses to compose a visitor's reason for coming and a caravan's assessment.
LABELS = {
    832: 'Искажённые до неузнаваемости твари, легион ночи. Какая ещё надежда у нас осталась?',
    833: ', труппа артистов, прибывает в крепость.',
    834: ', труппа артистов, гостит в крепости.',
    835: ' — древний и ужасный демон, сбежавший из Преисподней ещё до начала времён',
    836: ' — талантливый полководец',
    837: ' — опытный полководец',
    838: ' — способный полководец',
    842: 'Силы тьмы у наших ворот! Они требуют переговоров!',
    843: 'Враг готовится осадить крепость и предлагает переговоры!',
    844: 'В ваши земли вступило войско. Оно предлагает переговоры.',
    846: 'Враг осадил крепость!',
    847: 'В наши земли вторглась армия!',
    1539: 'Бывший заключённый',
    1543: 'Отменить строительство',
    1545: 'Возобновить стройку',
    1546: 'Строительство не ведётся.',
    1548: 'Строительство почти завершено.',
    1551: 'В очереди на постройку...',
    1553: 'Отменить снос',
    1554: 'Снос не начат.',
    1556: 'Подлежит сносу',
    1559: '"Мне нужно ',
    1561: 'вещи... кое-какие вещи',
    1562: '"Оставьте меня. Мне нужно... ',
    1563: '"Да. Мне нужно ',
    1564: 'мрачно молчит',
    1565: 'работает с пугающей яростью!',
    1566: 'работает, погрузившись в мрачные думы...',
    1567: 'работает втайне от всех...',
    1568: 'без конца бормочет',
    1572: 'Разобрать постройку',
    1574: 'кожа... шкуры',
    1576: 'самоцветы... блеск',
    1578: 'камень... скала',
    1579: 'неогранённые... цветные',
    1580: 'необработанное... хрустальное',
    1581: 'необработанное... прозрачное',
    1582: 'необработанное... зелёное',
    1586: 'кости... да',
    1589: 'стопка выделанных шкур',
    1597: 'стекло и горящие поленья',
    1630: 'Колодец исправен.',
    1634: 'Заказ можно закрепить за этой мастерской.',
    1709: 'Болтов рядом в резерве отрядов — ',
    1717: 'Сейчас никто не торгует.',
    1741: 'Нужная приманка: ',
    1747: 'выступать',
    1748: 'отдохнуть',
    1749: 'учиться',
    1750: 'помолиться',
    1751: 'Цель визита — ',
    1752: 'Гость собирается уходить.',
    1762: ' — отличное место, чтобы выпить.',
    1764: 'отправился в путь из любопытства.',
    1765: ' — подходящее место для молитвы.',
    1767: 'слышал, что здесь можно испытать судьбу.',
    1768: 'слышал, что в здешних краях водятся чудовища.',
    1769: 'расспросить местных жителей',
    1770: 'найти убежище',
    1771: 'провести переговоры',
    1772: 'найти работу учёного',
    1773: 'наняться на военную службу',
    1774: 'найти работу артиста',
    1775: 'охотиться на чудовищ',
    1776: 'Вы узнаете о госте больше после его беседы с кем-нибудь из местных.',
    1779: ' — безопасное место для ночлега.',
    1780: 'считает, что ',
    1781: ' — место, где можно найти постоянную работу.',
    1782: ' — хорошее пристанище для наёмника.',
    1783: ' — место, где можно надолго посвятить себя науке.',
    1784: ' — отличное место для исследований.',
    1785: ' — место, где можно выступать перед публикой.',
    1786: ' — место, где можно повеселиться.',
    1787: ' — место, где можно полюбоваться прекрасными зданиями.',
    12281: 'Найти пациента для осмотра',
    12282: 'Найти пациента, которого нужно перенести',
    12283: 'Найти пациента, которому нужен костыль',
    12284: 'Найти пациента, которому нужна шина',
    12285: 'Найти пациента для перевязки',
    12286: 'Найти пациента, которому нужно наложить швы',
    12302: 'Поймать животное для клетки',
    12343: 'Занять позицию с отрядом',
    12350: 'Найти учебные боеприпасы',
    12379: 'В мрачном порыве искать мастерскую',
    12381: 'В порыве вдохновения занять мастерскую',
    12382: 'В порыве вдохновения занять стеклоплавильню',
    12384: 'В зловещем порыве искать жертву',
    12419: 'Найти кабинет для проверки заказов',
    12452: 'Найти постройку, где нужны боеприпасы',
    12455: 'Оставить добычу на бойне',
    12490: 'Найти переносную лестницу',
    12491: 'Найти лестницу для подъёма',
    12495: 'Играть в выдуманную игру',
    14504: 'Кто-то спустил существо с цепи!',
    14509: 'Идёт разгрузка дани. Доступен отчёт.',
    20427: 'Повозки не смогли добраться до крепости и проехали мимо.',
    20428: 'торговцы настроены благожелательно.',
    20429: 'торговцы очень довольны.',
    20430: 'торговцы едва готовы иметь с нами дело.',
    20431: 'торговцы крайне недовольны.',
    20448: 'Больше никто и не подумал идти в эту мрачную, проклятую западню.',
    20449: 'Остальные побоялись идти в эту злосчастную крепость.',
    20450: 'Остальные побоялись идти в эту безрадостную крепость.',
    20451: 'Остальные отказались идти в столь опасную и безрадостную крепость.',
    20454: 'Остальные отказались идти в столь опасную и злосчастную крепость.',
    20455: 'Больше никто и не подумал идти в эту проклятую гиблую дыру.',
    20459: 'В этом сезоне никто и не думал идти в эту мрачную, проклятую западню.',
    20460: 'Остальные отказались идти в столь опасную крепость.',
    20461: 'Больше никто не решился идти в эту проклятую западню.',
    20462: 'В этом сезоне никто и не думал идти в эту проклятую гиблую дыру.',
    20464: 'Остальные отказались идти в эту безрадостную крепость.',
    20465: 'Больше никто и не думал идти в такое гиблое место.',
    20466: 'В этом сезоне никто и не думал идти в такое гиблое место.',
    20467: 'Остальные не рискнули отправиться в путь.',
    20468: 'В этом сезоне никто и не думал идти в эту проклятую западню.',
    20476: 'Правитель прибыл со всей свитой. Ваша крепость стала столицей! Если удача не отвернётся от вас, упорным трудом вы ещё впишете в легенды историю настоящей Горной обители.',
    20478: 'В конце концов, что нам горстка назойливых демонов?',
    20479: 'И почему бы не копнуть ещё глубже?!',
    20480: 'Сами боги велят копать ещё глубже!',
    20481: 'Глубже. Мы должны копать глубже.',
    20482: 'Эта легенда не закончится, пока мы не добудем все сокровища Преисподней до последнего!',
    20484: 'Поздравляем! Вы вправе гордиться собой. За новыми испытаниями отправляйтесь в мир с самыми глубокими ярусами пещер.',
    20485: 'Срок действия указа истёк.',
    20491: '  Однако ',
    20492: 'торговцы в восторге.',
    20493: 'торговцы в полном восторге!',
    20494: 'Место прибытия повозок',
    23616: 'Какой ужас! В глубинах демоны!',
    23617: 'Дикие звери ополчились на нас! Будь проклят этот край!',
    23618: 'Засада! Гоните их прочь!',
    23619: 'Похититель! Защитите детей!',
    23620: 'Обитатели пещер! Гоните их обратно во тьму!',
    23621: 'Вор! Не дайте негодяю добраться до сокровищ!',
    23622: 'Чужаки! Прогоните их!',
    23623: 'Засада! Будь они прокляты!',
    23625: 'Засада! Вот же подлые крысы!',
    23626: 'Засада! Будь прокляты все эти друзья природы!',
}


# {X} is a speaker or a named citizen. {A} and {B} can also be possessions,
# animals, occupations, names of places or an organization.
EVENTS = """
{X} has been appointed to the position of {A}.|{X} получает назначение на должность «{A}».
{X} has been elected to the position of {A}.|{X} побеждает на выборах на должность «{A}».
{X} has been elected {A}.|По итогам выборов {X} занимает должность «{A}».
{X} has been re-elected.|{X} вновь побеждает на выборах.
{X} has claimed the position of {A}.|{X} занимает должность «{A}».
After a polite discussion with a local rival, {X} has claimed the position of {A}.|После любезной беседы с соперником {X} занимает должность «{A}».
After a polite discussion with local rivals, {X} has claimed the position of {A}.|После любезной беседы с соперниками {X} занимает должность «{A}».
{X} has ended a mandate.|{X} отменяет указ.
{X} has been missing for a week.|Уже неделю никто не знает, где {X}.
{X} has been taken by a fey mood!|{X} в порыве таинственного вдохновения!
{X} has begun a mysterious construction!|{X} начинает мастерить что-то загадочное!
{X} has begun a mysterious construction.|{X} начинает мастерить что-то загадочное.
{X} has gone stark raving mad!|{X} окончательно лишается рассудка!
{X} has gone berserk!|{X} впадает в бешенство!
{X} has been stricken by melancholy!|{X} впадает в тоску!
{X} has bestowed the name {A} upon a {B}.|{X} даёт предмету «{B}» имя «{A}».
{X} has bestowed the name {A} upon an {B}.|{X} даёт предмету «{B}» имя «{A}».
{X} has bestowed the name {A} upon the {B}.|{X} даёт предмету «{B}» имя «{A}».
{X} improved a {A} masterfully!|{X} мастерски улучшает предмет «{A}»!
{X} improved an {A} masterfully!|{X} мастерски улучшает предмет «{A}»!
{X} improved the {A} masterfully!|{X} мастерски улучшает предмет «{A}»!
{X} has given birth to {A}.|{X} приносит потомство — {A}.
{X} has grown to become a {A}.|{X} вырастает. Теперь это {A}.
{X} has grown to become an {A}.|{X} вырастает. Теперь это {A}.
{X} has grown to become {A}.|{X} вырастает. Теперь это {A}.
{X} has been found dead.|Найдено тело — {X}.
{X} has been found dead, completely drained of blood!|Найдено обескровленное тело — {X}!
{X} has been found dead, frozen.|Найдена жертва холода — {X}.
{X} has been found dead, badly crushed.|Найдено раздавленное тело — {X}.
{X} has been found dead, contorted in fear!|Найдено тело — {X}. Лицо искажено ужасом!
{X} has been found dead, drowned.|Найдена жертва утопления — {X}.
{X} has been found dead, badly burned.|Найдено обгоревшее тело — {X}.
{X} has been found dead, dehydrated.|Найдена жертва жажды — {X}.
{X} has been put to rest.|{X} обретает покой.
{X} has drifted nearby!|Поблизости бродит {X}!
{X} has been spotted sneaking around!|Кто-то крадётся поблизости! Это {X}!
{X} has returned.|{X} возвращается в крепость.
{X} and others have returned.|{X} и остальные возвращаются в крепость.
{X} have returned.|{X} возвращаются в крепость.
{X} has brought back a few rumors.|{X} приносит свежие слухи.
{X} has brought back a rumor from abroad.|{X} приносит весть из дальних стран.
{X} has brought back many tales from beyond {A}.|{X} привозит множество историй из дальних земель за пределами {A:gen}.
{X} has arrived.|В крепость прибывает {X}.
{X} is visiting.|В крепости гостит {X}.
{A}, the performance troupe, has arrived.|В крепость прибыла труппа «{A}».
{A}, a performance troupe, is visiting.|В крепости гостит труппа «{A}».
{X} bids you farewell!|{X} прощается с вами!
The merchants from {A} will be leaving soon.|Торговцы из {A:gen} скоро отправятся в путь.
The merchants from {A} have embarked on their journey.|Торговцы из {A:gen} отправились в обратный путь.
The annual tribute from {A} has arrived.|Прибыла ежегодная дань из {A:gen}.
The annual tribute from {A} is a welcome sight.|Как приятно видеть ежегодную дань из {A:gen}!
Although it is a grim reminder of the winter hardships to come, the supply caravan from {A} is a welcome sight.|Караван с припасами из {A:gen} радует глаз, хоть и напоминает о тяготах грядущей зимы.
The army is commanded by {X}.|Войском командует {X}.
The priesthood of {A} is ready to be recognized (from the temple's location menu.) This will satisfy the agreement.|Чтобы выполнить соглашение, признайте духовенство «{A}» в меню храма.
The residency petition of {A} has been ignored.|Прошение о праве на проживание осталось без ответа. Заявитель — {A}.
The citizenship petition of {A} has been ignored.|Прошение о гражданстве осталось без ответа. Заявитель — {A}.
The guildhall petition by {A} has been ignored.|Прошение гильдии «{A}» о собственном зале осталось без ответа.
The temple petition by {A} has been ignored.|Прошение общины «{A}» о строительстве храма осталось без ответа.
The guildhall agreement with {A} has been satisfied.|Соглашение о строительстве зала гильдии «{A}» выполнено.
The guildhall agreement with {A} has been abandoned.|Соглашение о строительстве зала гильдии «{A}» расторгнуто.
The temple agreement with {A} has been satisfied.|Соглашение о строительстве храма для «{A}» выполнено.
The temple agreement with {A} has been abandoned.|Соглашение о строительстве храма для «{A}» расторгнуто.
"""


WORK = """
Carve stone blocks|Вытесать каменные блоки
Carve rock blocks|Вытесать каменные блоки
Make four blocks|Изготовить 4 блока
Make raw green glass|Выплавить необработанное зелёное стекло
Make raw clear glass|Выплавить необработанное прозрачное стекло
Make raw crystal glass|Выплавить необработанный хрусталь
Make a wooden bed|Изготовить деревянную кровать
Make a rock door|Изготовить каменную дверь
Decorate with ivory/tooth|Украсить бивнем или зубом
Decorate with shell|Украсить панцирем
Decorate with horn|Украсить рогом
Decorate with pearl|Украсить жемчугом
Decorate with bone|Украсить костью
Decorate with leather|Украсить кожей
Weave thread into cloth (dyed only)|Соткать полотно только из крашеных нитей
Weave yarn into cloth (dyed only)|Соткать полотно только из крашеной пряжи
Weave thread into silk (dyed only)|Соткать шёлк только из крашеных нитей
Weave silk thread into cloth|Соткать полотно из шёлковых нитей
Weave plant thread into cloth|Соткать полотно из растительных нитей
Extract plants|Получить экстракт из растений
Process plants (bag)|Сложить обработанные растения в мешок
Process plants into thread|Получить нити из растений
Process plants into bags|Переработать растения и расфасовать в мешки
Process plants into barrels|Переработать растения и разлить по бочкам
Process plants into vials|Переработать растения и разлить по флаконам
Mill plants into flour|Смолоть растения в муку
Collect clay/sand|Собрать глину или песок
Render fat|Вытопить жир
Make cheese|Сварить сыр
Make lye|Приготовить щёлок
Make plaster powder|Получить гипсовый порошок
Make plaster casts|Изготовить гипсовые повязки
Make wooden training bolts|Изготовить деревянные учебные болты
Make metal crafts|Изготовить металлические поделки
Make glass crafts|Изготовить стеклянные поделки
Construct a building|Построить здание
Link building to trigger|Связать постройку с рычагом
Link a building to pressure plate|Связать постройку с нажимной плитой
Pull the lever|Потянуть за рычаг
Unlink buildings|Разъединить постройки
Fill water supply|Пополнить запас воды
Bring water to patient|Принести воду пациенту
Bring food to patient|Принести еду пациенту
Store item in barrel|Убрать предмет в бочку
Store item in bin|Убрать предмет в ящик
Store item in bag|Убрать предмет в мешок
Store item in hospital|Отнести предмет в лечебницу
Store item in vehicle|Погрузить предмет в вагонетку
Bring item to trade depot|Отнести товар на торговый пост
Bring goods to depot|Отнести товары на торговый пост
Haul item to stockpile|Перенести предмет на склад
Load minecart|Загрузить вагонетку
Unload minecart|Разгрузить вагонетку
Guide minecart|Провести вагонетку
Push minecart|Толкнуть вагонетку
"""


# Gender and complete building names are local to the construction slot.
# A bare "bars" elsewhere usually means ingots rather than installed bars.
STRUCTURES = """
f animal training=дрессировочная площадка
f animal trap=ловушка для зверей
f archery target=мишень
f armor stand=доспешная стойка
f ashery=зольная мастерская
f axle=ось
f ballista=баллиста
f bed=кровать
f bowyer's workshop|bowyer's shop=мастерская лукодела
f butcher's shop|butcher's workshop=бойня
f cage=клетка
f cage trap=ловушка-клетка
f carpenter's workshop|carpenter's shop=плотницкая мастерская
f catapult=катапульта
f chain=цепь
f clothier's shop|clothier's workshop=мастерская портного
f clothing shop=швейная мастерская
f craftsdwarf's workshop|craftsdwarf's shop|crafts workshop=ремесленная мастерская
f dirt road=грунтовая дорога
f display case=витрина
f door=дверь
f dyer's shop=красильня
f farm plot=грядка
f farmer's workshop|farmer's shop=фермерская мастерская
f fishery=рыбная мастерская
f floor grate=решётка в полу
f forge|metalsmith's forge=кузница
f fortification=бойница
f gear assembly=зубчатая передача
f glass furnace=стеклоплавильня
f grate=решётка
f jeweler's workshop|jeweler's shop=ювелирная мастерская
f kiln=печь для обжига
f kitchen=кухня
f leather works|leatherworker's workshop|leatherworker's shop=кожевенная мастерская
f magma forge=магмовая кузница
f magma glass furnace=магмовая стеклоплавильня
f magma kiln=магмовая печь для обжига
f magma smelter=магмовая плавильня
f mason's workshop|mason's shop|stoneworker's workshop|stoneworker's shop=мастерская каменщика
f mechanic's workshop|mechanic's shop=мастерская механика
f pressure plate=нажимная плита
f restraint=привязь
f road|paved road=мощёная дорога
f siege workshop=осадная мастерская
f slab=плита
f smelter=плавильня
f soap maker's workshop|soap maker's shop=мыловарня
f spear trap|upright spear/spike=ловушка с кольями
f stair|stairway|staircase|stairs=лестница
f statue=статуя
f still=винокурня
f support=опора
f tanner's shop|tannery=дубильня
f trap=ловушка
f wall=стена
f wall grate=решётка в стене
f weapon rack=оружейная стойка
f weapon trap=ловушка с оружием
f windmill=ветряная мельница
f wood furnace=углевыжигательная печь
f workshop=мастерская
m altar=алтарь
m bookcase=книжный шкаф
m bridge=мост
m cabinet=шкаф
m chest=сундук
m coffin=гроб
m drawbridge|raising bridge=подъёмный мост
m floodgate=шлюз
m floor=пол
m hatch|floor hatch|hatch cover=люк
m hive=улей
m horizontal axle=горизонтальный вал
m kennel|kennels=питомник
m lever=рычаг
m loom=ткацкий станок
m millstone=жернов
m pedestal=постамент
m quern=ручной жёрнов
m ramp=пандус
m retracting bridge=раздвижной мост
m roller=роликовый конвейер
m screw press=винтовой пресс
m screw pump=винтовой насос
m shop=магазин
m stone-fall trap|stonefall trap=камнепад
m table=стол
m throne=трон
m track stop=путевой упор
m traction bench=вытяжной стол
m trade depot=торговый пост
m vertical axle=вертикальный вал
m well=колодец
n building=здание
n chair=кресло
n gem window=окно из самоцветов
n glass window=стеклянное окно
n nest box=гнездо
n water wheel=водяное колесо
n window=окно
p bars|vertical bars=вертикальные прутья
p floor bars=прутья в полу
p rollers=роликовые конвейеры
"""


def buildings(t):
    from case_vocab import phrase
    from edits.y_botany import write_cases
    existing = {r[1] for r in t.tables['phrases'] if r[0] == 'C'}
    forms, names = {}, set()
    for line in STRUCTURES.strip().splitlines():
        gender, rest = line.split(' ', 1)
        keys, value = rest.split('=')
        for key in keys.split('|'):
            assert key not in names, key
            names.add(key)
            t.domain('fort_'+gender, key, value)
        if value not in existing:
            number = 'plur' if gender == 'p' else 'sing'
            if value.startswith('мастерская '):
                tail = value[len('мастерская'):]
                forms[value] = [word+tail for word in phrase('мастерская', num=number, anim='inan')]
            else:
                forms[value] = phrase(value, num=number, anim='inan')
            assert forms[value] and len(forms[value]) == 6, value
    write_cases(t, forms)
    t.meta['fortress_structures'] = len(names)


def apply(t):
    buildings(t)
    jobs = {r[2] for r in t.tables['phrases']+t.dprep if r[:2] == ['D', 'job']}
    for line in WORK.strip().splitlines():
        key, value = line.split('|')
        if key not in jobs:
            t.domain('job', key, value)
            t.term(key, value, 'ui', replace=False)
            jobs.add(key)
    rows = t.tables['exe_dict']
    for index, value in LABELS.items():
        key = rows[index][0]
        t.term(key, value, 'existing')

    # The English backup vocabulary predates the native path descriptions.
    # Only use this table in a job slot. "Prayer", "Guard" and "Chop" can
    # be nouns in the other views, and "animal" is a material qualifier.
    activities = 0
    for i in range(12273, 12498):
        if i in (12306, 12309, 12311, 12312, 12465, 12466):
            continue
        key, value = rows[i]
        t.domain('fort_activity', key.lower(), 'Обрабатывать камень' if key == 'Detail' else value)
        activities += 1
    t.meta['fortress_activities'] = activities

    path = 'df-ru/adaptation/reports.tsv'
    reports = dict(row.split('\t') for row in t.extra[path].splitlines())
    before = len(reports)
    # The report list and its zoom popup can receive an untranslated copy.
    # Include only whole sentences. Never substitute arbitrary name fragments.
    for first, last in [(831, 832), (842, 847), (14504, 14512), (20426, 20488),
                        (23616, 23626), (23992, 23998)]:
        for key, value in rows[first:last+1]:
            if key[0].isupper() and key.endswith(('.', '!', '?')) and not re.search('[a-zA-Z{}]', value):
                reports.setdefault(' '.join(key.split()), ' '.join(value.split()))
    t.meta['fortress_sentences'] = len(reports)-before
    before = len(reports)
    for line in EVENTS.strip().splitlines():
        key, value = line.split('|')
        reports.setdefault(key, value)
    t.meta['fortress_templates'] = len(reports)-before
    t.extra[path] = to_tsv(reports.items())

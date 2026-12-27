from common import *
def apply(t):
    # Buttons in the squad panel are fixed width, including the border.
    for pair in """Equip|Форма
Schedule|График
Routine:|Режим — 
Off duty|Вне службы
Staggered training|Учения по сменам
Constant training|Учения весь год
Sleep/barracks at need|В казарме при усталости
Sleep/barracks at will|В казарме по желанию
Sleep/room at will|В комнате по желанию
Equip/orders only|На время приказа
Equip/always|Всегда в форме
Mat|Мат.
Confirm|Принять
Details|Подробнее
(enter name here)|Название формы
Choose a uniform for the|Выберите форму для
Confirm and save uniform|Принять и сохранить
Assign uniform|Назначить форму
Add uniform|Новая форма
Adding uniform|Создание формы
Add ammunition|Добавить снаряды
Update equipment|Обновить форму
Assign position |Назначить бойца 
Vacant position|Место свободно
Minimum number of|Минимум бойцов
soldiers to follow|для выполнения
new order|нового приказа
View monthly schedule|График по месяцам
Add/edit routines (columns)|Настроить режимы
Military routines|Режимы службы
Really delete this routine?|Удалить режим службы?
Add new routine|Новый режим
Routine #|Режим #
assign schedules.|задать график службы.
Move: click on the map.|Укажите место на карте.
Select the squads to train here.|Выберите отряды для тренировок на стрельбище.
Select which burrows to defend.|Выберите участки для обороны.
Select or create a route.|Выберите или создайте маршрут.
Click the map to add points.|Отметьте точки маршрута на карте.
3 food|3 пайка
2 food|2 пайка
1 food|1 паёк
Partial matches okay|Допустимы отличия
Exact matches only|Точное совпадение
New headwear|На голову
New bodywear|На тело
New handwear|На руки
New legwear|На ноги
New footwear|Обувь
New shield|Щит
New weapon|Оружие
Select bodywear.|Выберите одежду или доспехи.
Select headwear.|Выберите головной убор.
Select handwear.|Выберите защиту рук.
Select legwear.|Выберите одежду или защиту для ног.
Select footwear.|Выберите обувь.
Select weapon.|Выберите оружие.
Select shield.|Выберите щит.
specific weapon|выбрать конкретное оружие
specific armor|выбрать конкретные доспехи
specific helm|выбрать конкретный головной убор
specific shield|выбрать конкретный щит
specific shoes|выбрать конкретную обувь
specific gloves|выбрать конкретные перчатки
specific pants|выбрать конкретные поножи
indiv choice, ranged|дальний бой на выбор
indiv choice, melee|ближний бой на выбор
No assigned items|Ничего не назначено
Select color.|Выберите цвет.
Select material.|Выберите материал.""".splitlines():
        k,v=pair.split('|')
        assert k in t.data['exe_dict'] or k in t.data['dictionary'],k
        t.term(k,v,'existing')
    t.term('Edit','Изм.','ui')
    for s in ('щитs/bucklers','shields/bucklers','Shields/bucklers'):
        t.term(s,'щиты и баклеры' if s[0].islower() else 'Щиты и баклеры','ui')
    for name in ('shield/buckler','щит/buckler'):
        t.term(name,'щит или баклер','ui')

    # These are suffixes of status reports. They can occur after jobs as
    # well as military orders. Keep the separating space and brackets.
    for reason, label in {
        'cannot individually drill': 'нельзя тренироваться в одиночку',
        'improper barracks': 'казарма не подходит',
        'no activity': 'нет занятия',
        'improper building': 'постройка не подходит',
        'activity cancelled': 'занятие отменено',
        'cannot leave site': 'не удаётся покинуть поселение',
        'location no longer in zone': 'место теперь за пределами зоны',
        'not in squad': 'не состоит в отряде',
        'no patrol route': 'нет маршрута патруля',
        'no reachable valid target': 'нет доступной цели',
        'no burrow': 'нет участка',
        'no reachable point on route': 'все точки маршрута недоступны',
        'not following order': 'не выполняет приказ',
    }.items():
        key = ' (' + reason + ')'
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, ' (' + label + ')', 'existing')

    for key, label in {
        'Editing routine ': 'Правка режима — ',
        'Bolts nearby but assigned to hunters: ': 'Болтов рядом для охотников — ',
        'Bolts nearby but assigned to squads: ': 'Болтов рядом для отрядов — ',
        'Bolts nearby and available: ': 'Свободных болтов рядом — ',
        'Bolts loaded: ': 'Заряжено болтов — ',
    }.items():
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, label, 'existing')

    t.lines("""Assign a patrol order.  The soldiers will walk a specified route repeatedly.|Отправить в патруль. Бойцы будут регулярно обходить указанный маршрут.
Cancel an order.  Does not affect scheduled orders.|Отменить текущий приказ. Приказы по графику останутся в силе.
Cancel this position's scheduled orders.|Отменить приказы по графику для этого бойца.
Cancel this scheduled order.|Убрать этот приказ из графика.
The soldiers can either keep their equipment on at all times, or only when an order is active.|Выбрать, когда носить форму — всегда или только во время выполнения приказа.
The soldiers can be allowed to sleep in their rooms whenever they way, or in the barracks either when they want or only when they must.|Бойцы могут спать по желанию в своих комнатах или в казарме. Можно разрешить сон в казарме только при усталости.
Squads should be assigned to a barracks.  The squad can be set to train, sleep, and store equipment there.|Закрепите казарму за отрядом. Укажите, можно ли здесь тренироваться, спать и хранить снаряжение.
Your archers can train in this zone if there is an archery target included.|Чтобы стрелки могли здесь тренироваться, поставьте в этой зоне мишень.
* Place archery targets for better training|* С мишенями тренировки эффективнее
* Will also target enemies|* Будет стрелять и по врагам
""",'existing')


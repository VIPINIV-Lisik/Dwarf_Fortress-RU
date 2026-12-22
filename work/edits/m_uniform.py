from common import *
def apply(t):
    # Buttons in the squad panel are fixed width, including the border.
    for pair in """Equip|Форма
Schedule|График
Routine:|Режим — 
Off duty|Вне службы
Staggered training|Учения по сменам
Constant training|Постоянные учения
Sleep/barracks at need|Казарма при нужде
Sleep/barracks at will|Сон в казарме по выбору
Sleep/room at will|Сон в комнате по выбору
Equip/orders only|Форма по приказу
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


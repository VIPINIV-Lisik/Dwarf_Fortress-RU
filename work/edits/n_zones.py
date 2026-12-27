from common import *

def apply(t):
    # The leading space distinguishes the count after a zone name from
    # unrelated words such as "patient" in a personality description.
    for key, label in {
        ' squads assigned': ' отр.',
        ' present': ' на месте',
        ' patient': ' пациент',
        ' imprisoned': ' под стражей',
    }.items():
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, label, 'existing')
    # The assigned and unassigned versions of the name use separate lookups.
    # The top of the zone editor also has to leave space for the rename button.
    names={
        'meeting hall':'Место встреч','office':'Кабинет','dining hall':'Столовая',
        'dormitory':'Общая спальня','bedroom':'Спальня','barracks':'Казарма',
        'pen/pasture':'Загон или пастбище','archery range':'Стрельбище',
        'pit/pond':'Яма или пруд','dump':'Свалка','water source':'Источник воды',
        'animal training area':'Зона дрессировки','dungeon':'Темница',
        'tomb':'Гробница','fishing area':'Место рыбалки','plant gathering area':'Место сбора плодов',
        'sand collection area':'Место сбора песка','clay collection area':'Место сбора глины',
        'zone':'Зона','memorial hall':'Зал памяти','sculpture garden':'Сад скульптур',
        'museum':'Музей','zoo':'Зоопарк'}
    for part,ru in names.items():
        name='Unnamed '+part
        title=ru+' без названия'
        assert name in t.data['dictionary'] and len(title)<=32
        t.term(name,title,'existing')
    for pair in """Garbage dump|Свалка
Dining hall|Столовая
Animal training|Дрессировка
Multi|Комнаты
Select a rectangle|Выделите рамкой
which contains |нужные 
in order to form|для создания
throne rooms/studies.|кабинетов и тронных залов.
bedrooms.|спален.
dormitories.|общими спальнями.
will be made into|кроватями станут
dining halls.|столовых.
tombs.|гробниц.
Locations such as taverns, temples|Чтобы открыть таверну, храм
and libraries can be created from|или библиотеку, выделите для них
meeting area zones, dining rooms and|место встреч, столовую или спальню.
bedrooms.  These larger associations|В одно заведение можно объединить
of rooms can attract visitors from|несколько зон. Сюда могут прийти
outside the fortress.|и гости из других земель.
Add or choose a location.|Выберите или создайте
New hospital|Новая лечебница
New guildhall|Зал гильдии
No particular deity|Для всех верований
(No particular deity)|(для всех верований)
Only members can visit (if guild established)|Только для членов гильдии после её основания
Only members can visit|Только для членов
All visitors welcome|Открыто для всех
Remove current location assignment|Исключить зону из заведения
No established guild|Гильдии пока нет
, no workers|, мастеров нет
No workers|Нет мастеров
Only organized religions can have recognized priesthoods.|Признать жречество можно лишь у организованной религии.
You can recognize a priesthood once this is a temple.|Когда здесь будет храм, можно будет признать жречество.
You can recognize a high priest when this is a temple complex.|В храмовом комплексе можно признать верховного жреца.
Recognize priesthood|Признать жречество
Recognize high priest|Признать верховного жреца
Priesthood needs recognized|Нужно признать жречество
No guildhall location currently assigned to a zone.|Эта зона пока не входит в зал гильдии.
Guildhall Offices|Кабинеты гильдии
Guildhall Storage|Склад гильдии
guildhall petition accepted|прошение о постройке зала гильдии одобрено
guildhall petition rejected|прошение о постройке зала гильдии отклонено
guildhall petition ignored|прошение о постройке зала гильдии оставлено без ответа
temple petition accepted|прошение о постройке храма одобрено
temple petition rejected|прошение о постройке храма отклонено
temple petition ignored|прошение о постройке храма оставлено без ответа
 (next at | (цель — 
Meeting place, |Место встреч, 
Bookcases: |Книжных шкафов — 
Total number of each to scribe: |Сколько экземпляров каждого труда хранить — 
Written objects (incl. copies): |Рукописей с учётом копий — 
Chairs: |Кресел — 
Tables: |Столов — 
Chests in common area: |Сундуков в общем зале — 
Dance floor in common area: |Танцплощадка в общем зале — 
Rented rooms (Total): |Сдано комнат (всего) — 
Beds in common area: |Кроватей в общем зале — 
Traction benches in common area: |Вытяжных столов в общем зале — 
Tables in common area: |Столов в общем зале — 
Writing Material (Desired): |Материалы для письма (нужно) — 
Goblets (Desired): |Кубки (нужно) — 
Stored Instruments (Desired): |Музыкальные инструменты (нужно) — 
Crutches (Desired): |Костыли (нужно) — 
Splints (Desired): |Шины (нужно) — 
Buckets (Desired): |Вёдра (нужно) — 
Powder for casts (Desired): |Гипс для повязок (нужно) — 
Soap (Desired): |Мыло (нужно) — 
Cloth (Desired): |Ткань (нужно) — 
Thread (Desired): |Нитки (нужно) — 
 to utilize a hospital.| для работы лечебницы.""".splitlines():
        k,v=pair.split('|')
        assert k in t.data['exe_dict'] or k in t.data['dictionary'],k
        t.term(k,v,'existing')

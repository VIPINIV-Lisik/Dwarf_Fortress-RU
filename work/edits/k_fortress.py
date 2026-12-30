from common import *
def apply(t):
    # Fortress settings are commands. A single wording in both states also
    # keeps mouse hints and the actual switch consistent.
    def label(key,value):
        if not (key in t.data['dictionary'] or key in t.data['exe_dict']):raise ValueError(key)
        t.term(key,value,'existing')
    t.term('Dyed','Окрашенные')
    t.term('Lye','Щёлок')
    # The vanilla MEAT_CATEGORY explicitly specifies PANCREAS. Its English
    # culinary name 'sweetbread' cannot be translated word for word.
    path='data/vanilla/vanilla_materials/objects/material_template_default.txt'
    raw=t.text(path)
    assert '[MEAT_CATEGORY:PANCREAS]' in raw and raw.count('[MEAT_NAME:NONE:сладкое мясо:сладкое мясо]')==1
    t.updatefile(path,raw.replace('[MEAT_NAME:NONE:сладкое мясо:сладкое мясо]',
                      '[MEAT_NAME:NONE:поджелудочная железа:поджелудочные железы]'))
    for r in t.tables['agree']:
        if r[:2]==['M','сладкое мясо']:
            for i,v in enumerate(['поджелудочная железа','поджелудочная железа','поджелудочной железы','f'],1):
                t.change(r,i,v,'agree/M','sweetbread')
        elif r[:2]==['N','сладкое мясо']:
            t.change(r,1,'поджелудочная железа','agree/N','sweetbread')
            t.change(r,2,'f','agree/N','sweetbread')
    for r in t.tables['phrases']:
        if r[:2]==['C','сладкое мясо']:
            for i,v in enumerate(['поджелудочная железа','поджелудочной железы','поджелудочной железе','поджелудочную железу','поджелудочной железой','поджелудочной железе'],1):
                t.change(r,i,v,'C','sweetbread')
    t.lines("""Undyed|Неокрашенные
Weapons/trap comps|Оружие, части ловушек
Furniture/siege ammo|Мебель, осад. снаряды
Click an icon to add a new zone.|Чтобы добавить зону, нажмите значок.
Children do chores|Дети помогают дома
Children don't do chores|Дети не помогают дома
large pots/food storage|большие горшки и ёмкости для еды
Click an icon to set stockpile type.|Выберите тип склада.
Warning: stockpile has no type.|У склада пока нет типа.
Click in the play area|Щёлкните на карте,
to paint the zone.|чтобы разметить зону.
You must appoint a|Сначала нужен
to create a squad.|для нового отряда.
Bars: metal|Металлические слитки
Bars: other materials|Бруски других материалов
Blocks: stone/clay|Каменные и глиняные блоки
Blocks: metal|Металлические блоки
Blocks: other materials|Блоки из других материалов
Rough gem|Самоцветы без огранки
Cut gem|Огранённые самоцветы
Cut glass|Гранёное стекло
Cut stone|Огранённые камни
Metal ores|Руды металлов
Unprepared fish|Неразделанная рыба
Raw fish|Неразделанная рыба
Cheese (animal)|Сыр из молока
Drink (plant)|Напитки из растений
Drink (animal)|Прочие напитки
""",'existing')
    t.lines("""Economic stone|Ценные породы
Other stone|Прочие породы
Select to use in non-economic jobs.|Разрешить для обычных работ
Economic uses|Особое применение
Stone type|Порода
Only selected do this|Только выбранные
Everybody does this|Работают все
Nobody does this|Никто
Meeting area|Место встреч
Select a type below to add a zone.|Выберите тип новой зоны.
to paint the burrow.|чтобы разметить участок.
You do not have any locations.|У вас пока нет заведений.
Locations can be created from zones.|Чтобы открыть заведение, назначьте ему зону.
You do not have any siege engines.|У вас пока нет осадных машин.
Zones can be added using the zone menu at the bottom of the screen.|Чтобы разметить зону, откройте меню зон внизу экрана.
Stockpiles can be placed using the stockpile menu at the bottom of the screen.|Чтобы разметить склад, откройте меню складов внизу экрана.
Workshops are placed using the building menu at the bottom of the screen.|Мастерскую можно построить через меню строительства внизу экрана.
Farm plots are placed using the building menu at the bottom of the screen.|Разбить грядку можно через меню строительства внизу экрана.
Siege engines are placed using the building menu at the bottom of the screen.|Осадные машины размещают через меню строительства внизу экрана.
Automatically weave all thread|Автоматически ткать из всех нитей
Automatically weave dyed thread|Автоматически ткать только из крашеных нитей
Automatically collect webs|Автоматически собирать паутину
Slaughter any marked animal|Автоматически забивать помеченных животных
Automatically clean fish|Автоматически чистить рыбу
No automatic fish cleaning|Чистить рыбу только по заказу
Automatically butcher carcasses|Автоматически разделывать туши
No automatic butchery|Разделывать туши только по заказу
Automate kitchen|Готовить еду автоматически
Do not automate kitchen|Готовить еду только по заказу
Automate tannery|Автоматически выделывать шкуры
Do not automate tannery|Выделывать шкуры только по заказу
Automate smelter|Плавить руду автоматически
Do not automate smelter|Плавить руду только по заказу
Automate kiln|Обжигать автоматически
Do not automate kiln|Обжигать только по заказу
Automate other shops|Автоматизировать прочие мастерские
Do not automate other shops|Прочие мастерские работают только по заказу
Prefer zones for fishing|Предпочитать зоны рыбалки
Fish only in designated zones|Рыбачить только в зонах рыбалки
Prefer zones for water drinking|Брать питьевую воду прежде всего в зонах
Drink water only from designed zones|Брать питьевую воду только в зонах
Mix similar foods in barrels|Смешивать в бочке похожие продукты
Do not mix similar food in barrels|Хранить похожие продукты в разных бочках
Everybody harvests|Урожай собирают все
Only farmers harvest|Урожай собирают только земледельцы
Mining cancelled near new warm stone|Остановить копку при обнаружении тёплой породы
Mining continues through new warm stone|Продолжить копку в тёплой породе
Mining cancelled near new damp stone|Остановить копку при обнаружении сырой породы
Mining continues through new damp stone|Продолжить копку в сырой породе
Announce all job cancellations|Сообщать обо всех отменённых заданиях
Announce no job cancellations|Не сообщать об отменённых заданиях
Announce some job cancellations|Сообщать о некоторых отменённых заданиях
Announce most job cancellations|Сообщать о большинстве отменённых заданий
There are no children|Нет детей, которые могли бы
to do your chores.|помогать по хозяйству.
Forbidding of death objects occurs at time of death.|Запрет на вещи погибших вступает в силу в момент гибели.
""",'existing')
    for en,ru in {'animals':'животных','wood':'древесину','food':'еду','minerals':'камень и руду','bodies':'тела погибших','furniture':'мебель'}.items():
        label('Workers gather '+en,'Переносить '+ru+' на склад')
        label('Workers ignore '+en,'Не переносить '+ru+' на склад')
    for en,ru in {'refuse':'мусор','outdoor refuse':'мусор снаружи','outdoor vermin remains':'останки мелких животных снаружи'}.items():
        label('Workers gather '+en,'Собирать '+ru)
        label('Workers ignore '+en,'Не собирать '+ru)
    for en,ru in {'hair and wool':'волосы и шерсть','skins':'шкуры','other objects':'прочие предметы','skulls':'черепа','corpses':'трупы','shells':'панцири и раковины','bones':'кости'}.items():
        label('Workers save '+en,'Сохранять '+ru)
        label('Workers dump '+en,'Выбрасывать '+ru)
    for en,ru in {'your death items':'вещи павших жителей','other death items':'вещи погибших чужаков','used ammunition':'использованные боеприпасы','toppled building items':'обломки построек','cages from sprung traps':'клетки из сработавших ловушек','your dead':'тела погибших жителей','other non-hunted dead':'чужие тела, кроме охотничьей добычи'}.items():
        other = en == 'other non-hunted dead'
        label('Claim '+('other dead' if other else en),('Брать ' if other else 'Разрешить забирать ')+ru)
        label('Forbid '+en,('Не брать ' if other else 'Запретить забирать ')+ru)
        # Only 48 cells remain to the right of the switch.
        if other:
            siege = 'В осаду не брать чужие тела, кроме добытой дичи'
        elif en=='cages from sprung traps':
            siege = 'В осаду не брать '+ru
        else:
            siege = 'При осаде не брать '+ru
        assert len(siege)<=48, siege
        label('Forbid '+en+' during sieges',siege)
    for en,ru in {'floor/wall cleaning':'уборку полов и стен','trap cleaning':'чистку ловушек','trap rearming':'перезарядку ловушек'}.items():
        label('Allow '+en,'Разрешить '+ru)
        label('Forbid '+en,'Запретить '+ru)
        label('Forbid '+en+' during sieges','При осаде запрещать '+ru)


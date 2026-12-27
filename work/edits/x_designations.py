"""Fortress designations. Keep active jobs, blueprints and shortcuts in sync."""


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        assert len(label) <= 52, (key, label)
        t.term(key, label, 'existing')

    # The first column is the active tool. DF often has a separate string
    # for the same tool when the selected tiles are only being marked.
    for normal, plan, label in [
        ('Regular mining', 'Regular mining', 'Копать'),
        ('Stair mining', 'Stair mining', 'Выкопать лестницу'),
        ('Ramp mining', 'Ramp mining', 'Выкопать пандус'),
        ('Channel mining', 'Channel mining', 'Выкопать канал'),
        ('Vein and gem mining', 'Vein and gem mining', 'Добывать только руду и самоцветы'),
        ('Automated vein and gem mining', 'Automated vein and gem mining', 'Добывать руду и самоцветы по всей жиле'),
        ('Gem mining', 'Gem mining', 'Добывать только самоцветы'),
        ('Chopping trees', 'Chopping trees', 'Рубить деревья'),
        ('Gathering fruit and leaves', 'Gathering fruit and leaves', 'Собирать плоды и листья'),
        ('Smoothing rough floors and walls', 'Smoothing', 'Сгладить полы и стены'),
        ('Engraving smoothed floors and walls', 'Engraving', 'Гравировать гладкие полы и стены'),
        ('Carving tracks in floor', 'Track carving', 'Высечь рельсы в полу'),
        ('Carving fortifications through walls', 'Fortification carving', 'Прорезать бойницы в стенах'),
    ]:
        edit(normal, label)
        edit(plan+' blueprint', 'План — '+label.lower())

    for work, back, label in [
        ('mining', 'mining to blueprint', 'раскопок'),
        ('chopping', 'to chopping blueprint', 'вырубки'),
        ('gathering', 'to gathering blueprint', 'сбора растений'),
        ('smoothing', 'to smoothing blueprint', 'обработки камня'),
    ]:
        edit('Converting '+work+' blueprint to regular', 'Утвердить план '+label)
        edit('Converting '+back, 'Перенести работы в план '+label)

    for key, label in {
        'Removing stairs/ramp/constructions': 'Убрать лестницы, пандусы и сооружения',
        'Removing mining/chopping/gathering/smoothing orders': 'Отменить разметку работ',
        'Claiming forbidden items and buildings': 'Снять запрет с предметов и построек',
        'Forbidding items and buildings': 'Запретить использование предметов и построек',
        'Designating items for melting': 'Отметить предметы для переплавки',
        'Removing melting designations': 'Снять отметку о переплавке',
        'Designating items for dumping': 'Отправить предметы на свалку',
        'Removing dumping designations': 'Отменить отправку на свалку',
        'Hiding items from view': 'Скрыть предметы',
        'Revealing hidden items': 'Показать скрытые предметы',
        'Designating high traffic area': 'Предпочитать этот путь',
        'Removing traffic designations': 'Вернуть обычный приоритет пути',
        'Designating low traffic area': 'По возможности обходить этот участок',
        'Designating restricted traffic area': 'Избегать этого участка',
        'Right click when done': 'В конце нажмите правую кнопку мыши',
    }.items():
        edit(key, label)

    for key, label in {
        'Dig': 'копать',
        'UD Stair': 'выкопать лестницу',
        'Ramp': 'выкопать пандус',
        'Channel': 'выкопать канал',
        'Dig Remove Stairs Ramps': 'убрать лестницы, пандусы и сооружения',
        'Rectangle': 'выделять прямоугольником',
        'Free Draw': 'рисовать от руки',
        'Toggle Advanced Options': 'дополнительные настройки',
        'Mine All': 'копать всё в выделенной области',
        'Mine Auto': 'добывать руду и самоцветы по всей жиле',
        'Mine Ore+Gems': 'добывать только руду и самоцветы',
        'Min Gems': 'добывать только самоцветы',
        'Priority Up': 'увеличить номер приоритета',
        'Priority Down': 'уменьшить номер приоритета',
        'Toggle Blueprint': 'включить или выключить режим плана',
        'Blueprint to Standard': 'утвердить план и начать работы',
        'Standard to Blueprint': 'отложить работы и сохранить план',
        'Chop Trees': 'рубить деревья',
        'Gather Plants': 'собирать растения',
        'Smooth': 'сгладить полы и стены',
        'Engrave': 'гравировать полы и стены',
        'Carve Track': 'высечь рельсы в полу',
        'Fortify': 'прорезать бойницы',
        'Reclaim': 'снять запрет',
        'Forbid': 'запретить использование',
        'Melt': 'отправить на переплавку',
        'No Melt': 'отменить переплавку',
        'Dump': 'отправить на свалку',
        'No Dump': 'отменить отправку на свалку',
        'Hide': 'скрыть предметы',
        'No Hide': 'показать скрытые предметы',
        'High Traffic': 'предпочтительный путь',
        'Normal Traffic': 'обычный путь',
        'Low Traffic': 'нежелательный путь',
        'Restricted Traffic': 'путь в крайнем случае',
    }.items():
        edit('Designate, '+key, 'Разметка — '+label)

    # Each D_HOTKEY slot opens a user-defined location on the fortress map.
    for i in range(1, 17):
        edit('Main: Hot Key '+str(i), 'Карта — быстрый переход '+str(i))
    for key, label in {
        'One-Step': 'продвинуть время на один шаг',
        'Pause/Resume': 'пауза или продолжение игры',
        'Hot Keys': 'точки быстрого перехода',
        'Toggle ramp indicators': 'показать или скрыть метки пандусов',
        'Toggle fluid numbers': 'показать или скрыть глубину жидкости',
        'Dig': 'раскопки',
        'Chop trees': 'вырубка деревьев',
        'Gather plants': 'сбор растений',
        'Smooth and engrave': 'сглаживание и гравировка камня',
        'Item properties': 'действия с предметами',
        'Traffic designations': 'предпочтительные пути',
        'Erase designations': 'отменить разметку работ',
        'Buildings': 'строительство',
        'Stockpiles': 'склады',
        'Zones': 'зоны',
        'Burrows': 'участки',
        'Hauling': 'маршруты перевозок',
        'Units': 'список существ',
        'Tasks': 'список заданий',
        'Locations': 'зоны и постройки',
        'Labor': 'труд',
        'Work orders': 'рабочие заказы',
        'Nobles': 'знать и управленцы',
        'Artifacts': 'артефакты',
        'Squads': 'отряды',
        'World': 'карта мира',
        'Justice': 'правосудие',
        'Stocks': 'запасы',
        'Announcements': 'сообщения',
        'Recenter': 'переместить камеру к цели',
        'Open Item/Unit sheet': 'карточка предмета или существа',
        'Select filter box': 'перейти в поле поиска',
    }.items():
        edit('Main: '+key, 'Крепость — '+label)
    edit('Add new recenter location', 'Добавить точку быстрого перехода')
    edit('Unnamed recenter location', 'Точка без названия')

    # These are labels for individual construction shortcuts. The input
    # table itself remains owned by the game. Three pairs share one label.
    for prefix, section in [
        ('', {
            'Armorstand': 'доспешная стойка', 'Bed': 'кровать', 'Chair': 'кресло',
            'Coffin': 'гроб', 'Door': 'дверь', 'Floodgate': 'шлюз', 'Hatch': 'люк',
            'Wall Grate': 'решётка в стене', 'Floor Grate': 'решётка в полу',
            'Vertical Bars': 'вертикальные прутья', 'Floor Bars': 'прутья в полу',
            # The legacy Kennel action selects workshop subtype 18 in 53.18.
            'Cabinet': 'шкаф', 'Chest': 'сундук', 'Kennel': 'мастерская крысолова', 'Farm Plot': 'грядка',
            'Weaponrack': 'оружейная стойка', 'Statue': 'статуя', 'Table': 'стол',
            'Dirt Road': 'грунтовая дорога', 'Paved Road': 'мощёная дорога',
            'Bridge': 'мост', 'Well': 'колодец', 'Glass Window': 'стеклянное окно',
            'Gem Window': 'окно из самоцветов', 'Animal Trap': 'ловушка для зверей',
            'Chain': 'верёвка или цепь', 'Cage': 'клетка', 'Trade Depot': 'торговый пост',
            'Trap': 'ловушки', 'Machine Component': 'машины и жидкости',
            'Instrument': 'инструмент', 'Support': 'опора', 'Archery Target': 'мишень',
            'Traction Bench': 'вытяжной стол', 'Slab': 'надгробная плита',
            'Nest Box': 'гнездовье', 'Bookcase': 'книжный шкаф', 'Hive': 'улей',
            'Display Furniture': 'витрина', 'Altar': 'место подношений',
            'Furniture': 'мебель', 'Doors and Hatches': 'двери и люки',
            'Cages and Chains': 'клетки и привязи', 'Military': 'военные постройки',
            'Wall/Floor/Stairs': 'сооружения', 'Workshop': 'мастерские',
            'Workshops, Cloth/Leather': 'одежда и кожа', 'Workshops, Farming': 'земледелие',
            'Furnace': 'печи',
        }),
        ('Machine Component, ', {
            'Screw Pump': 'винтовой насос', 'Water Wheel': 'водяное колесо',
            'Windmill': 'ветряная мельница', 'Gear Assembly': 'зубчатая передача',
            'Vertical Axle': 'вертикальный вал', 'Horizontal Axle': 'горизонтальный вал',
            'Rollers': 'роликовые конвейеры',
        }),
        ('Siege, ', {'Ballista': 'баллиста', 'Catapult': 'катапульта'}),
        ('Trap, ', {
            'Stone': 'ловушка с камнепадом', 'Weapon': 'оружейная ловушка',
            'Lever': 'рычаг', 'Trigger': 'нажимная плита', 'Cage': 'ловушка с клеткой',
            'Upright Spear/Spike': 'выдвижные копья или шипы',
        }),
        ('Construction, ', {
            'Wall': 'стена', 'Floor': 'пол', 'Ramp': 'пандус', 'Up/Down Stair': 'лестница',
            'Fortification': 'бойница', 'Track': 'рельсовый путь', 'Track Stop': 'путевой упор',
        }),
        ('Wksp, ', {
            'Leather': 'кожевенная мастерская', 'Quern': 'ручной жёрнов',
            'Millstone': 'жёрнов', 'Loom': 'ткацкий станок', 'Clothes': 'швейная мастерская',
            'Bowyer': 'лучная мастерская', 'Carpenter': 'плотницкая мастерская',
            # HOTKEY_BUILDING_WORKSHOP_LAVAMILL selects the magma forge (subtype 6).
            'Metalsmith': 'кузница', 'Lavamill': 'магмовая кузница',
            'Jeweler': 'ювелирная мастерская', 'Mason': 'каменотёсная мастерская',
            'Butcher': 'бойня', 'Tanner': 'дубильня', 'Dyer': 'красильня',
            'Craftsman': 'ремесленная мастерская', 'Siege': 'осадная мастерская',
            'Mechanic': 'механическая мастерская', 'Still': 'винокурня',
            'Farmer': 'фермерская мастерская', 'Kitchen': 'кухня',
            'Fishery': 'рыбная мастерская', 'Ashery': 'зольная',
        }),
        ('Furn, ', {
            'Wood': 'углевыжигательная печь', 'Smelter': 'плавильня',
            'Glass': 'стеклоплавильня', 'Kiln': 'печь для обжига',
        }),
    ]:
        for key, label in section.items():
            edit('Hotkey: Building, '+prefix+key, 'Строительство — '+label)

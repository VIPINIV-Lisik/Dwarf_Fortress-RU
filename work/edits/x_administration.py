"""Player-facing jobs, administrators and the fortress justice panel."""


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    # A work detail is a group of workers, independent of the citizen's
    # profession. The character sheet and the workshop use both cases.
    for key, label in (
        ('Will do available tasks anywhere', 'Берётся за любые доступные задания'),
        ('Will only do assigned tasks', 'Выполняет только порученные задания'),
    ):
        edit(key, label)
        edit(key.lower(), label.lower())
    for key, label in {
        'No work details': 'Нет бригад',
        'Cannot assign work details': 'Нельзя включить в бригаду',
        'No assigned rooms': 'Нет закреплённых комнат',
        'No dedicated workshop assignments': 'Нет закреплённых мастерских',
        'No location assignments': 'Нет обязанностей в заведениях',
        'No assigned or assignable work animals': 'Нет ни закреплённых, ни свободных рабочих животных',
        'Cannot assign work animals': 'Нельзя закрепить рабочее животное',
        'This item is a tool assigned by a work detail.': 'Инструмент выдан для работы в бригаде.',
        'This creature is assigned to a work detail.': 'Состоит в бригаде.',
        'Work orders cannot be assigned to this building.': 'Здесь нельзя выполнять заказы.',
        'Only one master may be assigned to each workshop.': 'За мастерской можно закрепить только одного мастера.',
        'Workers cannot be assigned to this building.': 'За этой постройкой нельзя закрепить работников.',
        'Occupations/Work Details': 'Занятия и бригады',
        'Specialization button': 'Кнопка специализации',
        'Hunting/Related': 'Охота и уход за животными',
        'Fishing/Related': 'Рыболовство и обработка улова',
        'Farming/Related': 'Сельское хозяйство и переработка',
        'Small Animal Dissection': 'Препарирование мелких животных',
        'Feed Patients/Prisoners': 'Кормление больных и заключённых',
        'Push/Haul Vehicles': 'Перемещение вагонеток',
        'Wall/Floor Construction': 'Строительство стен и полов',
        'Siege Operating': 'Управление осадными машинами',
        'Water Hauling': 'Доставка воды',
        'Sort units by profession category.': 'Сортировать по роду занятий.',
        'Sort units by stress level.': 'Сортировать по уровню стресса.',
        'This type is restricted from cooking.': 'Запрещено использовать в блюдах.',
        'This type is allowed to be cooked.': 'Можно использовать в блюдах.',
        'This type is not relevant to cooking.': 'Для блюд не подходит.',
        'This type is restricted from brewing.': 'Запрещено использовать для напитков.',
        'This type is allowed to be brewed.': 'Можно использовать для напитков.',
        'This type is not relevant to brewing.': 'Для напитков не подходит.',
        'Members of the nobility have required rooms and can make demands. They cannot be reassigned.':
            'Представителей знати нельзя сменить. Им положены особые комнаты, и они могут выдвигать требования.',
        'Administrators handle various aspects of your fortress and can be reassigned. Many administrators also require rooms.':
            'Управленцы ведут дела крепости. Их можно заменять. Многим из них тоже нужны комнаты.',
        'Choose symbols for the position holder to carry or wear.': 'Выбрать знаки отличия для этой должности.',
        'A bookkeeper helps': 'Счетовод повышает',
        'with accuracy.': 'точность учёта.',
        'Stocks amount display: ': 'Точность учёта запасов — ',
        'The stockpile records are ': 'Повышение точности учёта запасов — ',
        '% updated toward the next precision level.': '%.',
        'All counts accurate': 'Все запасы подсчитаны точно',
    }.items():
        edit(key, label)

    prefix = 'Your bookkeeper has done enough work to attain '
    start = 'Счетовод составил опись '
    edit(prefix, start)
    for word in ('low', 'medium', 'high', 'highest'):
        level = word+' precision'
        edit(prefix+level+'.', start+t.value(level, 'exe_dict')+'.')
    office = 'Your bookkeeper needs to work in an office to improve precision'
    for end in ('', '.'):
        edit(office+end, 'Для более точного учёта счетоводу нужен кабинет'+end)

    # These are labels in the list of key bindings, not the actual keys.
    for key, label in {
        'lists: Recenter on job': 'показать место работы',
        'lists: Sort by name': 'сортировать по имени',
        'lists: Open job details': 'подробности задания',
        'lists: Sort by profession': 'сортировать по профессии',
        'lists: Sort by category': 'сортировать по роду занятий',
        'lists: Sort by happiness': 'сортировать по уровню счастья',
        'lists: Sort by job': 'сортировать по заданию',
        'list: Toggle specialization': 'переключить специализацию',
        'list: Sort by skills': 'сортировать по навыкам',
    }.items():
        edit('Unit '+key, 'Существа — '+label)

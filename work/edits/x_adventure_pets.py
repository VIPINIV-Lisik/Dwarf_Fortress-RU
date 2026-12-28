"""The shopping balance belongs to one hero and covers both tabs."""


def apply(t):
    for source,label in {
        'Equipment/pet points: ': 'Очки на снаряжение и животных: ',
        # The button for adding another hero overlaps the first four cells at 1024×768.
        'Equipment and pet points remaining: ': '      Очки на снаряжение и животных: ',
        'Ready to adventure!': 'Завершить подготовку',
        'Add a party member': 'Добавить героя',
        'Adventure awaits!  The party:': 'Вас ждут приключения! Состав отряда',
    }.items():
        assert source in t.data['exe_dict'] or source in t.data['dictionary'], source
        t.term(source,label,'existing')

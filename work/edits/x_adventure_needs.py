"""Short need labels in the personality overview. Levels start 22 cells later."""


def apply(t):
    for source,label in {
        'Meditate': 'Медитировать',
        'Focused': 'Сосредоточение',
        'Focused!': 'Сосредоточение!',
        'Practice skill': 'Оттачивать навык',
        'Martial training': 'Боевая подготовка',
        'Hear eloquence': 'Слушать ораторов',
        'See great beast': 'Видеть могучих зверей',
    }.items():
        assert len(label)<22
        assert source in t.data['exe_dict'] and source in t.data['dictionary'],source
        t.term(source,label,'existing')

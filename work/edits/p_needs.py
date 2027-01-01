import collections


def apply(t):
    # Keep translations keyed by the original event, independent of the order
    # or the Russian prepositions used in the fallback needcause dictionary.
    missing = {
        'after being away from people': 'Мало общается',
        'after being kept from alcohol': 'Обходится без выпивки',
        'after being unable to pray to {X}': 'Не удаётся помолиться божеству «{X}»',
        'after being unable to pray': 'Нет возможности помолиться',
        'after being unoccupied': 'Нечем заняться',
        'after being unable to admire art': 'Не доводится любоваться искусством',
        'after doing nothing creative': 'Не занимается творчеством',
        'after leading an unexciting life': 'Жизнь течёт однообразно',
        'after not learning anything': 'Не узнаёт ничего нового',
        'after being away from family': 'Живёт вдали от родных',
        'after being away from friends': 'Не видится с друзьями',
        'after being unable to hear eloquent speech': 'Не доводится слушать хороших ораторов',
        'after being away from traditions': 'Не может чтить традиции',
        'after a lack of introspection': 'Мало размышляет о себе',
        'after being unable to make merry': 'Не удаётся повеселиться',
        'after being unable to practice a craft': 'Ремесло пришлось отложить',
        'after being unable to practice a martial art': 'Не удаётся оттачивать боевые приёмы',
        'after being unable to practice a skill': 'Не хватает практики',
        'after being unable to take it easy': 'Не удаётся отдохнуть',
        'after being unable to make romance': 'Не удаётся сходить на свидание',
        'after being away from animals': 'Рядом нет животных',
        'after being away from great beasts': 'Не встречает могучих зверей',
        'after being unable to acquire something': 'Не удаётся обзавестись чем-то новым',
        'after a lack of decent meals': 'Не удаётся как следует поесть',
        'after being unable to fight': 'Не доводится подраться',
        'after a lack of trouble-making': 'Не удаётся пошалить',
        'after being unable to argue': 'Не доводится спорить',
        'after being unable to be extravagant': 'Обходится без роскоши',
        'after being unable to wander': 'Не удаётся странствовать',
        'after being unable to help anybody': 'Не выходит помочь другим',
        'after a lack of abstract thinking': 'Мало размышляет об отвлечённых вещах',
    }
    satisfied = {
        'after spending time with people': 'После общения с другими',
        'after drinking': 'После выпивки',
        'after communing with {X}': 'После общения с божеством «{X}»',
        'after meditation': 'После медитации',
        'after staying occupied': 'Пока есть чем заняться,',
        'after admiring art': 'Полюбовавшись произведениями искусства,',
        'after doing something creative': 'После занятий творчеством',
        'after doing something exciting': 'После волнующих событий',
        'after learning something': 'Узнав что-то новое,',
        'after being with family': 'Побыв с семьёй,',
        'after being with friends': 'Проведя время с друзьями,',
        'after hearing eloquent speech': 'Послушав умелого оратора,',
        'after upholding tradition': 'Отдав дань традициям,',
        'after self-examination': 'Поразмыслив о себе,',
        'after making merry': 'Повеселившись,',
        'after practicing a craft': 'Позанимавшись ремеслом,',
        'after practicing a martial art': 'После боевой тренировки',
        'after practicing a skill': 'Попрактиковавшись в своём деле,',
        'after taking it easy': 'Как следует отдохнув,',
        'after making romance': 'После свидания',
        'after seeing animals': 'Увидев животных,',
        'after seeing a great beast': 'Увидев могучего зверя,',
        'after acquiring something': 'Обзаведясь новой вещью,',
        'after eating a good meal': 'После вкусной еды',
        'after fighting': 'После драки',
        'after causing trouble': 'Напроказничав,',
        'after arguing': 'После спора',
        'after being extravagant': 'Позволив себе немного роскоши,',
        'after wandering': 'После странствий',
        'after helping somebody': 'Оказав кому-то помощь,',
        'after thinking abstractly': 'Поразмыслив об отвлечённых вещах,',
    }
    statuses = {
        'not distracted': 'но {ему|ей|ему} это не мешает',
        'unfocused': 'и {ему|ей|ему} трудно собраться',
        'distracted': 'и это {его|её|его} отвлекает',
        'badly distracted': 'и {он|она|оно} почти не может сосредоточиться',
    }
    data=t.dprep+t.tables['phrases']
    causes={r[2] for r in data if r[:2]==['D','needcause']}
    assert len(missing)==len(satisfied)==31 and missing.keys().isdisjoint(satisfied)
    assert missing.keys() | satisfied.keys() == causes, causes ^ (missing.keys() | satisfied.keys())
    for domain, mapping in [('needlack',missing),('needplus',satisfied),('lostfocus',statuses)]:
        for key, text in mapping.items():
            assert key.count('{X}')==text.count('{X}'),key
            t.domain(domain,key,text)
    t.pattern('{P} is {L@lostfocus} {W@needlack}.','{W}, {L}.')
    replacements={
        'needcause':{
            'after a lack of decent meals':'без возможности как следует поесть',
        },
        'needlvl':{
            'unfettered':'ни о чём не тревожится',
            'level-headed':'мыслит ясно',
            'untroubled':'{спокоен|спокойна|спокойно}',
            'unfocused':'с трудом сосредоточивается',
            'distracted':'то и дело отвлекается',
            'badly distracted':'почти не может сосредоточиться',
        },
        'needsum':{
            'very focused with satisfied needs':'Потребности удовлетворены. {Он|Она|Оно} предельно {сосредоточен|сосредоточена|сосредоточено}',
            'quite focused with satisfied needs':'Потребности удовлетворены. {Он|Она|Оно} хорошо {сосредоточен|сосредоточена|сосредоточено}',
            'somewhat focused with satisfied needs':'Потребности удовлетворены. Теперь {ему|ей|ему} немного легче сосредоточиться',
            'untroubled by unmet needs':'В целом {ему|ей|ему} ничто не мешает сосредоточиться',
            'unfocused by unmet needs':'Из-за неудовлетворённых потребностей {ему|ей|ему} трудно сосредоточиться',
            'distracted by unmet needs':'Из-за неудовлетворённых потребностей {он|она|оно} то и дело отвлекается',
            'badly distracted by unmet needs':'Из-за неудовлетворённых потребностей {он|она|оно} почти не может сосредоточиться',
        },
    }
    found=collections.defaultdict(set)
    for r in data:
        if r[0]!='D' or r[1] not in replacements:
            continue
        group,key=r[1:3]
        if key in replacements[group]:
            t.change(r,3,replacements[group][key],'D/'+group,key)
            found[group].add(key)
    for group,names in replacements.items():
        assert set(names)==found[group],(group,set(names)-found[group])
    t.pattern('Overall, {p} is {N@needsum}.','{N}.')
    t.pattern('{P} is {L@needlvl} {W@needplus}.','{W} {он|она|оно} {L}.')

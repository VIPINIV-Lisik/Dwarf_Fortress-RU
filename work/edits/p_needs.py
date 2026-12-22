from common import *

def apply(t):
    # Keep every need and its status in its own colour run. A satisfied need
    # is an event, while a frustrated one is an ongoing lack of something.
    causes = """После общения с людьми
После выпивки
После общения с божеством {X}
После медитации
Пока есть чем заняться,
Полюбовавшись произведениями искусства,
После занятий творчеством
После волнующих событий
Узнав что-то новое,
Побыв с семьёй,
Проведя время с друзьями,
Послушав умелого оратора,
Отдав дань традициям,
Поразмыслив о себе,
Повеселившись,
Позанимавшись ремеслом,
После боевой тренировки
Попрактиковавшись в своём деле,
Как следует отдохнув,
После свидания
Увидев животных,
Увидев могучего зверя,
Обзаведясь новой вещью,
После вкусной еды
После драки
Напроказничав,
После спора
Позволив себе немного роскоши,
После странствий
Оказав кому-то помощь,
Поразмыслив об отвлечённых вещах,""".splitlines()
    replacements={
        'needlack':{
            'after being unable to pray to {X}':'Невозможность помолиться божеству {X}',
            'after being unable to hear eloquent speech':'Нехватка искусных собеседников',
            'after being away from great beasts':'Отсутствие поблизости могучих зверей',
            'after a lack of decent meals':'Нехватка хорошей еды',
            'after being unable to wander':'Вынужденная оседлость',
            'after being unable to practice a craft':'Вынужденный перерыв в ремесле',
            'after being unable to admire art':'Нехватка искусства',
            'after being unable to help anybody':'Невозможность помочь другим',
            'after a lack of abstract thinking':'Нехватка времени на отвлечённые размышления',
        },
        'lostfocus':{
            'not distracted':'{его|её|его} пока не отвлекает',
            'unfocused':'мешает {ему|ей|ему} собраться',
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
    data=t.dprep+t.tables['phrases']
    lack={r[2] for r in data if r[:2]==['D','needlack']}
    good=[r for r in data if r[:2]==['D','needcause'] and r[2] not in lack]
    assert len(lack)==len(good)==len(causes)==31
    for r,txt in zip(good,causes):
        assert ('{X}' in r[2])==('{X}' in txt)
        t.domain('needplus',r[2],txt)
    found=collections.defaultdict(set)
    for r in data:
        if r[0]!='D' or r[1] not in replacements:continue
        group,key=r[1:3]
        if key in replacements[group]:
            t.change(r,3,replacements[group][key],'D/'+group,key)
            found[group].add(key)
    for group,names in replacements.items():assert set(names)==found[group],(group,set(names)-found[group])
    t.pattern('Overall, {p} is {N@needsum}.','{N}.')
    t.pattern('{P} is {L@needlvl} {W@needplus}.','{W} {он|она|оно} {L}.')

from common import *
def apply(t):
    old=[r for r in t.tables['phrases'] if r[:2]==['D','needcause']]
    lack="""Нехватка общения
Отсутствие выпивки
Невозможность помолиться божеству по имени {X}
Невозможность помолиться
Безделье
Отсутствие произведений искусства
Нехватка творчества
Однообразие жизни
Нехватка новых знаний
Разлука с семьёй
Разлука с друзьями
Нехватка красноречивых собеседников
Отступление от традиций
Нехватка времени на самоанализ
Нехватка веселья
Невозможность заняться ремеслом
Отсутствие боевых тренировок
Недостаток практики
Нехватка отдыха
Отсутствие романтических отношений
Разлука с животными
Отсутствие великих зверей поблизости
Нехватка новых вещей
Нехватка вкусной еды
Невозможность подраться
Невозможность напроказничать
Нехватка споров
Нехватка роскоши
Невозможность путешествовать
Невозможность помогать другим
Недостаток отвлечённых размышлений""".splitlines()
    ix=0
    for _,_,k,v in old:
        if not v.startswith(('без ','вдали от ','из-за ')):continue
        txt=lack[ix]
        t.domain('needlack',k,txt)
        ix+=1
    assert ix==len(lack)
    t.pattern('{P} is {L@lostfocus} {W@needlack}.','{W} {L}.')
    for k,v in [
        ('not distracted','пока не мешает {ему|ей|ему} сосредоточиться'),
        ('unfocused','мешает {ему|ей|ему} собраться'),
        ('distracted','отвлекает {его|её|его} от дел'),
        ('badly distracted','сильно отвлекает {его|её|его} от дел')]:
        t.domain('lostfocus',k,v)
    for r in t.tables['phrases']:
        if r[:2]==['D','mstate'] and r[2].startswith(' is '):
            for p in ('he','she','it'):t.domain('mstate',' is '+p+r[2][3:],r[3])
    t.pattern('{P} {A@mact} {W@mwhen}{p} is {p} surprised.', '{P} {A}{W}{удивлён|удивлена|удивлено}.')
    t.lines("""
Greet listener|Поприветствовать собеседника
Bypass greeting (new menu)|Сразу перейти к делу
Keywords: |Поиск по словам. 
Click a creature to start a new conversation|Выберите, с кем заговорить
Select your combat preferences.|Выберите тактику боя
Attack Preference|Способ атаки
Dodge Preference|Уклонение
Charge Defense|Защита от натиска
Swimming Preference|Стиль плавания
 Attack Preference| Способ атаки
 Dodge Preference| Уклонение
 Charge Defense| Защита от натиска
 Swimming Preference| Стиль плавания
Dark Pits|Тёмные ямы
Dark pits|Тёмные ямы
Dark Fortress|Тёмная крепость
Dark Ямы|Тёмные ямы
possible comrade|возможный соратник
This event occurred on the |Дата события — 
This is common knowledge where you are from.|В родных краях об этом знают все.
  [C:7:0:0]This is common knowledge where you are from.|  [C:7:0:0]В родных краях об этом знают все.
Centered on location|К месту события
: Toggle line|. Показать путь
You have known this person your entire life.|Вы знакомы всю жизнь.
You have known each other your entire lives.|Вы знакомы с детства.
ruler|правитель
""")


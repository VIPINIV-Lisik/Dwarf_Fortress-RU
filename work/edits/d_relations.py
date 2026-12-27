from common import *
def apply(t):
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


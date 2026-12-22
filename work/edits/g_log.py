from common import *
def apply(t):
    t.lines("""
Sites|Места
People|Персоны
Actors|Участники
Keywords: |Метки: 
 Showing all| Все записи
 Showing pin,last| Закреплённые и новые
You worship this figure.|Вы почитаете это божество.
You've known this person your entire life.|Вы знакомы всю жизнь.
You have recently encountered one of these creatures.|Недавно вам встречалось такое существо.
You have encountered these creatures in the past but not recently.|Когда-то вы встречали таких существ.
Ask for the whereabouts of |Узнать, где 
Ask for directions to |Узнать путь в 
Ask about the structure you are in|Расспросить об этом здании
Ask about this site's neighbors and trade partners|Расспросить о соседях и торговых партнёрах
Ask about the listener's master or boss|Расспросить о хозяине или начальнике собеседника
Ask about the listener's schemes and plots|Узнать о замыслах собеседника
Ask about the local ruler|Расспросить о местном правителе
Ask about available services, drinks, rooms, etc.|Узнать об услугах и свободных комнатах
""")
    for s in ('Узнать, где the {A}','Узнать, где {A}','Ask for the whereabouts of {A}'):
        t.pattern(s,'Узнать, где {A}')
    for s in ('Узнать путь в {A}','Ask for directions to {A}'):
        t.pattern(s,'Узнать путь в {A:acc}')


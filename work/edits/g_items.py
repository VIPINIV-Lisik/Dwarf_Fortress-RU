from common import *
def apply(t):
    t.lines("""
With what do you want to interact?|С чем вы хотите взаимодействовать?
Move the cursor to view and press |Для осмотра наведите курсор. Нажмите 
 to interact.| для взаимодействия.
View |Осмотреть 
Drop |Выбросить 
Throw |Метнуть 
Throw by |Бросить с помощью 
Throw at |Метнуть в 
Name the |Дать имя — 
Put in |Убрать в 
Eat |Съесть 
Drink |Выпить 
What will you do with |Как поступить с предметом — 
a recital of |чтение произведения 
an improvised recital of |импровизированное чтение произведения 
""",'existing')
    t.lines("""
Move the cursor to view and press |Наведите курсор и нажмите 
Move the cursor to view and press|Наведите курсор и нажмите
 to interact.| для взаимодействия.
to interact.|для взаимодействия.
What will you do with |Для чего вам 
What will you do with|Для чего вам
What will you do with the|Для чего вам
What will you do with the |Для чего вам 
What will you do with an |Для чего вам 
What will you do with a |Для чего вам 
the *?|*?
the *|*
the | 
Move the cursor to view and press Enter to interact.|Наведите курсор и нажмите Enter, чтобы взаимодействовать.
Move the cursor to view and press *|Наведите курсор и нажмите *
* to interact.|* для взаимодействия.
With *|У кого — *
What will you do with the *|Как поступить с предметом — *
What will you do with a *|Как поступить с предметом — *
What will you do with an *|Как поступить с предметом — *
What will you do with *|Как поступить с предметом — *
Как поступить с предметом — the *|Как поступить с предметом — *
Как поступить с предметом — a *|Как поступить с предметом — *
Как поступить с предметом — an *|Как поступить с предметом — *
Put in *|Вместилище — *
Убрать в *|Вместилище — *
Л. клик для перемещ.|Шаг левой кнопкой
П. клик для перемещ.|Шаг правой кнопкой
Needs: Тупой камешек *|Нужно: Камешек *
Needs: Растительная ветка *|Нужно: Ветка *
Нужно: Тупой камешек *|Нужно: камешек *
Нужно: Растительная ветка *|Нужно: ветка *
You начинаете *|Вы начинаете *
You заканчиваете *|Вы заканчиваете *
You начинаете импровизированное чтение произведения *|Вы с ходу читаете произведение *
You *|Вы *
""",'ui')
    # Both the raw and mixed-language variants can reach the renderer.
    for src,dst in [('View','Осмотреть'),('Смотреть','Осмотреть'),('Осмотреть','Осмотреть'),('Надеть','Надеть'),('Wear','Надеть'),('Drop','Выбросить'),('Выбросить','Выбросить'),('Remove','Снять'),('Снять','Снять'),('Throw','Метнуть'),('Метнуть','Метнуть'),('Есть','Съесть'),('Съесть','Съесть'),('Eat','Съесть'),('Выпить','Выпить'),('Drink','Выпить'),('Empty','Опустошить'),('Опустошить','Опустошить'),('Get','Взять'),('Взять','Взять'),('Fill','Наполнить'),('Наполнить','Наполнить')]:
        for article in ['the','a','an']:
            t.term(src+' '+article+' *',dst+' — *','ui')
    for s,ru in zip(['SW','NW','SE','NE','S','E','N','W'],['ЮЗ','СЗ','ЮВ','СВ','Ю','В','С','З']):
        for left in ('Make Campfire','Развести костёр','Развести костер'):
            t.term(left+' ('+s+')','Развести костёр ('+ru+')','ui')
        t.term('* ('+s+')','* ('+ru+')','ui')
    for x in ('the ','a ','an ',''):
        t.pattern('What will you do with '+x+'{I}?','Предмет «{I}». Что сделать?')
    t.pattern('the {I}?','«{I}»?')


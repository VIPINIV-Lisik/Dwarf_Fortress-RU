from common import *
def apply(t):
    t.lines("""
Left click to move|Шаг левой кнопкой
Right click to move|Шаг правой кнопкой
Right click when done|Закончите правой кнопкой
Grab Waterskin|Взять бурдюк
Make Campfire|Развести костёр
Cannot see dawn.|Отсюда не видно рассвета.
Visual Stealth (w/o Skill)|Скрытность без учёта навыка
Quick movement and other actions decrease stealth.|Быстрые движения и другие действия выдают вас.
Visual Stealth Factors|Что влияет на скрытность
By Obstacle|Укрытие рядом
No Suitable Vegetation|Нет густой растительности
Large Non-Prone Profile|Крупный, стоит
Average Non-Prone Profile|Среднего роста, стоит
Very Large Non-Prone Profile|Очень крупный, стоит
Huge Non-Prone Profile|Огромный, стоит
You will wait, staying awake until dawn.|Вы дождётесь рассвета без сна.
You will sleep as necessary until dawn.|Вы отдохнёте до рассвета и поспите, если устали.
You will sleep as necessary for |Вы отдохнёте и при желании поспите 
You will wait, staying awake for |Вы проведёте без сна 
consumed|расходуется
not consumed|сохранится
, consumed|, расходуется
, not consumed|, сохранится
""")
    for x,y in [('you move?','будете двигаться?'),('How will you move?', 'Как будете двигаться?'),('Как you move?', 'Как будете двигаться?'),('How will we move?', 'Как будем двигаться?'),('Sleep','Спать'),('Wait','Ждать'),('Go ahead','Начать'),('Duration','Длительность'),('in hours','в часах'),('Burden:','Груз:'),('Speed:','Скорость:'),('Needs:','Нужно:'),('You','Вы'),('You!','Вы!'),('You will sleep as necessary','Вы поспите, если захотите'),('Until dawn','До рассвета'),('At dawn','На рассвете'),('Sharp small rock','Заострённый камень'),('Тупой камешек','Камешек'),('Растительная ветка','Ветка'),('Blunt small rock','Камешек'),('Plant branch','Ветка'),('Empty waterskin','Пустой бурдюк'),('Filled waterskin','Полный бурдюк')]:
        for a,b in [('',''),(' ',''),('',' '),(' ',' ')]:
            t.term(a+x+b,a+y+b,'ui')
    for src,dst in [('Speed: ','Скорость: '),('Burden: ','Груз: '),('Needs: ','Нужно: '),('Filled waterskin (','Полный бурдюк ('),('Empty waterskin (','Пустой бурдюк ('),('water [','вода [')]:
        t.term(src+'*',dst+'*','ui')
    t.lines("""
Тупой камешек [расходуется]|Камешек [расходуется]
Тупой камешек [сохранится]|Камешек [сохранится]
Растительная ветка [расходуется]|Ветка [расходуется]
""",'ui')
    numbers='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four'.split()
    for i,spelling in enumerate(numbers):
        time=str(i)+' '+('час' if i in (1,21) else 'часа' if i in (2,3,4,22,23,24) else 'часов')
        words=spelling+' '+('hour' if i==1 else 'hours')
        for w in dict.fromkeys((words,words.replace('-',' '))):
            t.term(w+'.',time+'.','ui')
            for typ,dst in [('You will wait, staying awake for ','Вы проведёте без сна '),('You will sleep as necessary for ','Вы отдохнёте и при желании поспите ')]:
                t.term(typ+w+'.',dst+time+'.','ui')
                t.term(dst+w+'.',dst+time+'.','ui')
    t.lines("""
Fill waterskin|Наполнить бурдюк
You will wait, staying awake for *|Вы проведёте без сна *
You will sleep as necessary for *|Вы отдохнёте и при желании поспите *
""","ui")


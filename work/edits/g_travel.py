def apply(t):
    t.terms_tsv('travel.tsv', layer='both')
    # All named Adventure bindings except the four camera commands,
    # whose direction and speed are shared with other modes in x_options.
    t.terms_tsv('adventure-keys.tsv', layer='existing')
    t.terms_tsv('nearby-actions.tsv', layer='existing')
    for x,y in [('you move?','будете двигаться?'),('How will you move?', 'Как будете двигаться?'),('Как you move?', 'Как будете двигаться?'),('How will we move?', 'Как будем двигаться?'),('Sleep','Спать'),('Wait','Ждать'),('Go ahead','Начать'),('Duration','Длительность'),('in hours','в часах'),('Burden:','Груз:'),('Speed:','Скорость:'),('Needs:','Нужно:'),('You','Вы'),('You!','Вы!'),('You will sleep as necessary','Вы поспите, если понадобится'),('Until dawn','До рассвета'),('At dawn','На рассвете'),('Sharp small rock','Заострённый камень'),('Тупой камешек','Камешек'),('Растительная ветка','Ветка'),('Blunt small rock','Камешек'),('Plant branch','Ветка'),('Empty waterskin','Пустой бурдюк'),('Filled waterskin','Полный бурдюк')]:
        for a,b in [('',''),(' ',''),('',' '),(' ',' ')]:
            t.term(a+x+b,a+y+b,'ui')
    for src,dst in [('Speed: ','Скорость: '),('Burden: ','Груз: '),('Needs: ','Нужно: '),('Filled waterskin (','Полный бурдюк ('),('Empty waterskin (','Пустой бурдюк ('),('water [','вода [')]:
        t.term(src+'*',dst+'*','ui')
    t.lines("""
Тупой камешек [расходуется]|Камешек [расходуется]
Тупой камешек [сохранится]|Камешек [сохранится]
Растительная ветка [расходуется]|Ветка [расходуется]
""",'ui')
    t.term(' Go ahead',' Начать','exe')
    # Older saves and partial UI translations use these prefixes as lookup keys.
    wait='You will wait, staying awake for ', 'Вы проведёте без сна ', 'Вы проведёте {} без сна.'
    sleep='You will sleep as necessary for ', 'Вы отдохнёте и при желании поспите ', 'Вы отдохнёте {} и поспите, если понадобится.'
    numbers='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty twenty-one twenty-two twenty-three twenty-four'.split()
    for i,spelling in enumerate(numbers):
        time=str(i)+' '+('час' if i in (1,21) else 'часа' if i in (2,3,4,22,23,24) else 'часов')
        words=spelling+' '+('hour' if i==1 else 'hours')
        for w in dict.fromkeys((words,words.replace('-',' '))):
            t.term(w+'.',time+'.','ui')
            for prefix,prior,pattern in (wait,sleep):
                text=pattern.format(time)
                t.term(prefix+w+'.',text,'ui')
                t.term(prior+w+'.',text,'ui')
    t.lines("""
Fill waterskin|Наполнить бурдюк
You will wait, staying awake for *|Вы будете бодрствовать *
You will sleep as necessary for *|Вы отдохнёте и при необходимости поспите *
""","ui")


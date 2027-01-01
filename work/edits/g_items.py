def apply(t):
    # L25179 qualifies water. The standalone material "salt" is unchanged.
    t.term('salt ','солёная ','exe')
    t.terms_tsv('item-actions.tsv', layer='existing')
    t.terms_tsv('item-ui.tsv', layer='ui')
    # Both the raw and mixed-language variants can reach the renderer.
    for src,dst in [('View','Осмотреть'),('Смотреть','Осмотреть'),('Осмотреть','Осмотреть'),('Надеть','Надеть'),('Wear','Надеть'),
                    ('Drop','Бросить на землю'),('Выбросить','Бросить на землю'),
                    ('Remove','Снять'),('Снять','Снять'),('Throw','Метнуть'),('Метнуть','Метнуть'),('Есть','Съесть'),('Съесть','Съесть'),('Eat','Съесть'),('Выпить','Выпить'),('Drink','Выпить'),('Empty','Опустошить'),('Опустошить','Опустошить'),('Get','Взять'),('Взять','Взять'),('Fill','Наполнить'),('Наполнить','Наполнить')]:
        for article in ['the','a','an']:
            t.term(src+' '+article+' *',dst+' — *','ui')
    for s,ru in zip(['SW','NW','SE','NE','S','E','N','W'],['ЮЗ','СЗ','ЮВ','СВ','Ю','В','С','З']):
        for left in ('Make Campfire','Развести костёр','Развести костер'):
            t.term(left+' ('+s+')','Развести костёр ('+ru+')','ui')
        t.term('* ('+s+')','* ('+ru+')','ui')
    for x in ('the ','a ','an ',''):
        t.pattern('What will you do with '+x+'{I}?','Предмет «{I}». Что сделать?')
    t.pattern('the {I}?','«{I}»?')


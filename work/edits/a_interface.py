from common import read
from edits._glossary import BUILDINGS


def apply(t):
    t.terms_tsv('interface.tsv', layer='both')
    t.terms_tsv('mod-menu.tsv', layer='existing')
    # Keep controls and syntax intact; support the actual line chunks from narrow UI columns.
    t.terms_tsv('interface-ui.tsv', layer='ui')
    # These are building labels. Do not change 'Market', shop names or raw orders.
    for key in ('Depot', 'Trade Depot', 'Trade depot', 'Millstone', 'millstone', ' animal trap'):
        noun = BUILDINGS[key.strip().lower()]
        label = noun.capitalize() if key[0].isupper() else noun
        t.term(key, key.replace(key.strip(), label), 'existing')
    # Singular жёрнов and plural жернова have different stress. Preserve the
    # unaccented Russian lookup keys for old orders.
    for row in t.tables['agree']:
        if row[:2] == ['N', 'millstone']:
            t.change(row, 3, BUILDINGS['millstone'], 'agree/N', row[1])
    for row in t.tables['jobitems']:
        if row[0] == 'N' and row[1] in ('millstone', 'millstones'):
            t.change(row, 2, BUILDINGS['millstone'], 'jobitems/N', row[1])
    for en,ru in [('From ','Из '),('  You are a','  Ваша вера —'),('You are a ','Вы — '),('N/A','Любое'),('male ','(м.) '),('female ','(ж.) '),(' event',' соб.'),(' events',' соб.'),('d. ','ум. '),('b. ','род. ')]:
        t.term(en,ru)
    # The origin buttons are pre-wrapped to 15 columns, sometimes retaining a space.
    for a,b in [
        ('Chosen mode is|only available|in worlds with|developed|religions.|There are no|temples|available.  Try|an older world.',
         'Избраннику|нужен мир,|в котором уже|развиты|религии.|Здесь нет|храмов.|Выберите мир|постарше.'),
        ('For the most|freedom.  All|features are|accessible but|you\'ll receive|no direction.',
         'Вам доступно|всё. Куда идти|и чем заняться,|решаете сами.|Подсказок о|цели не будет.'),
        ('Difficulty only|affects|starting skills|and equipment.',
         'Сложность|влияет на|навыки и вещи|в начале игры.')]:
        for en,ru in zip(a.split('|'),b.split('|')):
            for suffix in ('',' ','  '):
                t.term(en+suffix,ru+suffix,'ui')
    for c,trans in [('N','С'),('S','Ю'),('W','З'),('E','В')]:
        for x in ('','N','S','E','W'):
            for y in ('','N','S','E','W'):
                k=x+y+c
                if k in ['NNW','NNE','WNW','WSW','ENE','ESE','SSW','SSE','NE','NW','SE','SW']:
                    t.term(k,k.translate(str.maketrans('NSEW','СЮВЗ')),'ui')
    # Preserve the credit names, legal strings, copyrights and marker format.
    c=read(t.original/'data/credits.txt')
    credit={
    '*Created By':'*Авторы игры','*Artwork':'*Художники','*Audio Director':'*Звукорежиссёр','*Music By':'*Музыка',
    '*Lead Audio Programmer':'*Ведущий программист звука','*Lead Sound Designer':'*Ведущий звукорежиссёр',
    '*Programmer':'*Программирование','*Captain':'*Руководство','*Commmunications':'*Связи с общественностью','*Illustrator':'*Иллюстрации','*Trailers':'*Трейлеры','*Initial Playtesting':'*Первые испытания игры',
    '*Lots of HTML/IT stuff':'*Сайт и техническая поддержка','*First Mac port':'*Первая версия для Mac','*SDL port, additional changes':'*Переход на SDL и другие доработки','*OpenGL upgrade to this millenium, additional changes':'*Обновление OpenGL и другие доработки','*Additional changes for the SDL Port':'*Доработка версии для SDL','*DF 2010 Playtesting':'*Тестирование версии 2010 года','*Bug Tracker Managers':'*Ведение журнала ошибок','*Premium DF Playtesting':'*Тестирование графической версии','*UX Advisor':'*Консультации по интерфейсу','*Special Thanks':'*Особая благодарность',
    'Thank you to all of our supporters over the years,':'Спасибо всем, кто поддерживал нас все эти годы,',
    'and everybody who has helped out on the forum and':'помогал на форуме и за его пределами.',
    'elsewhere to keep the project afloat these two':'Благодаря вам проект живёт',
    'decades.':'вот уже два десятилетия.'}
    t.updatefile('data/credits.txt', '\n'.join(credit.get(line, line) for line in c.split('\n')))

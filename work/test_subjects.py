"""Use the names and part-of-speech indices of actual world objects in book tests."""

import json

from common import W, dec, enc, read
from test_grammar import lua_init

COLLECTIONS=('site','region','entity','building','poetic_forms','musical_forms','dance_forms','hf')
WORLDS={50:'classicAenglish',40:'classicAdfhack',41:'classicBdfhack',42:'classicBenglish',
        34:'classicAfull',35:'classicBfull',36:'shortAdfhack',37:'pocketAenglish'}


def records(n):
    p=W/'screens'/f'tryGenAccess{n}'
    assert read(p/'status.txt').strip().endswith('test finished')
    assert json.loads((p/'audit.json').read_text('utf8'))['unchanged_test_save_files']>0
    return [r.split('\t') for r in read(p/'subjects.txt').split('\n') if '\t' in r]


def name(L,row):
    kind,id,native,english,first,nick,language,form,sex,parts=row
    tags=[tuple(map(int,item.split(':'))) for item in parts.split(',')]
    return L.table_from({b'words':dict(enumerate(i for i,t in tags)),
                         b'parts_of_speech':dict(enumerate(t for i,t in tags)),
                         b'first_name':enc(first),b'nickname':enc(nick),
                         b'language':int(language),b'type':int(form),b'has_name':True},recursive=True)


def populate(L,g,n):
    entries=records(n)
    words={word for row in entries if row[0]=='book' for word in row[2].split()}
    add=g[b'register_subject']
    assert add,'missing name handler'
    for row in entries:
        if row[0] not in COLLECTIONS:
            continue
        if row[0]=='hf' and row[3].partition(' ')[0] not in words:
            continue
        sex=int(row[8]) if row[8] in ('0','1') else -1
        add(enc(row[0]),name(L,row),enc(row[3]),enc(row[2]),sex)
    return {row[2] for row in entries if row[0]=='book'}


def check():
    L,_,g,h=lua_init()
    populate(L,g,50)
    for en,ru in [
        ("The Student's Cruelstokers",'Жестокие Кочегары для учащихся'),
        ('Question Calleddemons','Призванные Демоны под вопросом'),
        ('Question Riversongs','Рекопесни под вопросом'),
        ('Common Sense Admiredell','Дивнолесная Долинка с точки зрения здравого смысла'),
        ('Osime Sunnymasters','Осиме Амийаитера'),
        ('A Record of Osime Sunnymasters','Запись об Осиме Амийаитере'),
        ('The Knowledge of AsЙn Lancermoistened','Познание Асен Кивишидаш'),
        ('Reflections on The Cheerful Gloves','Размышления над сообществом «Весёлые Перчатки»'),
        ('Question Newunknown','Question Newunknown'),
        ('Umbraswallowed: The Truth','Правда о поселении «Проглоченный Полумрак»'),
        ('The Knowledge of Umbraswallowed','Познание поселения «Проглоченный Полумрак»'),
        ('Башня: Brief История','Краткая история башни'),
        ('Дерево: Brief Introduction','Кратко о деревьях'),
        ('Гоблин: Brief Introduction','Кратко о гоблинах'),
        ('The Goblin: A Brief Introduction','Кратко о гоблинах'),
        ('Восхождение of Солнце: Brief История','Краткая история восхода Солнца'),
        ('Tickorder: Полное руководство','Клещепорядок. Полное руководство'),
        ('Kib Basementstrikes: Полное руководство','Киб Ушатабод. Полное руководство'),
        ('Ironlanced: Новый подход','Вскрытое Железо. Новый подход'),
        ('Umbraswallowed: Истина','Правда о поселении «Проглоченный Полумрак»'),
        ('Unregistered: Новый подход','Unregistered: Новый подход'),
    ]:
        got=dec(g[b'booktitle'](enc(en)))
        assert got==ru,(en,ru,got)
        assert dec(g[b'booktitle'](enc(ru)))==ru,ru
    g[b'clear_subjects']()
    assert g[b'booktitle'](enc('Ironlanced: Новый подход'))==enc('Ironlanced: Новый подход')
    assert g[b'booktitle'](b'Osime Sunnymasters')==b'Osime Sunnymasters'
    print('Guarded, world-specific place, community and historical figure names OK')


if __name__=='__main__':
    check()

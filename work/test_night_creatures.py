"""Reconstruct the candidates available to a Legends page in an English save."""

import re

from common import W, dec, enc
from history_rows import glob_pages, page_file
from leg_corpus import Page
from test_grammar import lua_init
from test_subjects import name, records


def world(probe=70):
    L,_,g,h=lua_init()
    rows=records(probe)
    actors={}
    for v in rows:
        if v[0] in ('site','building','region','entity'):
            g[b'register_subject'](enc(v[0]),name(L,v),enc(v[3]))
        if v[0]!='hf' or not v[4] or len(v[3].split())!=2:
            continue
        n=name(L,v)
        n[b'label'],n[b'native']=enc(v[3]),enc(v[2])
        actors[v[1]]=L.table_from({b'name':n,b'id':int(v[1]),b'sex':int(v[8])})
    L.globals()[b'figures']=L.table_from(list(actors.values()))
    L.execute(b"""df={global={world={history={figures=figures}}}}
    dfhack={translation={translateName=function(n,en) return en and n.label or n.native end}}""")
    return L,g,h,actors


def check():
    L,g,h,actors=world()
    def prose(s):
        return dec(g[b'english_prose'](enc(s)))
    raw='This night creature was first created by the dwarvennecromancer Asmel Tombcircled of Trampledpaint after horrible experiments on the elf Acithi Hailedhills in Waxedend in the year 75.'
    expect=('В 75-м году дварф-некромант Асмел Ракустошур из поселения «Растоптанная Краска» провела '
            'чудовищные опыты над эльфом по имени Акити Билилема в поселении «Навощённый Конец». '
            'Так появилось первое ночное создание этого вида.')
    assert prose(raw)==expect,(prose(raw),expect)
    for old,new in [('Asmel Tombcircled','Someone Else'),('Acithi Hailedhills','Acithi Uncertain'),
                    ('Waxedend','NewUnknown'),('necromancer','visitor'),('the elf','the unknown')]:
        sentence=raw.replace(old,new)
        assert prose(sentence)==sentence,(sentence,prose(sentence))
    assert prose(expect)==expect
    data=W/'screens/classicPeopleDetail1'
    texts={}
    for file in glob_pages(data, 'lex1p*.txt'):
        if b'created' not in page_file(file).read_bytes():
            continue
        result=Page(file).paras[0].text
        parts=re.findall(r'This (?:ночное создание|night creature) was first created[^.]+\.',result)
        if not parts:
            continue
        for part in parts:
            translated=prose(part)
            assert not re.search('[a-zA-Z]',translated),(file.name,part,translated)
            assert re.findall('[0-9]+',part)==re.findall('[0-9]+',translated)
            assert ('случайно' in translated)==('accidentally' in part)
            assert 'первое ночное создание' in translated
            assert translated.count('«')==translated.count('»')==2
            assert prose(translated)==translated
            texts[part]=translated
    assert len(texts)>=12,len(texts)
    # A nickname must not be mistaken for the historical creator's name.
    g[b'clear_subjects']()
    for v in records(70):
        if v[0]=='site':
            g[b'register_subject'](enc('site'),name(L,v),enc(v[3]))
    actors['684'][b'name'][b'nickname']=enc('Авторское имя')
    assert prose(raw)==raw
    print('Origins with named creators, subjects, places and dates',len(texts),'OK')


if __name__=='__main__':
    check()

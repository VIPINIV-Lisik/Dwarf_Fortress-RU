import re

from common import BUILD, REP, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def run():
    _,_,G,tr=lua_init()
    def say(s):
        return dec(tr[b'embedded_speech'](enc(s)))
    def label(s):
        return dec(tr[b'announcement'](enc(s),False))
    rows_=[r.split('\t') for r in read(BUILD/'df-ru/adaptation/say.tsv').splitlines() if r]
    expected=dict(rows_)
    assert len(rows_)==len(expected)>1500
    count=0
    missing=[]
    for en,ru in rows_:
        assert label(en)==ru,(en,ru,label(en))
        for first,last in [('', ''),('Добрый день!  ',''),('Кто там?  ', '  До встречи.')]:
            text=first+en+last
            actual=say(text)
            target=' '.join((first+ru+last).split())
            if actual!=target:
                missing.append((text,actual,target))
            count+=1
        assert not re.search('[a-zA-Z{}]',ru)
    # A name, a partial sentence and punctuation inside a quotation should
    # never be mistaken for separate dialogue lines.
    for title in ['Всем привет!','Я — John.','А вы видели «Help!»?', 'My name is Help!',
                  'Приветствую, Рал. Будьте осторожны.', 'Странник знает слово Never!']:
        assert say(title)==title,title
    warning='Traveling alone in the wilds?!  You know better than that.'
    actor='The дварфийский ребёнок Сарвеш Итебумер (к the генерал Зулбан Кибурмим): '
    pre='Приветствую. Как хорошо вас видеть.  '
    line=label(actor+pre+warning)
    assert 'В одиночку по диким землям?! Вы же знаете, как это опасно.' in line,line
    assert 'Сарвеш Итебумер (кому — генерал Зулбан Кибурмим):' in line,line
    assert label(line)==line
    assert expected['Been in any good scraps today?']=='Довелось сегодня хорошо подраться?'
    assert expected["Don't waste my time."]=='Не тратьте моё время.'
    print('Embedded dialogue',len(expected),'lines',count,'combinations. Misses',len(missing))
    write(REP/'embedded-miss.tsv',to_tsv(missing))
    for line in missing[:4]:
        print(str(line)[:192])
    return not missing
if __name__=='__main__':
    assert run()

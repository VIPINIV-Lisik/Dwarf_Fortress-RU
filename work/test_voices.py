import collections
import re
import sys

from common import BUILD, dec, enc, load_terms, rows, term_rows
from evidence import Evidence
from test_grammar import lua_init


def templates(tr):
    rules=[r[1:] for r in rows('phrases',BUILD) if r[0]=='T']
    texts={k:v for k,v in rules}
    idx=[k for k,_ in rules]
    counts=collections.Counter()
    for key, dest in load_terms('nearby-remarks.tsv').items():
        assert texts[key]==dest
        slots=set(re.findall(r'\{([A-Z])',key))
        if '{T@qtheme}' in key:
            slots.remove('T')
        assert set(re.findall(r'\{([A-Z])',dest))==slots,(key,dest)
        visible=re.sub(r'\{[^{}]*\}','',dest)
        assert not re.search(r'[a-zA-Z]|\(\)|\{|\}',visible),dest
        counts['remarks']+=1
    for role, *_ in term_rows('relative-remarks.tsv', 4):
        for fmt in ['My {} was expelled.','I am together with my {}.','I am reunited with my {}.','I was attacked by my own dead {}.']:
            direct=fmt.format(role)
            assert idx.index(direct)<idx.index(fmt.format('{X}')),direct
            assert not re.search(r'[a-zA-Z{}()]',texts[direct])
            counts['relatives']+=1
    for kind in ['burial','dining','sleeping','office']:
        base='Somebody has better {} arrangements than I do.'
        assert idx.index(base.format(kind))<idx.index(base.format('{A@qarr}'))
        counts['arrangements']+=1
    assert sum(counts.values())==118,counts
    for en,ru in [('I am separated from {X}.','Лорбам Горнобоева и я разлучены.'),
                  ('I made friends with {X}.','Лорбам Горнобоева и я подружились.'),
                  ('I got into an argument with {X}.','Лорбам Горнобоева и я поспорили.')]:
        assert texts[en].replace('{X}','Лорбам Горнобоева')==ru
    speaker='The генерал Зулбан Кибурмим (к the гоблин ткач Смунсту Золакоснунг)'
    joke='Так вот, люди-питоны and the гигантский бушмейстер...'
    src=speaker+': '+joke
    got='Генерал Зулбан Кибурмим (кому — гоблин-ткач Смунсту Золакоснунг): Так вот, люди-питоны и гигантский бушмейстер...'
    cases=[(src,got),
           ('The королева-консорт Тикут Ликотэстил: Приветствую Ликот. Да здравствует наше общее дело!',
            'Королева-консорт Тикут Ликотэстил: Приветствую, Ликот. Да здравствует наше общее дело!'),
           ('Голос: Приветствую вас, благородный дварф.','Голос: Приветствую вас, благородный дварф.'),
           ('Вы: Приветствую тебя!','Вы: Приветствую тебя!'),
           ('The дварфийский ребёнок Сарвеш Итебумер: Приветствую Рал.','Дварфийский ребёнок Сарвеш Итебумер: Приветствую, Рал.')]
    for en,ru in cases:
        for s in (en,ru):
            actual=dec(tr[b'announcement'](enc(s),False))
            assert actual==ru,(en,ru,actual)
            counts['greetings and jokes']+=1
    play=[('The дварфийский ребёнок Сарвеш Итебумер начинает играют в выдуманные миры.',
           'Дварфийский ребёнок Сарвеш Итебумер начинает играть понарошку.'),
          ('The дварфийский ребёнок Сарвеш Итебумер begins playing make believe.',
           'Дварфийский ребёнок Сарвеш Итебумер начинает играть понарошку.'),
          ('Некоторые дети начинаете играют в выдуманные миры.',
           'Некоторые дети начинают играть понарошку.'),
          ('Some children begin playing make believe.','Несколько детей начинают играть понарошку.'),
          ('Некоторые дети начинаете играть с игрушкой.','Некоторые дети начинают играть с игрушкой.'),
          ('Исполнители начинаете танцевать.','Исполнители начинают танцевать.')]
    for en,ru in play:
        actual=dec(tr[b'announcement'](enc(en),False))
        assert actual==ru,(en,ru,actual)
        counts['activity']+=1
    short=dec(tr[b'announcement'](enc(src),True))
    assert len(short)<len(got) and 'Зулбан Кибурмим' in short and 'Смунсту Золакоснунг' in short
    assert not re.search('[a-zA-Z]',short)
    print('Voice patterns',dict(counts))

def live(tag,tr):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    said=t.table('said')
    w,h,screen=t.snap('journal')
    _,_,again=t.snap('journalAgain')
    entries=[r for r in said if r[:2]==['journal','2']]
    second=[r for r in said if r[:2]==['journalAgain','2']]
    ok(len(entries)>0 and [r[2:] for r in entries]==[r[2:] for r in second],'journal stability')
    grouped=collections.defaultdict(list)
    for r in entries:
        grouped[r[3]].append(r)
    first=h-6-len(entries)
    x=w//2-49
    ok(first>4 and 'Сообщения' in screen[first-2] and 'Готово' in screen[first-2],'heading',first)
    def clean(s):return ' '.join(s.split())
    for message_rows in grouped.values():
        raw=message_rows[0][4]
        expect=clean(dec(tr[b'announcement'](enc(raw),False)))
        brief=clean(dec(tr[b'announcement'](enc(raw),True)))
        got=[]
        for r in message_rows:
            y=first+int(r[2])
            label=screen[y][x:x+100].strip()
            ok(label==again[y][x:x+100].strip(),'redraw',y,label)
            ok(not re.search(r'[a-zA-Z]|\{[A-Z]',label),'mixed dialogue',y,label)
            got.append(label)
            stats['rows']+=1
        visible=clean(' '.join(got))
        ok(visible and visible in (expect,brief),'report',raw,visible,expect,brief)
        if 'Приветствую, ' in visible:
            stats['greetings']+=1
        if ' и я разлучены.' in visible:
            stats['separation']+=1
        if '(кому — ' in visible or ' > ' in visible:
            stats['addressees']+=1
        ok('Нас с Лорбамом Горнобоева' not in visible,'partial declension',visible)
        ok(not re.search(r'начина(ет|ют) играют|дети начинаете',visible),'agreement',visible)
        if 'играть понарошку' in visible:
            stats['playing']+=1
        stats['messages']+=1
    earlier={r[3]:r[4] for r in said if r[0].startswith('near') and r[1]=='1'}
    for message_rows in grouped.values():
        r=message_rows[0]
        if r[3] in earlier:
            ok(earlier[r[3]]==r[4],'parent changed',r[3])
            stats['source comparisons']+=1
    ok(stats['source comparisons']>0,'missing announcements')
    return t.result('voices')

if __name__=='__main__':
    _,_,_,tr=lua_init()
    templates(tr)
    results=[live(q,tr) for q in sys.argv[1:]]
    if not all(results):
        sys.exit(1)

"""Check fixed names in previously generated book titles, without editing the saved work."""

import sys

from common import BASE, W, dec, enc, read, rows
from leg_corpus import Page
from screens import verify_finished, verify_overlay
from test_grammar import lua_init
from test_nameforms import ACTION_SLOTS
from test_subjects import name

CASES={
    'Gold':('lex4p2160','lex7p24',17424,117,'Путь к цели: Злодеяния Рывока',
            'Злодеяния Рывока','Злодеяния Рывка'),
    'Big':('lex4p1044','lex7p50',12087,150,'Совет Прокладка Туннели в решающий час',
           'Совет Прокладка Туннели','Совет Прокладки Туннеля'),
}


def simulated():
    L,_,g,h=lua_init()
    root=W/'screens'
    originals=rows('words',BASE)
    staged={int(k):dec(v) for k,v in g[b'd'][b'former_action'].items()}
    assert staged=={i:originals[i][15] for i in ACTION_SLOTS}
    setup=L.execute(b"""
return function(entities,titles)
    local works={}
    for i,title in ipairs(titles) do works[i]={title=title} end
    df={global={world={entities={all=entities},world_data={sites={},regions={}},
        poetic_forms={all={}},musical_forms={all={}},dance_forms={all={}},
        history={figures={}},raws={creatures={all={}}},written_contents={all=works}}}}
    dfhack={isWorldLoaded=function() return true end,
            translation={translateName=function(n) return n.english end}}
    return works
end
""")
    def check(s,expected=None):
        value=dec(g[b'booktitle'](enc(s)))
        assert value==(expected or s),(s,value,expected)
    titles=[]
    for tag,(page,who,wid,eid,s,old,new) in CASES.items():
        trial=root/('legNames'+tag+'Pre107')
        verify_finished(trial)
        verify_overlay(trial)
        records=[r.split('\t') for r in read(trial/'actionSubjects.txt').splitlines() if r]
        row,=[r for r in records if r[:2]==['entity',str(eid)]]
        raw=dict(r.split('\t',1) for r in read(trial/'titles.txt').split('\n') if '\t' in r)
        assert raw[str(wid)]==s
        obj=name(L,row)
        obj[b'english']=enc(row[3])
        assert dec(g[b'entity_name'](obj))==new
        expected=s.replace(old,new)
        titles.append((s,expected))
        test_cases=[s,'Слово'+s,'Черновик '+old+'второй','Неизвестный '+old.split(' ',1)[1]]
        def start(entities,works):
            g[b'clear_subjects']()
            return setup(L.table_from(entities),L.table_from([enc(v) for v in works]))
        entry=L.table_from({b'name':obj,b'id':eid})
        start([],test_cases)
        check(s)
        start([entry],[])
        check(s)
        obj[b'nickname']=enc('Сова')
        start([entry],test_cases)
        check(s)
        obj[b'nickname']=b''
        saved=start([entry],test_cases)
        check(s,expected)
        check(expected)
        check('«'+s+'»','«'+expected+'»')
        check(old)
        check('Личное название '+old)
        check(test_cases[2])
        check(test_cases[3])
        assert saved[1][b'title']==enc(s) and obj[b'nickname']==b''
        assert dec(g[b'entity_name'](obj))==new
        if tag=='Big':
            check(test_cases[1])
            check(titles[0][0])
        start([],[])
        check(s)
    print(len(staged),'legacy action slots, saved titles, missing subjects, edits, word boundaries and world changes OK')


def live(tag):
    root=W/'screens'/tag
    verify_finished(root)
    verify_overlay(root)
    key,=[k for k in CASES if k in tag]
    page,who,wid,eid,s,old,new=CASES[key]
    prior=W/'screens'/('legNames'+key+'Pre107')
    expected=s.replace(old,new)
    assert (root/'titles.txt').read_bytes()==(prior/'titles.txt').read_bytes()
    assert (root/'actionSubjects.txt').read_bytes()==(prior/'actionSubjects.txt').read_bytes()
    for folder in (prior,root):
        assert new in Page(folder/(who+'.txt')).title
    p=Page(root/(page+'.txt'))
    q=Page(prior/(page+'.txt'))
    assert expected in p.title and s in q.title,(q.title,p.title)
    assert p.title==q.title.replace(s,expected)
    assert p.title in read(root/('opened'+page[3:]+'.txt'))
    assert expected in p.paras[2].text and 'сообщество «'+new+'»' in p.paras[2].text
    hits=1
    for a,b in zip(q.paras,p.paras,strict=True):
        assert a.links==b.links
        assert b.text==a.text.replace(s,expected),(a.text,b.text)
        hits+=a.text.count(s)
    assert hits>=4
    if tag.startswith('legBooks'):
        baseline='menuGold4' if key=='Gold' else 'menuBig5'
        locations=((1,16903,2),(2,56,3),(9,3,1)) if key=='Gold' else ((1,23697,2),(2,40,2),(9,1,1))
        for mode,ordinal,count in locations:
            file=f'lex{mode}p{ordinal}.txt'
            previous=Page(W/'screens'/baseline/file)
            current=Page(root/file)
            references=0
            for before,after in zip(previous.paras,current.paras,strict=True):
                assert before.links==after.links,(tag,file,before.text)
                assert old not in after.text,(tag,file,after.text)
                n=before.text.count(s)
                assert n==after.text.count(expected),(tag,file,before.text,after.text)
                references+=n
            assert references==count,(tag,file,references)
            hits+=references
        assert hits==(11 if key=='Gold' else 9)
    print(tag,hits,'verified headings and references, source titles unchanged')


if __name__=='__main__':
    simulated()
    for trial in sys.argv[1:]:
        live(trial)

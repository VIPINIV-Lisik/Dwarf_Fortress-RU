"""Phonetic kobold names: compare separate records with the game's own captions."""

import collections
import re

from common import W, dec, enc, read
from staging.generator.survey import TRIALS, load
from test_grammar import lua_init
from test_subjects import name, records


def check():
    L,_,g,h=lua_init()
    render=g[b'kobold_name']
    assert render
    stats=collections.Counter()
    for n,w,base in TRIALS:
        props,obs,events,get=load(n)
        positions={t[3]:t[2] for t in get('properties') if t[:2]==['ui','hf']}
        captions={q.split('\t')[0]:q.split('\t')[-1] for q in read(W/'screens'/base/'pages.txt').split('\n') if q}
        for key,actor in obs['hf'].items():
            if actor[1] not in obs['race'] or obs['race'][actor[1]][0]!='KOBOLD' or key not in positions:
                continue
            expected=captions['lex1p'+positions[key]].partition(',')[0]
            assert actor[6]==actor[-2]==actor[-1]
            record=L.table_from({b'words':dict.fromkeys(range(7),-1),b'has_name':True,b'language':-1,
                                 b'type':-1,b'first_name':enc(actor[6]),b'nickname':b''},recursive=True)
            assert render(record,b'KOBOLD')==enc(expected),(w,key,actor[6],expected)
            assert not render(record,b'DWARF')
            record[b'nickname']=b'My Name'
            assert not render(record,b'KOBOLD')
            record[b'nickname']=b''
            record[b'words'][4]=0
            assert not render(record,b'KOBOLD')
            stats['captions']+=1
    for ds in range(52,58):
        for row in records(ds):
            if row[0]!='hf' or row[6:8]!=['-1','-1'] or not re.fullmatch('[A-Z][a-z]+',row[2]):
                continue
            if row[4]!=row[2] or row[5]:
                continue
            n=name(L,row)
            output=render(n,b'KOBOLD')
            assert output and re.fullmatch('[А-ЯЁ][а-яё]+',dec(output)),row
            for value in (b'Name123',b'John Smith',b'Quack',b'My_Custom'):
                n[b'first_name']=value
                assert not render(n,b'KOBOLD')
            stats['phonetic records']+=1
    print(dict(stats))
    assert stats['captions']==459 and stats['phonetic records']>1400


if __name__=='__main__':
    check()

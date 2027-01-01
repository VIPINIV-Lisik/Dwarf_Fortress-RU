"""Check site names against the actual Legends heading, independent of site flags."""

import collections
import json
import sys

from common import W, dec, read
from history_rows import glob_pages, page_file
from test_grammar import lua_init

# Source titles in plain mode precede the Russian adjective agreement pass.
FIX={'тёмный ямы':'тёмные ямы','тёмный крепость':'тёмная крепость'}
FORMS={
    'тёмные ямы':('в тёмные ямы','в тёмных ямах'),
    'тёмная крепость':('в тёмную крепость','в тёмной крепости'),
    'пещера':('в пещеру','в пещере'),
    'пригорки':('на пригорки','на пригорках'),
    'горный город':('в горный город','в горном городе'),
    'крепость':('в крепость','в крепости'),
    'лесное убежище':('в лесное убежище','в лесном убежище'),
    'городок':('в городок','в городке'),
    'селение':('в селение','в селении'),
    'монастырь':('в монастырь','в монастыре'),
    'замок':('в замок','в замке'),
    'башня':('в башню','в башне'),
    'гробница':('в гробницу','в гробнице'),
    'убежище':('в убежище','в убежище'),
    'таинственное логово':('в таинственное логово','в таинственном логове'),
    'мистическое подземелье':('в мистическое подземелье','в мистическом подземелье'),
    'мистический дворец':('в мистический дворец','в мистическом дворце'),
}
CASES={25:('tryWorldBook3',3),26:('tryWorldBook4',6),23:('tryWorldBook1',8),
       24:('tryBook5',9),27:('menuBig2',None),28:('menuSmall1',None),29:('menuGold1',None)}
ORIGINS={
    'тёмные ямы':'из тёмных ям','тёмная крепость':'из тёмной крепости',
    'пещера':'из пещеры','пригорки':'с пригорков','горный город':'из горного города',
    'крепость':'из крепости','лесное убежище':'из лесного убежища','городок':'из городка',
    'селение':'из селения','монастырь':'из монастыря','замок':'из замка','башня':'из башни',
    'гробница':'из гробницы','убежище':'из убежища','таинственное логово':'из таинственного логова',
    'мистическое подземелье':'из мистического подземелья','мистический дворец':'из мистического дворца',
}


def title(path):
    with page_file(path).open('rb') as f:
        header=dec(f.readline().strip())
    kind=header.split(', ')[-1]
    return FIX.get(kind,kind)


def places(trial,index):
    return {i:FORMS[title(W/'screens'/trial/f'lex2p{pos}.txt')] for i,pos in index.items()}


def survey(n):
    directory=W/'screens'/f'tryGenAccess{n}'
    assert read(directory/'status.txt').strip().endswith('test finished')
    assert json.loads((directory/'audit.json').read_text('utf8'))['unchanged_test_save_files']>0
    source,old=CASES[n]
    data=[line.split('\t') for line in read(directory/'siteinfo.txt').split('\n') if line]
    idx={line[1]:line[2] for line in data if line[0]=='ui'}
    if old:
        original={a[2]:a[3] for a in (s.split('\t') for s in read(
            W/'screens'/f'tryGenAccess{old}/properties.txt').split('\n')) if a[:2]==['ui','site']}
        assert not idx or idx==original
        idx=original
    assert idx and len(idx)==len(list(glob_pages(W/'screens'/source, 'lex2p*.txt')))
    kinds={line[1]:line[2] for line in data if line[0]=='entry'}
    rows=collections.defaultdict(dict)
    for row in data:
        if row[0].startswith(('flags.','detail.')):
            rows[row[0].split('.')[1]][row[1]]=row[2]
    for pos,key in idx.items():
        raw=rows[key]
        attrs={k.encode():int(raw[k]) for k in ('min_depth','max_depth','size')}
        attrs[b'type']=int(kinds[key])
        attrs[b'flag']={b'HAS_MARKET':raw['HAS_MARKET']=='true'}
        attrs[b'subtype_info']={k.encode():int(raw[k]) for k in ('fortress_type','monument_type') if k in raw}
        yield key,title(W/'screens'/source/f'lex2p{pos}.txt'),attrs


def check(cases):
    L,_,G,_=lua_init()
    loc=G[b'location']
    assert loc,'missing site formatter'
    counts=collections.Counter()
    failed=[]
    for n in cases:
        for key,kind,attrs in survey(n):
            incoming,at=FORMS[kind]
            a=L.table_from(attrs,recursive=True)
            after=tuple(dec(loc(a,b)) if loc(a,b) else None for b in (True,False))
            origin=G[b'origin'](a)
            if after!=(incoming,at) or not origin or dec(origin)!=ORIGINS[kind]:
                failed.append((n,key,kind,after,dec(origin) if origin else None))
            counts[kind]+=1
    for extra in ({b'type':0},{b'type':-1},{b'type':8},{b'type':10,b'subtype_info':{b'monument_type':-1}},
                  {b'type':1},{b'type':3},{b'type':5},{b'type':17}):
        site=L.table_from(extra,recursive=True)
        for move in (True,False):
            assert not loc(site,move)
        assert not G[b'origin'](site)
    print('Locations:',sum(counts.values()),'types:',len(counts),'errors:',len(failed))
    assert not failed,failed[:6]
    if set(cases)==set(CASES):
        assert set(counts)==set(FORMS)


if __name__=='__main__':
    check(list(map(int,sys.argv[1:])) or list(CASES))

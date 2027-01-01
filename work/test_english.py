"""Replay captured English-world pages through the final Legends formatter.

The inputs are the 1.0.0 display strings after the native hook. A replay is
not a fresh in-game run, nor does it test names fetched from a live artifact.
"""

import collections
import itertools
import re

from common import REP, W, savejson, to_tsv, write
from history_rows import glob_pages, page_file
from leg_corpus import Page
from test_grammar import lua_init
from test_legoffline import page_renderer


def check():
    L,_,G,T=lua_init()
    render=page_renderer(L)
    sample=W/'staging/compare'
    dest=REP/'english-world'
    dest.mkdir(exist_ok=True)
    stats=collections.Counter()
    misses=[]
    all_text={}
    for sub in ('b-ours-long','c-ours-sample'):
        for path in sorted(glob_pages(sample/sub, 'lex1p*.txt')):
            before=Page(path)
            output=dest/path.name
            output.write_bytes(render(page_file(path).read_bytes().replace(b'\r',b''),T[b'translate']))
            after=Page(output)
            stats['pages']+=1
            for i,(a,b) in enumerate(zip(before.paras,after.paras,strict=True)):
                key=int(path.stem[5:]),i
                assert key not in all_text
                all_text[key]=b.text
                def links(p):
                    return [k for k,_ in itertools.groupby(tuple(w[5:8]) for w in p.bag) if k[0]!='-1']
                assert links(a)==links(b),(key,a.text,b.text)
                assert re.findall(r'\d+',a.text)==re.findall(r'\d+',b.text),(key,a.text,b.text)
                assert b.text and b.text.count('«')==b.text.count('»'),(key,b.text)
                stats['paragraphs']+=1
                stats['links']+=sum(a.links.values())
                for stage,p in [('before',a),('after',b)]:
                    stats[stage+'_outside']+=int(bool(re.search('[a-zA-Z]',p.raw)))
                    stats[stage+'_latin']+=int(bool(re.search('[a-zA-Z]',p.text)))
                if re.search('[a-zA-Z]',b.text):
                    misses.append((*key,b.text))
    print(dict(stats))
    write(dest/'miss.tsv',to_tsv(misses))
    write(dest/'text.tsv',to_tsv((*key,text) for key,text in sorted(all_text.items())))
    savejson(dest/'summary.json',dict(stats))
    assert (stats['pages'],stats['paragraphs'],stats['before_latin'],stats['before_outside'])==(42,1172,78,44)
    assert not misses,misses[:2]
    for key,text in [
        ((25,0),'забытое чудовище'),((25,0),'лори из янтаря'),((25,0),'ядовитого жала'),
        ((166,4),'«Безумие и глотка»'),((166,5),'«Мои друзья — монахи»'),
        ((350,3),'дварф-некромант Стукос'),((412,1),'ночной громила Усмдас'),
        ((2412,32),'«Толкование Пажеострога»'),((2412,33),'«Толкование Пажеострога»'),
        ((2851,21),'от руки ошибки ночи'),((9430,20),'к воину ночи'),
        ((6798,30),'десятками'),((6798,30),'святынь'),
    ]:
        assert text in all_text[key],(key,text,all_text[key])

if __name__=='__main__':
    check()

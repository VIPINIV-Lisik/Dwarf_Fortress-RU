"""Inspect very long city histories and the linked material from the same world."""

import collections
import itertools
import json
import re
import sys

from common import REP, W, read, to_tsv, write
from leg_corpus import verify
from test_fullworld import tally


def check(trial):
    selected={'lex2p'+str(x) for x in (31,32,36,38,39,85)}
    additional={'lex1p2801','lex1p5469','lex3p1','lex3p10'}
    folder=W/'screens'/trial
    assert (folder/'summary.json').is_file() and read(folder/'status.txt').strip().endswith('test finished')
    logs=read(folder/'stderr.log')
    assert all(v not in logs for v in ('ru-local: ','stack traceback','chronicle.lua:','legends.lua:','intrigue.lua:'))
    stats=collections.Counter()
    errors=[]
    def visit(name,a,b):
        assert b and len(a.paras)==len(b.paras)
        if name in selected:
            selected.remove(name)
            assert a.slots==b.slots and a.slots>=110000,(name,a.slots,b.slots)
            stats.update({'site pages':1,'site paragraphs':len(a.paras),'word slots':a.slots})
        elif name in additional:
            additional.remove(name)
        for i,(after,before) in enumerate(zip(a.paras,b.paras)):
            s=after.text
            if re.search(r'[a-zA-Z]|\s[.]|[,]{2}|\.{2}|« | »|\bв в |\bи и |\bна на |\s\s|коррумпир',s):
                errors.append([name,i,s])
            assert not collections.Counter(re.findall(r'\d+',before.text))-collections.Counter(re.findall(r'\d+',s)),(name,i,s)
            assert re.findall('[♂♀]',before.text)==re.findall('[♂♀]',s),(name,i,s)
            for x,y in ['()','[]','«»']:
                assert s.count(x)==s.count(y),(name,i,s)
            if name.startswith('lex2'):
                assert before.links==after.links
                def targets(p):
                    return [k for k,g in itertools.groupby(tuple(v[5:8]) for v in p.bag) if k[0]!='-1']
                assert targets(before)==targets(after),(name,i,s)
                stats['site links']+=sum(before.links.values())
                if 'вовлечь в заговор' in s or 'вовлекает в заговор' in s:
                    stats['recruitment']+=1
                if 'в программе' in s.lower():
                    stats['festivals']+=1
                if re.search('became an? |gave up being an? |stopped being an? ',before.text):
                    stats['jobs']+=1
            if name=='lex1p2801' and i in (48,49):
                assert tally(before.text)==(422 if i==48 else 420) and f': {tally(before.text)} —' in s
                stats['kill subtotal']+=tally(before.text)
            if name=='lex3p1' and i==1:
                assert 'Заклёпки из свинца.' in s,s
            if name=='lex3p10' and i==1:
                assert 'кабошоны и прямоугольные' in s and 'полосы из хитина пещерного рака' in s
    verify(trial,'menuBig2',visit)
    print(trial,dict(stats),'failures',len(errors))
    write(REP/f'long-{trial}.tsv',to_tsv(errors))
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    assert not selected and not additional
    assert not errors,errors[:2]
    assert stats['site paragraphs']==45233 and stats['kill subtotal']==842
    assert stats['recruitment']>=500 and stats['festivals']>=1000 and stats['jobs']>=3000
    for key in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss','missing_reference'):
        assert summary.get(key,0)==0,(key,summary.get(key))


if __name__=='__main__':
    check(sys.argv[1])

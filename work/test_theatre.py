import collections
import re
import sys

from common import REP, W, dec, enc, read, to_tsv
from test_grammar import lua_init


def corpus(trial='theatre1',log='performList'):
    path=(W/'screens'/trial) if not trial.startswith('uitest') else (W/trial/'qa')
    src=path/(log+'.txt')
    return sorted({x[4] for x in (line.split('\t') for line in read(src).splitlines()) if len(x)>=7 and x[2]=='12'})
def mask(y):
    s=re.sub(r"[^a-zA-Z.,0-9 ']+(?: [^a-zA-Z.,0-9 ']+)*",'Х',y)
    s=re.sub(r" in (the (early |mid|late )?(?:winter|autumn|spring|summer) of )?\d+"," DATE",s)
    s=re.sub(r'( to the position of ).*? of Х DATE$',r'\1R of Х DATE',s)
    s=re.sub(r'(creation of the position of ).*?( by the )',r'\1R\2',s)
    return re.sub(r'[0-9]+','N',s)
def check(names):
    L,mod,G,tr=lua_init()
    fn=tr[b'event_title']
    a=sorted({x for name in names for x in corpus(name)})
    result=[]
    misses=collections.Counter()
    groups={}
    for s in a:
        t=fn(enc(s)) if fn else None
        if type(t) is tuple:
            t=t[0]
        ru=dec(t) if t else ''
        if not ru or re.search('[a-zA-Z]',ru):
            misses[mask(s)]+=1
        result.append((s,ru,mask(s)))
        groups.setdefault(mask(s),s)
    (REP/'performances.tsv').write_text(to_tsv(result),encoding='utf8')
    (REP/'performance-groups.tsv').write_text(to_tsv([(str(n),k,groups[k]) for k,n in misses.most_common()]),encoding='utf8')
    print('Distinct',len(result),'types',len(groups),'missing RU',sum(misses.values()),'types',len(misses),'over 78',sum(len(r[1])>78 for r in result))
if __name__=='__main__':
    check(sys.argv[1:] or ['theatre1'])

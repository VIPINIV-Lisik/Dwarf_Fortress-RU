import collections
import re
import sys

from common import REP, W, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def archive(tag,name):
    f=W/'screens'/tag/(name+'.txt')
    return [s.split('\t') for s in read(f).splitlines() if s.count('\t')==5]
def corpus(trials):
    a={}
    if 'init' in trials:
        for i,s in enumerate(read(W/'screens/tryArena4/gamelog.txt').splitlines()[-486:]):
            a.setdefault(s,'mixed')
    for tag in trials:
        if tag=='init':
            continue
        for file in ('battlefield','bMore','moreRaces','lastFight','roundAll'):
            f=W/'screens'/tag/(file+'.txt')
            if not f.exists():
                continue
            for i,rid,t,name,ct,s in archive(tag,file):
                if s and s not in a:
                    a[s]=name
    return a
def key(s):
    v=re.findall('[a-zA-Z]+',s)
    return ' '.join(v) or re.sub(r'\d+','*',s)[:65]
def check(trials):
    L,m,G,tr=lua_init()
    src=corpus(trials)
    samples=[]
    digits=[]
    fail=collections.defaultdict(list)
    long=[]
    for s,k in src.items():
        v=tr[b'translate_report'](enc(s))
        if v:
            v=dec(v)
        else:
            v=s
        clean=re.sub(r'([xX]{1,2})([^xXa-zA-Z]+)\1',r'\2',v)
        err=bool(re.search(r'[a-zA-Z]',clean))
        if err:
            fail[key(s)].append((k,s,v))
        if not set(re.findall(r'\b\d+\b',s))<=set(re.findall(r'\b\d+\b',v)):
            digits.append((s,v))
        if len(v)>(-(-len(s)//80)+1)*80:
            long.append((s,v))
        samples.append((k,s,v))
    groups=sorted(fail.values(),key=len,reverse=True)
    write(REP/'combat.tsv',to_tsv(samples))
    write(REP/'combat-missed.tsv',to_tsv([(i,len(group),*group[0]) for i,group in enumerate(groups)]))
    write(REP/'combat-long.tsv',to_tsv(long))
    write(REP/'combat-digits.tsv',to_tsv(digits))
    print(len(samples),'unique,',sum(len(g) for g in groups),'misses across',len(groups),'groups, too long',len(long))
    print('different captions',sum(1 for k,s,v in samples if s!=v),'missing numbers',len(digits))
    assert samples and not groups and not digits and not long
if __name__=='__main__':
    check(sys.argv[1:] or ['init','tryArena5','tryArena6'])


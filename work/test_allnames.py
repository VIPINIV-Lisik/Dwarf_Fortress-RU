import re
import sys

from common import BUILD, REP, W, read, to_tsv


def check(src):
    d=W/'screens'/src
    if not any(d.glob('vTab*.txt')):
        d=W/'uitest91/qa'
    expected={(int(x[0]),int(x[1])):x[2:] for x in (r.split('\t') for r in read(BUILD/'df-ru/adaptation/names.tsv').splitlines()) if len(x)==5}
    verified=set()
    miss={}
    actual={}
    for path in sorted(d.glob('vTab*.txt')):
        place=int(path.stem[4:])
        words=[list(map(int,x.split('\t'))) for x in read(path).splitlines() if x.count('\t')==4]
        n=0
        for p in sorted(d.glob(f'ntab{place}i*.txt')):
            off=int(p.stem.split('i')[-1])
            lines=read(p).splitlines()
            for j in range(17):
                i=j+off
                if i>=len(words) or 14+3*j>=len(lines):
                    break
                col=lines[14+3*j][46:69].strip()
                _,idx,_,what,_=words[i]
                ex=expected[idx,what]
                actual[idx,what]=col
                if col!=ex[0]:
                    miss[place,i]=(p.stem,str(idx),str(what),col,*ex)
                else:
                    verified.add((place,i))
                n+=1
        print('tab',place,len(words),'seen',n)
    print(src,'checked',len(verified|set(miss)),'passed',len(verified),'mismatches',len(miss),'latin',sum(bool(re.search('[a-zA-Z]',v[3])) for v in miss.values()),'unique',len(actual))
    (REP/'tab-miss.tsv').write_text(to_tsv([(str(i),*v) for i,v in sorted(miss.items())]),'utf8')
    for i,v in sorted(miss.items())[:12]:
        print(i,*v)
    assert verified and not miss
    if src.startswith(('tryTabs','playTabs')):
        assert len(verified)==16544 and len(actual)==7046
if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else 'tryTabs1')


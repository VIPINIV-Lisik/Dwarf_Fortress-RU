import re
import sys

from common import BUILD, REP, W, read, to_tsv


def check(src):
    d=W/'screens'/src
    if not (d/'nameWords.txt').exists():
        d=W/'uitest91/qa'
    rows=[list(map(int,x.split('\t'))) for x in read(d/'nameWords.txt').splitlines() if x.count('\t')==4]
    expected={(int(x[0]),int(x[1])):x[2:] for x in (r.split('\t') for r in read(BUILD/'df-ru/adaptation/names.tsv').splitlines()) if len(x)==5}
    verified=set()
    miss={}
    for p in sorted(d.glob('nR*.txt')):
        off=int(p.stem[2:])
        lines=read(p).splitlines()
        for j in range(17):
            i=j+off
            if i>=len(rows) or 14+3*j>=len(lines):
                break
            col=lines[14+3*j][46:69].strip()
            _,idx,_,what,_=rows[i]
            ex=expected[idx,what]
            if col!=ex[0]:
                miss[i]=(p.stem,str(idx),str(what),col,*ex)
            else:
                verified.add(i)
    print(src,'checked',len(verified|set(miss)),'passed',len(verified),'mismatches',len(miss),'latin',sum(bool(re.search('[a-zA-Z]',v[3])) for v in miss.values()))
    (REP/'name-miss.tsv').write_text(to_tsv([(str(i),*v) for i,v in sorted(miss.items())]),'utf8')
    for i,v in sorted(miss.items())[:12]:
        print(i,*v)
    if src=='playNames110':
        assert not miss and len(rows)==len(verified)==3217
if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else 'tryNamesAll')


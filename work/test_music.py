import collections
import re
import sys

from common import REP, W, dec, enc, read, to_tsv
from test_grammar import lua_init


def corpus():
    for path in sorted((W/'screens').glob('mus*/music.txt')):
        for line in read(path).splitlines():
            if line.count('\t')!=5:
                continue
            k,i,id,title,many,s=line.split('\t')
            if k not in ('i','r','t') or not id.startswith(('ENT','MAKE_ENT')):
                continue
            yield path.parent.name,k,i,id,title,many,s
def pattern(s):
    num=r'(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred)'
    s=re.sub(r'\b'+num+'(?:-'+num+r')?\b','N',s)
    s=re.sub(r'[а-яА-ЯёЁ-]+(?: [а-яА-ЯёЁ-]+)*','X',s)
    return s.replace('a X','a X').replace('an X','a X')
def groups(rows,key='i'):
    examples=collections.defaultdict(list)
    for world,k,i,id,a,b,s in rows:
        if k!=key:
            continue
        for line in re.split(r'\.[. ]*',s):
            if line:
                examples[pattern(line)].append(line)
    return sorted(examples.items(),key=lambda x:-len(x[1]))
def output():
    rows=list(corpus())
    print('worlds',len(set(r[0] for r in rows)),'totals',collections.Counter(r[1] for r in rows))
    for k in ('i','t'):
        d=groups(rows,k)
        print(k,'patterns',len(d),'sentences',sum(len(ls) for _,ls in d))
        (REP/('music-'+k+'.tsv')).write_text(to_tsv([(str(i),str(len(ls)),p,ls[0]) for i,(p,ls) in enumerate(d)]),'utf8')
    for k in ('t','r'):
        d=collections.defaultdict(list)
        for row in rows:
            if row[1]==k:
                d[pattern(row[4])].append(row[4])
        print(k,'name patterns',len(d))
        (REP/('music-names-'+k+'.tsv')).write_text(to_tsv([(str(i),str(len(ls)),p,ls[0]) for i,(p,ls) in enumerate(sorted(d.items(),key=lambda x:-len(x[1])))]),'utf8')
def trial():
    L,m,G,tr=lua_init()
    data=list(corpus())
    result=[]
    counts=collections.Counter()
    examples={}
    for world,k,i,id,a,b,s in data:
        if k not in ('i','t'):
            continue
        text='This is a железо '+a+'.    '+s
        out=tr[b'item_desc'](enc(text))
        if type(out) is tuple:
            out=out[0]
        ru=dec(out) if out else text
        for line in re.split(r'\.[. ]*',ru):
            if not re.search('[a-zA-Z]',line):
                continue
            token=a.split(' ')[0]
            key=pattern(line.replace(token,'имя'))
            key=re.sub('^(The X is a )?(huge|tiny|midXsize|small|large) (stationary|handXheld) ','',key)
            counts[k,key]+=1
            examples.setdefault((k,key),line)
        result.append((world,k,i,a,text,ru))
    (REP/'music-ver.tsv').write_text(to_tsv(result),encoding='utf8')
    (REP/'music-miss.tsv').write_text(to_tsv([(str(i),str(n),k,examples[(tag,k)]) for i,((tag,k),n) in enumerate(counts.most_common())]),encoding='utf8')
    print('Total',len(result),'latin',sum(bool(re.search('[a-zA-Z]',r[-1])) for r in result),'sentences',sum(counts.values()),'types',len(counts))
if __name__=='__main__':
    if 'check' in sys.argv:
        trial()
    else:
        output()


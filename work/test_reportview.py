import collections
import re
import sys

from common import REP, W, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def normalized(s):
    return re.sub(r'\s+',' ',s).strip()
def groupq(p):
    groups=[]
    for line in read(p).splitlines():
        if line.count('\t')!=4:
            continue
        row,start,u,src,part=line.split('\t')
        if start=='1':
            groups.append([u,src,[]])
        assert u==groups[-1][0],line
        groups[-1][2].append(part)
    return groups
def summary(t):
    folder=W/'screens'/t
    L,m,G,tr=lua_init()
    result=[]
    for file in sorted(folder.glob('u[1-5].txt')):
        records=groupq(file)
        actual=[]
        for i,s,parts in records:
            a=normalized(' '.join(parts))
            b=tr[b'translate_report'](enc(s))
            target=dec(b) if b else s
            clean=re.sub(r'([xX]{1,2})([^xXa-zA-Z]+)\1',r'\2',a)
            status='non-Russian' if re.search('[a-zA-Z]',clean) else 'changed' if normalized(target)!=a else 'ok'
            actual.append((i,status,s,a,target))
        result.append(actual)
        print(file.stem,len(actual),collections.Counter(x[1] for x in actual),'same as first',actual==result[0])
    if not result:
        raise ValueError('no tests')
    write(REP/(t+'-combat.tsv'),to_tsv(result[0]))
    write(REP/(t+'-combat-bad.tsv'),to_tsv(x for x in result[0] if x[1]!='ok'))
    for i,k,s,a,v in [x for x in result[0] if x[1]!='ok'][:5]:
        print(i,k,a[:112])
    assert len(result)==5 and result[0] and all(x==result[0] for x in result)
    assert all(x[1]=='ok' for x in result[0])
if __name__=='__main__':
    summary(sys.argv[1])


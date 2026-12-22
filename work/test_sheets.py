from test_grammar import *
from pathlib import Path
import itertools
def readpanels(path):
    for paragraph in path.read_bytes().replace(b'\r',b'').split(b'box\t')[1:]:
        a=paragraph.split(b'\n')
        i,w,n,kind,raw=a[0].split(b'\t',4)
        l=[]
        for r in a[1:]:
            if not r:continue
            j,s,h=r.split(b'\t')
            c=bytes.fromhex(h.decode('ascii'))
            l.append((s,c))
            assert int(j)==len(l)-1 and len(c)==len(s)
        assert len(l)==int(n)
        yield int(i),int(w),kind,raw,l

def colors(rows):
    return [k for k,_ in itertools.groupby(i for s,c in rows for i in c)]

def check(trial):
    L,mod,G,tr=lua_init()
    src=W/'screens'/trial/'colData.txt'
    result=[]
    stat=collections.Counter()
    for i,w,kind,raw,l in readpanels(src):
        stat[kind]+=1
        table=L.table_from([{b'text':x,b'color':c} for x,c in l],recursive=True)
        dst=tr[b'sheet_process'](kind,raw,table,w)
        if dst is None:continue
        output=[(dst[j][b'text'],dst[j][b'color']) for j in range(1,len(dst)+1)]
        assert len(output)==len(l) and all(len(s)==len(c) and len(s)<=w for s,c in output)
        assert colors(l)==colors(output),(colors(l),colors(output))
        ru=' '.join(dec(s) for s,c in output if s)
        if re.search(r'[a-zA-Z]|\{',ru): print('miss',ru[:170])
        result.append((dec(kind),dec(raw),ru,' '.join(dec(s) for s,c in l if s)))
    (REP/('sheets_'+trial+'.tsv')).write_text(to_tsv(result),encoding='utf8')
    print(stat,len(result),'changed')
    for v in result[:4]:print(v[2][:600])
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 else 'rerunTraits2')

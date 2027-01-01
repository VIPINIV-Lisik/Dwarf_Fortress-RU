import collections
import itertools
import re
import sys

from common import REP, W, dec, enc, to_tsv
from test_grammar import lua_init


def readpanels(path):
    for paragraph in path.read_bytes().replace(b'\r',b'').split(b'box\t')[1:]:
        a=paragraph.split(b'\n')
        i,w,n,kind,raw=a[0].split(b'\t',4)
        panel_rows=[]
        for r in a[1:]:
            if not r:
                continue
            j,s,h=r.split(b'\t')
            c=bytes.fromhex(h.decode('ascii'))
            panel_rows.append((s,c))
            assert int(j)==len(panel_rows)-1 and len(c)==len(s)
        assert len(panel_rows)==int(n)
        yield int(i),int(w),kind,raw,panel_rows

def colors(rows):
    return [k for k,_ in itertools.groupby(i for s,c in rows for i in c)]

def check(trial):
    L,mod,G,tr=lua_init()
    samples=[
        ('She is the expedition leader.',0,'Она — глава экспедиции.'),
        ('He is a dwarf necromancer.',1,'Он — дварф-некромант.'),
        ('She is an elf.',0,'Она — эльф.'),
        ('Урист is a дварф.',1,'Урист — дварф.'),
        ('She is a poet.',0,'Она — поэтесса.'),
        ('He is a poet.',1,'Он — поэт.'),
        ('She is a nervous wreck.',0,'Она живёт на пределе нервного истощения.'),
        ('He is a friendly individual.',1,'Он держится дружелюбно.'),
    ]
    for raw,sex,expected in samples:
        got=dec(tr[b'personality_text'](enc(raw),sex))
        assert got==expected,(raw,expected,got)
        if 'friendly' not in raw and 'nervous' not in raw:
            assert dec(tr[b'appearance_text'](enc(raw),sex))==expected
    for raw,expected in [
        ('Его средней длины волосы аккуратно причёсаны.', 'Волосы средней длины аккуратно причёсаны.'),
        ('Его средней длины усы аккуратно причёсаны.', 'Усы средней длины аккуратно причёсаны.'),
        ('Его средней длины борода заплетена в косу.', 'Борода средней длины заплетена в косу.'),
    ]:
        for before in (raw,expected):
            got=dec(G[b'looks_prose'](enc(before)))
            assert got==expected,(before,got)
    for source,target in [('She is a human criminal','Она — человек, преступница'),
                         ('She is a dwarf scout','Она — дварф, разведчица'),
                         ('He is a human criminal','Он — человек, преступник')]:
        assert dec(G[b'person_intro'](enc(source)))==target
    for kind in [b'unit_health',b'personality']:
        src=enc('She is the expedition leader.')
        panel=L.table_from([{b'text':src,b'color':bytes([71])*len(src)}],recursive=True)
        new=tr[b'sheet_process'](kind,src,panel,55)
        assert new and dec(new[1][b'text'])=='Она — глава экспедиции.'
        assert new[1][b'color']==bytes([71])*len(new[1][b'text'])
        assert tr[b'sheet_process'](kind,src,panel,8) is None
    src=W/'screens'/trial/'colData.txt'
    result=[]
    stat=collections.Counter()
    for i,w,kind,raw,panel_rows in readpanels(src):
        stat[kind]+=1
        table=L.table_from([{b'text':x,b'color':c} for x,c in panel_rows],recursive=True)
        dst=tr[b'sheet_process'](kind,raw,table,w)
        if dst is None:
            continue
        output=[(dst[j][b'text'],dst[j][b'color']) for j in range(1,len(dst)+1)]
        assert len(output)==len(panel_rows) and all(len(s)==len(c) and len(s)<=w for s,c in output)
        assert colors(panel_rows)==colors(output),(colors(panel_rows),colors(output))
        ru=' '.join(dec(s) for s,c in output if s)
        if re.search(r'[a-zA-Z]|\{',ru):
            print('miss',ru[:170])
        result.append((dec(kind),dec(raw),ru,' '.join(dec(s) for s,c in panel_rows if s)))
    (REP/('sheets_'+trial+'.tsv')).write_text(to_tsv(result),encoding='utf8')
    print(stat,len(result),'changed')
    for v in result[:4]:
        print(v[2][:600])
if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else 'rerunTraits2')

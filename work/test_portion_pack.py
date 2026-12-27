from common import *
from test_grammar import lua_init
L,M,G,tr=lua_init()
names=sorted({l.split('\t')[4][:-1] for l in (W/'staging/adv_ui/reports/adv-gear-advUIGearFull80BW.tsv').read_text('utf8').splitlines() if '\tFISH\t' in l and l.split('\t')[4].endswith(',')})
assert len(names)==26
units={'порция':[1,21,101,121],'порции':[2,3,4,22,23,24,102,122],'порций':[5,10,11,12,13,14,15,20,25,100,111,112,113,114]}
bad=[]
n=0
for noun,counts in units.items():
    for k in counts:
        for glyph,sex in [(chr(11),'самец'),(chr(12),'самка')]:
            for species in names:
                for prefix in ('пачка','stack of'):
                    s=f'{prefix} {k} {species}, {glyph}'
                    got=G[b'describe_supply'](enc(s))
                    expected=f'{species.capitalize()} ({sex}). Здесь {k} {noun}'
                    if got!=enc(expected):
                        bad.append((s,dec(got) if got else got,expected))
                    n+=1
print('Pack fish',n,'failures',len(bad))
for v in bad[:4]:print(v)
assert not bad

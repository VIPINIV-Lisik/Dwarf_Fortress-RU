"""Independent material IDs, subject names and live scroll descriptions."""

import re

from common import W, dec, enc, read
from test_grammar import lua_init
from test_subjects import name, records

REFS={50:'classicBooks1',49:'classicRef2',46:'classicRef3',47:'classicRef4',48:'classicRef5',45:'classicRef6'}


def inputs(trial):
    for line in read(W/'screens'/trial/'artRows.txt').split('\n'):
        if not line.startswith('4\t'):
            continue
        row=line.split('\t')
        if 'пергаментный свиток' in row[-1] and re.search('[a-zA-Z]',row[6]):
            yield row


def check():
    L,_,g,h=lua_init()
    total=0
    values={}
    failed=[]
    for n,trial in REFS.items():
        g[b'clear_subjects']()
        hf={row[1]:row for row in records(n) if row[0]=='hf'}
        for row in inputs(trial):
            m=re.search(r'CREATURE_MAT:HF(\d+)[ _]DIVINE_',row[7])
            if m:
                a=hf[m[1]]
                g[b'register_subject'](b'hf',name(L,a),enc(a[3]),enc(a[2]),int(a[8]),True)
            s=row[-1]
            new=dec(g[b'old_parchment'](enc(s)))
            if re.search('[a-zA-Z]',new):
                failed.append((trial,s,new))
                continue
            assert 'пергаментный свиток из кожи ' in new,new
            assert dec(h[b'material'](enc('Это '+s+'.')))==f'Это {new}.'
            assert dec(h[b'legend_item_text'](enc(s),enc(row[4])))==new[:1].upper()+new[1:]
            assert dec(h[b'material'](enc(new)))==new
            values[s.removesuffix(' пергаментный свиток')]=new
            total+=1
    print('Scrolls',total,'materials',len(values),'unknown',len(failed))
    assert not failed,failed[:8]
    for k,v in [('forgotten beast','забытого чудовища'),('werecivet','циветы-оборотня'),
                ('three-eyed monster','трёхглазого чудовища'),('bogeyman','буки'),
                ('Harbinger of LЖlurdim','предвестника Лалурдима'),
                ('Messenger of Stunthated','вестника Банспоатак')]:
        assert values[k]=='пергаментный свиток из кожи '+v,(k,values[k])
    for text in ['Athlete пергаментный свиток','«forgotten beast»','Мой свиток Private Title',
                 'Puppet of Qzxqxyz пергаментный свиток']:
        assert dec(g[b'old_parchment'](enc(text)))==text
    assert total>200 and len(values)>=57


if __name__=='__main__':
    check()

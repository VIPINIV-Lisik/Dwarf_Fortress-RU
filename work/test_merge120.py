"""Verify the indexed dictionary merge, older creature names and event variants."""

import re
import sys
from collections import Counter

from common import BUILD, W, dec, enc, rows


def source(name):
    return [s.split('\t') for s in (W/'edits'/name).read_text('utf-8-sig').splitlines()]


def transfer():
    data=source('release120.tsv')[1:]
    assert len(data)==len({r[3] for r in data})==1874
    counts=Counter()
    tables=[rows(name,BUILD) for name in ('dictionary','exe_dict')]
    # The 1.2.0 manifest records which dictionaries contain the key.
    # Require exactly one match, even if a removed slot shifted its index.
    occurrences=[Counter(row[0] for row in table) for table in tables]
    lookup=[dict(table) for table in tables]
    dictionary={key:ru for _,_,d,e,key,_,ru in source('release120_dictionary.tsv')[1:]}
    assert len(dictionary)==366
    ph=rows('phrases',BUILD)
    domains={(r[1],r[2]):r[3] for r in ph if r[0]=='D'}
    neutral=dict(source('terms/personality-ui.tsv'))
    for _,_,d,e,key,old,target in source('release120_dictionary.tsv')[1:]:
        if key == 'Crash while saving activities':
            target='Сбой при сохранении '+dict(source('terms/world-progress.tsv'))['activities']
        if ('shift',key) in domains:
            # 1.2.0 forms remain readable. The native label also has to fit
            # characters of any gender, even without the full sentence.
            assert domains['shift',target]==domains['shift',key]
            target=neutral.get(key,domains['shift',key].removesuffix(' обычного'))
        for i,slot in enumerate((d,e)):
            if slot:
                assert occurrences[i][key]==1,(i,slot,key,occurrences[i][key])
                assert lookup[i][key]==target and old!=target,(i,slot,key,lookup[i][key],target)
                counts[i]+=1
    assert (counts[0],counts[1])==(361,359)
    phrases={r[1]:r[2] for r in ph if r[0]=='T'}
    done=set()
    for layer,key,ru,ident in data:
        if layer in ('dictionary', 'exe_dict', 'dictionary + exe_dict'):
            assert dictionary.pop(key)==ru
        elif ident.startswith('P06-T'):
            assert phrases[key]==ru,ident
        elif layer in ('D/species_intro','D/species_brief'):
            assert domains[layer[2:],key]==ru,ident
        else:
            continue
        done.add(ident)
    assert len(done)==517 and not dictionary
    assert domains['era_beast','marsh titan']=='титан топей'
    for table in tables:
        labels=[r[1] for r in table if r[0].startswith('mathematics:notation:')]
        assert len(labels)==6 and all(s.startswith('математика:нотация:') for s in labels)
    for key,ru in source('release120_species.tsv'):
        assert domains['species_intro',key]==ru and ('species_intro',ru) not in domains
    history=source('release120_history.tsv')
    assert len(history)==55
    for ident,key,old,new in history:
        assert phrases[key]==new and old!=new,ident
        assert Counter(re.findall(r'\{([A-Z])',old))==Counter(re.findall(r'\{([A-Z])',new)),ident
        if 'became the deceased spouse of' in key:
            assert 'после смерти {A:gen} {B} овдовевает.' in new,ident
        if 'became the spouse of the deceased' in key:
            assert '{A} овдовевает после смерти {B:gen}.' in new,ident
    print('517 IDs, 720 dictionary slots and 55 related historical variants verified')


def prison():
    from test_grammar import lua_init
    from test_legoffline import page_renderer
    lua,_,g,h=lua_init()
    process=page_renderer(lua)
    def replay(line,link=-1):
        body=[f'0\t0\t{int(i==0)}\t0\t0\t{link}\t{1 if link>=0 else -1}\t0\t{word}'
              for i,word in enumerate(line.split())]
        out=dec(process(enc('\n'.join(['page',*body])),h[b'translate'])).splitlines()[1:]
        assert [x.split('\t')[:8] for x in out]==[x.split('\t')[:8] for x in body]
        return ' '.join(x.split('\t')[-1] for x in out)
    units={'лет':('год','года','лет'),'дней':('день','дня','дней')}
    cases=[r for r in rows('phrases',BUILD) if r[0]=='T' and '{N@num}' in r[1] and 'срок в {N}' in r[2]]
    assert len(cases)==30
    for _,key,template in cases:
        tail=template.partition('срок в {N} ')[-1]
        unit,other=tail.split('.',1)
        assert unit in units
        prefix='и назначает тюремный срок в ' if 'тюремный' in template else 'и отправляет в тюрьму на срок в '
        for n in (1,2,4,5,11,12,14,21,22,25,101,111,114,124,999):
            i=2 if 11<=n%100<=14 else 0 if n%10==1 else 1 if n%10 in (2,3,4) else 2
            expected=prefix+str(n)+' '+units[unit][i]+'.'+other
            shown=replay(prefix+str(n)+' '+unit+'.'+other)
            assert shown==expected and replay(shown)==expected,(key,shown,expected)
    assert replay('Прожил 22 лет.')=='Прожил 22 лет.'
    assert replay('срок в 21 лет.',0)=='срок в 21 лет.'
    nums=g[b'd'][b'num']
    assert len(list(nums.items()))==3042 and {int(n) for _,n in nums.items()}==set(range(1,1000))
    print('30 sentence templates with 15 terms each, second pass and protected links OK')


if __name__=='__main__':
    prison()
    if '--prison' not in sys.argv:
        transfer()

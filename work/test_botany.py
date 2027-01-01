"""Check both the plant raws and the actual expedition formatter."""

import collections
import re
import sys

from common import BUILD, W, dec, enc, read, rows
from screens import verify_finished, verify_overlay
from test_grammar import lua_init


def plant_names():
    result={}
    for path in sorted(BUILD.glob('data/vanilla/vanilla_plants/objects/*.txt')):
        for plant in read(path).split('[PLANT:')[1:]:
            token=plant.partition(']')[0]
            key='PLANT/'+token
            assert key not in result
            fields=dict(re.findall(r'\[(NAME|NAME_PLURAL|ALL_NAMES|SEED):([^\]]+)\]',plant))
            if 'ALL_NAMES' in fields:
                result[key]=(fields['ALL_NAMES'],)*2
            else:
                result[key]=(fields['NAME'],fields['NAME_PLURAL'])
            if 'SEED' in fields:
                result['SEEDS/'+token]=tuple(fields['SEED'].split(':')[:2])
            for i,chunk in enumerate(plant.split('[GROWTH:')[1:]):
                s,p=re.findall(r'\[GROWTH_NAME:([^:]+):([^\]]+)\]',chunk)[0]
                result[f'PLANT_GROWTH/{token}/{i}']=(s,p)
    assert collections.Counter(k.partition('/')[0] for k in result)=={
        'PLANT':225,'SEEDS':157,'PLANT_GROWTH':408}
    return result


def check_tables(data):
    _,_,G,tr=lua_init()
    rows_in_build=rows('phrases',BUILD)
    supply=[r for r in rows_in_build if r[:2]==['D','harvest']]
    assert len(supply)==len(data)
    assert {r[2]:r[3] for r in supply}=={k:p for k,(s,p) in data.items()}
    noun_map={r[1]:r[1:] for r in rows_in_build if r[0]=='C'}

    def cases(name):
        return [dec(G[b'inflect'](enc(name),i)) for i in range(1,7)]

    def expect(name,words):
        actual=cases(name)
        assert actual==words,(name,actual,words)
        if name in noun_map:
            assert noun_map[name]==words,name
        title=name[0].upper()+name[1:]
        assert cases(title)==[s[0].upper()+s[1:] for s in words],name

    counts=collections.Counter()
    for key,(s,p) in data.items():
        kind,raw=key.split('/',1)
        token,_,index=raw.partition('/')
        value=tr[b'outfit_name'](0,enc(kind),b'',enc('PLANT_MAT:'+token+':STRUCTURAL'),
                                 b'',b'',b'',b'',b'',int(index or -1),-1,tr[b'supply_label'])
        assert value and dec(value)==p,(key,p,dec(value) if value else '')
        assert not re.search('[a-zA-Z]',s+p)
        for word in {s,p}:
            nom,gen,dat,acc,ins,prep=cases(word)
            assert all((nom,gen,dat,acc,ins,prep))
            assert nom==word and (acc==nom or acc!=gen),(key,word,acc)
            if word in noun_map:
                assert noun_map[word]==[nom,gen,dat,acc,ins,prep]
        if kind!='PLANT_GROWTH':
            continue
        if s.startswith('плод '):
            assert p=='плоды '+s[5:],(key,s,p)
            counts['fruit']+=1
        for head,forms in (
            ('листья','листья листьев листьям листья листьями листьях'),
            ('пластинки','пластинки пластинок пластинкам пластинки пластинками пластинках'),
            ('цветки','цветки цветков цветкам цветки цветками цветках'),
        ):
            if p.startswith(head+' '):
                expect(p,[v+p[len(head):] for v in forms.split()])
                counts[head]+=1
    assert counts=={'листья':148,'пластинки':2,'цветки':102,'fruit':7},counts
    for value in ('помело','канихуа','личи','киноа','манго','авокадо'):
        expect(value,[value]*6)
    for line in """
чешуйчатые листья кедра|чешуйчатых листьев кедра|чешуйчатым листьям кедра|чешуйчатые листья кедра|чешуйчатыми листьями кедра|чешуйчатых листьях кедра
листы бумаги|листов бумаги|листам бумаги|листы бумаги|листами бумаги|листах бумаги
горькие дыни|горьких дынь|горьким дыням|горькие дыни|горькими дынями|горьких дынях
кобольдова луковица|кобольдовой луковицы|кобольдовой луковице|кобольдову луковицу|кобольдовой луковицей|кобольдовой луковице
сливы|слив|сливам|сливы|сливами|сливах
ивы|ив|ивам|ивы|ивами|ивах
капок|капока|капоку|капок|капоком|капоке
фенестрария|фенестрарии|фенестрарии|фенестрарию|фенестрарией|фенестрарии
какао-деревья|какао-деревьев|какао-деревьям|какао-деревья|какао-деревьями|какао-деревьях
цветы|цветов|цветам|цветы|цветами|цветах
""".strip().splitlines():
        terms=line.split('|')
        expect(terms[0],terms)
    assert data["PLANT/DOG'S TOOTH GRASS"][1]=='свинорой'
    assert data['PLANT/BAMBOO, ARROW'][1]=='стреловидный бамбук'
    assert data['PLANT_GROWTH/PEBBLE PLANTS/1'][1]=='цветки литопса'
    assert [r[4] for r in rows_in_build if r[:3]==['W','n','сливы']]==['слив']
    print('Plant labels',len(supply),'leaf, flower and fruit names',dict(counts))


def check_game(trial,data):
    from raw120_fixtures import crop_capture
    data=crop_capture(trial,data)
    directory=W/'screens'/trial
    verify_finished(directory)
    verify_overlay(directory)
    seen={}
    for line in read(directory/'plurals.txt').splitlines():
        kind,*parts=line.split('\t')
        if kind not in ('PLANT','SEEDS','PLANT_GROWTH'):
            continue
        token,s,p=parts
        key=kind+'/'+token
        assert key not in seen and data.get(key)==(s,p),(key,data.get(key),s,p)
        seen[key]=(s,p)
    assert seen==data,(len(seen),list(data.keys()-seen.keys())[:5])
    print(trial,'plant entries matched in game',len(seen))


if __name__=='__main__':
    data=plant_names()
    check_tables(data)
    for trial in sys.argv[1:]:
        check_game(trial,data)

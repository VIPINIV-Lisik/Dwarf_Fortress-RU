"""Verify mineral names in the game data, item descriptions and supply lists."""

import collections
import re
import sys

from common import BUILD, W, dec, enc, read, rows
from screens import verify_finished, verify_overlay
from test_grammar import lua_init


def check():
    _,_,G,tr=lua_init()
    folder=BUILD/'data/vanilla/vanilla_materials/objects'
    gems=re.findall(r'\[IS_GEM:([^:\]]+):([^:\]]+)',read(folder/'inorganic_stone_gem.txt'))
    assert len(gems)==len(set(gems))==127
    table=rows('phrases',BUILD)
    nouns={r[1]:r[1:] for r in table if r[0]=='C'}
    def cases(name):
        return [dec(G[b'inflect'](enc(name),i)) for i in range(1,7)]
    large={
        1:'крупный крупного крупному крупный крупным крупном'.split(),
        2:'крупная крупной крупной крупную крупной крупной'.split(),
        3:'крупное крупного крупному крупное крупным крупном'.split(),
    }
    genders=collections.Counter()
    for single,many in gems:
        sg,pl=cases(single),cases(many)
        assert pl==nouns[many],many
        assert sg[0]!=sg[1] and sg[3]!=sg[1],sg
        assert pl[0]==pl[3] and pl[0]!=pl[1],pl
        assert len(set(pl))==5 and not re.search('[a-zA-Z]',''.join(sg+pl)),pl
        assert dec(G[b'item_genitive'](enc(single)))==sg[1],sg
        gender=2 if single.endswith(('шпинель','яшма','хризоколла','бирюза')) else (
            3 if single=='тигровое железо' else 1)
        genders[gender]+=1
        assert G[b'gem_gender'](enc(single))==gender,single
        label=tr[b'supply_label'](0,b'GEM',enc(single),b'',b'',b'',b'',b'',b'')
        assert cases(dec(label))==[a+' '+n for a,n in zip(large[gender],sg)],single
    assert genders=={1:119,2:7,3:1},genders
    for line in """
красная шпинель|красной шпинели|красной шпинели|красную шпинель|красной шпинелью|красной шпинели
пурпурные шпинели|пурпурных шпинелей|пурпурным шпинелям|пурпурные шпинели|пурпурными шпинелями|пурпурных шпинелях
пейзажные яшмы|пейзажных яшм|пейзажным яшмам|пейзажные яшмы|пейзажными яшмами|пейзажных яшмах
синие гранаты|синих гранатов|синим гранатам|синие гранаты|синими гранатами|синих гранатах
белые халцедоны|белых халцедонов|белым халцедонам|белые халцедоны|белыми халцедонами|белых халцедонах
образцы тигрового железа|образцов тигрового железа|образцам тигрового железа|образцы тигрового железа|образцами тигрового железа|образцах тигрового железа
кошачьи глаза|кошачьих глаз|кошачьим глазам|кошачьи глаза|кошачьими глазами|кошачьих глазах
лунные камни|лунных камней|лунным камням|лунные камни|лунными камнями|лунных камнях
благородные огненные опалы|благородных огненных опалов|благородным огненным опалам|благородные огненные опалы|благородными огненными опалами|благородных огненных опалах
кирпичи|кирпичей|кирпичам|кирпичи|кирпичами|кирпичах
""".strip().splitlines():
        terms=line.split('|')
        assert cases(terms[0])==terms,terms[0]
    for metal in ('мельхиор','адамантин','необработанный адамантин'):
        for prefix in ('','расплавленный ','кипящий '):
            name=prefix+metal
            assert cases(name)[3]==name,name
    for rock in ('мел','песчаник','сард','меланит','цаворит','танзанит','фиолетовый спессартин',
                 'жёлтый спессартин','рубины','звёздчатые рубины'):
        assert cases(rock)[3]==rock,rock
    print(len(gems),'gem pairs and large gems in six cases',dict(genders))
    return set(gems)


def check_game(trial,gems):
    folder=W/'screens'/trial
    verify_finished(folder)
    verify_overlay(folder)
    records=[row.split('\t') for row in read(folder/'plurals.txt').splitlines()]
    result=[tuple(r[1:]) for r in records if r[0]=='IS_GEM']
    assert len(result)==len(gems) and set(result)==gems,(trial,gems-set(result))
    print(trial,'gem pairs matched in game',len(gems))


if __name__=='__main__':
    gems=check()
    for trial in sys.argv[1:]:
        check_game(trial,gems)

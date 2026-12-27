"""Declensions of stone, metal and gem names used by the game and by DF-RU."""
import re
from edits.y_botany import write_cases


def plural(name):
    # This inflector is restricted to the plural field of IS_GEM. An
    # adjective followed by a noun differs from a sample + genitive phrase.
    for prefix,line in (
        ('образцы ', 'образцы образцов образцам образцы образцами образцах'),
        ('кристаллы ', 'кристаллы кристаллов кристаллам кристаллы кристаллами кристаллах'),
    ):
        if name.startswith(prefix):
            return [w+' '+name[len(prefix):] for w in line.split()]

    *modifiers,noun=name.split()
    special={
        'камни':'камни камней камням камни камнями камнях',
        'глаза':'глаза глаз глазам глаза глазами глазах',
        'шпинели':'шпинели шпинелей шпинелям шпинели шпинелями шпинелях',
        'яшмы':'яшмы яшм яшмам яшмы яшмами яшмах',
        'хризоколлы':'хризоколлы хризоколл хризоколлам хризоколлы хризоколлами хризоколлах',
        'кварцы':'кварцы кварцев кварцам кварцы кварцами кварцах',
    }
    if noun in special:
        forms=special[noun].split()
    else:
        assert noun.endswith(('ы','ки')),name
        stem=noun[:-1]
        forms=[noun,stem+'ов',stem+'ам',noun,stem+'ами',stem+'ах']
    for adj in reversed(modifiers):
        if adj.endswith('ые'):
            words=[adj[:-2]+ending for ending in ('ые','ых','ым','ые','ыми','ых')]
        else:
            assert adj in ('синие','кошачьи'),adj
            stem='син' if adj=='синие' else 'кошачь'
            words=[adj,stem+'их',stem+'им',adj,stem+'ими',stem+'их']
        forms=[a+' '+b for a,b in zip(words,forms)]
    return forms


def apply(t):
    folder='data/vanilla/vanilla_materials/objects/'
    source=t.text(folder+'inorganic_stone_gem.txt')
    gems=re.findall(r'\[IS_GEM:([^:\]]+):([^:\]]+)',source)
    forms={name:plural(name) for _,name in gems}
    assert len(gems)==len(forms)==127
    for adj in ('красн','пурпурн'):
        name=adj+'ая шпинель'
        forms[name]=[name,adj+'ой шпинели',adj+'ой шпинели',adj+'ую шпинель',
                     adj+'ой шпинелью',adj+'ой шпинели']
    forms['кирпичи']='кирпичи кирпичей кирпичам кирпичи кирпичами кирпичах'.split()

    # These are materials even when their names coincide with proper names.
    # Their liquid and gaseous phases have separate dictionary entries.
    direct={'мел','песчаник','сард','меланит','цаворит','танзанит',
            'фиолетовый спессартин','жёлтый спессартин'}
    for metal in ('мельхиор','адамантин','необработанный адамантин'):
        direct.update([metal,'кипящий '+metal,'расплавленный '+metal])
    for row in t.tables['phrases']:
        if row[0]=='C' and row[1] in direct:
            forms[row[1]]=[*row[1:4],row[1],*row[5:]]
    assert direct<=forms.keys(),direct-forms.keys()
    assert all(len(words)==6 and words[0]==name for name,words in forms.items())
    write_cases(t,forms)
    t.meta['mineral_cases']=len(forms)

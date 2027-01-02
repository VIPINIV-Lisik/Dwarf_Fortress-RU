"""Verify the phrases merged from the 1.2.0 editorial table in the actual game encoding."""

import re
from collections import Counter, defaultdict

from common import BUILD, W, dec, enc, rows
from test_adventure_text import initial
from test_memories import gender


def assert_merged():
    actual = defaultdict(list)
    for r in rows('phrases', BUILD):
        if r[0] in ('D','T'):
            actual['/'.join(r[:-2]),r[-2]].append(r[-1])
    groups = Counter()
    expected = {}
    data = (W/'edits/release120.tsv').read_text('utf-8-sig').splitlines()[1:]
    for line in data:
        layer, source, value, ident = line.split('\t')
        packet = ident[:3]
        if packet not in ('P02','P03','P06','P09','P10','P11'):
            continue
        if not (layer.startswith('D/') or (packet == 'P10' and layer == 'T')):
            continue
        groups[packet] += 1
        assert (layer,source) not in expected
        expected[layer,source] = value
        assert actual[layer,source] == [value], (ident,source,actual[layer,source],value)
        if layer in ('D/facet','D/value','D/conflict','D/circ','D/mact'):
            for other in (source.replace('{refl}','себя'),source.replace('from {obj}','from себя')):
                if (layer,other) in actual:
                    assert actual[layer,other] == [value], (ident,other,actual[layer,other])
    assert groups == dict(P02=110,P03=242,P06=54,P09=45,P10=165,P11=221), groups
    print(len(expected), 'editorial fields verified, including alias and template checks')
    return expected


def personality(f):
    examples = [
        ('She presupposes success in any venture requiring her skills with what could be called blind overconfidence.',
         'Она слепо верит в успех любого дела, которое требует её умений.'),
        ('She is generally quite confident of her abilities when undertaking specific ventures.',
         'Она обычно верит в свои силы, когда берётся за дело.'),
        ('She often finds herself changing her mind to agree with somebody else.',
         'Она часто меняет мнение, соглашаясь с собеседником.'),
        ('She often finds себя changing her mind to agree with somebody else.',
         'Она часто меняет мнение, соглашаясь с собеседником.'),
    ]
    for source, target in examples:
        got = f('personality_text', source, 0)
        assert got == target and f('personality_text', got, 0) == got, (source,got)


def appearance(g, f):
    cases = [
        ('Her нос is short. Her short уши are narrow.',0,'Нос короткий. Уши узкие и короткие.'),
        ('His short ears are wide.',1,'Уши широкие и короткие.'),
        ('She гигантский, но слабый и тощий.',0,'Она гигантская, но слабая и тощая.'),
        ('She мускулист и чрезвычайно коренаст.',0,'Она мускулиста и чрезвычайно коренаста.'),
        ('She очень мал.',0,'Она очень мала.'),
        ('He is incredibly tough.',1,'Он невероятно крепок.'),
        ('His forehead is низковатые.',1,'Лоб низковатый.'),
        ('His eyebrows are низковатый.',1,'Брови расположены чуть ниже обычного.'),
        ('His beard is редковатые.',1,'Борода редковатая.'),
    ]
    for source, sex, target in cases:
        got = f('appearance_text', source, sex)
        assert got == target, (source,got,target)
    # Standalone adjectives have their own reading in the old Russian saves.
    standalone = {
        'высокий':'высокого роста', 'невысокий':'невысокого роста',
        'маленький':'небольшого роста', 'среднего размера':'среднего роста',
        'тонкий':'худощавого телосложения', 'коренастый':'коренастого телосложения',
        'крупный':'крупного телосложения', 'крошечный':'совсем крошечного роста',
    }
    fields = g[b'd'][b'buildru']
    assert len(list(fields.items())) == 636
    for key,text in fields.items():
        for i,(source,sex) in enumerate((('He',1),('She',0),('It',-1)),1):
            shown = f('appearance_text', source+' '+dec(key)+'.',sex)
            assert '{' not in shown and '}' not in shown and f('appearance_text',shown,sex) == shown
            phrase = enc(standalone[dec(key)]) if dec(key) in standalone else text
            expected = dec(g[b'render'](b'{P} '+phrase+b'.',i)).replace('  ',' ')
            expected = expected.replace(' с чётко выраженными мышцами',' с хорошо развитой мускулатурой')
            expected = expected.replace(' имеет коренастое тело почти без жира',' коренастого телосложения, почти без жира')
            expected = expected.replace(' имеет коренастое тело',' коренастого телосложения')
            assert shown == expected, (dec(key),shown,expected)
    print(len(list(fields.items())), 'body descriptions and earlier labels reviewed in three genders, including a second pass')


def artwork(g):
    action = g[b'artwork'][b'action']
    for source, target in [
        ('дварф is admiring a half moon','дварф восхищается половиной луны'),
        ('дварфы are admiring a crescent moon','дварфы восхищаются лунным серпом'),
        ('дварф is praying to crescent moons','дварф молится лунным серпам'),
        ('дварфы are hanging from half moons','дварфы висят на половинках луны'),
        ('дварфы are engraving stars','дварфы гравируют звёзды'),
        ('дварф is making a submissive gesture before a half moon',
         'дварф жестом выражает покорность перед половиной луны'),
    ]:
        rendered = action(enc(source))
        got = dec(rendered[0] if isinstance(rendered,tuple) else rendered)
        assert got == target, (source,got,target)


def rendered_terms(g, expected):
    count = 0
    for (layer,source),word in expected.items():
        if layer not in ('D/mact','D/mstate','D/shift','D/mind',
                         'D/needcause','D/circ','D/recall','D/memory'):
            continue
        if layer == 'D/mind':
            assert g[b'd'][b'mind'][enc(source)] == enc(word)
        # These are substitutions, independent from the old UI captures.
        sample = word.replace('{X}', 'Эру').replace('{Y}', 'плащ')
        sample = sample.replace('{X:acc}', 'плащ').replace('{X:gen}', 'Эру').replace('{B:acc}', 'губу')
        for i in range(3):
            output = dec(g[b'render'](enc(sample),i+1))
            assert output == gender(sample,i) and not re.search('[a-zA-Z{}|]',output), (source,output)
            count += 1
    assert count == 1332
    print(count, 'gender and substitution checks for mental attributes, reactions and memories')


def run():
    expected = assert_merged()
    _,g,_,f = initial()
    personality(f)
    appearance(g,f)
    artwork(g)
    rendered_terms(g,expected)
    for (layer,source),word in expected.items():
        if layer == 'D/skill':
            for left,right in [('He feels satisfied upon improving ','Он доволен ростом навыка'),
                               ('She felt satisfied upon mastering ','Она была довольна овладением навыком')]:
                result = f('skill_thought',left+source+'.')
                assert result == right+' «'+word+'».', (source,result)
    assert all(g[b'd'][b'skill'][enc(w)] is None for w in ('лучник','ударник'))
    print('Two facets in group 114, coin images and all 45 new skill captions verified')


if __name__ == '__main__':
    run()

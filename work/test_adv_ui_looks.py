"""Character creation descriptions. Test the same game-encoded modules as DFHack."""

import re
import sys

from common import BUILD, REP, W, dec, enc, read, to_tsv, write
from evidence import Evidence


def clean(text):
    return ' '.join(text.replace('|',' ').split())


def describe_fn():
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    path=BUILD/'df-ru'
    prefix=(path.relative_to(W.parent).as_posix()+'/').encode('ascii')

    def module(name):
        code=(path/'adaptation'/(name+'.lua')).read_bytes()
        return lua.execute(code.replace(b"'df-ru/",b"'"+prefix))

    grammar=module('grammar')
    grammar[b'load'](prefix+b'phrases.txt')
    for name in ('bestiary','english','prose','character'):
        mod=module(name)(grammar)

    def convert(source,sex):
        return clean(dec(mod[b'appearance_text'](enc(clean(source)),int(sex))))
    return convert


def fixed_forms(convert):
    samples={
        'His crinkly dense волосы is extremely long.':'У него чрезвычайно длинные, густые и курчавые волосы.',
        'Her волосы is crinkly.':'Волосы вьются мелкими кудрями.',
        'His crinkly борода is short.':'Курчавая борода короткая.',
        'His crinkly усы are long.':'Курчавые усы длинные.',
        'Her curly волосы is short.':'Кудрявые волосы короткие.',
        'Her somewhat splayed out short уши are extremely narrow.':'У неё короткие, чрезвычайно узкие и заметно оттопыренные уши.',
        'His уши are splayed out.':'Уши оттопырены.',
        'Her уши are slightly splayed out.':'Уши слегка оттопырены.',
        'His small-lobed уши are very splayed out.':'Уши с маленькими мочками сильно оттопырены.',
        'His уши are slightly flattened.':'Уши слегка прижаты к голове.',
        'Her уши are very flattened.':'Уши плотно прижаты к голове.',
        'Her slightly flattened уши have nearly fused lobes.':'У неё слегка прижатые к голове уши с почти приросшими мочками.',
        'Her кожа is коричный.':'Кожа цвета корицы.',
        'His волосы is коричный.':'Волосы цвета корицы.',
        'His глаза are коричневый.':'Глаза карие.',
        'His коричный глаза are protruding.':'Глаза цвета корицы выпуклые.',
        'Her глаза are латунный.':'Глаза цвета латуни.',
        'His сепиевый глаза are slightly protruding.':'Глаза цвета сепии слегка выпуклые.',
        'Her глаза are гелиотроповый.':'Глаза цвета гелиотропа.',
        'Her волосы is красного дерева.':'Волосы цвета красного дерева.',
        'Her thick губы are broad.':'Пухлые губы широкие.',
        'His губы are somewhat thick.':'Губы довольно пухлые.',
        'His somewhat short голова is somewhat narrow.':'Голова довольно короткая и узкая.',
        'Her quite long брови are quite dense.':'Брови весьма длинные и густые.',
        'Her бронзовый глаза are slightly close-set.':'Бронзовые глаза посажены чуть ближе обычного.',
        'His красный глаза are slightly wide-set.':'Красные глаза посажены чуть шире обычного.',
        'Her волосы is crinkly. Her волосы is шоколадный.':'Шоколадные волосы вьются мелкими кудрями.',
        'His волосы is crinkly. His волосы is коричный.':'Волосы цвета корицы вьются мелкими кудрями.',
        'Her slightly close-set бронзовый глаза are round.':'Круглые бронзовые глаза посажены чуть ближе обычного.',
        'His slightly wide-set гелиотроповый глаза have thin irises.':'Глаза цвета гелиотропа с узкой радужкой посажены чуть шире обычного.',
        'His красный глаза are bulging.':'Красные глаза навыкате.',
        'Her брови are slightly low.':'Брови расположены чуть ниже обычного.',
        'His quite dense брови are high.':'Весьма густые брови высоко посажены.',
        'Her брови are somewhat high.':'Брови расположены довольно высоко.',
        'His slightly low брови are slightly sparse.':'Негустые брови расположены чуть ниже обычного.',
        'Her somewhat high брови are short.':'Короткие брови расположены довольно высоко.',
        'His short low брови are quite dense.':'Весьма густые короткие брови низко посажены.',
        'Her зубы are gapped.':'Между зубами заметны щели.',
        'His зубы are widely-spaced.':'Зубы редко посажены.',
        'Her зубы are crowded.':'Зубы тесно прижаты друг к другу.',
        'His зубы are tangled.':'Зубы растут внахлёст.',
    }
    bad=[]
    for src,want in samples.items():
        got=convert(src,int(src.startswith('His ')))
        if got!=want:
            bad.append((src,got,want))
    for example in bad:
        print(*example,sep=' | ')
    print('Appearance examples',len(samples),'failed',len(bad))
    assert not bad


def shades(convert):
    catalog=BUILD/'data/vanilla/vanilla_descriptors/objects/descriptor_color_standard.txt'
    names=re.findall(r'\[NAME:([^\]]+)\]',read(catalog))
    assert len(names)==136
    errors=[]
    for shade in names:
        eyes=convert('Her глаза are '+shade+'.',0).removeprefix('Глаза ').removesuffix('.')
        skin=convert('His кожа is '+shade+'.',1).removeprefix('Кожа ').removesuffix('.')
        full=eyes.startswith('цвета ')
        if shade.startswith('цвета '):
            assert eyes==skin==shade,(shade,eyes,skin)
        if not full:
            assert eyes.endswith(('ые','ие')) and skin.endswith(('ая','яя')),(shade,eyes,skin)
        subject='глаза '+eyes if full else eyes+' глаза'
        beard='борода '+skin if full else skin+' борода'
        for src,want in (
            ('Her '+shade+' глаза are round.',subject.capitalize()+' круглые.'),
            ('His narrow '+shade+' глаза are wide-set.','Узкие '+subject+' широко посажены.'),
            ('His '+shade+' борода is short.',beard.capitalize()+' короткая.'),
        ):
            got=convert(src,int(src.startswith('His ')))
            if got!=want:
                errors.append((src,got,want))
    print('Color names',len(names),'forms',5*len(names),'failed',len(errors))
    assert not errors,errors[:4]


def review(test,tag,description,sex):
    bad=re.search(r'[a-zA-Z{}]|\.\.\.|цвета цвета|коричные\b|сепиев(?:ая|ые)|латунные глаза|'
                  r'раздутые (?:\S+ ){0,3}уши|уши [^.]*раздутые|сморщенн\w+ (?:\S+ ){0,3}волосы',description)
    test.expect(not bad,tag,'language',description[:400] if bad else '')
    opposite=r'\b(?:он|у него)\b' if sex=='0' else r'\b(?:она|у неё)\b'
    test.expect(sex in ('0','1') and not re.search(opposite,description,re.I),tag,'sex mismatch',sex,description[:180])
    test.expect(description.endswith('.') and len(description)>80,tag,'incomplete paragraph',description)


def examples(test,key):
    return [(g,v) for k,g,v in test.table(key) if k=='appearance_text']


def source(trial,convert):
    test=Evidence(trial)
    samples=examples(test,'lookSource')
    test.expect(len(samples)==161,'whole set',len(samples))
    # Color and styling may be combined into one sentence. Every named
    # feature still has to be present in the final description.
    parts=set('брови переносица голова уши глаза нос губы зубы ресницы усы борода бакенбарды волосы кожа'.split())
    lines=[]
    for i,(sex,original) in enumerate(samples):
        body=convert(original,sex)
        review(test,'look'+str(i),body,sex)
        expected=parts.intersection(re.findall(r'\w+',original.lower()))
        found=set(re.findall(r'\w+',body.lower()))
        if 'зубами' in found:
            found.add('зубы')
        test.expect(expected<=found,i,'lost detail',sorted(expected-found),body)
        test.stats['details']+=len(expected)
        for marker in ('crinkly','splayed out','flattened','коричный','латунный','сепиевый'):
            if marker in original:
                test.stats[marker]+=1
        lines.append([sex,clean(original),body])
    test.stats['unique']=len({r[1] for r in lines})
    test.expect(test.stats['unique']==len(samples),'failed to reroll',test.stats['unique'])
    write(REP/('adv-look-text-'+trial+'.tsv'),to_tsv(lines))
    return test.result('adv-look-source')


def screen(trial):
    test=Evidence(trial)
    samples=examples(test,'lookDisplay')
    test.expect(len(samples)==42,'complete route',len(samples))
    test.expect(len(set(samples[:-1]))==41,'random appearance did not change')
    test.expect(samples[-2]==samples[-1],'changed after tab switch')
    test.expect(len({g for g,v in samples})==1,'sex changed on reroll')
    test.expect('Принять характер' in test.raw('mind'),'character tab not reached')
    for i,(g,raw) in enumerate(samples):
        tag='look'+str(i) if i<41 else 'returnLook'
        w,h,page=test.snap(tag)
        x=w//2-39
        lines=[line[x:x+75].strip() for line in page[17:h-15]]
        visible=' '.join(s for s in lines if s)
        expected=clean(raw)
        review(test,tag,visible,g)
        test.expect(visible==expected,tag,'screen differs from description',visible,expected)
        test.expect(all(len(row)<=75 for row in raw.split('|')),tag,'line width')
        test.expect('Внешность' in page[14] and 'Принять внешность' in page[h-3],tag,'tabs')
        test.expect('Случайная внешность' in page[h-7],tag,'reroll')
        if 'без учёта' in page[h-10]:
            test.expect('с учётом происхождения' in page[h-7],tag,'ancestry')
            test.stats['two options']+=1
        test.stats['characters']+=len(visible)
    return test.result('adv-look')


if __name__=='__main__':
    args=sys.argv[1:]
    if not args or args[0]=='--source':
        convert=describe_fn()
        fixed_forms(convert)
        shades(convert)
        if args:
            assert args[1:] and all([source(name,convert) for name in args[1:]])
    else:
        assert all([screen(name) for name in args])

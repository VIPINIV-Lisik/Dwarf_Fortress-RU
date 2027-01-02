"""Verify old-save colours, dye mixtures and the exact names of stain sources."""

import re
import sys

from common import BUILD, W, dec, enc, read
from screens import verify_overlay
from test_adventure_text import initial
from test_item_refresh import DRESS, NORMAL, item_text

EXAMPLES=[
    'Цвет нити — розовато-лиловый. Смешаны красители из коры ясеня, листьев красного шпината, ягод восковницы и клюквы.',
    'Предмет цвета слоновой кости. Использован малиновый краситель.',
    'Нить цвета морской волны. Смешаны изумрудный краситель и клюквенный краситель.',
    'Цвет — медово-золотистый. Смешаны красители из ежевики и листьев восковницы.',
    'Цвет нити — красный. Смешаны красители из малины, черники и голубики.',
    'На поверхности брызги крови дварфа.',
    'На поверхности слой яда гигантского пещерного паука.',
    'На поверхности слой красителя из коры ясеня.',
    'На поверхности налёт снега.',
    'На поверхности слой стоячей воды.',
    'На поверхности кровь курицы.',
    'На поверхности брызги крови дварфа (Cog Helmsmith).',
    'На поверхности слой крови детёныша гигантского чёрного ворона.',
    'На поверхности слой сукровицы огрихи.',
    'На поверхности капли воды.',
]


def raw_names(paths,pattern):
    by_name={}
    count=0
    for p in paths:
        control=(W/'staging/english'/p.relative_to(BUILD)).read_bytes().decode('cp437')
        for en,ru in zip(re.findall(pattern,control),re.findall(pattern,read(p)),strict=True):
            assert by_name.setdefault(en,ru)==ru,(en,ru)
            count+=1
    assert count>0
    return by_name


def check():
    _,g,_,f=initial()
    def table(tag):
        return {dec(k):dec(v) for k,v in g[b'd'][enc(tag)].items()}
    vanilla=BUILD/'data/vanilla'
    palette=raw_names([vanilla/'vanilla_descriptors/objects/descriptor_color_standard.txt'],r'\[NAME:([^\]]+)\]')
    pigments=raw_names(vanilla.glob('*/objects/plant*.txt'),r'\[STATE_NAME_ADJ:ALL_SOLID:([^\]]+)\]')
    pigments={k:v for k,v in pigments.items() if k.endswith(' dye')}
    species=raw_names(vanilla.glob('*/objects/creature*.txt'),
                      r'\[(?:NAME|CASTE_NAME|GENERAL_BABY_NAME|GENERAL_CHILD_NAME|BABYNAME|CHILDNAME):([^:\]]+)')
    assert (len(palette),len(pigments),len(species))==(136,72,1762)
    assert palette==table('item_tint') and pigments==table('item_dye') and species==table('stain_species')
    for en,ru in palette.items():
        for dye,name in pigments.items():
            for lead,plain,short,normal in [('The thread is ','Нить ','Нить ','Цвет нити — '),
                                            ('The object is ','Этот предмет - ','Предмет ','Цвет — ')]:
                expected=(short if ru.startswith('цвета ') else normal)+ru+'. Использован '+name+'.'
                for source in (lead+en+' with '+dye+'.',plain+ru+' with '+name+'.'):
                    got=f('item_desc',source)
                    assert got==expected,(source,got,expected)
    for name in pigments:
        ru=pigments[name]
        for s in (name,ru):
            result=f('item_desc','It is covered with a covering of '+s+'.')
            assert result=='На поверхности слой '+dec(g[b'inflect'](enc(ru),2))+'.',result
    for en,ru in species.items():
        for kind,noun,case in [('blood','кровь','крови'),('tears','слёзы','слёз'),('venom','яд','яда')]:
            source=en+' '+kind
            result=f('item_desc','It is covered with '+source+'.')
            assert result and result.startswith('На поверхности '+noun+' ') and not re.search('[a-zA-Z]',result),(en,result)
            assert result==f('item_desc','It is покрытый with '+ru+' '+noun+'.'),(en,ru,result)
            suffix=result.removeprefix('На поверхности '+noun+' ')[:-1]
            assert f('spatter_label','a spattering of '+source,200)=='брызги '+case+' '+suffix,en
    assert f('item_desc',"It is covered with Тикут Роза's дварф кровь.")=='На поверхности кровь дварфа (Тикут Роза).'
    assert f('item_desc','Нить цвета морской волны with голубичный краситель.')=='Нить цвета морской волны. Использован голубичный краситель.'
    assert f('item_desc','This is a книга «The thread is red with ash bark dye».')=='Это книга «The thread is red with ash bark dye».'
    for unknown in ('The object is large with four handles.', 'The object is red with a blue star.',
                    'The thread is entwined with a ring.', 'The object is blue with mister dye.',
                    'It is covered with mistwolf blood.'):
        assert not f('item_desc',unknown),unknown
    assert not f('spatter_label','A covering of mistwolf blood',100)
    for v in ('киви','билоу','титанобоа','динго','гризли','эму','коати'):
        assert f('spatter_label','слой of '+v+' кровь',100)=='слой крови '+v
    print(len(palette),'shades x',len(pigments),'dyes x thread/object x two languages,',
          len(species),'stain sources x 3 substances OK')


def live(tag):
    root=W/'screens'/tag
    verify_overlay(root)
    assert read(root/'status.txt').strip().endswith('test finished')
    rows=[line.split('\t') for line in read(root/'swatches.txt').split('\n') if line]
    assert len(rows)==len(EXAMPLES)+2 and rows[0][1:]==rows[-1][1:]
    results={}
    for (key,n,raw,rendered),expected in zip(rows,[NORMAL]+[DRESS+' '+s for s in EXAMPLES]+[NORMAL],strict=True):
        p=root/('detail0.txt' if key=='original' else 'dye'+key+'.txt')
        width,visible=item_text(p)
        if tag in ('playDyeN3','playDyeWideN3') and key=='12':
            assert expected.endswith('брызги крови дварфа (Cog Helmsmith).')
            expected=expected.replace('крови дварфа (','крови (')
        assert all(len(s)<=int(n) for s in rendered.split('|')),(key,rendered)
        assert visible==expected,(tag,key,visible,expected)
        assert ' '.join(rendered.replace('|',' ').split())==expected,(key,rendered)
        results[key]=(raw,visible)
    _,cloth=item_text(root/'detail5.txt')
    assert 'Смешаны красители из коры ясеня, листьев красного шпината, ягод восковницы и клюквы.' in cloth,cloth
    assert 'На поверхности капли воды.' in cloth
    print(tag,width,'columns, restored card and',len(EXAMPLES),'legacy item previews OK')
    return width,results


if __name__=='__main__':
    check()
    if sys.argv[1:]:
        data=dict(live(k) for k in sys.argv[1:])
        assert set(data)=={160,192} and data[160]==data[192]

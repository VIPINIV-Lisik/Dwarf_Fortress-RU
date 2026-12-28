"""Whole winter labels, event replay and the nouns used by Adventure Mode."""
from common import to_tsv
from edits.y_botany import write_cases


CASES = """
снег снега снегу снег снегом снеге
сугроб сугроба сугробу сугроб сугробом сугробе
снежок снежка снежку снежок снежком снежке
снежки снежков снежкам снежки снежками снежках
снеговик снеговика снеговику снеговика снеговиком снеговике
снеговики снеговиков снеговикам снеговиков снеговиками снеговиках
горсть горсти горсти горсть горстью горсти
куча кучи куче кучу кучей куче
кучи куч кучам кучи кучами кучах
кучка кучки кучке кучку кучкой кучке
груда груды груде груду грудой груде
кусок куска куску кусок куском куске
куски кусков кускам куски кусками кусках
ком кома кому ком комом коме
комок комка комку комок комком комке
налёт налёта налёту налёт налётом налёте
пара пары паре пару парой паре
пары пар парам пары парами парах
вязанка вязанки вязанке вязанку вязанкой вязанке
рукавицы рукавиц рукавицам рукавицы рукавицами рукавицах
туфли туфель туфлям туфли туфлями туфлях
кремни кремней кремням кремни кремнями кремнях
трут трута труту трут трутом труте
дрова дров дровам дрова дровами дровах
трутница трутницы трутнице трутницу трутницей трутнице
трутницы трутниц трутницам трутницы трутницами трутницах
паёк пайка пайку паёк пайком пайке
пайки пайков пайкам пайки пайками пайках
наконечники наконечников наконечникам наконечники наконечниками наконечниках
ножны ножен ножнам ножны ножнами ножнах
лоскут лоскута лоскуту лоскут лоскутом лоскуте
лоскуты лоскутов лоскутам лоскуты лоскутами лоскутах
ветки веток веткам ветки ветками ветках
рукоять рукояти рукояти рукоять рукоятью рукояти
"""

WEATHER = """
It is snowing.|Идёт снег.
It is snowing outside.|Снаружи идёт снег.
Looks to be snowing outside.|Похоже, снаружи идёт снег.
It has started snowing.|Пошёл снег.
It starts to snow.|Пошёл снег.
It begins to snow.|Пошёл снег.
It is snowing heavily.|Идёт сильный снег.
It is snowing lightly.|Идёт лёгкий снег.
It has stopped snowing.|Снег прекратился.
It stops snowing.|Снег прекратился.
The snow has stopped.|Снег прекратился.
The snow is melting.|Снег тает.
A snow storm has come.|Началась метель.
A snowstorm has come.|Началась метель.
A blizzard has come.|Началась вьюга.
The snow storm has passed.|Метель утихла.
The snowstorm has passed.|Метель утихла.
The blizzard has passed.|Вьюга утихла.
You are caught in a snow storm.|Вы попали в метель.
You are caught in a snowstorm.|Вы попали в метель.
You are caught in a blizzard.|Вас застигла вьюга.
You are caught in the snow.|Вы попали под снег.
You are covered in snow.|Вас засыпало снегом.
You are covered with snow.|Вас засыпало снегом.
You are standing in the snow.|Вы стоите в снегу.
You are walking through the snow.|Вы идёте по снегу.
You lie down in the snow.|Вы ложитесь в снег.
You fall into the snow.|Вы падаете в снег.
You fall into a snowdrift.|Вы падаете в сугроб.
You slip on the ice.|Вы поскальзываетесь на льду.
You sleep on the ice.|Вы спите на льду.
I slept on ice.|Пришлось спать на льду.
I was out in a blizzard.|Меня застигла вьюга.
I was in a snow storm.|Мне пришлось переждать метель.
It was snowing on me.|Меня засыпало снегом.
It is raining and snowing.|Идёт дождь со снегом.
It is snowing and raining.|Идёт снег с дождём.
"""


def tiles():
    # Native assembly can translate each token before joining the name.
    # The second spelling is what the player would see with only that pass.
    for gender, raw in enumerate([
        'Floor|Пол|пол;Ice Floor|ледяной пол|ледяной пол;Ramp|Пандус|пандус;Slope|Склон|склон;'
        'Boulder|Валун|валун;Stone|Камень|камень;Sand|Песок|песок;Ice|Лёд|лёд;'
        'Bush|Куст|куст;Shrub|Кустарник|кустарник;Sapling|Саженец|саженец;Trunk|Ствол|ствол',
        'Wall|Стена|стена;Ground|Земля|земля;Dirt|Грязь|земля;Soil|Почва|почва;'
        'Branch|Ветка|ветка;Road|Дорога|дорога;Stairway|Лестница|лестница;'
        'Pillar|Колонна|колонна;Clay|Глина|глина',
        'Tree|Дерево|дерево;Plant|Растение|растение;Field|Поле|поле',
        'Stairs|Ступени|ступени;Leaves|Листья|листья;Branches|Ветви|ветви;'
        'Stones|Камни|камни;Pebbles|Галька|камешки;Rocks|Камни|камни'
    ]):
        for item in raw.split(';'):
            yield (*item.split('|'),gender)
    for en, native, ru in [('', '', ''), ('Dense ', 'Густой ', 'густая '),
                           ('Sparse ', 'Редкий ', 'редкая ')]:
        for grass, label, name in [('Grass', 'Трава', 'трава'), ('Dry Grass', 'Сухая трава', 'сухая трава'),
                                   ('Dead Grass', 'Мёртвая трава', 'мёртвая трава')]:
            yield en+grass,native+label,ru+name,1


def apply(t):
    seen={r[1] for r in t.tables['phrases'] if r[0]=='C'}
    forms={v[0]:v for v in map(str.split,CASES.strip().splitlines()) if v[0] not in seen}
    write_cases(t,forms)
    weather=dict(s.split('|') for s in WEATHER.strip().splitlines())
    for key,value in weather.items():
        t.term(key,value,'existing')
        t.term(key,value,'ui')
    for file in ('say','reports'):
        path=f'df-ru/adaptation/{file}.tsv'
        lines=dict(row.split('\t') for row in t.extra[path].splitlines())
        lines.update(weather)
        t.extra[path]=to_tsv(lines.items())
        if file=='say':
            t.meta['embedded_speech']=len(lines)

    # The prefix alone has no gender information. It can precede a mod's
    # plant name, a plural or an arbitrary material in a different buffer.
    t.term('Snow-covered ','Под снегом — ','existing')
    t.term(' as well as ', ', а также ', 'existing')
    keys={}
    for en,native,ru,gender in tiles():
        word=('Заснеженный','Заснеженная','Заснеженное','Заснеженные')[gender]+' '+ru
        for key in (en,native,ru):
            keys.setdefault(key.lower(),word.lower())
        for name in dict.fromkeys(('Snow-covered '+en, 'Snow-covered '+native,
                                    'Заснеженный '+native, 'Под снегом — '+native)):
            t.term(name,word,'ui')
            t.term(name.lower(),word.lower(),'ui')
    for key,value in keys.items():
        t.domain('snow_tile',key,value)
    for line in """
snowfall|снегопад
snow storm|метель
snowstorm|метель
blizzard|вьюга
snowdrift|сугроб
snowball|снежок
snowballs|снежки
snowman|снеговик
snowmen|снеговики
light snow|лёгкий снег
heavy snow|сильный снег
deep snow|глубокий снег
fresh snow|свежий снег
packed snow|утрамбованный снег
melting snow|тающий снег
snow layer|слой снега
snow слой|слой снега
снег слой|слой снега
слой снег|слой снега
a layer of snow|слой снега
a dusting of snow|тонкий слой снега
тонкий слой снег|тонкий слой снега
a pile of snow|куча снега
куча снег|куча снега
a small pile of snow|кучка снега
кучка снег|кучка снега
a handful of snow|горсть снега
a lump of ice|кусок льда
snow and ice|снег и лёд
ice and snow|лёд и снег
""".strip().splitlines():
        key,value=line.split('|')
        t.term(key,value,'ui')
        t.term(key.capitalize(),value.capitalize(),'ui')
    for left,right in [('and','и'),('or','или'),('but','но'),('and then','а затем'),
                       ('as well as','а также'),('and/or','и/или')]:
        for a,b in [('', ''),(' ', ' '),('', ' '),(' ', '')]:
            t.term(a+left+b,a+right+b,'ui',replace=False)
        t.term(left.capitalize(),right.capitalize(),'ui',replace=False)
    t.meta['winter_terms']={'weather':len(weather),'terrain':len(keys),'nouns':len(forms)}

"""Whole winter labels, event replay and the nouns used by Adventure Mode."""
from common import load_terms, term_rows, to_tsv
from edits.y_botany import write_cases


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
    forms = {row[0]: row for row in term_rows('winter-cases.tsv', 6) if row[0] not in seen}
    write_cases(t,forms)
    weather = load_terms('winter-reports.tsv')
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
    for key, value in load_terms('winter-terms.tsv').items():
        t.term(key,value,'ui')
        t.term(key.capitalize(),value.capitalize(),'ui')
    for left,right in [('and','и'),('or','или'),('but','но'),('and then','а затем'),
                       ('as well as','а также'),('and/or','и/или')]:
        for a,b in [('', ''),(' ', ' '),('', ' '),(' ', '')]:
            t.term(a+left+b,a+right+b,'ui',replace=False)
        t.term(left.capitalize(),right.capitalize(),'ui',replace=False)
    t.meta['winter_terms']={'weather':len(weather),'terrain':len(keys),'nouns':len(forms)}

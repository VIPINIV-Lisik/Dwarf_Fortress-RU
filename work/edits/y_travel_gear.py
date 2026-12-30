"""Vocabulary for equipment, actions and body parts in English and mixed saves."""
import re
from common import BASE, to_tsv
from edits.y_botany import write_cases


def materials(text):
    # Keep state names and adjectives together. A bare "ash" can also be
    # a powder. Use these pairs only in the material slot of an item.
    for kind, token, body in re.findall(
            r'\[(PLANT|INORGANIC):([^:\]]+)\](.*?)(?=\[(?:PLANT|INORGANIC):|\Z)', text, re.S):
        sections = [('SOLID', body)] if kind == 'INORGANIC' else re.findall(
            r'\[USE_MATERIAL_TEMPLATE:(WOOD|THREAD):[^\]]+\](.*?)(?=\[(?:USE_MATERIAL_TEMPLATE|MATERIAL):|\Z)',
            body, re.S)
        for material, section in sections:
            names = re.findall(r'\[STATE_(?:NAME_ADJ|NAME|ADJ):(?:SOLID|ALL_SOLID|ALL):([^\]]+)\]', section)
            if names:
                yield (material, token), names
            elif material == 'SOLID':
                gem = re.search(r'\[IS_GEM:([^:\]]+):', section)
                if gem:
                    yield ('GEM', token), [gem[1]]


def anatomy(text):
    for index, (tag, one, many) in enumerate(re.findall(r'\[BP:([^]:]+):([^]:]+):([^]:]+)\]', text)):
        yield (index, tag, 1), one
        yield (index, tag, 2), one + 's' if many == 'STP' else many


def catch(text):
    for token, body in re.findall(r'\[CREATURE:([^]:]+)\](.*?)(?=\[CREATURE:|\Z)', text, re.S):
        if '[FISHITEM]' not in body:
            continue
        names = re.search(r'\[NAME:([^]:]+):([^]:]+):', body)
        if names:
            yield (token, 1), names[1]
            yield (token, 2), names[2]


def modifiers(t):
    path = 'df-ru/adaptation/modifiers.tsv'
    table = {row[1]: row for row in (line.split('\t') for line in t.extra[path].splitlines())}
    for word in ('вытяжной', 'дублёный', 'разделанный', 'неразделанный', 'пресный',
                 'огранённый', 'неогранённый', 'необработанный', 'сушёный', 'метательный'):
        for gender, ends in [('m', 'ый ого ому ый ым ом'), ('f', 'ая ой ой ую ой ой'),
                             ('n', 'ое ого ому ое ым ом'), ('p', 'ые ых ым ые ыми ых')]:
            forms = [word[:-2] + end for end in ends.split()]
            if gender == 'm':
                forms[0] = forms[3] = word
            table.setdefault(forms[0], [gender, *forms])
    t.extra[path] = to_tsv(table.values())
    t.meta['modifier_cases'] = len(table)


def apply(t):
    def pairs(file, parse):
        path = file.relative_to(BASE).as_posix()
        source = dict(parse((t.original / path).read_bytes().decode('cp437')))
        target = dict(parse(t.text(path)))
        assert source.keys() == target.keys(), path
        for key, name in source.items():
            yield key, name, target[key]

    solid, wood, limbs = {}, {}, {}
    for folder, mask in [('materials', 'inorganic'), ('plants', 'plant')]:
        for file in sorted(BASE.glob(f'data/vanilla/vanilla_{folder}/objects/{mask}*.txt')):
            for (kind, token), en, ru in pairs(file, materials):
                value = ru[0]
                if kind == 'WOOD':
                    if token == 'PALM':
                        value = 'древесина кокосовой пальмы'
                    # Several trees have a special adjectival form in the
                    # game, e.g. oaken. Others use the wood's name directly.
                    for name in en:
                        stem = name.removesuffix(' wood')
                        for word in (stem, stem + ' wood'):
                            assert wood.setdefault(word, value) == value, word
                else:
                    for name in en:
                        assert solid.setdefault(name, value) == value, name
    for file in sorted(BASE.glob('data/vanilla/vanilla_bodies/objects/body*.txt')):
        for _, name, value in pairs(file, anatomy):
            # The WAGON body in this version is the only raw provider of these
            # labels. The same English input can still refer to a person's back.
            if value in ('передняя часть повозки','передние части повозок',
                         'задняя часть повозки','задние части повозок'):
                value={'front':'перед','fronts':'передние части тела',
                       'back':'спина','backs':'спины'}[name]
            assert limbs.setdefault(name, value) == value, name
    fish = {1: {}, 2: {}}
    for file in sorted(BASE.glob('data/vanilla/*/objects/creature*.txt')):
        for (_, number), name, value in pairs(file, catch):
            assert fish[number].setdefault(name, value) == value, name
    for domain, entries in [('gear_solid', solid), ('gear_wood', wood), ('gear_limb', limbs),
                            ('gear_fish', fish[1]), ('gear_fish_many', fish[2])]:
        for key, value in sorted(entries.items()):
            assert key.isascii() and key != 'STP' and not re.search('[a-zA-Z]', value), (key, value)
            t.domain(domain, key, value)
        t.meta[domain] = len(entries)

    modifiers(t)
    write_cases(t, {
        'деталь': 'деталь детали детали деталь деталью детали'.split(),
        'детали': 'детали деталей деталям детали деталями деталях'.split(),
        'повязка': 'повязка повязки повязке повязку повязкой повязке'.split(),
        'повязки': 'повязки повязок повязкам повязки повязками повязках'.split(),
        'праща': 'праща пращи праще пращу пращой праще'.split(),
        'пращи': 'пращи пращей пращам пращи пращами пращах'.split(),
        'ожерелье': 'ожерелье ожерелья ожерелью ожерелье ожерельем ожерелье'.split(),
        'ожерелья': 'ожерелья ожерелий ожерельям ожерелья ожерельями ожерельях'.split(),
        'бинт': 'бинт бинта бинту бинт бинтом бинте'.split(),
        'сумка': 'сумка сумки сумке сумку сумкой сумке'.split(),
        'сумки': 'сумки сумок сумкам сумки сумками сумках'.split(),
        'бутылка': 'бутылка бутылки бутылке бутылку бутылкой бутылке'.split(),
        'бутылки': 'бутылки бутылок бутылкам бутылки бутылками бутылках'.split(),
        'наруч': 'наруч наруча наручу наруч наручем наруче'.split(),
        'наручи': 'наручи наручей наручам наручи наручами наручах'.split(),
        'шляпа': 'шляпа шляпы шляпе шляпу шляпой шляпе'.split(),
        'шляпы': 'шляпы шляп шляпам шляпы шляпами шляпах'.split(),
        'шнур': 'шнур шнура шнуру шнур шнуром шнуре'.split(),
        'шнуры': 'шнуры шнуров шнурам шнуры шнурами шнурах'.split(),
        'кольчужные гамаши': ['кольчужные гамаши', 'кольчужных гамаш', 'кольчужным гамашам',
                              'кольчужные гамаши', 'кольчужными гамашами', 'кольчужных гамашах'],
    })

"""Replay Adventure status messages with independently translated predicate fragments."""
import argparse
from itertools import product

from common import BUILD, W, enc, read
from test_adventure_text import initial


FRAGMENTS = [
    ((' feel less pain.',), (' looks less pained.',)),
    ((' recover', ' from nerve damage.'), (' recovers', ' from nerve damage.')),
    ((' cough', ' up blood.'), (' coughs', ' up blood.')),
    ((' vomit', ' blood.'), (' vomits', ' blood.')),
    ((' feel', ' sick!'), (' looks', ' sick!')),
    ((' feel', ' even more sick!'), (' looks', ' even more sick!')),
    ((' have', ' been stunned!'), (' has', ' been stunned!')),
    ((' have', ' been knocked unconscious!'), (' has', ' been knocked unconscious!')),
]
ROUTES = [('translate_report', ()), ('announcement', (False,)), ('announcement', (True,))]


def sources():
    return [dict(row.split('\t', 1) for row in read(BUILD / 'df-ru' / (name + '.txt')).split('\n') if '\t' in row)
            for name in ('dictionary', 'exe_dict')]


def mixed(render, tables):
    examples = {
        'You чувствуете тошнит!': 'Вас тошнит!',
        'You восстанавливаетесь from nerve damage.': 'У вас восстанавливаются повреждённые нервы.',
        'Вы кашляете up blood.': 'Вы кашляете кровью.',
        'Они кашляете кровью.': 'Они кашляют кровью.',
        'The wolves кашляете кровью.': 'Волки кашляют кровью.',
        'Она выглядит тошнит!': 'Она испытывает приступ тошноты!',
        'The elk woman выглядит sick!': 'Женщина-вапити испытывает приступ тошноты!',
        'The moose явно меньше страдает от боли.': 'У лося боль утихает.',
        'The dog 2 восстанавливается после повреждения нервов.': 'У собаки 2 восстанавливаются повреждённые нервы.',
        'Вы рвота кровь.': 'Вас рвёт кровью.',
    }
    plural = ('You', 'Вы', 'They', 'Они', 'The wolves')
    singular = ('The elk woman', 'She', 'Она', 'The dog 2', 'The moose')
    # One indexed word may be translated even if the adjacent one is
    # untouched. Preserve the actual spacing of both source dictionaries.
    for many, one in FRAGMENTS:
        for actor in plural + singular:
            parts = many if actor in plural else one
            canonical = actor + ''.join(parts)
            expected = render('translate_report', canonical)
            assert expected, canonical
            choices = [dict.fromkeys([part] + [table.get(part, part) for table in tables]) for part in parts]
            for picked in product(*choices):
                source = actor + ''.join(picked)
                assert examples.setdefault(source, expected) == expected, (source, expected)
    assert len(examples) == 250, len(examples)
    errors = []
    for source, expected in examples.items():
        for fn, args in ROUTES:
            actual = render(fn, source, *args) or source
            repeat = render(fn, actual, *args) or actual
            if expected != actual or repeat != actual:
                errors.append((source, expected, fn, args, actual, repeat))
    assert not errors, (len(errors), errors[:3])
    print(len(examples), 'canonical and mixed status reports x 3 routes, second pass stable')
    for line in ('Книга «Вы чувствуете тошнит!».', 'Они сказали, что вы чувствуете тошнит!',
                 'Мы кашляете кровью.', 'Надпись на стене выглядит тошнит!', 'Кашляете кровью.'):
        assert not render('translate_report', line), line


def player_status(render, tables):
    # These are complete strings in the executable, including both
    # ungrammatical "You have are ..." variants in the English source.
    states = ('You are winded.', 'You are nauseated.', 'You are stunned.', 'You are thirsty.',
              'You are hungry.', 'You are not that hungry.', 'You are too tired to stand.',
              'You have a fever.', 'You are tangled in a web.', 'You are paralyzed.', 'You are wrestling.',
              'You are unconscious.', 'You are drowsy.',
              'You have are injured.  View your status for more information.',
              'You have are seriously injured.  View your status for more information.')
    for source in states:
        expected = tables[0][source]
        assert expected == tables[1][source] and not any(ch.isascii() and ch.isalpha() for ch in expected)
        for route, args in ROUTES:
            assert render(route, source, *args) == expected, (source, route, args)
            assert (render(route, expected, *args) or expected) == expected, (source, route, args)
    print(len(states), 'complete player status lines agree in the HUD, announcements and journal')


def whole(render, tables):
    for source, expected in [
            ('They look sick suddenly.', 'Похоже, внезапно стало плохо.'),
            ('It makes them look even more sick.', 'Похоже, от этого стало ещё хуже.')]:
        for table in tables:
            assert table[source] == expected, (source, expected, table[source])
        for fn, args in ROUTES:
            assert render(fn, source, *args) == expected, (source, fn, args)
            assert (render(fn, expected, *args) or expected) == expected
    player = "It's too much!  You feel even more sick."
    for fn, args in ROUTES:
        assert render(fn, player, *args) == 'Слишком много! Вас тошнит ещё сильнее.'
    print('Two food reactions in both dictionaries, player and bystander reports kept separate')


def labels(tables):
    for source, expected, lower in [
            ('Hungry', 'Голод', 'голодный'),
            ('Very drowsy', 'Сильная сонливость', 'очень сонный'),
            ('Dehydrated', 'Обезвоживание', 'обезвоженный')]:
        for table in tables:
            assert table[source] == expected, (source, table[source], expected)
            assert table[source.lower()] == lower
            variants = [key for key in table if key.startswith('[C:') and key.endswith(']' + source)]
            assert variants and all(table[key] == key[:-len(source)] + expected for key in variants)
    print('Three standalone status labels agree with coloured forms; lower-case fragments unchanged')


def width(tables, tags):
    # These heroes are healthy. Measure the actual status slot and its
    # right-hand neighbour, without claiming to have triggered the need.
    for tag in tags:
        folder = W / 'screens' / tag
        rows = read(folder / 'citizen.txt').splitlines()[1:]
        y, = [i for i, line in enumerate(rows) if 'В норме' in line and 'Житель' in line]
        start = rows[y].index('В норме')
        stop = rows[y].index('Житель', start)
        edge = read(folder / 'citizenEdge.txt').splitlines()[y].split('\t')[1:]
        assert edge[start - 1] != edge[start] and stop - start == 30
        assert len(set(edge[start:stop - 1])) == 1 and edge[stop - 1] != edge[start]
        for key in ('Hungry', 'Dehydrated', 'Very drowsy'):
            assert len(enc(tables[0][key])) <= stop - start - 1, (tag, key)
        print(tag, 'overview status width', stop - start - 1, 'cells')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables', action='store_true', help='also validate the rebuilt static text and patterns')
    parser.add_argument('--width', nargs=2, metavar=('FULL_HD', 'QHD'))
    args = parser.parse_args()
    _, _, _, render = initial()
    dictionaries = sources()
    if args.tables:
        labels(dictionaries)
        whole(render, dictionaries)
    if args.width:
        width(dictionaries, args.width)
    player_status(render, dictionaries)
    mixed(render, dictionaries)

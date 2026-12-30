"""Verify whole liquid reports against the deferred examples from 1.1.5."""
import csv

from common import W, dec, enc
from test_grammar import lua_init


def examples():
    path = W / 'testplans' / 'world-114-next.tsv'
    with path.open(encoding='utf8', newline='') as stream:
        rows = list(csv.DictReader(stream, delimiter='\t'))
    phrases = [(row['Текст'], row['Результат и проверка'].split(' · ')[0])
               for row in rows if row['Источник'] == 'Проба']
    fragments = [row['Текст'] for row in rows if row['Источник'] == 'Фрагмент']
    assert len(phrases) == len(dict(phrases)) == 48
    assert len(fragments) == 5
    return phrases, fragments


CONTROLS = [
    ('I flounder in the water!', 'Я барахтаюсь в воде!'),
    ('We flounder in the lava!', 'Мы барахтаемся в лаве!'),
    ('She flounders in the magma!', 'Она барахтается в магме!'),
    ('They flounder in the water!', 'Они барахтаются в воде!'),
    ('Everyone flounders in the magma!', 'Все барахтаются в магме!'),
    ('Вы flounder in the lava!', 'Вы барахтаетесь в лаве!'),
    ('Кошки flounder in the water!', 'Кошки барахтаются в воде!'),
    ('The snow goats flounder in the water!', 'Снежные козы барахтаются в воде!'),
    ('The black bears flounder in the magma!', 'Чёрные медведи барахтаются в магме!'),
    ('The moose flounders in the lava!', 'Лось барахтается в лаве!'),
    ('An elk flounders in the water.', 'Вапити барахтается в воде.'),
    ('The pike 4 flounders in the magma! x5', 'Щука 4 барахтается в магме! х5'),
    ('The bear 12 flounders in the lava!', 'Медведь 12 барахтается в лаве!'),
    ('Урист Меднобород flounders in the magma!', 'Урист Меднобород барахтается в магме!'),
    ('Pike Hammer flounders in the lava!', 'Pike Hammer барахтается в лаве!'),
    ('The spinning pike misses you!', 'Вращаясь, пика пролетает мимо вас!'),
    ('The flying iron pike strikes the pike 2 in the head!', 'Железная пика попадает щуке 2 в голову!'),
]


def check():
    _, _, grammar, handlers = lua_init()
    phrases, fragments = examples()
    routes = {
        'translate_report': handlers[b'translate_report'],
        'announcement': lambda raw: handlers[b'announcement'](raw, False),
        'announcement (short)': lambda raw: handlers[b'announcement'](raw, True),
    }
    failures = []
    for label, cases in [('whole liquid reports', phrases), ('controls', CONTROLS)]:
        for route, render in routes.items():
            misses = []
            for source, expected in cases:
                actual = dec(render(enc(source)) or b'')
                if actual != expected:
                    misses.append((route, source, expected, actual))
            failures.extend(misses)
            print(route, label, len(cases) - len(misses), '/', len(cases))
    assert not failures, failures[:5]

    # A missing replacement means the game keeps the original text.
    for source in fragments + [expected for _, expected in phrases]:
        for route, render in routes.items():
            raw = enc(source)
            assert (render(raw) or raw) == raw, (route, source)
    # Unrelated items, quoted words and impossible subjects must not be
    # interpreted as environmental events. Other handlers remain available.
    for source in (
        'The iron pike flounders in the water!', 'The wolf flounders in the ocean!',
        'The wolves flounders in the water!', 'The pike flounder in the magma!',
        'A bears flounder in the lava!', 'They 2 flounder in the water!',
        'The dwarf says: "You flounder in the water!"', 'You flounder in the water near the tree!',
    ):
        assert grammar[b'field_event'](enc(source)) is None, source


if __name__ == '__main__':
    check()

"""Fortress construction menu and access warnings in DF 53.18."""
from common import load_terms


def apply(t):
    for key, label in load_terms('access.tsv').items():
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    # Use the same construction-menu entry as the existing coffin and slab
    # captions. "Military" still means "Армия" elsewhere in the interface.
    # The two long first-column labels have no neighbour on their right.
    # Let DF measure the compact text or it hides the parent menu at 192 cols.
    table = t.tables['short_ui']
    context, = (r[0] for r in table if r[1:] == ['Погребение', 'Гроб'])
    assert [context, 'Плита', 'Надгробная плита'] in table
    for old, label in {
        'Клетки/привязи': 'Клетки и привязи',
        'Армия': 'Для армии',
        'Путь': 'Рельсовый путь',
        'Жернов': 'Жёрнов',
    }.items():
        assert not any(row[:2] == [context, old] for row in table), old
        table.append([context, old, label])
        t.changes.append((t.mark, 'short_ui', context, old, label))

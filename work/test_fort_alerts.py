"""Check the Announcements tab in a title-only fortAlerts[Wide] run.

Use CURRENT[:BASELINE] for each resolution. Screens supply the rendered labels;
the widget dump identifies rows even when another filter or page is active.
"""
import re
import sys
from common import W, read
from screens import verify_overlay


# The eleven Nones have no individual translation key in the native UI.
# Additional pairs share "Masterpiece", "Nothing to throw" or an English tail.
DISTINCT = {
    103: 'Нечего метнуть',
    104: 'Нечем стрелять',
    144: 'Не удалось сесть верхом',
    149: 'Не удалось завершить сочинение',
    155: 'Прибытие переселенца с указанием имени',
    156: 'Прибытие переселенца',
    200: 'Возведена постройка-шедевр',
    232: 'Изготовлен предмет-шедевр',
    238: 'Замедление работы закончилось',
    250: 'Изменились цены',
    253: 'Просьба гильдии принята',
    254: 'Изменилась оплата труда в гильдии',
    255: 'Новое распоряжение о работах',
    264: 'Свадьба без торжества',
    281: 'Не удалось спешиться',
    297: 'Засада с участием защитника',
    298: 'Ночное нападение в пути',
    349: 'Слова божества',
}


def lines(folder, name):
    return read(folder/(name+'.txt')).splitlines()


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    folder = W/'screens'/name
    before = W/'screens'/old if old else None
    for root in [folder, before] if before else [folder]:
        verify_overlay(root)
        status = read(root/'status.txt')
        assert status.rstrip().endswith('test finished') and 'ERROR' not in status, root
        start = lines(root, 'flagsStart')
        assert len(start) == 356 and start == lines(root, 'flagsEnd')
    if before:
        for stem in ('flagsStart', 'plan'):
            assert lines(folder, stem) == lines(before, stem), stem

    seen, changes = {}, set()
    groups = {'all': set(), 'fort': set()}
    pages = [prefix+str(i) for prefix, count in [('all', 27), ('fort', 11)] for i in range(count)]
    pages += ['combat', 'adventure', 'other', 'again', 'recenter', 'full', 'returnTab']
    for page in pages:
        dump = lines(folder, 'widget'+page)
        raw = lines(folder, page)
        assert raw[0].endswith('title/Settings'), page
        screen = raw[1:]
        assert screen[5][19:61].strip() == 'Событие', page
        assert screen[5][75:85].strip() == 'К месту' and screen[13][2:19].strip() == 'К месту'
        if before:
            assert dump == lines(before, 'widget'+page), page  # Native labels and positions
            prior = lines(before, page)[1:]
        if page != 'recenter':
            assert len(dump) == 13, page
        for line in dump:
            index, x, y, original = line.split('\t')
            i, x, y = map(int, (index, x, y))
            assert x == 19 and 7 <= y <= 55 and original
            label = screen[y][x:61].rstrip()
            assert 0 < len(label) <= 40 and label != 'Нет', (page, i, label)
            assert not re.search('[a-zA-Z]', label), (page, i, label)
            buttons = screen[y+1][60:128].split()
            assert len(buttons) == 8 and set(buttons) <= {'Да', 'Нет'}, (page, i, buttons)
            assert seen.setdefault(i, (label, buttons)) == (label, buttons), (page, i)
            for key, group in groups.items():
                if page.startswith(key):
                    group.add(i)
            if before:
                assert prior[y+1][60:128] == screen[y+1][60:128], (page, i)
                if label != prior[y][x:61].rstrip():
                    changes.add(i)
    assert groups['all'] == set(range(350))
    assert groups['fort'] == set(range(150, 292))
    assert len({label for label, _ in seen.values()}) == 350
    for i, expected in DISTINCT.items():
        assert seen[i][0] == expected, (i, seen[i])
    width = int(lines(folder, 'main')[0].split()[0])
    diff = f', {len(changes)} changed ({len(changes & groups["fort"])} fortress)' if before else ''
    print(f'{name}: {width} columns, {len(pages)} views, 350 labels, 2800 switches{diff} OK')
    return seen


if __name__ == '__main__':
    results = [check_trial(a) for a in sys.argv[1:]]
    assert results and all(r == results[0] for r in results[1:])

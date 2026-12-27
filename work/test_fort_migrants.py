"""Verify the two string tables and the rendered 27 fortress migrant reports."""
import re
import sys
from common import BUILD, W, rows, read
from screens import verify_overlay


def selected(table):
    starts = ('Some migrants ', 'A migrant ', 'Migrants were ', 'Migrants refused ', 'The fortress attracted ')
    return {k: v for k, v, *_ in rows(table, BUILD) if k.startswith(starts)}


def check_catalog():
    entries = selected('exe_dict')
    assert entries == selected('dictionary')
    assert len(entries) == len(set(entries.values())) == 27
    for key, label in entries.items():
        assert 0 < len(label) <= 80 and label.endswith('.'), key
        assert not re.search('[a-zA-Z]|мигрант', label, re.I), label
        if key.startswith('A migrant '):
            assert 'переселенец' in label.lower(), key
            assert 'переселенцы' not in label.lower(), key
        elif key.startswith(('Some migrants ', 'Migrants ')):
            assert 'переселенцы' in label.lower(), key
        if 'this season' in key:
            assert 'в этом сезоне' in label.lower(), key
        if 'despite the danger' in key:
            assert 'несмотря на опасность' in label.lower(), key
    assert entries['Migrants were too wary to make the journey this season.'] == (
        'В этом сезоне переселенцы не рискнули отправиться в путь.')
    assert entries['A migrant has arrived.'] == 'Прибыл переселенец.'
    assert entries['Some migrants have arrived.'] == 'Прибыли переселенцы.'
    return entries


def check_trial(arg, catalog):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    folder = W/'screens'/name
    before = W/'screens'/old if old else None
    for root in [folder, before] if before else [folder]:
        verify_overlay(root)
        status = read(root/'status.txt')
        assert status.rstrip().endswith('test finished') and 'ERROR' not in status
    if before:
        assert read(before/'plan.txt') == read(folder/'plan.txt')
        assert read(before/'buildings.txt') == read(folder/'buildings.txt')
    found, changed = {}, set()
    for i in range(3):
        file = f'entries{i}.txt'
        entries = read(folder/file).splitlines()
        assert len(entries) == 9
        if before:
            prior = [row.split('\t') for row in read(before/file).splitlines()]
        screen = read(folder/f'page{i}.txt').splitlines()
        assert screen[0].endswith('dwarfmode/Announcements')
        # The map elevation is visible beyond the journal's right edge.
        # At 192 columns it shares a row with one report on each page.
        visible = {re.sub(r' {2,}Высота -?\d+$', '', line).strip() for line in screen[1:]}
        for j, entry in enumerate(entries):
            number, original, label = entry.split('\t')
            assert int(number) == i*9+j and catalog[original] == label
            assert label in visible, (name, i, label)
            found[original] = label
            if before:
                prev_id, prev_source, prev_text = prior[j]
                assert (prev_id, prev_source) == (number, original)
                if label != prev_text:
                    changed.add(original)
    assert found == catalog
    print(name, len(found), 'reports OK', f'({len(changed)} changed)' if before else '')


if __name__ == '__main__':
    catalog = check_catalog()
    for arg in sys.argv[1:]:
        check_trial(arg, catalog)

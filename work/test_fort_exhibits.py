"""Follow actual display assignments from the chooser to the building in world 91."""
import re
import sys

from common import W, read
from screens import verify_finished, verify_overlay
from test_fort_production import fields, screen


def records(p, stem):
    return [s.split('\t') for s in read(p/(stem+'.txt')).split('\n') if s]


def selection(p, stem):
    rows = records(p, stem)
    assert rows[0] == ['building', '3']
    assert len([r for r in rows if r[0] == 'category']) == 93
    return tuple([r[2] for r in rows if r[0] == kind] for kind in ('item', 'selected'))


def exhibits(p, stem, upper=0, lower=0):
    rows = records(p, stem)
    assert rows[0] == ['building', '3', str(upper), str(lower)]
    order = {'assigned': [], 'inside': []}
    for group, i, item_id, kind, description in rows[1:]:
        assert int(i) == len(order[group])
        assert kind in ('STATUE', 'TOOL', 'BUCKET') and description
        assert item_id not in order[group]
        order[group].append(item_id)
    return order['assigned'], order['inside']


def state(p):
    verify_finished(p)
    verify_overlay(p)
    info = fields(p, 'firstCard')
    assert info['active_id'] == info['viewing_bldid'] == '3'
    fixtures = {r[0]: r[2] for r in records(p, 'samples')}
    pedestal = 'ITEM_TOOL_PEDESTAL' in fixtures
    furniture = fixtures['ITEM_TOOL_PEDESTAL' if pedestal else 'ITEM_TOOL_DISPLAY_CASE']
    statue = fixtures['STATUE']
    assert selection(p, 'firstSelection') == ([statue], [])
    assert selection(p, 'firstChanged') == ([statue], [statue])
    others = []
    if pedestal:
        buckets, chosen = selection(p, 'firstBucketList')
        assert len(set(buckets)) == 3 and chosen == [statue]
        others = [buckets[1]]
        assert selection(p, 'firstGroup') == (buckets, others+[statue])
    selected = others+[statue]
    assert exhibits(p, 'oldLists') == ([], [furniture])
    assert exhibits(p, 'requested') == (selected, [furniture])
    active, inside = exhibits(p, 'delivered')
    assert active == selected and inside[0] == furniture and sorted(inside[1:]) == sorted(selected)
    assert exhibits(p, 'unassigned') == (others, inside)
    # Once the user clears a request, the physical exhibit can stay in the
    # building until a new hauling task moves it.
    remaining, final = exhibits(p, 'finalLists')
    assert remaining == others and set(others+[furniture]) <= set(final) <= set(inside)
    assert fields(p, 'firstStored')['displayed_items'].endswith('len='+str(len(selected)))
    assert fields(p, 'secondBuilding')['contained_items'].endswith('len='+str(len(inside)))
    assert '\tCANCEL_JOB\t' not in read(p/'reportsLog.txt')
    assert records(p, 'roof') == [[str(i), action, flag, flag, 'true', 'true']
                                   for action, flag in [('inside', 'false'), ('restore', 'true')]
                                   for i in range(1, 5)]
    return pedestal, statue, selected, furniture


def hauling(p, heading):
    observed = set()
    carrier = fields(p, 'carrier')
    assert carrier['building'] == '3'
    assert carrier['worker'] != '-1' and carrier['job'].isdigit()
    matched = False
    for phase in ('initial', 'early', 'moving', 'removed'):
        grid = screen(p, phase+'Jobs')
        for index, jid, kind, bid, uid, native, key in records(p, phase+'Data'):
            if kind != 'PutItemOnDisplay':
                continue
            assert bid == '3' and native == 'Выставить предмет' and key == native.lower()
            line = grid[9+3*int(index)]
            assert line[6:54].strip() == native and line[102:].strip() == heading, (phase, line)
            observed.add(jid)
            if phase == 'early' and jid == carrier['job']:
                assert uid == carrier['worker']
                matched = True
            if uid == '-1' or phase == 'removed':
                continue
            person = next(r[7] for r in records(p, phase+'Residents') if r[0] == uid)
            assert line[57:99].strip().lower().split(',')[0] == person.lower()
            residents = screen(p, phase+'Units')
            assert any(row[11:45].strip().split(',')[0].lower() == person.lower()
                       and row[50:70].strip() == native for row in residents), (person, native)
    assert observed and matched, (p.name, carrier, observed)
    return len(observed)


def showroom(p, prev):
    """Scroll the assigned exhibits and the actual contents independently."""
    for folder in (p, prev) if prev else (p,):
        verify_finished(folder)
        verify_overlay(folder)
        assert '\tCANCEL_JOB\t' not in read(folder/'reportsLog.txt')
    width = int(read(p/'main.txt').split()[0])
    x = width-96
    ready = screen(p, 'firstList')
    original, initial = selection(p, 'firstSelection')
    assert len(set(original)) == 14 and not initial
    assert selection(p, 'firstChanged') == (original, sorted(original, key=int))
    chosen, placed = exhibits(p, 'requested')
    assert chosen == sorted(original, key=int) and len(placed) == 1
    assert placed == [r[2] for r in records(p, 'samples') if r[0] == 'ITEM_TOOL_DISPLAY_CASE']
    live, contents = exhibits(p, 'delivered')
    assert live == chosen and contents[:1] == placed and set(contents[1:]) == set(chosen)
    labels = {iid: ready[13+3*i][width//3+2:width-52].strip() for i, iid in enumerate(original)}
    assert all('статуя' in s and not re.search('[a-zA-Z]', s) for s in labels.values()), labels
    worker = fields(p, 'carrier')
    assert any(r[1:5] == [worker['job'], 'PutItemOnDisplay', '3', worker['worker']]
               for r in records(p, 'earlyData'))

    def correct(value, iid, limit):
        assert value and not re.search('[a-zA-Z]', value), (p, iid, value)
        if iid in placed:
            assert value == 'дубовая витрина'
            return
        ref = labels[iid]
        if len(ref) > limit:
            ref = ref.removeprefix('гранитная ')
        if len(ref) <= limit:
            assert ref == value, (p, iid, value, ref)

    for stem, first, available, state_name in (
            ('pending', 'pending', placed, 'Ожидает доставки'),
            ('delivered', 'secondCase', contents, 'Экспонат выставлен')):
        seen, stored = set(), set()
        positions = [('', 0, 0), ('Middle', 3, 3), ('End', 7, 8)]
        if stem == 'delivered':
            positions += [('First', 1, 1), ('Half', 2, 2), ('Next', 4, 13), ('Later', 5, 20),
                          ('Last', 7, 24 if width == 192 else 27)]
        for suffix, upper, lower in positions+[('Return', 0, 0)]:
            if stem == 'pending':
                lower = 0
            if suffix:
                for action in ('Set', 'Check'):
                    assert exhibits(p, stem+action+suffix, upper, lower) == (chosen, available)
                assert fields(p, stem+'View'+suffix)['active_id'] == '3'
            grid = screen(p, stem+suffix if suffix else first)
            assert grid[33].strip() == 'Выбрать экспонаты'
            for j, iid in enumerate(chosen[upper:upper+7]):
                y = 12+3*j
                correct(grid[y][x+7:x+52].strip(), iid, 45)
                assert grid[y+1][x+7:x+52].strip() == state_name
                seen.add(iid)
            for y in range(41, len(grid)-4):
                text = grid[y][x+6:x+41].strip()
                if not text:
                    continue
                i, partial = divmod(y+lower-43, 3)
                assert not partial and 0 <= i < len(available), (stem, suffix, y, text)
                correct(text, available[i], 35)
                stored.add(available[i])
        assert seen == set(chosen) and stored == set(available)
    if prev:
        assert read(p/'plan.txt') == read(prev/'plan.txt')
        assert selection(prev, 'firstChanged') == selection(p, 'firstChanged')
        assert exhibits(prev, 'requested') == (chosen, placed)
        before, inside = exhibits(prev, 'delivered')
        assert before == chosen and set(inside) == set(contents)
        assert ' of ' in read(prev/'deliveredEnd.txt')
    print(p.name, width, '14 exhibits, delivery and both scroll positions OK')


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    if (p/'deliveredCheckLast.txt').exists():
        return showroom(p, W/'screens'/old if old else None)
    result = state(p)
    pedestal, statue, selected, furniture = result
    heading = 'Дубовый постамент' if pedestal else 'Дубовая витрина'
    width = int(read(p/'main.txt').split()[0])
    x = width-96
    tasks = hauling(p, heading)
    label = screen(p, 'firstList')[13][width//3+2:width-52].strip()
    assert 'статуя' in label and not re.search('[a-zA-Z]', label)
    for view, stem, card in (('firstCase', 'oldLists', 'firstCard'), ('pending', 'requested', 'pendingCard'),
                             ('secondCase', 'delivered', 'secondCard'), ('detached', 'unassigned', 'thirdCard'),
                             ('finalCase', 'finalLists', 'finalCard')):
        rows = screen(p, view)
        assert fields(p, card)['active_id'] == '3'
        assert rows[6].strip() == heading and rows[33].strip() == 'Выбрать экспонаты'
        assigned, inside = exhibits(p, stem)
        assert not any('Назначений' in r or ' of ' in r or 'Выставлено на обозрение' in r for r in rows[10:])
        for j, iid in enumerate(assigned):
            y = 12+3*j
            title = rows[y][x+7:x+52].strip()
            if iid == statue:
                assert 'статуя' in title and not re.search('[a-zA-Z]', title)
                if len(label) <= 45:
                    assert title == label, (view, title, label)
            else:
                assert title == '(ведро из древесины гинкго)'
            status = 'Экспонат выставлен' if iid in inside else 'Ожидает доставки'
            assert rows[y+1][x+7:x+52].strip() == status, (view, iid, rows[y+1])
        assert not rows[12+3*len(assigned)][x+7:x+52].strip()
        for j, iid in enumerate(inside):
            value = rows[43+3*j][x+6:x+41].strip()
            if iid == furniture:
                assert value == heading.lower()
            elif iid == statue:
                assert 'статуя' in value and not re.search('[a-zA-Z]', value), (view, value)
                if len(label) <= 35:
                    assert value == label, (view, value, label)
            else:
                assert value == '(ведро из древесины гинкго)'
    if old:
        prev = W/'screens'/old
        assert state(prev) == result
        for key in ('plan', 'plots', 'roof'):
            assert read(p/(key+'.txt')) == read(prev/(key+'.txt'))
        assert 'Назначений' in read(prev/'pending.txt') and ' of ' in read(prev/'secondCase.txt')
    print(name, width, heading, len(selected), 'assigned,', tasks, 'jobs observed, delivery and release OK')


if __name__ == '__main__':
    assert sys.argv[1:]
    for entry in sys.argv[1:]:
        check_trial(entry)

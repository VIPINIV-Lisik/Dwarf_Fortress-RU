"""Follow the actual mechanism pair, jobs and gate state in the world 91 test copy."""
import re
import sys

from common import W, read
from screens import verify_finished, verify_overlay
from test_fort_furniture import check_workers
from test_fort_production import screen, fields


PARTS = {
    'Gate': (9, 'шлюз для установки', 'Гранитные шлюзы', 'гранитный шлюз', 'шлюз'),
    'Lever': (23, 'механизм для рычага', 'Гранитные механизмы', 'гранитный рычаг', 'рычаг'),
    'Grate': (37, 'решётку для пола', 'Гранитные решётки', 'гранитная решётка в полу', 'решётку'),
}
PARTS['Backup'] = PARTS['Lever']
MECHANISM = 'гранитный механизм'


def records(p, stem):
    return [s.split('\t') for s in read(p/(stem+'.txt')).split('\n') if s]


def apparatus(p, parts=PARTS, subtype='0'):
    verify_finished(p)
    verify_overlay(p)
    assert 'no display match' not in read(p/'status.txt')
    assert 'CANCEL_JOB' not in read(p/'reportsLog.txt')
    assert records(p, 'roof') == [[str(i), action, flag, flag, 'true', 'true']
                                   for action, flag in [('inside', 'false'), ('restore', 'true')]
                                   for i in range(1, 5)]
    stages = {}
    for row in read(p/'buildings.txt').splitlines():
        if ' time ' in row:
            current = stages[row.split()[0]] = {}
        else:
            index, bid, kind, x, y, z, progress, jobs = row.split()
            current[bid] = (kind, (x, y, z), progress, jobs)
    assert set(stages['before']) == {'0'}
    assert stages['done'] == stages['final'] and len(stages['final']) == 5
    plots = {row[0]: tuple(row[-3:]) for row in records(p, 'plots')}
    for n, (part, kind) in enumerate(zip(parts, ('Floodgate', 'Trap', 'GrateFloor', 'Trap')), 1):
        bid = str(n)
        assert stages['step'+part][bid] == (kind, plots[bid], '0/1', '1')
        assert stages['done'][bid] == (kind, plots[bid], '1/1', '0')
        data = fields(p, 'card'+part)
        assert data['active_sheet'] == '2' and data['active_id'] == data['viewing_bldid'] == bid
        assert tuple(data['viewing_'+axis] for axis in 'xyz') == plots[bid]
        b = fields(p, 'building'+part)
        assert b['id'] == bid and b['contained_items'].endswith(' len=1')
        if kind == 'Trap':
            assert b['trap_type'] == subtype and b['state'] == '0' and b['linked_mechanisms'].endswith(' len=0')
    gear = {row[2] for row in records(p, 'samples') if row[0] == 'TRAPPARTS'}
    return stages, gear


def mechanisms(p, gear, bid='2', tag=''):
    on, off = fields(p, 'link'+(tag or 'View')), fields(p, 'target'+tag+'View')
    assert on['linking_lever'] == 'true' and off['linking_lever'] == 'false'
    source, target = (on['linking_lever_mech_'+key+'_id'] for key in ('lever', 'target'))
    assert source != target and {source, target} <= gear
    for v in (on, off):
        assert v['linking_lever_bld_id'] == v['active_id'] == v['viewing_bldid'] == bid
        assert v['linking_lever_mech_lever_id'] == source and v['linking_lever_mech_target_id'] == target
        assert v['need_accessible_mechanism_warning'] == 'false'
    assert fields(p, 'sourcePart'+tag)['id'] == source
    assert fields(p, 'gatePart'+tag)['id'] == fields(p, 'triggerPart'+tag)['id'] == target
    return source, target


def state(p):
    stages, gear = apparatus(p)
    if (p/'warningView.txt').exists():
        assert len(gear) == 3
        return stages, gear, None
    assert len(gear) == 10
    source, target = mechanisms(p, gear)
    for action, closed, value in [('linked', 'true', '0'), ('open', 'false', '1'), ('closed', 'true', '0')]:
        flags = fields(p, action+'Flag')
        assert flags['closed'] == closed and flags['opening'] == flags['closing'] == 'false'
        for part, bid in [('Gate', '1'), ('Lever', '2')]:
            card = fields(p, action+part+'View')
            assert card['active_id'] == card['viewing_bldid'] == bid and card['show_linked_buildings'] == 'false'
            b = fields(p, action+part+'B')
            assert b['id'] == bid and b['jobs'].endswith(' len=0') and b['contained_items'].endswith(' len=2')
            if part == 'Lever':
                assert b['state'] == value and b['linked_mechanisms'].endswith(' len=1')
    for card, bid in [('reverseView', '1'), ('switchView', '2')]:
        data = fields(p, card)
        assert data['active_id'] == data['viewing_bldid'] == bid and data['show_linked_buildings'] == 'true'
    return stages, gear, (source, target)


def tabs(rows, width):
    for y in (42, 43):
        assert rows[y][width-95:width-65].strip() == 'Связанные постройки'
        assert rows[y][width-65:].strip() == 'Компоненты'


def controls(rows, width, y=12, plate=False):
    label = 'Соединить' if plate else 'Соединить   Дёрнуть'
    assert rows[y][width-62:].rstrip() == label, rows[y]
    tabs(rows, width)


def building(p, width, count, parts=PARTS, plates=False):
    for tag, (kind, noun, group, title, action) in parts.items():
        pick = screen(p, 'pick'+tag)
        req = fields(p, 'data'+tag)
        assert req['building_type'] == str(kind) and req['stage'] == '2'
        assert pick[7].strip() == 'Выберите '+noun+'.', (tag, pick[7])
        assert pick[8].strip() == 'Нужно: 1' and pick[7].index('Выберите') == pick[8].index('Нужно')
        view = screen(p, 'view'+tag)
        assert view[6][width-90:].strip() == title.capitalize()
        if kind == 23:
            assert req['building_subtype'] == ('1' if plates else '0')
            group += ' ['+str(count-int(tag in ('Backup', 'Track')))+']'
            controls(view, width, plate=plates)
            assert view[46][width-90:].strip() == MECHANISM
        assert re.fullmatch(re.escape(group)+r' +Расст\.: \d+', pick[14].strip()), pick[14]
    workers = {}
    for view, data in [('jobs', 'earlyJobs'), ('active', 'activeJobs')]:
        current = screen(p, view)
        seen = set()
        for index, _, kind, bid, worker, *_ in records(p, data):
            if kind != 'ConstructBuilding':
                continue
            tag = list(parts)[int(bid)-1]
            seen.add(tag)
            y = 9+3*int(index)
            assert current[y][6:54].strip() == 'Установить '+parts[tag][4], current[y]
            assert current[y][102:141].strip() == parts[tag][3], current[y]
            assert bool(current[y][57:87].strip()) == (worker != '-1')
            if worker != '-1':
                assert view == 'active' and worker not in workers
                workers[worker] = current[y][57:99].strip(), current[y][6:54].strip()
        assert seen == set(parts)
    check_workers(p, workers)


def connection(view, name):
    assert view[6][6:].rstrip() == 'Выберите постройку. Источник сигнала — '+name+'.'
    assert view[11][12:].rstrip() == view[14][12:].rstrip() == MECHANISM
    assert view[12][12:].rstrip() == 'Место установки — '+name
    assert view[15][12:].rstrip() == 'Место установки — выбранная постройка'


def linked(p, width):
    connection(screen(p, 'connect'), 'гранитный рычаг')
    for tag in ('linked', 'open', 'closed'):
        lever = screen(p, tag+'Lever')
        gate = screen(p, tag+'Gate')
        assert gate[6][width-90:].strip() == 'Гранитный шлюз'
        assert lever[6][width-90:].strip() == 'Гранитный рычаг'
        controls(lever, width)
        tabs(gate, width)
        assert gate[46][width-90:].strip() == 'гранитный шлюз'
        assert gate[49][width-90:].strip() == MECHANISM, (tag, gate[49])
        assert lever[46][width-90:].strip() == lever[49][width-90:].strip() == MECHANISM
    controls(screen(p, 'switched'), width)
    tabs(screen(p, 'reverse'), width)
    # Both offsets occur in the native linked-building list.
    for tab, name in [('reverse', 'гранитный рычаг'), ('switched', 'гранитный шлюз')]:
        row = screen(p, tab)[46]
        assert row[width-96:].strip() == name and row.index(name) in (width-92, width-90), row
    jobs = set()
    for tag, view in [('connect', 'target'), ('open', 'openOrder'), ('closed', 'closedOrder')]:
        kind = 'LinkBuildingToTrigger' if tag == 'connect' else 'PullLever'
        name = 'Подключить постройку' if tag == 'connect' else 'Дёрнуть рычаг'
        rows = screen(p, view)
        assert rows[12][width-96:].strip() == name
        controls(rows, width, 15)
        task, = [r for r in records(p, tag+'Data') if r[2] == kind]
        assert task[3] == '2' and task[5] == name
        jobs.add(task[1])
        row = screen(p, tag+'Jobs')[9+3*int(task[0])]
        assert row[6:54].strip() == name and row[102:141].strip() == 'гранитный рычаг'
    assert len(jobs) == 3


def insufficient(p, width):
    status = fields(p, 'warningView')
    assert status['active_id'] == status['viewing_bldid'] == '2'
    assert status['open'] == status['need_accessible_mechanism_warning'] == 'true'
    assert status['linking_lever'] == 'false' and status['linking_lever_bld_id'] == '-1'
    assert status['linking_lever_mech_lever_id'] == status['linking_lever_mech_target_id'] == '-1'
    b = fields(p, 'warnB')
    assert b['jobs'].endswith(' len=0') and b['linked_mechanisms'].endswith(' len=0')
    assert b['state'] == '0' and fields(p, 'dismissView')['open'] == 'false'
    for name in ('warning', 'warningB'):
        rows = screen(p, name)
        controls(rows, width)
        assert rows[12][width-96:width-62] == 'Нужны два доступных механизма.    ', rows[12]


def check(entry):
    name, _, old = entry.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    width = int(read(p/'main.txt').split()[0])
    assert width in (160, 192)
    result = state(p)
    _, gear, pair = result
    building(p, width, len(gear))
    if pair:
        linked(p, width)
    else:
        insufficient(p, width)
    if old:
        prev = W/'screens'/old
        assert state(prev) == result
        for key in ('plan', 'plots', 'roof'):
            assert read(p/(key+'.txt')) == read(prev/(key+'.txt')), key
        for key in ('samples', 'earlyJobs', 'activeJobs') + (('connectData', 'openData', 'closedData') if pair else ()):
            n = 4 if key == 'activeJobs' else 5
            assert [r[:n] for r in records(p, key)] == [r[:n] for r in records(prev, key)], key
        assert 'Связать рычаПотянуть' in read(prev/'viewLever.txt')
    print(name, width, len(gear), 'mechanisms,', pair or 'no pair', 'OK')


if __name__ == '__main__':
    assert sys.argv[1:]
    for entry in sys.argv[1:]:
        check(entry)

"""fortPortals[Wide] exercises real construction, access control and removal on world 91."""
import sys

from common import W, read
from screens import verify_finished, verify_overlay
from test_fort_production import fields, screen


def check_picker(p, kind):
    item, group, code = {
        'Door': ('дверь', 'Гранитные двери', '8'),
        'Hatch': ('люк', 'Гранитные люки', '35'),
    }[kind]
    stem = 'pick'+kind
    header = read(p/(stem+'.txt')).splitlines()[0]
    assert header.endswith('dwarfmode/Building/PickMaterials'), header
    data = fields(p, 'pickData'+kind)
    assert (data['building_type'], data['stage']) == (code, '2')
    rows = screen(p, stem)
    expected = f'Выберите {item} для установки.'
    assert rows[7].strip() == expected, (stem, rows[7].strip(), expected)
    assert rows[8].strip() == 'Нужно: 1' and rows[14].lstrip().startswith(group+'  ')
    assert 'Расст.:' in rows[14] and rows[7].index(expected) == rows[8].index('Нужно')


FITTINGS = {'Door': ('дверь', 'Гранитная дверь'), 'Hatch': ('люк', 'Гранитный люк')}


def construction(p):
    state = {}
    for line in read(p/'buildings.txt').splitlines():
        if ' time ' in line:
            group = state[line.split()[0]] = {}
        else:
            _, bid, kind, x, y, z, progress, jobs = line.split()
            group[kind] = bid, (x, y, z), progress, int(jobs)
    assert 'Construction' in state['queued'] and set(state['wall']) == {'Wagon'}
    assert fields(p, 'noWallData')['error0'] == 'Рядом должна быть стена'
    assert fields(p, 'noWallData')['stage'] == '1'
    assert set(fields(p, 'samples')) == {'DOOR', 'HATCH_COVER'}
    assert set(state['stepDoor']) == {'Wagon', 'Door'}
    assert set(state['stepHatch']) == {'Wagon', *FITTINGS}
    ids = {}
    for kind in FITTINGS:
        bid, pos, progress, count = state['done'][kind]
        assert (progress, count) == ('1/1', 0)
        assert state['stepHatch'][kind] == (bid, pos, '0/1', 1)
        assert state['remove'+kind][kind] == (bid, pos, '1/1', 1)
        assert state['canceled'+kind][kind] == (bid, pos, '1/1', 0)
        info = fields(p, 'info'+kind)
        assert info['active_id'] == info['viewing_bldid'] == bid
        assert tuple(info['viewing_'+s] for s in 'xyz') == pos
        ids[bid] = kind
    assert len(ids) == 2 and state['done'] == state['canceledHatch']
    assert state['removeHatch']['Door'][-1] == state['canceledDoor']['Hatch'][-1] == 1
    return state, ids


def job_labels(p, ids, localized=True):
    natives = {}
    workers = {}
    for stem, table, dismantle in [('jobs', 'earlyJobs', False), ('active', 'activeJobs', False),
                                   ('actions', 'toRemove', True), ('finalJobs', 'lastJobs', True)]:
        data = screen(p, stem)
        matches = {}
        for record in read(p/(table+'.txt')).splitlines():
            index, jid, action, bid, uid, native, key = record.split('\t')
            row = data[9+3*int(index)]
            if action == 'Fish':
                assert row[6:54].strip() == 'Рыбачить'
            if bid not in ids:
                continue
            kind = ids[bid]
            noun, title = FITTINGS[kind]
            assert kind not in matches and row[102:].strip() == title.lower()
            if dismantle:
                task = fields(p, 'removal'+kind)
                expected = 'Снять '+noun
                assert (action, native, task['job_type']) == ('DestroyBuilding', 'Снести здание', '88')
            else:
                task = fields(p, kind.lower()+'Task')
                expected = 'Установить '+noun
                assert (action, native, task['job_type']) == ('ConstructBuilding', 'Построить здание', '66')
            assert task['id'] == jid and key == native.lower()
            if not localized:
                expected = native
            assert row[6:54].strip() == expected, (stem, jid, expected, row)
            if stem == 'active':
                assert int(uid) >= 0 and uid not in workers
                workers[uid] = row[57:99].strip(), expected
            else:
                assert uid == '-1'
            matches[kind] = jid, action, bid, native, key
        assert set(matches) == (set() if stem == 'finalJobs' else set(FITTINGS))
        natives[stem] = matches
    assert natives['jobs'] == natives['active']
    assert len(workers) == 2

    # Either citizen can receive either assignment. Match the names to the
    # native job holders first, then check the roster and selected unit.
    residents = screen(p, 'working')
    names = {row[0]: row[7] for row in (s.split('\t') for s in read(p/'activeNames.txt').splitlines())}
    for uid, (who, label) in workers.items():
        assert who.split(',')[0].lower() == names[uid].lower()
        match, = (line for line in residents if line[11:45].strip() == who)
        assert match[50:70].strip() == label, (uid, who, label, match)
    uid = fields(p, 'walkView')['active_id']
    sheet = screen(p, 'walkJob')
    assert (sheet[6].strip(), sheet[9].strip()) == workers[uid]
    return natives


def access(p, kind):
    title = FITTINGS[kind][1]
    normal = fields(p, 'flags'+kind)
    locked = fields(p, 'resultLock'+kind)
    assert normal['forbidden'] == 'false' and normal['closed'] == 'true'
    assert locked == dict(normal, forbidden='true') and fields(p, 'resultFree'+kind) == normal
    for step in ('view', 'tapLock', 'tapFree', 'canceled', 'remove', 'pending'):
        stem = step+kind
        assert read(p/(stem+'.txt')).splitlines()[0].endswith('ViewSheets/BUILDING/'+kind+'/Items')
        row = screen(p, stem)
        assert row[6].strip() == title
        if step in ('remove', 'pending'):
            assert row[11].strip() == ('Дверь будет снята' if kind == 'Door' else 'Люк будет снят')
            assert row[13].strip() == 'Работа ещё не начата'
            assert 'Отменить снятие' in row[16] and 'снос' not in row[16].lower()
        else:
            assert row[11].strip() == ('Проход запрещён' if step == 'tapLock' else 'Проход разрешён')
            assert row[43].strip() == title.lower()


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    verify_finished(p)
    verify_overlay(p)
    state, ids = construction(p)
    jobs = job_labels(p, ids)
    for kind in FITTINGS:
        check_picker(p, kind)
        access(p, kind)
    if old:
        prev = W/'screens'/old
        verify_finished(prev)
        verify_overlay(prev)
        assert construction(prev) == (state, ids)
        assert job_labels(prev, ids, localized=False) == jobs
        # The simulation reassigns workers and can vary transport distance.
        for key in ('plan', 'plots', 'samples', 'noWallData', 'wallPick'):
            assert read(p/(key+'.txt')) == read(prev/(key+'.txt')), key
        for kind in FITTINGS:
            for prefix in ('data', 'pickData', 'flags', 'resultLock', 'resultFree'):
                key = prefix+kind
                assert fields(p, key) == fields(prev, key), key
            assert screen(prev, 'view'+kind)[11].strip() == 'Проходима'
    print(name, read(p/'main.txt').split()[0], 'columns, door and hatch, workers, access, removal and cancellation OK')


if __name__ == '__main__':
    assert len(sys.argv) > 1, 'Expected one or more fortPortals trial names, optionally paired as new:old'
    for argument in sys.argv[1:]:
        check_trial(argument)

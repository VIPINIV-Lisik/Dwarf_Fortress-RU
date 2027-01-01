"""Verify the settings and both ends of a pressure plate link in world 91."""

import sys

from common import W, read
from test_fort_levers import (
    MECHANISM, PARTS, apparatus, building, connection, controls, mechanisms, records, tabs,
)
from test_fort_production import fields, screen

PLATE = (23, 'механизм для нажимной плиты', 'Гранитные механизмы', 'Нажимная плита', 'нажимную плиту')
PARTS_WITH_PLATES = {'Gate': PARTS['Gate'], 'Water': PLATE, 'Grate': PARTS['Grate'], 'Track': PLATE}
CASES = [('Water', '2', '1', 'Gate', 'plateSettings'), ('Track', '4', '3', 'Grate', 'altSettings')]


def state(p):
    stages, gear = apparatus(p, PARTS_WITH_PLATES, '1')
    assert len(gear) == 10
    pairs = []
    for tag, source, target, _, settings in CASES:
        values = fields(p, settings)
        assert values['building_subtype'] == values['stage'] == '1'
        selected = fields(p, 'data'+tag)
        before, after = fields(p, 'settings'+tag), fields(p, 'saved'+tag)
        flags, saved = fields(p, 'flags'+tag), fields(p, 'savedFlags'+tag)
        assert before == after and flags == saved
        for key in ('units', 'water', 'track', 'citizens', 'resets', 'magma'):
            expected = ('water', 'resets') if tag == 'Water' else ('track',)
            assert values[key] == selected[key] == flags[key] == str(key in expected).lower()
        for kind in ('unit', 'water', 'magma', 'track'):
            for side in ('min', 'max'):
                key = kind+'_'+side
                assert values[key] == selected[key] == before[key]
        queued = fields(p, 'queued'+tag)
        assert queued['id'] == source and queued['jobs'].endswith(' len=1')
        pairs.append(mechanisms(p, gear, source, tag))
        for stem, bid in [('plate', source), ('linked', target)]:
            obj = fields(p, stem+tag+'B')
            assert obj['id'] == bid and obj['contained_items'].endswith(' len=2') and obj['jobs'].endswith(' len=0')
            if bid == source:
                assert obj['trap_type'] == '1' and obj['linked_mechanisms'].endswith(' len=1')
        for stem, bid, showing in [('plate', source, 'false'), ('linked', target, 'false'),
                                   ('reverse', target, 'true'), ('switch', source, 'true')]:
            view = fields(p, stem+tag+'View')
            assert view['active_id'] == view['viewing_bldid'] == bid and view['show_linked_buildings'] == showing
    assert len(set(pairs[0]+pairs[1])) == 4
    return stages, gear, pairs


def check(entry):
    name, _, old = entry.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    width = int(read(p/'main.txt').split()[0])
    assert width in (160, 192)
    result = state(p)
    building(p, width, len(result[1]), PARTS_WITH_PLATES, True)
    assert 'Вода' in screen(p, 'panelWater')[8] and 'Глубина' in screen(p, 'panelWater')[9]
    assert 'Вагонетка' in screen(p, 'panelTrack')[14]
    assert ' '.join(screen(p, 'panelTrack')[15].split()) == 'Масса 1Г — любая'
    job_ids = set()
    for tag, source, _, target, _ in CASES:
        connection(screen(p, 'connect'+tag), 'нажимная плита')
        order = screen(p, 'target'+tag)
        controls(order, width, 15, True)
        assert order[12][width-96:].strip() == 'Подключить постройку'
        task, = [r for r in records(p, 'dataJobs'+tag) if r[2] == 'LinkBuildingToTrigger']
        assert task[3] == source and task[5] == 'Подключить постройку'
        job_ids.add(task[1])
        row = screen(p, 'jobs'+tag)[9+3*int(task[0])]
        assert row[6:54].strip() == task[5] and row[102:141].strip() == 'Нажимная плита'
        plate, linked = screen(p, 'plate'+tag), screen(p, 'linked'+tag)
        controls(plate, width, plate=True)
        tabs(linked, width)
        label = PARTS[target][3]
        assert linked[6][width-90:].strip() == label.capitalize()
        assert linked[46][width-90:].strip() == label.removesuffix(' в полу')
        assert linked[49][width-90:].strip() == MECHANISM
        assert plate[46][width-90:].strip() == plate[49][width-90:].strip() == MECHANISM
        reverse, forward = screen(p, 'reverse'+tag), screen(p, 'switch'+tag)
        tabs(reverse, width)
        controls(forward, width, plate=True)
        assert reverse[46][width-96:].strip() == 'Нажимная плита'
        assert forward[46][width-96:].strip() == label
    assert len(job_ids) == 2
    if old:
        prev = W/'screens'/old
        assert state(prev) == result
        for key in ('plan', 'plots', 'roof', 'plateSettings', 'altSettings', 'dataJobsWater', 'dataJobsTrack'):
            assert read(p/(key+'.txt')) == read(prev/(key+'.txt')), key
        for key in ('samples', 'earlyJobs', 'activeJobs'):
            n = 4 if key == 'activeJobs' else 5
            assert [r[:n] for r in records(p, key)] == [r[:n] for r in records(prev, key)], key
        assert 'Связать нажимную плиту' in read(prev/'viewWater.txt')
    print(name, width, 'water and cart flags, limits and links', result[2], 'OK')


if __name__ == '__main__':
    assert sys.argv[1:]
    for entry in sys.argv[1:]:
        check(entry)

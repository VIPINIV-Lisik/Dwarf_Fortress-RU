"""Checks for fortProduction[Wide] and fortProducts[Wide] in test world 91."""
import sys
from common import BUILD, W, read, enc, dec
from screens import verify_overlay
from test_grammar import lua_init


def reports():
    """Match both the stored and the rendered forms, including the second colon."""
    _, _, grammar, handlers = lua_init()
    names = {}
    for pair in read(BUILD/'df-ru/adaptation/orders.tsv').splitlines():
        if not pair.startswith('Изготовить: '):
            continue
        raw, value = pair.split('\t')
        names[raw] = value
        item = grammar[b'item_name'](enc(raw.split(': ', 1)[1]))
        if isinstance(item, tuple):
            item = item[0]
        if item:
            alias = 'Изготовить: '+dec(item)
            assert names.setdefault(alias, value) == value, alias
    assert len(names) >= 1968
    for name, value in names.items():
        for tail, need in [('', 'Нужны брёвна.'), (' in linked stockpile', 'На связанном складе нужны брёвна.')]:
            text = f'Урист, Мастер По Дереву cancels {name}: Потребности брёвна{tail}.'
            expected = f'Мастер по дереву Урист отменяет задание «{value}». {need}'
            result = handlers[b'translate_report'](enc(text))
            assert result and dec(result) == expected, (text, result and dec(result), expected)
    print(len(names), 'catalogue and screen variants, two cancellation reasons OK')


def fields(folder, stem):
    return dict(line.split('\t', 1) for line in read(folder/(stem+'.txt')).splitlines() if line)


def screen(folder, name):
    return read(folder/(name+'.txt')).splitlines()[1:]


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    folder = W/'screens'/name
    before = W/'screens'/old if old else None
    for root in [folder, before] if before else [folder]:
        verify_overlay(root)
        status = read(root/'status.txt')
        assert status.rstrip().endswith('test finished') and 'ERROR' not in status, root
    if before:
        # Keep job IDs, raw reports, work assignments and both sides of
        # the link identical. The system clock and pointer addresses vary.
        for stem in ('plan', 'plots', 'workerIDs', 'shopWorkers', 'action', 'chosen',
                     'shopLinks', 'pileLinks', 'reportsLog', 'sample', 'buildings'):
            assert read(before/(stem+'.txt')) == read(folder/(stem+'.txt')), stem
        # A newly queued MakeBarrel does not initialise maxdur or item_type.
        # Both vary between launches even before the dwarf picks up the job.
        def queued_job(root):
            return {k: v for k, v in fields(root, 'task').items() if k not in ('maxdur', 'item_type')}
        assert queued_job(before) == queued_job(folder)

    # Select a real workshop through the build menu. Use the same granite
    # and worker even when the material picker opens on the other side.
    width = int(read(folder/'main.txt').split()[0])
    buildings = read(folder/'buildings.txt')
    assert 'Carpenters 96 119 180 0/3 1' in buildings
    assert 'Carpenters 96 119 180 3/3 0' in buildings
    assert 'Stockpile 92 122 180 1/1 0' in buildings
    assert 'Гранит [8]' in screen(folder, 'materials')[14]
    assert 'Плотницкая мастерская' in screen(folder, 'workshop')[6]
    assert 'Плотник — ур. 5' in screen(folder, 'pickMaster')[11]
    who = 'Ниш Асдугузол, мастер по дереву'
    assert screen(folder, 'assigned')[12].strip() == who
    assert screen(folder, 'assigned')[19].strip() == who+','
    assert screen(folder, 'worker')[6].strip() == who
    assert who in screen(folder, 'placesWorks')[12]
    assert fields(folder, 'workerIDs') == fields(folder, 'shopWorkers') == {'0': '830'}
    assert fields(folder, 'resident')['active_id'] == '830'
    assert fields(folder, 'task')['job_type'] == '125'
    assert fields(folder, 'chosen')['bld_id'] == '1'
    assert fields(folder, 'chosen')['adding_new_link'] == 'false'

    direction = int(fields(folder, 'action')['adding_new_link_type'])
    assert direction in (0, 1)
    source = direction == 0
    links = fields(folder, 'shopLinks')
    reverse = fields(folder, 'pileLinks')
    for key, n in [('take_from_pile', int(source)), ('give_to_pile', int(not source))]:
        assert links[key].endswith('len='+str(n)), key
    for key, n in [('give_to_workshop', int(source)), ('take_from_workshop', int(not source))]:
        assert reverse[key].endswith('len='+str(n)), key

    label = 'Склад камня № 1'
    for stem, y in [('pileStone', 6), ('pileList', 11), ('linked', 12), ('inProgress', 12)]:
        assert label in screen(folder, stem)[y], (stem, screen(folder, stem)[y])
    instructions = screen(folder, 'creating')
    expected = ('Выберите склад, откуда', 'брать материалы.') if source else (
        'Выберите склад для', 'готовых изделий.')
    assert instructions[5].strip() == expected[0]
    assert instructions[6].strip().startswith(expected[1]) and 'Отмена' in instructions[6]
    assert 'Перенести предмет на склад' in screen(folder, 'inProgress')[12]
    assert 'Рисен Иденробер, шахтёр' in screen(folder, 'inProgress')[12]

    job = 'Изготовить деревянную бочку'
    assert job in screen(folder, 'carpJobs')[30]
    assert job in screen(folder, 'queueBarrel')[12]
    if source:
        assert fields(folder, 'sample')['job_sort_name'] == 'изготовить: деревянный бочка'
        assert job in screen(folder, 'listJobs')[12]
    else:
        order = screen(folder, 'queueDoor')
        bucket, door = 'Изготовить деревянное ведро', 'Изготовить деревянную дверь'
        for i, caption in enumerate((job, bucket, door)):
            assert caption in order[12+3*i], (i, caption)
        # DF sorts the three jobs differently here than in the workshop.
        for i, (stem, noun, caption) in enumerate((
                ('sample', 'дверь', door), ('rowTwo', 'бочка', job), ('rowThree', 'ведро', bucket))):
            assert fields(folder, stem)['job_sort_name'] == 'изготовить: деревянный '+noun
            assert caption in screen(folder, 'listJobs')[12+3*i]
            if before:
                assert fields(before, stem) == fields(folder, stem)
        summary = screen(folder, 'placesWorks')[12].strip()
        assert summary.startswith(who+'  ') and summary.endswith('Ещё 2 задания'), summary
        assert 'Потребности' not in summary
    assert job in screen(folder, 'placesWorks')[11]
    raw = read(folder/'reportsLog.txt').splitlines()
    missing = 'Потребности брёвна'+(' in linked stockpile' if source else '')+'.'
    assert any('\tCANCEL_JOB\t' in line and line.endswith(missing) for line in raw)
    cause = 'На связанном складе нужны брёвна.' if source else 'Нужны брёвна.'
    expected = f'Мастер по дереву Ниш Асдугузол отменяет задание «{job}». {cause}'
    assert expected in [r.strip() for r in screen(folder, 'news')], name
    assert any(s.strip().startswith('Дата:') for s in screen(folder, 'news'))
    if not source:
        assert expected in ' '.join(' '.join(screen(folder, 'alert')).split())
        assert 'open true' in read(folder/'alertContents.txt')
    print(name, width, 'columns, workshop, master, stockpile, job and cancellation OK')
    return direction, width


if __name__ == '__main__':
    reports()
    for arg in sys.argv[1:]:
        check_trial(arg)

"""Furniture in world 91. Pair the same plan before and after the localization changes."""
import re
import sys

from common import W, read
from screens import verify_finished, verify_overlay
from test_fort_production import fields, screen


# Building ID, object of the job verb, group name, installed heading, actual item (if different).
FITTINGS = {
    'Bed': (1, 'кровать', 'Дубовые кровати', 'Кровать', 'дубовая кровать'),
    'Table': (2, 'стол', 'Гранитные столы', 'Гранитный стол'),
    'Cabinet': (14, 'шкаф', 'Гранитные шкафы', 'Гранитный шкаф'),
    'Box': (10, 'кофр', 'Гранитные кофры', 'Гранитный кофр'),
    'Chair': (0, 'трон', 'Гранитные троны', 'Гранитный трон'),
    'Bookcase': (52, 'книжный шкаф', 'Дубовые книжные шкафы', 'Книжный шкаф', 'дубовый книжный шкаф'),
    'DisplayFurniture': (53, 'витрину', 'Дубовые витрины', 'Дубовая витрина'),
    'OfferingPlace': (54, 'алтарь', 'Дубовые алтари', 'Дубовый алтарь'),
    'Weaponrack': (11, 'оружейную стойку', 'Гранитные оружейные стойки', 'Гранитная оружейная стойка'),
    'Armorstand': (12, 'доспешную стойку', 'Гранитные доспешные стойки', 'Гранитная доспешная стойка'),
    'TractionBench': (45, 'вытяжной стол', 'Гранитные вытяжные столы', 'Вытяжной стол', 'гранитный вытяжной стол'),
    'Coffin': (3, 'гроб', 'Гранитные гробы', 'Гранитный гроб'),
    'Slab': (46, 'надгробную плиту', 'Гранитные плиты', 'Гранитная плита'),
    'Statue': (15, 'статую', 'Гранитные статуи', 'Гранитная статуя'),
    'NestBox': (48, 'гнездовой ящик', 'Дубовые гнездовые ящики', 'Гнездовье', 'дубовый гнездовой ящик'),
    'Hive': (49, 'улей', 'Дубовые ульи', 'Улей', 'дубовый улей'),
    'Floodgate': (9, 'шлюз', 'Гранитные шлюзы', 'Гранитный шлюз'),
    'GrateWall': (36, 'решётку', 'Гранитные решётки', 'Гранитная решётка в стене', 'гранитная решётка'),
    'Cage': (28, 'клетку', 'Железные клетки', 'Железная клетка'),
    'Animaltrap': (24, 'ловушку для зверей', 'Железные ловушки для зверей', 'Железная ловушка для зверей'),
    'GrateFloor': (37, 'решётку', 'Гранитные решётки', 'Гранитная решётка в полу', 'гранитная решётка'),
    'Chain': (27, 'цепь', 'Железные цепи', 'Железная цепь'),
}
ALTERNATIVES = {
    'Chair': (0, 'кресло', 'Дубовые кресла', 'Дубовое кресло'),
    'DisplayFurniture': (53, 'постамент', 'Дубовые постаменты', 'Дубовый постамент'),
}
OAK = {
    'Box': (10, 'сундук', 'Дубовые сундуки', 'Дубовый сундук'),
    'Chain': (27, 'верёвку', 'Железные цепи', 'Верёвка из свинохвоста', '(верёвка из свинохвоста)'),
    'Cabinet': (14, 'шкаф', 'Дубовые шкафы', 'Дубовый шкаф'),
    'Table': (2, 'стол', 'Дубовые столы', 'Дубовый стол'),
}
ASK = {
    'Box': 'сундук или кофр', 'DisplayFurniture': 'витрину или постамент',
    'Chair': 'кресло или трон', 'Chain': 'верёвку или цепь',
    'GrateWall': 'решётку для стены', 'GrateFloor': 'решётку для пола',
    'Animaltrap': 'ловушку для зверей',
}
INSTALL = {'OfferingPlace', 'Coffin', 'Slab', 'Statue', 'Floodgate', 'GrateWall', 'GrateFloor'}


def picker(p, tag, details, mixed):
    code, noun, group, *_ = details
    name = 'pick'+tag
    assert read(p/(name+'.txt')).splitlines()[0].endswith('dwarfmode/Building/PickMaterials')
    data = fields(p, 'pickData'+tag)
    assert (data['building_type'], data['stage']) == (str(code), '2')
    rows = screen(p, name)
    expected = 'Выберите '+ASK.get(tag, noun+' для установки')+'.'
    assert rows[7].strip() == expected, (name, rows[7], expected)
    assert rows[8].strip() == 'Нужно: 1' and rows[7].index('Выберите') == rows[8].index('Нужно')
    choices = [group]
    if mixed and tag in ('Bed', 'Table', 'DisplayFurniture'):
        choices.extend(wood+' '+group.split(' ', 1)[1] for wood in ('Берёзовые', 'Ясеневые'))
    if mixed and tag == 'Animaltrap':
        choices[0] += ' [2]'
    if tag == 'Chain':
        choices.insert(0 if mixed else 1, 'Верёвки из свинохвоста [3]')
    for i, label in enumerate(choices):
        row = rows[14+3*i].strip()
        assert row.startswith(label+'  ') and re.search(r'Расст\.: \d+$', row), (name, label, row)
    return data


def building_states(p):
    state = {}
    for line in read(p/'buildings.txt').splitlines():
        if ' time ' in line:
            group = state[line.split()[0]] = {}
        else:
            _, bid, tag, x, y, z, progress, jobs = line.split()
            tag = 'Animaltrap' if tag == 'AnimalTrap' else tag
            group[tag] = bid, (x, y, z), progress, int(jobs)
    assert set(state['before']) == {'Wagon'} and state['done'] == state['restored']
    tags = [key for key in state['done'] if key != 'Wagon']
    assert len(tags) == 4
    ids = {}
    for i, tag in enumerate(tags):
        bid, pos, progress, jobs = state['done'][tag]
        assert (progress, jobs) == ('1/1', 0)
        assert set(state['step'+tag]) == {'Wagon', *tags[:i+1]}
        assert state['step'+tags[-1]][tag] == (bid, pos, '0/1', 1)
        assert state['remove'+tags[-1]][tag] == (bid, pos, '1/1', 1)
        info = fields(p, 'card'+tag)
        assert info['active_id'] == info['viewing_bldid'] == bid
        assert tuple(info['viewing_'+s] for s in 'xyz') == pos
        ids[bid] = tag
    assert len(ids) == 4
    roof = read(p/'roof.txt').splitlines()
    assert roof == [str(i)+'\t'+change+'\ttrue\ttrue'
                    for change in ['inside\tfalse\tfalse', 'restore\ttrue\ttrue'] for i in range(1, 5)]
    return state, ids


def command(tag, noun, remove):
    if remove:
        return ('Снять ' if tag == 'Chain' else 'Убрать ')+noun
    return ('Закрепить ' if tag == 'Chain' else 'Установить ' if tag in INSTALL else 'Поставить ')+noun


def assignments(p, ids, fittings, localized):
    result, workers = {}, {}
    for screen_name, records in [('jobs', 'earlyJobs'), ('active', 'activeJobs'), ('actions', 'toRemove')]:
        rows = screen(p, screen_name)
        tasks = result[screen_name] = {}
        removing = screen_name == 'actions'
        for line in read(p/(records+'.txt')).splitlines():
            index, jid, action, bid, uid, native, key = line.split('\t')
            row = rows[9+3*int(index)]
            if action == 'Fish':
                assert row[6:54].strip() == 'Рыбачить'
            if bid not in ids:
                continue
            tag = ids[bid]
            _, noun, _, title, *_ = fittings[tag]
            assert tag not in tasks and key == native.lower()
            assert (action, native) == (('DestroyBuilding', 'Снести здание') if removing
                                        else ('ConstructBuilding', 'Построить здание'))
            tasks[tag] = jid, action, bid, native, key
            if not localized:
                assert row[6:54].strip() == native, (screen_name, tag, row)
                continue
            label = command(tag, noun, removing)
            assert row[6:54].strip() == label, (screen_name, label, row)
            targets = {title.lower(), title}
            if not removing:
                if tag == 'DisplayFurniture':
                    targets.add('Постамент' if noun == 'постамент' else 'Витрина')
                if tag == 'OfferingPlace':
                    targets.add('Место подношений')
            assert row[102:].strip() in targets, (screen_name, tag, targets, row)
            if uid != '-1':
                assert screen_name == 'active' and uid not in workers
                workers[uid] = row[57:99].strip(), label
                if fittings['Box'] == OAK['Box'] and uid == '830':
                    assert row[57:99].strip() == 'Ниш Асдугузол'
                    assert rows[10+3*int(index)][57:99].strip() == 'Мастер по дереву'
        assert set(tasks) == set(ids.values())
    assert result['active'] == result['jobs']
    if localized:
        check_workers(p, workers)
    return result


def check_workers(p, workers):
    """Match assignments to the live roster even when the game picks different workers."""
    names = {line[0]: line[7].lower() for line in
             (s.split('\t') for s in read(p/'activeNames.txt').splitlines())}
    residents = screen(p, 'working')
    assert workers
    for uid, (who, label) in workers.items():
        assert who.split(',')[0].lower() == names[uid]
        y, = (i for i in range(13, 32, 3) if residents[i][11:45].strip().lower().split(',')[0] == names[uid])
        rendered = ' '.join(filter(None, (row[50:70].strip() for row in residents[y-1:y+2])))
        assert rendered == label, (uid, who, rendered, label)


def sheet(p, tag, details):
    _, noun, _, title, *items = details
    kind = 'AnimalTrap' if tag == 'Animaltrap' else tag
    for step in ('view', 'remove', 'pending', 'again'):
        name = step+tag
        header = read(p/(name+'.txt')).splitlines()[0]
        assert header.endswith('dwarfmode/ViewSheets/BUILDING/'+kind+'/Items'), header
        rows = screen(p, name)
        assert rows[6].strip() == title, (name, title, rows[6])
        if step in ('remove', 'pending'):
            assert rows[11].strip() == 'Нужно '+command(tag, noun, True).lower()
            assert rows[13].strip() == 'Работа ещё не начата' and 'Отменить задачу' in rows[16]
            continue
        if tag == 'Statue':
            assert 'статуя' in rows[43] and not re.search('[a-zA-Z]', rows[43]), rows[43]
        else:
            assert rows[43].strip() == (items[0] if items else title.lower()), (name, rows[43])
        if tag == 'Coffin':
            assert [r.strip() for r in rows[11:14]] == [
                'Для погребения создайте', 'зону «Гробница»', 'на месте этого гроба.']
        elif tag == 'Chain':
            assert [r.strip() for r in rows[35:38]] == [
                'Чтобы держать здесь заключённых,', 'включите это место', 'в зону «Темница».']
        elif tag == 'DisplayFurniture':
            assert rows[33].strip() == 'Выбрать экспонаты'
        elif tag == 'Animaltrap':
            assert rows[11].strip() == 'Приманка не выбрана'
    if tag == 'Hive':
        normal = screen(p, 'viewHive')
        assert [r.strip() for r in normal[11:16]] == [
            'Заселить улей при возможности', '* Нужен дикий рой или', 'рой из другого улья',
            'Собирать продукты улья', '* При сборе рой погибнет']
        assert '* Нужен кувшин' in normal[16] and normal[20].strip() == 'Рой пока нельзя разделить'
        assert screen(p, 'noColony')[11].strip() == 'Не заселять улей'
        assert screen(p, 'noProducts')[14].strip() == 'Не собирать продукты'
        assert normal[11:21] == screen(p, 'hiveAgain')[11:21]


def read_list(p, stem):
    entries = [line.split('\t') for line in read(p/(stem+'.txt')).splitlines()]
    assert entries[0] == ['building', fields(p, 'cardDisplayFurniture')['active_id']]
    categories = [row[1:] for row in entries if row[0] == 'category']
    assert len(categories) == 93
    items = [row[2] for row in entries if row[0] == 'item']
    chosen = [row[2] for row in entries if row[0] == 'selected']
    return categories, items, chosen


def category_labels(p, section, categories):
    labels = {}
    for off in (0, 17, 34, 51, 68, 75):
        filename = section+str(off)
        focus = 'AssignDisplayItem' if section == 'display' else 'Stocks'
        assert read(p/(filename+'.txt')).splitlines()[0].endswith('dwarfmode/'+focus)
        if section == 'display':
            assert read_list(p, 'list'+str(off))[0] == categories
        rows = screen(p, filename)
        for i in range(18):
            label = rows[7+i*3][8:34].strip()
            index, code, kind, *_ = categories[i+off]
            assert int(index) == off+i and label, (filename, kind)
            assert labels.setdefault(kind, label) == label, (filename, kind, label)
    assert len(labels) == len(set(labels.values())) == 93
    return labels


def display_items(p):
    for stem, code in [('exWindow', 31), ('exPants', 60), ('exArmor', 25), ('exBuckets', 18), ('exStatue', 22)]:
        meta = fields(p, stem)
        assert meta['open'] == 'true' and meta['current_type'] == str(code)
    assert fields(p, 'exStock')['open'] == 'false'
    categories, buckets, initial = read_list(p, 'exBefore')
    inventory = [line.split('\t') for line in read(p/'contents.txt').splitlines()]
    assert [row[:3] for row in categories] == [row[:3] for row in inventory]
    labels = category_labels(p, 'display', categories)
    assert labels == category_labels(p, 'stores', inventory)
    for key, label in {
        'ROCK': 'Камешки', 'ARMOR': 'Одежда и доспехи',
        'PANTS': ('Штаны и юбки' if p.name in ('fortUIRoom89', 'fortUIRoom90', 'fortUIRoom61',
                                              'fortUIRoom62', 'fortUIRoom51', 'fortUIRoom52')
                  else 'Штаны, юбки и поножи'),
        'LIQUID_MISC': 'Жидкости', 'CHAIR': 'Кресла и троны', 'ARMORSTAND': 'Доспешные стойки',
        'WEAPONRACK': 'Оружейные стойки', 'TRACTION_BENCH': 'Вытяжные столы',
    }.items():
        assert labels[key] == label, (key, labels[key])
    assert len(set(buckets)) == 3 and not initial
    assert read_list(p, 'exChosen') == (categories, buckets, [buckets[0]])
    assert read_list(p, 'exReturn') == (categories, buckets, [])
    _, statue, chosen = read_list(p, 'forStatue')
    assert not chosen and len(statue) == 1
    assert 'STATUE\tINORGANIC:GRANITE\t'+statue[0]+'\t' in read(p/'samples.txt')
    line = screen(p, 'listedStatue')[13]
    assert 'статуя' in line and ' of ' not in line and '~' in line
    assert screen(p, 'backCase')[6].strip() == 'Дубовая витрина'
    print(p.name, '93 display and stock categories, statue, individual selection and reset OK')


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    prev = W/'screens'/old if old else None
    for root in (p, prev) if prev else (p,):
        verify_finished(root)
        verify_overlay(root)
    samples = read(p/'samples.txt').splitlines()
    mixed = (p/'outsideData.txt').exists()
    fittings = FITTINGS.copy()
    if 'ITEM_TOOL_PEDESTAL' in fields(p, 'samples'):
        fittings.update(ALTERNATIVES)
    if fields(p, 'samples').get('BOX', '').startswith('PLANT_MAT:OAK:WOOD\t'):
        fittings.update(OAK)
    if mixed:
        assert fields(p, 'outsideData')['error0'] == 'Можно ставить только в помещении'
        first, last = read(p/'buildings.txt').split('after time ')
        assert first.splitlines()[1:] == last.splitlines()[1:]
    else:
        state, ids = building_states(p)
        tasks = assignments(p, ids, fittings, True)
        if prev:
            assert building_states(prev) == (state, ids)
            assert assignments(prev, ids, fittings, False) == tasks
        for tag in ids.values():
            sheet(p, tag, fittings[tag])
        if 'ITEM_TOOL_DISPLAY_CASE' in fields(p, 'samples') and 'DisplayFurniture' in ids.values():
            display_items(p)
            if prev:
                for step in ('exBefore', 'exChosen', 'exReturn'):
                    before, items, chosen = read_list(prev, step)
                    after, current, selected = read_list(p, step)
                    assert [row[:3] for row in before] == [row[:3] for row in after]
                    assert (items, chosen) == (current, selected)
    for tag in fittings if mixed else ids.values():
        data = picker(p, tag, fittings[tag], mixed)
        if prev:
            assert data == fields(prev, 'pickData'+tag)
            assert screen(prev, 'pick'+tag)[7].strip().startswith('Материалы для постройки: ')
    if prev:
        for stem in ('plan', 'plots'):
            assert read(p/(stem+'.txt')) == read(prev/(stem+'.txt')), stem
        # The subject of a freshly created statue varies across simulation runs.
        assert [row.split('\t')[:5] for row in samples] == [
            row.split('\t')[:5] for row in read(prev/'samples.txt').splitlines()]
    detail = '22 pickers' if mixed else ', '.join(ids.values())+' installed and removal canceled'
    print(name, read(p/'main.txt').split()[0], 'columns,', detail, 'OK')


if __name__ == '__main__':
    assert len(sys.argv) > 1, 'Expected furniture trials, optionally paired as new:old'
    for argument in sys.argv[1:]:
        check_trial(argument)

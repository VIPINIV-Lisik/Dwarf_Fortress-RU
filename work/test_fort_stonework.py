"""Successful fortStonework[Wide] job on a copy of world 91, including the finished item."""
import re
import sys
from collections import Counter

from common import BUILD, W, dec, enc, read
from screens import verify_overlay
from test_fort_production import fields, screen
from test_grammar import lua_init


def grade_cases(handlers):
    cases = (
        ('This is a хорошего качества гранит дверь.', 'Это гранитная дверь хорошей работы.'),
        ('This is a замечательного качества гранит дверь.', 'Это гранитная дверь тонкой работы.'),
        ('This is a превосходного качества гранит дверь. It is covered with water.',
         'Это гранитная дверь превосходного качества. На поверхности капли воды.'),
        ('This is an необыкновенный iron spear.', 'Это железное копьё исключительного качества.'),
        ('This is a шедевральный гранит дверь создан Мафол Утирликот.',
         'Это гранитная дверь мастерской работы. Создатель — Мафол Утирликот.'),
        ('It is a masterful silver spear created by Urist Quicksmith.',
         'Это серебряное копьё мастерской работы. Создатель — Urist Quicksmith.'),
        ('Это необыкновенный камень.', 'Это необыкновенный камень.'),
        ('This is a книга «Необыкновенный меч».', 'Это книга «Необыкновенный меч».'),
        ('This is a шедевральный unmatched mod token.', 'This is a шедевральный unmatched mod token.'),
    )
    for raw, expected in cases:
        out = dec(handlers[b'item_desc'](enc(raw)) or enc(raw))
        assert out == expected, (raw, expected, out)


def native_grades(p, result, before):
    # The test switches the grade on the same paused fixture, then reopens
    # the native stock and item screens. Do not replace the description.
    assert fields(p, 'restored') == result
    assert fields(p, 'doorObject')['raw_description'] == fields(p, 'backData')['raw_description']
    assert screen(p, 'lookAtDoor')[6:18] == screen(p, 'originalCard')[6:18]
    start = int(read(p/'main.txt').split()[0])-96
    phrases = (
        '', ' хорошей работы', ' тонкой работы', ' превосходного качества',
        ' исключительного качества', ' мастерской работы. Создатель — Мафол Утирликот',
    )
    for grade, suffix in enumerate(phrases):
        record = fields(p, f'cardData{grade}')
        assert record['active_id'] == result['id'] and record['description_width'] == '54'
        assert record['scroll_position_description'] == '0'
        title = screen(p, f'rated{grade}')[6].strip()
        assert 'гранитная дверь' in title.lower()
        assert screen(p, f'gradedList{grade}')[13][50:].strip() == title
        # The map elevation is still visible to the right of the card.
        box = screen(p, f'rated{grade}')[10:18]
        shown = ' '.join(' '.join(line[start:start+54] for line in box).split())
        expected = 'Это гранитная дверь'+suffix+'.'
        assert shown == expected, (grade, shown, expected)
        if before:
            assert fields(before, f'cardData{grade}')['raw_description'] == record['raw_description']
            assert screen(before, f'rated{grade}')[6].strip() == title
    print(p.name, 'six item grades, author, unchanged native text and restored quality OK')


def captions():
    _, _, grammar, handlers = lua_init()
    grade_cases(handlers)
    split = handlers[b'resident_lines']
    by_title = {}
    lengths = Counter()
    changed = 0
    for line in read(BUILD/'df-ru/adaptation/orders.tsv').splitlines():
        raw, value = line.split('\t')
        text = grammar[b'shop_order'](enc(raw))
        assert text and dec(text) == value, line
        rows = split(text, 19)
        assert rows and 1 <= len(rows) <= 3, line
        parts = [dec(rows[k]) for k in range(1, len(rows)+1)]
        assert all(0 < len(s) <= 19 and s == s.strip() for s in parts), parts
        caption = ' '.join(parts)
        assert not re.search(r'[a-zA-Z]|\.\.\.|…', caption), caption
        assert by_title.setdefault(caption, value) == value, (caption, value)
        if ' из ' in value:
            assert caption.endswith(' из '+value.rsplit(' из ', 1)[1]), (value, caption)
        lengths[len(rows)] += 1
        changed += caption != value
    assert len(by_title) >= 2599, len(by_title)
    assert 'Изготовить каменную дверь' in by_title
    assert 'Изготовить деревянную дверь' in by_title
    assert 'Оружейная стойка из стерлингового серебра' in by_title
    assert not split(enc('Изготовить: ro...'), 19)
    assert not split(enc('Изготовить каменную дверь'), 16)
    print(len(by_title), 'distinct captions,', changed, 'shortened, lines', dict(lengths))


def state(p, product='Door'):
    job_type, item_type, slot = {'Door': ('67', '6', '20'), 'Statue': ('79', '22', '62')}[product]
    key = product.lower()
    verify_overlay(p)
    status = read(p/'status.txt')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status, p
    assert 'lookAt'+product+' dwarfmode/ViewSheets/ITEM' in status
    buildings = read(p/'buildings.txt')
    assert 'Masons 96 119 180 0/3 1' in buildings
    assert 'Stockpile 92 122 180 1/1' in buildings
    assert 'Masons 96 119 180 3/3 1' in buildings.split('step1 time')[1].split('step2 time')[0]
    assert 'Masons 96 119 180 3/3 0' in buildings.split('step2 time')[1]
    assert fields(p, 'action')['adding_new_link_type'] == '0'
    assert fields(p, 'shopLinks')['take_from_pile'].endswith('len=1')
    assert fields(p, 'pileLinks')['give_to_workshop'].endswith('len=1')
    assert fields(p, 'workerIDs') == fields(p, 'shopWorkers') == {'0': '833'}
    person = fields(p, 'actor')
    assert person['id'] == fields(p, 'resident1')['active_id'] == fields(p, 'resident2')['active_id'] == '833'

    # Compare ids within a run. Concurrent hauling, fishing and item quality
    # rolls can change the next available item and job ids between launches.
    job = fields(p, 'task1')
    assert job['job_type'] == job_type and job['id'] == fields(p, 'task')['id']
    assert job == fields(p, 'currentJob')
    assert fields(p, 'active1') == {'0': '<job>'} and not fields(p, 'active2')
    assert not fields(p, key+'s1') and fields(p, key+'s2') == {'0': '<item_'+key+'st>'}
    assert '\tCANCEL_JOB\t' not in read(p/'reportsLog.txt')
    result = fields(p, 'single'+product)
    assert result['maker'] == person['hist_figure_id'] == '1426'
    assert result['mat_type'] == '0' and result['mat_index'] == '172'
    assert result['skill_rating'] == '2'
    assert result['id'] == fields(p, key+'Object')['active_id']
    assert fields(p, 'selectedStock')['current_type'] == item_type
    token = product.upper()
    assert '\t'.join([slot, item_type, token, '1', '0']) in read(p/'goodsDetails.txt').splitlines()
    items = [s.split('\t') for s in read(p/'goodsDetailsItems.txt').splitlines() if '\t'+token+'\t' in s]
    assert len(items) == 1 and items[0][1:4] == [result['id'], token, '1']
    return result


def workshop_task(p, product):
    noun = {'Door': 'каменную дверь', 'Statue': 'каменную статую'}[product]
    who = 'Мафол Утирликот, каменщик'
    job = 'Изготовить '+noun
    assert 'Гранит [8]' in screen(p, 'materials')[14]
    assert 'Камнерез — ур. 2' in screen(p, 'pickMaster')[14]
    assert screen(p, 'assigned')[12].strip() == who
    assert 'Склад камня № 1' in screen(p, 'linked')[12]
    assert job in screen(p, 'queue'+product)[12]
    catalog = screen(p, 'stoneJobs')
    if product == 'Door':
        assert job in catalog[30]
    else:
        assert any(job in row for row in catalog)
        assert not any('rock ' in row for row in catalog)
    assert any(job in line and who in line and 'Каменотёсная мастерская' in line
               for line in screen(p, 'listJobs1'))
    for stem, y in [('residents1', 19), ('sorted', 22), ('reverse', 22), ('afterSort', 19)]:
        lines = screen(p, stem)
        assert who in lines[y], (stem, lines[y])
        assert lines[y][50:70].strip() == 'Изготовить', (stem, lines[y])
        assert lines[y+1][50:70].strip() == noun, (stem, lines[y+1])
        assert sum(noun in s for s in lines) == 1
        assert 'Изготовить: ro' not in ''.join(lines)
        assert not lines[y][69:70].strip() and not lines[y+1][69:70].strip()
    assert screen(p, 'worker1')[6].strip() == who
    assert screen(p, 'worker1')[9].strip() == job
    assert not any(job in line for line in screen(p, 'listJobs2'))
    for stem in ('worker2', 'residents2'):
        assert noun not in ' '.join(screen(p, stem))
    assert screen(p, 'worker2')[6].strip() == who


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    result = state(p)
    if old:
        prev = W/'screens'/old
        state(prev)
        for k in ('plan', 'plots', 'target', 'workerIDs', 'shopWorkers', 'action', 'chosen',
                  'shopLinks', 'pileLinks', 'doors1', 'doors2', 'active1', 'active2'):
            assert read(p/(k+'.txt')) == read(prev/(k+'.txt')), k

    workshop_task(p, 'Door')
    assert screen(p, 'goods')[16][:50].split() == ['Двери', '1']
    assert screen(p, 'goods')[10][50:].strip() == 'Гранитная дверь'
    assert 'гранитная дверь' in screen(p, 'goods')[13].lower()
    item = screen(p, 'lookAtDoor')
    assert 'гранитная дверь' in item[6].lower()
    assert 'гранитная дверь' in ' '.join(' '.join(item[10:18]).lower().split())
    assert 'Место: Каменотёсная мастерская' in item[20]
    native_grades(p, result, W/'screens'/old if old else None)
    print(name, read(p/'main.txt').split()[0], 'columns, job 67, worker 833, item',
          result['id'], 'quality', result['quality'], 'OK')


if __name__ == '__main__':
    captions()
    for arg in sys.argv[1:]:
        check_trial(arg)

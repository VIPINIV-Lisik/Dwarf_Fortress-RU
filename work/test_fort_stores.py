"""Inspect item cards, containers and their contents in a paused test fortress."""
import re
import sys
from collections import Counter

from common import W, enc, dec, read
from screens import verify_finished, verify_overlay
from test_fort_production import screen
from test_grammar import lua_init


def metadata(p, stem):
    # The game's male and female glyphs are vertical tab and form feed.
    # Python splitlines() would split the native fish description in two.
    return dict(row.split('\t', 1) for row in read(p/(stem+'.txt')).split('\n') if row)


def examples(g, handlers):
    def describe(text):
        return dec(handlers[b'item_desc'](enc(text)) or b'')

    for body, result in [
        ('грибница толстошлемника Bag (лама шерстяной).  Он сделан из лама шерсть ткань',
         'мешок из шерсти ламы. Внутри — грибница толстошлемника'),
        ('семена свинохвоста Bag (альпака шерстяной).  Он сделан из альпака шерсть ткань',
         'мешок из шерсти альпаки. Внутри — семена свинохвоста'),
        ('семена сладкого стручка Bag (жираф кожаный)', 'мешок из кожи жирафа. Внутри — семена сладкого стручка'),
        ('грибница ямчатого кубка Bag (свинохвост)', 'мешок из волокон свинохвоста. Внутри — грибница ямчатого кубка'),
        ('Рыба бочка (кленовый)', 'кленовая бочка. Внутри — рыба'),
        ('Растение бочка (грушевый)', 'грушевая бочка. Внутри — растение'),
    ]:
        raw = 'This is a '+body+'.  '
        assert describe(raw) == 'Это '+result+'.', (body, describe(raw))
    for raw in ('This is a Custom Name Bag (лама шерстяной).', 'These are user objects.',
                'This is a грибница толстошлемника Bag (unknown material).'):
        assert not describe(raw), raw

    for n in (1, 2, 4, 5, 11, 12, 14, 21, 22, 23, 24, 25, 100, 111, 124):
        form = 2 if 11 <= n % 100 <= 14 else 0 if n % 10 == 1 else 1 if n % 10 in (2, 3, 4) else 2
        for noun, endings in (
            ('толстошлемник', ('толстошлемник', 'толстошлемника', 'толстошлемников')),
            ('семена свинохвоста', ('семя свинохвоста', 'семени свинохвоста', 'семян свинохвоста')),
            ('зёрна пещерной пшеницы', ('зерно пещерной пшеницы', 'зерна пещерной пшеницы', 'зёрен пещерной пшеницы')),
            ('скальные орехи', ('скальный орех', 'скальных ореха', 'скальных орехов')),
        ):
            assert describe(f'Это пачка {n} {noun}.') == f'Здесь {n} {endings[form]}.', (n, noun)
        unit = ('порция', 'порции', 'порций')[form]
        for marker, sex in (('\x0b', 'самец'), ('\x0c', 'самка')):
            raw = f'Это пачка {n} прудовая черепаха, {marker}.  '
            assert describe(raw) == f'Прудовая черепаха ({sex}). Здесь {n} {unit}.'

    checked = Counter()
    for key, name in g[b'd'][b'harvest'].items():
        checked[dec(key).split('/')[0]] += 1
        topic = dec(name)
        assert describe('These are '+topic+'.') == 'Это '+topic+'.', topic
        for n in (1, 2, 5, 11, 22):
            value = describe(f'Это пачка {n} {topic}.')
            assert str(n) in value and value.endswith('.') and not value.endswith('..'), (n, topic, value)
            assert 'пачка' not in value and not re.search('[a-zA-Z]', value), (n, topic, value)
    assert checked == {'PLANT': 225, 'PLANT_GROWTH': 408, 'SEEDS': 157}
    print('Harvest labels', dict(checked), 'five counts, cases, fish glyphs and containers OK')


def audit(p):
    verify_finished(p)
    verify_overlay(p)
    assert 'no display match' not in read(p/'status.txt')
    categories = [r.split('\t') for r in read(p/'contents.txt').splitlines()]
    assert len(categories) == 93
    used = {int(r[0]): r[1:3] for r in categories if r[-2:] != ['0', '0']}
    assert len(used) == 37
    for ending in ('', 'Items'):
        assert read(p/('contents'+ending+'.txt')) == read(p/('after'+ending+'.txt'))
    contents = [r.split('\t') for r in read(p/'contentsItems.txt').split('\n') if r]
    assert len(contents) == len({row[1] for row in contents}) == 201
    opened = {}
    for i, (code, kind) in used.items():
        stock = metadata(p, f'stock{i:02}')
        assert stock['current_type'] == code and stock['scroll_position_item'] == '0'
        assert (read(p/f'slot{i:02}.txt').splitlines()[0]).endswith('dwarfmode/Stocks')
        assert (read(p/f'card{i:02}.txt').splitlines()[0]).endswith('dwarfmode/ViewSheets/ITEM')
        item = metadata(p, f'info{i:02}')
        # On the next tick DF can invalidate the layout after the screenshot.
        # Check the displayed text as well as the persistent id and source.
        assert item['active_sheet'] == '1' and item['description_width'] in ('0', '54')
        w = int(read(p/'main.txt').split()[0])
        assert item['raw_description'] and screen(p, f'card{i:02}')[10][w-96:w-42].strip()
        assert item['viewing_itid'].endswith('len=1') and item['scroll_position_description'] == '0'
        first = next(row for row in contents if row[2] == kind)
        assert item['active_id'] == first[1], (i, kind, first[1], item['active_id'])
        opened[i] = (kind, first[1], item['raw_description'])
    return opened, [row[:4] for row in contents]


def contents_of(p, prev):
    for folder in (p, prev) if prev else (p,):
        verify_finished(folder)
        verify_overlay(folder)
        assert 'no display match' not in read(folder/'status.txt')
        for ending in ('', 'Items'):
            assert read(folder/('contents'+ending+'.txt')) == read(folder/('after'+ending+'.txt'))
    width = int(read(p/'main.txt').split()[0])
    contents = [r.split('\t') for r in read(p/'contentsItems.txt').split('\n') if r]
    if prev:
        assert read(p/'plan.txt') == read(prev/'plan.txt')
    return width, contents


def containers(p, prev, handlers):
    """Same contents in several vessels, plus the six seed types inside the bags."""
    width, contents = contents_of(p, prev)
    expected = {
        'Bag00': '(мешок с грибницей толстошлемника)',
        'Bag01': '(мешок с семенами свинохвоста)',
        'Bag02': '(мешок с семенами сладкого стручка)',
        'Bag04': '(мешок с грибницей ямчатого кубка)',
        'Bag05': '(мешок с зёрнами пещерной пшеницы)',
        'Bag06': '(мешок со скальными орехами)',
        'Barrel04': '(грушевая бочка с растением)',
        'Barrel09': '(кленовая бочка с рыбой)',
        'Barrel11': '(бочка из чёрношляпника с мясом)',
    }
    ids, bag_items, seeds = set(), set(), set()
    for kind, count, step in (('Bag', 11, 1), ('Barrel', 15, 1), ('Seeds', 6, 5)):
        stock = [r for r in contents if r[2] == kind.upper()]
        assert len(stock) == count*step
        for j in range(count):
            name = kind+f'{j:02}'
            grid = read(p/('data'+name+'.txt'))
            table = [line.split('\t') for line in grid.splitlines()]
            assert [r[1] for r in table] == [r[1] for r in stock]
            row, iid, y, decorated = table[j*step]
            assert int(row) == j*step and decorated == stock[j*step][5]
            assert screen(p, 'pick'+name)[int(y)][width//3+2:width-49].strip()
            sheet = metadata(p, 'meta'+name)
            assert sheet['active_id'] == iid and iid not in ids and sheet['active_sheet'] == '1'
            ids.add(iid)
            if prev:
                assert grid == read(prev/('data'+name+'.txt'))
                other = metadata(prev, 'meta'+name)
                assert other['active_id'] == iid and other['raw_description'] == sheet['raw_description']
            view = screen(p, 'view'+name)
            title = view[6].strip()
            text = ' '.join(' '.join(r[width-96:width-42] for r in view[10:18]).split())
            assert text and text == dec(handlers[b'item_desc'](enc(sheet['raw_description'])) or b''), (name, text)
            assert title.startswith('(') and title.endswith(')') and len(title) <= 40, (name, title)
            assert not re.search(r'[a-zA-Z]|\.\.\.', title+text), (name, title, text)
            if name in expected:
                assert title == expected[name], (name, title)
            if kind == 'Seeds':
                assert text == 'Это '+title[1:-1]+'.'
                seeds.add(title[1:-1])
            elif kind == 'Barrel' or name in expected:
                assert 'Внутри — ' in text and ('бочка' in text.lower()) == (kind == 'Barrel')
                if kind == 'Bag':
                    bag_items.add(text.split('Внутри — ', 1)[1][:-1])
            else:
                assert 'мешок' in title and 'Внутри' not in text
    assert len(ids) == 32 and len(bag_items) == 6 and bag_items == seeds
    print(p.name, width, 'columns, 11 bags, 15 barrels, six matching seed types OK')


def links(p, prev, handlers):
    """Follow the view button and check both ends against the native container link."""
    width, contents = contents_of(p, prev)
    index = {r[1]: r for r in contents}
    x = width-91
    places = {
        'Мясо': 'В бочке из чёрношляпника', 'Растение': 'В грушевой бочке', 'Рыба': 'В кленовой бочке',
        'грибница толстошлемника': 'В мешке из шерсти ламы', 'семена свинохвоста': 'В мешке из шерсти альпаки',
        'семена сладкого стручка': 'В мешке из кожи жирафа',
        'скальные орехи': 'В мешке из волокон свинохвоста',
        'зёрна пещерной пшеницы': 'В мешке из волокон свинохвоста',
        'грибница ямчатого кубка': 'В мешке из волокон свинохвоста',
    }
    children, boxes = set(), Counter()
    for kind, count, step in (('Meat', 3, 1), ('Plant', 6, 1), ('Fish', 3, 1),
                              ('Seeds', 6, 5), ('Drink', 12, 1)):
        stock = [r for r in contents if r[2] == kind.upper()]
        assert len(stock) == count*step
        for i in range(count):
            name = kind+f'{i:02}'
            grid = read(p/('data'+name+'.txt'))
            table = [line.split('\t') for line in grid.split('\n') if line]
            assert [r[1] for r in table] == [r[1] for r in stock]
            row, iid, y, decorated = table[i*step]
            assert int(row) == i*step and decorated == stock[i*step][5]
            assert screen(p, 'pick'+name)[int(y)][width//3+2:width-49].strip()
            link = metadata(p, 'link'+name)
            parent = link['parent']
            assert iid == link['item'] and iid not in children
            children.add(iid)
            boxes[parent] += 1
            assert index[parent][2] == link['type'] == ('BAG' if kind == 'Seeds' else 'BARREL')
            assert index[parent][4] == link['description']
            view, box = screen(p, 'view'+name), screen(p, 'parent'+name)
            for label, rows, key in (('meta', view, iid), ('box', box, parent)):
                sheet = metadata(p, label+name)
                assert sheet['active_id'] == key and sheet['active_sheet'] == '1'
                text = ' '.join(' '.join(r[x-5:x+49] for r in rows[10:18]).split())
                assert text and text == dec(handlers[b'item_desc'](enc(sheet['raw_description'])) or b''), (name, text)
                assert not re.search(r'[a-zA-Z]|\.\.\.', text+rows[6])
                if prev:
                    old = metadata(prev, label+name)
                    assert old['active_id'] == key and old['raw_description'] == sheet['raw_description']
            place = view[20][x:x+40].strip()
            assert place.startswith('В ') and not re.search(r'[a-zA-Z]|\.\.', place), (name, place)
            assert view[20][x+41:x+49] == 'Смотреть'
            if kind == 'Drink':
                assert 'бочке' in place
            else:
                topic = re.split(r' (?:Bag|бочка) \(', link['description'])[0]
                assert place == places[topic], (name, place)
            # A stack of five is one row. Five individual seed items take five rows.
            entries = 1 if kind == 'Drink' else 5 if kind == 'Seeds' else count
            for j in range(entries):
                assert box[24+3*j][x:x+40].strip() == view[6][x:x+40].strip(), (name, j)
            assert read(p/('back'+name+'.txt')).split('\n')[0].endswith('dwarfmode/Default')
            if prev:
                assert metadata(prev, 'link'+name) == link
                assert grid == read(prev/('data'+name+'.txt'))
                assert screen(prev, 'view'+name)[20][x:x+3] == 'In '
    assert len(children) == 30 and len(boxes) == 21
    assert Counter(boxes.values()) == {1: 18, 3: 2, 6: 1}
    print(p.name, width, 'columns, 30 links to 21 containers and their contents OK')


def check_trial(arg, handlers):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    if (p/'dataBag00.txt').exists():
        return containers(p, W/'screens'/old if old else None, handlers)
    if (p/'linkMeat00.txt').exists():
        return links(p, W/'screens'/old if old else None, handlers)
    opened, inventory = audit(p)
    width = int(read(p/'main.txt').split()[0])
    if old:
        prev = W/'screens'/old
        previous, initial = audit(prev)
        assert read(p/'plan.txt') == read(prev/'plan.txt')
        assert inventory == initial
        for i, (kind, item, raw) in opened.items():
            # The newly generated statue can show a different creature.
            assert previous[i][:2] == (kind, item)
            if kind != 'STATUE':
                assert previous[i][2] == raw, (i, kind)
        assert 'These are' in read(prev/'card56.txt') and 'пачка 5' in read(prev/'card51.txt')
    for i, (kind, _, raw) in opened.items():
        rows = screen(p, f'card{i:02}')
        text = ' '.join(' '.join(r[width-96:width-42] for r in rows[10:18]).split())
        want = dec(handlers[b'item_desc'](enc(raw)) or b'')
        assert text and text == want, (i, kind, text, want, raw)
        assert not re.search(r'[a-zA-Z]|пачка [0-9]|шт\.\.', text), (i, text)
        place = rows[20][width-91:width-51].strip()
        assert not re.search('[a-zA-Z]', place), (i, place)
        if kind in ('MEAT', 'PLANT', 'FISH', 'SEEDS', 'DRINK'):
            assert place.startswith('В ') and '..' not in place and rows[20][width-50:width-42] == 'Смотреть'
        if kind in ('BAG', 'BARREL'):
            title = rows[6].strip()
            assert title.startswith('(') and title.endswith(')') and len(title) <= 40
            assert '...' not in title and 'Внутри — ' in text
        if kind == 'BAG':
            assert title == '(мешок с грибницей толстошлемника)'
            assert text == 'Это мешок из шерсти ламы. Внутри — грибница толстошлемника.'
        if kind == 'SEEDS':
            assert text == 'Это семена свинохвоста.'
        if kind == 'PLANT':
            assert text == 'Здесь 5 толстошлемников.'
        if kind == 'FISH':
            assert text == 'Прудовая черепаха (самец). Здесь 5 порций.'
        if kind in ('CLOTH', 'THREAD'):
            assert text.endswith('Цвет материала — серый.')
    print(name, width, 'columns, 37 occupied categories and item cards, 201 unchanged inventory records OK')


if __name__ == '__main__':
    _, _, grammar, handlers = lua_init()
    examples(grammar, handlers)
    for trial in sys.argv[1:]:
        check_trial(trial, handlers)

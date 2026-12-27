"""Test statue displays, real mason jobs, figure names and agreement in world 91."""
import re
import sys

from common import BUILD, W, dec, enc, read
from screens import verify_finished, verify_overlay
from test_fort_production import screen, fields
from test_grammar import lua_init


def wood_forms():
    materials = {row[1]: row[5:9] for row in
                 (line.split('\t') for line in read(BUILD/'df-ru/agree.txt').splitlines()) if row[0] == 'M'}
    woods = {}
    marker = '[USE_MATERIAL_TEMPLATE:WOOD:WOOD_TEMPLATE]'
    for path in (BUILD/'data/vanilla').glob('*/objects/plant*.txt'):
        for block in read(path).split('[PLANT:')[1:]:
            if marker not in block:
                continue
            tree = block.split(']', 1)[0]
            wood = block.rsplit(marker, 1)[1].split('[TREE:', 1)[0]
            adjective = re.search(r'\[STATE_(?:NAME_)?ADJ:ALL_SOLID:([^\]]+)\]', wood)
            assert adjective and adjective[1] in materials, tree
            woods[tree] = materials[adjective[1]]
    assert len(woods) >= 70 and woods['OAK'] == ['дубовый', 'дубовая', 'дубовое', 'дубовые']
    assert woods['BIRCH'][1] == 'берёзовая' and woods['ASH'][3] == 'ясеневые'
    return len(woods)


def creature_names():
    pairs = {}
    for path in (BUILD/'data/vanilla').glob('*/objects/creature*.txt'):
        for block in read(path).split('[CREATURE:')[1:]:
            token = block.split(']', 1)[0].strip()
            if not re.fullmatch('[A-Z_0-9]+', token):
                continue
            entry = re.search(r'\[NAME:([^:\]]+):([^:\]]+):[^:\]]+\]', block)
            if entry:
                pairs[token] = entry[1], entry[2]
    return pairs


def saved_designs(lua, grammar, handlers):
    """Repeat templates that the mason chose in earlier, randomized runs."""
    refresh = lua.eval(b"""function(g,raw)
        local old=g.wrap(raw,54)
        local marks=setmetatable({[0]=42},{__len=function() return 1 end})
        local data={}
        for i,v in ipairs(old) do data[i]={value=v} end
        local p={open=true,description_width=54,raw_description=raw,viewing_itid=marks,
                 description={text=data},scroll_position_description=0}
        local rows={}
        local function read(x,y,w) return old[y-9] or '' end
        local function paint(x,y,s,v)
            assert(x==64 and y>=10 and y<=17 and #v<=53)
            if v~=' ' then rows[y-9]=v end
        end
        g.item_refresh(p,160,66,read,paint)
        assert(p.raw_description==raw and p.scroll_position_description==0)
        return table.concat(rows,' ')
    end""")
    for subject, body, expected in (
        ('Эдзул Небогильдиов',
         ' замечательного исполнения изображение of Эдзул Небогильдиов the дварф and a эльф in гранит '
         'by Мафол Утирликот.  The эльф is поражают Эдзул Небогильдиов.  Работа относится к the killing of '
         'the дварф Эдзул Небогильдиов by a эльф in Своенравная Палата in Превознесённые Рога '
         'in the early spring of 37 в течение Тима Имики, "Осады Укуса".',
         'Начало весны 37 года. Эльф сражает дварфа по имени Эдзул Небогильдиов. Место — «Своенравная Палата» '
         '(Превознесённые Рога). Название события — «Тима Имики» («Осады Укуса»). Изображение выполнено искусно.'),
        ('Стодир Скалотолпов',
         ' хорошего исполнения изображение of Стодир Скалотолпов the дварф and гробs in гранит '
         'by Мафол Утирликот.  Стодир Скалотолпов is восхищаются the гробs.',
         'Дварф Стодир Скалотолпов восхищается гробами. Изображение выполнено хорошо.'),
        ('Стодир Скалотолпов',
         ' хорошего исполнения изображение of Стодир Скалотолпов the дварф and жабы in гранит '
         'by Мафол Утирликот.  Стодир Скалотолпов is окружены the жабы.',
         'Дварф Стодир Скалотолпов в окружении жаб. Изображение выполнено хорошо.'),
        ('Стодир Скалотолпов',
         ' хорошего исполнения изображение of Стодир Скалотолпов the дварф and гробs in гранит '
         'by Мафол Утирликот.  Стодир Скалотолпов is окружены the гробs.',
         'Дварф Стодир Скалотолпов в окружении гробов. Изображение выполнено хорошо.'),
        ('Тран',
         ' превосходного исполнения изображение of Тран, божество творение, изображаемое как (м.) человек '
         'and дварфы in гранит by Мафол Утирликот.  The дварфы are преклоняются себя перед Тран.',
         'Божество творения Тран изображено в облике мужчины. Дварфы падают ниц перед божеством Тран. '
         'Изображение выполнено превосходно.'),
        ('Тран',
         ' превосходного исполнения изображение of Тран, божество творение, изображаемое как (м.) человек '
         'and three дварфы in гранит by Мафол Утирликот.  Тран is смеются.  Тран is окружены the three дварфы.',
         'Божество творения Тран изображено в облике мужчины. Тран смеётся в окружении трёх дварфов. '
         'Изображение выполнено превосходно.'),
        ('Тран',
         'n изображение of Тран, божество творение, изображаемое как (м.) человек in гранит '
         'by Мафол Утирликот.  Тран is смеются.',
         'Божество творения Тран изображено в облике мужчины. Тран смеётся.'),
        ('Тран',
         'n изображение of Тран, божество творение, изображаемое как (м.) человек and дварфы in гранит '
         'by Мафол Утирликот.  Тран is трудятся.  Тран is окружены the дварфы.',
         'Божество творения Тран изображено в облике мужчины. Тран трудится в окружении дварфов.'),
        ('Тран',
         ' хорошего исполнения изображение of Тран, божество творение, изображаемое как (м.) человек '
         'and three дварфы in гранит by Мафол Утирликот.  The three дварфы are молятся.  Тран is созерцают.',
         'Божество творения Тран изображено в облике мужчины. Три дварфа молятся. Тран размышляет. '
         'Изображение выполнено хорошо.'),
    ):
        for start, suffix in [('a', ''), ('a well-crafted', ' хорошей работы'), ('a finely-crafted', ' тонкой работы'),
                              ('a превосходного качества', ' превосходного качества'),
                              ('an необыкновенный', ' исключительного качества'),
                              ('a шедевральный', ' мастерской работы')]:
            author = ' создан Мафол Утирликот' if start == 'a шедевральный' else ''
            raw = enc(f'This is {start} гранит статуя of {subject}{author}.  Предмет это{body}  ')
            want = f'Это гранитная статуя{suffix}. {expected} Автор — Мафол Утирликот.'
            assert dec(handlers[b'item_desc'](raw)) == want
            assert dec(refresh(grammar, raw)) == want, (dec(refresh(grammar, raw)), want)


def examples():
    lua, _, g, t = lua_init()
    saved_designs(lua, g, t)
    render = lua.eval(b"""function(g,raw,shown,cap,quality,other)
        df={item_type={STATUE=22}}
        dfhack={items={getDescription=function(_,_,marks)
            if quality and marks then return '+'..raw..'+' end
            return raw end}}
        local item={getType=function() return other and 32 or 22 end}
        local result=shown
        local function read(x,y,count) return (shown..string.rep(' ',count)):sub(1,count) end
        local function paint(x,y,old,new)
            assert(x==55 and y==13 and old==shown and #new<=cap)
            result=new
        end
        g.statue_row(item,55,13,cap,read,paint)
        return result
    end""")
    def label(raw, shown, cap=53, quality=False, other=False):
        return dec(render(g, enc(raw), enc(shown), cap, quality, other))

    for name, count, inflected, number in [
        ('a рыжая белка', '', 'рыжей белки', ''),
        ('a пламенный демон', '', 'пламенного демона', ''),
        ('a черепахоподобный демон', '', 'черепахоподобного демона', ''),
        ('пламенные демоны', 'three ', 'пламенных демонов', 'трёх '),
        ('чешуйчатые чудища', 'two ', 'чешуйчатых чудищ', 'двух '),
        ('забытые звери', '', 'забытых зверей', ''),
        ('гигантские губки', 'two ', 'гигантских губок', 'двух '),
        ('гигантские кенгуру', 'three ', 'гигантских кенгуру', 'трёх '),
        ('люди-волки', 'four ', 'людей-волков', 'четырёх '),
        ('a игуана-оборотень', '', 'игуаны-оборотня', ''),
        ('a гигантский коричневый паук-отшельник', '', 'гигантского коричневого паука-отшельника', ''),
    ]:
        raw = 'гранит статуя of '+name
        shown = 'гранитная статуя of '+name.replace('гигантские кенгуру', 'гигантский кенгуру')
        native = f'This is a {raw}.  Предмет этоn изображение of {count}{name} in гранит.  '
        expected = 'Это гранитная статуя с изображением '+number+inflected+'.'
        result = dec(t[b'item_desc'](enc(native)))
        assert result == expected, (native, result)
        caption = 'гранитная статуя '+inflected
        assert label(raw, shown) == (caption if len(caption) <= 53 else 'статуя '+inflected)
        assert label(raw, 'Моё название') == 'Моё название' and label(raw, shown, other=True) == shown
        if len(caption) <= 38:
            assert label(raw, '+'+shown+'+', 40, True) == '+'+caption+'+'
    raw = 'гранит статуя of a гигантский морской слон'
    assert label(raw, 'гранитная статуя of a гигантский морс...', 40) == 'статуя гигантского морского слона'
    # Never discard a title, an additional inscription, or different second subject.
    for extra in ('гранит статуя of «Белка»', 'гранит статуя of A Custom Name'):
        assert label(extra, extra) == extra
    base = 'This is a гранит статуя of a белка.  Предмет этоn изображение of a '
    for tail in ('белка in гранит. Ещё одна надпись.', 'лиса in гранит.', 'белка in мрамор.'):
        text = dec(t[b'item_desc'](enc(base+tail)) or b'')
        assert text != 'Это гранитная статуя с изображением белки.'
    for adjective, quality in [
        (' хорошего исполнения', 'хорошо'),
        (' замечательного исполнения', 'искусно'),
        (' превосходного исполнения', 'превосходно'),
        ('необыкновенного исполнения', 'с исключительным мастерством'),
        (' шедеврального исполнения', 'мастерски'),
    ]:
        raw = ('This is a шедевральный гранит статуя of дварфы создан Мафол Утирликот.  '
               f'Предмет это{adjective} изображение of two дварфы in гранит by Мафол Утирликот.  ')
        expected = ('Это гранитная статуя мастерской работы. Изображение двух дварфов выполнено '
                    +quality+'. Автор — Мафол Утирликот.')
        assert dec(t[b'item_desc'](enc(raw))) == expected
        second = raw.replace('by Мафол Утирликот', 'by Ниш Асдугузол')
        assert dec(t[b'item_desc'](enc(second))).endswith(
            'Создатель статуи — Мафол Утирликот. Автор изображения — Ниш Асдугузол.')
    names = {row[1]: row[2] for row in
             (line.split('\t') for line in read(BUILD/'df-ru/agree.txt').splitlines()) if row[0] == 'C'}
    assert len(names) >= 1500
    for subject, genitive in names.items():
        raw = 'гранит статуя of a '+subject
        native = f'This is a {raw}.  Предмет этоn изображение of a {subject} in гранит.  '
        value = dec(t[b'item_desc'](enc(native)))
        assert value == 'Это гранитная статуя с изображением '+genitive+'.', (subject, value)
        name = label(raw, 'гранитная статуя of a '+subject)
        assert name in ('гранитная статуя '+genitive, 'статуя '+genitive), (subject, name)
    species = creature_names()
    assert len(species) >= 925
    for single, plural in species.values():
        for topic, count in [('a '+single, ''), (plural, 'two ')]:
            raw = 'гранит статуя of '+topic
            native = f'This is a {raw}.  Предмет этоn изображение of {count}{topic} in гранит.  '
            value = dec(t[b'item_desc'](enc(native)) or b'')
            assert 'с изображением '+('двух ' if count else '') in value, value
            for cap in (40, 53):
                for mark in ('', '+'):
                    shown = mark+'гранитная статуя of '+topic+mark
                    if len(shown) > cap:
                        shown = shown[:cap-3]+'...'
                    title = label(raw, shown, cap, bool(mark))
                    assert title and not re.search(r'[a-zA-Z]|\.\.\.', title), (topic, cap, title)
                    assert title.startswith(mark) and title.endswith(mark)
    print(len(names), 'subjects,', len(species), 'species in both numbers, quality marks OK, woods:', wood_forms())


def records(p):
    items = {}
    for row in read(p/'samples.txt').splitlines():
        item, mat, iid, code, subtype, native = row.split('\t')
        if item == 'STATUE':
            assert mat == 'INORGANIC:GRANITE' and code == '22' and subtype == '-1'
            items[iid] = native
    assert len(items) == 42
    listings = [read(p/('page'+key+'.txt')).splitlines() for key in ('First', 'Next', 'Last', 'Back')]
    assert all(entries == listings[0] for entries in listings)
    ordered = []
    for i, line in enumerate(listings[0]):
        index, iid, subject = line.split('\t')
        assert int(index) == i and items[iid] == subject
        ordered.append(iid)
    assert len(set(ordered)) == 42
    for i in range(15):
        info = fields(p, 'info%02d' % i)
        assert info['active_id'] == ordered[i] and info['active_sheet'] == '1'
        assert info['description_width'] == '54' and items[ordered[i]] in info['raw_description']
    return sorted(items), ordered


def sculpture(p, prev):
    from test_fort_stonework import state, workshop_task
    result = state(p, 'Statue')
    workshop_task(p, 'Statue')
    if prev:
        verify_finished(prev)
        old = state(prev, 'Statue')
        assert result['maker'] == old['maker']
        for stem in ('plan', 'plots', 'target', 'workerIDs', 'shopWorkers', 'action', 'chosen',
                     'shopLinks', 'pileLinks', 'statues1', 'statues2', 'active1', 'active2'):
            assert read(p/(stem+'.txt')) == read(prev/(stem+'.txt')), stem
    assert result == fields(p, 'restored')
    assert fields(p, 'statueObject')['raw_description'] == fields(p, 'backData')['raw_description']
    assert screen(p, 'lookAtStatue')[6:18] == screen(p, 'originalCard')[6:18]
    assert 'Место: Каменотёсная мастерская' in screen(p, 'lookAtStatue')[20]
    assert 'Статуи' in screen(p, 'goods')[16]
    assert 'Гранитная статуя' in screen(p, 'goods')[10]
    # The stone and its design can have distinct quality. Changing just the
    # object's grade must not change the subject, the artist or the number.
    qualities = ['', ' хорошей работы', ' тонкой работы', ' превосходного качества',
                 ' исключительного качества', ' мастерской работы']
    _, _, _, handlers = lua_init()
    width = int(read(p/'main.txt').split()[0])
    x = width//3+2
    figure = None
    for i, quality in enumerate(qualities):
        info = fields(p, 'cardData'+str(i))
        assert info['active_id'] == result['id'] and info['description_width'] == '54'
        native = info['raw_description']
        assert result['description'] in native and ' by Мафол Утирликот' in native
        rows = screen(p, 'rated'+str(i))
        heading = rows[6].strip()
        listing = screen(p, 'gradedList'+str(i))[13][x:].strip()
        assert 'статуя' in listing and not re.search('[a-zA-Z]', listing+heading), (i, listing, heading)
        if len(listing) <= 40:
            assert heading == listing, (i, heading, listing)
        if i in (1, 2, 3):
            assert heading[0] == heading[-1] == '-+*'[i-1]
        if i == 5:
            assert rows[6][width-91] == ' ' and screen(p, 'gradedList5')[13][x] == ' '
        shown = ' '.join(' '.join(row[width-96:width-42] for row in rows[10:18]).split())
        expected = dec(handlers[b'item_desc'](enc(native)) or b'')
        assert shown == expected and not re.search('[a-zA-Z]', shown), (i, shown, expected, native)
        assert shown.endswith('Автор — Мафол Утирликот.') and shown.count('Мафол Утирликот') == 1
        prefix = 'Это гранитная статуя'+quality
        assert shown.startswith(prefix), (i, shown)
        figure = figure or shown[len(prefix):]
        assert shown == prefix+figure
    print(p.name, width, 'columns, mason 833, statue', result['id'], 'six grades, design and artist OK')


def batch(p, prev):
    """Six consecutive jobs. Both subject and grade vary between game launches."""
    for folder in (p, prev) if prev else (p,):
        verify_finished(folder)
        verify_overlay(folder)
        assert fields(folder, 'workerIDs') == fields(folder, 'shopWorkers') == {'0': '833'}
        assert fields(folder, 'queued') == {str(j): '<job>' for j in range(6)}
        assert not fields(folder, 'inProgress')
        assert fields(folder, 'products') == {str(j): '<item_statuest>' for j in range(6)}
        assert '\tCANCEL_JOB\t' not in read(folder/'reportsLog.txt')
        assert fields(folder, 'shopLinks')['take_from_pile'].endswith('len=1')
        assert fields(folder, 'pileLinks')['give_to_workshop'].endswith('len=1')
    if prev:
        for stem in ('plan', 'plots', 'target', 'workerIDs', 'shopWorkers', 'action', 'chosen',
                     'shopLinks', 'pileLinks', 'queued', 'inProgress', 'products'):
            assert read(p/(stem+'.txt')) == read(prev/(stem+'.txt')), stem
    names = {row[5]: row[4] for row in (line.split('\t') for line in read(p/'options.txt').splitlines())
             if row[1] == 'filtered_button' and row[3] == 'interface_button_building_new_jobst'}
    assert names['79'] == 'изготовить каменную статую'
    assert names['76'] == 'изготовить каменную стойку для доспехов'
    assert 'rock ' not in read(p/'stoneJobs.txt')
    width = int(read(p/'main.txt').split()[0])
    x = width//3+2
    seen = set()
    _, _, _, handlers = lua_init()
    for i in range(6):
        queue = screen(p, 'madeQueue'+str(i) if i else 'queueStatue')
        assert all(names['79'].capitalize() in queue[12+3*j] for j in range(i+1))
        stem = f'details{i:02}'
        assert '62\t22\tSTATUE\t6\t0' in read(p/(stem+'.txt')).splitlines()
        statues = [row.split('\t') for row in read(p/(stem+'Items.txt')).split('\n') if '\tSTATUE\t' in row]
        assert len(statues) == 6 and len({row[1] for row in statues}) == 6
        _, item, _, amount, name, _, _ = statues[i]
        info = fields(p, f'info{i:02}')
        assert amount == '1' and item == info['active_id'] and item not in seen
        seen.add(item)
        assert info['active_sheet'] == '1' and info['description_width'] == '54'
        native = info['raw_description']
        assert name in native and ' by Мафол Утирликот' in native
        source = screen(p, f'source{i:02}')
        assert source[10][x-5:].strip() == 'Гранитные статуи [6]'
        listing = source[13+3*i][x:width-52].strip()
        rows = screen(p, f'image{i:02}')
        heading = rows[6].strip()
        assert 'статуя' in listing and 'статуя' in heading and not re.search('[a-zA-Z]', listing+heading)
        if len(listing) <= 40:
            assert heading == listing, (i, heading, listing)
        expected = dec(handlers[b'item_desc'](enc(native)) or b'')
        shown = ' '.join(' '.join(row[width-96:width-42] for row in rows[10:18]).split())
        assert shown == expected and not re.search('[a-zA-Z]', shown), (i, shown, expected, native)
        assert shown.startswith('Это гранитная статуя') and shown.endswith('Автор — Мафол Утирликот.')
        assert shown.count('Мафол Утирликот') == 1
        if 'Работа относится к ' in native:
            date = re.search(r' of (\d+) в течение (.+), "(.+)"', native)
            if date:
                assert date[1]+' года' in shown and date[2] in shown and date[3] in shown, shown
    print(p.name, width, 'columns, six jobs, six stock selections, correct item sheets and artists OK')


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    verify_finished(p)
    verify_overlay(p)
    if (p/'singleStatue.txt').exists():
        return sculpture(p, W/'screens'/old if old else None)
    if (p/'products.txt').exists():
        return batch(p, W/'screens'/old if old else None)
    item_ids, ordered = records(p)
    width = int(read(p/'main.txt').split()[0])
    x = width//3+2
    labels = {}
    for page, data in [('firstPage', 'selectedStock'), ('secondPage', 'secondMeta'),
                       ('thirdPage', 'thirdMeta'), ('original', 'selectedStock')]:
        meta = fields(p, data)
        assert meta['current_type'] == '22' and meta['i_height'] == '129'
        offset = int(meta['scroll_position_item'])
        rows = screen(p, page)
        if not offset:
            assert rows[10][x-5:].strip() == 'Гранитные статуи [42]'
        for i in range(42):
            y = 13+3*i-offset
            if y < 10 or y >= len(rows)-4:
                continue
            label = rows[y][x:width-52].strip()
            if not label and y > len(rows)-8:
                continue
            assert label and not re.search('[a-zA-Z]', label), (page, i, label)
            assert label == labels.setdefault(i, label), (page, i, label, labels[i])
    assert len(labels) == 42
    for i in range(15):
        info = fields(p, 'info%02d' % i)
        rows = screen(p, 'image%02d' % i)
        title = rows[6].strip()
        assert 0 < len(title) <= 40 and not re.search('[a-zA-Z]', title), (i, title)
        if len(labels[i]) <= 40:
            assert title == labels[i], (i, title, labels[i])
        value = ' '.join(filter(None, (row[width-96:width-42].strip() for row in rows[10:16])))
        assert value.startswith('Это гранитная статуя') and value.endswith('.'), (i, value)
        assert not re.search('[a-zA-Z]', value), (i, value)
        for word, count in [('two', 'двух'), ('three', 'трёх'), ('four', 'четырёх'), ('five', 'пяти')]:
            if ' of '+word+' ' in info['raw_description']:
                assert count in value or 'Число фигур' in value, value
        assert info['active_id'] == ordered[i]
    if old:
        prev = W/'screens'/old
        verify_finished(prev)
        verify_overlay(prev)
        assert read(p/'plan.txt') == read(prev/'plan.txt')
        assert records(prev)[0] == item_ids
        assert ' of ' in read(prev/'firstPage.txt')
    print(name, width, 'columns, 42 statues, three pages, 15 item cards OK')


if __name__ == '__main__':
    examples()
    for argument in sys.argv[1:]:
        check_trial(argument)

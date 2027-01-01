"""Exercise production orders in a disposable copy of fortress 91.

Pass the fortOrders and fortOrdersWide trial names, search:<trial> for
fortOrdersFind / fortOrdersFindWide, and catalog:<trial> for fortOrdersCatalog.
An optional second name in catalog:<trial>:<baseline> checks that every lookup
key, material ID and subtype stayed in its original row.
"""
import re
import sys
from common import BUILD, W, dec, enc, read, rows
from test_grammar import lua_init


def filter_checks(lua, tr):
    # Small zero-based vectors as in the game's work_orders.conditions UI.
    # A native result is already enabled. The translated matches must augment it.
    create = lua.eval(b"""function(kind, key, material)
        local function vec(a,b) return setmetatable({[0]=a,[1]=b},{__len=function() return 2 end}) end
        return {open=true, change_type=kind, filter="", compare_master=vec({value=key}, {value="native"}),
          item_material_master=vec(material,0), item_material_on=vec(false,true), item_type_on=vec(false,true)}
    end""")
    for kind, raw, material, query in [
        (0, 'зазубренный сапоги', 0, 'зазубренные сапоги'), (0, 'анека bodies', 0, 'корпуса'),
        (0, 'вытяжной столes', 0, 'вытяжные столы'), (0, 'большой зубчатый диски', 0, 'большие зубчатые диски'),
        (1, 'лен лист', 420, 'лист льна'), (1, 'человек-еж игла', 42, 'игла человека-ежа'),
        (1, 'кошмар легочная ткань', 25, 'лёгочная ткань кошмара'),
    ]:
        tr[b'catalog_clear']()
        state = create(kind, enc(raw), material)
        state[b'filter'] = enc(query)
        tr[b'condition_filter'](state)
        mask = state[b'item_type_on' if kind == 0 else b'item_material_on']
        assert mask[0] and mask[1], (query, raw)
        assert state[b'compare_master'][0][b'value'] == enc(raw) and state[b'filter'] == enc(query)


def labels():
    lua, _, _, tr = lua_init()
    filter_checks(lua, tr)
    for n, form in [(1, 'мастерской'), (2, 'мастерских'), (5, 'мастерских'),
                    (11, 'мастерских'), (21, 'мастерской'), (111, 'мастерских')]:
        assert dec(tr[b'workshop_limit'](n)) == f'До {n} {form}'
    assert tr[b'workshop_limit'](0) is None
    line = tr[b'condition_line']
    for src, dst in [('Amount of плиты (камень)', 'Что считать — плиты (камень)'),
                     ('available is меньше 10', 'В наличии меньше 10'),
                     ('В наличии не 15', 'Количество не равно 15')]:
        assert dec(line(enc(src))) == dst
        assert line(enc(dst)) is None
    for other in ['Свободно 12', 'Название заказа', '5', 'В наличии не меньше 20']:
        assert line(enc(other)) is None

    opt = tr[b'condition_option']
    state = lua.eval(b"{change_type=0,filter='',compare_master={[0]={},[1]=0},"
                     b"item_material_master={[0]=25,[1]=0},item_trait_master={[0]={},[1]=0}}")

    def option(kind, old, expected):
        state[b'change_type'] = kind
        state[b'compare_master'][0][b'value'] = enc(old.lower().replace('ё', 'е'))
        new = opt(state, 0, enc(old))
        assert new and dec(new) == expected, old
        again = opt(state, 0, new)
        assert not again or again == new, (old, expected)

    option(0, 'Анека bodies', 'Корпуса для «анека»')
    option(0, 'Анека plectra', 'Медиаторы для «анека»')
    option(0, 'Щитs/bucklers', 'Щиты и баклеры')
    option(0, 'Сырой рыба', 'Неразделанная рыба')
    option(1, 'Mud', 'Грязь')
    option(1, 'Белка-оборотень кожа', 'Кожа белки-оборотня')
    option(1, 'Титан тундры кость', 'Кость титана тундры')
    option(1, 'Гигантский ёж игла', 'Игла гигантского ежа')
    state[b'item_material_master'][0] = 420
    option(1, 'Красная фасоль лист', 'Лист красной фасоли')
    option(1, 'Фонио семя', 'Семя фонио')
    option(1, 'Малый ямс цветок', 'Цветок малого ямса')
    assert opt(state, 0, enc('Лист красной фасоли')) is None
    option(2, 'Color цвета слоновой кости предметы', 'Предметы цвета слоновой кости')
    option(2, 'Color синие предметы', 'Предметы синего цвета')
    option(2, 'Color жемчужные предметы', 'Предметы жемчужного цвета')
    option(2, 'Жемчужные предметы', 'Жемчуг')
    for group, bit, text in [(1, 20, 'Вещество в твёрдом состоянии'), (3, 6, 'Предметы из твёрдого материала')]:
        state[b'item_trait_master'][0] = lua.table_from(
            {b'display_string': enc('Твёрдые предметы'), b'flgn': group, b'flg': 1 << bit})
        option(2, 'Твёрдые предметы', text)
    assert opt(state, 0, enc('Название')) is None
    table = dict(rows('exe_dict', BUILD))
    assert ' '.join(table[k] for k in ('All work orders must be validated',
                      'by the manager before they become', 'active.')) == (
        'Управляющий должен утвердить каждый заказ, прежде чем его начнут выполнять.')
    print('Order limits, comparisons, material cases, instrument parts and distinct property flags OK')


def check(trial):
    folder = W/'screens'/trial

    def load(stem):
        return read(folder/(stem+'.txt'))

    status = load('status')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status, trial
    log = (folder/'stderr.log').read_text('utf8', errors='replace')
    assert not re.search(r'stack traceback|ru-view: |ru-local: ', log), trial
    w, _, h = load('conditions').split()[:3]
    w, h = int(w), int(h)
    assert (w, h) in ((160, 66), (192, 67))

    def screen(name, focus='Conditions/Default'):
        header, *view = load(name).splitlines()
        assert 'WORK_ORDERS/'+focus in header and len(view) == h, (name, header)
        for line in view[7:h-5]:
            assert not re.search('[a-zA-Z]', line), (name, line)
        return [s.ljust(w) for s in view]

    def schema(name):
        return dict(line.split('\t', 1) for line in load(name).splitlines())

    msg = screen('noManager', 'Default')
    assert 'Для распределения заказов нужен управляющий.' in ' '.join(' '.join(msg).split())
    col = 84 if w == 160 else 106
    for name, label in [('twoOrders', 'Любая мастерская'), ('oneShop', 'До 1 мастерской'),
                        ('twoShops', 'До 2 мастерских'), ('threeShops', 'До 3 мастерских')]:
        view = screen(name, 'Default')
        assert view[9][col:col+20].strip() == label and '10/10' in view[10]
        assert view[12][col:col+20].strip() == 'Любая мастерская'
    edit = screen('inputShops', 'Default')
    assert edit[10][col:].strip() == '0 — без ограничений'
    data = schema('orderRaw')
    assert data['max_workshops'] == '3' and data['amount_total'] == '10'
    first = screen('conditions')
    assert first[9][12:36] == 'Сделать каменную плиту  '
    assert first[9][36:].strip() == 'Разовый заказ'
    assert first[h-20][6:].strip() == 'Готовые условия'
    for i, (what, amount) in enumerate([('плиты (камень)', 'меньше 10'),
                                           ('обычные твёрдые валуны', 'больше 10')]):
        a, b = h-18+3*i, 12+3*i
        selected = screen('nextTry')
        assert first[a][6:55] == selected[b][6:55] == ('Что считать — '+what).ljust(49)
        assert first[a+1][6:55] == selected[b+1][6:55] == ('В наличии '+amount).ljust(49)
    for i, period in enumerate(['каждый месяц', 'каждый сезон', 'каждый год', None, 'каждый день']):
        head = screen('mode'+str(i))[9]
        assert head[12:36] == first[9][12:36]
        expected = 'Разовый заказ. Проверять условия каждый день'
        if period:
            expected = 'Повторять по завершении. Проверять условия '+period
        assert head[36:].strip() == expected
    assert screen('selectOther')[15][12:36] == 'Сделать каменные блоки  '
    link = screen('firstOther')
    assert link[18][6:55].strip() == 'Изготовить каменные блоки (10)'
    previous = trial in ('fortOrdersP4', 'fortOrdersWideP4', 'fortOrders112SA', 'fortOrders112WA',
                         'fortOrders112S', 'fortOrders112W')
    assert link[19][6:55].strip() == ('Нужно завершить заказ' if previous
                                    else 'Сначала нужно завершить этот заказ')
    assert screen('activate')[19][6:55].strip() == ('Достаточно начать заказ' if previous
                                                  else 'Сначала нужно запустить этот заказ')
    assert schema('linkState')['order_condition_satisfied'].endswith('len=1')
    assert schema('linkState')['item_condition_satisfied'].endswith('len=2')
    for i, phrase in enumerate(['В наличии ровно 10', 'Количество не равно 10', 'В наличии не меньше 10',
                                'В наличии не больше 10', 'В наличии больше 10', 'В наличии меньше 10']):
        assert screen('compare'+str(i))[13][6:55].strip() == phrase
    assert screen('types', 'Conditions/TYPE')[51][6:].strip() == 'Корпуса для «анека»'
    materials = screen('materials', 'Conditions/MATERIAL')
    assert materials[42][6:].strip() == 'Грязь' and materials[51][6:].strip() == 'Соль'
    assert screen('traits', 'Conditions/ADJECTIVE')[36][6:].strip() == 'Предметы белого цвета'
    if h==67:
        assert screen('types', 'Conditions/TYPE')[60][6:].strip() == 'Струны для «анека»'
        assert screen('traits', 'Conditions/ADJECTIVE')[60][6:].strip() == 'Предметы василькового цвета'
    item = schema('itemAfter')
    assert item['item_type'] == '86' and item['item_subtype'] == '157'
    assert item['compare_type'] == '3' and item['compare_val'] == '10'
    assert item['dye_color'] != '-1' and item['mat_type'] == '0'
    compound = schema('compound')
    for key in ('item_type', 'item_subtype', 'compare_type', 'compare_val', 'dye_color'):
        assert compound[key] == item[key]
    assert compound['mat_type'] == '12'
    assert screen('partChosen')[12][6:55].strip() == 'Что считать — корпуса для «анека» (камень)'
    assert screen('whiteApplied')[12][6:55].strip() == 'Что считать — белые корпуса для «анека» (камень)'
    assert screen('appliedMud')[12][6:55].strip() == 'Что считать — белые корпуса из грязи для «анека»'
    after = schema('afterJob')
    for key in ('id', 'job_type', 'item_type', 'mat_type', 'amount_left', 'amount_total', 'max_workshops'):
        assert after[key] == data[key]
    assert 'До 3 мастерских' in screen('backOrders', 'Default')[9]
    print(f'{trial}: {w} columns, five schedules, six comparisons, linked orders and three selectors OK')
    return w


def check_search(trial):
    folder = W/'screens'/trial

    def load(stem):
        return read(folder/(stem+'.txt'))

    status = load('status')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status
    log = (folder/'stderr.log').read_text('utf8', errors='replace')
    assert not re.search(r'stack traceback|ru-view: |ru-local: ', log), trial

    def state(stem):
        return dict(r.split('\t', 1) for r in load(stem).splitlines())

    def row(stem, y=15):
        return load(stem).splitlines()[y+1][6:110].strip()

    for kind, word, label, check in [
        ('Types', 'корпуса', 'Корпуса для «анека»', 'Анека'),
        ('Materials', 'грязь', 'Грязь', 'Соль'),
        ('Traits', 'белого', 'Предметы белого цвета', 'Предметы из твёрдого материала'),
    ]:
        assert row('check'+kind) == check, kind
        assert row('find'+kind) == label, kind
        assert state('statefind'+kind)['filter'] == word
        for y in range(15, 58, 3):
            assert row('all'+kind, y) == row('undo'+kind, y), (kind, y)
    assert row('checkTraits', 18) == 'Вещество в твёрдом состоянии'
    # Older captures predate these three queries. New runs must cover the whole group.
    extras = [('boots', 'Зазубренные сапоги', 'Types'),
              ('flax', 'Лист льна', 'Materials'),
              ('tissue', 'Лёгочная ткань кошмара', 'Materials')]
    if any((folder/(stem+'.txt')).is_file() for stem, _, _ in extras):
        for stem, label, kind in extras:
            assert row(stem) == label, (trial, stem)
            assert state('state'+stem)['filter'] == label.lower(), (trial, stem)
            assert row('clear'+stem) == row('all'+kind), (trial, stem)
    assert row('squirrel') == 'Кожа белки-оборотня'
    assert row('plant') == 'Лист красной фасоли'
    assert row('clearplant') == row('clearsquirrel') == 'Нет материала'

    for name, material, color in [('Types', '-1', '-1'), ('Materials', '12', '-1'), ('Traits', '12', '112')]:
        chosen = state('actual'+name)
        assert chosen['item_type'] == '86' and chosen['item_subtype'] == '157'
        assert chosen['mat_type'] == material and chosen['dye_color'] == color
    assert row('restoreTraits', 12).split('  ')[0] == 'Что считать — белые корпуса из грязи для «анека»'
    print(f'{trial}: Russian filters, clearing results and selection of the correct part, material and color OK')
    return int(load('allTypes').split()[0])


def check_catalog(trial, baseline=None):
    folder = W/'screens'/trial
    status = read(folder/'status.txt')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status and 'identical bulk' not in status
    log = (folder/'stderr.log').read_text('utf8', errors='replace')
    assert not re.search(r'stack traceback|ru-view: |ru-local: ', log), trial
    total = 0
    for name in ('types', 'materials', 'traits'):
        fields = dict(r.split('\t', 1) for r in read(folder/('state'+name+'.txt')).splitlines())
        count = int(fields['compare_master'].split('len=')[-1])
        labels = {}
        for row in read(folder/('bulk'+name+'.txt')).splitlines():
            raw, key, label = row.split('\t')
            index = int(raw)
            assert label and label.strip() == label and not re.search('[a-zA-Z]', label), (index, label)
            # The last page can overlap its predecessor. Both must show the same text.
            assert labels.setdefault(index, (key, label)) == (key, label), (index, label)
        assert sorted(labels) == list(range(count))
        if baseline:
            original = {}
            for record in read(W/'screens'/baseline/('bulk'+name+'.txt')).splitlines():
                raw, key, label = record.split('\t')
                index = int(raw)
                assert original.setdefault(index, (key, label)) == (key, label)
            assert original.keys() == labels.keys()
            for index, (key, old) in original.items():
                assert labels[index][0] == key, (name, index, key)
            changed = sum(labels[i][1] != old for i, (_, old) in original.items())
            print(f'{trial}: {changed} {name} rows edited, all native keys unchanged')
        for stem in (name, 'zero'+name):
            view = read(folder/(stem+'.txt')).splitlines()[1:]
            for i in range(15):
                assert view[15+i*3][6:110].strip() == labels[i][1]
        total += count
        print(f'{trial}: {len(labels)} {name} rows match the game catalog size')
    assert total == 28955


if __name__ == '__main__':
    labels()
    ordinary = []
    search = []
    for arg in sys.argv[1:]:
        if arg.startswith('catalog:'):
            check_catalog(*arg[8:].split(':', 1))
        elif arg.startswith('search:'):
            search.append(arg[7:])
        else:
            ordinary.append(arg)
    widths = {check(trial) for trial in ordinary}
    if len(ordinary) > 1:
        assert widths == {160, 192}
    sizes = {check_search(trial) for trial in search}
    if len(search) > 1:
        assert sizes == {160, 192}

"""Shared terms must survive the UI, log, Legends and the inflection tables."""
from common import BUILD, dec, enc, load_terms, read, rows
from omegat_project import pairs
from export_glossary import HEADER, glossary
from test_adventure_text import initial


def terminology(g):
    occupations = {key: value for group, key, value in pairs() if group == 'occupation'}
    log = dict(row.split('\t') for row in read(BUILD/'df-ru/adaptation/names-en.tsv').splitlines())
    offices = {r[2]: r[3] for r in rows('phrases', BUILD) if r[:2] == ['D', 'office']}
    conflicts = {k: (ru, offices.get(k)) for k, ru in occupations.items() if offices.get(k) != ru}
    assert not conflicts, conflicts
    for key, title in offices.items():
        forms = [dec(g[b'inflect'](enc(title), n)) for n in range(1, 7)]
        assert forms[0] == title and all(forms), (key, forms)
        if title == 'леди':
            assert len(set(forms)) == 1
        else:
            assert forms[1] != title and forms[4] != title, (key, forms)
    for key, value in occupations.items():
        assert dec(g[b'legend_office'](enc(key))) == value, key
        assert dec(g[b'terms'][b'occupation'][enc(key)]) == value, key
    for layer in ('dictionary', 'exe_dict'):
        ui = dict(rows(layer, BUILD))
        for key, value in [('Chief Medical Dwarf', 'Главный лекарь'), ('Doctor', 'Врач'),
                           ('Depot', 'Торговый пост'), ('Trade Depot', 'Торговый пост'),
                           ('Trade depot', 'Торговый пост'), ('Market', 'Рынок'),
                           ('Grab Animal Trap', 'Взять ловушку для зверей'), ('Millstone', 'Жёрнов'),
                           ('ribald', 'скабрёзный')]:
            assert ui[key] == value, (layer, key, ui[key])
            assert log[key.lower()] == value.lower(), (key, log.get(key.lower()))
        if layer == 'dictionary':
            assert ui['chief medical dwarf'] == 'главный лекарь'
            assert ui['steward'] == 'управитель'
        if layer == 'exe_dict':
            assert ui['There is no bucket.'] == 'Нет ведра.'
            assert ui['my sibling'].endswith('сестры')
            assert ui['by achieving higher and higher harmonics'] == 'извлекая всё более высокие гармоники'
            assert ui[' animal trap'] == ' ловушка для зверей'
    spelling = load_terms('spelling.tsv')
    found = set()
    for layer in ('dictionary', 'exe_dict'):
        for key, value in rows(layer, BUILD):
            bare = key.strip(' ')
            if bare in spelling:
                assert value == key.replace(bare, spelling[bare]), (key, value)
                found.add(bare)
    assert found == spelling.keys(), spelling.keys() - found
    for title, expected in [('chief medical dwarf', 'главный лекарь'), ('head doctor', 'главный врач'),
                            ('chief doctor', 'главный врач'), ('doctor', 'врач'), ('physician', 'лекарь'),
                            ('manager', 'управляющий'), ('steward', 'управитель')]:
        for raw in (title, title.title()):
            assert dec(g[b'legend_office'](enc(raw))) == expected, raw
            assert dec(g[b'report_occupation'](enc(raw))) == expected, raw
    # In a fortress, MAYOR is the elected elder. A town's generic office is distinct.
    assert dec(g[b'legend_office'](b'mayor')) == 'мэр'
    assert dec(g[b'report_occupation'](b'mayor')) == 'староста'
    for key in ('Depot', 'Trade depot', 'Trade Depot', 'торговый пост'):
        assert dec(g[b'report_structure'](enc(key))) == 'торговый пост', key
    assert not g[b'report_structure'](b'Market')
    assert dec(g[b'report_structure'](enc('жернов'))) == 'жёрнов'
    assert not g[b'report_structure'](enc('Урист Торговый пост'))
    for forms in (('главный лекарь', 'главного лекаря', 'главному лекарю', 'главного лекаря',
                   'главным лекарем', 'главном лекаре'),
                  ('торговый пост', 'торгового поста', 'торговому посту', 'торговый пост',
                   'торговым постом', 'торговом посте'),
                  ('солдат', 'солдата', 'солдату', 'солдата', 'солдатом', 'солдате'),
                  ('секироносец', 'секироносца', 'секироносцу', 'секироносца', 'секироносцем', 'секироносце'),
                  ('священное семя', 'священного семени', 'священному семени', 'священное семя',
                   'священным семенем', 'священном семени'),
                  ('староста', 'старосты', 'старосте', 'старосту', 'старостой', 'старосте')):
        for index, value in enumerate(forms, 1):
            assert dec(g[b'inflect'](enc(forms[0]), index)) == value, (forms[0], index)
    print(len(occupations), 'shared titles,', len(offices), 'office keys,', len(found), 'spelling contexts OK')


def index(g):
    entries = glossary(g)
    assert all(len(entry) == len(HEADER) and all(entry[:3]) for entry in entries)
    captions = {(row[0], row[1]): row[2:] for row in entries}
    assert len(captions) == len(entries)
    assert captions['mayor', 'Управление крепостью'][0] == 'староста'
    assert captions['mayor', 'Должность или титул'][0] == 'мэр'
    assert captions['chief medical dwarf', 'Управление крепостью'][3] == 'главного лекаря'
    assert captions['window', 'Постройка или оборудование'][-2] == 'Дварфы приостанавливают установку окна.'
    assert captions['ribald', 'Справочник OmegaT'][0] == 'скабрёзный'
    print(len(entries), 'glossary records, distinct contexts OK')


def reports(render):
    for item, text in (
        ('a wooden pressure plate', 'установку деревянной нажимной плиты'),
        ('a green glass window', 'установку окна из зелёного стекла'),
        ('a granite gear assembly', 'сборку гранитной зубчатой передачи'),
        ('a screw pump', 'установку винтового насоса'),
        ('a farm plot', 'обустройство грядки'),
        ('a cage trap', 'установку ловушки-клетки'),
        ('a trade depot', 'строительство торгового поста'),
        ('a marble wall', 'строительство мраморной стены'),
        ('гранит Рычаг', 'установку гранитного рычага'),
    ):
        result = render('translate_report', f'The dwarves suspended the construction of {item}.')
        assert result == f'Дварфы приостанавливают {text}.', (item, result)
    for source, expected in (
        ('Урист, Miner has been elected to the position of mayor.',
         'Шахтёр Урист побеждает на выборах старосты.'),
        ('Урист has been appointed to the position of bookkeeper.',
         'Урист вступает в должность счетовода.'),
        ('Ниш has been appointed to the position of Chief Medical Dwarf.',
         'Ниш вступает в должность главного лекаря.'),
        ('Урист has claimed the position of baron.', 'Урист получает титул барона.'),
        ('Урист has claimed the position of baroness!', 'Урист получает титул баронессы!'),
        ('Урист is completely paralyzed!', 'Урист страдает от полного паралича!'),
        ('The goblin is completely paralyzed!', 'У гоблина полный паралич!'),
        ('Ниш Асдугузол is no longer stunned.', 'Ниш Асдугузол приходит в себя после оглушения.'),
        ('The soldier is partially paralyzed!', 'У солдата частичный паралич!'),
        ('The dwarves suspended a linkage from granite Lever to granite Floodgate.',
         'Дварфы приостанавливают подключение гранитного рычага к гранитному шлюзу.'),
    ):
        actual = render('translate_report', source)
        assert actual == expected, (source, actual)
    print('Construction, installation, election, appointment and title reports OK')


if __name__ == '__main__':
    _, grammar, _, render = initial()
    terminology(grammar)
    reports(render)
    index(grammar)

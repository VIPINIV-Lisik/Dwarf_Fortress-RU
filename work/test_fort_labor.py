"""Run against the world 91 fortLabor and fortLaborWide screen plans."""
import re
import sys
from common import BUILD, W, dec, enc, read, rows
from test_grammar import lua_init


def dictionary_checks():
    table = dict(rows('exe_dict', BUILD))
    ui = dict(rows('dictionary', BUILD))
    _, _, _, tr = lua_init()
    skill = tr[b'detail_label']
    for old, new in [('Знающий Шахтёр', 'Горное дело — ур. 5'),
                     ('Начинающий лесоруб', 'Рубка леса — азы'),
                     ('Великий мастер Рыбак', 'Рыбалка — ур. 14')]:
        assert dec(skill(enc(old))) == new
    for other in ['Знающий Шахт...', 'Знающий Охранник', 'Рисен Иденробер, Шахтёр', 'Шахтёр']:
        assert skill(enc(other)) is None
    for level in ['low', 'medium', 'high', 'highest']:
        prefix = 'Your bookkeeper has done enough work to attain '
        assert table[prefix]+table[level+' precision']+'.' == ui[prefix+level+' precision.']
    assert table['The stockpile records are ']+'42'+table['% updated toward the next precision level.'] == (
        'Повышение точности учёта запасов — 42%.')
    for word in ('Will do available tasks anywhere', 'Will only do assigned tasks'):
        assert table[word].lower() == table[word.lower()]
    assert table['This creature is assigned to a work detail.'] == 'Состоит в бригаде.'
    assert table['No work details'] == 'Нет бригад'
    assert table['acquiesced to the argument'] == 'согласился с доводами'
    assert table['an acquiescing nature'] == 'уступчивость'
    assert table['conspiracy to slow labor'] == table['Conspiracy to alow labor'].lower()
    for crime, result in {
        'the murder': 'убийстве', 'the theft': 'краже', 'the robbery': 'ограблении',
        'the kidnapping': 'похищении', 'the crime': 'преступлении',
        'multiple crimes': 'нескольких преступлениях',
        'the conspiracy to slow labor': 'сговоре с целью замедлить работы',
        'the job order violation': 'невыполнении задания',
        'the production order violation': 'невыполнении указа о производстве',
        'the export prohibition violation': 'нарушении запрета на вывоз',
    }.items():
        assert table['Subject confessed to ']+table[crime] == 'Получено признание в '+result
    for verb, obj, phrase in [
        ('Made', ' flattering remarks in order to elicit information.', 'Прибегнул к лести'),
        ('Attempted to make', ' intimidating remarks in order to elicit information.', 'Попытался прибегнуть к угрозам'),
        ('Built', ' rapport in order to elicit information.', 'Установил доверительные отношения'),
        ('Attempted to misrepresent', ' facts surrounding case in order to elicit information.',
         'Попытался исказить обстоятельства дела'),
    ]:
        assert table[verb]+table[obj] == phrase+', чтобы получить сведения.'
    purpose = table[' in order to elicit information.']
    for belief, phrase in [('the law', 'долге соблюдать закон'), ('cooperation', 'пользе сотрудничества'),
                           ('the truth', 'ценности правды'), ('harmony', 'важности согласия')]:
        assert table['Appealed']+table[" to subject's "]+table['belief in '+belief]+purpose == (
            'Напомнил допрашиваемому о '+phrase+' в надежде получить сведения.')
    assert table['Attempted to appeal']+table[' to shared worship of ']+'Атос'+purpose == (
        'Попытался напомнить об общем божестве по имени Атос в надежде получить сведения.')
    print('Work details, bookkeeping, ten confession variants and interrogation fragments OK')


def check(trial):
    folder = W/'screens'/trial
    status = read(folder/'status.txt')
    assert status.rstrip().endswith('test finished') and 'ERROR' not in status, trial
    log = (folder/'stderr.log').read_text('utf8', errors='replace')
    assert not re.search(r'stack traceback|ru-view: |ru-local: ', log), trial
    w = int(read(folder/'labor.txt').split()[0])
    assert w in (160, 192)

    def lines(name, focus):
        header, *lst = read(folder/(name+'.txt')).splitlines()
        assert focus in header, (name, header)
        return [s.ljust(w) for s in lst]

    previous = trial in ('fortLaborP8', 'fortLaborWideP8', 'fortLaborN2', 'fortLaborWideN2')
    work_animals = ('Нет ни закреплённых, ни свободных рабочих животных' if previous
                    else 'Нет ни закреплённых, ни доступных рабочих животных')
    anywhere = ('Берётся за любые доступные задания' if previous
                else 'Работает везде, где есть доступные задания')
    for page, focus, empty in (
        ('unitLabor', 'WorkDetails', ''), ('assignedOnly', 'WorkDetails', ''),
        ('unitWorkshop', 'Workshops', 'Нет закреплённых мастерских'),
        ('unitLocations', 'Locations', 'Нет обязанностей в заведениях'),
        ('unitAnimals', 'WorkAnimals', work_animals),
        ('allWork', 'WorkAnimals', work_animals),
    ):
        view = lines(page, 'UNIT/Labor/'+focus)
        free = page in ('unitLabor', 'allWork')
        expected = anywhere if free else 'Выполняет только порученные задания'
        assert view[20][w-89:w-39].strip() == expected, view[20]
        if empty:
            assert view[23][w-99:w-39].strip() == empty, view[23]
    expected_skills = {
        'labor': 'Горное дело — ур. 5', 'labor0': 'Рубка леса — ур. 3',
        'labor2': 'Земледелие — ур. 5', 'labor3': 'Рыбалка — ур. 5',
        'labor5': 'Тёска камня — ур. 2', 'labor6': 'Гравировка — ур. 1',
    }
    staff = set()
    for page in ['labor']+['labor'+str(i) for i in range(10)]+['customLabor']:
        view = lines(page, 'LABOR/WORK_DETAILS/Default')
        current = {row[42:72].strip() for row in view[22:43:3]}
        if not staff:
            staff = current
        assert current == staff and len(staff) == 7, (page, current)
        assert any('Мастер по дереву' in row for row in view)
        assert all('Мастер По' not in row and not re.search(', [А-ЯЁ]', row[42:72]) for row in view[22:43:3])
        if page in expected_skills:
            skills = [s[73:94].strip() for s in view[22:43:3] if s[73:94].strip()]
            assert skills == [expected_skills[page]], (page, skills)
    edit = lines('editDetails', 'LABOR/WORK_DETAILS/Details')
    assert edit[38][40:].strip() == 'Охота и уход за животными'
    assert edit[50][41:].strip() == 'Препарирование мелких животных'
    assert 'Кормление больных и заключённых' in lines('chores', 'STANDING_ORDERS/CHORES')[17]
    officials = lines('bookChosen', 'ADMINISTRATORS/Default')
    assert 'Ниш Асдугузол' in officials[33] and 'мастер по дереву' in ' '.join(officials[33:35]).lower()
    assert 'управленцы ведут дела крепости' in officials[9].lower()
    assert '0 из 1' in lines('guard', 'JUSTICE/FORTRESS_GUARD')[10]
    for name, tab in [('justice', 'OPEN_CASES'), ('unsolved', 'COLD_CASES'), ('closedCases', 'CLOSED_CASES'),
                      ('convicted', 'CONVICTS'), ('intelligence', '')]:
        lines(name, 'JUSTICE'+('/'+tab if tab else ''))
    print(f'{trial}: {w} columns, six Labor views, 12 work details, seven citizens, six skills, officials and justice tabs OK')
    return w


if __name__ == '__main__':
    dictionary_checks()
    widths = {check(trial) for trial in sys.argv[1:]}
    if len(sys.argv) > 2:
        assert widths == {160, 192}

"""Shared UI and adventure messages as seen by the player, in the DF font."""
from history_rows import glob_pages
import re
import sys

from common import BUILD, W, digest, enc, dec, intext, read, rows
from screens import verify_finished, verify_overlay
from test_grammar import lua_init


# Inject only on the headless QA copy. The two projectile messages reproduce
# archived projectile reports (combatUIRange06 and combatUIRange07).
JOURNAL = {
    'There is a strong breeze blowing from the west.': 'С запада дует свежий ветер.',
    'The sun is setting to the west.': 'Солнце садится на западе.',
    'Здесь находится свежий ветер дует с Запад.': 'С запада дует свежий ветер.',
    'Солнце садится на Запад.': 'Солнце садится на западе.',
    'The cackling fades away.': 'Хихиканье затихает.',
    'It is cool.': 'Прохладно.',
    'You see fresh wolf tracks in the snow.': 'Вы видите на снегу свежие следы волка.',
    'You walk through the shallow water.': 'Вы идёте по мелководью.',
    'You hear distant footsteps to the west.': 'Вдалеке на западе слышны шаги.',
    'The farmer says: Hello. Who are you?': 'Фермер: Здравствуйте. Кто вы?',
    'You say: Can you tell me the way to the fortress?': 'Вы: Подскажете, как добраться до крепости?',
    'The goblin shouts: Help!': 'Гоблин кричит: Помогите!',
    'You take the iron flask and she gives it to him.': 'Вы берёте железную флягу, и она отдаёт её ему.',
    'You speak to me and everyone.': 'Вы обращаетесь ко мне и ко всем.',
    'You punch the goblin in the head with your right fist!': 'Вы бьёте гоблина правым кулаком в голову!',
    'The goblin grabs you by the left wrist, but you break free.':
        'Гоблин хватает вас за левое запястье, но вы вырываетесь.',
    'You block the attack with your iron shield!': 'Вы блокируете удар железным щитом!',
    "The goblin is unable to break the grip of the dwarf's right hand on the goblin's left wrist!":
        'Гоблин не может вырваться. Дварф правой рукой держит гоблина за левое запястье!',
    'The генерал Зулбан Кибурмим jumps away from The spinning железо боевой молот!':
        'Генерал (Зулбан Кибурмим) отпрыгивает от вращающегося железного боевого молота!',
    'The генерал Зулбан Кибурмим jumps away from The spinning железо копьё!':
        'Генерал (Зулбан Кибурмим) отпрыгивает от вращающегося железного копья!',
    'You see a wolf to the north.': 'Вы видите волка на севере.',
    'You hear a noise to the north.': 'Вы слышите шум на севере.',
    'You climb up the oak tree.': 'Вы забираетесь на дуб.',
    'You walk through the snow.': 'Вы идёте по снегу.',
    'A слабый left foot отпечаток на грязь здесь.': 'Здесь в грязи едва заметный отпечаток левой ступни.',
    'Солнце низко на восточный небо едва заметна за облаками.':
        'Солнце низко на востоке и едва видно за облаками.',
    'You feel too watched to build a fire.': 'Под чужими взглядами вы не можете развести костёр.',
    "You don't feel safe enough to build a fire.": 'Здесь слишком опасно, чтобы развести костёр.',
    'You take the iron flask and look at it.': 'Вы берёте железную флягу и смотрите на неё.',
    'You take a snowball, throw it at him and dodge.': 'Вы берёте снежок, бросаете в него и уклоняетесь.',
}


OBSERVATIONS = {
    'You take 2 iron arrows and 5 steel bolts.': 'Вы берёте 2 железные стрелы и 5 стальных болтов.',
    'You pull off the strawberries and put them in your pack.': 'Вы срываете клубнику и кладёте её в рюкзак.',
    'You see the apple tree.': 'Вы видите яблоню.',
    'You see the apple.': 'Вы видите яблоко.',
    'You see tracks.': 'Вы видите следы.',
    'You see the *iron sword*.': 'Вы видите *железный меч*.',
    'You see the raven hatchling.': 'Вы видите детёныша чёрного ворона.',
    'You see a blueberry bush.': 'Вы видите куст голубики.',
    'The goblin loses hold of the *iron sword*!': 'Гоблин выпускает из рук *железный меч*!',
    'You lose hold of the {iron spear}!': 'Вы выпускаете из рук {железное копьё}!',
    'The goblin loses hold of the медь щит!': 'Гоблин выпускает из рук медный щит!',
    'Вы слышите, как помол.': 'Вы слышите скрежет.',
    'Вы чувствуете запах дым.': 'Вы чувствуете запах дыма.',
    'Ясень падает с неба.': 'С неба сыплется пепел.',
    'Путь через вода': 'Путь через воду',
    'Вы не можете отдых потому что вы тонете.': 'Вы тонете и не можете отдохнуть.',
    'You feel too watched to compose.': 'Под чужими взглядами вы не можете сочинять.',
    "You don't feel safe enough to write.": 'Здесь слишком опасно, чтобы писать.',
    'Вы will wait, staying awake for eight час.': 'Вы проведёте 8 часов без сна.',
    'Вы will sleep as necessary for eight час.': 'Вы отдохнёте 8 часов и поспите, если понадобится.',
}


def native_messages():
    from test_114_world import NATIVE_OBSERVATIONS
    result = dict(NATIVE_OBSERVATIONS)
    result.update({
        'You see Smooth Microcline Floor.': 'Вы видите гладкий микроклиновый пол.',
        'You see Сырой камень стена.': 'Вы видите сырую каменную стену.',
        'Я не может ухватиться за опору.': 'Я не могу ухватиться за опору.',
        'Вы не может ухватиться за опору.': 'Вы не можете ухватиться за опору.',
        'Дварф 1 теряет захват железо болты [13].': 'Дварф 1 выпускает из рук железные болты [13].',
        # Test world 20701, reaction MAKE_ENT9 INP1_HEAD. Instrument names
        # and the available parts differ between the fortress and adventure.
        'Урист, Carpenter cancels Изготовить: head керол: Needs leather.':
            'Плотник Урист отменяет задание «Изготовить мембрану для "керол"». Нужна кожа.',
        'I must take my leave.': 'Мне пора идти.',
        'I agree to submit to your request.': 'Хорошо, я исполню вашу просьбу.',
        'Come see me in the market sometime.': 'Загляните как-нибудь ко мне на рынок.',
        'Calm yourself!': 'Успокойтесь!',
        'I would prefer to be indoors.': 'Мне бы лучше побыть в помещении.',
    })
    return result


def native_previews(lua, tr):
    from test_114_world import preview_factory
    preview = preview_factory(lua)
    examples = [*native_messages().items(), *action_messages().items(),
                *travel_messages().items(), *impact_messages().items()]
    for i, (src, expected) in enumerate(examples, 500):
        for kind in (b'upper', b'journal'):
            data = preview(enc(src), i)
            data[0][b'str'] = b''
            tr[b'previews'](data, kind)
            assert data[0][b'parent'][b'text'] == enc(src) and data[0][b'parent'][b'id'] == i
            actual = dec(data[0][b'str'])
            assert actual == expected, (src, kind, actual, expected)
    print('Preview rows regenerated from intact parent texts in both lists')


def handlers_check(g, tr):
    # A two-argument declension and a pair of forms for an English role
    # must remain distinct when every module has been loaded.
    assert g[b'creature_form'](enc('дварф'), 2) == enc('дварфа')
    assert g[b'creature_form'](enc('собака'), 2) == enc('собаки')
    forms = g[b'legend_creature_forms']
    assert forms(b'crypt stalker') == (enc('охотник из склепа'), enc('охотника из склепа'))
    assert forms(b'UnknownMod') is None
    probes = (
        ('route_topic', 'Ask for directions to the fortress', 'Как добраться до крепости?'),
        ('road_speaker', 'The farmer', 'фермер'),
        ('road_speech', 'Can you tell me the way to the fortress?', 'Подскажете, как добраться до крепости?'),
        ('field_event', 'There is a strong breeze blowing from the west.', 'С запада дует свежий ветер.'),
        ('field_tile', 'an oak tree', 'дуб'),
    )
    for key, source, expected in probes:
        fn = g[enc(key)]
        assert fn(enc(source)) == enc(expected), key
        assert fn(b'UnknownMod from elsewhere') is None, key
    assert dec(tr[b'topic'](b'Ask for directions to the fortress', 77)) == 'Как добраться до крепости?'
    assert dec(tr[b'near_action'](b'Move to an oak tree (NE)', 54)) == 'Перейти к дубу (Северо-восток)'
    native = native_messages()
    for source, expected in (*JOURNAL.items(), *OBSERVATIONS.items(), *native.items()):
        actual = dec(tr[b'announcement'](enc(source), False))
        assert actual == expected, (source, actual, expected)
    print('Five handlers and', len(JOURNAL)+len(OBSERVATIONS)+len(native), 'adventure messages OK')


def live(tag):
    tag, _, baseline = tag.partition(':')
    folder = W/'screens'/tag
    verify_finished(folder)
    verify_overlay(folder)
    if baseline:
        return bindings(folder, W/'screens'/baseline)
    if (folder/'retire.txt').exists():
        return pause_menu(folder)
    injected = [line.split('\t')[2] for line in read(folder/'replay.txt').splitlines()]
    plan = (folder/'plan.txt').read_text('ascii')
    if 'samples native114 ' in plan:
        samples = native_messages()
        if tag in ('native114BS', 'native114BW'):
            from test_114_world import recorded_native
            samples = recorded_native(samples.items())
    elif 'samples action114 ' in plan:
        samples = action_messages()
    elif 'samples travel114 ' in plan:
        samples = travel_messages()
    elif 'samples impact114 ' in plan:
        samples = impact_messages()
    else:
        samples = OBSERVATIONS if 'samples observe114 ' in plan else JOURNAL
    # These archived screens predate the restoration of projectile spin.
    # Only the screen comparison uses their original captions.
    if tag in ('shared114CS', 'shared114CW', 'shared114DS', 'shared114DW', 'impact114AS', 'impact114AW'):
        recorded = {
            'The генерал Зулбан Кибурмим jumps away from The spinning железо боевой молот!':
                'Генерал (Зулбан Кибурмим) отпрыгивает, уклоняясь от железного боевого молота!',
            'The генерал Зулбан Кибурмим jumps away from The spinning железо копьё!':
                'Генерал (Зулбан Кибурмим) отпрыгивает, уклоняясь от железного копья!',
            'The goblin прыгает прочь от the spinning iron dagger!':
                'Гоблин отпрыгивает, уклоняясь от железного кинжала!',
        }
        samples = {key: recorded.get(key, value) for key, value in samples.items()}
    expected = list(samples.items())
    if tag in ('shared114CS', 'shared114CW'):
        expected = expected[:20]
    assert injected == [key for key, _ in expected]
    log = read(folder/'log.txt').splitlines()
    assert log[0].endswith('dungeonmode/Announcements')
    records = [line.split('\t') for line in read(folder/'sharedLog.txt').splitlines()]
    parents = {}
    for stage, group, _, ident, source, preview in records:
        if stage == 'journal' and group == '2' and source in samples:
            original, lines = parents.setdefault(ident, (source, []))
            assert source == original
            lines.append(preview.strip())
    pairs = [(source, ' '.join(filter(None, lines))) for source, lines in parents.values()]
    assert pairs == expected, (tag, pairs)
    visible = [s.strip() for s in log[1:] if s.strip() in samples.values()]
    expected_lines = [value for _, value in expected]
    assert visible == expected_lines, (tag, set(expected_lines)-set(visible))
    assert all(raw not in '\n'.join(log) for raw in samples)
    print(tag, log[0], len(pairs), 'parent texts, previews and screen rows verified')


def bindings(folder, baseline):
    from test_fort_controls import check_keys
    check_keys(folder, None)
    changed = []
    for kind in ('fort', 'build'):
        keys = kind + 'Keys.txt'
        assert (folder/keys).read_bytes() == (baseline/keys).read_bytes()
        for path in folder.glob(kind+'[0-9]*.txt'):
            old, new = (read(root/path.name).splitlines() for root in (baseline, folder))
            assert new[0] == old[0]
            for i in range(8, int(new[0].split()[2])-4, 3):
                if new[i][81:] != old[i][81:]:
                    assert '    Space ' in old[i][81:]
                    assert new[i][81:] == old[i][81:].replace('    Space ', '    Пробел')
                    changed.append((path.name, i))
    assert changed == [('fort0.txt', 11)], changed
    print(folder.name, '203 bindings unchanged, Space caption localized')


def pause_menu(folder):
    def panel(stem):
        head, *rows = read(folder/(stem+'.txt')).splitlines()
        assert head.endswith(('dwarfmode/Options', 'dungeonmode/Options')), (folder.name, stem, head)
        return [s.strip() for s in rows[20:46] if s.strip()]
    main = panel('options')
    fort = main[0] == 'Dwarf Fortress'
    assert fort or main[0] == 'Dwarf Fortress — Приключения', main
    assert main[1:3] == ['Сохранить и выйти в главное меню', 'Сохранить и продолжить']
    assert main[-3:] == ['Выйти без сохранения', 'Настройки', 'Вернуться в игру']
    retire = (['Верните крепость под своё управление,', 'чтобы продолжить здесь игру.'] if fort
              else ['Чтобы снова управлять этим героем,', 'верните его в игру или примите в отряд.'])
    if not fort and folder.parent.name == 'screens' and panel('retire')[1:2] == ['Чтобы снова играть за этого героя,']:
        retire = ['Чтобы снова играть за этого героя,', 'верните его в строй или возьмите в отряд.']
    cases = {
        'retire': ['Отойти от дел? Мир сохранится.', *retire],
        'leave': ['Выйти без сохранения?', 'Все изменения с момента последнего',
                  'сохранения будут потеряны.'],
        'saving': ['Как назвать это сохранение?', 'Игра не перезапишет его. Удалить',
                   'сохранение можно в меню загрузки.'],
    }
    if fort:
        cases['abandon'] = ['Бросить крепость? Она останется в мире.', 'Позже её придётся занять заново,',
                            'чтобы продолжить здесь игру.']
    for stem, expected in cases.items():
        actual = panel(stem)
        assert actual[:3] == expected and actual[-1].endswith('Отмена'), (stem, actual)
        assert panel('back'+stem) == main, stem
    print(folder.name, len(cases), 'pause dialogs and cancellations OK')


def legend_visits(version='A'):
    # Word order and page-local indices can change when DF generates a new
    # page. The type and ID of every target, with multiplicity, must survive.
    from collections import Counter

    def targets(path, current=False):
        labels = {}
        visible = set()
        for line in read(path).split('\n')[1:]:
            r = line.split('\t', 8)
            if len(r) != 9:
                continue
            if current:
                assert not any(c.isascii() and c.isalpha() for c in r[-1]), (path, r[-1])
            if r[5] == '-1':
                continue
            link = tuple(r[5:8])
            labels.setdefault(link, []).append(r[8].strip())
            if r[8].strip():
                visible.add(link)
        if current:
            assert visible == labels.keys(), (path, labels.keys()-visible)
        return Counter(key[1:] for key in labels)

    pages = links = 0
    for num, region, year in ((1, 20816, 30), (3, 20832, 65), (4, 20833, 80)):
        old = W/'screens'/f'tryWorldBook{num}'
        folder = W/'screens'/f'legend114World{num}{version}'
        verify_finished(folder)
        verify_overlay(folder)
        assert f'verified region{region} year {year} ' in read(folder/'status.txt')
        for frame in sorted(glob_pages(folder, 'lex[1-9]p*.txt')):
            expected = targets(old/frame.name)
            actual = targets(frame, True)
            assert expected == actual, (frame, expected-actual, actual-expected)
            pages += 1
            links += sum(actual.values())
            if frame.name == 'lex8p0.txt' and num in (3, 4):
                site, count = ('9', 15) if num == 3 else ('3', 14)
                assert actual['1', site] == count
        if num == 4:
            listing = read(folder/'L2at85i85.txt')
            assert 'Тёмная крепость' in listing and 'Тёмные ямы' in listing
    assert (pages, links) == (52, 6597), (pages, links)
    print('Three reloaded worlds:', pages, 'pages,', links, 'visible links with original targets')


def injury_reports(tr):
    for source, expected, compact in (
        ('Его forehead is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
        ('Его лоб is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
        ('Your right arm has a compound fracture.', 'У вас открытый перелом правой руки.',
         'Открытый перелом правой руки.'),
        ('Её левые истинные рёбра have compound fractures.', 'У неё открытые переломы левых истинных рёбер.',
         'Открытые переломы левых истинных рёбер.'),
        ('You fail to grab the oak trunk!', 'Вам не удаётся ухватиться за ствол дуба!', None),
        ('You grab the oak branch.', 'Вы хватаетесь за ветку дуба.', None),
        ('The wolves are caught in a pool of lava!', 'Волки попадают в лужу лавы!', None),
        ('The wolves are caught in a cloud of flames!', 'Волки оказываются в облаке пламени!', None),
        ('The wolves are caught in a burst of steam!', 'Волки попадают под струю пара!', None),
        ('The wolves are caught in dragonfire!', 'Волки попадают под струю драконьего пламени!', None),
        ('The foxes are freezing to death!', 'Лисы замерзают насмерть!', None),
        ('The wolves are burning alive!', 'Волки сгорают заживо!', None),
    ):
        for key, args, value in ((b'translate_report', (), expected), (b'announcement', (False,), expected),
                                 (b'announcement', (True,), compact or expected)):
            result = dec(tr[key](enc(source), *args) or b'')
            assert result == value, (source, key, args, result, value)
    for source in ('Его журнал is missing.', 'Your expedition has a new leader.',
                   'Его лоб уже зажил.', 'My Journey III is released.'):
        assert not tr[b'translate_report'](enc(source)), source
    print('Injuries, terrain and animals: 36 reports and announcements, 4 preserved controls')


def item_redraws(tag, width):
    folder = W/'screens'/tag
    verify_finished(folder)
    verify_overlay(folder)
    cards = [s.split('\t') for s in read(folder/'itemPeople.txt').split('\n') if s.startswith('cardd')]
    traces = [s.split('\t') for s in read(folder/'itemTail.txt').split('\n') if s]
    lines = ['Это платье из шёлка гигантского пещерного паука. На', 'поверхности капли воды.']
    assert len(cards) == len(traces) == 105
    for i, (card, trace) in enumerate(zip(cards, traces)):
        frame = f'cardd{i}'
        assert card[:3] == [frame, '58', '831']
        header, *grid = read(folder/(frame + '.txt')).split('\n')
        assert header.endswith('dwarfmode/ViewSheets/ITEM') and int(header.split()[0]) == width
        assert trace[:3] == [frame, '58', str(width)] and ' It is ' in trace[6]
        # Check both the screen dump and the raw cells, including the old trailing "It".
        assert [row[width-96:].strip() for row in grid[10:12]] == lines, (tag, frame)
        raw = [dec(bytes.fromhex(t)).replace('\x00', ' ').strip() for t in trace[-3:]]
        assert raw == lines + [''], (tag, frame, raw)
    print(tag, len(cards), 'redraws with object 58 and owner 831, clean row endings')


STORY_PROBES = (
    ('theatre1', '1727'), ('theatreBig1', '5467'), ('theatreBig2', '3096'),
    ('theatre114Big1D', '16580'), ('theatre114Big2D', '18839'), ('theatre114Big2D', '14107'),
    ('theatre114Big2F', '14562'), ('theatre114Big2F', '9771'), ('theatre114Big2F', '1135'),
    ('theatre114Big2F', '9073'),
)


def probe_inputs():
    for tag, eid in STORY_PROBES:
        f = W/'screens'/tag/'performList.txt'
        lines = [line.split('\t') for line in read(f).split('\n') if line]
        titles = {r[4] for r in lines if len(r) == 7 and r[2] == '12' and r[3] == eid}
        assert len(titles) == 1, (tag, eid, len(titles))
        title = titles.pop()
        assert re.search('[a-zA-Z]', title)
        yield eid, title
    # Reconstructed from the intact long titles on theatre114Big2F/sites0p0.
    actor = 'the эттин Атифи Храброслухова — Стихи Лицедейства'
    yield '2654', (f'The theft of приготовленная почка капибары from Оклеветанный Ползун by {actor} '
                   'during The Rampage in Оклеветанный Ползун in the early summer of 19')
    yield '4648', f"The эльф Йемени Омароклинов's confrontation of {actor}"


def controls_check(tag, tr, width):
    folder = W/'screens'/tag
    verify_finished(folder)
    verify_overlay(folder)
    def table(name):
        return [line.split('\t') for line in read(folder/name).split('\n') if line]

    controls = table('controlSources.txt')
    saved = table('controlResult.txt')
    sources = list(probe_inputs())
    assert len(controls) == len(sources) == 12
    originals = {int(r[1]): r[3] for r in table('original.txt') if len(r) == 7 and r[0] == 'before' and r[2] == '12'}
    assert len(originals) >= 12
    terms = {'1727': 'кольцо из раковины луноулитки', '5467': 'статуэтку из раковины улитки',
             '3096': 'корону из панциря прудовой черепахи', '2654': 'приготовленную почку капибары',
             '4648': 'Йемени Омароклинов и Атифи Храброслухова'}
    for frame in ('injected', 'replay'):
        header, *grid = read(folder/(frame + '.txt')).split('\n')
        items = {int(r[1]): r for r in saved if len(r) == 7 and r[0] == frame}
        assert header.endswith('dungeonmode/Perform') and int(header.split()[0]) == width
        assert originals == {j: r[3] for j, r in items.items()}
        for i, (label, archived) in enumerate(sources):
            assert controls[i] == [str(i), label, originals[i], archived]
            actual = items[i]
            full = dec(tr[b'event_title'](enc(archived)))
            caption = actual[5]
            assert full == actual[4] and not re.search('[a-zA-Z]', full+caption), (tag, label, full, actual[4])
            assert len(caption) <= 85 and not caption.endswith('...'), (tag, label, caption)
            assert caption in {dec(tr[b'event_short'](enc(archived), cap)) for cap in (78, 85)}, (label, caption)
            if label in terms:
                assert terms[label] in caption, (label, caption)
            row = grid[19+3*i].strip(' ')
            assert row == chr(97+i) + ' ' + caption, (tag, frame, label, row, caption)
        print(tag, frame, len(sources), 'IDs retained, complete captions visible')


def story_glyphs(tag):
    folder = W/'screens'/tag
    verify_finished(folder)
    verify_overlay(folder)
    rows = {}
    for line in read(folder/'eventPages.txt').split('\n'):
        if not line:
            continue
        page, pos, kind, event, full, caption, _ = line.split('\t')
        if '\x0b' in caption or '\x0c' in caption:
            key = page, pos, event
            assert key not in rows and kind == '12'
            rows[key] = caption
    observed = {}
    for raw in (folder/'eventGlyphs.txt').read_text('ascii').splitlines():
        page, pos, event, x, y, data = raw.split('\t')
        key = page, pos, event
        assert key not in observed and key in rows
        cells = bytes.fromhex(data)
        assert len(cells) == 80 and cells[:1] == bytes([97+int(pos)])
        assert int(x) == 35 and int(y) == 19 + 3*int(pos)
        caption = rows[key]
        frame = read(folder/(page+'.txt')).split('\n')[int(y)+1]
        assert frame[int(x)+2:].rstrip(' ') == caption.replace('\x0b', ' ').replace('\x0c', ' ').rstrip(' ')
        assert cells[2:2+len(caption)] == enc(caption), (key, cells, caption)
        observed[key] = caption
    assert rows == observed and {'2412', '2444'} <= {k[2] for k in rows}
    print('DF male/female markers in performance captions:', len(observed))


def original_patron(tr):
    # A new character may have no patron. Exercise the original choice and
    # its stable search terms even in a run where the item is absent.
    folder = W/'screens/playTalk114S'
    assert 'Ваше божество' in read(folder/'hero.txt')
    name = 'Устут Оградопоискова — Защищённая Цитадель Щитов'
    shown = 'Спросить о '+name
    label = 'Узнать, чем славится '+name
    seen = []
    for line in read(folder/'choiceDataMeta.txt').split('\n'):
        row = line.split('\t')
        if len(row) == 9 and row[8] == shown:
            assert row[3:6] == ['170', '30', '-1']
            for value in (shown, label):
                result, hint = tr[b'choice_option'](enc(value), 170, 30, -1)
                assert dec(result) == label and dec(hint) == 'репутация, имя, слава'
            seen.append(row[0])
    assert 'ask' in seen and 'rep62' in seen
    print('Archived patron choice: full name, epithet, repeated translation and hint OK')


def original_tasks():
    old, new = [W/'screens'/name for name in ('floraUIReportTasks2', 'flora114ReportsA')]
    changes = {'Нужны паутина.': 'Нужна паутина.', 'Нужны оружие.': 'Нужно оружие.'}
    for folder in (old, new):
        verify_finished(folder)
        verify_overlay(folder)
    count = 0
    for n in range(29):
        file = f'sent{n}.txt'
        assert (old/file).read_bytes() == (new/file).read_bytes()
        count += len(read(new/file).splitlines())
    assert count == 425
    for frame in ['groupAll', 'repeatWin'] + [f'msg{i}' for i in range(29)]:
        before = read(old/(frame+'.txt'))
        for src, dst in changes.items():
            if frame in ('groupAll', 'repeatWin'):
                assert before.count(src) == 1
            before = before.replace(src, dst)
        assert before == read(new/(frame+'.txt')), frame
    print('425 identical inputs, 29 frames and two grouped views: only webs and weapons changed')


def original_arena(tr):
    """Keep the original 37 entries as well as running a new combat log."""
    from test_hd_combat import ARCHIVED_ARENA
    from test_reportview import groupq, normalized
    folder = W/'screens/tryArena18'
    verify_finished(folder)
    verify_overlay(folder)
    copies = [groupq(folder/f'u{i}.txt') for i in range(1, 6)]
    assert len(copies[0]) == 37 and all(c == copies[0] for c in copies)
    changes = []
    for ident, raw, parts in copies[0]:
        previous = normalized(' '.join(parts))
        current = normalized(dec(tr[b'translate_report'](enc(raw)) or enc(raw)))
        if current != previous:
            changes.append((ident, raw, previous, current))
    # P13-L210 changed the hip label in new worlds. The recorded parent
    # and its five on-screen copies must still contain the original spelling.
    hip = 'Сила удара сгибает правый бедренный сустав, ушибая the мышца and ушибая the мышца!'
    sources = {
        47: hip,
        46: 'Артерия has been opened by the attack and сухожилие has been разорвана!',
        36: 'Сила удара тянет левое колено!',
        33: 'Сила удара тянет левое запястье, разрывая на части the мышца and bruising the кость '
            'and разрывая на части the мышца and bruising the кость!',
        32: 'Множество нервов have been severed, связка has been разорвана and сухожилие has been разорвана!',
        19: 'Дварф 1 теряет захват железо болты [13].',
    }
    assert changes == [(str(k), raw, *ARCHIVED_ARENA[k]) for k, raw in sources.items()], changes
    updated = ARCHIVED_ARENA[47][1]
    new_parent = hip.replace('бедренный сустав', 'тазобедренный сустав')
    assert dec(tr[b'translate_report'](enc(new_parent)) or b'') == updated
    print('tryArena18: 37 archived reports, 5 identical views, hip and bolt corrections verified')


def original_coin(g, tr):
    """Keep the original gold design even when a new adventurer gets a different one."""
    from test_coin_cards import panel, wrap
    folder = W/'screens'/'playCoinWideN3'
    verify_finished(folder)
    verify_overlay(folder)
    data = [row.split('\t') for row in read(folder/'coinlines.txt').splitlines() if row]
    assert [row[0] for row in data] == ['bag', 'flask', 'water', 'gold', 'silver']
    gold = panel(folder, 'gold')
    for tag, _, _, raw, _ in data:
        old = panel(folder, tag)[1]
        rendered = tr[b'item_desc'](enc(raw))
        if isinstance(rendered, tuple):
            rendered = rendered[0]
        current = (wrap(g, dec(rendered)) + [''] * 8)[:8]
        changes = [(x, y) for x, y in zip(old, current) if x != y]
        if tag == 'gold':
            assert changes == [('Яркие Пауки отклоняет мирное предложение Праведного',
                                'Яркие Пауки отклоняют мирное предложение Праведного')], changes
        else:
            assert not changes, (tag, changes)
    frames = [row.split('\t') for row in read(folder/'cardmemory.txt').splitlines() if row]
    assert len(frames) == 120 and {r[2] for r in frames} == {'0', '54'}
    for i, row in enumerate(frames):
        assert row[0] == 'card'+str(i) and row[1] == data[3][1] and row[3] == data[3][3]
        assert panel(folder, row[0]) == gold, i
    print('playCoinWideN3: 120 archived frames, one plural correction in the new rendering')
    for size in ('S', 'W'):
        def proof(stem):
            root = W/'screens'/(stem+size)
            verify_finished(root)
            verify_overlay(root)
            return [r.split('\t') for r in read(root/'coinproof.txt').splitlines() if r][1:-1]
        old, new = proof('playMintUnified110'), proof('playMint114A')
        assert len(old) == len(new) == 69
        assert [r[2] for r in old] == [r[2] for r in new]
        changes = [(a[0], x, y) for a, b in zip(old, new)
                   for x, y in zip(a[-1].split('|'), b[-1].split('|'), strict=True) if x != y]
        assert changes == [('55', 'Яркие Пауки отклоняет мирное предложение Праведного',
                            'Яркие Пауки отклоняют мирное предложение Праведного')], changes
    print('Archived 69-card fixture: unchanged input, exactly one corrected row at both widths')


def settings(lua, tr):
    # Only the range in the numeric settings pane is a generated prompt.
    # The same sequence can be part of a name in another pane.
    def render(line, mode=2):
        screen = [b' ' * 160 for _ in range(66)]
        screen[14] = (b' ' * 6 + enc(line)).ljust(160)
        def text(x, y, length):
            return screen[y][x:x+length]
        def paint(x, y, old, new):
            assert text(x, y, len(old)) == old and len(new) == len(old)
            screen[y] = screen[y][:x] + new + screen[y][x+len(old):]
        state = lua.table()
        state[b'current_mode'] = mode
        for _ in range(2):
            tr[b'options_settings'](state, 160, 66, text, paint)
        return dec(screen[14][6:].rstrip())

    assert render('Допустимо от 1 to 100') == 'Допустимо от 1 до 100'
    assert render('Допустимо от -50 to -1') == 'Допустимо от -50 до -1'
    for line in ('Допустимо от 1 до 100', 'Допустимо от 1 to 100 extra', 'Road to Urist'):
        assert render(line) == line
    assert render('Допустимо от 1 to 100', 4) == 'Допустимо от 1 to 100'


def labels():
    ui = dict(rows('dictionary', BUILD))
    exe = dict(rows('exe_dict', BUILD))
    # 53.18 uses this prefix to write a directory, even with DFHack.
    # Restrict the localized spelling to text displayed by the UI.
    assert 'autosave ' not in exe, 'translated autosave folder prefix'
    assert ui['autosave '] == 'автосохранение '
    for n in range(1, 4):
        assert ui[f'autosave {n}'] == f'автосохранение {n}'
        assert f'autosave {n}' not in exe
    assert exe['Autosave'] == ui['Autosave'] == 'Автосохранение'
    assert ui.get('Press Enter') == 'Нажмите Enter', ui.get('Press Enter')
    assert ui['Shift+Numpad Enter'] == 'Shift+Enter (цифр.)'
    assert ui['Numpad Enter'] == 'Enter (цифр.)'
    for table in (ui, exe):
        assert table['Export XML'] == 'Экспорт XML'
        assert table['Dwarf Fortress'] == 'Dwarf Fortress'
        assert table['Welcome to Dwarf Fortress'] == 'Добро пожаловать в Dwarf Fortress'
    print('P6-01..04: numeric ranges, Enter, XML and product name OK')


def article_variants():
    for kind in ('dictionary', 'exe_dict'):
        table = dict(rows(kind, BUILD))
        for key, label in (
            ('mythical palace', 'мифический дворец'),
            ('restless haunt', 'неспокойный призрак'),
            ('forlorn haunt', 'несчастный призрак'),
            ('guildhall', 'зал гильдии'),
            ('grand guildhall', 'большой зал гильдии'),
            ('legendary quarreler', 'легендарный спорщик'),
            ('noted quarreler', 'признанный спорщик'),
            ('noted flatterer', 'признанный льстец'),
        ):
            assert table[key] == table['a '+key] == label, (kind, key, table[key], table['a '+key])
        for degree in ('known', 'rumored', 'infamous'):
            assert table[degree+' quarreler'].endswith(' спорщик')
        assert table['Quarreler'] == 'Спорщик'
    for label in ('guildhall', 'grand guildhall'):
        assert table[' '+label] == ' '+table[label]
    print('Shared building, ghost and reputation labels agree with and without articles')


def font():
    assert enc('«»—Ёёоп') == bytes([174, 175, 196, 242, 243, 244, 245])
    assert enc(dec(bytes(range(256)))) == bytes(range(256))
    sheet = BUILD/'data/art/curses_640x300.png'
    assert digest(sheet) == '262f218bf67ddc68e48c00191ac509c1d9cf30a2ed2d9808371b3132b2602001'
    count = size = 0
    for folder in (BUILD/'df-ru', BUILD/'df-ru/adaptation', BUILD/'hack/scripts'):
        for path in folder.iterdir():
            if not path.is_file() or not (intext(path) or path.suffix == '.tsv'):
                continue
            data = path.read_bytes()
            assert enc(dec(data)) == data and not data.startswith(bytes.fromhex('efbbbf')), path
            count += 1
            size += len(data)
    print('Game font: 256 codes, 7 substitutions,', count, 'files,', size, 'bytes OK')


def shared_functions(folder):
    # The two career wrappers retain and call the previous functions.
    # Other duplicates can silently replace rules for unrelated screens.
    owners = {}
    pattern = re.compile(r'^\s*(?:function\s+G\.(\w+)\s*\(|G\.(\w+)\s*=\s*function\s*\()')
    for path in sorted(folder.glob('*.lua')):
        for line_num, line in enumerate(path.read_text('utf8').split('\n'), 1):
            match = pattern.match(line)
            if match:
                name = match.group(1) or match.group(2)
                owners.setdefault(name, []).append((path.name, line_num))
    for name, places in owners.items():
        if len(places) == 1:
            continue
        if name in ('career', 'past_career') and [p for p, _ in places] == ['long_history.lua', 'wayfarer.lua']:
            continue
        raise AssertionError((f'G.{name}', places))
    print('Shared Lua functions checked:', len(owners))


def frozen_scripts():
    """Require one complete build mode, including filenames and exact bytes."""
    from localize import game_scripts
    built = {p: p.read_bytes() for folder in (BUILD/'df-ru/adaptation', BUILD/'hack/scripts')
             for p in folder.glob('*.lua')}
    standard = game_scripts()
    assert built and built.keys() == standard.keys(), built.keys() ^ standard.keys()
    if built != standard:
        compact = game_scripts(compact_lua=True)
        stale = [p for p, data in built.items() if data not in (standard[p], compact[p])]
        assert not stale, ('Lua files do not match the sources', stale)
        assert built == compact, 'Mixed standard and compact Lua files'
    print('Game-encoded modules match the source files:', len(built))


def frozen_sources():
    # This check is for a coherent snapshot or the final build. Other chats
    # can continue to test individual rules against a work in progress.
    shared_functions(W/'adaptation')
    frozen_scripts()
    for name in ('dictionary', 'exe_dict'):
        base = [key for key, _ in rows(name)]
        current = rows(name, BUILD)
        assert [k for k, _ in current[:len(base)]] == base, name
        added = current[len(base):]
        assert all(k and v for k, v in added)
        keys = {k for k, _ in added}
        assert len(keys) == len(added) and keys.isdisjoint(base)
        print(name, len(base), 'original keys and', len(added), 'additional keys OK')


def feelings(tr):
    # Both single-sentence reactions and the native personality fragments
    # occur in the character sheet. Do not match the same words in a name.
    reactions = {
        'I feel no terror.': 'Мне совсем не страшно.',
        'Why me?': 'Почему именно я?',
    }
    for kind in ('dictionary', 'exe_dict'):
        table = dict(rows(kind, BUILD))
        for key, expected in reactions.items():
            assert table.get(key) == expected, (kind, key, table.get(key))
            assert dec(tr[b'announcement'](enc(key))) == expected
    ui = dict(rows('dictionary', BUILD))
    for key, tail in (
        (' and really wants a drink', ' и очень хочет выпить'),
        (' and is starting to work slowly due to its scarcity', ' и без неё начинает работать медленнее'),
        (' and has gone without a drink for far, far too long', ' и уже слишком долго обходится без неё'),
    ):
        assert ui.get(key) == tail, (key, ui.get(key))
    base = ui[' needs alcohol to get through the working day']
    assert base == ' не может проработать и дня без выпивки'
    assert ui[" and can't even remember the last time "] == ' и уже не помнит, когда '
    assert ui[' had some'] == ' в последний раз выпивал'
    assert dec(tr[b'announcement'](enc('Urist Why me?')) or b'') == 'Urist Why me?'
    print('Two short reactions, three linked clauses and neighbouring fragments OK')


def mod_messages(ui, exe):
    module = 'my_mod_2'
    for table in (ui, exe):
        prefix = table['Mod identifier '] + module
        forbidden = " has characters that can't be used in filename."
        assert prefix + table[forbidden] == (
            'Идентификатор мода my_mod_2 содержит недопустимые для имени файла символы.')
        assert table['Identifier '] + 'TEST' + table[forbidden + '  Loading without these characters.'] == (
            'Идентификатор TEST содержит недопустимые для имени файла символы. При загрузке они будут пропущены.')
        for name in ('classic', 'vanilla'):
            key = f" skipped: identifier cannot start with '{name}'."
            assert table[key] == f' пропущен. Идентификатор не должен начинаться с «{name}».'
            assert ui[key.strip()] == table[key].strip()
        assert ui[forbidden.strip()] == table[forbidden].strip()
        for token in ('NUMERIC_VERSION', 'EARLIEST_COMPATIBLE_NUMERIC_VERSION'):
            text, = (v for k, v in table.items() if k.startswith(': ' + token + ' '))
            assert text.startswith(': ') and token in text and 'NUMERIC_VERSION' in text.replace('!', '').split()
            assert text.endswith('Сообщите об этом автору мода.')
        warning = table[': Unrecognized mod info token: '] + 'TEST_ID'
        note, = (v for k, v in table.items() if k.startswith('. This is usually cuased'))
        assert (warning + note).startswith(': неизвестный параметр в описании мода — TEST_ID. Обычно ')
        assert '«[», «]» или «:»' in note and 'raw-файлов' in note
        for kind, adj in (('installed', 'установленных'), ('uninstalled', 'неустановленных')):
            key = f'Two {kind} mods have the same id and numeric version: '
            text = table[key] + module + ' (2' + table[').  Using the first encountered: '] + 'mods/a'
            assert text == (f'У двух {adj} модов совпадают идентификатор и номер версии — '
                            'my_mod_2 (2). Будет использован первый найденный мод — mods/a')


def save_identifiers():
    ui, exe = (dict(rows(name, BUILD)) for name in ('dictionary', 'exe_dict'))
    def subset(table):
        return {k: v for k, v in table.items() if k.startswith('Load Game: Invalid ')}
    full = subset(ui)
    assert full == subset(exe) and len(full) == len(set(full.values())) == 39
    with_number = {k.split('Invalid ')[-1].partition(' ID Number')[0]
                   for k in full if k.endswith(', ')}
    assert with_number == {'Unit', 'Job', 'Building', 'Nemesis', 'Item', 'Artifact'}
    for key, text in full.items():
        assert text.startswith('Ошибка загрузки игры. Неверный ID '), key
        assert text.endswith(' — ') == key.endswith(', '), (key, text)
    assert full['Load Game: Invalid Item ID Number, '] + '128' == (
        'Ошибка загрузки игры. Неверный ID предмета — 128')
    assert full['Load Game: Invalid Hist Event ID Number'].endswith('ID исторического события')
    assert full['Load Game: Invalid Hist Event Collection ID Number'].endswith('ID группы исторических событий')
    key = ' has IS_NEMESIS flag, but no nemesis record found; save is corrupted.'
    assert exe[key] == ui[key] and ('Unit #17' + ui[key]).startswith('Unit #17 имеет флаг IS_NEMESIS,')
    assert ui[key].endswith('Сохранение повреждено.')
    print('Save identifiers: 39 kinds, six appended numbers and original IS_NEMESIS flag OK')


def unknown_labels():
    for layer in ('dictionary', 'exe_dict'):
        table = dict(rows(layer, BUILD))
        assert table['Unknown item'] == 'Неизвестный предмет'
        assert table.get('unknown item') == 'неизвестный предмет'
        assert table['unknown material'] == 'неизвестный материал'
        eating = table[' prefers to consume ']
        assert table['When possible, '] == 'По возможности '
        assert 'Урист' + table[' absolutely detests '] + 'паучих.' == 'Урист терпеть не может паучих.'
        for kind, text in zip(
                ('drink', 'liquid', 'seeds', 'leaves', 'meat', 'fish', 'plants', 'powder', 'cheese'),
                ('неизвестный напиток', 'неизвестную жидкость', 'неизвестные семена',
                 'неизвестные листья', 'неизвестное мясо', 'неизвестную рыбу',
                 'неизвестные растения', 'неизвестный порошок', 'неизвестный сыр'), strict=True):
            actual = table['When possible, '] + 'Урист' + eating + table['unknown ' + kind] + '.'
            assert actual == 'По возможности Урист предпочитает в пищу ' + text + '.', actual
    print('Preferences: 11 labels and three phrases in both layers')


def file_diagnostics():
    for layer in ('dictionary', 'exe_dict'):
        table = dict(rows(layer, BUILD))
        path = 'save/current/unit-56.dat'
        for action, phrase in (('saving', 'сохранении'), ('loading', 'загрузке')):
            message = 'Ошибка' + table[' while ' + action + ' unit chunk file '] + path
            assert message == f'Ошибка при {phrase} файла с данными о существах {path}'
        for prefix, suffix, text in (
                ('Outdated unit file ignored: ', path, 'Пропущен устаревший файл с данными о существах — '),
                ('Expected unit file missing or corrupted: ', path, 'Файл с данными о существах отсутствует или повреждён — '),
                ('Missing Interaction Definition: ', 'TEST_A', 'Нет описания взаимодействия — '),
                ('Missing Reaction Definition: ', 'TEST_B', 'Нет описания реакции — '),
                ('A world gen error from DF ', '53.18', 'Ошибка при создании мира в DF ')):
            assert table[prefix] + suffix == text + suffix
        assert table['Error generating objects'] == 'Ошибка при создании объектов'
    print('File diagnostics: 8 messages, version, paths and mod IDs preserved')


def system_messages():
    ui, exe = (dict(rows(name, BUILD)) for name in ('dictionary', 'exe_dict'))
    mod_messages(ui, exe)
    unknown_labels()
    file_diagnostics()
    for time, name in [('day', 'день'), ('night', 'ночь'), ('dawn', 'рассвет'), ('sunset', 'закат')]:
        line = exe['Seems a pleasant enough '] + exe[time] + exe[' out there.']
        assert line == f'Похоже, {name} сегодня на славу.', (time, line)
    for table in (ui, exe):
        for heading, short in zip(('N','NE','E','SE','S','SW','W','NW'),
                                  ('С','СВ','В','ЮВ','Ю','ЮЗ','З','СЗ')):
            assert table['/' + heading] == '/' + short
        assert table['An Ocean Wave'] == 'Океанская волна'
        assert table['Blood of the living (sensed)'] == 'Кровь живого существа (чутьё)'
        assert table['Structure (remembered)'] == 'Постройка (знакомая)'
        assert table['Attend Parley'] == 'Участвовать в переговорах'
        fullscreen = next(v for k, v in table.items() if k.startswith('Run in Fullscreen Mode?'))
        assert fullscreen.startswith('Запустить игру на весь экран?')
        assert ' data/init/init.txt.  ' in fullscreen and ' F11 ' in fullscreen
        assert table['Set to instrument with token '] + 'TEST_1' == 'Выбран инструмент с кодом TEST_1'
        assert table['Error loading instrument with def id '] + '42' == (
            'Ошибка загрузки музыкального инструмента с кодом типа 42')
        assert table['Error loading toy with def id '] + '7' + table[', setting to 0'] == (
            'Ошибка загрузки игрушки с кодом типа 7, сброс на 0')
        assert table['Error loading siege ammo with def id '] + '91' == (
            'Ошибка загрузки снаряда для осадной машины с кодом типа 91')
        definitions = [v for k, v in table.items() if k.startswith('Error loading ') and k.endswith(' with def id ')]
        assert len(set(definitions)) == 13 and all(v.endswith(' с кодом типа ') for v in definitions)
        regions = [v for k, v in table.items() if k.startswith('Feature layer ') and k.endswith('save corrupted?')]
        assert len(set(regions)) == 2 and all('Возможно, сохранение повреждено.' in v for v in regions)
        assert table['Gain possession'] == 'Завладеть'
        assert table['there was a procession'] == 'там прошло шествие'
        assert table['Attend Meeting'] + table[' (invalid location)'] == (
            'Присутствовать на встрече (неверно указано место)')
        assert table['Conduct Meeting'] + table[' (invalid order)'] == 'Провести встречу (неверный приказ)'
        assert table['Return Treasure'] == 'Вернуть сокровище'
        assert table['bad conversion'] == 'ошибка преобразования'
        assert table['Save failed: '] + 'Z_DATA_ERROR' == 'Ошибка сохранения — Z_DATA_ERROR'
        assert table[' Unknown error code '] + '17' == ' Неизвестный код ошибки — 17'
        assert table['Could not make mods folder, error: '] + '5' == 'Не удалось создать папку mods. Ошибка 5'
        assert table['Could not make save/current folder, error: '].endswith('save/current. Ошибка ')
        assert table['Steam API Init failed.'] == 'Не удалось запустить Steam API.'
        # world_check.py monitors these literal progress markers.
        for marker in ('Command Line: World generation initiated.', 'Command Line: World exported.'):
            assert table.get(marker, marker) == marker
        for key, label in (
            ('Error during region export: ', 'Ошибка экспорта региона — '),
            ('Failed to create directory ', 'Не удалось создать папку '),
            ('Failed to remove file ', 'Не удалось удалить файл '),
            ('Failed to copy ', 'Не удалось скопировать '),
            ('Could not copy file ', 'Не удалось скопировать файл '),
            ('Error loading file: ', 'Не удалось загрузить файл '),
            ('Failed to create save directory; game will not continue with saving: ',
             'Сохранение прервано. Не удалось создать папку '),
            ('Failed to create temporary save dir; game will not continue with saving: ',
             'Сохранение прервано. Не удалось создать временную папку '),
            ('Failed to copy a file during saving: ', 'При сохранении игры не удалось скопировать файл '),
        ):
            for path in ('save/region20701/world.dat', 'save/current/world.sav', 'data/init/init_default.txt'):
                assert table[key] + path == label + path, (key, table[key], path)
    for table in (ui, exe):
        slow = next(v for k, v in table.items() if k.startswith('FPS has dropped below 50.'))
        assert '50' in slow and 'Включить многопоточность?' in slow and 'отключить' in slow, slow
        assert table['Macro, Break'] == 'Прервать макрос'
    assert ui['to record/stop recording a macro.'] == 'для начала или остановки записи макроса.'
    for key, label in (
        ('Binding name unknown while loading macro: ', 'Неизвестная команда в макросе — '),
        ('Binding missing while loading macro: ', 'В макросе не указана команда — '),
        ('Quantity not numeric or Unexpected tab(s) while loading macro: ',
         'Ошибка в макросе. Вместо числа указан текст или есть лишняя табуляция — '),
        ('Saving bindings to ', 'Сохранение назначений клавиш в '),
        ('Loading bindings from ', 'Загрузка назначений клавиш из '),
    ):
        assert exe[key] + 'test_4.txt' == label + 'test_4.txt', (key, exe[key])
    assert 'prefs/init.txt' in exe['Check data/init/init_default.txt and prefs/init.txt for [SOUND:NO] or similar.']
    assert exe['Unknown binding: '] + 'Enter' == 'Неизвестное назначение клавиши — Enter'
    assert exe['You feel too watched to '] + exe['compose'] == 'Под чужими взглядами вы не можете сочинять'
    assert exe["You don't feel safe enough to "] + exe['build a fire'] == 'Здесь слишком опасно, чтобы развести костёр'
    assert ui['write'] == exe['write'] == 'писать'
    assert ui['fell trees'] == exe['fell trees'] == 'рубить деревья'
    assert ui['compose'] == exe['compose'] == 'сочинять'
    assert exe['Gain possession of '] == 'Завладеть '
    assert (exe['there was a procession'] + '.' + exe['  It started at '] + 'храме'
            + exe[' and returned there after following its route.']) == (
        'там прошло шествие.  Оно началось в храме и вернулось туда, пройдя весь маршрут.')
    print('Settings warnings, macro commands and file paths OK')


def shared_words(tr):
    for kind in ('dictionary', 'exe_dict'):
        table = dict(rows(kind, BUILD))
        for key, expected in (
            ('strong breeze', 'свежий ветер'), ('gentle breeze', 'лёгкий ветерок'),
            ('It is cool.', 'Прохладно.'), ('It is cold.', 'Очень холодно.'),
            ('The stars are out', 'На небе видны звёзды'),
            ('The sun is rising', 'Солнце восходит'),
            ('There is a thin mist here.', 'Здесь лёгкая дымка.'),
            ('Track/Spoor', 'Следы'), ('Quiet grinding', 'Тихий скрежет'),
            ('Loud grinding', 'Громкий скрежет'), ('Upward ramp (remembered)', 'Подъём (знакомый)'),
            ('Track', 'Путь'), ('Track Stop', 'Путевой упор'),
        ):
            assert table[key] == expected, (kind, key, table[key])
    assert table['Tracks Visible: '] + '3' == 'Следы видны: 3'
    assert table['Track/Spoor: '] + 'волк' == 'Следы: волк'
    assert table['  Enjoy the hunt!'] == '  Удачной охоты!'
    assert table['  The task is accomplished.'] == '  Поручение выполнено.'
    for raw, expected in (
        ("I so love the performing arts.  It's time to go!", 'Как я люблю сцену! Пора в путь!'),
        ('We can no longer travel together.', 'Мы больше не можем путешествовать вместе.'),
        ('Can you tell me where I can find myself?', 'Не подскажете, где мне найти себя?'),
        ('I am afraid of them.', 'Я их боюсь.'),
        ('They are terrific.', 'Они замечательные.'),
        ('It was inevitable.', 'Это было неизбежно.'),
        ("Ah, I'm sorry.  Permission is not mine to give.", 'Ах, простите. Не мне давать такое разрешение.'),
        ('Our hopes travel with you.', 'Мы на вас надеемся.'),
        ('The enemy will be driven off.', 'Врага прогонят.'),
        ('The task is accomplished.', 'Поручение выполнено.'),
        ('Seems a pleasant enough dawn out there.', 'Похоже, нынче славный рассвет.'),
        ('It is cool.', 'Прохладно.'),
    ):
        said = 'Урист: ' + raw
        assert dec(tr[b'announcement'](enc(said))) == 'Урист: ' + expected, said
        assert dec(tr[b'embedded_speech'](enc('Да.  ' + raw + '  Нет.'))) == 'Да. ' + expected + ' Нет.'
    assert dec(tr[b'translate_report'](enc('It is cool.'))) == 'Прохладно.'
    assert dec(tr[b'translate_report'](b"You haven't been able to act for a while.")) == (
        'Вы уже некоторое время не можете действовать.')
    print('Shared dialogue, weather and native text agree')


def sleep_prompts(tr):
    for source, expected in (
        ('You feel too watched to compose.', 'Под чужими взглядами вы не можете сочинять.'),
        ("You don't feel safe enough to write.", 'Здесь слишком опасно, чтобы писать.'),
    ):
        assert dec(tr[b'announcement'](enc(source))) == expected
    phrases = (
        ('Вы will wait, staying awake for eight час.', 'Вы проведёте 8 часов без сна.'),
        ('Вы will sleep as necessary for eight час.', 'Вы отдохнёте 8 часов и поспите, если понадобится.'),
        ('You will wait, staying awake for eight hours.', 'Вы проведёте 8 часов без сна.'),
    )
    for source, expected in phrases:
        actual = dec(tr[b'rest_time'](enc(source)) or b'')
        assert actual == expected, (source, actual)
    assert tr[b'rest_time'](enc('Вы will wait, staying awake for Eight Roads.')) is None
    print('Sleep and wait: mixed and original prompts OK')


def pause_strings():
    for kind in ('dictionary', 'exe_dict'):
        t = dict(rows(kind, BUILD))
        def lines(*sources):
            return ' '.join(t[key] for key in sources)
        retire = 'Really retire?  The world will be saved but'
        assert t['Dwarf Fortress Adventure'] == 'Dwarf Fortress — Приключения'
        assert lines(retire, 'you will need to unretire or recruit', 'this character to play them again.') == (
            'Отойти от дел? Мир сохранится. Чтобы снова управлять этим героем, '
            'верните его в игру или примите в отряд.')
        assert lines(retire, 'you will need to unretire the fort to play', 'here again.') == (
            'Отойти от дел? Мир сохранится. Верните крепость под своё управление, '
            'чтобы продолжить здесь игру.')
        assert lines('Really quit?  The fort will be saved but',
                     'you will need to reclaim the fort to play', 'here again.') == (
            'Бросить крепость? Она останется в мире. Позже её придётся занять заново, '
            'чтобы продолжить здесь игру.')
    print('Shared retirement, recruitment and reclamation prompts OK')


def journal(tr):
    # Native fragments may already be entirely Cyrillic before reaching Lua.
    cases = {
        'Здесь находится свежий ветер дует с Запад.': 'С запада дует свежий ветер.',
        'Здесь находится лёгкий ветерок дует с Северо-восток.': 'С северо-востока дует лёгкий ветерок.',
        'Солнце садится на Запад.': 'Солнце садится на западе.',
        'Солнце высоко на восточный небо.': 'Солнце высоко на востоке.',
        'Солнце садится на Запад. x3': 'Солнце садится на западе. х3',
    }
    for source, expected in cases.items():
        for key in (b'translate_report', b'announcement'):
            actual = dec(tr[key](enc(source)) or b'')
            assert actual == expected, (key, source, actual, expected)
            assert dec(tr[key](enc(expected)) or enc(expected)) == expected
    for s in ('Здесь находится Западная башня.', 'Солнце садится на берег реки.',
              'Урист: Солнце садится на Запад.', 'С запада дует свежий ветер.'):
        assert dec(tr[b'announcement'](enc(s))) == s, s
    print('Weather after native substitutions:', len(cases), 'journal and preview pairs OK')


def workshop_limits(tr):
    cases = {
        '[Требуется 2 bars]': '[Нужно 2 слитка]',
        '[Требуется 3 iron bars]': '[Нужно 3 железных слитка]',
        '[Требуется iron bars]': '[Нужны железные слитки]',
        '[Требуется empty bag]': '[Нужен пустой мешок]',
        '[Требуется Зулаш pump]': '[Нужен насос для «зулаш»]',
        '[Требуется бревна]': '[Нужны брёвна]',
        '[Требуется переплет]': '[Нужен переплёт]',
        '[Требуется восковой glob предмет]': '[Нужен комок воска]',
        '[Требуется молочный of lime-containing предмет]': '[Нужна ёмкость с известковым молоком]',
        '[Требуется unknown things]': None,
        '[Требуется 2 unknown things]': None,
        '[Требуется 2 unknown bars]': None,
        '[Требуется 2]': None,
        '[Нужно 2 слитка]': None,
    }
    for raw, expected in cases.items():
        result = tr[b'shop_need'](enc(raw))
        assert (dec(result) if result else None) == expected, (raw, expected)
    print('Materials, instrument parts, workshop captions and unknowns:', len(cases), 'OK')


def career_forms(g):
    # A missing oblique form makes both event renderers abandon the sentence.
    forms = {
        'гость': 'гостья гостьи гостье гостью гостьей гостье',
        'житель': 'жительница жительницы жительнице жительницу жительницей жительнице',
        'гражданин': 'гражданка гражданки гражданке гражданку гражданкой гражданке',
        'посетитель': 'посетительница посетительницы посетительнице посетительницу посетительницей посетительнице',
        'артист': 'артистка артистки артистке артистку артисткой артистке',
        'исполнитель': 'исполнительница исполнительницы исполнительнице исполнительницу исполнительницей исполнительнице',
    }
    for role, cases in forms.items():
        key = enc(role)
        name = g[b'feminine_job'][key]
        words = cases.split()
        assert name == enc(words[0])
        for case, word in enumerate(words, 1):
            actual = dec(g[b'inflect'](name, case))
            assert actual == word, (role, case, actual, word)
        assert g[b'past_career'](None, key, True) == enc('стала ' + words[4])
    assert g[b'past_career'](None, enc('гость'), False) == enc('стал гостем')
    assert g[b'past_career'](enc('артист'), None, True) == enc('перестала работать артисткой')
    assert g[b'past_career'](enc('исполнитель'), None, False) == enc('перестал работать исполнителем')
    assert g[b'past_career'](None, enc('Unknown Occupation'), True) is None
    print('Feminine roles:', len(forms), 'x 6 cases and career sentences OK')


def shared_offices(g, tr):
    # The same religious titles occur in the short chronicle, Legends and
    # the list of tales. DF may have already translated the adjective.
    cases = (
        ('человек Ассег Палежемчужинов', 'священный flier', 'sacred flier', 'священный летун',
         'Братство Лодок', 'early winter', 52),
        ('человек Идил Ученосоломов', 'священный shore', 'sacred shore', 'священный берег',
         'Прибрежный Шабаш', 'late winter', 36),
        ('дварф Сигун Пажепрыгова', 'священный lark', 'sacred lark', 'священный жаворонок',
         'Ошеломительное Учение', 'early autumn', 67),
        ('дварф Шораст Строевов', 'самый священный seducer', 'most sacred seducer',
         'святейший соблазнитель', 'Нечестивое Братство', 'early winter', 240),
    )
    for who, mixed, source, role, group, season, year in cases:
        assert dec(g[b'legend_office'](enc(source))) == role
        assert dec(g[b'd'][b'office'][enc(mixed)] or b'') == role, mixed
        raw = f'The election of the {who} to the position of {mixed} of {group} in the {season} of {year}'
        full = dec(tr[b'event_title'](enc(raw)) or b'')
        short = dec(tr[b'event_short'](enc(raw), 78) or b'')
        # A ceremonial title in a story is a proper name. The dictionary
        # entry remains lower-case for use as a role elsewhere.
        title = '«Священный жаворонок»' if mixed == 'священный lark' else role
        for value in (full, short):
            assert title in value and str(year) in value and who.split()[1] in value, value
            assert not any(c.isascii() and c.isalpha() for c in value), value
        assert group in full and len(short) <= 78, (full, short)
    print('Chronicle and performance offices:', len(cases), 'full and short captions OK')


def short_chronicle(tr):
    # Source titles and dates from the same world, reopened in Legends.
    # The year alone cannot identify a composition (1,246 in ten years).
    works = {int(r[2]): r for r in (s.split('\t') for s in
             read(W/'screens/book250B/timeline.txt').splitlines())}
    for book, year, author, place, title in (
        (15013, 242, 'дедук', 'Parchbust', 'Принципы. the Mountain Halls'),
        (15520, 247, 'рифафа', 'Blockglittered', ''),
        (15782, 249, 'асмел', 'Everlashed', 'Касательно темы «the Mountainhome»'),
    ):
        row = works[book]
        assert row[0] == str(year) and row[3] == title and row[5].startswith(author+' ')
        assert row[7].endswith(' / '+place)

    def replay(trial, edits=None, width=None):
        data = read(W/'screens'/trial/'worldDone.txt').split('\n')
        w, _, h, focus = data[0].split()
        assert focus == 'new_region'
        w, h = width or int(w), int(h)
        cap = w//2-2
        screen = [enc(row[:w].ljust(w)) for row in data[1:h+1]]
        for y, line in (edits or {}).items():
            assert len(enc(line)) <= cap
            screen[y] = screen[y][:1] + enc(line).ljust(cap) + screen[y][1+cap:]
        before = screen.copy()
        def text(x, y, n):
            assert 0 <= x <= x+n <= w and 0 <= y < h
            return screen[y][x:x+n]
        def paint(x, y, old, new, *style):
            assert x == 1 and 10 <= y <= 19 and max(len(new), len(old)) <= cap
            assert text(x, y, len(old)) == old
            value = new.ljust(len(old))
            screen[y] = screen[y][:x] + value + screen[y][x+len(value):]
        tr[b'generation_draw'](w, h, text, paint)
        result = screen.copy()
        tr[b'generation_draw'](w, h, text, paint)
        assert screen == result
        changed = {i for i in range(h) if screen[i] != before[i]}
        return [' '.join(dec(text(1, y+j, cap)).strip() for j in (0, 1)).strip()
                for y in range(10, 20, 2)], changed

    trial = 'gameWorld250R114'
    expected = [
        'В 240 году дварф Шораст Строевов получает должность «святейший соблазнитель» в Нечестивом Братстве.',
        'В середине зимы 242 года дварф-некромант Дедук Мостогружев создаёт «Принципы. Горные чертоги» в поселении Сухобюст.',
        'Ранней весной 244 года дварф Бембул Лабиринтохватова получает должность «святейший соблазнитель» в Нечестивом Братстве.',
        'В середине весны 247 года эльф Рифафа Восколысов создаёт сочинение без названия в Сверкающем Бруске.',
        'Ранним летом 249 года дварф Асмел Пращекороткова создаёт «Касательно темы "Горная обитель"» в Вечноисхлёстанном.',
    ]
    for width in (160, 192):
        rendered, changed = replay(trial, width=width)
        assert rendered == expected, [(a,b) for a,b in zip(rendered,expected) if a != b]
        assert changed <= set(range(10, 20))
    assert not replay('gameWorld50R114')[1]
    assert not replay(trial, {8: 'Другая страница'})[1]
    controls = {
        10: 'В 123 году дварф Урист получает должность «самый священный рыцарь» в Горах.',
        11: 'Книга «самый священный seducer» в Библиотеке.',
        12: 'In the wrong season 123, Аринципы. Те Моунтаин Халлс был создал  в  Сухобюст',
        13: 'от the дварф некромант Дедук Мостогружев.',
        14: 'В 11 году эльф Ила получает должность «самый священный seducer» в Лесу.',
        15: 'В 12 году эльф Ила получает должность «друид» в Горах.',
        16: 'В 12 году эльф Ила создаёт Без названия в Зале.',
        17: 'В 13 году эльф Ила создаёт «Касательно темы» в Горах.',
        18: 'В 14 году эльф Ила создаёт Эасатнльно Тнмы «те',
        19: 'Моунтаинхоме» в Вечноисхлёстанном',
    }
    rendered, changed = replay(trial, controls)
    assert changed == {14} and '«святейший соблазнитель» в Лесу.' in rendered[2]
    print('Chronicle: 5 events, 3 verified source titles, two widths and untouched neighbours OK')


def equipment_cases():
    return (
        ('The goblin pulls off the leather glove and puts it in the backpack.',
         'Гоблин снимает кожаную перчатку и кладёт её в рюкзак.'),
        ('I take my iron flask and put it in my pack.',
         'Я беру свою железную флягу и кладу её в рюкзак.'),
        ('We take our boots and put them on.',
         'Мы берём свои сапоги и надеваем их.'),
        ('A goblin pulls off a leather glove.',
         'Гоблин снимает кожаную перчатку.'),
        ('An elf puts on a leather glove.',
         'Эльф надевает кожаную перчатку.'),
        ('The goblin shoots a glob of venom!',
         'Гоблин выплёвывает сгусток яда!'),
        ('The goblin loses hold of the *iron sword*!',
         'Гоблин выпускает из рук *железный меч*!'),
        ('You take your крапива.',
         'Вы берёте свою крапиву.'),
        ('You take your пенька.',
         'Вы берёте свою пеньку.'),
        ('You take your конопля.',
         'Вы берёте свою коноплю.'),
    )


def equipment_reports(tr):
    for raw, expected in equipment_cases():
        for key in (b'translate_report', b'announcement'):
            result = dec(tr[key](enc(raw)) or b'')
            assert result == expected, (key, raw, result, expected)
    for raw in ('I take a chance.', 'We take our boots and then vanish.', 'The sky turns red.'):
        assert not tr[b'translate_report'](enc(raw)), raw
    print('Equipment, pronouns, combat precedence and unmatched sentences OK')


def fibres():
    materials = {r[1]: r[3:5] for r in rows('agree', BUILD) if r[0] == 'M'}
    for key, case, gender in (
        ('пенька', 'пеньки', 'f'), ('конопля', 'конопли', 'f'), ('крапива', 'крапивы', 'f'),
        ('лён', 'льна', 'm'), ('джут', 'джута', 'm'),
    ):
        assert materials[key] == [case, gender], (key, materials[key])
    print('Fibre gender and genitives OK')


def ranged_cases():
    return {
        'You finish nocking the +iron arrow+ in the wooden bow and prepare to shoot.':
            'Вы наложили +железную стрелу+ на тетиву деревянного лука и готовы стрелять.',
        'You shoot the iron arrow at the goblin from the wooden bow!':
            'Вы выпускаете железную стрелу из деревянного лука в гоблина!',
        'You shoot the iron arrow at the goblin!':
            'Вы выпускаете железную стрелу в гоблина!',
        'You finish loading the copper bolt into the iron crossbow and prepare to shoot.':
            'Вы зарядили железный арбалет медным болтом и готовы стрелять.',
        'You shoot the iron bolt at the goblin from the iron crossbow!':
            'Вы выпускаете железный болт из железного арбалета в гоблина!',
        'You shoot a glob of venom!':
            'Вы выплёвываете сгусток яда!',
        'You shoot a glob of giant cave spider venom!':
            'Вы выплёвываете сгусток яда гигантского пещерного паука!',
        'The giant cave spider shoots a glob of venom!':
            'Гигантский пещерный паук выплёвывает сгусток яда!',
        'The dragon breathes a cloud of dust!':
            'Дракон выдыхает облако пыли!',
        'You are caught in a cloud of venom!':
            'Вы попадаете в облако яда!',
        'The goblin was caught in a burst of venom!':
            'Гоблин попадает под струю яда!',
        'You are caught in a cloud of flames!':
            'Вы оказываетесь в облаке пламени!',
        'You shoot the oak bolt at the goblin!':
            'Вы выпускаете болт из дуба в гоблина!',
    }


def action_messages():
    # One page in the smallest tested window. Full previews are checked in
    # both groups in memory. The live game only inserts these in the log.
    cases = {
        **ranged_cases(),
        **dict(equipment_cases()),
        'The железо болты [13] крепко застревает в ране!':
            'Железные болты [13] крепко застревают в ране!',
        'I feel no terror.': 'Мне совсем не страшно.',
        'Why me?': 'Почему именно я?',
        'Come see me at the trade depot sometime.': 'Загляните ко мне как-нибудь на торговый пост.',
        "What a dancer! It's such an honor to have you here.":
            'Как вы танцуете! Для нас большая честь принимать вас у себя.',
        'The stray dog (Tame) has forgotten its training!':
            'Ручная собака без хозяина забывает всё, чему её учили!',
        # Range06114R, actual parent 10. The native preview replaced only You.
        "You jump out of the генерал Зулбан Кибурмим's flight path!":
            'Вы отпрыгиваете в сторону. Мимо пролетает генерал (Зулбан Кибурмим)!',
    }
    assert len(cases) == 30
    return cases


def writing_examples():
    return {
        'You have written The Book of Dawn.': 'Вы закончили работу над произведением «Книга о рассвете».',
        'You have authored "The Secret of Life".': 'Вы написали произведение «Секрет жизни».',
        'Вы have authored «Рассвет».': 'Вы написали произведение «Рассвет».',
        'You have written The Last Dwarf!': 'Вы закончили работу над произведением «Последний дварф»!',
        'You have authored «Где рассвет?».': 'Вы написали произведение «Где рассвет?».',
        'You have authored My Journey III.': 'Вы написали произведение «My Journey III».',
        'You have written The ABC-2.': 'Вы закончили работу над произведением «The ABC-2».',
        'You failed to write anything.': 'Вам не удалось ничего написать.',
    }


def terrain_reports(tr):
    results = {
        'disappears into the water.': ('исчезает в воде.', 'исчезают в воде.'),
        'falls away into the chasm.': ('падает в пропасть.', 'падают в пропасть.'),
        'falls away into the underworld.': ('падает в подземный мир.', 'падают в подземный мир.'),
        'splatters into the shallow puddle of water.': ('с плеском падает в мелкую лужу.',
                                                        'с плеском падают в мелкую лужу.'),
        'burns away in the magma.': ('сгорает в магме.', 'сгорают в магме.'),
        'burns away in the lava.': ('сгорает в лаве.', 'сгорают в лаве.'),
    }
    ui, exe = (dict(rows(name, BUILD)) for name in ('dictionary', 'exe_dict'))
    for ending, variants in results.items():
        for n, (en, ru) in enumerate((('The vomit ', 'Рвота '), ('The rest of the vomit ', 'Остатки рвоты '))):
            source, expected = en + ending, ru + variants[n]
            assert exe[source] == ui[source] == expected, (source, exe[source], ui[source])
            for key in (b'announcement', b'translate_report'):
                actual = dec(tr[key](enc(source)) or b'')
                assert actual == expected, (key, source, actual, expected)
    for source, expected in (
        ('You have discovered an expansive cavern deep underground.', 'Глубоко под землёй вы обнаружили огромную пещеру.'),
        ('You have discovered a magma pool.', 'Вы обнаружили озеро магмы.'),
    ):
        assert exe[source] == ui[source] == expected
        for key in (b'announcement', b'translate_report'):
            assert dec(tr[key](enc(source)) or b'') == expected, (key, source)
    print('Terrain reports: 12 singular and plural forms and two discoveries OK')


def translated_again(tr):
    groups = (JOURNAL, OBSERVATIONS, native_messages(), action_messages(), travel_messages(), impact_messages())
    for group in groups:
        for value in group.values():
            for key in (b'announcement', b'translate_report'):
                repeated = dec(tr[key](enc(value)) or enc(value))
                assert repeated == value, (key, value, repeated)
    print('Already translated messages unchanged on second pass:', sum(map(len, groups)))


def written_works(tr):
    examples = writing_examples()
    for source, expected in examples.items():
        for key in (b'announcement', b'translate_report'):
            actual = dec(tr[key](enc(source)) or b'')
            assert actual == expected, (key, source, actual, expected)
    print('Written works, punctuation, translated and custom titles:', len(examples), 'pairs OK')


def riding_examples():
    busy = ' due to the presence of an existing rider.'
    occupied = 'Вы не можете сесть верхом. На лошади уже сидит другой наездник.'
    return {
        'You failed to mount': 'Не удалось сесть верхом',
        'You failed to dismount': 'Не удалось спешиться',
        'You cannot mount': 'Вы не можете сесть верхом',
        'You mount the horse.': 'Вы садитесь верхом на лошадь.',
        'You mount осёл.': 'Вы садитесь верхом на осла.',
        'You dismount from the horse.': 'Вы слезаете с лошади.',
        'You dismount from осёл.': 'Вы слезаете с осла.',
        'You fail to dismount in time.': 'Вы не успеваете спешиться.',
        'You fail to mount the horse in time.': 'Вы не успеваете сесть верхом на лошадь.',
        'Вы fail to mount the donkey in time.': 'Вы не успеваете сесть верхом на осла.',
        'You fail to mount лошадь' + busy: occupied,
        'You cannot mount the horse' + busy: occupied,
        'Вы не можете сесть верхом лошадь' + busy: occupied,
        'You fail to mount Косая Грива' + busy:
            'Вы не можете сесть верхом. На животном «Косая Грива» уже сидит другой наездник.',
        'You fail to mount Storm II in time.': 'Вы не успеваете сесть верхом на животное «Storm II».',
    }


def riding(tr):
    cases = riding_examples()
    for key in (b'announcement', b'translate_report'):
        for source, expected in cases.items():
            actual = dec(tr[key](enc(source)) or b'')
            assert actual == expected, (key, source, actual, expected)
    for table in ('dictionary', 'exe_dict'):
        labels = dict(rows(table, BUILD))
        for key in ('You failed to mount', 'You failed to dismount'):
            assert labels[key] == cases[key]
    print('Mounts, riders, timeouts and two settings labels:', len(cases), 'pairs OK')


def ability_labels():
    return {
        'Pet animal': 'Погладить животное',
        'Clean': 'Умыться',
        'Head bump': 'Боднуть головой',
        'Spit': 'Плюнуть',
        'Spit molten rock': 'Плюнуть расплавленным камнем',
        'Spray juice': 'Брызнуть соком',
        'Squirt ink': 'Выпустить чернила',
        'Breathe fire': 'Дохнуть огнём',
        'Hurl fireball': 'Метнуть огненный шар',
        'Spray jet of fire': 'Выпустить струю огня',
        'Spray web': 'Выпустить паутину',
    }


def travel_messages():
    cases = writing_examples()
    for source, expected in riding_examples().items():
        if source.endswith('.') and expected not in cases.values():
            cases[source] = expected
    labels = {**ability_labels(), 'My Power III': 'My Power III'}
    for i, (name, ru) in enumerate(labels.items()):
        raw = name if i % 2 == 0 else ru
        cases[f'You have learned the power "{raw}"!'] = f'Вы освоили способность «{ru}»!'
    assert len(cases) == len(set(cases.values())) == 30
    return cases


def learned_powers(tr):
    names = ability_labels()
    native = {s for p in (BUILD / 'data/vanilla').glob('*/objects/*.txt')
              for s in re.findall(r'CDI:ADV_NAME:([^\]\n]+)', read(p))}
    assert set(names.values()) <= native, set(names.values()) - native
    for key in (b'translate_report', b'announcement'):
        for en, ru in list(names.items()) + [('My Power III', 'My Power III')]:
            expected = f'Вы освоили способность «{ru}»!'
            for name in (en, ru):
                source = f'You have learned the power "{name}"!'
                actual = dec(tr[key](enc(source)) or b'')
                assert actual == expected, (key, source, actual, expected)
        assert dec(tr[key](enc('Вы have learned the power "Ветер"!')) or b'') == 'Вы освоили способность «Ветер»!'
    for source in ('You have learned the power ""!', 'You have learned the power "Clean"',
                   'You have learned the power "Clean"! Next', 'They have learned the power "Clean"!'):
        result = dec(tr[b'translate_report'](enc(source)) or b'')
        assert 'освоили способность' not in result, (source, result)
    print('Power names in reports and announcements:', len(names), 'native labels and custom names OK')


def collision_examples():
    return {
        "The flying iron arrow slams into an obstacle!":
            'Железная стрела с размаху врезается в препятствие!',
        "The +iron arrow+ slams into an obstacle and breaks apart!":
            '+железная стрела+ врезается в препятствие и разлетается на части!',
        "The dwarf 1 slams into the goblin 2!":
            'Дварф 1 врезается в гоблина 2!',
        "The spinning dwarf 2's +iron spear+ slams into the goblin 2!":
            'Вращаясь, +железное копьё+ дварфа 2 врезается в гоблина 2!',
        "Летящий железо болт бьёт генерал Зулбан Кибурмим в верх тела!":
            'Железный болт попадает генералу (Зулбан Кибурмим) в верхнюю часть тела!',
        "Вращаясь железо копьё бьёт гоблин в правое плечо!":
            'Вращаясь, железное копьё попадает гоблину в правое плечо!',
    }


def impact_messages():
    # Sample the other collision, projectile and dodge cases on a single
    # journal page, including quality marks and counts on the ammunition.
    cases = {
        **collision_examples(),
        "The goblin slams into an obstacle!":
            "Гоблин с размаху врезается в препятствие!",
        "You slam into the goblin!":
            "Вы врезаетесь в гоблина!",
        "You slam into an obstacle and blow apart!":
            "Вы врезаетесь в препятствие и разлетаетесь на части!",
        "Your flying +iron arrows+ [2] slam into an obstacle and break apart!":
            "Ваши +железные стрелы+ [2] врезаются в препятствие и разлетаются на части!",
        "You пропустить across the magma!":
            "Вы отскакиваете от поверхности магмы!",
        "You skid along the ground!":
            "Вы скользите по земле!",
        "The dwarf takes the full force of the impact!":
            "Дварф принимает на себя весь удар!",
        "The goblin's iron greaves принимают всю силу удара!":
            "Железные поножи гоблина принимают на себя весь удар!",
        "You are struck by a ball of flames!":
            "Огненный шар попадает в вас!",
        "He was struck by a ball of flames!":
            "Огненный шар попадает в него!",
        "The летящий железо болт промахивается мимо the goblin!":
            "Железный болт пролетает мимо гоблина!",
        "Вы блокируете the летящий медь болт with your железо щит!":
            "Вы блокируете летящий медный болт железным щитом!",
        "Вы отбиваете the летящий iron arrow в воздухе!":
            "Вы отбиваете железную стрелу на лету!",
        "The goblin прыгает прочь от the spinning iron dagger!":
            "Гоблин отпрыгивает от вращающегося железного кинжала!",
        "The goblin rolls прочь from the летящий *iron bolt*!":
            "Гоблин откатывается в сторону, уклоняясь от *железного болта*!",
        "You attack the goblin but he прыгает прочь!":
            "Вы атакуете гоблина, но он отпрыгивает!",
        "The goblin атакует you but You перекатываетесь прочь!":
            "Гоблин атакует вас, но вы откатываетесь в сторону!",
        "The dwarf прыгает out of your flight path!":
            "Дварф отпрыгивает в сторону. Вы пролетаете мимо!",
        "They блокируют the летящий iron bolts [2] with their shields!":
            "Они блокируют летящие железные болты [2] щитами!",
        "Your flying cat's eye arrow hits the dwarf in the left hand!":
            "Ваша стрела из кошачьего глаза попадает дварфу в левую кисть!",
        "The dwarf 2's flying +cat's eye arrows+ [2] miss you!":
            "+стрелы из кошачьего глаза+ [2] дварфа 2 пролетают мимо вас!",
        "The goblin parries the flying X+iron bolt+X with his iron sword!":
            "Гоблин парирует летящий X+железный болт+X железным мечом!",
        "You block the flying xx+iron bolt+xx with your shield!":
            "Вы блокируете летящий xx+железный болт+xx щитом!",
        "The dwarf blocks the flying XX*iron arrows*XX [3] with his bronze shield!":
            "Дварф блокирует летящие XX*железные стрелы*XX [3] бронзовым щитом!",
    }
    assert len(cases) == len(set(cases.values())) == 30
    return cases


def ranged_reports(tr):
    cases = {
        **ranged_cases(),
        **collision_examples(),
        "Вы jump out of the генерал Зулбан Кибурмим's flight path!":
            'Вы отпрыгиваете в сторону. Мимо пролетает генерал (Зулбан Кибурмим)!',
        'You shoot the Moon of Dusk!':
            'Вы стреляете. Снаряд — Moon of Dusk.',
        'You shoot the кирка at the каменщик!':
            'Вы стреляете в цель «каменщик». Снаряд — кирка.',
        'You shoot the +iron arrow+ at the goblin!':
            'Вы выпускаете +железную стрелу+ в гоблина!',
        'You shoot a copper bolt at the dragon!':
            'Вы выпускаете медный болт в дракона!',
        'The dragon breathes a cloud of Blue Fog!':
            'Дракон выдыхает облако вещества «синий туман»!',
    }
    for source, expected in cases.items():
        for key in (b'translate_report', b'announcement'):
            actual = dec(tr[key](enc(source)) or b'')
            assert actual == expected, (key, source, actual, expected)
    print('Shots, clouds, bursts and fallback rules:', len(cases), 'pairs OK')


def report_participants(handlers):
    cases = {
        "The floating guts 1 has calmed down.":
            "Парящие потроха 1 успокаиваются.",
        "Парящие потроха 2 has regained consciousness.":
            "Парящие потроха 2 приходят в сознание.",
        "The floating guts 1 vomits!":
            "Парящие потроха 1 страдают от рвоты!",
        "Парящие потроха 2 retches.":
            "Парящие потроха 2 испытывают рвотные позывы.",
        "The floating guts 2 is unable to break the grip!":
            "Парящие потроха 2 не могут вырваться из захвата!",
        "The floating guts 1 is partially paralyzed!":
            "У парящих потрохов 1 частичный паралич!",
        "Дварф 1 замерзаете на смерть!":
            "Дварф 1 замерзает насмерть!",
        "Гоблин 7 сгораете насмерть!":
            "Гоблин 7 погибает в огне!",
        "Волк 2 поражён огненным шаром!":
            "Огненный шар попадает в волка 2!",
        "Она замораживаетесь!":
            "Она замерзает!",
        "Дварф 2 покрываетесь пузырями!":
            "Дварф 2 покрывается волдырями!",
        "Парящие потроха 2 запутывается в незаметной паутине.":
            "Парящие потроха 2 запутываются в незаметной паутине.",
        "You are unable to break the grip of the dwarf 2!":
            "Вам не удаётся вырваться. Вас держит дварф 2.",
        "The wolf 1 is unable to break the grip of the goblin 7!":
            "Волк 1 не может вырваться. Захват удерживает гоблин 7!",
        "You are unable to break the grip of the goblin's right hand!":
            "Вы не можете вырваться из захвата гоблина (правая кисть)!",
        "The goblin is unable to break the grip of the dwarf's left hand!":
            "Гоблин не может вырваться из захвата дварфа (левая кисть)!",
        "The goblin 2 is unable to break the grip of the королева-консорт Тикут Ликотэстил!":
            "Гоблин 2 не может вырваться. Захват удерживает супруга короля (Тикут Ликотэстил)!",
        "The dwarf 1 is unable to break the grip of the floating guts 2!":
            "Дварф 1 не может вырваться. Захват удерживают парящие потроха 2!",
        'The dwarf 2 vomits.': 'Дварф 2 страдает от рвоты.',
        'The dwarf 1 retches.': 'Дварф 1 испытывает рвотные позывы.',
        'The goblin 7 is unable to break the grip!': 'Гоблин 7 не может вырваться из захвата!',
        'The goblin 2 is caught in a pool of lava!': 'Гоблин 2 попадает в лужу лавы!',
        'The dwarf 1 hurls a ball of fire!': 'Дварф 1 бросает огненный шар!',
        'The goblin 7 has calmed down.': 'Гоблин 7 успокаивается.',
        'The goblin convulses and retches!': 'У гоблина судороги и рвотные позывы!',
        'The ghost batters the dwarf 2!': 'Привидение с силой бьёт дварфа 2!',
        'The dwarf 1 batters the goblin 2!': 'Дварф 1 с силой бьёт гоблина 2!',
        'The wolf has been drained of blood by you!': 'Вы выпиваете у волка всю кровь!',
        'The dwarf 1 has been drained of blood by the vampire 2!':
            'Жертва — дварф 1. Всю кровь у неё выпивает вампир 2!',
        'The dwarf 1 has been murdered by the vampire 2!':
            'Убийство! Жертва — дварф 1, убийца — вампир 2.',
        'The ghost batters the door!': 'Привидение с силой бьёт по цели «дверь»!',
        'You attack the королева-консорт Тикут Ликотэстил but She jumps away!':
            'Вы атакуете супругу короля (Тикут Ликотэстил), но она отпрыгивает!',
        'You attack the генерал Зулбан Кибурмим but He jumps away!':
            'Вы атакуете генерала (Зулбан Кибурмим), но он отпрыгивает!',
        'Гоблин 2 has been found, умер от голода.': 'Найдена жертва голода — Гоблин 2.',
        'The dwarf 2 batters the door!': 'Дварф 2 с силой бьёт по цели «дверь»!',
        'The goblin has been drained of blood by them!': 'Они выпивают у гоблина всю кровь!',
    }
    for source, expected in cases.items():
        for key in (b'translate_report', b'announcement'):
            result = dec(handlers[key](enc(source)) or b'')
            assert result == expected, (key, source, expected, result)
    print('Numbered actors, strikes and assailants:', len(cases), 'reports and announcements')


def faith_repeated(handlers):
    background = handlers[b'background_text']
    for sex in (0, 1):
        for text in ('Судьба зовёт! Ваша вера непоколебима.', 'Ваша вера непоколебима.'):
            expected = enc(text)
            first = background(expected, sex)
            assert first == expected and background(first, sex) == expected, (text, dec(first))
        source = enc('Судьба зовет! Ваша вера — горячий поклонник Мел.')
        first = background(source, sex)
        assert dec(first) == 'Судьба зовёт! Ваше божество — Мел. Ваша вера непоколебима.', dec(first)
        assert background(first, sex) == first
    print('Faith: original description and second pass, both sexes OK')


def holds(tr):
    cases = {
        "The goblin is unable to break the grip of the dwarf's right hand on the goblin's left wrist!":
            'Гоблин не может вырваться. Дварф правой рукой держит гоблина за левое запястье!',
        "You are unable to break the grip of the goblin's right hand from your left wrist!":
            'Вы не можете вырваться. Гоблин правой рукой держит вас за левое запястье!',
        'You are unable to break the grip!': 'Вам не удаётся вырваться из захвата!',
        'You are unable to break the grip of the dwarf!': 'Вам не удаётся вырваться. Вас держит дварф.',
        'You are unable to break the grip of the Urist on Duty!':
            'Вам не удаётся вырваться. Вас держит Urist on Duty.',
        'The goblin loses hold of the *iron sword*!': 'Гоблин выпускает из рук *железный меч*!',
        'You lose hold of the {iron spear}!': 'Вы выпускаете из рук {железное копьё}!',
        'The goblin loses hold of the медь щит!': 'Гоблин выпускает из рук медный щит!',
        'You lose hold of the Urist on Duty!': 'Вы выпускаете из рук Urist on Duty!',
        # arena114LogA, event 35. A stack uses the plural verb.
        'The железо болты [13] крепко застревает в ране!':
            'Железные болты [13] крепко застревают в ране!',
    }
    for source, expected in cases.items():
        for key in (b'translate_report', b'announcement'):
            actual = dec(tr[key](enc(source)) or b'')
            assert actual == expected, (key, source, actual, expected)
    print('Detailed holds and simple reports:', len(cases), 'pairs OK')


if __name__ == '__main__':
    if '--freeze' in sys.argv:
        sys.argv.remove('--freeze')
        frozen_sources()
    lua, _, grammar, handlers = lua_init()
    settings(lua, handlers)
    labels()
    article_variants()
    font()
    journal(handlers)
    shared_words(handlers)
    pause_strings()
    holds(handlers)
    report_participants(handlers)
    faith_repeated(handlers)
    ranged_reports(handlers)
    learned_powers(handlers)
    riding(handlers)
    written_works(handlers)
    injury_reports(handlers)
    terrain_reports(handlers)
    translated_again(handlers)
    equipment_reports(handlers)
    fibres()
    handlers_check(grammar, handlers)
    native_previews(lua, handlers)
    workshop_limits(handlers)
    shared_offices(grammar, handlers)
    career_forms(grammar)
    system_messages()
    save_identifiers()
    feelings(handlers)
    sleep_prompts(handlers)
    if sys.argv[1:]:
        story_glyphs('story114A2')
        for suffix, width in [('S', 160), ('W', 192)]:
            controls_check('storyControl114' + suffix, handlers, width)
            item_redraws('items114D' + suffix, width)
        original_patron(handlers)
        legend_visits()
        original_tasks()
        original_arena(handlers)
        original_coin(grammar, handlers)
        short_chronicle(handlers)
    for trial in sys.argv[1:]:
        live(trial)

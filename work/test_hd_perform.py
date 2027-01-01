"""Verify real Perform choices and compare earlier clipped titles with later captures.

The only selected topic is the site. No story is performed and no title,
performer, search result or event ID is inserted into the running game.
"""
import argparse
from collections import Counter, defaultdict
import json
import re

from common import W, dec, digest, enc, read
from hd_capture import PROFILES
from screens import verify_finished, verify_overlay
from test_hd_artifacts import same_build


SITE = 'Тихокирка'
SUBJECT = ('Середина осени 24 года. Мнимая дружба. Гоблин Утес Утроблазнов и дварф '
           'Тобул Бастионокинжалов в краю «Тихокирка»')
SEARCH = (('name', 'бастионокинжалов'), ('detail', 'середина осени 24'), ('clear', ''))
TRIALS = ('theatre114D', 'theatre114Big1D', 'theatre114Big2D',
          'theatre114F', 'theatre114Big1F', 'theatre114Big2F', 'theatre114G', 'theatre114Big2G')


def plan(case, profile, *, search=True):
    from hd_scenarios import hero

    assert case == 'perform'
    _, _, width, height, _, _ = PROFILES[profile]
    x = width // 2 - 39
    cmds = hero(profile) + [
        'until dungeonmode', 'wait 28', 'snap advOk', 'closehelp', 'wait 20',
        'snap advFull', 'savecheck region20701 30',
        'ifkey dungeonmode/Default A_PERFORM', 'wait 20', 'closehelp', 'wait 18',
        'snap menu', f'click {x} 20', 'wait 21', 'snap themes',
        f'click {x} 23', 'wait 22', 'snap places', 'perf choices places',
        'pickperf 8 6', 'wait 60', 'snap first', 'perf choices first',
        'game firstState adventure perform',
        'scrollperf 348', 'wait 36', 'snap stories', 'perf choices stories',
        'game storyState adventure perform',
        f'hover {x} 37', 'wait 32', 'snap hover', 'game hoverState adventure perform',
        'scrollperf 0', 'wait 30', 'snap back',
        'scrollperf 348', 'wait 36', 'snap again', 'perf choices again',
        f'click {x} {height - 7}', 'wait 25', 'snap filter',
        'game filterState adventure perform', 'perf choices filter',
    ]
    if search:
        # Feed the actual filter and trigger DF's own recomputation. Never
        # substitute the list or select a story. The second query contains
        # words that are present only in the long title.
        for stage, query in SEARCH:
            cmds.extend(['setfilter perform' + ''.join(f' {n}' for n in enc(query)), 'wait 36',
                         f'snap {stage}', f'game {stage}State adventure perform', f'perf choices {stage}'])
            if stage == 'detail':
                cmds.extend([f'hover {x+26} 19', 'wait 34', 'snap detailHover',
                             'game detailHoverState adventure perform'])
    cmds.extend([
        'ifkey dungeonmode/Perform LEAVESCREEN', 'wait 16',
        'ifkey dungeonmode/Perform LEAVESCREEN', 'wait 16', 'snap exit', 'quit',
    ])
    return 20701, cmds, None


def table(folder, name):
    # 0x0B and 0x0C represent sex glyphs. splitlines() would turn them
    # into new records and shift the following row's shortcut or ID.
    return [line.rstrip('\r').split('\t') for line in read(folder / (name + '.txt')).split('\n') if line]


def plain(text):
    return text.replace('\x0b', ' ').replace('\x0c', ' ').strip(' \r')


def event_rows(folder):
    result = defaultdict(list)
    for row in table(folder, 'choices'):
        if len(row) == 7:
            stage, pos, kind, event, title, caption, query = row
            assert int(pos) == len(result[stage])
            assert kind == ('8' if stage == 'places' else '12')
            result[stage].append((event, title, caption, query))
    return result


def check(case, profile, tag):
    assert case == 'perform' and tag.isalnum()
    folder = W / 'screens' / tag
    verify_finished(folder)
    verify_overlay(folder)
    x, y, width, height, tw, th = PROFILES[profile]
    log = read(folder / 'stdout.log')
    assert re.findall('New window size: ([0-9]+x[0-9]+)', log)[-1] == f'{x}x{y}'
    assert re.findall('Resizing font to ([0-9]+x[0-9]+)', log)[-1] == f'{tw}x{th}'
    meta = json.loads((folder / 'profile.json').read_text('utf8'))
    assert meta['pixels'] == [x, y] and meta['grid'] == [width, height] and meta['trial'] == tag
    assert meta['world'] == 20701 and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(folder / 'plan.txt')
    commands = (folder / 'plan.txt').read_text('ascii').splitlines()
    if commands[0] == 'tilecapture on':
        commands = commands[1:]
    search = tag not in ('livePerform1F', 'livePerform1Q')
    assert commands == plan(case, profile, search=search)[1]
    assert 'verified region20701 year 30 ' in read(folder / 'status.txt')

    def frame(name):
        header, *body = read(folder / (name + '.txt')).split('\n')
        assert header.strip() == f'{width} x {height}  dungeonmode/Perform', (tag, name, header)
        return body

    groups = event_rows(folder)
    assert ('6', SITE, SITE, SITE.lower()) in groups['places']
    assert groups['first'] == groups['stories'] == groups['again'] == groups['filter']
    items = groups['stories']
    assert len({row[0] for row in items}) == len(items)
    for stage, position in (('firstState', 0), ('storyState', 348), ('hoverState', 348)):
        state = dict(table(folder, stage))
        assert state['relevant_choice'] == '8' and state['relevant_id'] == '6'
        assert int(state['scroll_position_choice']) == position
    for stage, start in (('first', 0), ('stories', 348), ('again', 348), ('back', 0)):
        rows = frame(stage)
        assert 'Выберите событие для рассказа.' in rows[16]
        for i, (event, title, caption, query) in enumerate(items[start:start+13]):
            actual = rows[19+3*i].strip(' \r')
            assert actual == chr(97+i) + ' ' + plain(caption), (tag, stage, event, actual, caption)
            assert not re.search('[a-zA-Z]', title + caption + query), (tag, event, title, caption)
            assert 0 < len(caption) <= 85 and '...' not in caption
            assert query == title.lower().replace('ё', 'е'), (event, query)
    event, title, caption, query = items[354]
    assert event == '1705' and title == SUBJECT and query == SUBJECT.lower()
    for part in ('24 г.', 'Мнимая дружба', 'Утес Утроблазнов', 'Тобул Бастионокинжалов', SITE):
        assert part in caption, (tag, caption)
    print(tag, 'story 1705 retained both names and place, menu size', len(items))
    print('Full title visible after hover:', SUBJECT in ' '.join(' '.join(frame('hover')).split()))
    assert dict(table(folder, 'filterState'))['entering_filter'] == 'true'
    if search:
        for stage, term in SEARCH:
            state = dict(table(folder, stage + 'State'))
            assert state['filter_str'] == term and state['entering_filter'] == 'true', (tag, stage, state)
            assert state['relevant_choice'] == '8' and state['relevant_id'] == '6'
            assert state['base_choice'].endswith(' len=' + str(len(items)))
            wanted = [r for r in items if term in r[3]]
            assert groups[stage] == wanted, (tag, stage, len(groups[stage]), len(wanted))
            if term:
                assert wanted == [items[354]] and (term in caption.lower()) == (stage == 'name')
                assert 'a ' + caption in ' '.join(' '.join(frame(stage)).split()), (tag, stage, caption)
        print('Found story 1705 by surname and omitted season, then restored the original menu')
        print('Full title visible on a single result:', SUBJECT in ' '.join(' '.join(frame('detailHover')).split()))


def compare(full, quad):
    folders = same_build('perform', full, quad)
    left, right = [event_rows(d)['stories'] for d in folders]
    assert left[:13] == right[:13] and left[348:361] == right[348:361]
    for stage in ('name', 'detail'):
        assert event_rows(folders[0])[stage] == event_rows(folders[1])[stage]
    print('Matching action IDs, titles, captions and search strings for 26 visible rows')


def archived_pages(tag):
    """Keep row indices, titles and the text the player actually saw separate."""
    folder = W / 'screens' / tag
    pages = defaultdict(list)
    for frame, pos, kind, event, title, caption, _ in table(folder, 'eventPages'):
        index = int(pos)
        assert kind == '12' and index == len(pages[frame]) and index < 12
        pages[frame].append((event, title, caption))
    for frame, items in pages.items():
        header, *body = read(folder / (frame + '.txt')).split('\n')
        assert header.strip() == '160 x 66  dungeonmode/Perform'
        display = []
        for i in range(len(items)):
            row = body[19+3*i]
            assert row[35] == chr(97+i)
            display.append(row[36:].strip(' \r'))
        base, page = frame.rsplit('p', 1)
        previous = [r[2] for r in pages.get(base + 'p' + str(int(page) - 1), ())]
        stale = len(items) > 1 and display == previous and previous != [r[2] for r in items]
        for (event, title, caption), shown in zip(items, display, strict=True):
            if stale:
                status = 'previous page'
            elif re.search('[a-zA-Z]', shown):
                status = 'English'
            elif shown == caption.strip(' \r'):
                status = 'exact'
            elif len(caption) > 85 and shown.lower() == plain(caption[:85]).lower():
                status = 'clipped'
            elif shown == plain(caption):
                status = 'sex glyph'
            elif shown.lower() == caption.lower():
                status = 'case'
            else:
                status = 'material'
            yield status, (tag[:-1], event, title), caption, shown


def current_caption(tr, raw):
    title = dec(tr[b'event_title'](enc(raw)))
    assert title and not re.search('[a-zA-Z]', title)
    captions = set()
    for width in (78, 85):
        caption = dec(tr[b'event_short'](enc(raw), width, enc(title)))
        assert 0 < len(caption) <= width and not re.search(r'[a-zA-Z]|\.\.\.', caption), (raw, caption)
        assert caption.count('«') == caption.count('»')
        captions.add(caption)
    return title, captions


def archive():
    from staging.generator.survey import load
    from test_grammar import lua_init

    _, _, _, tr = lua_init()
    counts, widths, causes, clipped = Counter(), Counter(), Counter(), Counter()
    later, materials, english, ids = {}, set(), set(), set()
    for tag in TRIALS:
        for status, key, caption, shown in archived_pages(tag):
            counts[status] += 1
            family, event, title = key
            if status == 'clipped':
                assert tag.endswith('F')
                clipped[key] += 1
                widths[len(caption)] += 1
            elif status == 'English':
                english.add(key)
                causes[title.split()[1]] += 1
            elif status == 'material':
                assert 'панцирный' in caption
                materials.add(event)
            if tag.endswith('G'):
                assert status == 'exact' and len(caption) <= 85
                ids.add((family, event))
                later.setdefault(key, set()).add(shown)
    assert counts == {'exact': 34006, 'clipped': 1406, 'English': 22, 'sex glyph': 12,
                      'previous page': 12, 'material': 3, 'case': 2}, counts
    assert widths == {86: 727, 87: 679} and len(clipped) == 964
    assert causes == {'election': 16, 'clash': 2, 'apprenticeship': 1, 'subduing': 1,
                      'looting': 1, 'end': 1} and len(english) == 20
    assert materials == {'1727', '5467', '3096'}
    for _, _, raw in english:
        current_caption(tr, raw)
    print('Historical visible rows by category:', dict(counts))
    print('English captions:', dict(causes), 'unique originals replayed:', len(english))
    print('Clipped widths:', dict(widths), 'unique source titles and actions:', len(clipped))

    # Do not infer identity from an action number alone. Different runs
    # can generate different events at the start of the final year.
    paired = clipped.keys() & later.keys()
    different = {key for key in clipped if key[:2] in ids and key not in paired}
    assert len(paired) == 340 and sum(clipped[k] for k in paired) == 497
    assert len(different) == 8 and sum(clipped[k] for k in different) == 11
    assert ('theatre114', '1705', SUBJECT) in paired
    print('Later screens with the same world, action and full title:', len(paired),
          'different titles at the same ID:', len(different))

    # A translated menu string is not a suitable input for a replay of
    # the English parser. Use intact sources only, and cross-check their
    # complete Russian output against the recorded long title.
    inputs = {
        'theatre114': ['theatre1', 'theatre2', 'theatre114A', 'theatre114B',
                       'theatre114C', 'theatre114D', 'theatre114F', 'theatre114G'],
        'theatre114Big2': ['theatreBig2', 'theatre114Big2C', 'theatre114Big2D',
                           'theatre114Big2F', 'theatre114Big2G'],
    }
    candidates = {key[:2] for key in clipped}
    original = set()
    for family, tags in inputs.items():
        for tag in tags:
            for row in table(W / 'screens' / tag, 'performList'):
                if len(row) == 7 and row[2] == '12' and (family, row[3]) in candidates:
                    if re.search('[a-zA-Z]', row[4]):
                        original.add((family, row[3], row[4]))
    # These two recordings predate the distinction between an offer and
    # a completed gift. Check the full identity and both versions of the
    # caption, including the intended recipient on the smaller screen.
    offers = {
        '4305': ('30 г. Домас предлагает в дар «Богомолеупадки — Чистые Стихи». Адресат — Рег',
                 '30 г. Подношение «Богомолеупадки». Домас Мосточасовнова и Рег Пикожарова'),
        '9892': ('54 г. Добар предлагает в дар «Оскалопут — Соразмерное Эхо». Адресат — Ател',
                 '54 г. Подношение «Оскалопут». Добар Кобальтоныров и Ател Миростолбова'),
    }
    replayed = set()
    for family, event, source in original:
        title = dec(tr[b'event_title'](enc(source)))
        key = family, event, title
        if family == 'theatre114Big2' and event in offers and source.startswith('The offering of '):
            expected, recorded = offers.pop(event)
            old = title.replace(' предлагает в дар «', ' преподносит «').replace(
                '». Адресат — ', '» в дар. Получатель — ')
            key = family, event, old
            assert key in paired and later[key] == {recorded}, key
            _, variants = current_caption(tr, source)
            assert variants == {expected}, (source, variants)
            replayed.add(key)
            continue
        if key in clipped:
            _, variants = current_caption(tr, source)
            replayed.add(key)
            if key in paired:
                assert later[key] <= variants, (key, later[key], variants)
    assert not offers and len(replayed) == 322 and len(replayed & paired) == 265
    assert len(clipped.keys() - (paired | replayed)) == 567
    print('Replayed from original source:', len(replayed), 'also paired:', len(replayed & paired),
          'neither verified by a later frame nor replayed:', len(clipped.keys() - (paired | replayed)))

    # The same hero knows multiple characters named Utes and Tobul.
    _, figures, events, _ = load(9)
    event, = [e for e in events if e['id'] == '1705']
    assert event['kind'] == 'HFS_FORMED_REPUTATION_RELATIONSHIP'
    assert (event['y'], event['site'], event['histfig1'], event['identity1'],
            event['histfig2'], event['identity2']) == ('24', '6', '152', '6', '263', '-1')
    assert figures['hf']['152'][-1] == 'утес Morningseduces'
    assert figures['hf']['263'][-1] == 'тобул Bastiondaggers'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('captures', nargs='*', metavar='perform:F:tag')
    args = parser.parse_args()
    if not args.archive and not args.captures:
        parser.error('specify --archive or completed captures such as perform:F:tag and perform:Q:tag')
    if args.archive:
        archive()
    trials = {}
    for item in args.captures:
        case, profile, tag = item.split(':')
        check(case, profile, tag)
        trials[profile] = tag
    if set(trials) == {'F', 'Q'}:
        compare(trials['F'], trials['Q'])

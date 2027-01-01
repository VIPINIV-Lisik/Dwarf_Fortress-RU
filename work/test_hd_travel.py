"""Observe Adventure commands without inserting reports, units or liquids."""
import argparse
from collections import deque
import json
import re

from common import W, digest, enc, read
from hd_capture import PROFILES, caption, instructions, verify_profile


STEPS = {'east': ('E', 1, 0), 'south': ('S', 0, 1),
         'west': ('W', -1, 0), 'north': ('N', 0, -1)}
WALK = {f'walk{i}': ('W', -1, 0) for i in range(1, 8)}
DESCRIPTIONS = {
    'Slim законодатель': ('законодатель', 'Стройный законодатель'),
    'Long-нос ребёнок': ('ребёнок', 'Ребёнок с длинным носом'),
    'Greasy-волосы прядильщик': ('прядильщик', 'Прядильщик с сальными волосами'),
    'Hooked-нос чеканщик': ('чеканщик', 'Чеканщик с крючковатым носом'),
    'Hooked-нос фермер': ('фермер', 'Фермер с крючковатым носом'),
    'Dry-волосы травник': ('травник', 'Травник с сухими волосами'),
    'Wavy-волосы head doctor': ('главный врач', 'Главный врач с волнистыми волосами'),
    'Frail гравёр': ('гравёр', 'Хилый гравёр'),
    'Fuse-lobed-уши глазуровщик': ('глазуровщик', 'Глазуровщик с приросшими мочками ушей'),
}


def rendering():
    """Replay the two compass panels and the nested door row from liveOutside2."""
    from test_grammar import lua_init
    lua, _, _, handlers = lua_init()
    lua.execute(b'dfhack={gui={matchFocusString=function(key,scr) return key==scr end}}')
    for _, _, w, h, _, _ in PROFILES.values():
        grid = [b' '*w for _ in range(h)]
        x = w-96

        def place(col, row, value):
            grid[row] = grid[row][:col] + value + grid[row][col+len(value):]

        def text(col, row, width):
            assert 0 <= row < h and 0 <= col <= col+width <= w
            return grid[row][col:col+width]

        def paint(col, row, old, new):
            assert text(col, row, len(old)) == old
            place(col, row, new.ljust(len(old)))

        def check(action, changes):
            before = grid.copy()
            for col, row, value in changes:
                place(col, row, enc(value))
            expected = grid.copy()
            grid[:] = before
            for _ in range(2):
                action()
                assert grid == expected, (w, [i for i in range(h) if grid[i] != expected[i]])

        def look(focus=b'dungeonmode/Look'):
            handlers[b'look_people'](focus, w, h, text, paint)

        def bearings():
            handlers[b'adventure_bearings'](w, h, text, paint)

        place(w//2-29, h-8, enc('Наведите курсор и нажмите Enter для взаимодействия.'))
        for i, line in enumerate(('Вы', 'ореховая дверь', ' ореховая дверь', 'песок'), 4):
            place(x, i, enc(line))
        for suffix in ('З', 'W'):
            place(x, 8, enc('Следы: башмак отпечаток/'+suffix).ljust(96))
            check(lambda:look(b'dungeonmode/Default'), [])
            check(look, [(x, 8, 'Следы: отпечаток башмака/З')])
        for item in ('Следы: башмак отпечаток/ZZ', 'Мои следы: башмак отпечаток/З', 'Следы: Урист/З'):
            place(x, 8, enc(item).ljust(96))
            check(look, [])
        place(0, 1, enc(' з СЗ'))
        place(0, 11, enc(' [ E'))
        place(0, 12, enc(' U W'))
        check(bearings, [])  # No divider.
        place(0, 10, enc('├         ┤'))
        place(0, 13, enc(' [ WASD'))
        place(0, 14, enc('   N'))
        place(0, 21, enc('Следы видны: 14'))
        check(bearings, [(3, 11, 'В'), (3, 12, 'З')])
        place(0, 1, b' '*w)
        place(0, 11, enc(' [ E'))
        check(bearings, [])  # No confirmed upper compass panel.
    print('Look spoor, indentation and secondary compass passed at both widths')


def inspect_neighbour(height, direction):
    """Map panning and the action cursor have separate key bindings."""
    commands = [
        'ifkey dungeonmode/Default A_CLEAR_ANNOUNCEMENTS', 'wait 32', 'snap beforeLook',
        'ifkey dungeonmode/Default A_LOOK', 'wait 32', 'closehelp', 'wait 24',
    ]
    if direction:
        commands += [caption(height-8, 'Наведите курсор'), 'wait 12']
    commands += ['snap look', 'game origin adventure look cursor']
    if direction:
        commands += [f'ifkey dungeonmode/Look KEYBOARD_CURSOR_{direction}', 'wait 96']
    else:
        commands += ['ifkey dungeonmode/Look CURSOR_LEFT', 'wait 24']
    commands += [
        'snap aimed', 'game aimedTile adventure look cursor', 'ifkey dungeonmode/Look SELECT',
    ]
    if direction:
        # The menu grows with the number of possible actions. Its heading
        # can appear at a different height on the next visit.
        commands += ['wait 156', 'game optionsData adventure option_list']
    else:
        commands += ['wait 42']
    return commands + [
        'snap options', 'game target adventure option_list context_pos',
        'ifkey dungeonmode/OptionList LEAVESCREEN', 'wait 24',
        'ifkey dungeonmode/Look LEAVESCREEN', 'wait 24', 'snap finished',
    ]


def plan(case, profile, *, outside_steps=7):
    if case not in ('travel', 'outside', 'wall'):
        raise ValueError(case)
    _, _, w, h, _, _ = PROFILES[profile]
    world, commands = instructions('Hero', profile == 'Q')
    assert commands[-2:] == ['snap pets1', 'quit']
    commands.pop()
    commands += [
        f'click {w//2-5} {h-3}', 'wait 26', 'snap ready',
        f'click {w//2-9} {h-3}', 'until dungeonmode 1000', 'wait 160', 'snap intro',
        'closehelp', 'wait 40', 'until dungeonmode/Default', 'snap start',
        'travelobs terrain start', 'qaactors actors start', 'adreports notices start',
        'collectreports original',
    ]
    assert outside_steps in (0, 4, 7)
    walk = list(WALK)[:outside_steps] if case == 'outside' else []
    actions = [('weather', 'WEATHER'), ('temperature', 'TEMPERATURE'),
               ('tracks', 'DISPLAY_TRACKS'), ('first', 'FRESHEST_TRACK'),
               *((stage, 'MOVE_'+direction) for stage, (direction, _, _) in STEPS.items()),
               ('latest', 'FRESHEST_TRACK')]
    if walk:
        # Both door captures ended at (75,50,132), with two more indoor
        # cells and an outdoor ramp at (72,50,132). Residents can still
        # block the passage. Only count steps that actually happen.
        actions += [(stage, 'MOVE_W') for stage in walk]
        actions += [('air', 'WEATHER'), ('warmth', 'TEMPERATURE'), ('trail', 'FRESHEST_TRACK')]
    for stage, key in actions + [('search', 'SEARCH')]:
        survey = ' survey' if walk and stage in (*walk, 'latest', 'trail') else ''
        commands += [
            f'ifkey dungeonmode/Default A_{key}', 'wait 24', 'closehelp', 'wait 72' if walk else 'wait 32',
            f'snap {stage}', f'travelobs terrain {stage}{survey}', f'adreports notices {stage}',
        ]
    commands += ['qaactors actors finish', 'collectreports actual']
    if walk:
        # Inspect the occupied square without moving the cursor or opening
        # an action list. Keep the same name for paired PNG recordings.
        commands += [
            'ifkey dungeonmode/Default A_LOOK', 'wait 32', 'closehelp', 'wait 26',
            'until dungeonmode/Look', caption(h-8, 'Наведите курсор'), 'wait 24',
            'snap aimed', 'game currentTile adventure look cursor',
            'ifkey dungeonmode/Look LEAVESCREEN', 'wait 44',
            'until dungeonmode/Default', 'snap finished',
        ]
        if outside_steps == 7:
            commands.insert(commands.index('snap aimed')+1, 'travelobs terrain aimed')
    else:
        # The western cell proved to be a wall. The southern one is the
        # floor just crossed by the adventurer on the way north.
        commands += inspect_neighbour(h, {'travel':'DOWN', 'wall':'LEFT'}.get(case))
    commands += [
        'ifkey dungeonmode/Default A_ANNOUNCEMENTS', 'wait 32', 'closehelp', 'wait 120',
        'snap journal', 'adreports notices journal', 'quit',
    ]
    if case == 'outside':
        # The human start in playForeignWideC1 was at Glowphantoms. The
        # region survey fortAtlas1Wide107A places a stream at that site.
        commands[commands.index('click 12 16')] = 'pickhero HUMAN'
        commands[commands.index('travelobs terrain start')] += ' survey'
    return world, commands, None


def routes(observations, hero):
    """Find candidate paths on the recorded level. They are not movement evidence."""
    x, y, z = map(int, hero[3:6])
    cells = {}
    for row in observations:
        if row[:2] != [hero[0], 'map']:
            continue
        left, line, level = map(int, row[2:5])
        assert level == z and set(row[5]) <= set('io123~#?u')
        for i, tile in enumerate(row[5], left):
            assert (i, line) not in cells
            cells[i, line] = tile
    assert (x, y) in cells, 'no map survey at the starting position'
    todo = deque([(x, y, ())])
    seen = {(x, y)}
    paths = {}
    while todo:
        a, b, steps = todo.popleft()
        tile = cells[a, b]
        if tile == 'o':
            paths.setdefault('outside', steps)
        if tile in '123':
            paths.setdefault('shallow water', steps)
            continue
        for direction, dx, dy in STEPS.values():
            pos = (a+dx, b+dy)
            if pos not in seen and cells.get(pos) in ('i', 'o', '1', '2', '3'):
                seen.add(pos)
                todo.append((*pos, steps + (direction,)))
    return paths


def check_descriptions(evidence, sources):
    """Only score speakers actually present in the new conversation."""
    for label, (role, description) in DESCRIPTIONS.items():
        ids = {ident for ident, raw in sources.items() if raw.startswith(label)}
        seen = [(ident, text) for (_, _, ident), text in evidence.items() if ident in ids]
        for _, text in seen:
            assert role in text.lower(), (label, text)
            assert 'по имени крючковатый нос' not in text, text
        # A long exchange can leave room only for both professions. Check
        # the full description when the same speaker has multiple lines.
        if len({ident for ident, _ in seen}) > 1:
            assert any(description in text for _, text in seen), (label, seen)


def visible_marks(observations, counts, hero, panel):
    """Keep the game's visible count distinct from the map's recorded tracks."""
    blocks = {(row[0], *map(int, row[2:6])) for row in observations if row[1] == 'spoor'}
    present = {}
    for row in observations:
        if row[1] != 'mark':
            continue
        assert len(row) == 12, row
        flags = set(row[11].split(','))
        if 'present' not in flags:
            # The first detailed surveys also included empty cells. Their
            # type, age and ownership arrays are undefined in DF.
            continue
        x, y, z, event = map(int, row[2:6])
        assert (row[0], x//16*16, y//16*16, z, event) in blocks, row
        assert int(row[10]) >= 0
        stage = present.setdefault(row[0], {})
        assert (x, y, z) not in stage, row
        stage[x, y, z] = row
    for frame, count in counts.items():
        if count:
            assert present.get(frame), ('no recorded trace for visible counter', frame, count)
    nearby = present.get(hero[0], {})
    position = tuple(map(int, hero[3:6]))
    mark = nearby.get(position)
    label = next((line.strip() for line in panel if line.startswith('Следы: ')), '')
    if label:
        assert mark is not None, ('no footprint on inspected tile', position, label)
        if re.search(r'/[СЮВЗ]{1,2}(/|$)', label):
            assert 'has_direction' in mark[11].split(','), (mark, label)
    print('Recorded tracks near cursor', len(nearby), 'liquid prints',
          sum('liquid_print' in row[11].split(',') for row in nearby.values()),
          'at cursor', mark[6:] if mark else None, 'visible description', label or None)
    return label


def check(case, profile, tag, *, reports_only=False, terrain_only=False):
    """Return observed messages separately from situations absent on this map."""
    assert tag.isalnum() and tag.endswith(profile)
    folder = W / 'screens' / tag
    verify_profile(folder, profile)
    recorded = read(folder / 'plan.txt').splitlines()
    steps = sum(c.startswith('snap walk') for c in recorded)
    walk = list(WALK)[:steps] if case == 'outside' else []
    world, commands, _ = plan(case, profile, outside_steps=steps)
    if recorded[0] == 'tilecapture on':
        recorded = recorded[1:]
    stop = commands.index('collectreports actual')+1
    assert recorded[:stop] == commands[:stop], tag
    if reports_only or terrain_only:
        # The first run opened the log before using Look. The motion, weather
        # and search observations were already complete at this point.
        journal = commands.index('ifkey dungeonmode/Default A_ANNOUNCEMENTS')
        previous = [inspect_neighbour(PROFILES[profile][3], direction) + commands[journal:]
                    for direction in (None, 'LEFT')]
        assert (recorded[stop:stop+6] == commands[journal:journal+6] or
                recorded[stop:] in previous or recorded == commands), tag
    else:
        assert recorded == commands, tag
    meta = json.loads((folder / 'profile.json').read_text('utf8'))
    assert meta['trial'] == tag and meta['world'] == world and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(folder / 'plan.txt')
    status = read(folder / 'status.txt')
    assert 'selected local region20701 ' in status and 'verified region20701 year 30 ' in status

    def table(name):
        return [row.split('\t') for row in read(folder / (name + '.txt')).splitlines()]

    def screen(name, focus='Default'):
        header, *rows = read(folder / (name + '.txt')).splitlines()
        assert header.endswith('  dungeonmode/' + focus), (name, header)
        return ' '.join(' '.join(rows).split())

    observations = table('terrain')
    frames = {row[0]: row for row in observations if row[1] == 'hero'}
    if case == 'outside':
        assert 'verified race HUMAN slot ' in status and 'Человек,' in read(folder / 'hero.txt')
        areas = ['start', 'latest', *walk, 'trail'] if walk else ['start']
        paths = {stage:routes(observations, frames[stage]) for stage in areas}
        print(tag, 'candidate routes', {k:v for k,v in paths.items() if v})
        print(tag, 'observed outdoors', [name for name, row in frames.items() if row[7] == 'true'])
    if reports_only or terrain_only:
        frames.pop('returned', None)
    inspected = frames.pop('aimed') if steps == 7 else None
    more = [*walk, 'air', 'warmth', 'trail'] if walk else []
    assert list(frames) == ['start', 'weather', 'temperature', 'tracks', 'first', *STEPS,
                            'latest', *more, 'search']
    assert len({row[2] for row in frames.values()}) == 1
    texts = {stage: screen(stage) for stage in frames}
    texts['journal'] = screen('journal', 'Announcements')
    if walk:
        aim = screen('aimed', 'Look')
        cursor = dict(table('currentTile'))
        assert [cursor[a] for a in ('x', 'y', 'z')] == frames['search'][3:6], (cursor, frames['search'])
        if inspected:
            assert inspected[2:6] == frames['search'][2:6]
        # Archived walking captures can still show the older single action.
        assert any(hint in aim for hint in (
            'Наведите курсор и нажмите Enter для взаимодействия.',
            'Наведите курсор для осмотра. Нажмите Enter для действия.'))
        screen('finished')
        print(tag, 'observed the current cell', tuple(frames['search'][3:6]))
    actors = table('actors')
    for frame, stage in [('start', 'start'), ('search', 'finish')]:
        actor = next(r for r in actors if r[0] == stage)
        assert actor[1:5] == frames[frame][2:6], (stage, actor, frames[frame])
    for frame in frames.values():
        assert len(frame) == 14 and len(frame[13]) == 25, frame
        assert 0 <= int(frame[9]) <= 7 and (frame[9] == '0') == (frame[10] == 'dry'), frame
        assert frame[12] == {'0':'None', '1':'Rain', '2':'Snow'}[frame[13][12]], frame
    assert 'Следы видны:' not in texts['start']
    counts = {}
    for stage in ('tracks', 'first', *STEPS, 'latest', *more, 'search'):
        count = re.search(r'Следы видны: (\d+)', texts[stage])
        assert count, (stage, texts[stage])
        counts[stage] = int(count[1])
        if not any(row[:2] == [stage, 'spoor'] for row in observations):
            assert int(count[1]) == 0, (stage, count[1])
    if walk:
        left = PROFILES[profile][2]-96
        grid = read(folder/'aimed.txt').splitlines()[1:]
        trace = visible_marks(observations, counts, inspected or frames['search'],
                              [line[left:left+57] for line in grid[4:-10]])
        if not terrain_only:
            assert 'башмак отпечаток' not in trace, trace
            for name in (*frames, 'aimed', 'journal'):
                data = read(folder/(name+'.txt')).splitlines()[1:]
                if data[10].startswith('├         ┤'):
                    for line in data[11:20]:
                        assert not re.match(r'^ [^ ] [NWES] *$', line[:11]), (name, line[:11])
            if inspected:
                for stage in ('air', 'warmth', 'search'):
                    assert frames[stage][7] == 'true', ('still indoors', stage, frames[stage])
    previous = frames['first']
    moved = []
    motion = STEPS | {stage:WALK[stage] for stage in walk}
    for stage, (_, dx, dy) in motion.items():
        if stage == 'walk1':
            previous = frames['latest']
        current = frames[stage]
        change = tuple(int(current[i]) - int(previous[i]) for i in (3, 4))
        assert change in ((0, 0), (dx, dy)), (stage, previous, current)
        if change != (0, 0):
            moved.append(stage)
        previous = current
    assert moved, 'no verified map movement'
    print(tag, 'observed track counters', counts, 'steps', moved, 'weather',
          {s:frames[s][12] for s in ('weather', 'air') if s in frames},
          'records of blocks with spoor', sum(row[1] == 'spoor' for row in observations),
          'liquid tiles', [key for key, row in frames.items() if row[10] != 'dry'])
    before = {row[1] for row in table('original')}
    after = {row[1]: row[5] for row in table('actual') if row[1] not in before}
    notices = {}
    for frame, pane, index, ident, source, preview in table('notices'):
        if ident not in before:
            # A conversation can continue between the last movement and
            # the journal. Keep the extra lines separate from search IDs.
            after.setdefault(ident, source)
            assert source == after[ident], (ident, source, after[ident])
            key = frame, pane, ident
            notices.setdefault(key, []).append((int(index), preview or source))
    # One report can occupy two different line breaks in the journal and
    # the HUD. A visible final word alone is not proof of the whole report.
    shown, evidence = {}, {}
    for (frame, pane, ident), parts in notices.items():
        start = 0
        words = []
        for _, piece in sorted(parts):
            part = ' '.join(piece.split())
            at = texts[frame].find(part, start)
            if not part or at < 0:
                break
            words.append(part)
            start = at + len(part)
        else:
            text = ' '.join(words)
            evidence[frame, pane, ident] = text
            if len(text) > len(shown.get(ident, '')):
                shown[ident] = text
    search = [row for row in table('actual') if row[3].startswith('SEARCH_FOUND_') and row[1] not in before]
    verified = []
    for row in search:
        if row[3] == 'SEARCH_FOUND_NOTHING':
            msg = 'Вы всё тщательно обыскали, но ничего не нашли.'
        elif row[3] == 'SEARCH_FOUND_SOMETHING' and row[5] in (
                'Вы нашли маленькое существо.', 'Вы нашли несколько маленьких существ.'):
            msg = row[5]
        else:
            raise AssertionError(('unverified search outcome', row))
        assert evidence['search', '1', row[1]] == msg
        assert evidence['journal', '2', row[1]] == msg
        verified.append(msg)
    assert verified, 'no search result in both the HUD and the journal'
    if terrain_only:
        print(tag, 'verified search text', verified, 'other messages and target direction not checked')
        return counts
    for (frame, _, _), text in evidence.items():
        assert not re.search('[a-zA-Z]', text), (frame, text)
    check_descriptions(evidence, after)
    assert shown, 'no verified messages from the recorded adventure'
    print(tag, 'visible new reports', shown)
    if reports_only or walk:
        print(tag, 'adjacent action not checked')
        return shown

    def coord(name):
        pos = dict(table(name))
        return tuple(int(pos[k]) for k in ('x', 'y', 'z'))

    screen('beforeLook')
    screen('look', 'Look')
    aimed = screen('aimed', 'Look')
    x, y, z = map(int, frames['search'][3:6])
    assert coord('origin') == (x, y, z)
    if case == 'wall':
        assert coord('aimedTile') == (x-1, y, z) and 'Гладкая микроклиновая стена' in aimed
        screen('options')
        assert coord('target') == (-30000,)*3
        print(tag, 'observed the western wall, no action list')
        return shown
    options = screen('options', 'OptionList')
    expected = (x, y+1, z)
    assert tuple(map(int, frames['west'][3:6])) == expected
    assert coord('target') == coord('aimedTile') == expected, (
        tag, 'south cell', expected, 'cursor', coord('aimedTile'), 'menu', coord('target'))
    assert 'Что вы хотите сделать?' in options and '(Юг)' in options, options
    screen('finished')
    print(tag, 'verified action south of the adventurer', expected)
    return shown


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile', choices=PROFILES, nargs='?')
    parser.add_argument('tag', nargs='?')
    parser.add_argument('--case', choices=('travel', 'outside', 'wall'), default='travel')
    part = parser.add_mutually_exclusive_group()
    part.add_argument('--reports-only', action='store_true')
    part.add_argument('--terrain-only', action='store_true')
    args = parser.parse_args()
    if args.profile is None and args.tag is None:
        rendering()
    elif not args.tag:
        parser.error('specify both the profile and capture name')
    else:
        check(args.case, args.profile, args.tag, reports_only=args.reports_only, terrain_only=args.terrain_only)

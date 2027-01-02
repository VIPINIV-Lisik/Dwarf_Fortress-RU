"""Verify a native fight from character selection to the journal and unit sheet."""
from collections import defaultdict
import re
import sys

from common import W, read
from evidence import Evidence
from hd_capture import PROFILES, plan as read_plan, verify_profile
from hd_scenarios import hero
from test_adventure_text import initial
from test_fort_production import fields


def plan(case, profile):
    px, py, w, h, _, _ = PROFILES[profile]
    dx, dy = w - 192, h - 67
    if case == 'arena':
        # Empty title menu (no worlds), then the first native preset.
        original = read_plan('tryArena18')
        cmds = ['wait 48', 'snap main', f'click {w//2-2} {h-28}', 'until new_arena 600',
                'wait 26', 'snap arenaMap', 'click 6 5', 'wait 16', 'snap arenaChosen',
                f'click {w-39} {h-3}']
        # The equipment tabs stay on the left. Create is pinned to the right,
        # while the original 1280x800 arena used pixels relative to the map centre.
        for cmd in original[original.index('until dwarfmode/DWARF_ARENA 6000'):]:
            if cmd == 'click 122 7':
                cmd = f'click {w-38} 7'
            elif cmd.startswith('mappoint painting '):
                _, _, x, y, action = cmd.split()
                cmd = f'mappoint painting {int(x)+(px-1280)//2} {int(y)+(py-800)//2} {action}'
            cmds.append(cmd)
        return 0, cmds, None
    assert case == 'combat'
    # qavisitor places a specific visitor adjacent in this disposable copy.
    # The weapon, hit result, notifications and wounds come from the game.
    rows = read_plan('playFight114Wide')
    cmds = hero(profile)
    for cmd in rows[rows.index('until dungeonmode'):]:
        if cmd.startswith('click '):
            x, y = map(int, cmd.split()[1:])
            if (x, y) in ((110, 15), (118, 15), (107, 17), (118, 17)):
                cmd = f'click {x+dx} {y}'
            elif (x, y) in ((52, 60), (50, 53), (55, 29), (59, 29)):
                cmd = f'click {x+dx//2} {y+dy}'
            else:
                raise ValueError(cmd)
        cmds.append(cmd)
        if cmd == 'adreports hitEvent fight':
            cmds.append('collectreports nativeFight')
    return 20701, cmds, None


def rendered(rows):
    return ' '.join(' '.join(rows).split())


# Pinned pairs for archived renders only. A new capture must match directly.
ARCHIVED_ARENA = {
    19: ('Дварф 1 выпускает из рук железо болты [13].',
         'Дварф 1 выпускает из рук железные болты [13].'),
    32: ('Повреждение множества нервов, разрыв связки и разрыв сухожилия!',
         'Рассечение множества нервов, разрыв связки и разрыв сухожилия!'),
    33: ('Сила удара тянет левое запястье, разрывая в клочья мышцу, ушибая кость, '
         'разрывая в клочья мышцу и ушибая кость!',
         'Удар резко оттягивает левое запястье, дважды разрывая мышцу и дважды ушибая кость!'),
    36: ('Сила удара тянет левое колено!', 'Удар резко оттягивает левое колено!'),
    46: ('Повреждение артерии и разрыв сухожилия!', 'Разрыв артерии и разрыв сухожилия!'),
    47: ('Сила удара сгибает правый бедренный сустав, ушибая мышцу!',
         'Сила удара сгибает правый тазобедренный сустав, дважды ушибая мышцу!'),
}
ARCHIVED_FULL_HD = {
    4: ('Дварф 1 на время теряет ориентацию!', 'Дварф 1 оглушён!'),
    42: ('Сила удара тянет левый локоть!', 'Удар резко оттягивает левый локоть!'),
    48: ('Сила удара тянет правое колено!', 'Удар резко оттягивает правое колено!'),
    **dict.fromkeys((17, 33, 38), ('Сила удара тянет шею, разрывая в клочья кожу!',
                                  'Удар резко оттягивает шею, разрывая в клочья кожу!')),
}


def arena(folder, translate, previous=False):
    # The simulated combat varies. Associate every translated line with the
    # actual parent report, not a predetermined order or injury.
    reports = {int(r[1]): r[3:] for r in (
        row.split('\t', 5) for row in read(folder/'lastFight.txt').splitlines())}
    placements = read(folder/'painting.txt').splitlines()
    assert len(placements) == 5 and all(s.endswith(f'before {i} after {i+1}')
                                        for i, s in enumerate(placements))
    groups = defaultdict(list)
    for row in read(folder/'u5.txt').splitlines():
        _, _, num, raw, shown = row.split('\t')
        assert reports[int(num)][2] == raw, (num, raw)
        if shown.strip():
            groups[int(num), raw].append(shown.strip())
    assert groups and any(reports[n][0] == 'COMBAT_STRIKE_DETAILS' for n, _ in groups)
    archive = ARCHIVED_ARENA if previous else ARCHIVED_FULL_HD if folder.name=='liveArena2F' else {}
    assert archive.keys() <= {n for n, _ in groups}
    # This capture exposed the mixed-language extraction event. Verify the
    # archived wording and replay the very same source through the fixed Lua.
    dropped='Дварф 1 pulls out and роняет the {железо стрела}.'
    if folder.name=='liveArena2Q':
        assert (54,dropped) in groups
    failures = []
    for (n, raw), parts in groups.items():
        actual = ' '.join(parts)
        choices = {translate('announcement', raw, short) for short in (False, True)}
        if n in archive:
            historical, current = archive[n]
            assert actual == historical, (n, actual)
            actual = current
        if folder.name=='liveArena2Q' and n==54:
            assert actual==raw==dropped
            actual='Дварф 1 вытаскивает и роняет {железную стрелу}.'
            assert choices=={actual}, choices
        if actual not in choices or re.search('[a-zA-Z]{3,}', actual):
            failures.append((n, raw, actual, choices))
    assert not failures, (len(failures), failures[:3])
    print(folder.name, len(groups), 'arena messages matched to source reports')


def combat(folder, translate, previous=False):
    t = Evidence(folder.name)
    for key in ('adjPeople', 'adjAfterHit'):
        subject, = [r for r in t.table(key) if r[1] == '56']
        assert subject[8] == 'тикут ликотэстил' and subject[10] == '326', subject
    assert fields(folder, 'bodyFields')['active_id'] == '56'
    _, _, target = t.snap('optionsBlow')
    assert any('Цель — верхняя часть тела' in line for line in target), t.trial
    rows = [r for r in t.table('hitEvent') if r[0] == 'fight' and r[1] == '1']
    assert rows, t.trial
    groups = defaultdict(list)
    for _, _, _, num, source, line in rows:
        groups[num, source].append(line)
    raw = rows[0][4]
    missed = raw == 'Вы промахиваетесь по королева-консорту Тикут Ликотэстил!'
    if not previous:
        reports = {r[1]: (r[3], r[5]) for r in t.table('nativeFight')}
        for num, source in groups:
            assert reports[num][1] == source, (num, source, reports[num])
        expected = 'COMBAT_DODGE' if missed else 'COMBAT_STRIKE_DETAILS'
        assert reports[rows[0][3]][0] == expected, reports
    messages = []
    for (num, source), parts in groups.items():
        full = translate('announcement', source, False)
        short = translate('announcement', source, True)
        assert full and not re.search('[a-zA-Z]{3,}', full), (num, full)
        assert rendered(parts) in (full, short), (num, parts, full, short)
        messages.append(full)
    first = messages[0]
    if missed:
        assert first == 'Вы промахиваетесь по супруге короля (Тикут Ликотэстил)!', first
    else:
        assert 'Тикут Ликотэстил' in raw and 'в верх тела' in raw, raw
        # Cutting verbs take the body part as a direct object.
        if raw.startswith(('Вы рубите ', 'Вы полосуете ', 'Вы режете ')):
            assert 'супруге короля (Тикут Ликотэстил) верхнюю часть тела' in first, first
        else:
            assert 'супругу короля (Тикут Ликотэстил)' in first and 'в верхнюю часть тела' in first, first
    w, h, log = t.snap('log')
    x = w//2 - 49
    top = rendered(s[x:x+98] for s in log[7:15])
    journal = rendered(s[x:x+98] for s in log[h//2:h-5])
    assert top == rendered(r[5] for r in rows), (top, rows)
    assert journal == 'Сообщения Готово ' + rendered(messages), (journal, messages)
    _, _, health = t.snap('wounds')
    wounds = rendered(s[w-96:] for s in health[19:h-4])
    if missed:
        assert wounds == 'Нет ран', wounds
    else:
        assert 'Верхняя часть тела —' in wounds and '· ' in wounds, wounds
    assert t.result('combat-hd')
    print(t.trial, 'miss' if missed else 'strike', len(messages), 'messages and wounds verified')


def check(case, profile, tag):
    folder = W/'screens'/tag
    verify_profile(folder, profile)
    _, _, _, translate = initial()
    if case == 'arena':
        arena(folder, translate)
    else:
        assert case == 'combat'
        combat(folder, translate)


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        if arg == '--archive':
            _, _, _, fn = initial()
            arena(W/'screens/tryArena18', fn, True)
            combat(W/'screens/playFight114BW', fn, True)
        else:
            check(*arg.split(':'))

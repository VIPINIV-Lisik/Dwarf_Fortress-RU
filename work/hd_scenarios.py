"""Use the same inputs for the working copy and for the installed HD package."""
import re
import traceback

from hd_capture import PROFILES, execute, instructions, plan


MODES = ('legends', 'adventure', 'fortress', 'items', 'coins', 'journal', 'stonework')
ADVENTURE = {
    'adventure': 'playRelease',
    'coins': 'playCoinWide',
    'journal': 'playJournalWide',
    'species': 'playSpeciesWide',
}
FORTRESS = {
    'fortress': 'fortOrdersFindWide',
    'items': 'playDyeWide',
    'stonework': 'fortStoneworkWide',
}
OBSERVATIONS = {
    'old': 'artifacts', 'new': 'artifacts',
    'embark': 'tutorial', 'tutorial': 'tutorial', 'intro': 'tutorial', 'expedition': 'tutorial',
    'dialogue': 'dialogue', 'ruler': 'dialogue', 'cancel': 'cancel',
    'travel': 'travel', 'outside': 'travel', 'combat': 'combat', 'arena': 'combat',
    'world': 'world', 'names': 'names', 'settings': 'settings', 'perform': 'perform',
    'legendexit': 'settings', 'weather': 'weather',
}


def legends(profile):
    """Open one biography and follow an actual link before the five sample pages."""
    world, rows = instructions('Leg', profile == 'Q')
    assert rows.pop() == 'quit'
    _, _, w, h, _, _ = PROFILES[profile]
    people = f'click {w//2 - 25} {h - 49}'
    rows += ['tab 0', 'wait 16', people, 'wait 32', 'legpos 1 402', 'click 9 43',
             'wait 16', 'legend subject 1 412', 'snap bio', 'legfollow 20', 'wait 12',
             'snap city', 'legend destination']
    for pos in (0, 114, 122, 354, 653):
        start = pos // 17 * 17
        rows += ['tab 0', 'wait 16', people, 'wait 32', f'legpos 1 {start}',
                 f'click 9 {13 + 3*(pos-start)}', 'wait 16', f'legend lex1p{pos} 1 {pos}']
    return world, rows + ['quit']


def hero(profile):
    """Use the same starter and world for the journal, coins and bestiary."""
    _, _, width, height, _, _ = PROFILES[profile]
    dx, dy = (width-192)//2, height-67
    raw = plan('playCoinWide')
    commands = ['wait 32']
    for cmd in raw[:raw.index('until dungeonmode')]:
        if cmd == 'click 75 36':
            cmd = 'picklocal region20701'
        elif cmd.startswith('click '):
            _, col, row = cmd.split()
            x, y = int(col), int(row)
            if x > 12:
                x += dx
            if y in (19, 36, 64):
                y += dy
            cmd = f'click {x} {y}'
        commands.append(cmd)
    return commands


def fortress(mode, profile):
    """Keep the original map pixels. Only right-aligned panel clicks move."""
    world, start = instructions('Fort', profile == 'Q')
    rows = ['wait 36'] + start[start.index('snap main'):start.index('snap rFort')+1]
    rows.append('savecheck region1 50')
    raw = plan(FORTRESS[mode])
    right = PROFILES[profile][2] - 192
    anchors = {
        'fortress': {(159, 8), (155, 9), (137, 12), (141, 12), (145, 12)},
        'items': {(109, 15), (147, 21)},
        'stonework': {(95, 14), (110, 8), (97, 12), (137, 6), (56, 6),
                      (82, 6), (132, 12), (102, 30), (146, 13)},
    }[mode]
    first = 'snap fort' if mode == 'items' else 'snap rFort'
    for cmd in raw[raw.index(first)+1:]:
        if cmd.startswith('click '):
            x, y = map(int, cmd.split()[1:])
            if (x, y) in anchors:
                cmd = f'click {x+right} {y}'
            elif mode == 'fortress' and (x, y) == (84, 9):
                cmd = f'click {x+right//2} {y}'
        if mode == 'fortress' and cmd == 'snap restoreTraits':
            rows.extend(['wait 18', cmd, 'game reopened info work_orders conditions wq item_conditions 0',
                         'game currentOrder info work_orders conditions wq'])
        else:
            rows.append(cmd)
    return world, rows


def scenario(mode, profile):
    if profile not in PROFILES:
        raise ValueError(profile)
    if mode == 'legends':
        return legends(profile)
    if mode in ADVENTURE:
        rows = plan(ADVENTURE[mode])
        if mode == 'species':
            i = rows.index('speciesgrid 0')
            intro = ['snap nativeBeasts0', 'adlog nativeJournal0']
            for j in range(4):
                intro += [f'fields beast{j} bestiary_entry {j}', f'fields kind{j} bestiary_entry {j} ck']
            for start in range(12, 150, 12):
                intro += [f'adlogpage bestiary {start}', 'wait 20',
                          f'snap nativeBeasts{start}', f'adlog nativeJournal{start}']
            intro += ['adlogpage bestiary 0', 'wait 22', 'snap backToBeasts']
            rows[i:i] = intro
            assert rows[-1] == 'quit' and rows[-2] == 'snap specimen1104'
            rows[-1:] = [s for n in range(1116,1257,12)
                         for s in (f'speciesgrid {n}', f'snap specimen{n}')] + ['quit']
        return 20701, hero(profile) + rows[rows.index('until dungeonmode'):]
    if mode in FORTRESS:
        return fortress(mode, profile)
    raise ValueError(mode)


def parse_tag(tag):
    m = re.fullmatch(r'live([A-Za-z]+)[0-9]+([FQ])', tag)
    if not m:
        raise ValueError(tag)
    return m[1].lower(), m[2]


def run(tag, pictures=()):
    if tag.startswith('hd'):
        kind = re.fullmatch(r'hd([A-Za-z]+)[0-9]+([FQ])', tag)
        if not kind:
            raise ValueError(tag)
        execute(tag, *instructions(kind[1], kind[2] == 'Q'), pictures=pictures)
        return
    mode, profile = parse_tag(tag)
    if mode == 'kinds':
        # Match the saved caste IDs, then mark and restore a display-only title.
        world, cmds = scenario('species', profile)
        cmds = cmds[:cmds.index('adlog nativeJournal0')+1]
        cmds += ['bestiaryids nativeKinds', 'snap kindBefore', 'bestiarycaption mark',
                 'snap kindProbe', 'bestiarycaption restore', 'snap kindAfter',
                 'bestiarycaption verify']
        execute(tag, world, cmds + ['quit'], detail=False, pictures=pictures)
        return
    if mode in OBSERVATIONS:
        # All probe scripts use this public interface. Do not invent a
        # passing observation when only the click sequence completed.
        probe = __import__('test_hd_'+OBSERVATIONS[mode])
        world, cmds, generated = probe.plan(mode, profile)
        details = mode in ('cancel', 'intro', 'settings', 'world', 'legendexit', 'expedition')
        execute(tag, world, cmds, detail=details, generated=generated, timeout=450, pictures=pictures)
        probe.check(mode, profile, tag)
    else:
        execute(tag, *scenario(mode, profile), detail=False, pictures=pictures,
                timeout=450 if mode == 'stonework' else 240)
        from test_hd_gameplay import check
        check(tag)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--png', help='Comma-separated names of snap commands to capture in a dummy SDL window')
    parser.add_argument('trials', nargs='+')
    args = parser.parse_args()
    pictures = args.png.split(',') if args.png else ()
    failed = []
    for name in args.trials:
        try:
            run(name, pictures)
        except Exception:
            traceback.print_exc()
            failed.append(name)
    if failed:
        raise SystemExit('Incomplete: '+', '.join(failed))

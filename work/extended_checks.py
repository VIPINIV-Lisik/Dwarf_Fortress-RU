"""Replay QA on copied worlds. Requires the local game and recorded fixtures."""
import argparse
import re

from common import W, enc, read
from hd_capture import execute, plan, verify_profile
from test_audit_screens import measure, screen, tab, verify_pixels


def routes():
    yield 'MouseU', 91, plan('auditMouseU')
    yield 'WideL', 91, plan('auditWideL')
    for route, base in [('Diary', 'playDiaryWide'), ('Talk', 'tryTalk8'),
                        ('Fight', 'playFightWide'), ('Field', 'playFieldWide')]:
        # A trailing blank clears the conversation search box.
        commands = ['wait 55'] + [('setfilter dialog ' if step == 'setfilter dialog' else step)
                                  for step in plan(base)]
        load = commands.index('until dungeonmode')
        commands[load] = 'until dungeonmode 1650'
        if route == 'Fight':
            end = commands.index('adreports hitEvent fight')
            assert commands[end-3:end] == ['wait 255', 'closehelp', 'wait 90']
            commands[end-3:end] = ['wait 515', 'closehelp', 'wait 335']
        yield route + 'F', 20701, commands
        if route == 'Talk':
            start = commands[:commands.index('chatdata choiceData topics')+1]
            query = 'setfilter dialog ' + ' '.join(map(str, enc('беды')))
            story = start + [
                'click 111 23', 'wait 12', query, 'wait 14', 'key SELECT', 'wait 14',
                'snap pick', 'chatdata choices pick', 'click 67 26', 'wait 60',
                'snap trouble', 'chatdata choices trouble', 'adreports trail ask', 'wait 60',
                'snap reply', 'adreports trail answer', 'key A_WAIT', 'wait 24', 'snap more',
                'adreports trail next']
            for step in range(12):
                story += ['key A_WAIT', 'wait 19', f'snap reply{step}', f'adreports trail a{step}']
            story += ['key A_LOG', 'wait 24', 'closehelp', 'wait 24', 'key A_LOG_AGREEMENTS',
                      'wait 22', 'snap agreements', 'key A_LOG_EVENTS', 'wait 22', 'snap events', 'quit']
            yield 'TroubleF', 20701, story
    # The younger world has no temples. Start as a Chosen dwarf in year 65.
    fate, diary = plan('advChosenDwarfWide'), plan('playDiaryWide')
    chosen = ['wait 55'] + fate[:fate.index('lifecheck home')]
    chosen += diary[diary.index('snap hero'):diary.index('until dungeonmode')]
    chosen += [
        'until dungeonmode 640', 'wait 92', 'snap advOk', 'closehelp', 'wait 42', 'snap advFull',
        'adreports trail start', 'world popup status popups 0', 'click 96 37', 'wait 46',
        'snap delivered', 'key A_WAIT', 'wait 38', 'snap after', 'click 96 37', 'wait 44',
        'snap second', 'key A_LOG', 'wait 32', 'snap journalTip', 'closehelp', 'wait 32',
        'key A_LOG_AGREEMENTS', 'wait 35', 'snap contracts', 'key A_LOG_EVENTS', 'wait 35',
        'snap events', 'quit']
    yield 'ChosenF', 20832, chosen


def check(folder, route, commands):
    verify_profile(folder, route[-1])
    assert (folder/'plan.txt').read_text('ascii').splitlines() == commands
    frames = {cmd.split()[1] for cmd in commands if cmd.startswith('snap ')}
    for frame in sorted(frames):
        # Ignore the internal focus name on the first line and the original
        # publisher, local save folder and keyboard labels in the capture.
        for line in read(folder/(frame+'.txt')).splitlines()[1:]:
            content = line.replace('Bay 12 Games', '').replace('Папка: region1', '')
            words = set(re.findall(r'[A-Za-z]{3,}|\b(?:in|of|to)\b', content)) - {'Tab', 'Enter', 'Alt', 'ESC'}
            assert not words, (folder.name, frame, line.strip())
    status = (folder/'status.txt').read_text('utf8')
    if route == 'MouseU':
        verify_pixels(folder, (3840, 2160))
        screen(folder, 'materials', '174 x 65', 'dwarfmode/Building/PickMaterials', 'Гранит')
        build = read(folder/'buildings.txt')
        assert 'Carpenters 96 119 180 0/3 1' in build.split('queued time')[1].split('built time')[0]
        assert 'Carpenters 96 119 180 3/3 0' in build.split('built time')[1]
        tab(folder, 'workshop', '174 x 65', 'Tasks')
        tab(folder, 'workers', '174 x 65', 'Workers')
    elif route == 'WideL':
        verify_pixels(folder, (3440, 1440))
        screen(folder, 'noble', '245 x 68', 'dwarfmode/Info/ADMINISTRATORS/', 'Главный лекарь')
        screen(folder, 'stocks', '245 x 68', 'dwarfmode/Stocks', 'Мешки', 'Ящики')
        print('Wide fortress, draws and ms', measure(status, 'dwarfmode/Default'))
    else:
        assert 'advFull dungeonmode/Default' in status
        if route == 'TalkF':
            assert 'rumors dungeonmode/Conversation' in status
            assert 'pickedRumor dungeonmode/Conversation' in status
            assert 'afterwards dungeonmode/Default' in status
        elif route == 'TroubleF':
            assert 'Расспросить о местных бедах' in read(folder/'pick.txt')
            assert 'agreements adventure_log' in status and 'events adventure_log' in status
            assert 'Это случилось' in read(folder/'events.txt')
        elif route == 'DiaryF':
            for name in ('AGREEMENTS', 'PEOPLE', 'SITES', 'EVENTS', 'BESTIARY', 'ARTIFACTS'):
                assert f'tab{name} adventure_log' in status
        elif route == 'FightF':
            assert 'combatOpts dungeonmode/Attack' in status and 'afterHit dungeonmode/Default' in status
            assert 'describe dungeonmode/ViewSheets/UNIT/Health/Description' in status
        elif route == 'FieldF':
            assert 'outJUMP2 dungeonmode/Jump' in status and 'outACTION dungeonmode/Default' in status
        elif route == 'ChosenF':
            assert 'verified region20832 year 65' in status and 'contracts adventure_log' in status
            text = ' '.join(read(folder/'advFull.txt').split())
            assert 'орудием смерти' in text and 'Место встречи — Собор Соков' in text
            assert 'предложили свои услуги Личиночному Братству' in text
            assert 'Муп просит, чтобы вы служили общине Личиночное Братство' in ' '.join(
                read(folder/'contracts.txt').split())
            assert 'Новая должность — барон' in ' '.join(read(folder/'events.txt').split())
    print(folder.name, len(frames), 'screens verified', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefix')
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    if not args.prefix.isalnum() or not __debug__:
        parser.error('Expected an alphanumeric label and Python without -O')
    for route, world, steps in routes():
        name = args.prefix + route
        folder = W/'screens'/name
        if args.record:
            execute(name, world, steps, detail=False, timeout=420)
        check(folder, route, steps)

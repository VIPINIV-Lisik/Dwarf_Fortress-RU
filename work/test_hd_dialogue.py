"""Scenario 10. Ask for a guide or a local ruler and verify the reports and log.

The disposable region20701 fixture uses qavisitor to move the existing visitor
Tikut (unit 56, historical figure 326) next to the hero. The hero calls out
through the conversation menu. No answer or agreement is injected. The abduction
of Sarvesh, event 1060, is already known before the request.
"""
import argparse
import json
import re

from common import BUILD, W, dec, digest, enc, read
from hd_capture import PROFILES, plan as stored_plan
from screens import verify_finished, verify_overlay
from test_hd_artifacts import same_build


TARGET = 'Сарвеш Столборумянецева'
NATIVE = 'Сарвеш Итебумер'
VISITOR = 'Тикут Ликотэстил'
VISITOR_ALIAS = 'Тикут Чернилекружева'
REQUEST = 'Проводите меня к дварфу по имени ' + TARGET
EVENT = 'Похищение — ' + TARGET
DUTY = 'Простите. Долг велит мне остаться здесь.'
DISPLAY_REQUEST = 'Вы: Прошу, проводите меня туда, где ' + TARGET + '.'
KNOWN = [('250', '0', 'сарвеш Postblushes'), ('326', '0', 'тикут Inkwhirled'),
         ('84', '1', 'стосбуб Wererumor')]
RULER_IDS = '196 325 326 350'
RULER_TOPIC = 'Расспросить о местном правителе'
RULER_REQUEST = 'Расскажите мне о вашем правителе.'
RULER_PEOPLE = [('196', '1', 'эруш Shotreleased'), ('325', '1', 'зон Keysenses'),
                ('326', '0', 'тикут Inkwhirled'), ('350', '1', 'кубук Wheeledguises')]
BARON = 'Эруш Стрелоотпущеннов'
RULER_SOURCE = ('The королева-консорт ' + VISITOR + ': Заботливая Арена rules Тихокирка.  '
                'Мы во всём правы.  Резиденция ' + BARON + ' тоже находится здесь.')
RULER_PREFIX = ('Королева-консорт ' + VISITOR + ': Заботливая Арена правит поселением «Тихокирка». '
                'Мы во всём правы. ')
RULER_REPLY = RULER_PREFIX + BARON + ' тоже имеет здесь резиденцию.'
OLD_RULER_SHA = 'fca54ac7a71fadf3e480704e95f4e7b6c3456537ad37aa006c9dc0d9653dcee6'
OLD_RULER_REPLY = RULER_PREFIX + 'Здесь также находится резиденция сообщества «' + BARON + '».'


def diary(stage):
    commands = [
        'key A_LOG', 'wait 28', 'closehelp', 'wait 21', 'key A_LOG_AGREEMENTS', 'wait 20',
        'snap agreements' + stage, 'adlog diary' + stage,
        'key A_LOG_EVENTS', 'wait 24', 'adlogpage events 24', 'wait 25',
        'snap events' + stage, 'adlog entries' + stage,
    ]
    # Inspect the underlying entries as well as the visible text. The index
    # can shift if the hero learns another name or event during the dialogue.
    commands += [f'fields event{stage}{i} adventure_log_event {i}' for i in range(26, 30)]
    commands += ['key A_LOG_PEOPLE', 'wait 22', 'adlogpage people 23', 'wait 23',
                 'snap people' + stage, 'adlog peopleData' + stage]
    for i in range(22, 36):
        commands += [f'fields person{stage}{i} histfig_entry {i}',
                     f'fields identity{stage}{i} histfig_entry {i} hf']
    return commands + ['key LEAVESCREEN', 'wait 21']


def ruler_diary(stage):
    commands = ['key A_LOG', 'wait 28', 'closehelp', 'wait 21', 'key A_LOG_PEOPLE', 'wait 24']
    # The king, mayor and baron occupy different offices. Read the actual
    # figure ID and title on each row, on both sides of the conversation.
    for pos in (12, 24):
        label = f'people{pos}{stage}'
        commands += [f'adlogpage people {pos}', 'wait 31', 'snap ' + label, 'adlog log' + label]
        for i in range(pos, pos + 12):
            commands += [f'fields person{stage}{i} histfig_entry {i}',
                         f'fields identity{stage}{i} histfig_entry {i} hf']
    commands += [
        'key A_LOG_ENTITIES', 'wait 34', 'adlogpage entities 0', 'wait 31',
        'snap groups' + stage, 'adlog groupData' + stage,
        'key A_LOG_SITES', 'wait 34', 'adlogpage sites 12', 'wait 31',
        'snap towns' + stage, 'adlog townData' + stage, 'key LEAVESCREEN', 'wait 21',
    ]
    return commands


def plan(case, profile):
    """Return the input for hd_capture.execute. This module never starts DF."""
    assert case in ('dialogue', 'ruler') and profile in PROFILES
    intro = stored_plan('playCoinWide')
    intro = intro[:intro.index('snap advFull') + 1]
    intro[intro.index('click 75 36')] = 'picklocal region20701'
    if profile == 'Q':
        adjusted = {
            'click 89 36': 'click 84 37', 'click 94 26': 'click 89 26',
            'click 94 19': 'click 89 20', 'click 94 64': 'click 89 65',
            'click 6 64': 'click 6 65', 'click 91 64': 'click 86 65',
            'click 60 14': 'click 55 14', 'click 87 64': 'click 82 65',
        }
        intro = [adjusted.get(cmd, cmd) for cmd in intro]
    names = '250 326 84' if case == 'dialogue' else RULER_IDS
    log = diary if case == 'dialogue' else ruler_diary
    commands = ['wait 32'] + intro + ['savecheck region20701 30', 'qahfnames knownBefore ' + names]
    commands += log('Before')
    # Same visitor setup as tryVisit7. Capture actual participants on both
    # sides of the move and again after the player's request.
    commands += [
        'qaactors visit before', 'qavisitor 56', 'qaactors visit nearby',
        'key A_WAIT', 'wait 200', 'closehelp', 'wait 46', 'key A_WAIT', 'wait 220',
        'closehelp', 'wait 32', 'qaactors visit ready', 'snap near',
        'key A_TALK', 'wait 15', 'closehelp', 'wait 15', 'snap list', 'chatdata choices list',
        'sayto crowd', 'wait 22', 'snap greet', 'chatdata choices greet',
        'topic 60 optional', 'wait 22', 'snap topics', 'chatdata choices topics',
    ]
    if case == 'dialogue':
        commands += [
            'topic 3', 'wait 16', 'snap together', 'chatdata choices together',
            'topic 33', 'wait 16', 'snap guide', 'chatdata choices guide',
        ]
    commands += [
        'qavisitor 56', 'wait 9', 'qaactors visit request', 'adreports said before',
        'topic 80' if case == 'dialogue' else 'topic 115',
        'wait 100', 'closehelp', 'wait 38', 'snap answer',
        'chatdata choices answer', 'adreports said answer', 'qaactors visit after',
        'qahfnames knownAfter ' + names, 'collectreports reports',
    ]
    # Open the message history last. It stays open after LEAVESCREEN on
    # some screens, while leaving the adventurer's log is deterministic.
    if case == 'ruler':
        commands += ['ifkey dungeonmode/Conversation LEAVESCREEN', 'wait 17']
    commands += log('After')
    commands += [
        'key A_ANNOUNCEMENTS', 'wait 30', 'closehelp', 'wait 24',
        'snap journal', 'adreports said journal',
    ]
    return 20701, commands + ['quit'], None


def table(folder, name):
    return [s.split('\t') for s in read(folder / (name + '.txt')).split('\n') if s]


def participants(folder, stages):
    actors = table(folder, 'visit')
    for stage in stages:
        rows = [r for r in actors if r[0] == stage]
        for unit, person, full in ((56, 326, VISITOR), (52, 250, NATIVE)):
            row, = [r for r in rows if int(r[1]) == unit]
            assert int(row[10]) == person and row[8].title() == full, (stage, row)
            if unit == 56 and stage in ('nearby', 'request'):
                hero = list(map(int, rows[0][2:5]))
                visitor = list(map(int, row[2:5]))
                assert hero[2] == visitor[2] and max(abs(a - b) for a, b in zip(hero, visitor)) == 1


def guide(folder, name):
    rows = table(folder, name + 'Meta')
    for topic, kind, expected in (
        ('topics', 3, 'Позвать собеседника с собой'),
        ('together', 33, 'Попросить проводить вас к нужному месту'),
        ('guide', 80, REQUEST),
    ):
        row = next(r for r in rows if r[0] == topic and int(r[3]) == kind)
        assert row[8] == expected and expected in read(folder / (topic + '.txt')), (folder, topic, row)
        if kind == 80:
            assert row[4:8] == ['250', '-1', '0', '0'], row
            print(folder.name, 'selected guide target:', row[4], row[8])


def archive():
    from leg_corpus import Page
    from staging.generator.survey import load
    from test_grammar import lua_init

    root = W / 'screens'
    _, objects, events, get = load(9)
    record, = [e for e in events if e['id'] == '1060']
    assert record['kind'] == 'HIST_FIGURE_ABDUCTED' and record['y'] == '14'
    assert (record['target'], record['snatcher'], record['site']) == ('250', '84', '6')
    for ident, sex, translated in KNOWN:
        entry = objects['hf'][ident]
        assert (entry[0], entry[-1]) == (sex, translated)
    # Figure 326 has UI index 325. Tikut Atisbal (id 241) is another person.
    positions = {r[3]: r[2] for r in get('properties') if r[:2] == ['ui', 'hf']}
    for ident, native, alias in [('250', NATIVE, TARGET), ('326', VISITOR, VISITOR_ALIAS)]:
        assert objects['hf'][ident][-2].title() == native
        page = Page(root / 'tryBook5' / f'lex1p{positions[ident]}.txt')
        assert page.title.startswith(f'{native}, "{alias}",'), page.title
        if ident == '250':
            event = page.paras[1]
            assert 'was abducted from' in event.text and list(event.links) == [('0', '250'), ('1', '6'), ('0', '84')]
    guide(root / 'playTalk114FinalW', 'choiceData')
    participants(root / 'tryVisit7', ('before', 'after', 'near'))
    assert VISITOR in read(root / 'tryVisit7' / 'ask.txt')
    diary_capture = root / 'playAlmanacWideP14'
    assert EVENT in read(diary_capture / 'events24.txt')
    names = read(diary_capture / 'people24.txt')
    assert TARGET in names and VISITOR_ALIAS in names
    assert "I'm sorry.  My duty is here.\t" + DUTY in read(BUILD / 'df-ru' / 'exe_dict.txt').splitlines()
    print('Independent records confirm the historical event and names. No agreement inferred.')
    assert objects['site']['6'][1:3] == ['9', '10']
    history = {e['id']: e for e in events}
    for event, person, group, title in [('1733', '196', '9', '18'), ('1735', '325', '9', '0'),
                                        ('1739', '326', '10', '9'), ('2183', '350', '9', '0')]:
        r = history[event]
        assert r['kind'] == 'ADD_HF_ENTITY_LINK' and r['link_type'] == '10'
        assert (r['histfig'], r['civ'], r['position_id']) == (person, group, title)
    assert history['2115']['kind'] == 'HIST_FIGURE_DIED' and history['2115']['victim_hf'] == '325'
    assert history['2115']['y'] == '29' and history['2183']['y'] == '30'
    for ident, sex, translated in RULER_PEOPLE:
        entry = objects['hf'][ident]
        assert (entry[0], entry[-1]) == (sex, translated)
    _, _, _, tr = lua_init()
    for profile in 'FQ':
        sample = root / ('liveRuler1' + profile)
        ruler_diary_ids(sample, 'Before', lambda name, _: read(sample / (name + '.txt')))
        source, old = reports(sample, 'journal', 2)[4]
        assert source == RULER_SOURCE and old == OLD_RULER_REPLY
        for short in (False, True):
            output = dec(tr[b'announcement'](enc(source), short))
            assert output == RULER_REPLY, output
    print('Local government and the baron matched by ID. Both initial answers replayed.')


def reports(folder, stage, source):
    phrases = {}
    for label, kind, _, key, raw, text in table(folder, 'said'):
        if label == stage and kind == str(source) and key != '-1':
            original, parts = phrases.setdefault(int(key), (raw, []))
            assert original == raw
            if text:
                parts.append(text)
    return {key: (raw, ' '.join(parts) or raw) for key, (raw, parts) in phrases.items()}


def conversation(folder, journal):
    # Match the raw report id to both its short-lived notification and the
    # permanent message history. Do not count Tikut's earlier greeting.
    original = {int(r[1]): r[5] for r in table(folder, 'reports') if r[3] == 'REGULAR_CONVERSATION'}
    said, news = reports(folder, 'answer', 1), reports(folder, 'journal', 2)
    before = reports(folder, 'before', 1)
    requests = [key for key, (_, text) in news.items() if key not in before and text.startswith('Вы:')
                and 'проводите' in text.lower() and any(name in text for name in (TARGET, NATIVE))]
    assert len(requests) == 1, (folder, requests, news)
    key = requests[0]
    raw, text = news[key]
    assert raw == original[key] and said.get(key) == (raw, text)
    assert ' '.join(text.split()) in journal and not re.search('[a-zA-Z]', text), text
    assert 'проводите меня в Сарвеш' not in text, text
    if raw == 'Вы: Прошу, проводите меня в ' + TARGET + '.':
        assert text == DISPLAY_REQUEST, text
    replies = []
    for idx, (source, reply) in news.items():
        if idx <= key or VISITOR + ':' not in source:
            continue
        assert original[idx] == source and VISITOR + ':' in reply
        assert ' '.join(reply.split()) in journal and not re.search('[a-zA-Z]', reply), reply
        if source.endswith(DUTY):
            assert reply == 'Королева-консорт ' + VISITOR + ': ' + DUTY, reply
        if idx in said:
            assert said[idx] == (source, reply)
        replies.append(reply)
    print(folder.name, text)
    print('Recorded reply:', replies or 'not observed')
    return replies


def diary_ids(folder, stage):
    # Journal order depends on the hero. Read each title's own hf.id
    # instead of trusting a fixed row or the name's first word.
    rows = {}
    for i in range(22, 36):
        entry = dict(table(folder, f'person{stage}{i}'))
        if entry['p_list_name'] in (TARGET, VISITOR_ALIAS):
            ident = dict(table(folder, f'identity{stage}{i}'))['id']
            assert ident not in rows
            rows[ident] = entry['p_list_name']
    assert rows == {'250': TARGET, '326': VISITOR_ALIAS}, (folder, stage, rows)


def ruler_diary_ids(folder, stage, screen):
    roles = {
        '196': (BARON, 'Барон (Тихокирка).'),
        '326': (VISITOR_ALIAS, 'Староста («Заботливая Арена»).'),
        '350': ('Кубук Колесоличинов', 'Король («Праведное Золото»).'),
    }
    found = {}
    for pos in (12, 24):
        name = f'people{pos}{stage}'
        body = screen(name, 'adventure_log')
        entries = {int(r[1]): r[4] for r in table(folder, 'log' + name) if r[0] == 'histfig_entry'}
        for i in range(pos, pos + 12):
            person = dict(table(folder, f'identity{stage}{i}'))['id']
            if person not in roles:
                continue
            alias, role = roles[person]
            row = dict(table(folder, f'person{stage}{i}'))
            assert row['p_list_name'] == alias and role in entries[i], (stage, person, row, entries[i])
            assert alias in body and role in body and person not in found
            found[person] = alias, role
    assert found == roles, (folder, stage, found)
    groups = screen('groups' + stage, 'adventure_log')
    assert 'Праведное Золото' in groups and 'Заботливая Арена' in groups
    towns = screen('towns' + stage, 'adventure_log')
    town, = [r for r in table(folder, 'townData' + stage) if r[:2] == ['site_entry', '15']]
    assert 'Тихокирка' in towns and 'Столица цивилизации «Праведное Золото».' in towns
    assert 'Под властью сообщества «Заботливая Арена».' in town[4]


def ruler_conversation(folder, screen, script_sha):
    for stage in ('Before', 'After'):
        ruler_diary_ids(folder, stage, screen)
    topic, = [r for r in table(folder, 'choicesMeta') if r[0] == 'topics' and r[3] == '115']
    menu = screen('topics', 'dungeonmode/Conversation')
    assert topic[8] == RULER_TOPIC and RULER_TOPIC in menu and VISITOR in menu
    original = {int(r[1]): r[5] for r in table(folder, 'reports') if r[3] == 'REGULAR_CONVERSATION'}
    before = reports(folder, 'before', 1)
    answers = reports(folder, 'answer', 1)
    history = reports(folder, 'journal', 2)
    journal = screen('journal', 'dungeonmode/Announcements')
    request, = [i for i in original if original[i] == 'Вы: ' + RULER_REQUEST and i not in before]
    reply, = [i for i in original if i > request and original[i].startswith('The королева-консорт ' + VISITOR + ':')]
    for ident in (request, reply):
        source, message = answers[ident]
        assert source == original[ident] and history[ident] == answers[ident]
        assert ' '.join(message.split()) in journal and not re.search('[a-zA-Z]', message)
    assert answers[request][1] == 'Вы: ' + RULER_REQUEST
    assert answers[reply][0] == RULER_SOURCE
    if script_sha == OLD_RULER_SHA:
        assert answers[reply][1] == OLD_RULER_REPLY
        print(folder.name, 'historical error confirmed: figure 196 was described as a community')
    else:
        assert answers[reply][1] == RULER_REPLY, answers[reply]
    print(folder.name, answers[reply][1])
    return answers[reply][1]


def check(case, profile, tag):
    assert case in ('dialogue', 'ruler') and tag.isalnum()
    folder = W / 'screens' / tag
    verify_finished(folder)
    verify_overlay(folder)
    x, y, width, height, tw, th = PROFILES[profile]
    log = read(folder / 'stdout.log')
    assert re.findall('New window size: ([0-9]+x[0-9]+)', log)[-1] == f'{x}x{y}'
    assert re.findall('Resizing font to ([0-9]+x[0-9]+)', log)[-1] == f'{tw}x{th}'
    meta = json.loads((folder / 'profile.json').read_text('utf8'))
    assert meta['trial'] == tag and meta['pixels'] == [x, y] and meta['grid'] == [width, height]
    assert meta['world'] == 20701 and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(folder / 'plan.txt')
    commands = (folder / 'plan.txt').read_text('ascii').splitlines()
    if commands[0] == 'tilecapture on':
        commands = commands[1:]
    assert commands == plan(case, profile)[1], (tag, 'unexpected dialogue commands')
    assert 'verified region20701 year 30 ' in read(folder / 'status.txt')

    def screen(name, focus):
        state, body = read(folder / (name + '.txt')).split('\n', 1)
        assert state == f'{width} x {height}  {focus}', (tag, name, state)
        return ' '.join(body.split())

    participants(folder, ('before', 'nearby', 'request', 'after'))
    known = table(folder, 'knownBefore')
    assert known == table(folder, 'knownAfter')
    assert [tuple(r[:3]) for r in known] == (RULER_PEOPLE if case == 'ruler' else KNOWN)
    if case == 'ruler':
        return ruler_conversation(folder, screen, meta['scripts']['conversation.lua'])
    guide(folder, 'choices')
    for step in ('topics', 'together', 'guide'):
        assert VISITOR in screen(step, 'dungeonmode/Conversation'), (tag, step)
    agreements = []
    for stage in ('Before', 'After'):
        assert 'Договоры' in screen('agreements' + stage, 'adventure_log')
        agreements.append([r for r in table(folder, 'diary' + stage) if r[0] == 'agreement_entry'])
        event, = [r for r in table(folder, 'entries' + stage)
                  if r[0] == 'adventure_log_event' and r[2] == EVENT]
        fields = dict(table(folder, 'event' + stage + event[1]))
        assert fields['year'] == '14' and fields['p_list_name'] == EVENT
        assert '14-го года' in event[4] and EVENT in screen('events' + stage, 'adventure_log')
        names = screen('people' + stage, 'adventure_log')
        assert TARGET in names and VISITOR_ALIAS in names, (tag, stage, names)
        diary_ids(folder, stage)
    journal = screen('journal', 'dungeonmode/Announcements')
    replies = conversation(folder, journal)
    if any(line.endswith(DUTY) for line in replies):
        assert agreements[0] == agreements[1], (tag, 'new agreement despite refusal', agreements)
    print('Agreement entries before and after:', [len(rows) for rows in agreements])
    if agreements[0] != agreements[1]:
        print('Changed agreement entries require a separate check:', agreements)
    return replies, agreements


def compare(full, quad, case=None):
    if case is None:
        commands = (W / 'screens' / full / 'plan.txt').read_text('ascii').splitlines()
        case = 'ruler' if 'topic 115' in commands else 'dialogue'
    first, second = same_build(case, full, quad)
    request = 'Вы: ' + RULER_REQUEST if case == 'ruler' else DISPLAY_REQUEST
    # Compare the selected request and all subsequent reports. The greeting
    # before the request can vary independently of the selected topic.
    def exchange(folder):
        messages = reports(folder, 'journal', 2)
        key, = [idx for idx, (_, text) in messages.items() if text == request]
        return [messages[i] for i in sorted(messages) if i >= key]

    a, b = exchange(first), exchange(second)
    assert a == b, (full, quad, a, b)
    print('Matching conversation reports at both resolutions:', len(a))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('captures', nargs='*', metavar='dialogue:F:tag')
    args = parser.parse_args()
    if not args.archive and not args.captures:
        parser.error('specify --archive or completed captures such as dialogue:F:tag and dialogue:Q:tag')
    if args.archive:
        archive()
    trials = {}
    for capture in args.captures:
        case, profile, tag = capture.split(':')
        check(case, profile, tag)
        trials.setdefault(case, {})[profile] = tag
    for case, pair in trials.items():
        if set(pair) == {'F', 'Q'}:
            compare(pair['F'], pair['Q'], case)

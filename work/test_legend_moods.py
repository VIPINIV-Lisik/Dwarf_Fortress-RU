"""Verify strange moods and failed attempts in both biographies and site histories."""
import argparse
from collections import Counter

from common import W, enc
from leg_corpus import Page
from legend_fixture import fixture, plain, replay, runtime
from test_hd_artifacts import check, compare, links


ORIGINAL = [
    'was taken by a fey mood in', 'withdrew from society in', 'was possessed in',
    'began to skulk and brood in', 'was taken by a fell mood in',
    'was striken by melancholy in', 'became crazed in', 'went berserk in',
]
FAILED = 'после неудачной попытки создать артефакт'


def setup():
    return fixture("""
        df={history_event_type={[1]='CHANGE_HF_MOOD'},history_event_reason={none=-1,failed_mood=64}}
        function init(id,year,person,sex,name,site,place,kind,mood,reason)
            actor={id=person,sex=sex,race=0,name={has_name=true,nickname='',value=name}}
            town={id=site,type=kind,min_depth=0,max_depth=1,flag={HAS_MARKET=true},
                  name={has_name=true,nickname='',value=place}}
            event={id=id,year=year,seconds=-1,site=site,region=-1,layer=-1,histfig=person,
                   mood=mood,reason=reason,getType=function()return 1 end}
            world={history={events=vector(event),figures=vector(actor)},world_data={sites=vector(town)},
                   raws={creatures={all=vector({creature_id='DWARF',name={[0]='дварф'}})}}}
            df.global={world=world}
            scr={histfigs=vector(person),sites=vector(site)}
            page={mode=1,index=0}
        end
        init(7115,41,901,0,'уваш конадоддом',26,'мотдастдумат',3,1,-1)
    """)


def guards():
    run, render = setup()
    row = [plain('В 41 году'), (0, 901, 'Уваш Конадоддом'),
           plain('удаляется от общества и живёт в уединении в'), (1, 26, 'Грубом Натиске.')]
    def fallback(parts):
        text = ' '.join(value for _, _, value in parts)
        # An unknown subject cannot supply the gender for the dated verbs.
        if parts[1][1] != 901:
            return text
        return text.replace(' удаляется ', ' удалилась ').replace(' живёт ', ' жила ')

    original = ' '.join(text for _, _, text in row)
    past = fallback(row)
    expected = 'В 41-м году Уваш Конадоддом уединилась в крепости Мотдастдумат.'
    assert render(row) == expected, render(row)
    run('page.mode=2')
    assert render(row) == expected.replace(' уединилась', ' (дварф) уединилась')
    run('page.mode=1')
    assert render(row, repeat=2) == past + ' ' + past
    run('actor.sex=-1')
    assert render(row) == original
    run('actor.sex=0')
    for bad, reset in [
        ('event.mood=0', 'event.mood=1'), ('event.mood=14', 'event.mood=1'),
        ('event.reason=64', 'event.reason=-1'), ('event.year=40', 'event.year=41'),
        ('event.site=27', 'event.site=26'), ('event.histfig=902', 'event.histfig=901'),
        ('scr.histfigs[0]=902', 'scr.histfigs[0]=901'),
        ('actor.name.nickname="Player"', 'actor.name.nickname=""'),
        ('town.name.nickname="Player"', 'town.name.nickname=""'),
        ('world.history.events=vector(event,event)', 'world.history.events=vector(event)'),
    ]:
        run(bad)
        assert render(row) == past, bad
        run(reset)
    for pos, part in [(1, (0, 902, row[1][2])), (3, (1, 27, row[3][2])),
                      (3, (4, 26, row[3][2])), (2, plain('удаляется от общества в')),
                      (3, (1, 26, 'Грубом Натиске. Иное событие.'))]:
        other = row.copy()
        other[pos] = part
        assert render(other) == fallback(other), part
    run('event.mood=7')
    failed = [plain('В 41 году ' + FAILED), row[1], plain('впадает в буйство в'), row[3]]
    assert render(failed) == 'В 41 году ' + FAILED + ' Уваш Конадоддом впала в буйство в Грубом Натиске.'
    run('event.reason=64')
    assert render(failed) == 'В 41-м году ' + FAILED + ' Уваш Конадоддом впала в буйство в крепости Мотдастдумат.'
    assert render([row[0], *failed[1:]]).startswith('В 41 году ')
    assert render(failed + [plain('В другой год.')]).endswith('в Грубом Натиске. В другой год.')


def expected(mood, stamp, name, female, site, on_site):
    from test_duels_live import name_case

    who = name + (' (дварф)' if on_site else '')
    obj = ('дварфа ' if on_site else '') + name_case(name, female, 1)
    if mood == 0:
        return f'{stamp} {site} на {obj} снизошло таинственное вдохновение.'
    if mood == 1:
        return f'{stamp} {who} ' + ('уединилась' if female else 'уединился') + f' {site}.'
    if mood == 2:
        return f'{stamp} {site} в {obj} вселилась неведомая сила.'
    if mood == 3:
        clause = ('начала прятаться от окружающих и предалась' if female
                  else 'начал прятаться от окружающих и предался')
        return f'{stamp} {site} {who} {clause} мрачным мыслям.'
    if mood == 4:
        return f'{stamp} {site} {obj} охватило зловещее вдохновение.'
    verb = {5: ('впал в тоску', 'впала в тоску'), 6: ('потерял рассудок', 'потеряла рассудок'),
            7: ('впал в буйство', 'впала в буйство')}[mood][female]
    return f'{stamp} {FAILED} {who} {verb} {site}.'


def archive():
    from staging.generator.survey import TRIALS, load
    from test_places_live import pieces, source_date, dates

    lua, _, _, _ = runtime()
    run, _ = setup()
    counts = Counter()
    root = W / 'screens'
    for n, _, archive_name in TRIALS:
        props, data, events, get = load(n)
        positions = {(r[1], r[3]): r[2] for r in get('properties') if r[0] == 'ui'}
        source = root / archive_name
        base = root / f'legUIMerge110B{n}'
        for event in events:
            if event['kind'] != 'CHANGE_HF_MOOD':
                continue
            mood = int(event['mood'])
            actor, site = event['histfig'], event['site']
            fig, town = data['hf'][actor], data['site'][site]
            assert data['race'][fig[1]][0] == 'DWARF'
            assert event['s'] == event['layer'] == event['region'] == '-1'
            assert props['history_event_reason'][event['reason']] == ('failed_mood' if mood >= 5 else 'none')
            fname = f"lex1p{positions['hf', actor]}.txt"
            sname = f"lex2p{positions['site', site]}.txt"
            place = Page(base / sname)
            place_kind = place.title.rsplit(', ', 1)[1]
            location = {'крепость': 'в крепости', 'тёмная крепость': 'в тёмной крепости'}[place_kind]
            lua.globals().init(int(event['id']), int(event['y']), int(actor), int(fig[0]), enc(fig[-2]),
                               int(site), enc(town[-2]), int(town[0]), mood, int(event['reason']))
            for mode, file in [(1, fname), (2, sname)]:
                run(f'page.mode={mode}')
                original = Page(source / file)
                i, = [j for j, p in enumerate(original.paras) if p.text.startswith(source_date(event))
                      and list(p.links) == [('0', actor), ('1', site)] and pieces(p)[2][2] == ORIGINAL[mood]]
                src = original.paras[i]
                assert src.text.endswith('after failing to create an artifact.') == (mood >= 5)
                prior = Page(base / file).paras[i]
                assert src.links == prior.links
                target = expected(mood, dates(event['y'], event['s'])[1], fig[-2].title(), fig[0] == '0',
                                  location + ' ' + town[-2].title(), mode == 2)
                actual, = replay([prior.bag])
                assert actual == target, (n, event['id'], file, i, actual, target)
                assert actual != prior.text
                counts[n, mode] += 1
                if n == 3 and event['id'] == '7115' and mode == 1:
                    old = i, target
    assert counts == {(3, 1): 4, (3, 2): 4, (6, 1): 22, (6, 2): 22}
    print('Mood events checked in biographies and settlements:', sum(counts.values()), 'paragraphs')
    return old


def live(case, profile, tag, old):
    assert case == 'old'
    check(case, profile, tag)
    root = W / 'screens'
    before = Page(root / 'legUIMerge110B3/lex1p901.txt')
    after = Page(root / tag / 'maker.txt')
    pos, text = old
    for i, (a, b) in enumerate(zip(before.paras, after.paras, strict=True)):
        assert links(a) == links(b)
        if i == pos:
            assert b.text == text and list(b.links) == [('0', '901'), ('1', '26')]
        elif i in (pos - 1, pos + 1):
            assert a.text == b.text
    print(tag, text)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('captures', nargs='*', metavar='old:F:tag')
    args = parser.parse_args()
    guards()
    if args.archive or args.captures:
        old = archive()
        trials = {}
        for capture in args.captures:
            case, profile, tag = capture.split(':')
            live(case, profile, tag, old)
            trials[profile] = tag
        if set(trials) == {'F', 'Q'}:
            compare('old', trials['F'], trials['Q'])

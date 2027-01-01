"""Verify the same casualty on a weapon card and in its wielder's biography."""
import argparse
import re

from common import W, enc, read
from leg_corpus import Page
from legend_fixture import fixture, plain, replay, runtime
from test_hd_artifacts import check, compare, links


CASES = {
    # (world, page): item id, material token, visible description and event ids
    (3, 0): (30, 'BISMUTH_BRONZE', 'короткий меч из висмутовой бронзы', (9099, 9108, 9110)),
    (3, 1): (31, 'SILVER', 'серебряное копьё', (9128, 9149, 14483)),
    (6, 7): (46, 'STEEL', 'стальная булава', (14959,)),
}


def setup():
    return fixture("""
        df={history_event_type={[1]='HIST_FIGURE_DIED'},death_type={[7]='STRUCK_DOWN'}}
        page={mode=3,index=0}
        function figure(id,sex,text,kind,label)
            return {id=id,sex=sex,name={has_name=true,nickname='',value=text},
                species={creature_id=kind,name={[0]=label}}}
        end
        function init(weapon,id,year,seconds,site,region,slayer,victim)
            scr={artifacts=vector(weapon),codices=vector(weapon)}
            loss={id=id,year=year,seconds=seconds,site=site,subregion=region,death_cause=7,
                victim_hf=victim.id,slayer_hf=slayer.id,getType=function()return 1 end}
            a,b=slayer,victim
            a.race,b.race=0,1
            local figures=a.id<b.id and vector(a,b) or vector(b,a)
            world={history={events=vector(loss),figures=figures},world_data={},
                raws={creatures={all=vector(a.species,b.species)}}}
            df.global={world=world}
        end
        function location(id,...)
            local t={...}
            local w,p={},{}
            for i=0,6 do w[i],p[i]=t[i*2+1],t[i*2+2] end
            local name={has_name=true,nickname='',words=w,parts_of_speech=p}
            world.world_data.regions=setmetatable({[id]={index=id,name=name}},
                {__len=function()return id+1 end})
        end
        init(30,9099,47,0,-1,1,figure(1750,-1,'ухо метеапив вала','DEMON_10','сиреневое исчадие'),
             figure(843,1,'иден фатадаг','DWARF','дварф'))
        location(1,-1,0,-1,0,2098,2,-1,0,-1,0,1131,1,-1,0)
    """)


def guards():
    run, render = setup()
    row = [plain('Ранней весной 47 года'), (0, 1750, 'сиреневое исчадие Ухо Паутинозанозов — Хмурый'),
           plain('сражает'), (0, 843, 'дварфа Идена Мешкопитова'), plain('в'), (4, 1, 'Бежевых Метелях.'),
           plain('Орудие убийства —'), (2, 30, '«Омытые Шрамы».')]
    # Without a unique death record only the dated verb changes. The generic
    # narrator knows the creature's gender but cannot infer names or locations.
    def fallback(parts):
        return ' '.join(text for _, _, text in parts).replace(' сражает ', ' сразило ')

    original = fallback(row)
    expected = ('В начале весны 47-го года сиреневое исчадие по имени Ухо Метеапив Вала сразило '
                'дварфа Идена Фатадага в краю «Бежевые Метели». Орудие убийства — «Омытые Шрамы».')
    assert render(row) == expected, render(row)
    assert render(row[:-1] + [(2, 30, '«Омытые Шрамы'), plain('».')]) == expected
    for bad, reset in (
        ('scr.artifacts[0]=31', 'scr.artifacts[0]=30'),
        ('page.mode=4', 'page.mode=3'),
        ('loss.year=46', 'loss.year=47'),
        ('loss.seconds=100800', 'loss.seconds=0'),
        ('loss.subregion=2', 'loss.subregion=1'),
        ('loss.site=1', 'loss.site=-1'),
        ('loss.death_cause=20', 'loss.death_cause=7'),
        ('loss.slayer_hf=843;loss.victim_hf=1750', 'loss.slayer_hf=1750;loss.victim_hf=843'),
        ('world.history.events=vector(loss,loss)', 'world.history.events=vector(loss)'),
        ('a.name.nickname="Player"', 'a.name.nickname=""'),
        ('b.name.nickname="Player"', 'b.name.nickname=""'),
    ):
        run(bad)
        assert render(row) == original, bad
        run(reset)
    assert render(row, repeat=2) == original + ' ' + original
    for pos, part in [(1, (0, 1751, row[1][2])), (3, (0, 844, row[3][2])),
                      (5, (1, 1, row[5][2])), (7, (2, 31, row[7][2])),
                      (7, (3, 30, row[7][2])), (6, plain('Другое оружие —'))]:
        changed = row.copy()
        changed[pos] = part
        assert render(changed) == fallback(changed), part
    assert render(row[:6]) == original.partition(' Орудие')[0]
    assert render(row + [plain('А затем произошло другое событие.')]) == original + ' А затем произошло другое событие.'
    assert render(row) == expected


def captions(base, card, positions, objects, history):
    """The final list counts slayers, independently of any ownership claims."""
    from copy import deepcopy

    lua, _, _, _ = runtime()
    vector, world = lua.globals().vector, lua.globals().world
    people, events, victims, killers = {}, [], set(), set()
    for _, (event, a, b, where) in history.items():
        events.append(event)
        people[a.id], people[b.id] = a, b
        victims.add(b.id)
        killers.add(a.id)
        if where.regions is not None:
            world.world_data.regions = where.regions
    assert len(killers) == 1 and not victims & killers
    ids = sorted(people)
    world.history.figures = vector(*(people[i] for i in ids))
    world.history.events = vector(*events)
    world.raws.creatures.all = vector(*(people[i].species for i in ids))
    for k, ident in enumerate(ids):
        fig = people[ident]
        fig.race = k
        fig.born_year, fig.died_year = map(int, objects['hf'][str(ident)][3:5])

    start = min(history)
    rows = [r.bag for r in card.paras[start:]]
    expected, aliases = {}, {}
    seen = set()
    for i, p in enumerate(card.paras[max(history) + 1:], max(history) + 1):
        if not p.links:
            continue
        (_, kind, ident), = links(p)
        assert kind == 0 and ident in people and ident not in seen
        seen.add(ident)
        assert (ident in killers) == ('Убийств — ' in p.text)
        if ident in killers:
            assert p.text.endswith('Убийств — ' + str(len(events)))
        else:
            assert p.text.endswith(f'род. {people[ident].born_year} ум. {people[ident].died_year}')
        figure = Page(base / f"lex1p{positions['hf', str(ident)]}.txt")
        real, _, rest = figure.title.partition(', "')
        alias, _, _ = rest.partition('", ')
        assert p.text.startswith(alias + ',') and real == objects['hf'][str(ident)][-2].title()
        aliases[ident] = alias
        expected[i] = real + ', «' + alias + '»' + p.text[len(alias):]
        assert len(enc(expected[i])) <= 175, expected[i]
    assert seen == victims | killers
    result = replay(rows)
    for i, text in expected.items():
        assert result[i-start] == text, (card.title, i, result[i-start], text)
    for i in range(max(history) + 1, len(card.paras)):
        if i not in expected:
            assert result[i-start] == card.paras[i].text

    victim, slayer = min(expected), max(expected)
    victim_id = links(card.paras[victim])[0][2]
    fig = people[victim_id]
    original = card.paras[victim].text
    for attr in ('born_year', 'died_year'):
        old = getattr(fig, attr)
        setattr(fig, attr, old+1)
        assert replay(rows)[victim-start] == original
        setattr(fig, attr, old)
    for i in (victim, slayer):
        ident = links(card.paras[i])[0][2]
        # A nickname that happens to equal the auto-generated translation
        # must still prevent an automatic replacement.
        people[ident].name.nickname = enc(aliases[ident])
        assert replay(rows)[i-start] == card.paras[i].text
        people[ident].name.nickname = b''
    for heading, subject in ((victim - 1, victim), (slayer - 1, slayer)):
        other = deepcopy(rows)
        other[heading-start][0][8] = 'Владельцы'
        assert replay(other)[subject-start] == card.paras[subject].text
    group = deepcopy(rows)
    group[slayer-start-1][0][8] = 'Убийцы'
    assert replay(group)[victim-start] == original
    assert replay(rows[1:])[victim-start-1] == original
    duplicate = deepcopy(rows)
    duplicate.append(duplicate[-1])
    assert replay(duplicate)[victim-start] == original
    wrong_total = deepcopy(rows)
    wrong_total[slayer-start][-1][8] = '98'
    assert replay(wrong_total)[slayer-start] == card.paras[slayer].text.rsplit(' ', 1)[0] + ' 98'
    # Already expanded labels must not receive another copy of the name.
    expanded = deepcopy(rows)
    expanded[victim-start][0][8] = expected[victim].partition('род. ')[0].strip()
    for w in expanded[victim-start][1:]:
        if w[6] == '0':
            w[8] = ''
    assert replay(expanded)[victim-start] == expected[victim]
    twin = lua.globals().figure(99999, fig.sex, fig.name.value, fig.species.creature_id, fig.species.name[0])
    twin.born_year, twin.died_year, twin.race = fig.born_year, fig.died_year, fig.race
    world.history.figures = vector(*(people[i] for i in ids), twin)
    wrong = deepcopy(rows)
    for w in wrong[victim-start]:
        if w[6] == '0':
            w[7] = str(twin.id)
    assert replay(wrong)[victim-start] == original
    assert replay(rows[len(history):])[victim-start-len(history)] == original
    assert replay(rows) == result
    print(card.title, 'verified names:', len(expected), 'max width:', max(map(len, expected.values())))
    return expected


def unconfirmed():
    """Without the world's death records, even matching names prove nothing."""
    from history_rows import glob_pages

    run, _ = setup()
    run('world.history.events=vector()')
    root = W / 'screens'
    for tag, expected in [('legUIRelicG1', (20, 5, 119, 25)), ('legUIRelicL1', (18, 4, 40, 24))]:
        total = groups = victims = slayers = 0
        for path in glob_pages(root / tag, 'lex3p*.txt'):
            page = Page(path)
            for i, p in enumerate(page.paras):
                if not re.fullmatch('Убийств[ао]: [0-9]+', p.text):
                    continue
                rows = page.paras[i:]
                heading, = [j for j, r in enumerate(rows) if r.text in ('Убийца', 'Убийцы')]
                assert replay([r.bag for r in rows]) == [r.text for r in rows], path
                total += 1
                groups += rows[heading].text == 'Убийцы'
                victims += heading - 1
                slayers += len(rows) - heading - 1
        assert (total, groups, victims, slayers) == expected
        print(tag, 'unconfirmed names kept:', victims + slayers, 'groups:', groups)


def archive(labels=False):
    from history_rows import glob_pages
    from staging.generator.survey import TRIALS, load
    from test_places_live import dates, pieces, source_date

    lua, _, _, _ = runtime()
    setup()
    root = W / 'screens'
    seen, old = {}, {}
    for n, _, source in TRIALS:
        _, objects, events, get = load(n)
        positions = {(r[1], r[3]): r[2] for r in get('properties') if r[0] == 'ui'}
        base = root / f'legUIMerge110B{n}'
        probe = root / ('tryGenAccess73' if n == 3 else 'tryGenAccess74')

        def person(ident):
            entry = objects['hf'][ident]
            kind, label = objects['race'][entry[1]][:2]
            return lua.globals().figure(int(ident), int(entry[0]), enc(entry[-2]), enc(kind), enc(label))

        for path in glob_pages(root / source, 'lex3p*.txt'):
            source_page = Page(path)
            history = {}
            for i, original in enumerate(source_page.paras):
                if 'was struck down by' not in original.text or ' with ' not in original.text:
                    continue
                pos = int(path.stem[5:])
                item, token, material, _ = CASES[n, pos]
                item_row, = [line.split('\t') for line in read(base / 'artRows.txt').splitlines()
                             if line.startswith(f'3\t{pos}\t')]
                assert item_row[2:5] == [str(item), str(item), 'WEAPON']
                assert item_row[7] == 'INORGANIC:' + token
                card = Page(base / path.name)
                assert material in card.title and material in card.paras[0].text
                # The original sentence puts the victim first. Russian uses
                # active voice and appends the weapon in a second clause.
                src = pieces(original)
                assert src[2][2] == 'was struck down by' and src[4][2] == 'with' and src[6][2] == 'in'
                victim, slayer, weapon, place = [r[1] for r in src if r[0] != '-1']
                assert weapon == str(item) and src[5][0] == '2'
                event, = [e for e in events if e['kind'] == 'HIST_FIGURE_DIED'
                          and e['victim_hf'] == victim and e['slayer_hf'] == slayer]
                assert event['death_cause'] == '7' and source_date(event) == src[0][2]
                site, region = int(event['site']), int(event['subregion'])
                assert src[7][:2] == (('1', str(site)) if site >= 0 else ('4', str(region)))
                seen.setdefault((n, pos), []).append(int(event['id']))
                biography = Page(base / f"lex1p{positions['hf', slayer]}.txt")
                prior = card.paras[i]
                same, = [r for r in biography.paras if r.links == prior.links]
                assert same.links == prior.links == original.links
                before, after = pieces(prior), pieces(same)
                assert [v[:2] for v in before] == [v[:2] for v in after]
                assert [r[1] for r in before if r[0] != '-1'] == [slayer, victim, place, weapon]
                assert (before[0][2], after[0][2]) == dates(event['y'], event['s'])
                assert before[-1] == after[-1] and src[5][2] in after[-1][2]
                lua.globals().init(item, int(event['id']), int(event['y']), int(event['s']),
                                   site, region, person(slayer), person(victim))
                if site >= 0:
                    place_page = Page(base / f"lex2p{positions['site', place]}.txt")
                    assert place_page.title.endswith(', пригорки') and objects['site'][place][0] == '3'
                    lua.execute(enc("""local id,value=...
                        world.world_data.sites=vector({id=id,type=3,min_depth=0,max_depth=0,
                            flag={HAS_MARKET=false},name={has_name=true,nickname='',value=value}})"""),
                                site, enc(objects['site'][place][-2]))
                else:
                    region_row, = [r.split('\t') for r in read(probe / 'subjects.txt').splitlines()
                                   if r.startswith(f'region\t{region}\t')]
                    lua.globals().location(region, *map(int, region_row[-1].replace(':', ',').split(',')))
                expected = same.text
                if n == 6:
                    # The card gives the subject's species where her own
                    # biography shows only her name. Keep that information.
                    assert before[1][2].startswith('дварф ')
                    expected = expected.replace('Ател Бисолитеб ', 'Ател Бисолитеб (дварф) ')
                actual, = replay([prior.bag])
                assert actual == expected and actual != prior.text, (event['id'], actual, expected)
                state = lua.globals()
                history[i] = state.loss, state.a, state.b, state.world.world_data
                if n == 3 and pos == 0:
                    old[i] = actual
            if labels and history:
                additions = captions(base, card, positions, objects, history)
                if n == 3 and pos == 0:
                    old.update(additions)
    assert seen == {key: list(v[3]) for key, v in CASES.items()}, seen
    print('Archived weapon cards:', len(seen), 'distinct casualties:', sum(map(len, seen.values())))
    if labels:
        unconfirmed()
    return old


def live(case, profile, tag, corrected):
    assert case == 'old'
    check(case, profile, tag)
    root = W / 'screens'
    card, holder = (Page(root / tag / (name + '.txt')) for name in ('card', 'holder'))
    before = Page(root / 'legUIMerge110B3/lex3p0.txt')
    for i, (a, b) in enumerate(zip(before.paras, card.paras, strict=True)):
        assert links(a) == links(b), (tag, i)
        if i in corrected and i in (8, 9, 10):
            same, = [r for r in holder.paras if r.links == b.links]
            assert b.text == corrected[i] == same.text, (tag, i, b.text)
        elif i in corrected:
            assert b.text == corrected[i], (tag, i, b.text)
            assert len({w[1] for w in b.bag}) == 1 and all(int(w[0])+len(w[8]) <= 175 for w in b.bag)
        elif i != 2:  # ELK inlay is checked against the build by check().
            assert a.text == b.text, (tag, i, b.text)
    print(tag, 'all three casualty reports match the holder; neighbouring text and links preserved')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('--labels', action='store_true', help='also verify the victim and slayer lists')
    parser.add_argument('captures', nargs='*', metavar='old:F:tag')
    args = parser.parse_args()
    guards()
    if args.archive or args.captures or args.labels:
        corrected = archive(args.labels)
        trials = {}
        for capture in args.captures:
            case, profile, tag = capture.split(':')
            live(case, profile, tag, corrected)
            trials[profile] = tag
        if set(trials) == {'F', 'Q'}:
            compare('old', trials['F'], trials['Q'])

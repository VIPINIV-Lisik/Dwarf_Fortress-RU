"""Verify the commanders, opposing communities and location of attacks in Legends."""
import argparse
from collections import Counter
from functools import lru_cache
import re

from common import W, enc, read
from leg_corpus import Page
from legend_fixture import fixture, plain, replay, runtime
from test_hd_artifacts import check, compare, links


PROBES = {3: 73, 6: 74, 8: 72, 9: 71}


def setup():
    return fixture("""
        df={history_event_type={[1]='WAR_ATTACKED_SITE'}}
        function figure(id,sex,name,kind,label)
            return {id=id,sex=sex,name={has_name=true,nickname='',value=name},
                species={creature_id=kind,name={[0]=label}}}
        end
        function entity(id,kind,language,first,...)
            local w,p={},{}
            local terms={...}
            for i=0,6 do w[i],p[i]=terms[i*2+1],terms[i*2+2] end
            return {id=id,type=kind,name={has_name=true,nickname='',first_name=first,
                language=language,words=w,parts_of_speech=p}}
        end
        function init(id,year,seconds,a,b,x,y,z,site,kind,market,depth,place)
            atk,def,invader,local_group,defender=a,b,x,y,z
            town={id=site,type=kind,flag={HAS_MARKET=market},min_depth=0,max_depth=depth,
                  name={has_name=true,nickname='',value=place}}
            local persons={a,b}
            a.race=0
            if b then b.race=1 end
            local groups={x,y}
            if y.id~=z.id then groups[3]=z end
            local function order(l,r) return l.id<r.id end
            table.sort(persons,order)
            table.sort(groups,order)
            raid={id=id,year=year,seconds=seconds,attacker_civ=x.id,site_civ=y.id,
                  defender_civ=z.id,site=site,attacker_general_hf=a.id,defender_general_hf=b and b.id or -1,
                  attacker_merc_enid=-1,defender_merc_enid=-1,getType=function()return 1 end}
            world={entities={all=vector(table.unpack(groups))},world_data={sites=vector(town)},
                raws={creatures={all=vector(a.species,b and b.species or a.species)}},
                history={figures=vector(table.unpack(persons)),events=vector(raid)}}
            df.global={world=world}
            scr={histfigs=vector(a.id,b and b.id or -1),sites=vector(site),entities=vector(x.id,y.id,z.id)}
            page={mode=1,index=0}
        end
        local origin=entity(277,0,2,'',-1,0,-1,0,1440,2,-1,0,-1,0,1633,0,-1,0)
        local target=entity(88,1,0,'',-1,0,-1,0,-1,0,-1,0,-1,0,344,0,1286,1)
        init(8737,46,193200,figure(1750,-1,'ухо метеапив вала','DEMON_10','сиреневое исчадие'),
             figure(119,0,'моном ритдодок','DWARF','дварф'),origin,target,target,26,3,true,1,'мотдастдумат')
    """)


def guards():
    run, render = setup()
    row = [plain('Поздним летом 46 года'), (6, 277, 'Грозная Ненависть'), plain('нападает на'),
           (6, 88, 'Ущелье Материков'), plain('в'), (1, 26, 'Грубом Натиске.'),
           plain('Нападение возглавляет'), (0, 1750, 'Ухо Паутинозанозов — Хмурый,'),
           plain('оборону —'), (0, 119, 'дварф Моном Ритдодок.')]
    expected = ('В конце лета 46-го года цивилизация «Грозная Ненависть» напала на сообщество '
                '«Ущелье Материков» в крепости Мотдастдумат. Нападение возглавило сиреневое исчадие '
                'по имени Ухо Метеапив Вала. Защитниками командовала Моном Ритдодок (дварф).')
    for mode, index in [(1, 0), (1, 1), (2, 0), (6, 0), (6, 1)]:
        run(f'page.mode={mode};page.index={index}')
        assert render(row) == expected, render(row)
    run('page.mode=1;page.index=0')
    # The dated predicate still agrees with the attacking group. Do not
    # change commanders, dates or place names on an ambiguous event.
    def fallback(parts):
        text = ' '.join(value for _, _, value in parts)
        return text.replace(' нападает на ', ' напала на ').replace(' заключает мир с ', ' заключила мир с ')

    original = fallback(row)
    assert render(row, repeat=2) == original + ' ' + original
    for bad, reset in [
        ('raid.year=45', 'raid.year=46'), ('raid.seconds=0', 'raid.seconds=193200'),
        ('raid.site=28', 'raid.site=26'), ('raid.site_civ=95', 'raid.site_civ=88'),
        ('raid.defender_civ=89', 'raid.defender_civ=88'), ('raid.attacker_civ=278', 'raid.attacker_civ=277'),
        ('raid.attacker_general_hf=119;raid.defender_general_hf=1750',
         'raid.attacker_general_hf=1750;raid.defender_general_hf=119'),
        ('raid.attacker_general_hf=-1', 'raid.attacker_general_hf=1750'),
        ('raid.defender_general_hf=-1', 'raid.defender_general_hf=119'),
        ('raid.defender_merc_enid=7', 'raid.defender_merc_enid=-1'),
        ('raid.attacker_merc_enid=9', 'raid.attacker_merc_enid=-1'),
        ('atk.name.nickname="Player"', 'atk.name.nickname=""'),
        ('def.name.nickname="Player"', 'def.name.nickname=""'),
        ('town.name.nickname="Player"', 'town.name.nickname=""'),
        ('invader.name.nickname="Player"', 'invader.name.nickname=""'),
        ('defender.name.nickname="Player"', 'defender.name.nickname=""'),
        ('world.history.events=vector(raid,raid)', 'world.history.events=vector(raid)'),
        ('scr.histfigs[0]=42', 'scr.histfigs[0]=1750'),
    ]:
        run(bad)
        assert render(row) == original, (bad, render(row))
        run(reset)
    for i, part in [(5, (4, 26, row[5][2])), (7, (0, 1751, row[7][2])),
                    (9, (0, 120, row[9][2])), (6, plain('Оборону возглавляет')),
                    (8, plain('нападение —')), (2, plain('заключает мир с'))]:
        other = row.copy()
        other[i] = part
        assert render(other) == fallback(other), part
    for incomplete in (
        row[:7], row[:8], row[:9], row[:6] + row[8:],
        row[:7] + [plain(row[7][2])] + row[8:],
        row[:9] + [(0, 1750, 'Ухо Паутинозанозов — Хмурый.')],
        row + [plain('После этого всё изменилось.')],
        row + [plain('Вместе с ними'), (0, 119, 'дварф Моном Ритдодок.')],
        row[:9] + [(0, 119, 'дварф Моном Ритдодок. Другая запись.')],
    ):
        assert render(incomplete) == fallback(incomplete), incomplete
    run('world.history.events=vector()')
    assert render(row) == original


def expected(event, parts, data, header):
    from test_places_live import dates
    from test_site_forms import FORMS

    def commander(ident, text):
        sex, race = data['hf'][ident][:2]
        name = header('hf', ident).partition(',')[0]
        role = re.match('^([а-яё -]+) [А-ЯЁ]', text)
        species = data['race'][race][1]
        if sex == '-1':
            assert species == 'сиреневое исчадие'
            return species + ' по имени ' + name, 'о'
        if role:
            assert role[1] in (species, species + '-некромант')
            name += ' (' + role[1] + ')'
        assert sex in ('0', '1')
        return name, 'а' if sex == '0' else ''

    def title(ident):
        return '«' + header('entity', ident).split('"')[1] + '»'

    origin, group, defence = (event[k] for k in ('attacker_civ', 'site_civ', 'defender_civ'))
    assert data['civ'][origin][0] == '0'
    kind = {'1': 'сообщество', '6': 'отряд наёмников', '7': 'общину изгоев'}[data['civ'][group][0]]
    stamp = dates(event['y'], event['s'])[1]
    answer = f'{stamp} цивилизация {title(origin)} напала на {kind} {title(group)}'
    if defence != group:
        assert data['civ'][defence][0] == '0'
        answer += ' из цивилизации ' + title(defence)
    site = header('site', event['site'])
    place = FORMS[site.rsplit(', ', 1)[1]][1] + ' ' + site.partition(',')[0]
    defend = event['defender_general_hf']
    first, ending = commander(event['attacker_general_hf'], parts[-1 if defend == '-1' else -3][2])
    answer += f' {place}. Нападение возглавил{ending} {first}.'
    if defend != '-1':
        second, ending = commander(defend, parts[-1][2])
        answer += f' Защитниками командовал{ending} {second}.'
    return answer


def create_world(event, data, names, site_title):
    lua, _, _, _ = runtime()
    def commander(ident):
        if ident == '-1':
            return None
        rec = data['hf'][ident]
        code, role = data['race'][rec[1]][:2]
        return lua.globals().figure(int(ident), int(rec[0]), enc(rec[-2]), enc(code), enc(role))

    def group(ident):
        row = names[ident]
        words = map(int, row[-1].replace(':', ',').split(','))
        return lua.globals().entity(int(ident), int(data['civ'][ident][0]), int(row[6]), enc(row[4]), *words)

    identity = event['site']
    site = data['site'][identity]
    kind = site_title.rsplit(', ', 1)[1]
    lua.globals().init(int(event['id']), int(event['y']), int(event['s']),
                       commander(event['attacker_general_hf']), commander(event['defender_general_hf']),
                       group(event['attacker_civ']), group(event['site_civ']), group(event['defender_civ']),
                       int(identity), int(site[0]), kind in ('крепость', 'городок'), int(kind != 'пригорки'),
                       enc(site[-2]))
    if site[0] == '8':
        assert kind == 'крепость'
        lua.execute(b'town.subtype_info={fortress_type=3}')
    raid = lua.globals().raid
    raid.attacker_merc_enid = int(event['attacker_merc_enid'])
    raid.defender_merc_enid = int(event['defender_merc_enid'])


def archive():
    from staging.generator.survey import TRIALS, load
    from test_places_live import pieces, source_date

    run, _ = setup()
    root = W / 'screens'
    verified, pages, hired = Counter(), Counter(), Counter()
    holder = {}
    for n, _, archive_name in TRIALS:
        _, data, records, get = load(n)
        positions = {(r[1], r[3]): r[2] for r in get('properties') if r[0] == 'ui'}
        entities = read(root / f'tryGenAccess{PROBES[n]}' / 'subjects.txt').splitlines()
        names = {r[1]: r for line in entities if line.startswith('entity\t') for r in [line.split('\t')]}
        source = root / archive_name
        translated = root / f'legUIMerge110B{n}'

        @lru_cache(maxsize=180)
        def capture(path):
            return Page(path)

        def filename(kind, ident):
            group = {'hf': 1, 'entity': 7, 'site': 2}[kind]
            return f'lex{group}p{positions[kind, ident]}.txt'

        def title(kind, ident):
            return capture(translated / filename(kind, ident)).title

        for event in records:
            if event['kind'] != 'WAR_ATTACKED_SITE':
                continue
            u, v, site = (event[k] for k in ('attacker_general_hf', 'defender_general_hf', 'site'))
            x, y, z = (event[k] for k in ('attacker_civ', 'site_civ', 'defender_civ'))
            create_world(event, data, names, title('site', site))
            merc = event['attacker_merc_enid'] != '-1' or event['defender_merc_enid'] != '-1'
            # The original sentence puts the local community first, then its
            # parent civilisation when different. Neither is the attacker.
            ids = [('6', x), ('6', y)] + ([('6', z)] if z != y else []) + [('1', site), ('0', u)]
            if v != '-1':
                ids.append(('0', v))
            views = [('hf', u, 1, 0)]
            if not merc:
                views += [('entity', x, 6, 0), ('entity', y, 6, 1), ('site', site, 2, 0)]
                if y != z:
                    views.append(('entity', z, 6, 2))
                if v != '-1':
                    views.append(('hf', v, 1, 1))
            for kind, ident, mode, index in views:
                run(f'page.mode={mode};page.index={index}')
                file = filename(kind, ident)
                english = capture(source / file)
                i, = [j for j, p in enumerate(english.paras) if p.text.startswith(source_date(event))
                      and ' attacked ' in p.text and set(ids) <= set(p.links)]
                before = english.paras[i]
                prior = capture(translated / file).paras[i]
                assert prior.links == before.links
                parts = pieces(prior)
                actual, = replay([prior.bag])
                if merc:
                    run('world.history.events=vector()')
                    assert replay([prior.bag]) == [actual], (n, event['id'], file)
                    hired[n] += 1
                    continue
                assert list(before.links) == list(prior.links) == ids, (n, file, i, ids)
                assert 'led the attack' in before.text
                assert ('the defenders were led by' in before.text) == (v != '-1')
                target = expected(event, parts, data, title)
                assert actual == target, (n, event['id'], file, i, actual, target)
                assert actual != prior.text
                if n == 3 and file == 'lex1p1750.txt':
                    holder[i] = actual
                pages[n] += 1
            if not merc:
                verified[n] += 1
    assert verified == {3: 17, 6: 30, 8: 11, 9: 4} and pages == {3: 84, 6: 163, 8: 66, 9: 24}
    assert hired == {6: 10} and len(holder) == 9
    print('Site attacks:', sum(verified.values()), 'verified paragraphs:', sum(pages.values()),
          'different mercenary layouts protected:', sum(hired.values()))
    return holder


def live(case, profile, tag, corrected):
    assert case == 'old'
    check(case, profile, tag)
    root = W / 'screens'
    prior = Page(root / 'legUIMerge110B3/lex1p1750.txt')
    current = Page(root / tag / 'holder.txt')
    for i, (a, b) in enumerate(zip(prior.paras, current.paras, strict=True)):
        assert links(a) == links(b), (tag, i, links(a), links(b))
        if i in corrected:
            assert corrected[i] == b.text, (tag, i, b.text, corrected[i])
        elif i == 14 or i - 1 in corrected:
            # The regional attack and the battle participation clauses have
            # different sources, even when the displayed dates agree.
            assert a.text == b.text, (tag, i, a.text, b.text)
    print(tag, 'nine attacks agree with historical commanders, sites and civilisations')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    parser.add_argument('captures', nargs='*', metavar='old:F:tag')
    args = parser.parse_args()
    guards()
    if args.archive or args.captures:
        corrected = archive()
        trials = {}
        for capture in args.captures:
            case, profile, tag = capture.split(':')
            live(case, profile, tag, corrected)
            trials[profile] = tag
        if set(trials) == {'F', 'Q'}:
            compare('old', trials['F'], trials['Q'])

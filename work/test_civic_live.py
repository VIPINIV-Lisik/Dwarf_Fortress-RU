"""Verify actual Legends word slots against a second capture and DF's event vectors."""
from history_rows import open_rows, glob_pages, page_file
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import groupby
import re

from common import W, REP, read, enc, dec
from leg_corpus import Page
from screens import verify_finished, verify_overlay
from test_site_forms import FORMS, ORIGINS, title


# The two archives of the pre-localisation world cover different sections.
REPORTS = {
    '3': 'legUIMerge110B3', '6': 'legUIMerge110B6', '8': 'legUIMerge110B8',
    '9': 'legUIMerge110B9', 'small': 'menuSmall6', 'big': 'menuBig5',
    'gold': 'menuGold4', 'classic': 'classicTown5', 'legacy': 'classicPeople4',
}


def focus_pages(key):
    pages = defaultdict(set)
    with open_rows(REP / REPORTS[key]) as src:
        for record in src:
            page, _, _, _, raw = record.rstrip('\n').split('\t', 4)
            if raw.startswith('In ') and ((' held ' in raw and ' as part of ' in raw)
                                           or ' finished the construction of ' in raw):
                section, pos = page[3:].split('p')
                pages[int(section)].add(int(pos))
    assert pages
    return pages


def stamp(year, ticks):
    if int(ticks) < 0:
        return f'В {year}-м году'
    season, day = divmod(int(ticks), 100800)
    part = ('начале', 'середине', 'конце')[max(0, day-1) // 33600]
    month = ('весны', 'лета', 'осени', 'зимы')[season]
    return f'В {part} {month} {year}-го года'


def slots(path):
    for line in page_file(path).read_bytes().split(b'\n')[1:]:
        if line.count(b'\t') >= 8:
            yield line.split(b'\t', 8)[2:8]


def links(p):
    for (ref, kind, ident), words in groupby(p.bag, lambda w: w[5:8]):
        if ref != '-1':
            yield kind, ident, ' '.join(x[8] for x in words)


def spellings(records):
    """Rebuild the captions from the probe's raw word IDs, outside the page renderer."""
    from test_grammar import lua_init
    lua, _, grammar, _ = lua_init()
    generate = lua.eval(b"""function(g, roots)
        local n={words={},parts_of_speech={},has_name=true}
        local i=0
        for id,pos in roots:gmatch('(%-?%d+):(%-?%d+)') do
            n.words[i],n.parts_of_speech[i]=tonumber(id),tonumber(pos)
            i=i+1
        end
        assert(i==7)
        return g.generated_name(n,true)
    end""")
    native = lua.eval(b"""function(g,s,first,lang)
        return g.native_person({nickname='',first_name=first,language=lang},s)
    end""")
    labels = {}
    for r in records:
        if r[0] in ('B', 'C', 'F', 'G', 'O'):
            key = tuple(r[:2] if r[0] in ('G', 'C') else r[:3])
            value = generate(grammar, enc(r[-1]))
            if value:
                labels[key] = '«' + dec(value) + '»'
        if r[0] in ('P', 'L'):
            label = r[3]
            if r[0] == 'P' and re.search('[a-zA-Z]', label):
                phonetic = native(grammar, enc(label), enc(r[8]), int(r[7]))
                if not phonetic:
                    continue
                label = dec(phonetic)
            if label:
                labels[r[0], r[1]] = ' '.join(w[:1].upper() + w[1:] for w in label.split())
    return labels


def verify_names(e, s, para, names, stories, sites, tag):
    group, site, occasion = e[5:8]
    text = para.text
    targets = list(links(para))
    expected = {('6', group): names['G', group], ('1', site): names['L', site]}
    for kind, ident, label in targets[:2]:
        assert expected[kind, ident] == label, (tag, label, expected)
    if site in sites:
        assert FORMS[sites[site]][1] + ' ' + names['L', site] in text, (tag, site, text)
    assert 'на празднике ' + names['O', group, occasion] in text, (tag, text)
    if e[1] == 'COMPETITION':
        for kind, ident, label in targets[2:]:
            assert kind == '0' and names['P', ident] in label, (tag, ident, label)
    if s[4] == 'PROCESSION':
        for ident in set(s[7:9]) - {'-1'}:
            assert names['B', site, ident] in text, (tag, ident, text)
        if s[7] != s[8]:
            route = re.search(r'Путь пролегал от [^«]+(«[^»]+») до [^«]+(«[^»]+»)\.', text)
            assert route and route.groups() == (names['B', site, s[7]], names['B', site, s[8]]), (tag, text)
    art = {'DANCE': 'dance_forms', 'MUSICAL': 'musical_forms', 'POETRY': 'poetic_forms'}
    form = art.get(s[4].split('_')[0])
    if form:
        assert names['F', form, s[7]] in text, (tag, text)
    subjects = [s[7]] if s[4] == 'STORYTELLING' and s[7] != '-1' else []
    for item in filter(None, s[11].split(',')):
        code, ref, *_ = item.split(':')
        feature = {'3': 'poetic_forms', '4': 'musical_forms', '5': 'dance_forms'}.get(code)
        if feature:
            assert names['F', feature, ref] in text, (tag, item, text)
        if code == '2' and ref != '-1':
            subjects.append(ref)
        if code == '10' and ref != '-1':
            # DF translates a deity's epithet. The given name stays phonetic.
            assert targets[2][2].split()[0].rstrip('.,') == names['P', ref].split()[0], (tag, text)
    for ref in subjects:
        story = stories[ref]
        kinds = {'ADD_HF_ENTITY_LINK': 'PG', 'HIST_FIGURE_DIED': 'PPL', 'WAR_DESTROYED_SITE': 'GLG'}
        for category, ident in zip(kinds[story[1]], story[5:]):
            assert names[category, ident] in text, (tag, category, ident, text)


def layout(p, flow, grid, tag):
    y0 = int(p.bag[0][1])
    indent = p.bag[0][0] == '4'
    last_y = right = -1
    for word in p.bag:
        x, y = map(int, word[:2])
        width = min(grid - 2, flow + (4 if y == y0 and indent else 0))
        assert x >= 0 and y >= last_y and (y != last_y or x >= right), (tag, word)
        last_y, right = y, x + len(word[-1])
        assert right <= width, (tag, width, word)


def validate_contest(e, kind, page, words, people, text, tag):
    ids = e[9].split(',') if e[9] else []
    winners = e[10].split(',') if e[10] else []
    participants = [i for k, i, name in words if k == '0']
    if kind == 'GLADIATORY_COMPETITION':
        assert not participants and not ids and not winners and 'гладиаторские бои' in text, tag
        assert 'Победил' not in text and ' победу' not in text, tag
        return
    assert len(winners) == 1 and winners[0] in ids and len(ids) == len(set(ids)), tag
    short = len(ids) > 4
    displayed = [] if short or len(ids) == 1 else ids
    if short:
        assert f'Число участников — {len(ids)}.' in text, tag
        if page[0] == '1':
            displayed = [page[1]]
            assert ' Среди них — ' in text, tag
    assert participants == displayed + winners, (tag, participants, displayed, winners)
    winner = people[winners[0]]
    if winner[2] in ('0', '1'):
        suffix = 'а' if winner[2] == '0' else ''
        assert f'Победил{suffix} ' in text or text.endswith(f'одержал{suffix} победу.'), (tag, text)
    label = {
        'FOOT_RACE': 'забег', 'WRESTLING_COMPETITION': 'состязание по борьбе',
        'THROWING_COMPETITION': 'состязание по метанию ', 'POETRY_COMPETITION': 'конкурс стихов',
        'DANCE_COMPETITION': 'состязание танцоров', 'MUSICAL_COMPETITION': 'состязание музыкантов',
    }
    assert label[kind] in text and 'метанию (' not in text, (tag, text)


def validate(e, schedule, page, para, people, stories, tag):
    kind = schedule[4]
    text, words = para.text, list(links(para))
    assert text.startswith(stamp(e[3], e[4]) + ' '), (tag, text)
    assert e[4] == schedule[5], tag
    assert {('6', e[5]), ('1', e[6])} == {(k, i) for k, i, _ in words[:2]}, (tag, words)
    assert 'на празднике «' in text and 'цивилизация «' in text, (tag, text)
    assert text.endswith('.') and text.count('«') == text.count('»'), (tag, text)
    assert text.count('(') == text.count(')') and not re.search(r'« | »|\s\.', text), (tag, text)
    assert not re.search(r'[a-zA-Z@{}]|  | [,.]|[.,]{2}|«»|в рамках события|устраива[ею]т', text), (tag, text)
    if e[1] == 'COMPETITION':
        validate_contest(e, kind, page, words, people, text, tag)
    elif e[1] == 'PERFORMANCE':
        label = {'MUSICAL_PERFORMANCE': 'музыкантов', 'DANCE_PERFORMANCE': 'танцоров',
                 'POETRY_RECITAL': 'стихов', 'STORYTELLING': 'рассказ'}
        assert label[kind] in text.lower(), (tag, text)
        if kind == 'STORYTELLING' and schedule[7] != '-1':
            story = stories[schedule[7]]
            assert stamp(story[3], story[4]).lower() in text.lower(), (tag, text)
    else:
        assert kind == e[1] and ('шествие' if kind == 'PROCESSION' else 'обряд') in text, tag
        if kind == 'PROCESSION':
            start, end = schedule[7:9]
            assert ('начинался и заканчивался у' in text) == (start == end != '-1'), (tag, text)
            assert ('Путь пролегал от' in text) == (start != end), (tag, text)
        for feature in schedule[11].split(','):
            code, ref, *_ = feature.split(':')
            words_for = {
                '2': 'рассказывали истории' if ref == '-1' else 'рассказали, как|рассказ о том, как',
                '3': 'читали стихи в форме', '4': 'музык[ау] в стиле', '5': 'танцевали в стиле',
                '7': 'впереди шли глашатаи', '8': 'шли по старшинству', '9': 'знамёна',
                '10': 'изображения', '13': 'выступали акробаты', '14': 'воскуряли благовония',
                '15': 'костюмы|костюмах', '16': 'свечи', '17': 'раздавали подарки|раздача подарков',
                '18': 'приносили жертвенные дары|жертвенное подношение',
            }
            assert re.search(words_for[code], text.lower()), (tag, code, text)
            if code == '10' and ref != '-1':
                assert words[2][:2] == ('0', ref) and 'изображения божества по имени' in text, (tag, text)
            if code == '2' and ref != '-1':
                story = stories[ref]
                assert stamp(story[3], story[4]).lower() in text.lower(), (tag, text)
                end = {'ADD_HF_ENTITY_LINK': 7, 'WAR_DESTROYED_SITE': 8, 'HIST_FIGURE_DIED': 9}[story[1]]
                assert [i for _, i, _ in words[2:]] == story[5:end], (tag, text)


def check_construction(e, para, names, buildings, parents, sites, partial, tag):
    team, civ, start, end, obj, parent = e[5:11]
    text = para.text
    expected_links = [('6', team, names['G', team]), ('6', civ, names['G', civ]),
                      ('1', start, names['L', start]), ('1', end, names['L', end] + '.')]
    assert list(links(para)) == expected_links, (tag, text, expected_links)
    prefix = f"{stamp(e[3], e[4])} община {names['G', team]} из цивилизации {names['G', civ]} "
    assert text.startswith(prefix), (tag, prefix, text)
    category = buildings[obj]
    if category == 'BRIDGE':
        root = parents[parent]
        assert root[3:9] == e[3:9] and buildings[parent] == 'ROAD', (tag, root, e)
        assert f"построила мост {names['C', obj]}. Он стал частью дороги {names['C', parent]}" in text, tag
    else:
        assert parent == '-1', (tag, e)
        kind = {'TUNNEL': 'туннель', 'ROAD': 'дорогу'}[category]
        assert f"проложила {kind} {names['C', obj]}" in text, tag
    if start in sites and end in sites:
        # The noun and its case come from the separate settlement headings.
        a = ORIGINS[sites[start]].split(' ', 1)[1]
        b = ORIGINS[sites[end]].split(' ', 1)[1]
        assert text.endswith(f" от {a} {names['L', start]} до {b} {names['L', end]}."), (tag, text)
    else:
        assert partial, (tag, 'settlement page missing')
    assert not re.search(r'[a-zA-Z@{}]|  | [,.]|[.,]{2}|«»', text), (tag, text)


def check(trial, previous, partial=False, inspect=False):
    folder, original = [W / 'screens' / x for x in (trial, previous)]
    for directory in (folder, original):
        verify_finished(directory)
        verify_overlay(directory)
        assert 'stack traceback' not in read(directory / 'stderr.log')
    if (original / 'civic.txt').exists():
        assert (folder / 'civic.txt').read_bytes() == (original / 'civic.txt').read_bytes(), 'different event vectors'
    widths = dict(re.findall(r'leg (lex\d+p\d+) \d+ width (\d+)', read(folder / 'status.txt')))
    grid = int(read(folder / 'homeL.txt').split()[0])
    records = [s.split('\t') for s in read(folder / 'civic.txt').split('\n') if s]
    names = spellings(records)
    people = {s[1]: s for s in records if s[0] == 'P'}
    buildings = {s[1]: s[2] for s in records if s[0] == 'C'}
    parents = {s[9]: s for s in records if s[0] == 'D' and s[10] == '-1'}
    stories = {s[2]: s for s in records if s[0] == 'T'}
    schedules = {(s[1], s[2], s[3]): s for s in records if s[0] == 'S'}
    owners = {f'lex{s[1]}p{s[2]}': (s[1], s[3]) for s in records if s[0] == 'I'}
    # Independent reference, in history order. A competition is visible
    # once for its site, once for its host and once for each participant.
    by_page = defaultdict(list)
    for e in records:
        if e[0] == 'D':
            for kind, ident in zip('7722', e[5:9]):
                by_page[kind, ident].append(e)
            continue
        if e[0] != 'E':
            continue
        by_page['7', e[5]].append(e)
        by_page['2', e[6]].append(e)
        if e[9]:
            for ident in e[9].split(','):
                by_page['1', ident].append(e)
    stats, counts, missed, unique = Counter(), Counter(), Counter(), set()
    pages = {f.stem: f for f in glob_pages(folder)}
    sites = {ident: title(pages[name]) for name, (section, ident) in owners.items()
             if section == '2' and name in pages}
    assert pages
    if not partial:
        assert pages.keys() == {f.stem for f in glob_pages(original)}
        sections = {name[3:name.index('p')] for name in pages}
        assert {k for k in by_page if k[0] in sections} <= {owners.get(name) for name in pages}
    for name, f in sorted(pages.items()):
        src = original / f.name
        a, b = Page(src), Page(f)
        assert a.title == b.title and len(a.paras) == len(b.paras), (trial, name)
        assert list(slots(src)) == list(slots(f)), (trial, name, 'word flags or link target changed')
        stats.update(pages=1, paragraphs=len(b.paras), slots=b.slots)
        owner = owners.get(name)
        expected = by_page.get(owner, [])
        observed = 0
        for j, (old, new) in enumerate(zip(a.paras, b.paras)):
            tag = (trial, name, j)
            layout(new, int(widths[name]), grid, tag)
            is_road = bool(re.search(r'заверша[ею]т строительство (?:объекта )?«', old.text))
            if not is_road and 'в рамках события «' not in old.text and 'на празднике «' not in old.text:
                assert old.text == new.text, (tag, old.text, new.text)
                continue
            assert observed < len(expected), (tag, old.text)
            e = expected[observed]
            observed += 1
            assert (e[0] == 'D') == is_road, (tag, e, old.text)
            if is_road:
                kind = buildings[e[9]]
            else:
                schedule = schedules[e[5], e[7], e[8]]
                kind = schedule[4]
            stats['mentions'] += 1
            if old.text == new.text:
                missed[kind] += 1
                assert inspect, (tag, 'fallback', e[2], kind, old.text)
                continue
            if is_road:
                check_construction(e, new, names, buildings, parents, sites, partial, tag + (e[2],))
                stats['construction_mentions'] += 1
                stats['construction_links'] += sum(new.links.values())
            else:
                validate(e, schedule, owner, new, people, stories, tag + (e[2],))
                verify_names(e, schedule, new, names, stories, sites, tag + (e[2],))
            assert Counter(re.findall(r'\d+', old.text)) == Counter(re.findall(r'\d+', new.text)), tag
            if e[1] == 'COMPETITION':
                for (_, _, before), (k, _, after) in zip(links(old), links(new), strict=True):
                    if k == '0' and before.rstrip('.,').endswith(')'):
                        role = before.rstrip('.,').rsplit('(', 1)[1]
                        assert after.rstrip('.,').endswith(role), (tag, before, after)
            counts[kind] += 1
            stats['changed'] += 1
            stats['links'] += sum(new.links.values())
            unique.add(e[2])
        assert observed == len(expected), (name, observed, len(expected))
    assert stats['changed']
    result = dict(stats, unique=len(unique), by_type=dict(counts), fallback=dict(missed))
    print(trial, result, flush=True)
    return result, unique


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('trial')
    args.add_argument('previous')
    args.add_argument('--partial', action='store_true', help='check a subset of the reference pages')
    args.add_argument('--inspect', action='store_true', help='count unconverted paragraphs during development')
    check(**vars(args.parse_args()))

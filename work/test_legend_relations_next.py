"""Check relationship labels against the linked historical figure in Legends."""
from collections import defaultdict
from itertools import groupby
from sys import argv

from common import W, dec, enc, read
from history_rows import glob_pages
from leg_corpus import Page
from legend_fixture import plain, runtime
from test_cover_names import setup


# The sex values in the game's historical figures are 0 for women and 1 for men.
LABELS = {
    'любовник': ('возлюбленная', 'возлюбленный'),
    'бывший супруг/супруга': ('бывшая супруга', 'бывший супруг'),
    'умерший супруг/супруга': ('умершая супруга', 'умерший супруг'),
    'бывший ученик': ('бывшая ученица', 'бывший ученик'),
    'бывший наставник': ('бывшая наставница', 'бывший наставник'),
    'ученичество': ('ученица', 'ученик'),
}


def check():
    run, render = setup()
    run("""
        page.mode=1
        page.index=1
        people[0].name.value=people[1].name.value
    """)
    # Opposite sexes, identical displayed names, distinct linked ids.
    name = 'Атлел Шасттолпуджа,'
    for label, forms in LABELS.items():
        for sex, ident in enumerate((436, 254)):
            for dates in ('', ', род. 10', ', ум. 28', ', род. 10 ум. 28'):
                actual = render([(0, ident, name), plain(label + dates)])
                assert actual == name + ' ' + forms[sex] + dates, (ident, label, actual)
    row = [(0, 436, name), plain('любовник, род. 10')]
    for setting, restore in (
        ('people[1].sex=-1', 'people[1].sex=0'),
        ('people[1].name.nickname="Player"', 'people[1].name.nickname=""'),
        ('page.index=0', 'page.index=1'),  # self-reference
        ('page.mode=2;page.index=0', 'page.mode=1;page.index=1'),
    ):
        run(setting)
        assert render(row) == name + ' любовник, род. 10', setting
        run(restore)
    for kind, ident in ((0, -1), (0, 437), (1, 436), (6, 436)):
        text = render([(kind, ident, name), row[1]])
        assert text.endswith(' любовник, род. 10'), text
    for other in ('любовник, по слухам', '«любовник»', 'любовник, род. 10 и другие',
                  'хозяин', 'жена, род. 10', 'мать', 'бывший ученик мастера'):
        assert render([row[0], plain(other)]) == name + ' ' + other, other
    assert 'возлюбленная' not in render(row + [(0, 254, name)])
    assert 'возлюбленная' not in render([(0, 436, name[:-1]), row[1]])


def teacher_fixture():
    run, render = setup()
    run("""
        page.mode=1; page.index=1
        df.history_event_type[34]='ADD_HF_HF_LINK'
        df.history_event_type[35]='REMOVE_HF_HF_LINK'
        df.histfig_hf_link_type={MASTER=8,APPRENTICE=9,FORMER_MASTER=11,FORMER_APPRENTICE=12,PET_OWNER=13}
        function relation(code,kind,who,other)
            return {year=12,seconds=-1,type=kind,hf=who,hf_target=other,getType=function()return code end}
        end
        start=relation(34,8,1608,436)
    """)
    return run, render


def teachers():
    _, grammar, _, _ = runtime()
    run, render = teacher_fixture()
    name = 'Атлел Шасттолпуджа,'
    row = [(0, 436, name), plain('хозяин, род. 10')]
    source = name + ' хозяин, род. 10'
    for pair in ('start', 'relation(34,9,436,1608)'):
        run(f'world.history.events=vector({pair})')
        assert render(row) == name + ' наставница, род. 10'
        run('people[1].sex=1')
        assert render(row) == name + ' наставник, род. 10'
        run('people[1].sex=-1')
        assert render(row) == source
        run('people[1].sex=0')
    for events in ('', 'relation(34,8,436,1608)', 'relation(34,13,1608,436)',
                   'start,relation(34,8,436,1608)', 'relation(34,99,1608,436)',
                   'relation(34,8,254,436)', 'relation(34,8,1608,254)',
                   'start,relation(35,8,1608,436)', 'start,relation(34,11,1608,436)',
                   'start,relation(35,9,436,1608)', 'start,relation(34,12,436,1608)'):
        run(f'world.history.events=vector({events})')
        assert render(row) == source, events
    # A relationship may end just after the scan's batch boundary.
    run("""
        local events={[0]=start,[2048]=relation(35,8,1608,436)}
        local filler=relation(34,13,1608,254)
        for i=1,2047 do events[i]=filler end
        world.history.events=setmetatable(events,{__len=function()return 2049 end})
    """)
    assert render(row) == source
    grammar[b'chronicle'][b'step']()
    assert render(row, reset=False) == source
    # The same two ids in another world do not imply the old relationship.
    run('world.history.events=vector(start)')
    assert 'наставница' in render(row)
    run('df.global.world={history={events=vector(),figures=people},raws=world.raws}')
    assert render(row) == source


def archived_teachers():
    from staging.generator.survey import TRIALS, load

    lua, _, _, _ = runtime()
    run, render = teacher_fixture()
    prepare = lua.eval(b"""function(owner,linked,name,sex)
        local target=person(linked,name)
        target.sex=sex
        world.history.figures=vector(target)
        scr.histfigs=vector(0,owner)
    end""")
    # These four worlds also have an independent export of the UI indices,
    # historical figures and dated ADD_HF_HF_LINK records.
    for n, _, trial in TRIALS:
        props, objects, events, get = load(n)
        pages = {int(r[3]): r[2] for r in get('properties') if r[:2] == ['ui', 'hf']}
        witnessed = {}
        for e in events:
            if e['kind'] not in ('ADD_HF_HF_LINK', 'REMOVE_HF_HF_LINK'):
                continue
            relation = props['histfig_hf_link_type'][e['type']]
            if relation not in ('MASTER', 'APPRENTICE', 'FORMER_MASTER', 'FORMER_APPRENTICE'):
                continue
            pair = int(e['hf']), int(e['hf_target'])
            if relation.endswith('APPRENTICE'):
                pair = pair[::-1]
            if relation.startswith('FORMER') or e['kind'] == 'REMOVE_HF_HF_LINK':
                witnessed.pop(pair, None)
            else:
                witnessed[pair] = e
        counts = [0, 0]
        for (student, mentor), event in witnessed.items():
            source = Page(W / 'screens' / trial / f'lex1p{pages[student]}.txt')
            for paragraph in source.paras:
                if 'хозяин' not in paragraph.text:
                    continue
                row = list(groups(paragraph))
                if len(row) != 2 or row[0][:2] != (0, mentor) or row[1][0] != -1:
                    continue
                if row[1][2].split(',')[0] != 'хозяин':
                    continue
                assert any('began an apprenticeship under' in p.text and
                           [part[:2] for part in groups(p) if part[0] == 0] == [(0, student), (0, mentor)]
                           for p in source.paras), (trial, student, mentor)
                profile = objects['hf'][str(mentor)]
                sex = int(profile[0])
                prepare(student, mentor, enc(profile[-2]), sex)
                kind, u, v, year, seconds, key = (int(event[k]) for k in ('type', 'hf', 'hf_target', 'y', 's', 'id'))
                run('world.history.events=vector()')
                before = render(row)
                assert ' хозяин' in before, before
                run(f'local e=relation(34,{kind},{u},{v}); e.year={year}; e.seconds={seconds}; '
                    f'e.id={key}; world.history.events=vector(e)')
                after = render(row)
                title = ('наставница', 'наставник')[sex]
                assert after == before.replace(' хозяин', ' ' + title), (trial, key, before, after)
                counts[sex] += 1
        assert counts == {3: [26, 31], 6: [45, 57], 8: [0, 13], 9: [0, 0]}[n], (trial, counts)
        print(trial, 'mentors checked against records:', sum(counts))


def groups(paragraph):
    for (_, kind, ident), words in groupby(paragraph.bag, key=lambda row: tuple(row[5:8])):
        yield int(kind), int(ident), ' '.join(word[8] for word in words if word[8])


def biographies(folder):
    # A page index is not a figure id. Use the title only to locate a
    # candidate and require a matching link in its own recorded events.
    by_name = defaultdict(list)
    for line in read(folder / 'pages.txt').splitlines():
        key, *_, title = line.split('\t')
        if not key.startswith('lex1p') or not ('(ж.)' in title or '(м.)' in title):
            continue
        native = title.split(',')[0]
        names = {native, *title.split('"')[1:2]}
        for name in names:
            by_name[name].append((key, native, names, int('(м.)' in title)))
    figures = {}

    def lookup(ident, shown):
        name = shown.split(',')[0]
        if ident not in figures:
            matches = []
            for key, native, names, sex in by_name[name]:
                page = Page(folder / (key + '.txt'))
                if any(kind == 0 and k == ident and text.rstrip(',.') in names
                       for paragraph in page.paras for kind, k, text in groups(paragraph)):
                    matches.append((native, names, sex))
            assert len(matches) == 1, (folder, ident, shown, matches)
            figures[ident] = matches[0]
        native, names, sex = figures[ident]
        assert name in names, (ident, shown, names)
        return native, sex

    return lookup


def archive():
    lua, grammar, handlers, process = runtime()
    run, _ = setup()
    run("""
        page.mode=1; page.index=0; scr.histfigs=vector(0)
        people[0].id=0
        world.history.events=vector()
    """)
    # Supply the figure behind the real link and a separate test page owner.
    # Reuse the game's word slots, link positions, ids and punctuation.
    prepare = lua.eval(b"""function(c,fn,id,name,sex)
        local target=person(id,name)
        target.sex=sex
        world.history.figures=vector(people[0],target)
        c.clear(); c.step()
        return function(box)
            local positions={}
            for i,w in ipairs(box.word) do positions[i]=w.link_index end
            fn(box,c.page(scr,page))
            assert(#box.word==#positions)
            for i,w in ipairs(box.word) do
                assert(w.link_index==positions[i])
                if w.link_index>=0 then
                    local link=box.link[w.link_index]
                    assert(link.type==0 and link.id==id)
                end
            end
        end
    end""")
    for trial, world, expected in (
        ('legUIMerge110B8', 'legUIMerge110B8', (295, 185, 295)),
        ('legUIPlotDBw', 'menuBig2', (192, 182, 174)),
    ):
        lookup = biographies(W / 'screens' / world)
        rows, keys, changed = 0, set(), 0
        for path in glob_pages(W / 'screens' / trial, 'lex1p*.txt'):
            for index, paragraph in enumerate(Page(path).paras):
                if not any(label in paragraph.text for label in LABELS):
                    continue
                parts = list(groups(paragraph))
                if len(parts) != 2 or parts[0][0] != 0 or parts[1][0] != -1:
                    continue
                label, comma, dates = parts[1][2].partition(',')
                if label not in LABELS:
                    continue
                _, ident, shown = parts[0]
                native, sex = lookup(ident, shown)
                render = prepare(grammar[b'chronicle'], handlers[b'translate'], ident, enc(native.lower()), sex)
                lines = [enc('\t'.join(row)) for row in paragraph.bag]
                out = process(b'page\n' + b'\n'.join(lines), render)
                assert process(out, render) == out, (path, index, 'second pass')
                words = [dec(s.split(b'\t', 8)[8]) for s in out.split(b'\n')[1:]]
                actual = ' '.join(word for word in words if word)
                wanted = shown + ' ' + LABELS[label][sex] + comma + dates
                assert actual == wanted, (path, index, ident, actual, wanted)
                rows += 1
                keys.add((path.name, ident, label))
                changed += actual != paragraph.text
        assert (rows, len(keys), changed) == expected, (trial, rows, len(keys), changed)
        print(trial, 'paragraphs:', rows, 'distinct page, figure and label:', len(keys), 'changed:', changed)


if __name__ == '__main__':
    check()
    teachers()
    if '--archive' in argv:
        archive()
        archived_teachers()
    print('Legends relationship labels OK')

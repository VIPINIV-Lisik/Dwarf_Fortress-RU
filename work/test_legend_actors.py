"""Replay the remaining 78 Legends paragraphs with independent evidence for each actor."""
import re
from collections import Counter
from itertools import groupby

from common import W, dec, enc, read
from leg_corpus import Paragraph
from test_grammar import lua_init
from test_legend_tense import checked_translate, page, set_figures
from test_legoffline import page_renderer


# Page and non-empty paragraph numbers, never historical figure IDs.
CLASSIC = {
    2: {11: 'напала', 14: 'разбила разрушила', 37: 'напала', 56: 'разбила разрушила', 78: 'напала'},
    136: dict.fromkeys((3, 5, 10, 15), 'возглавил'),
    141: {41: 'возглавил'},
    143: {8: 'помог'}, 178: {8: 'помогла'}, 252: {8: 'помог'},
    291: {220: 'написало'},
    1279: {37: 'завела'}, 1551: {36: 'наложил'}, 1625: {45: 'выдала втёрлась'},
    2778: {18: 'наложил'}, 3572: {24: 'проклял'}, 3610: {86: 'проклял'},
    4579: {31: 'наложил'}, 4606: {19: 'наложил'}, 4906: {45: 'проклял'},
    5648: {40: 'наложил'}, 5966: {32: 'проклял'}, 7094: {26: 'выдала втёрлась'},
    9886: {7: 'стала', 8: 'ввела', 14: 'выдала втёрлась', 15: 'выдала втёрлась',
           18: 'выдала втёрлась', 34: 'выиграла'},
    12539: {21: 'проклял'}, 12621: {3: 'бежал'}, 12765: {7: 'покинул'},
    13462: {21: 'проклял'}, 13995: {3: 'бежал'}, 15164: {17: 'проклял'},
}
GENERATED = {
    127: {2: 'воздвиг нарёк открыл', 4: 'поселился', 6: 'создал',
          **dict.fromkeys(range(10, 15), 'учредил')},
    1127: {3: 'поселился', 4: 'стал', 5: 'стал', 9: 'посетил'},
    2396: {2: 'стал'},
}
# Each third page independently identifies the same indexed -1 link as
# a parent or child. Neither the name ending nor the other actor is evidence.
FAMILY = (
    (6845, 67, 20818), (8561, 9, 12918), (9138, 5, 11455), (11259, 49, 14122),
    (11399, 8, 8033), (12559, 9, 16166), (12833, 15, 9580), (14313, 5, 11236),
    (16254, 6, 12576), (16340, 8, 19905), (16729, 9, 13394), (17142, 19, 13112),
    (17153, 16, 13394), (17562, 4, 12545), (17761, 14, 12576), (18035, 13, 10822),
    (18259, 4, 14811), (18289, 6, 15664), (18795, 10, 10596), (19203, 17, 12106),
    (19339, 12, 13097), (19527, 2, 12046), (21749, 14, 18781), (21905, 7, 17353),
    (21943, 6, 15664), (22704, 5, 18017), (23392, 2, 17887),
)


def paragraphs(raw):
    rows = []
    for line in raw.split('\n')[1:]:
        fields = line.split('\t', 8)
        if len(fields) != 9:
            continue
        if rows and '1' in fields[2:4]:
            yield Paragraph(rows)
            rows = []
        if fields[-1]:
            rows.append(fields)
    if rows:
        yield Paragraph(rows)


def owner(number):
    raw = page(number)
    name, alias, title = re.match(r'^([^,]+), "([^"]+)", (.+)', raw).groups()
    rows = list(paragraphs(raw))
    ids = {int(ident) for p in rows for (_, kind, ident), words in groupby(p.bag, lambda w: w[5:8])
           if kind == '0' and ' '.join(w[8] for w in words).rstrip('.,') in (name, alias)}
    if title.endswith((' бог', ' богиня')):
        sex = int(title.endswith(' бог'))
    else:
        intro = rows[0].text
        assert intro.startswith(alias + ' — ')
        sex = int(re.search(r' (сын|дочь)\.', intro)[1] == 'сын')
    assert len(ids) == 1, (number, ids)
    return ids.pop(), sex


def family_cases(records):
    counts = Counter()
    cases = {}
    for number, index, proof in FAMILY:
        event = list(paragraphs(page(number)))[index - 1]
        [(kind, ident), (target, _)] = event.links
        assert kind == '-1' and target == '0' and int(ident) >= 0
        actor = event.full[1].removeprefix('гоблин ')
        roles = {m[1] for p in paragraphs(page(proof)) if p.links == {(kind, ident): 1}
                 and len(p.full) == 2 and p.full[0] == actor + ','
                 and (m := re.fullmatch(r'(?:[а-яё]+ )?(сын|дочь|мать|отец), род\. \d+', p.full[1]))}
        assert len(roles) == 1, (number, proof, actor, roles)
        sex = int(roles.pop() in ('сын', 'отец'))
        records[int(ident)] = sex
        if event.full[2] == 'влюбляется в':
            expected = 'влюбился' if sex else 'влюбилась'
        else:
            assert event.full[2] == 'испытывает глубокую ненависть к' and sex == 1
            expected = 'испытал'
        counts[expected] += 1
        cases[number] = {index: expected}
    assert counts == {'влюбилась': 14, 'влюбился': 12, 'испытал': 1}
    return cases


def check():
    lua, _, _, h = lua_init()
    render = page_renderer(lua)
    translate = checked_translate(lua, h[b'translate'])

    def replay(source):
        first = dec(render(enc(source), translate))
        second = dec(render(enc(first), translate))
        a, b = list(paragraphs(first)), list(paragraphs(second))
        assert [p.text for p in a] == [p.text for p in b], source.split('\n')[0]
        return a

    # Without a world only the article's subject can use its birth record.
    limul = page(9886)
    assert 'стала разведчиком' in replay(limul)[6].text
    contradictory = limul.replace('\tдочь.\n', '\tсын.\n', 1)
    assert 'становится разведчиком' in replay(contradictory)[6].text
    assert 'влюбляется в' in replay(page(8561))[8].text
    records = dict(owner(n) for n in (108, 110, 164, 204, 277, 9886, 12621, 12765, 12988, 13995))
    cases = {**CLASSIC, **family_cases(records)}
    assert len(records) == 37
    set_figures(lua, records)
    source = page(8561)
    for old, new, expected in (('\tвлюбляется\n', '\tучаствует\n', 'участвует в'),
                               ('\t-1\t8509\t', '\t-1\t-1\t', 'влюбляется в'),
                               ('\t0\t8584\t', '\t1\t8584\t', 'влюбляется в')):
        assert old in source
        assert expected in replay(source.replace(old, new))[8].text

    def verify(tag, tests):
        checked = 0
        for number, expectations in tests.items():
            rows = replay(page(number, tag))
            for index, words in expectations.items():
                row = rows[index - 1]
                plain = row.raw.split()
                for word in words.split():
                    assert word in plain, (tag, number, index, word, row.text)
                checked += 1
        return checked

    assert verify('classicPeople4', cases) == 65
    figures = {int(fields[1]): int(fields[2])
               for line in read(W/'screens/tryGenAccess3/objects.txt').splitlines()
               if (fields := line.split('\t'))[0] == 'hf'}
    assert all(figures[k] == -1 for k in (127, 1127, 2918))
    set_figures(lua, figures)
    assert verify('legUIMerge110B3', GENERATED) == 13
    print('Legends: 78 paragraphs on 56 complete pages, links and second pass verified.')


if __name__ == '__main__':
    check()

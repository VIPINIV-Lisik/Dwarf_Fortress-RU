"""Check the cultural, personal and dream paragraphs of fortress values."""

import collections
import re
import sys

from common import dec, enc
from evidence import Evidence
from test_grammar import lua_init
from test_sheets import colors, readpanels


def examples():
    _, _, _, handlers = lua_init()
    for person, sex, pronoun in [('She', 0, 'она'), ('He', 1, 'он')]:
        for clause, wanted in [
            ('really respects those that take the time to master a skill and deeply respects those that work hard at their labors',
             'глубоко уважает тех, кто оттачивает своё мастерство, и тех, кто усердно трудится'),
            ('believes that peace is always preferable to war, finds maintaining decorum a silly, fumbling waste of time and is put off by family',
             'полагает, что мир всегда лучше войны. Считает соблюдение приличий нелепой тратой времени и тяготится семейными узами'),
            ('finds the idea of laws abhorrent, is disgusted by the idea of loyalty, '
             'finds the idea of family loathsome and finds the whole idea of friendship disgusting',
             'не выносит самой мысли о законах, верности, семье и дружбе'),
            ('is put off by family and finds friendship burdensome',
             'тяготится семейными узами и дружбой'),
        ]:
            text = person + ' personally ' + clause + '.'
            got = dec(handlers[b'personal_values_text'](enc(text), sex))
            expected = f'Лично {pronoun} {wanted}.'
            assert got == expected, (got, expected)


def check(name):
    t = Evidence(name)
    ok, stats = t.expect, t.stats
    ok('QA resident values restored' in t.raw('status'), 'values not restored')
    data = collections.defaultdict(list)
    for level, start, unit, sex, idx, key, kind, actual, value in t.table('residentValues'):
        ok(level == value and kind == actual, 'assignment', unit, key)
        data[(level, start, unit)].append(key)
    covered = set()
    for tag, kind, *state in t.table('sheetLog'):
        if kind != 'P':
            continue
        sign, level, start, _ = re.fullmatch(r'val([np])(\d+)b(\d+)u(\d+)', tag).groups()
        level = '-' + level if sign == 'n' else level
        ids = data[level, start, state[0]]
        ok(len(ids) == len(set(ids)) == 4 and state[2] == '1', 'panel', tag)
        covered.update((item, level) for item in ids)
        w, h, grid = t.snap(tag)
        pos = 20
        for i, width, group, raw, block in readpanels(t.path / ('raw' + tag + '.txt')):
            text = ' '.join(dec(s) for s, _ in block if s)
            en = dec(raw)
            foreign = re.search('[a-zA-Z{}|]', text)
            ok(not foreign, tag, i, text[foreign.start():foreign.start()+123] if foreign else '')
            tags = [int(x) + 8*int(y) + 64*int(z) for x,y,z in re.findall(r'\[C:(\d+):(\d+):(\d+)\]',en)]
            ok(colors(block) == tags, 'colour', tag, colors(block), tags)
            if ' personally ' in en:
                ok('Лично ' in text, 'personal opinion', tag)
                stats['personal'] += 1
            if 'dreams of ' in en:
                ok('мечтает' in text or 'мечта' in text, 'dream', tag)
                stats['dreams'] += 1
            if 'finds the idea of laws abhorrent' in en and 'finds the whole idea of friendship disgusting' in en:
                ok('не выносит самой мысли о законах, верности, семье и дружбе' in text, 'list', tag)
            for s, col in block:
                ok(len(s) <= width and len(s) == len(col), 'width', tag, pos, dec(s))
                ok(pos < h-5 and grid[pos][w-96:w-36].rstrip() == dec(s), 'screen', tag, pos)
                pos += 1
                stats['lines'] += 1
    stats['value levels'] = len(covered)
    ok(len(covered) == 231 and stats['screens'] == 63, 'coverage')
    return t.result('resident-values')


if __name__ == '__main__':
    examples()
    if sys.argv[1:]:
        sys.exit(not all([check(tag) for tag in sys.argv[1:]]))

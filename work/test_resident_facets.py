"""Verify the list parser, then the native, coloured fortress personality box."""

import re
import sys

from common import dec, enc
from evidence import Evidence
from test_grammar import lua_init
from test_sheets import readpanels


def resources(handlers, sex, pronoun, who):
    # liveIntro1F/sampleChar omits the pronoun before the mild wastefulness
    # clause. Keep the contrast with habitual waste and mild frugality.
    for source, clause in (
            ('is not careful with resources when working on projects and often spends unnecessary effort',
             'не бережёт материалы и часто тратит лишние силы.'),
            ('tends to be a little wasteful when working on projects',
             'порой тратит на работу лишние силы и материалы.'),
            ('tends to be a little tight with resources when working on projects',
             'в работе слегка скупится на материалы.')):
        src = f'{pronoun.capitalize()} {source}.'
        result = dec(handlers[b'personality_text'](enc(src+' '+src), sex))
        assert result == f'{who} {clause} {clause.capitalize()}', (src, result)


def examples():
    _, _, _, handlers = lua_init()
    for sex, p, obj, pos, who, pron in (
        (0, 'she', 'her', 'her', 'Она', 'неё'),
        (1, 'he', 'him', 'his', 'Он', 'него'),
        (-1, 'it', 'it', 'its', 'Оно', 'него'),
    ):
        resources(handlers, sex, p, who)
        # A facet can be the first sentence or follow an omitted pronoun
        # in the same paragraph (hdHero2F, sampleChar, row 23).
        src = f'{p.capitalize()} is generally quite confident of {pos} abilities when undertaking specific ventures.'
        result = dec(handlers[b'personality_text'](enc(src+' '+src), sex))
        clause = 'обычно верит в свои силы, когда берётся за дело.'
        assert result == f'{who} {clause} {clause.capitalize()}', (src, result)
        for end in (obj, pos + ' life'):
            src = (f'{p.capitalize()} hates vows, obligations, promises and other binding elements that could '
                   f'restrict {end}, though {p} is conflicted by this for more than one reason.')
            text = dec(handlers[b'personality_text'](enc(src), sex))
            assert text.startswith(who + ' ненавидит клятвы') and 'у ' + pron in text, (src, text)
            assert 'противоречивые чувства' in text and not re.search('[a-zA-Z{}]', text), text


def check(trial):
    t = Evidence(trial)
    ok, stats = t.expect, t.stats
    ok('QA resident facets restored' in t.raw('status'), 'values not restored')
    levels = set()
    for row in t.table('residentFacets'):
        if row[0] == 'value':
            continue
        level, start, stop, unit, sex, idx, token, old, val = row
        if int(start) <= int(idx) <= int(stop):
            ok(level == val, 'wrong trait', token, level, val)
            levels.add((level, token, sex))
        else:
            ok(val == '50', 'not neutral', token, val)
    meta = {r[0]:r[2:] for r in t.table('sheetLog') if r[1] == 'P'}
    for tag in meta:
        if tag.startswith('Tail'):
            continue
        lines = []
        for i, width, group, raw, block in readpanels(t.path / ('raw' + tag + '.txt')):
            text = ' '.join(dec(s) for s, _ in block if s)
            foreign = re.search('[a-zA-Z{}|]', text)
            ok(not foreign, tag, i, text[foreign.start():foreign.start()+123] if foreign else '')
            en = dec(raw)
            stats['articles'] += len(re.findall(r'\bis (?:a|an|the) ', en))
            stats['vows'] += en.count('hates vows')
            if 'hates vows' in en:
                ok('ненавидит клятвы, обещания и прочие обязательства' in text.lower(), 'oath wording', tag)
                if 'for more than one reason' in en:
                    ok('по разным причинам' in text and 'противоречивые чувства' in text, 'reasons', tag)
            for s, col in block:
                ok(len(s) <= width and len(s) == len(col), 'width', tag, i, dec(s))
                lines.append(dec(s))
        shown = set()
        for name in (tag, 'Tail' + tag):
            w, h, grid = t.snap(name)
            start = int(meta[name][3])
            visible = [s[w-96:w-36].rstrip() for s in grid[20:h-5]]
            for j, s in enumerate(visible, start):
                if j < len(lines):
                    ok(s == lines[j], 'row', name, j, s, lines[j])
                    shown.add(j)
        ok(len(shown) == len(lines), 'scroll gap', tag, len(shown), len(lines))
        stats['lines'] += len(lines)
    stats['facet levels'] = len(levels)
    ok(len(levels) == 600 and stats['articles'] and stats['vows'], 'coverage')
    return t.result('resident-facets')


if __name__ == '__main__':
    examples()
    if sys.argv[1:]:
        sys.exit(not all([check(tag) for tag in sys.argv[1:]]))

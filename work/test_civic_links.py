"""Follow actual words with DF's simulated mouse in the private Legends harness."""
from history_rows import page_file
from argparse import ArgumentParser
from collections import defaultdict
from itertools import groupby
import re

from common import W, read
from evidence import Evidence
from leg_corpus import Page
import screens


# Pages from region20832 where the full event is visible without scrolling.
SAMPLE = (
    ('lex1p116', 4, 'по метанию'), ('lex1p1004', 10, 'забег'),
    ('lex2p25', 5, 'обряд'), ('lex2p29', 2, 'рассказ о том, как'),
    ('lex2p30', 20, 'проложила дорогу'), ('lex2p68', 17, 'построила мост'),
    ('lex2p118', 18, 'шествие'), ('lex2p118', 19, 'выступление'),
    ('lex2p127', 13, 'проложила туннель'),
)
SECTIONS = {0: 1, 1: 2, 6: 7}


def position(name):
    section, row = map(int, name[3:].split('p'))
    return section, 6 if section == 7 else section, row


def selected(reference):
    assert re.fullmatch('[a-zA-Z0-9]+', reference)
    folder = W / 'screens' / reference
    indices = {}
    for line in read(folder / 'civic.txt').split('\n'):
        if line.startswith('I\t'):
            _, section, pos, ident = line.split('\t')
            indices[int(section), int(ident)] = f'lex{section}p{pos}'
    for name, paragraph, marker in SAMPLE:
        event = Page(folder / (name + '.txt')).paras[paragraph]
        assert marker in event.text, (name, paragraph, marker)
        for key, words in groupby(event.bag, key=lambda x: x[5:8]):
            link, kind, ident = map(int, key)
            if link < 0:
                continue
            target = indices[SECTIONS[kind], ident]
            if target == name:
                continue
            assert any(len(w[8]) > 1 and int(w[1]) < 50 for w in words)
            assert page_file(folder / (target + '.txt')).is_file()
            yield name, paragraph, event.text, link, kind, ident, target


def plan_for(reference, counts, wide):
    intro = screens.legend_plan(counts, pages={1: {0}}, wide=wide).split('tab 0')[0]
    plan = intro.splitlines()
    pages = defaultdict(set)
    choices = list(selected(reference))
    assert len(choices) == 24
    # Open both lists while the home tab is still on the first strip of
    # tabs. Following a link adds another tab and can move that strip.
    for section in sorted({position(x[0])[0] for x in choices}, reverse=True):
        plan += ['tab 0', 'wait 24', f'snap homeAt{section}',
                 f'click {71 if wide else 55} {15 + 3*section}', 'wait 36', f'snap listL{section}']
    for j, (name, _, _, link, _, _, target) in enumerate(choices, 1):
        section, mode, row = position(name)
        pos = max(0, min(row // 17 * 17, counts[section] - 17))
        plan += [f'legpos {mode} {pos}', f'click 9 {13 + 3*(row-pos)}', 'wait 10']
        if row not in pages[section]:
            plan.append(f'legend {name} {mode} {row}')
            pages[section].add(row)
        _, dest_mode, dest_row = position(target)
        plan += [f'legend source{j}', f'snap before{j}', f'legfollow {link}', 'wait 10',
                 f'legend dest{j} {dest_mode} {dest_row}', f'snap after{j}']
    return '\n'.join(plan + ['quit']), pages


def check(reference, trial):
    assert re.fullmatch('[a-zA-Z0-9]+', trial)
    evidence = Evidence(trial)
    screens.verify_overlay(evidence.path)
    folder = W / 'screens' / reference
    choices = list(selected(reference))
    assert len(choices) == 24 and not evidence.errors
    assert (folder / 'civic.txt').read_bytes() == (evidence.path / 'civic.txt').read_bytes()
    visited = {row[0]: row[1:] for row in evidence.table('pages')}
    widths, destinations = set(), set()
    for j, (expected, actual) in enumerate(zip(choices, evidence.table('followed'), strict=True), 1):
        name, paragraph, text, link, kind, ident, target = expected
        idx, category, number, x, y = map(int, actual[:5])
        word = actual[5]
        assert (idx, category, number) == (link, kind, ident), (trial, j, expected, actual)
        src = Page(evidence.path / f'source{j}.txt')
        dst = Page(evidence.path / f'dest{j}.txt')
        event = src.paras[paragraph]
        assert event.text == text, (trial, name, j, event.text)
        hits = [v for v in event.bag if int(v[5]) == idx and v[8] == word
                and int(v[0]) + 3 == x and int(v[1]) + 9 == y]
        assert len(hits) == 1, (trial, j, x, y, word)
        width, _, before = evidence.snap('before' + str(j))
        _, _, after = evidence.snap('after' + str(j))
        widths.add(width)
        assert before[y][x-1:x-1+len(word)] == word, (trial, j, word)
        assert src.title == before[7].strip() == Page(folder / (name + '.txt')).title
        assert dst.n and dst.title == after[7].strip() == Page(folder / (target + '.txt')).title
        _, mode, row = position(target)
        assert tuple(map(int, visited[f'dest{j}'][:4])) == (mode, row, mode, row), (trial, j, target)
        destinations.add(target)
    assert not evidence.errors and len(widths) == 1
    print(trial, len(choices), 'clicks,', len(destinations), 'targets,', widths.pop(), 'columns')


if __name__ == '__main__':
    args = ArgumentParser(description=__doc__)
    args.add_argument('reference')
    args.add_argument('trials', nargs='+')
    opts = args.parse_args()
    for trial in opts.trials:
        check(opts.reference, trial)

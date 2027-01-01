"""Cross-check names in the fortress unit sheet against the same historical figure."""

import collections
import re
import sys

from evidence import Evidence


def check(trial):
    t = Evidence(trial)
    t.expect('no display match' not in t.raw('status'), 'redraw timed out')
    goals = collections.defaultdict(set)
    for row in t.table('sheetLog'):
        if row[1] == 'N' and row[0].startswith('Needs'):
            key = dict(v.split('=', 1) for v in row[3:])['deity_id']
            if key != '-1':
                goals[row[0][5:]].add(key)
    names = {row[0]: row[2:] for row in t.table('gods')}
    gloss = {}
    for i, ids in goals.items():
        raw = t.raw('rawNeeds' + i)
        words = re.findall(r'pray to ([^.\n]+)\.', raw)
        t.expect(len(words) == len(ids) == 1, 'prayers in fixture', i, ids, words)
        w, h, lines = t.snap('More' + i)
        visible = ' '.join(' '.join(s[w-96:w-36] for s in lines[20:h-5]).split())
        for key, name in zip(ids, words):
            t.expect(gloss.setdefault(key, name) == name and name in visible, 'prayer', i, key, name)
            t.stats['prayers'] += 1
    t.expect(set(gloss) == set(names), 'missing deity', gloss, names)
    offsets = {}
    for row in t.table('relations'):
        tag = row[0]
        if row[1] == 'L':
            offsets[tag] = int(row[2])
        if row[1] != 'R' or row[5] != '15':
            continue
        key, native = row[4], row[-1]
        name = gloss[key]
        i = tag.removeprefix('relatives').removeprefix('Relations')
        t.expect(not goals[i] or key in goals[i], 'wrong deity', tag, goals[i], key)
        w, h, lines = t.snap(tag)
        x = w - 89
        y = 18 + 3 * (int(row[2]) - offsets[tag])
        block = [s[x:x+38].rstrip() for s in lines[y:y+3]]
        extra = '' if name == native else '«' + name + '»'
        t.expect(block == [native, 'Божество', extra], 'deity label', tag, key, block, extra)
        t.stats['epithets' if extra else 'plain names'] += 1
    t.expect((t.stats['prayers'], t.stats['epithets'], t.stats['plain names']) == (6, 4, 3), 'coverage')
    return t.result('resident-cards')


if __name__ == '__main__':
    assert sys.argv[1:], 'pass resCard trial names'
    sys.exit(not all([check(tag) for tag in sys.argv[1:]]))

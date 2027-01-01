"""Regression coverage for the first, two-colour paragraph of Personality/Traits."""

import re
import sys

from common import BUILD, dec, rows
from evidence import Evidence
from test_memories import gender
from test_sheets import colors, readpanels

# Seven residents of region1 span both sexes, single and mixed colour
# paragraphs, and lists of up to four weaknesses in one sentence.
SAMPLES = (
    'Она отличается сильной волей и умеет сосредоточиться.',
    'Она отлично разбирается в людях, но с трудом сопоставляет факты и очень плохо владеет словом.',
    'Она наделена богатым воображением и хорошо владеет словом, но с трудом сопоставляет факты и обладает слабым чутьём.',
    'Она обладает отличным чутьём, прекрасно ориентируется в пространстве и легко запоминает новое, но легко отвлекается и с большим трудом сопоставляет факты.',
    'Он обладает богатейшим воображением и отличается терпением, но неважно чувствует своё тело, плохо владеет словом, с трудом сосредоточивается и часто проявляет безволие.',
    'Он без труда сосредоточивается и хорошо владеет словом.',
    'Он очень хорошо чувствует своё тело, наделён музыкальным даром и быстро соображает, но легко отвлекается и с трудом придумывает новое.',
)


def check_levels(t):
    """Match every adjective level against the real, coloured text in a pause-only QA world."""
    t.expect('QA resident attributes restored' in t.raw('status'), 'not restored')
    data = t.table('residentLevels')
    attrs = set()
    for tier, mode, unit, sex, idx, attr, level, target, actual in data:
        t.expect(target == actual, 'attribute changed', unit, attr, target, actual)
        attrs.add((sex, attr, int(level)))
    t.expect(len(data) == len(attrs) == 208, 'attribute coverage', len(data), len(attrs))
    terms = {r[2]: r[3] for r in rows('phrases', BUILD) if r[:2] == ['D', 'mind']}
    if t.path.name in ('resCardAtt5','resCardAtt6'):
        # The two original screen recordings must keep their actual
        # captions, wrapping and colour spans. test_merge_people covers
        # the edited phrases for the same positions in the new build.
        terms.update({
            'absolutely no feel for music at all': 'начисто {лишён|лишена|лишено} музыкального слуха',
            'an astounding feel for the position of {pos} own body': 'ощущает малейшее движение своего тела',
            'a very good sense of the position of {pos} own body': 'очень хорошо чувствует своё тело',
            'a good kinesthetic sense': 'точно чувствует движения своего тела',
            'an ability to read emotions fairly well': 'верно распознаёт чужие эмоции',
            'a great feel for social relationships': 'отлично разбирается в людях',
            'a good feel for social relationships': 'хорошо разбирается в людях',
            'a poor ability to manage or understand social relationships': 'с трудом ладит с окружающими',
        })
    seen = set()
    for tag, kind, *info in t.table('sheetLog'):
        if kind != 'P':
            continue
        sex = int(info[1])
        w, h, grid = t.snap(tag)
        idx, width, group, raw, lines = next(readpanels(t.path / ('raw' + tag + '.txt')))
        text = ' '.join(dec(s) for s, _ in lines if s)
        t.expect(not re.search('[a-zA-Z{}|]', text), 'untranslated', tag, text[:75])
        for j, (s, col) in enumerate(lines):
            t.expect(grid[20+j][w-96:w-36].rstrip() == dec(s), 'screen', tag, j)
            t.expect(len(s) <= width and len(s) == len(col), 'width', tag, j)
        parts = re.findall(r'\[C:(\d+):0:0\]([^[]+)', dec(raw))
        t.expect(parts and [int(c) for c, _ in parts] == colors(lines), 'colours', tag)
        values = []
        for color, clause in parts:
            source = clause.strip().rstrip('.,').split(' has ', 1)[1]
            source = source.replace(' her ', ' {pos} ').replace(' his ', ' {pos} ')
            ru = []
            while source:
                # The conjunction in "languages and words" belongs to one term.
                key = next((k for k in terms if source == k or source.startswith((k + ', ', k + ' and '))), None)
                if key is None:
                    t.expect(False, 'missing term', tag, source[:68])
                    break
                seen.add((sex, key))
                ru.append(gender(terms[key], 1 - sex))
                source = re.sub('^(, | and )', '', source[len(key):])
            values.append(', '.join(ru[:-1]) + ' и ' + ru[-1] if len(ru) > 1 else ''.join(ru))
        expected = ('Она ' if sex == 0 else 'Он ') + ', но '.join(values) + '.'
        for word in ('обладает', 'поразительно'):
            t.expect(text.split().count(word) <= 2, 'repeated wording', tag, word)
        t.expect(text == expected, 'attribute text', tag, text[:88], expected[:88])
    t.stats['variants'] = len(seen)
    t.expect(t.stats['screens'] == 16 and len(seen) == 208, '13 attributes x 8 levels x 2 sexes', len(seen))
    return t.result('resident-levels')


def check(trial):
    t = Evidence(trial)
    if (t.path / 'residentLevels.txt').exists():
        return check_levels(t)
    for i, expected in enumerate(SAMPLES):
        name = 'Traits' + str(i)
        w, h, grid = t.snap(name)
        idx, width, kind, en, lines = next(readpanels(t.path / ('raw' + name + '.txt')))
        t.expect(idx == 0 and kind == b'personality' and b' has ' in en, 'panel', name)
        text = ' '.join(dec(s) for s, _ in lines if s)
        t.expect(text == expected, 'sentence', name, text)
        t.expect(colors(lines) == ([2, 4] if b'but ' in en else [2]), 'attribute colours', name)
        for j, (s, col) in enumerate(lines):
            t.expect(len(s) <= width and len(s) == len(col), 'width', name, j)
            t.expect(grid[20+j][w-96:w-36].rstrip() == dec(s), 'screen', name, j)
        if ', но ' in expected:
            red = b' '.join(s[c.index(4):] for s, c in lines if 4 in c)
            t.expect(dec(red).strip() == 'но ' + expected.split(', но ', 1)[1], 'weakness', name, dec(red))
        t.stats['lines'] += len(lines)
    return t.result('resident-attributes')


if __name__ == '__main__':
    assert sys.argv[1:], 'pass resCard trial names'
    sys.exit(not all([check(tag) for tag in sys.argv[1:]]))

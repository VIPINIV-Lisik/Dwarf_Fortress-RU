import re

from common import BASE, read

# common adds the optional work/deps directory to sys.path.
import pymorphy3

morph = pymorphy3.MorphAnalyzer()
cases = 'nomn gent datv accs ablt loct'.split()


def names(root):
    pairs = {}
    for f in (root / 'data/vanilla').glob('*/objects/creature*.txt'):
        for part in read(f).split('[CREATURE:')[1:]:
            a = re.search(r'\[NAME:([^:\]]+):([^:\]]+):[^\]]+\]', part)
            if a:
                pairs[part.split(']')[0]] = (a[1], a[2])
    return pairs


def basic(pairs):
    return sorted(
        {
            (x, y)
            for a, b in pairs.values()
            for x, y in zip(re.split(r'[- ]', a), re.split(r'[- ]', b))
        }
    )


def match(a, b):
    if a == b:
        return 'fixed'
    if a == 'глаз':
        return None
    for p in sorted(morph.parse(a), key=lambda p: p.tag.animacy != 'anim'):
        if not p.is_known or p.normalized.word != a and p.tag.POS == 'NOUN':
            continue
        if (
            p.tag.case != 'nomn'
            or p.tag.number != 'sing'
            or p.tag.POS not in ('ADJF', 'NOUN', 'PRTF')
        ):
            continue
        t = p.inflect({'plur', 'nomn'})
        if not t or t.word != b:
            continue
        words = []
        for number in ['sing', 'plur']:
            for case in cases:
                tags = {case, number}
                if p.tag.gender and number == 'sing':
                    tags.add(p.tag.gender)
                if (
                    case == 'accs'
                    and p.tag.POS == 'ADJF'
                    and (number == 'plur' or p.tag.gender == 'masc')
                ):
                    tags.add('anim')
                x = p.inflect(tags)
                if not x:
                    break
                words.append(x.word)
        if len(words) == 12 and words[0] == a and words[6] == b:
            if p.tag.gender == 'masc' and not a.endswith(('а', 'я')):
                words[3] = words[1]
            words[9] = words[7]
            return words


if __name__ == '__main__':
    a = basic(names(BASE))
    t = [(x, y, match(x, y)) for x, y in a]
    bad = [x + ' ' + y for x, y, v in t if not v]
    print('all', len(a), 'unresolved', len(bad))
    print(', '.join(bad))
    print('fixed', ', '.join(x for x, y, v in t if v == 'fixed'))
    print(
        'diffs',
        [
            (x, v[1], v[7])
            for x, y, v in t
            if v
            and v != 'fixed'
            and (not v[1].startswith(x[0]) or v[3] not in [v[1], x] and not x.endswith(('а', 'я')))
        ],
    )

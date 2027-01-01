"""Verify portion counts in translated inventory descriptions."""
from common import W, dec, enc
from test_grammar import lua_init


def check():
    _, _, grammar, _ = lua_init()
    capture = W / 'staging/adv_ui/reports/adv-gear-advUIGearFull80BW.tsv'
    labels = (line.split('\t')[4] for line in capture.read_text('utf8').splitlines() if '\tFISH\t' in line)
    names = sorted({label[:-1] for label in labels if label.endswith(',')})
    assert len(names) == 26
    units = {
        'порция': [1, 21, 101, 121],
        'порции': [2, 3, 4, 22, 23, 24, 102, 122],
        'порций': [5, 10, 11, 12, 13, 14, 15, 20, 25, 100, 111, 112, 113, 114],
    }
    failures = []
    checked = 0
    for noun, counts in units.items():
        for count in counts:
            for glyph, sex in [(chr(11), 'самец'), (chr(12), 'самка')]:
                for species in names:
                    expected = f'{species.capitalize()} ({sex}). Здесь {count} {noun}'
                    for prefix in ('пачка', 'stack of'):
                        text = f'{prefix} {count} {species}, {glyph}'
                        got = grammar[b'describe_supply'](enc(text))
                        if got != enc(expected):
                            failures.append((text, dec(got) if got else got, expected))
                        checked += 1
    print('Pack fish', checked, 'failures', len(failures))
    for example in failures[:4]:
        print(example)
    assert not failures


if __name__ == '__main__':
    check()

"""Short scholar topics use the same terminology as their longer histories."""
from collections import Counter, defaultdict
import re

from common import BUILD, enc, dec, rows, W


DISCIPLINES = {
    'philosophy': ('философия', 37), 'history': ('история', 20),
    'mathematics': ('математика', 49), 'engineering': ('инженерия', 62),
    'naturalist': ('естествознание', 13), 'geography': ('география', 22),
    'medicine': ('медицина', 65), 'chemistry': ('химия', 24),
}


def select(table):
    pairs = [(key, value) for key, value in table
             if ':' in key and key.partition(':')[0] in DISCIPLINES]
    assert len(pairs) == len(dict(pairs)) == 292
    return dict(pairs)


def check():
    ui = select(rows('dictionary', BUILD))
    exe = select(rows('exe_dict', BUILD))
    assert ui == exe
    for tag in ('dictionary', 'exe_dict'):
        assert select(rows(tag)).keys() == ui.keys()
    assert len(set(ui.values())) == len(ui)
    assert Counter(k.split(':')[0] for k in ui) == Counter({k:v[1] for k,v in DISCIPLINES.items()})
    headings = defaultdict(set)
    errors = []
    for key, value in ui.items():
        section, sub, title = key.split(':')
        parts = value.split(':')
        if len(parts) != 3 or parts[0] != DISCIPLINES[section][0] or not all(parts):
            errors.append((key, value))
            continue
        headings[section, sub].add(parts[1])
        assert dec(enc(value)) == value
        assert not re.search('[a-zA-Z]|  |[.]{3}', value), (key, value)
        assert all(p.strip() == p for p in parts)
        # The longest existing topic in these dictionaries used 76 cells.
        assert len(value) <= 76, (key, len(value), value)
    errors.extend((k, v) for k,v in headings.items() if len(v) != 1)
    expected = {
        'history:sourcing:role of state bias and propaganda': 'роль предвзятости властей и пропаганды',
        'history:sourcing:role of systemic bias': 'систематические искажения в источниках',
        'engineering:construction:wood lamination': 'склеивание слоёв древесины',
        'engineering:machine:theory of pulley': 'принцип действия блока',
        'engineering:machine:double-acting piston bellows': 'поршневые мехи двойного действия',
        'engineering:optics:theory of rainbows': 'оптическое объяснение радуги',
        'geography:surveying:staff': 'геодезическая рейка',
        'naturalist:theory:climatic adaptation': 'приспособление к климату',
        'philosophy:specialized:language grammar': 'грамматика',
        'philosophy:specialized:politics economic policy': 'экономическая политика',
        'mathematics:geometry:inscribed triangle on diameter is right':
            'вписанный угол, опирающийся на диаметр, прямой',
        'mathematics:geometry:volume of sphere': 'объём шара',
        'mathematics:geometry:surface area of sphere': 'площадь сферы',
        'mathematics:numbers:root 2 irrational': 'иррациональность корня из 2',
        'mathematics:numbers:root 2 to 5 digits': 'корень из 2 с точностью до 5 значащих цифр',
    }
    for n in (4, 6):
        expected[f'mathematics:geometry:pi to {n} digits'] = f'число пи с точностью до {n} значащих цифр'
    for key, title in expected.items():
        if ui[key].split(':')[-1] != title:
            errors.append((key, ui[key], title))
    assert not errors, (len(errors), errors[:6])
    # Headings are labels, not the longer "made a discovery" predicates.
    narrative = (W/'edits/research.tsv').read_text('utf8')
    for phrase in ('предвзятости властей и пропаганды', 'применение блока',
                   'геодезической рейки', 'оптическое объяснение радуги'):
        assert phrase in narrative
    print(len(ui), 'unique short topics in both dictionaries,', len(headings), 'consistent headings,',
          len(expected), 'verified meanings')


if __name__ == '__main__':
    check()

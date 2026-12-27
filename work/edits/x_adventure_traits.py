"""Short axes in Adventure Mode's detailed personality editor."""


def apply(t):
    # The first choice starts in column 29. The labels start in column 1.
    labels={
        'Quits easily <-> Too stubborn': 'Легко сдаётся — упорствует',
        'Quarreler    <->    Flatterer': 'Сварливость — льстивость',
        # These two axes have explicit midpoints. A slash keeps all three
        # choices visible without covering the first control in column 29.
        'Merciful - Impartial -  Cruel': 'Мягок/беспристрастен/жесток',
        'Despairs - Hopeful - Presumes': 'Отчаяние/надежда/уверенность',
        'Shameless     <->     Bashful': 'Бесстыдство — застенчивость',
        '--> Emotionally obsessive': '-> Сила привязанности',
        '--> Swayed by emotions': '-> Влияние чужих эмоций',
        'Overreliant <> Disdain advice': 'Ищет советов — отвергает их',
        'Too deliberate <> Thoughtless': 'Медлит — действует сгоряча',
    }
    # Literal leading padding differs between exe_dict and the UI lookup.
    found=set()
    for source in sorted(set(t.data['exe_dict']) | set(t.data['dictionary'])):
        key=source.strip()
        if key in labels:
            assert len(labels[key])<=28
            t.term(source,labels[key],'existing')
            found.add(key)
    assert found==labels.keys(),labels.keys()-found

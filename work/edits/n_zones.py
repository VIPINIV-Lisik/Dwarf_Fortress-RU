from common import load_terms


def apply(t):
    # The leading space distinguishes the count after a zone name from
    # unrelated words such as "patient" in a personality description.
    for key, label in {
        ' squads assigned': ' отр.',
        ' present': ' на месте',
        ' patient': ' пациент',
        ' imprisoned': ' под стражей',
    }.items():
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, label, 'existing')
    # The assigned and unassigned versions of the name use separate lookups.
    # The top of the zone editor also has to leave space for the rename button.
    for part, ru in load_terms('zone-names.tsv').items():
        name='Unnamed '+part
        title=ru+' без названия'
        assert name in t.data['dictionary'] and len(title)<=32
        t.term(name,title,'existing')
    for key, label in load_terms('zones.tsv').items():
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

"""Case labels and phrases assembled by the justice and intelligence panels."""
from common import load_terms


# The same fragments occur in interrogation reports and in Legends. r_plots
# reads these spellings before this module runs and also keeps the old ones.
RECRUITMENT = load_terms('justice-recruitment.tsv')
MEETING = load_terms('justice-meetings.tsv')
OFFICE_PRESSURE = 'пользуется полномочиями на посту «{R}» в сообществе'


def apply(t):
    def edit(key, label):
        assert t.value(key, 'exe_dict') is not None, key
        # The game concatenates text on either side of names, numbers and
        # linked events. Keep the original amount of whitespace at both ends.
        left = key[:len(key)-len(key.lstrip())]
        right = key[len(key.rstrip()):]
        assert label and label == label.strip()
        t.term(key, left+label+right, 'existing')
        # A separate UI lookup can receive the same clause without padding.
        # Keep its grammatical case, without adding standalone dictionary keys.
        if key != key.strip() and t.value(key.strip()) is not None:
            t.term(key.strip(), label, 'ui')

    t.terms_tsv('justice.tsv', layer='existing')
    for key, label in load_terms('justice-panel.tsv').items():
        edit(key, label)

    # The original game spells "slow" as "alow" in the case list.
    for key in ('Conspiracy to alow labor', 'conspiracy to slow labor', 'a conspiracy to slow labor'):
        edit(key, 'Сговор с целью замедлить работы' if key[0].isupper() else 'сговор с целью замедлить работы')
    for key, label in {
        'job order violation': 'невыполнение задания',
        'production order violation': 'невыполнение указа о производстве',
        'export prohibition violation': 'нарушение запрета на вывоз',
    }.items():
        edit(key, label)
        edit('a '+key, label)
    for group in (MEETING, RECRUITMENT):
        for key, label in group.items():
            edit(key, label)
    edit(' and refused', MEETING['and refused'])
    for key, label in load_terms('justice-plots.tsv').items():
        edit(key, label)

    # These are the journal's titles embedded in descriptions of agreements.
    for key, title in {
        'a foiled embezzlement conspiracy': 'Foiled Embezzlement Conspiracy',
        'a foiled bribery conspiracy': 'Foiled Bribery Conspiracy',
        'a foiled corruption conspiracy': 'Foiled Corruption Conspiracy',
        'a framing plot': 'Framing Plot',
        'a war starting plot': 'War Starting Plot',
        'an infiltration plot': 'Infiltration Plot',
        'an assassination plot': 'Assassination Plot',
        'a sabotage plot': 'Sabotage Plot',
        'an abduction plot': 'Abduction Plot',
        'bound service': 'Bound Servitude',
        'a guide agreement': 'Guide Agreement',
        'a promise of position': 'Promise of Position',
    }.items():
        edit(key, t.value(title, 'exe_dict').lower())

    # The report can identify an intermediary before naming the accused.
    # "Implicated" links the person giving evidence to another participant.
    for key, label in load_terms('justice-evidence.tsv').items():
        edit(key, label)

    # Confessions use the definite article. An indefinite article occurs
    # elsewhere in the game and should retain its own grammatical case.
    for key, label in load_terms('justice-interrogations.tsv').items():
        edit(key, label)

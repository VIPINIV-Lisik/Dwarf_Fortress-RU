from common import load_terms


def apply(t):
    # Buttons in the squad panel are fixed width, including the border.
    for key, label in load_terms('squad.tsv').items():
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')
    t.term('Edit','Изм.','ui')
    for s in ('щитs/bucklers','shields/bucklers','Shields/bucklers'):
        t.term(s,'щиты и баклеры' if s[0].islower() else 'Щиты и баклеры','ui')
    for name in ('shield/buckler','щит/buckler'):
        t.term(name,'щит или баклер','ui')

    # These are suffixes of status reports. They can occur after jobs as
    # well as military orders. Keep the separating space and brackets.
    for reason, label in load_terms('squad-reasons.tsv').items():
        key = ' (' + reason + ')'
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, ' (' + label + ')', 'existing')

    for key, label in {
        'Editing routine ': 'Правка режима — ',
        'Bolts nearby but assigned to hunters: ': 'Болтов рядом в резерве охотников — ',
        'Bolts nearby and available: ': 'Свободных болтов рядом — ',
        'Bolts loaded: ': 'Заряжено болтов — ',
    }.items():
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, label, 'existing')

    t.terms_tsv('military-orders.tsv', layer='existing')


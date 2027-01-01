"""Production orders, workshop limits and the conditions editor."""
from common import load_terms


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    for key, label in load_terms('work-orders.tsv').items():
        edit(key, label)

    for word, when in [('daily', 'каждый день'), ('monthly', 'каждый месяц'),
                       ('seasonally', 'каждый сезон'), ('yearly', 'каждый год')]:
        for condition, what in [('', ''), ('conditions ', 'условия ')]:
            edit('Restarts if completed, '+condition+'checked '+word,
                 'Повторять по завершении. Проверять '+what+when)

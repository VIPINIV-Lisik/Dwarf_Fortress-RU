"""Production orders, workshop limits and the conditions editor."""


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    for key, label in {
        'A manager is required to coordinate': 'Для распределения заказов',
        'work orders.': 'нужен управляющий.',
        'All work orders must be validated': 'Управляющий должен утвердить',
        'by the manager before they become': 'каждый заказ, прежде чем',
        'active.': 'его начнут выполнять.',
        'Suggested conditions': 'Готовые условия',
        '0 = Can use any shop': '0 — без ограничений',
        ' shop(s)': ' мастерск.',
        'Amount of ': 'Что считать — ',
        'available is ': 'В наличии ',
        'at least': 'не меньше',
        'at most': 'не больше',
        'less than': 'меньше',
        'greater than': 'больше',
        'One-time order': 'Разовый заказ',
        'One-time order, conditions checked daily': 'Разовый заказ. Проверять условия каждый день',
        'Satisfied for next check': 'Сейчас условие выполнено',
        'Not satisfied for next check': 'Сейчас условие не выполнено',
        'must first be activated': 'Достаточно начать заказ',
        'must first be completed': 'Нужно завершить заказ',
    }.items():
        edit(key, label)

    for word, when in [('daily', 'каждый день'), ('monthly', 'каждый месяц'),
                       ('seasonally', 'каждый сезон'), ('yearly', 'каждый год')]:
        for condition, what in [('', ''), ('conditions ', 'условия ')]:
            edit('Restarts if completed, '+condition+'checked '+word,
                 'Повторять по завершении. Проверять '+what+when)

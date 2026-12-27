"""Material agreement and controls for lever-operated buildings."""


def apply(t):
    # The two action buttons are only 12 cells apart. "Pull the lever"
    # is the separate, longer job description used in the task list.
    for key, label in {
        'Link lever': 'Соединить',
        'Link plate': 'Соединить',
        'Pull lever': 'Дёрнуть',
        ' Lever': ' рычаг',
        'Show linked buildings': 'Связанные постройки',
        'Need accessible mechanisms.': 'Нужны два доступных механизма.',
        'Click a building to link to ': 'Выберите постройку. Источник сигнала — ',
        'will be installed at ': 'Место установки — ',
        'will be installed at target': 'Место установки — выбранная постройка',
        'Link a building to trigger': 'Подключить постройку',
        'No mechanism for trigger': 'Нет механизма для источника сигнала',
    }.items():
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    table = t.tables['agree']
    known = {tuple(row[:2]): row for row in table}
    for parts in (['N', 'рычаг', 'm'], ['N', 'рычаги', 'p'], ['S', 'рычаг', 'рычаги']):
        if tuple(parts[:2]) in known:
            assert known[tuple(parts[:2])] == parts
            continue
        table.append(parts)
        t.changes.append((t.mark, 'agree/'+parts[0], parts[1], '', parts[2]))

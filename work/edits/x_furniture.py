"""Agreement for materials and multi-word items in the DF 53.18 building selector."""


def apply(t):
    # The lower-case suffix with a leading space belongs to the job
    # catalogue. It must still match "... стойка для доспехов" there.
    for key, label in {
        'Armor Stand': 'Доспешная стойка',
        ' Armor Stand': ' Доспешная стойка',
        'Assign new display items': 'Выбрать экспонаты',
        'You must designate a tomb': 'Для погребения создайте',
        'before this coffin will': 'зону «Гробница»',
        'be used for burial.': 'на месте этого гроба.',
        'You must designate a dungeon': 'Чтобы держать здесь заключённых,',
        'before this restraint will': 'включите это место',
        'be used for imprisonment.': 'в зону «Темница».',
        'Install colony when ready': 'Заселить улей при возможности',
        'Do not install colony': 'Не заселять улей',
        '   * Requires wild colony or': '   * Нужен дикий рой или',
        '   * Existing hive': '     рой из другого улья',
        'Gather any products': 'Собирать продукты улья',
        '   * Destroys colony': '   * При сборе рой погибнет',
        '   * Requires a jug': '   * Нужен кувшин',
        'Ready to be split': 'Рой можно разделить',
        'Not ready to be split': 'Рой пока нельзя разделить',
    }.items():
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    table = t.tables['agree']
    known = {tuple(row[:2]): row for row in table}

    def add(*parts):
        key = parts[:2]
        row = list(parts)
        if key in known:
            assert known[key] == row, (row, known[key])
            return
        table.append(row)
        known[key] = row
        t.changes.append((t.mark, 'agree/'+parts[0], parts[1], '', ' '.join(parts[2:])))

    # These three plant raws emit an adjective where most other woods
    # already have an M record. Match the adjective, not a creature name.
    for adjective, wood, genitive, gender in (
        ('дубовый', 'дуб', 'дуба', 'm'),
        ('берёзовый', 'берёза', 'берёзы', 'f'),
        ('ясеневый', 'ясень', 'ясеня', 'm'),
    ):
        stem = adjective[:-2]
        add('M', adjective, wood, genitive, gender, adjective, stem+'ая', stem+'ое', stem+'ые')

    for name, plural, gender in (
        ('кофр', 'кофры', 'm'),
        ('оружейная стойка', 'оружейные стойки', 'f'),
        ('доспешная стойка', 'доспешные стойки', 'f'),
        ('вытяжной стол', 'вытяжные столы', 'm'),
        ('ловушка для зверей', 'ловушки для зверей', 'f'),
    ):
        add('N', name, gender)
        add('N', plural, 'p')
        add('S', name, plural)

    # DF adds -s/-es to the final token. The first translation pass can
    # therefore pluralize only the noun. Key the next pass on that input.
    add('S', 'стойка', 'стойки')
    for raw, plural in (
        ('вытяжной столы', 'вытяжные столы'),
        ('оружейная стойки', 'оружейные стойки'),
        ('доспешная стойки', 'доспешные стойки'),
    ):
        add('N', raw, 'p', plural)

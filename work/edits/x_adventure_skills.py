"""Point pools, skill selection and attributes in Adventure mode."""


def apply(t):
    # The two balances show unspent points. Prices sit beside the controls.
    for source, label in {
        'Attributes remaining: ': 'Очки характеристик: ',
        'Skill remaining: ': 'Очки навыков: ',
        'Attribute points: ': 'Очки характеристик: ',
        'Skill points: ': 'Очки навыков: ',
        'Your Attributes and Skills': 'Характеристики и навыки',
        'Accept attributes and skills': 'Подтвердить выбор',
    }.items():
        assert source in t.data['exe_dict'], source
        t.term(source, label, 'existing')

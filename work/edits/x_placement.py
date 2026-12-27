"""Placement panels, tile restrictions and traps in the fortress build menu."""


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    # The instructions are separate lines in a fixed panel, 42 columns wide.
    for key, label in {
        'Set the draw direction below.': 'Выберите, куда будет подниматься мост.',
        'Then select the corners of the bridge.': 'Затем укажите два угла моста.',
        'Set the friction and auto-dump direction.': 'Задайте трение и сторону выгрузки.',
        'Auto-dumping is not required.': 'Автовыгрузку можно отключить.',
        'Set the liquid flow direction below.': 'Выберите направление потока.',
        'Water flows from the adjacent input tile': 'Насос забирает воду с соседней клетки',
        'and from the tile below the input tile.': 'и с клетки прямо под ней.',
        'Horizontal axles can vary in length.': 'Длину горизонтального вала можно менять.',
        'Set the orientation below.': 'Выберите направление.',
        'Set the orientation and speed below.': 'Выберите направление и скорость.',
        'Water wheels are 1x3 or 3x1.': 'Размер водяного колеса — 1х3 или 3х1.',
        'The long side should align': 'Расположите длинную сторону колеса',
        "with the water's flow.": 'вдоль течения.',
        "A ballista's orientation cannot be changed": 'Баллисту нельзя повернуть',
        "A catapult's orientation cannot be changed": 'Катапульту нельзя повернуть',
        'A bolt thrower can be freely turned by the': 'Стрелок может поворачивать болтомёт.',
        'operator.  Choose a resting orientation.': 'Выберите исходное направление.',
        'Resets': 'Повтор',
        'One use only': 'Один раз',
        'Water does not trigger': 'Не реагирует на воду',
        'Magma does not trigger': 'Не реагирует на магму',
        'Minecarts do not trigger': 'Не реагирует на вагонетки',
        'Creatures do not trigger': 'Не реагирует на существ',
        'Creature trigger settings': 'Срабатывание от существ',
        'Citizens trigger': 'Реагирует на жителей',
        'Citizens do not trigger': 'Не реагирует на жителей',
        'Need trigger type': 'Выберите условие срабатывания',
        'Something has triggered a pressure plate!': 'Сработала нажимная плита!',
    }.items():
        assert len(label) <= 42, (key, label)
        edit(key, label)

    for key, label in {
        'Building present': 'Здесь уже есть постройка',
        'Must be inside': 'Можно ставить только в помещении',
        'Must be outside': 'Нужно место под открытым небом',
        'Needs to be anchored on edge': 'Закрепите у края',
        'Needs adjacent wall': 'Рядом должна быть стена',
        'Needs ground or near machine': 'Нужна опора или соседний механизм',
        'Needs walkable perimeter': 'По краям нужен проход',
        'Hidden, cannot build at this location': 'Нельзя строить на неразведанной клетке',
        'Too close to edge': 'Слишком близко к краю карты',
        'Cannot build at highest level': 'На верхнем уровне строить нельзя',
        'Must remove construction': 'Сначала разберите сооружение',
        'No mud/soil for farm': 'Для грядки нужна почва или ил',
        'Mud is left by water': 'После затопления остаётся ил',
        'Must span multiple elevations': 'Выберите несколько уровней по высоте',
        'Keep building after placement': 'Продолжать строительство',
        'Use closest material': 'Брать ближайший материал',
        'Use last material': 'Брать прежний материал',
        'Select material after placement': 'Выбирать материал после размещения',
    }.items():
        edit(key, label)

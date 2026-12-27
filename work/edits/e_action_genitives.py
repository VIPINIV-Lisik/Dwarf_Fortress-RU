"""Correct the action noun in the last slot of a generated name."""
# These pairs belong only to columns 14 and 15 of words.txt. A noun with
# the same spelling can have a different role, e.g. хлопок and хлопка.
ACTION_GENITIVE = {
    'бросок': 'броска',
    'хлопок': 'хлопка',
    'прыжок': 'прыжка',
    'замысел': 'замысла',
    'ливень': 'ливня',
    'рывок': 'рывка',
    'кувырок': 'кувырка',
    'мыльная пена': 'мыльной пены',
    'оползень': 'оползня',
    'чутьё': 'чутья',
    'брызги': 'брызг',
    'наведение моста': 'наведения моста',
    'сдирание кожи': 'сдирания кожи',
    'зной': 'зноя',
    'раскопки': 'раскопок',
    'градобой': 'градобоя',
    'оттенок': 'оттенка',
    'тычок': 'тычка',
    'плетение сетей': 'плетения сетей',
    'палящий зной': 'палящего зноя',
    'цепкая хватка': 'цепкой хватки',
    'мытьё': 'мытья',
    'владение оружием': 'владения оружием',
    'прокладка туннеля': 'прокладки туннеля',
    'барабанная дробь': 'барабанной дроби',
    'глоток': 'глотка',
    'поиски': 'поисков',
}


def apply(t):
    changed = 0
    for index,row in enumerate(t.tables['words']):
        action = row[14]
        genitive = ACTION_GENITIVE.get(action)
        if genitive and row[15] != genitive:
            t.domain('former_action',str(index),row[15])
            t.change(row, 15, genitive, 'words', action)
            changed += 1
    t.meta['action_genitives'] = changed

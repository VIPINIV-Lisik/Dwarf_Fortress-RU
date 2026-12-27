"""Text exclusively used by the object testing arena in 53.18."""
def apply(t):
    # The three selectors begin at columns 5, 26 and 46. Leave at least one
    # empty cell before the next column, including on the shortest buttons.
    clouds = {
        'No cumulus clouds':'Без кучевых облаков',
        'Scattered cumulus':'Редкие кучевые',
        'Many cumulus (rain)':'Много кучевых, дождь',
        'Cumulonimbus (rain)':'Кучево-дождевые',
        'Cirrus':'Перистые облака',
        'No stratus':'Без слоистых облаков',
        'Altostratus':'Высокослоистые',
        'Stratus (rain)':'Слоистые с дождём',
        'Nimbostratus (rain)':'Слоисто-дождевые',
    }
    assert max(map(len,clouds.values()))<=20
    for key,label in clouds.items():
        assert key in t.data['exe_dict'],key
        t.term(key,label,'existing')
    t.lines("""
Set the weather, temperature, and time.|Погода, температура и время суток
Side #|Сторона №
Adding water|Добавить воду
Adding magma|Добавить магму
Adding snow|Добавить снег
Adding mud|Добавить грязь
Removing fluids and spatter|Убрать жидкости и брызги
Change the weather, temperature, and time.|Изменить погоду, температуру и время суток.
Create a tree to place in the arena.|Посадить дерево на арене.
Tame/mountable|Приручить и разрешить езду верхом
Early afternoon|После полудня
Late afternoon|Ближе к вечеру
Late night|Глубокая ночь
""",'existing')
    for key,label in [('Dawn','Рассвет'),('Dusk','Сумерки'),('Midnight','Полночь'),('Cool','Прохладно')]:
        t.term(key,label,'ui')

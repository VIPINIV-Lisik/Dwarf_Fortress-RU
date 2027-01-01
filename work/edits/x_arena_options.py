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
    t.terms_tsv('arena.tsv', layer='existing')
    for key,label in [('Dawn','Рассвет'),('Dusk','Сумерки'),('Midnight','Полночь'),('Cool','Прохладно')]:
        t.term(key,label,'ui')

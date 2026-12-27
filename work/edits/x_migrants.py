"""Fortress migrant notifications. Keep one arrival distinct from a group."""


def apply(t):
    for source, value in {
        'Some migrants have arrived at this unhappy place.':
            'В эту безрадостную крепость прибыли переселенцы.',
        'Some migrants have arrived at this unhappy place, despite the danger.':
            'Несмотря на опасность, в эту безрадостную крепость прибыли переселенцы.',
        'Some migrants have decided to brave this terrifying place, knowing it may be their tomb.':
            'Переселенцы пришли в этот гиблый край, зная, что он может стать их могилой.',
        'Some migrants have arrived at this miserable place, despite the danger.':
            'Несмотря на опасность, в эту злосчастную крепость прибыли переселенцы.',
        'Some migrants have decided to brave this terrifying place, knowing it may be their miserable tomb.':
            'Переселенцы пришли в этот гиблый край, хотя здесь их может ждать жалкий конец.',
        'Some migrants have decided to brave this terrifying unhappy place, knowing it may be their tomb.':
            'Переселенцы пришли в этот мрачный, гиблый край, рискуя найти здесь могилу.',
        'Some migrants have arrived at this miserable place.':
            'В эту злосчастную крепость прибыли переселенцы.',
        'A migrant has arrived at this unhappy place, despite the danger.':
            'Несмотря на опасность, в эту безрадостную крепость прибыл переселенец.',
        'A migrant has decided to brave this terrifying unhappy place.':
            'Переселенец отважился прийти в этот мрачный, гиблый край.',
        'A migrant has decided to brave this terrifying place.':
            'Переселенец отважился прийти в этот гиблый край.',
        'A migrant has arrived at this unhappy place.':
            'В эту безрадостную крепость прибыл переселенец.',
        'A migrant has decided to brave this terrifying miserable place.':
            'Переселенец отважился прийти в эту гиблую, злосчастную крепость.',
        'A migrant has arrived at this miserable place.':
            'В эту злосчастную крепость прибыл переселенец.',
        'A migrant has arrived at this miserable place, despite the danger.':
            'Несмотря на опасность, в эту злосчастную крепость прибыл переселенец.',
        'Migrants were too nervous to make the journey this season to this miserable fortress.':
            'В этом сезоне переселенцы побоялись идти в эту злосчастную крепость.',
        'Migrants refused to journey to such a dangerous and miserable fortress this season.':
            'В этом сезоне переселенцы отказались идти в опасную и злосчастную крепость.',
        'Migrants refused to journey to such a dangerous and unhappy fortress this season.':
            'В этом сезоне переселенцы не захотели идти в опасную и безрадостную крепость.',
        'Migrants were too nervous to make the journey this season to this unhappy fortress.':
            'В этом сезоне переселенцы побоялись идти в эту безрадостную крепость.',
        'Migrants were too nervous to make the journey this season.':
            'В этом сезоне переселенцы побоялись отправиться в путь.',
        'Migrants refused to journey to such a dangerous fortress this season.':
            'В этом сезоне переселенцы отказались идти в столь опасную крепость.',
        'Migrants were too wary to make the journey this season.':
            'В этом сезоне переселенцы не рискнули отправиться в путь.',
        'Migrants refused to journey to this unhappy fortress this season.':
            'В этом сезоне переселенцы отказались идти в эту безрадостную крепость.',
    }.items():
        assert source in t.data['exe_dict'] and source in t.data['dictionary']
        assert len(value) <= 80
        t.term(source, value, 'existing')

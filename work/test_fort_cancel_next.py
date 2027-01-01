"""Job interruptions and workshop requests using the same raw report slots as DF."""
import sys

from common import BUILD, W, read
from test_adventure_text import initial


def report(render, source, expected):
    for mode in (('translate_report',), ('announcement', False), ('announcement', True)):
        func, *args = mode
        actual = render(func, source, *args)
        assert actual == expected, (mode, source, actual, expected)


def interruptions(render):
    actors = {
        'the snow goat': 'снежная коза',
        'a snow goat 13': 'снежная коза 13',
        'the snow goats': 'снежные козы',
        'an elk': 'вапити',
        'the moose': 'лось',
        'the pike': 'щука',
        'the pike 4': 'щука 4',
        'a goblin 42': 'гоблин 42',
        'the wolves': 'волки',
        'a goblin 4 bowman': 'гоблин-лучник 4',
        'a grizzly bear (tame)': 'ручной гризли',
        'the ghost of the elf': 'призрак эльфа',
        'a giant cave spider': 'гигантский пещерный паук',
        'the iron pike': 'железная пика',
        'Unknown Actor 42': 'Unknown Actor 42',
    }
    for actor, label in actors.items():
        raw = 'Interrupted by ' + actor
        actual = render('cancel_cause', raw)
        assert actual == 'помеха — ' + label, (raw, actual, label)
        report(render, 'Урист, Miner cancels Dig: ' + raw + '.',
               'Шахтёр Урист отменяет задание «Копка». Помеха — ' + label + '.')
    report(render, 'Урист, Miner cancels Dig: Interrupted by combat.',
           'Шахтёр Урист отменяет задание «Копка». Помешал бой.')
    print(len(actors) + 1, 'interruption examples, both announcement modes and reports')


def supplies(render):
    examples = {
        '5 iron pikes': 'нужно 5 железных пик',
        '1 iron pikes': 'нужна 1 железная пика',
        '2 iron pikes': 'нужно 2 железные пики',
        '11 scrolls': 'нужно 11 свитков',
        '12 socks': 'нужно 12 носков',
        '15 iron morningstars': 'нужно 15 железных моргенштернов',
        '25 свитки из волокон льна': 'нужно 25 свитков из волокон льна',
        '5 носки из шерсти овцы': 'нужно 5 носков из шерсти овцы',
        '2 pairs of socks': 'нужно 2 пары носков',
        '1 pair of socks': 'нужна 1 пара носков',
        '5 валики для свитка': 'нужно 5 комплектов валиков для свитка',
        '2 ведра с водой': 'нужно 2 ведра с водой',
        '5 блоков': 'нужно 5 блоков',
        '21 шапки из шерсти овцы': 'нужна 21 шапка из шерсти овцы',
        '1 кольца из хрусталя': 'нужно 1 кольцо из хрусталя',
        '1 учебные мечи из древесины манго': 'нужен 1 учебный меч из древесины манго',
        '2 учебные копья из древесины манго': 'нужно 2 учебных копья из древесины манго',
        '5 большие зубчатые диски из древесины манго': 'нужно 5 больших зубчатых дисков из древесины манго',
        '21 учебные топоры из древесины манго': 'нужен 21 учебный топор из древесины манго',
        '22 гигантские лезвия топора из древесины манго': 'нужно 22 гигантских лезвия топора из древесины манго',
        '1 игрушечные лодки из атласного шпата': 'нужна 1 игрушечная лодка из атласного шпата',
        '12 ножи для нарезки из древесины манго': 'нужно 12 ножей для нарезки из древесины манго',
        '1 гнездовые ящики из атласного шпата': 'нужен 1 гнездовой ящик из атласного шпата',
    }
    for raw, expected in examples.items():
        actual = render('cancel_cause', 'Потребности ' + raw)
        assert actual == expected, (raw, actual, expected)
        note = expected[0].upper() + expected[1:]
        assert render('shop_need', '[Требуется ' + raw + ']') == '[' + note + ']', raw
        report(render, 'Урист, Miner cancels Pickup equipment: Needs ' + raw + '.',
               'Шахтёр Урист отменяет задание «Взять снаряжение». ' + note + '.')
    report(render, 'Урист, Miner cancels Pickup equipment: Потребности 1 учебные мечи из древесины манго in linked stockpile!',
           'Шахтёр Урист отменяет задание «Взять снаряжение». На связанном складе нужен 1 учебный меч из древесины манго!')
    report(render, 'Урист, Miner cancels Pickup equipment: Needs 5 scrolls, 2 iron pikes and 1 учебные мечи из древесины манго.',
           'Шахтёр Урист отменяет задание «Взять снаряжение». Нужно 5 свитков, 2 железные пики и 1 учебный меч из древесины манго.')
    assert render('cancel_cause', 'Needs 5 scrolls and a trunk of hogs') is None
    assert render('shop_need', '[Требуется 2 unknown supplies]') is None
    assert render('cancel_cause', 'Needs 5 горные пики') == 'нужны горные пики (5 шт.)'
    assert render('cancel_cause', 'Needs 1 ручные жернова') == 'нужен 1 ручной жёрнов'
    assert render('cancel_cause', 'Needs 2 учебных меча из особого сплава') == 'нужно 2 учебных меча из особого сплава'
    assert render('cancel_cause', 'Needs 5 картин из «Рассвета»') == 'нужно 5 картин из «Рассвета»'
    print(len(examples), 'counted requirements, workshop captions and cancellation reports')


def mixed_terms(render):
    """The native hook may translate just the prefix and the noun."""
    examples = {
        '1 строительные материалы': 'нужен 1 строительный материал',
        '2 готовое изделие': 'нужно 2 готовых изделия',
        '5 выделанные шкуры': 'нужно 5 выделанных шкур',
        '11 готовые блюда': 'нужно 11 готовых блюд',
        '21 части растений': 'нужна 21 часть растения',
        '22 мелкое живое животное': 'нужно 22 мелких живых животных',
        '25 мелкие существа с экстрактом': 'нужно 25 мелких существ с экстрактом',
        '101 головной убор': 'нужен 101 головной убор',
        '111 части тела': 'нужно 111 частей тела',
        '112 детали ловушек': 'нужно 112 деталей ловушек',
        '121 секции трубы': 'нужна 121 секция трубы',
        '122 крышка люка': 'нужно 122 крышки люков',
        '125 стойка для доспехов': 'нужно 125 стоек для доспехов',
        '1 детали катапульты': 'нужен 1 комплект деталей катапульты',
        '2 детали болтомёта': 'нужно 2 комплекта деталей болтомёта',
        '25 детали баллисты': 'нужно 25 комплектов деталей баллисты',
        '1 пара носков': 'нужна 1 пара носков',
        '2 пара ботинок': 'нужно 2 пары ботинок',
        '5 пара кожаных перчаток': 'нужно 5 пар кожаных перчаток',
        '11 пара носков': 'нужно 11 пар носков',
        '12 пара сапог': 'нужно 12 пар сапог',
        '21 пара сапог': 'нужна 21 пара сапог',
        '22 пара сапог из кожи койота': 'нужно 22 пары сапог из кожи койота',
        '101 пара перчаток из кожи лисы': 'нужна 101 пара перчаток из кожи лисы',
        '111 пара сапог из кожи койота': 'нужно 111 пар сапог из кожи койота',
        '2 пары носков': 'нужно 2 пары носков',
        '11 пар сапог': 'нужно 11 пар сапог',
        '101 оружие': 'нужна 101 единица оружия',
        '22 доспехи': 'нужно 22 предмета доспехов',
        '121 ткань': 'нужна 121 единица ткани',
        '122 единица ткани': 'нужно 122 единицы ткани',
        '115 комплект деталей баллисты': 'нужно 115 комплектов деталей баллисты',
        '111 древесный уголь': 'нужно 111 единиц древесного угля',
        '5 сыр': 'нужно 5 порций сыра',
        '21 сырое хрустальное стекло': 'нужна 21 единица сырого хрусталя',
        '14 семена': 'нужно 14 семян',
        '2 огранённый самоцвет из зелёного стекла': 'нужно 2 огранённых самоцвета из зелёного стекла',
        '21 огранённые самоцветы из хрусталя': 'нужен 21 огранённый самоцвет из хрусталя',
        # Already inflected, or a different item with an ambiguous English alias.
        '5 строительных материалов': 'нужно 5 строительных материалов',
        '2 готовых изделия из серебра': 'нужно 2 готовых изделия из серебра',
        '2 секции трубы': 'нужно 2 секции трубы',
        '2 трубы': 'нужно 2 трубы',
        '5 трубок': 'нужно 5 трубок',
        '1 ларь': 'нужен 1 ларь',
        '2 ларя': 'нужно 2 ларя',
        '5 ящиков': 'нужно 5 ящиков',
        '2 листа': 'нужно 2 листа',
        '5 листов': 'нужно 5 листов',
        '1 единица ткани': 'нужна 1 единица ткани',
        '2 единицы ткани': 'нужно 2 единицы ткани',
        '2 огранённых самоцвета из хрусталя': 'нужно 2 огранённых самоцвета из хрусталя',
        '1 комплект деталей катапульты': 'нужен 1 комплект деталей катапульты',
        '21 предмет доспехов': 'нужен 21 предмет доспехов',
        '101 порция сыра': 'нужна 101 порция сыра',
        '111 единиц сырого хрусталя': 'нужно 111 единиц сырого хрусталя',
        '1 листья или плоды': 'нужен 1 лист или плод',
        '2 лист или плод': 'нужно 2 листа или плода',
        '11 листья и плоды': 'нужно 11 листьев и плодов',
        '21 листья и плоды': 'нужен 21 предмет из категории «Листья и плоды»',
        '5 семена и 22 листья или плоды': 'нужно 5 семян и 22 листа или плода',
        '2 листья или плоды and 1 metal bar': 'нужно 2 листа или плода и 1 металлический слиток',
        '3 листья и плоды, 1 брёвна и 21 ткань': 'нужно 3 предмета из категории «Листья и плоды», 1 бревно и 21 единица ткани',
        '22 leaves and fruit': 'нужно 22 предмета из категории «Листья и плоды»',
        '24 листья и плоды': 'нужно 24 предмета из категории «Листья и плоды»',
        '24 предмета из категории «Листья и плоды»': 'нужно 24 предмета из категории «Листья и плоды»',
        '5 листьев или плодов': 'нужно 5 листьев или плодов',
        '12 листьев и плодов': 'нужно 12 листьев и плодов',
        '5 готовых блюд и 1 металлический слиток': 'нужно 5 готовых блюд и 1 металлический слиток',
    }
    for raw, expected in examples.items():
        actual = render('cancel_cause', 'Потребности ' + raw)
        assert actual == expected, (raw, actual, expected)
        caption = render('shop_need', '[Требуется ' + raw + ']')
        assert caption == '[' + expected[0].upper() + expected[1:] + ']', (raw, caption, expected)
    report(render, 'Урист, Miner cancels Dig: Потребности 21 строительные материалы in linked stockpile.',
           'Шахтёр Урист отменяет задание «Копка». На связанном складе нужен 21 строительный материал.')
    report(render, 'Урист, Miner cancels Dig: Потребности 22 листья или плоды и 101 ткань.',
           'Шахтёр Урист отменяет задание «Копка». Нужно 22 листа или плода и 101 единица ткани.')
    assert render('cancel_cause', 'Потребности 2 листья или плоды и 1 unknown supply') is None
    print(len(examples), 'mixed supply labels and protected inflections')


def mixed_catalogue(render):
    # Some localized entries and their English counterparts deliberately
    # use different words, e.g. «труба» and «трубка». Keep the input noun.
    variants = {
        'ларь': ('нужен', 'ларя', 'ларей'),
        'ковчег': ('нужен', 'ковчега', 'ковчегов'),
        'флакон': ('нужен', 'флакона', 'флаконов'),
        'фигурка': ('нужна', 'фигурки', 'фигурок'),
        'труба': ('нужна', 'трубы', 'труб'),
        'секция трубы': ('нужна', 'секции трубы', 'секций трубы'),
        'стойка для доспехов': ('нужна', 'стойки для доспехов', 'стоек для доспехов'),
        'крышка люка': ('нужна', 'крышки люков', 'крышек люков'),
    }
    rows = [line.split('\t') for line in read(BUILD / 'df-ru/jobitems.txt').splitlines() if line.startswith('N\t')]
    assert len(rows) == 245
    assert sum(row[2] in variants for row in rows) == 16
    amounts = (1, 2, 5, 11, 14, 21, 22, 25, 101, 112, 121)
    for _, english, one, many, _, plural, *_ in rows:
        for n in amounts:
            raw = f"{n} {many if plural == '1' else one}"
            if one in variants:
                word, few, gen = variants[one]
                last = 0 if 11 <= n % 100 <= 14 else n % 10
                label = one if last == 1 else few if 2 <= last <= 4 else gen
                expected = f"{word if last == 1 else 'нужно'} {n} {label}"
            else:
                expected = render('cancel_cause', f'Needs {n} {english}')
            actual = render('cancel_cause', 'Потребности ' + raw)
            assert actual and actual == expected, (english, raw, expected, actual)
            caption = render('shop_need', '[Требуется ' + raw + ']')
            assert caption == '[' + actual[0].upper() + actual[1:] + ']', (raw, caption, actual)
            repeat = render('cancel_cause', 'Потребности ' + actual.partition(' ')[2])
            assert repeat == actual, (raw, repeat, actual)
    print(len(rows), 'localized job terms at', len(amounts), 'counts, workshop and repeated requirements')


def recordings(render):
    """Original cancellation messages, without any substitutions."""
    barrel = ' Ниш Асдугузол отменяет задание «Изготовить деревянную бочку». '
    linked = 'На связанном складе нужны брёвна.'
    examples = {
        'fortDutyWorker107A': 'Командир ополчения' + barrel + linked,
        'fortProd112S': 'Мастер по дереву' + barrel + linked,
        'fortProductN2': 'Мастер по дереву' + barrel + 'Нужны брёвна.',
        'fortUILever03': 'Земледелец Кол Лертетакрул отменяет задание «Построить здание». Опасная местность.',
    }
    for tag, expected in examples.items():
        lines = read(W / 'screens' / tag / 'reportsLog.txt').splitlines()
        source, = [line.split('\t')[5] for line in lines if '\tCANCEL_JOB\t' in line]
        report(render, source, expected)
    print(len(examples), 'original recorded job cancellations')


def catalogue(render):
    """Generated requests using complete item labels recorded in the gear list."""
    from evidence import Evidence
    from test_adv_ui_gear import data, read_pages

    recording = Evidence('playGearFull110OW')
    labels = read_pages(recording, data(recording))
    assert not recording.errors, recording.errors[:3]
    forms = {
        'свитки': ('нужен 1 свиток', '2 свитка', '5 свитков'),
        'носки': ('нужен 1 носок', '2 носка', '5 носков'),
        'учебные мечи': ('нужен 1 учебный меч', '2 учебных меча', '5 учебных мечей'),
        'учебные копья': ('нужно 1 учебное копьё', '2 учебных копья', '5 учебных копий'),
        'учебные топоры': ('нужен 1 учебный топор', '2 учебных топора', '5 учебных топоров'),
        'разделочные ножи': ('нужен 1 разделочный нож', '2 разделочных ножа', '5 разделочных ножей'),
        'обвалочные ножи': ('нужен 1 обвалочный нож', '2 обвалочных ножа', '5 обвалочных ножей'),
        'разделочные вилки': ('нужна 1 разделочная вилка', '2 разделочные вилки', '5 разделочных вилок'),
        'ножи для нарезки': ('нужен 1 нож для нарезки', '2 ножа для нарезки', '5 ножей для нарезки'),
        'гнездовые ящики': ('нужен 1 гнездовой ящик', '2 гнездовых ящика', '5 гнездовых ящиков'),
        'книжные шкафы': ('нужен 1 книжный шкаф', '2 книжных шкафа', '5 книжных шкафов'),
        'игрушечные лодки': ('нужна 1 игрушечная лодка', '2 игрушечные лодки', '5 игрушечных лодок'),
        'игрушечные молотки': ('нужен 1 игрушечный молоток', '2 игрушечных молотка', '5 игрушечных молотков'),
        'игрушечные топоры': ('нужен 1 игрушечный топор', '2 игрушечных топора', '5 игрушечных топоров'),
        'игральные кости': ('нужна 1 игральная кость', '2 игральные кости', '5 игральных костей'),
        'набедренные повязки': ('нужна 1 набедренная повязка', '2 набедренные повязки', '5 набедренных повязок'),
        'большие зубчатые диски': ('нужен 1 большой зубчатый диск', '2 больших зубчатых диска', '5 больших зубчатых дисков'),
        'гигантские лезвия топора': ('нужно 1 гигантское лезвие топора', '2 гигантских лезвия топора', '5 гигантских лезвий топора'),
    }
    samples = {label for label, _ in labels.values() if ' из ' in label and label.partition(' из ')[0] in forms}
    assert len(samples) == 720, len(samples)
    for label in sorted(samples):
        head, _, material = label.partition(' из ')
        one, few, many = forms[head]
        for count, text in ((1, one), (2, 'нужно ' + few), (5, 'нужно ' + many)):
            raw = f'{count} {label}'
            expected = text + ' из ' + material
            actual = render('cancel_cause', 'Needs ' + raw)
            assert actual == expected, (raw, actual, expected)
            caption = render('shop_need', '[Требуется ' + raw + ']')
            assert caption == '[' + expected.capitalize() + ']', (raw, caption, expected)
    print(len(samples), 'recorded gear labels, three synthetic counts each in cancellations and workshops')


def check():
    _, _, _, render = initial()
    interruptions(render)
    supplies(render)
    mixed_terms(render)
    mixed_catalogue(render)
    if '--archive' in sys.argv:
        recordings(render)
        catalogue(render)


if __name__ == '__main__':
    check()

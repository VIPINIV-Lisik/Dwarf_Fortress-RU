"""Test rare 53.18 events. Use --captures to replay the local world archives."""

import argparse
import re

from common import W, dec, enc
from history_rows import glob_pages, page_file
from test_grammar import lua_init
from test_legend_tense import checked_translate, set_figures
from test_legoffline import page_renderer


def present_checker(terms):
    """Flag historical predicates in recorded events, ignoring quoted titles."""
    verbs = {dec(key) for table in (b'past', b'past_plural') for key in terms[table]}
    verbs.update(('происходит', 'звучит', 'срабатывает', 'появляется', 'служит'))
    present = re.compile(r'\b(?:'+'|'.join(map(re.escape, sorted(verbs)))+r'|склоняет к сговору)\b')
    date = re.compile(r'^(?:\D{1,35}\d+(?:-го|-м)? год[ау]|В незапамятные времена)\b')

    def find(text):
        if date.match(text):
            return present.search(re.sub('«[^»]*»', '', text))

    return find


def check():
    lua, _, g, handlers = lua_init()
    present = present_checker(g[b'terms'])
    assert present('В 14 году их похищают из деревни.')
    assert present('В середине лета 2 года вышел на площадь. Проповедь звучит в селе.')
    assert not present('В 14 году появилось произведение «Проповедь звучит в лесу».')
    assert not present('Проповедь звучит в городке.')
    render = page_renderer(lua)
    tr = checked_translate(lua, handlers[b'translate'])
    set_figures(lua, {1: 0, 2: 1, 3: 1, 4: 0})

    def row(*spans):
        lines = ['page']
        for i, span in enumerate(spans):
            kind, ident, text = (-1, -1, span) if isinstance(span, str) else span
            for word in text.split():
                link = i if kind >= 0 else -1
                lines.append(f'0\t0\t{int(len(lines)==1)}\t0\t0\t{link}\t{kind}\t{ident}\t{word}')
        raw = enc('\n'.join(lines))
        first = render(raw, tr)
        again = render(first, tr)

        def shown(data):
            fields = (line.split(b'\t', 8)[8] for line in data.split(b'\n')[1:])
            return dec(b' '.join(word for word in fields if word))

        text = shown(first)
        assert text == shown(again), (text, shown(again))
        return text

    woman = (0, 1, 'Гешуд Красочелюстова')
    man = (0, 2, 'Додок Прыгокрывов')
    guild = (6, 8, 'Честные Мишени')
    town = (1, 21, 'Кивантин.')
    got = row('В 9 году', woman, 'погибла в бою. Убийца —', man, 'Это происходит в крепости', town)
    assert got.endswith('Это произошло в крепости Кивантин.'), got
    got = row('В 73 году', man, 'обратился с проповедью к общине', guild, 'и обличил общину',
              (6, 9, 'Пепельное Причастие.'), 'Проповедь звучит в городке', town)
    assert got.endswith('Проповедь прозвучала в городке Кивантин.'), got
    for action, expected in [('похищают из поселения', 'похитили из поселения'),
                             ('хоронят заживо в крепости', 'похоронили заживо в крепости'),
                             ('погребают в городке', 'погребли в городке'),
                             ('обезглавливают в городке', 'обезглавили в городке'),
                             ('сжигают заживо в городке', 'сожгли заживо в городке'),
                             ('распинают в поселении', 'распяли в поселении'),
                             ('разрубают на части в городке', 'разрубили на части в городке')]:
        got = row('В 106 году', (0, 1, 'Гешуд Красочелюстову'), action, town)
        assert got == f'В 106 году Гешуд Красочелюстову {expected} Кивантин.', got
    got = row('In the early summer of 132, Десерт Песней was created by', man, 'in', town)
    assert 'появилось произведение «Десерт Песней». Автор —' in got, got
    got = row('In 79,', woman, 'decided to become a mercenary, operating out of', town)
    assert 'решила служить наёмником. Базой стало поселение Кивантин.' in got, got
    got = row('В 188 году', woman, 'склоняет к сговору сосед', (0, 4, 'Мария Светлина'),
              'чтобы найти исполнителей своих замыслов в', town, woman, 'встретился',
              (0, 4, 'Мария Светлина'), 'and предложил взятку. План сработал.')
    assert 'вовлекла в заговор соседку Марию Светлину, чтобы найти исполнителей' in got, got
    assert 'встретилась с Марией Светлиной.' in got, got
    assert got.endswith('Инициатор встречи предложил взятку. План сработал.'), got
    got = row('В 7 году несколько представителей народа «люди-воробьи» из', (4, 74, 'Джунглей Позолоты'),
              'присоединяются к', (6, 8, 'Честным Мишеням'), 'в', town)
    assert 'присоединились к Честным Мишеням' in got, got
    for label, expected in [('Усыпанному Каменьями Коготь', 'Усыпанному Каменьями Когтю'),
                            ('Алому Коготь', 'Алому Когтю'),
                            ('Серебряному Щит', 'Серебряному Щиту'),
                            ('Золотой Башня', 'Золотой Башне'),
                            ('Алым Вороны', 'Алым Воронам'),
                            ('Алой Щит', 'Алой Щит'),
                            ('Серебряному Щиту', 'Серебряному Щиту'),
                            ('Усыпанному Каменьями Когтю', 'Усыпанному Каменьями Когтю'),
                            ('Братству Возвеличивания', 'Братству Возвеличивания')]:
        got = row('В 7 году несколько представителей народа «люди-воробьи» из', (4, 74, 'Джунглей Позолоты'),
                  'присоединяются к', (6, 8, label), 'в', town)
        assert f'присоединились к {expected} в' in got, got
    got = row('Ранней осенью 3 года', guild, 'и', (6, 9, 'Благоговейный Рог'), 'клянутся поддержать',
              (6, 10, 'Неизбежный Театр'), 'в войне на условиях взаимности.')
    assert 'поклялись поддержать Неизбежный Театр' in got, got
    for verb, past in [('продаёт', 'продала'), ('застаёт врасплох', 'застала врасплох'),
                       ('загоняет в угол', 'загнала в угол')]:
        got = row('В 182 году', woman, verb, (0, 2, 'Додока Прыгокрывова.'))
        assert past in got, got
    got = row('В 65 году', (6, 12, 'Ключи Расплющивания'), 'из', (6, 10, 'Восхваляемой Гильдии'),
              'завершают строительство «Знаменитый Мост», связав', (1, 22, 'Столподухи'), 'и', town)
    assert 'завершили строительство «Знаменитый Мост»' in got, got
    for who, source, weapon, verb, title, skill in [
        (woman, 'Арбалет носитель', 'crossbow', 'получила', 'арбалетчик', 'умелую стрельбу из арбалета'),
        (man, 'Арбалет Мастер', 'crossbow', 'получил', 'мастер арбалета', 'умелую стрельбу из арбалета'),
        (woman, 'Клинок Искусный', 'sword', 'получила', 'искусный мечник', 'умелое владение мечом'),
    ]:
        got = row('In the early spring of 171,', who, f'received the title of {source} in', guild,
                  f'after attaining sufficient skill with the {weapon}.')
        assert got == (f'Ранней весной 171 года {who[2]} {verb} звание «{title}» в сообществе '
                       f'«Честные Мишени» за {skill}.'), got
    witness = (0, 3, 'Бакс Мерзоодиноков')
    got = row('В 160 году под влиянием', (0, 1, 'Гешуд Красочелюстовой'), man, 'обещает', witness,
              'to give', woman, 'должность в сообществе', (6, 8, '«Честные Мишени'), '».')
    assert got == ('В 160 году под влиянием Гешуд Красочелюстовой Додок Прыгокрывов пообещал Баксу '
                   'Мерзоодинокову предоставить Гешуд Красочелюстовой должность в сообществе «Честные Мишени».'), got
    got = row('В 170 году', woman, 'получает должность «королевский советник» в',
              (6, 8, 'Янтарном Привидение,е'), 'appointed by', man,
              'in fulfillment of a promise to', (0, 3, 'Бакс Мерзоодиноков.'))
    assert got == ('В 170 году Гешуд Красочелюстова получила должность «королевский советник» в Янтарном '
                   'Привидении. Решение о назначении принял Додок Прыгокрывов, сдержав обещание, данное '
                   'Баксу Мерзоодинокову.'), got
    got = row('В 198 году в сообществе', (6, 8, '«Честные Мишени'), '» due to ongoing surveillance on the contact',
              woman, 'as the plot unfolded,', man, 'осуждают за попытку похищения.', man, 'implicated',
              woman, 'during interrogation.')
    assert got == ('В 198 году в сообществе «Честные Мишени» постоянно следили за связным по имени Гешуд Красочелюстова. '
                   'Когда заговор раскрылся, Додока Прыгокрывова осудили за попытку похищения. '
                   'Додок Прыгокрывов на допросе назвал сообщника. Это Гешуд Красочелюстова.'), got
    got = row('In the midwinter of 198, due to ongoing surveillance as the plot unfolded,', woman,
              'was convicted as a go-between in a conspiracy to commit attempted kidnapping by',
              (6, 8, 'Честные Мишени.'))
    assert 'Гешуд Красочелюстову осудили за посредничество при попытке похищения по сговору.' in got, got
    assert got.endswith('Приговор вынес суд сообщества «Честные Мишени».'), got
    got = row('In the early winter of 125, Заблуждения. the Chief was authored by', man,
              'in', (1, 21, 'Грубоканьоны.'))
    assert '«Заблуждения о предводителе»' in got and 'Додок Прыгокрывов' in got, got
    got = row('В 158 году под влиянием', (0, 3, 'Бакса Мерзоодинокова'), 'via', woman, man,
              'обещает', (0, 4, 'Мария Светлина'), 'to give', witness, 'должность в сообществе', guild)
    assert 'при посредничестве Гешуд Красочелюстовой' in got, got
    assert 'Додок Прыгокрывов пообещал Марии Светлиной, что Бакс Мерзоодиноков' in got, got
    got = row('В 168 году', man, 'начинает передавать часть незаконно полученных денег',
              (0, 1, 'Гешуд Красочелюстовой.'), woman, 'проводит встречу. Собеседник —',
              (0, 2, 'Додок Прыгокрывов.'), 'Шантажист грозит предать огласке растрату.')
    assert 'Гешуд Красочелюстова встретилась с Додоком Прыгокрывовым.' in got, got
    got = row('В 124 году', man, 'вовлекает в заговор другого персонажа. Это',
              (0, 3, 'Бакс Мерзоодиноков.'), 'Замысел в том, чтобы обзавестись агентом в поселении',
              (1, 21, 'Столподухи.'), woman, 'приглашает персонажа', (0, 3, '«Бакс Мерзоодиноков»'),
              'на встречу с персонажем', (0, 4, '«Мария Светлина»,'),
              'где последний предложил отомстить за преследования. Цель мести —', (0, 2, 'Додок Прыгокрывов.'))
    assert 'вовлёк в заговор' in got and 'Гешуд Красочелюстова пригласила' in got, got
    assert 'где собеседница предложила отомстить' in got, got
    got = row('В середине осени 1 года', (6, 8, 'Странный Полосатый Рок'), 'устраивает шествие в поселении',
              (1, 21, 'Мерзкий Колокол'), 'на празднике «Жестокое Празднество». Шествие начинается у здания '
              '«Башни Привязанности» и, пройдя весь путь, возвращается туда же. В программе — костюмы.')
    assert 'устроил шествие' in got and 'Шествие началось' in got and 'вернулось туда же' in got, got

    # Site pages break the programme at a link to the deity. The list
    # may begin or end with that link or continue in a second text slot.
    site = (1, 21, 'Скреплённом Касании')
    festival = ('В середине лета 147 года в', site, 'на празднике «Аквамариновое Празднество» сообщество',
                (6, 8, '«Конфедерации Плеска'))
    god = (0, 3, 'Этур Аквамариновый')
    got = row(*festival, '» проводит обряд. В программе — жертвенное подношение, воскурение благовоний '
              'и декламация «Мудрость Бдительности, acrobats and images of', god, '».')
    assert got.endswith('воскурение благовоний, декламация «Мудрость Бдительности», выступление акробатов '
                        'и изображения божества по имени Этур Аквамариновый.'), got
    got = row(*festival, '» устраивает шествие. Путь шествия пролегает от Алмазного Собора до Цитадели Ошеломления. '
              'The event featured images of', (*god[:2], god[2] + ','), 'criers in front, banners and candles.')
    assert '«Конфедерации Плеска» устроило шествие. Путь шествия пролегал от Алмазного Собора' in got, got
    assert got.endswith('изображения божества по имени Этур Аквамариновый, глашатаи во главе шествия, знамёна и свечи.'), got
    got = row(*festival, '» проводит обряд. The event featured the sacrifice of предметs, storytelling, costumes, '
              'acrobats and images of', (*god[:2], god[2] + '.'))
    assert got.endswith('провело обряд. В программе — жертвенное подношение, рассказы, костюмы, выступление акробатов '
                        'и изображения божества по имени Этур Аквамариновый.'), got
    got = row(*festival, '» проводит обряд. The event featured storytelling, the sacrifice of предметs, costumes, images of',
              god, 'and a recital of Известность Нароста.')
    assert got.endswith('рассказы, жертвенное подношение, костюмы, изображения божества по имени Этур Аквамариновый '
                        'и чтение произведения «Известность Нароста».'), got
    got = row(*festival, '» устраивает шествие. Пройдя по всему маршруту, участники шествия возвращаются к месту сбора '
              'в Весёлом Поникании. The event featured images of', (0, 3, 'Аре,'),
              'a performance of Блестящее Чудо, the giving of предметs, candles and banners.')
    assert 'участники шествия вернулись к месту сбора' in got, got
    assert got.endswith('Аре, исполнение «Блестящее Чудо», раздача подарков, свечи и знамёна.'), got
    for source, expected in [('кость голого кротопса crafts', 'поделки из кости голого кротопса'),
                             ('кожа чёрного медведя crafts', 'поделки из кожи чёрного медведя'),
                             ('кожа гигантского протея legwear', 'штаны из кожи гигантского протея')]:
        got = row('В 130 году', woman, 'of', guild, 'получает прибыль, торгуя на пути из',
                  (1, 22, 'Столподухи'), 'в', (1, 21, 'Землесверл.'), f'Товар — {source}.')
        assert 'получила прибыль, торгуя' in got and got.endswith(f'Товар — {expected}.'), got
    got = row('В 112 году', man, 'отправляется в', (1, 21, 'Землесверл'),
              'after being exiled following a criminal conviction.')
    assert got.endswith('отправился в поселение «Землесверл» после изгнания по приговору суда.'), got
    for n in ('21st', '22nd', '23rd', '24th'):
        got = row('В 172 году', woman, 'вывозит', (2, 57, 'Найденное Остриё'), 'из', (1, 21, 'Хороносумраки'),
                  f'как добычу. Событие носит имя «{n} разгром Хороносумраки».')
        assert f'«{n[:-2]}-й разгром Хороносумраки»' in got, got
    got = row('In the early spring of 9,', (0, 3, "the гоблин Бакс Мерзоодиноков's"),
              'нижний передний зуб was smashed by', (0, 12, 'the бронзовый колосс Стобса Метоколов — Гром Господства.'))
    assert 'раздробил нижний передний зуб бронзовый колосс' in got, got
    assert 'гоблину по имени Бакс' in got or 'Баксу Мерзоодинокову' in got, got
    got = row('В 181 году', woman, 'встретилась с', man, 'Инициатор встречи предложил взятку.',
              man, 'не уважает', woman, 'и отказывается.')
    assert 'не уважал' in got and got.endswith('и отказался.'), got
    got = row('In 122,', woman, 'stopped responding to the outside world in',
              (1, 21, 'Согбенный Копейщик'), 'after failing to create an artifact.')
    assert 'перестала реагировать на окружающий мир' in got and 'after' not in got, got
    got = row('В 144 году происходит событие', (11, 34, '«23rd Кража at Привидение Марает'), '».')
    assert 'произошло событие «23-я кража. Место — Привидение Марает».' in got, got
    got = row('В 38 году происходит событие',
              (11, 35, '«Похищение of the дварф Мосус Дозоромостова at Грядущеторг'), '».')
    assert got == ('В 38 году произошло событие «Похищение в поселении Грядущеторг. '
                   'Жертва — дварф Мосус Дозоромостова».'), got
    for who, verb in [(woman, 'возглавила'), (man, 'возглавил')]:
        got = row('В середине лета 49 года', (6, 94, 'Изверг Спутывания'), 'напал на',
                  (6, 121, 'Отшельническое Русло'), 'из', (6, 100, 'Целомудренной Комнаты'),
                  'в', (1, 45, 'Урокопосохе.'), 'Оборону возглавляет', who)
        assert got.endswith(f'Оборону {verb} {who[2]}'), got
    got = row('В 145 году начинается война', (11, 35, '«Война Насилия».'))
    assert 'началась война' in got, got
    got = row('В середине зимы 7 года члены организации', (6, 89, '«Сырой Совет'),
              '» общими усилиями учреждают должность «лорд».')
    assert got.endswith('члены организации «Сырой Совет» общими усилиями учредили должность «лорд».'), got
    got = row('В 114 году', woman, 'начинает передавать', (0, 2, 'Додоку Прыгокрывову'),
              'часть незаконно полученных денег.', man, 'встретился с', (0, 1, 'Гешуд Красочелюстовой.'),
              'and шантажировал раскрытием растраты используя должность grain commissioner of',
              (6, 89, 'Сырой Совет.'), 'План сработал.')
    assert got.endswith('Шантажист пригрозил предать огласке растрату на посту уполномоченного по делам '
                        'зерновых запасов в сообществе «Сырой Совет». План сработал.'), got
    got = row('В 67 году', (0, 25, 'дикобразоподобный демон Лерине Крадозагадочнов'),
              'получает должность «хозяин» в', guild)
    assert 'получил должность' in got, got
    got = row('В 74 году сообщество', (6, 12, '«Завитая Лига»'), 'побеждает сообщество',
              (6, 14, '«Роскошные Щетины»'), 'и назначает', man, 'главой поселения', (1, 21, '«Урноимена».'))
    assert 'победило сообщество' in got and 'и назначило' in got, got
    for original, expected in [
        ('Инициатор встречи неверно оценивает обстановку и прибегает к угрозам.',
         'Инициатор встречи неверно оценил обстановку и прибегнул к угрозам.'),
        ('Инициатор встречи предлагает взятку.', 'Инициатор встречи предложил взятку.'),
        ('Инициатор встречи предложил взятку. План срабатывает.',
         'Инициатор встречи предложил взятку. План сработал.'),
        ('где собеседник прибегает к угрозам. План срабатывает.',
         'где собеседница прибегнула к угрозам. План сработал.'),
        ('В ход идёт лесть.', 'В ход пошла лесть.'),
        ('где собеседник неверно оценивает обстановку и пускает в ход лесть.',
         'где собеседница неверно оценила обстановку и пустила в ход лесть.'),
    ]:
        got = row('В 166 году', man, 'встретился с', woman, original, witness, 'отказался.')
        assert expected in got, got
    got = row('В 191 году', man, 'встретился с', woman, 'Инициатор встречи взывает к сочувствию, '
              'напоминая об общей вере в божество по имени', god)
    assert 'Инициатор встречи воззвал к сочувствию' in got, got
    for word, phrase in [('совершает путешествие в', 'совершили путешествие в'),
                         ('возвращается в', 'вернулись в')]:
        got = row('Поздним летом 172 года', (0, 3, 'гоблин Бакс Мерзоодиноков,'), man, 'and', woman,
                  word, (1, 21, 'Скреплённое Касание.'))
        assert phrase in got, got
    got = row('In the early summer of 168,', woman, 'was forced to retreat from', man, "despite the latter's wounds.")
    assert 'отступила, несмотря на раны противника' in got, got
    got = row('В 130 году группа', (6, 8, '«Благоуханные Жнецы'), '» становится главной преступной организацией в',
              (1, 21, 'Скреплённом Касании.'))
    assert '«Благоуханные Жнецы» стала главной' in got, got
    got = row('In 131,', guild, 'declared', (1, 21, 'Скреплённое Касание'), 'to be a holy city.')
    assert 'сообщество «Честные Мишени» объявило поселение' in got, got
    got = row('In 178,', guild, 'of', (6, 12, 'Царство Продажи'), 'rebuilt',
              (7, 98, 'Церковь Аметиста'), 'in', (1, 21, 'Приглаженный Лабиринт.'))
    assert 'община «Честные Мишени» из сообщества «Царство Продажи» восстановила здание' in got, got
    for name in ('Символ Веры Кошек', 'Усыпанный Каменьями Символ Веры'):
        got = row('В 138 году', (6, 38, name), 'образуется в', (1, 21, 'Прыгопорыве.'))
        assert 'образовался в' in got, got
    print('Rare Legends events and stable links verified on two passes')


def check_captures(prefix='dfArchive', holdout=None, extra_prefix=None):
    """Keep local snapshots optional. No installation or running game is needed."""
    from hd_capture import verify_profile
    from leg_corpus import Page
    from screens import verify_finished

    def slots(page):
        for line in page.split(b'\n')[1:]:
            cell = line.split(b'\t', 8)
            if len(cell) == 9:
                yield cell

    def compare(source, target, key):
        count = linked = 0
        nonempty = False
        for old, new in zip(slots(source), slots(target), strict=True):
            assert old[5:8] == new[5:8], (key, old[5:8], new[5:8])
            linked += old[5] != b'-1'
            if b'1' in new[2:4]:
                nonempty = False
            if new[8]:
                count += not nonempty
                nonempty = True
                assert not re.search(rb'[a-zA-Z]{2,}', new[8]), (key, count, dec(new[8]))
        return count, linked

    def load(page):
        return page_file(page).read_bytes().replace(b'\r', b'')

    def live(paths, capture, pages, paragraphs):
        verify_profile(capture, 'Q')
        captured = list(glob_pages(capture))
        assert len(captured) == pages
        count = links = 0
        for path in captured:
            length, linked = compare(load(paths[path.name]), load(path), path)
            links += linked
            count += length
            if holdout or extra_prefix:
                # This is a fixed sample. Restrict the tense check to dated
                # paragraphs, leaving titles and general descriptions alone.
                for i, para in enumerate(Page(path).paras):
                    assert not present(para.text), (path, i, para.text)
        assert count == paragraphs, (capture.name, count)
        print(capture.name, pages, 'pages,', count, 'paragraphs,', links, 'linked text slots')
        return links

    total_links = 0
    for world, pages, paragraphs, live_pages, live_paragraphs in [
        ('A', 115, 36643, 19, 8429), ('B', 94, 66503, 16, 17556),
    ]:
        sources = W/'screens'/('dfSources'+world)
        capture = W/'screens'/(prefix+world+'Q')
        verify_finished(sources)
        lua, _, g, handlers = lua_init()
        present = present_checker(g[b'terms'])
        render = page_renderer(lua)
        translate = checked_translate(lua, handlers[b'translate'])
        paths = {p.name: p for p in glob_pages(sources)}
        assert len(paths) == pages
        count = 0
        for path in paths.values():
            source = load(path)
            count += compare(source, render(source, translate), path)[0]
            lua.gccollect()
        assert count == paragraphs, (world, count)
        if world == 'B':
            # One extra biography was opened to check the destination of a link.
            paths.update({p.name: p for p in glob_pages(W/'screens/dfExtraB')})
        print(world, paragraphs, 'replayed paragraphs')
        total_links += live(paths, capture, live_pages, live_paragraphs)
    assert total_links == 166032, total_links
    def additional(world, source, pages, paragraphs, links):
        sources = W/'screens'/source
        verify_finished(sources)
        paths = {p.name: p for p in glob_pages(sources)}
        assert len(paths) == pages
        count = live(paths, W/'screens'/(prefix+world+'Q'), pages, paragraphs)
        assert count == links, (world, count)
        return count

    if holdout:
        total_links += additional('C', holdout, 114, 13780, 83707)
    if extra_prefix:
        total_links += additional('D', extra_prefix+'DQ', 28, 3833, 22777)
        total_links += additional('E', extra_prefix+'EQ', 28, 5601, 35152)
    print(total_links, 'linked text slots verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true', help='Also verify both local 53.18 archives')
    parser.add_argument('--capture-prefix', default='dfArchive', help='Trial prefix before AQ through EQ')
    parser.add_argument('--holdout', help='Source trial for the third world. Also check dated sentences in all captures.')
    parser.add_argument('--extra-prefix', help='Source trial prefix for the two additional worlds DQ and EQ')
    args = parser.parse_args()
    if any(v is not None and not v.isalnum() for v in (args.capture_prefix, args.holdout, args.extra_prefix)):
        parser.error('Invalid capture name')
    check()
    if args.captures or args.holdout or args.extra_prefix:
        check_captures(args.capture_prefix, args.holdout, args.extra_prefix)

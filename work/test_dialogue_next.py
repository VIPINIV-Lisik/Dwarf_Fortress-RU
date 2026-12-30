"""Adventure questions and service choices, including partially translated input."""
import argparse

from common import W, dec, enc, read
from test_grammar import lua_init


def statement(tr, raw, expected, short=False):
    actual = dec(tr[b'announcement'](enc(raw), short))
    assert actual == expected, (raw, actual, expected)
    repeated = dec(tr[b'announcement'](enc(actual), short))
    assert repeated == actual, ('second pass', actual, repeated)


def questions(tr, target, toward, about, whom):
    # Executable fragments 10261, 10265, 10266 and 10272. Each prefix
    # can reach the renderer in English or pretranslated by the game.
    for english, native, expected, brief in (
        ('Please guide me to ', 'Прошу, проводите меня в ',
         f'Прошу, проводите меня к {toward}.', f'Проводите меня к {toward}.'),
        ('What can you tell me about ', 'Что вы можете рассказать о ',
         f'Что вы можете рассказать {about}?', f'Что знаете {about}?'),
        ('Can you tell me where I can find ', 'Не подскажете, где найти ',
         f'Не подскажете, где найти {whom}?', f'Где найти {whom}?'),
        ('Can you tell me the way to ', 'Не укажете путь в ',
         f'Подскажете, как пройти к {toward}?', f'Как пройти к {toward}?'),
    ):
        for prefix in (english, native):
            raw = prefix + target + expected[-1]
            statement(tr, raw, expected)
            statement(tr, 'You say: ' + raw, 'Вы: ' + expected)
            statement(tr, raw, brief, True)


def named_creatures(tr):
    # playTalk114FinalW, choiceData, type 78. Keep one example of each
    # species outside the ordinary races, including old-world variants.
    cases = (
        ('циклоп', 'Бронзоискр — Вспышка Земли', 'циклопу', 'о циклопе', 'циклопа'),
        ('слепой пещерный огр', 'Кед Узороуздов', 'слепому пещерному огру',
         'о слепом пещерном огре', 'слепого пещерного огра'),
        ('динго', 'Иким Хладополировкова', 'динго', 'о динго', 'динго'),
        ('троглодит', 'Эб Жаворонкоплющева', 'троглодиту', 'о троглодите', 'троглодита'),
        ('лунное создание', 'Рупола Сумракосудьбова', 'лунному созданию',
         'о лунном создании', 'лунное создание'),
        ('теневая огрица', 'Ракуст Судьбопризракова', 'теневой огрице',
         'о теневой огрице', 'теневую огрицу'),
        ('сумеречное создание', 'Погребение Сумерек', 'сумеречному созданию',
         'о сумеречном создании', 'сумеречное создание'),
        ('невеста сумеречного создания', 'Лето Лёгкокрасова', 'невесте сумеречного создания',
         'о невесте сумеречного создания', 'невесту сумеречного создания'),
        ('муж лунного создания', 'Дорен Среброразов', 'мужу лунного создания',
         'о муже лунного создания', 'мужа лунного создания'),
        ('тролль', 'Умрил Зноекактусова', 'троллю', 'о тролле', 'тролля'),
        ('минотавр', 'Тела Щетиносвятов', 'минотавру', 'о минотавре', 'минотавра'),
        ('ужас зла', 'Руфити Смертотенова', 'ужасу зла', 'об ужасе зла', 'ужаса зла'),
        ('ночной урод', 'Шедим Смертетенов — Пещерная Судьба', 'ночному уроду',
         'о ночном уроде', 'ночного урода'),
        ('мрачное чудище', 'Аспад Слабая Урна', 'мрачному чудищу', 'о мрачном чудище', 'мрачное чудище'),
        ('вечерний ужас', 'Умершая Муть — Фантом Судьбы', 'вечернему ужасу',
         'о вечернем ужасе', 'вечернего ужаса'),
        ('ночное создание', 'Рупола Смертосудьбов — Кость Ночей', 'ночному созданию',
         'о ночном создании', 'ночное создание'),
        ('ночное чудище', 'Рушан Пылепепелова', 'ночному чудищу', 'о ночном чудище', 'ночное чудище'),
        ('теневое чудище', 'Спос Пеплосмертова — Предначертанный', 'теневому чудищу',
         'о теневом чудище', 'теневое чудище'),
        ('рух', 'Сленши Щетинооров — Сильное Дерево', 'руху', 'о рухе', 'руха'),
    )
    for role, name, toward, about, whom in cases:
        for article in ('', 'the '):
            suffix = ' по имени ' + name
            target = article + role + ' ' + name
            questions(tr, target, toward + suffix, about + suffix, whom + suffix)
            raw = enc('Попросить проводить до ' + target)
            label, keys = tr[b'choice_option'](raw, 80, 42, -1)
            assert dec(label) == 'Проводите меня к ' + toward + suffix and len(label) <= 80, dec(label)
            assert tr[b'choice_option'](label, 80, 42, -1) == (label, keys), dec(label)
    questions(tr, 'the cyclops Urist', 'циклопу по имени Urist',
              'о циклопе по имени Urist', 'циклопа по имени Urist')


def protected_names(tr):
    statement(tr, 'What can you tell me about the hunter?', 'Что вы можете рассказать об охотнике?')
    statement(tr, 'You say: Can you tell me where I can find Hunter?', 'Вы: Не подскажете, где сейчас Hunter?')
    statement(tr, 'What can you tell me about Sun and Moon?', 'Что вам говорит имя «Sun and Moon»?')
    statement(tr, 'Can you tell me the way to Sun and Moon?', 'Подскажете, как добраться до места «Sun and Moon»?')
    statement(tr, 'What can you tell me about the cyclops Sun and Moon?',
              'Что вы можете рассказать о циклопе по имени Sun and Moon?')
    for raw in ('Урист: «Can you tell me where I can find the cyclops Hunter?»',
                'What can you tell me about «the cyclops Hunter»?',
                'What can you tell me about the unknown creature Urist?',
                'What can you tell me about the cyclops Hunter and friends?',
                'Что вы можете рассказать о циклоп «Луна»?'):
        statement(tr, raw, raw)


def service(tr):
    # 13761 (report) and 13851 (ask for a new assignment) use the
    # same role, but the actions must stay distinct in the choice menu.
    cases = (
        ('a performer', 'исполнитель', 'Отчитаться о службе в должности артиста'),
        ('a hunter', 'охотник', 'Отчитаться о службе в должности охотника'),
        ('a scribe', 'писец', 'Отчитаться о службе в должности писца'),
        ('a monster slayer', 'охотник на монстров', 'Отчитаться о службе в должности охотника на чудовищ'),
        ('a militia', 'ополчение', 'Отчитаться о службе в ополчении'),
        ('a sacred lark', 'священный жаворонок', 'Отчитаться о службе как носитель титула «Священный жаворонок»'),
    )
    english = 'Give report pertaining to service as '
    native = 'Отчитаться о службе в должности '
    for en, ru, expected in cases:
        for prefix in (english, native):
            for role in (en, ru):
                raw = prefix + role
                label, keys = tr[b'choice_option'](enc(raw), 210, 42, -1)
                assert dec(label) == expected and keys, (raw, dec(label), expected)
                assert tr[b'choice_option'](label, 210, 42, -1) == (label, keys), expected
    for raw in (english + 'Hunter', native + 'Sun and Moon', native + '«писец»', english + 'a new office'):
        assert dec(tr[b'choice_option'](enc(raw), 210, 42, -1)[0]) == raw, raw
    request = 'Request duty or advice pertaining to service as a performer'
    assert dec(tr[b'choice_option'](enc(request), 210, 42, -1)[0]) == (
        'Запросить задание или совет по службе в должности артиста')


def neighbours(grammar, tr):
    examples = [
        ('Greasy-волосы прядильщик (к hooked-нос чеканщик)',
         'Прядильщик с сальными волосами (кому — чеканщику с крючковатым носом)'),
        ('The greasy-haired spinner says (to the hooked-nosed metalcrafter)',
         'Прядильщик с сальными волосами (кому — чеканщику с крючковатым носом)'),
        ('Slim law-giver', 'Стройный законодатель'),
        ('Long-nose child', 'Ребёнок с длинным носом'),
        ('Frail гравёр (к slim прядильщица)', 'Хилый гравёр (кому — стройной прядильщице)'),
        ('Frail королева (к long-нос ребёнок)', 'Хилая королева (кому — ребёнку с длинным носом)'),
        ('Dry-haired herbalist', 'Травник с сухими волосами'),
        ('Wavy-волосы head doctor (к hooked-нос фермер)',
         'Главный врач с волнистыми волосами (кому — фермеру с крючковатым носом)'),
        ('Hooked-нос holy beginning', 'Носитель титула «Священное начало» с крючковатым носом'),
        ('Fuse-lobed-ears glazer (to frail engraver)',
         'Глазуровщик с приросшими мочками ушей (кому — хилому гравёру)'),
    ]
    for raw, expected in examples:
        statement(tr, raw + ': Приветствую.', expected + ': Приветствую.')
    describe = grammar[b'conversation_descriptor']
    assert dec(describe(enc('A greasy-волосы прядильщик'))) == 'прядильщик с сальными волосами'
    assert dec(describe(enc('the wavy-hair head doctor'), 3)) == 'главному врачу с волнистыми волосами'
    for raw in ('Slim Hunter', 'Frail Sun and Moon', '«Frail гравёр»', 'Frail гравёр Омба',
                'Long-нос ребёнок Урист', 'Greasy-волосы Новый', 'Hooked-нос Бронзоглазов'):
        assert not describe(enc(raw)), raw
        statement(tr, raw + ': Приветствую.', raw + ': Приветствую.')
        statement(tr, 'Урист (к ' + raw + '): Приветствую.', 'Урист > ' + raw + ': Приветствую.', True)
    statement(tr, 'Frail гравёр (к slim гравёр): Стоит подождать ещё несколько минут.',
              'Хилый гравёр > Стройному гравёру: Стоит подождать ещё несколько минут.', True)
    statement(tr, 'Frail гравёр (к fuse-lobed-уши глазуровщик): Yes, I want more.  Is that so bad?',
              'Хилый гравёр > Глазуровщику: Да, мне хочется большего. Что в этом плохого?', True)


def compliments(tr):
    # L10632 + L10634/10635 + L10693. The native renderer inserts the
    # garment as a separate equipment label and sometimes agrees its adjective.
    for garment in ('овца шерстяной рубаха', 'овца шерстяная рубаха', 'sheep wool shirt', 'овца wool рубаха'):
        for suffix in (' really вызывает наряд.', ' really makes the outfit.', ' и правда вызывает наряд.'):
            statement(tr, 'Урист: The ' + garment + suffix,
                      'Урист: Рубаха из шерсти овцы отлично дополняет наряд.')
    statement(tr, 'Урист: The sheep wool socks really make the outfit.',
              'Урист: Носки из шерсти овцы отлично дополняют наряд.')
    statement(tr, 'Урист: The silk dress really makes the outfit.',
              'Урист: Шёлковое платье отлично дополняет наряд.')
    for words in ('The Hunter really makes the outfit.', 'The Sun and Moon really makes the outfit.',
                  '«The sheep wool shirt really makes the outfit.»', 'The sheep wool shirt really makes me happy.',
                  'The овца шерстяной рубаха вызывает наряд.', 'Какая низкая лесть!  Разговор окончен.'):
        statement(tr, 'Урист: ' + words, 'Урист: ' + words)


def punchline(tr, archive):
    # L10689 and L10691 are separate fragments. The Russian verb is
    # impersonal, so the one who felt sick must be in the accusative.
    final = 'при виде солнца вывернуло наизнанку!'
    for who, obj in (('дварф', 'дварфа'), ('dwarf', 'дварфа'), ('elf', 'эльфа'), ('гоблин', 'гоблина')):
        for prefix in ('...И тут ', '...и тут ', '... and the '):
            for ending in (' при виде солнца тут же выворачивает наизнанку!', ' saw the sun and vomited on the spot!'):
                statement(tr, 'Урист: ' + prefix + who + ending, 'Урист: ...И тут ' + obj + ' ' + final)
    for line in ('...И тут эльф спрашивает: «Ты это съешь?»', '... and the Hunter saw the sun and vomited on the spot!',
                 '...И тут дварф Урист при виде солнца тут же выворачивает наизнанку!',
                 '«...И тут дварф при виде солнца тут же выворачивает наизнанку!»'):
        statement(tr, 'Урист: ' + line, 'Урист: ' + line)
    if archive:
        for name, ident in [('Bolt01114R', '29'), ('combatUIBoltTravelS3', '18')]:
            rows = read(W / 'screens' / name / 'reportDataFinish.txt').split('\n')
            raw, = {f[4] for r in rows if r for f in [r.split('\t')] if f[3] == ident}
            assert raw.endswith('...И тут дварф при виде солнца тут же выворачивает наизнанку!')
            statement(tr, raw, 'Генерал Зулбан Кибурмим (кому — мыловар Урист Ателибеш): ...И тут дварфа ' + final)


def residences(tr):
    for who in ('Эруш Стрелоотпущеннов', 'Тикут Чернилекружева', 'Hunter'):
        statement(tr, 'The seat of ' + who + ' is also located here.', who + ' тоже имеет здесь резиденцию.')
        statement(tr, 'Резиденция ' + who + ' пребывает здесь во всём своём величии.',
                  who + ' занимает здесь великолепную резиденцию.')
        statement(tr, 'The seat of ' + who + ' is here, and the law is absolute.',
                  who + ' имеет здесь резиденцию, и закон непреложен.')
    statement(tr, 'The seat of the Синие Мечи is also located here.',
              'Здесь также находится резиденция сообщества «Синие Мечи».')
    statement(tr, 'The seat of the queen is also located here.', 'Здесь также находится резиденция королевы.')


def recorded_neighbours(lua, tr):
    preview = lua.eval(b"""function(draw, kind, id, raw, count, width)
        local event = {id=id, text=raw}
        local v = setmetatable({}, {__len=function() return count end})
        for i=0,count-1 do
            v[i]={parent=event, str=raw:sub(i*width+1,(i+1)*width)}
        end
        draw(v,kind)
        draw(v,kind)
        local lines={}
        for i=0,count-1 do
            assert(v[i].parent==event and event.text==raw and event.id==id)
            assert(#v[i].str<=width)
            lines[#lines+1]=v[i].str
        end
        return table.concat(lines,' ')
    end""")
    for run, count in (('1F', 4), ('1Q', 11), ('2F', 10), ('2Q', 9)):
        folder = W / 'screens' / ('liveOutside' + run)
        data, groups = {}, {}
        for line in read(folder / 'actual.txt').splitlines():
            _, ident, _, tag, _, text = line.split('\t', 5)
            if tag == 'REGULAR_CONVERSATION':
                data[ident] = text
        assert len(data) == count, (folder, data.keys())
        for line in read(folder / 'notices.txt').splitlines():
            frame, pane, _, ident, text, _ = line.split('\t', 5)
            # Two more voices after collectreports in the Full HD run.
            if run == '1F' and ident in ('7', '8'):
                data.setdefault(ident, text)
            if ident not in data:
                continue
            assert data[ident] == text
            key = frame, pane, ident
            groups[key] = groups.get(key, 0) + 1
        assert len(data) == (6 if run == '1F' else count)
        assert {k[2] for k in groups if k[1] == '2'} == data.keys()
        for (frame, pane, ident), rows in groups.items():
            width, kind = (96, b'upper') if pane == '1' else (80, b'journal')
            raw = data[ident]
            expected = raw.partition(': ')[2]
            if expected.startswith('Yes,'):
                expected = 'Да, мне хочется большего. Что в этом плохого?'
            elif run == '2Q' and ident == '10':
                assert expected == 'The овца шерстяной рубаха really вызывает наряд.'
                expected = 'Рубаха из шерсти овцы отлично дополняет наряд.'
            rendered = dec(preview(tr[b'previews'], kind, int(ident), enc(raw), rows, width))
            assert not any('A' <= c <= 'Z' or 'a' <= c <= 'z' for c in rendered), (frame, ident, rendered)
            assert rendered.partition(': ')[2].split() == expected.split(), rendered
            assert 'по имени' not in rendered and (' (к ' not in raw or ' > ' in rendered or 'кому — ' in rendered)
            if run == '1F' and ident == '4':
                assert 'Прядильщик с сальными волосами (кому — чеканщику с крючковатым носом)' in rendered
            if run == '1Q' and ident == '12':
                assert rendered.startswith('Хилый гравёр > Глазуровщику: '), rendered
            if run == '2F' and ident in ('8', '11'):
                assert 'сыровару с кудрявыми волосами' in rendered and rendered.startswith('Диагност ')
            if run == '2F' and ident == '6':
                assert rendered.startswith('Законодатель Бесо Ксимгелом: ') and 'Бесо Разломотешева' in rendered
            if run == '2Q' and ident == '10':
                assert rendered.startswith('Фермер с приросшими мочками ушей (кому — ') and 'глазуровщику' in rendered
        print(folder.name, len(data), 'reports,', len(groups), 'visible notices replayed')


def check(archive=False):
    lua, _, grammar, tr = lua_init()
    neighbours(grammar, tr)
    compliments(tr)
    residences(tr)
    punchline(tr, archive)
    if archive:
        recorded_neighbours(lua, tr)
    named_creatures(tr)
    protected_names(tr)
    service(tr)
    print('Adventure dialogue and service choices OK')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true')
    check(parser.parse_args().archive)

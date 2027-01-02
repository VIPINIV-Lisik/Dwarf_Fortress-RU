"""Verify that a speaker keeps the same description after standing up."""
from common import BUILD, W, enc, read
from test_adventure_text import initial
from test_hd_look import replay


ACTORS = {
    'Dry-волосы травник': 'Травник с сухими волосами',
    'Frail гравёр': 'Хилый гравёр',
    'Fuse-lobed-уши глазуровщик': 'Глазуровщик с приросшими мочками ушей',
}
WALKERS = {
    'Slim законодатель': 'Стройный законодатель',
    'Low-voiced диагност': 'Диагност с низким голосом',
}
NEIGHBOURS = {
    'Greasy-волосы прядильщик': 'Прядильщик с сальными волосами',
    'Muscular глазуровщик': 'Мускулистый глазуровщик',
}

# The three groups above are STAND_UP events captured in town.
# The first three labels occur in action or dialogue tests. The others
# combine dictionary.txt appearance tokens with creature_standard.txt
# APP_MOD_NOUN fields and jobs known to the game.
DESCRIPTIONS = [
    ('Upturned-нос чистильщик рыбы', 'Курносый чистильщик рыбы', 'курносому чистильщику рыбы'),
    ('Tangled-зубы фермер', 'Кривозубый фермер', 'кривозубому фермеру'),
    ('Long-bearded guard', 'Длиннобородый стражник', 'длиннобородому стражнику'),
    ('Broad-нос фермер', 'Фермер с широким носом', 'фермеру с широким носом'),
    ('Narrow-нос гравёр', 'Гравёр с узким носом', 'гравёру с узким носом'),
    ('Thin-губы травница', 'Травница с тонкими губами', 'травнице с тонкими губами'),
    ('Thick-губы законодатель', 'Законодатель с толстыми губами', 'законодателю с толстыми губами'),
    ('Curly-волосы травница', 'Травница с кудрявыми волосами', 'травнице с кудрявыми волосами'),
    ('Straight-волосы законодатель', 'Законодатель с прямыми волосами', 'законодателю с прямыми волосами'),
    ('Great-lobed-уши фермер', 'Фермер с большими мочками ушей', 'фермеру с большими мочками ушей'),
    ('Small-lobed-уши травник', 'Травник с маленькими мочками ушей', 'травнику с маленькими мочками ушей'),
    ('Hanging-lobed-уши гравёр', 'Гравёр с отвисшими мочками ушей', 'гравёру с отвисшими мочками ушей'),
    ('Lanky гравёр', 'Долговязый гравёр', 'долговязому гравёру'),
    ('Chubby ребёнок', 'Пухлый ребёнок', 'пухлому ребёнку'),
    ('Stout травник', 'Коренастый травник', 'коренастому травнику'),
    ('Skinny прядильщица', 'Худая прядильщица', 'худой прядильщице'),
    ('Muscular чеканщик', 'Мускулистый чеканщик', 'мускулистому чеканщику'),
    ('Squat фермер', 'Приземистый фермер', 'приземистому фермеру'),
    ('Close-set-глаза фермер', 'Фермер с близко посаженными глазами', 'фермеру с близко посаженными глазами'),
    ('Wide-set-глаза фермер', 'Фермер с широко посаженными глазами', 'фермеру с широко посаженными глазами'),
]


def descriptions(grammar, render):
    line = 'Hooked-нос фермер (к frail гравёр): в порядке.'
    for short, label in [(False, 'Фермер с крючковатым носом (кому — хилому гравёру)'),
                         (True, 'Фермер с крючковатым носом > Хилому гравёру')]:
        assert render('announcement', line, short) == label + ': В порядке.'
    assert render('announcement', 'Заметка: в порядке.', False) == 'Заметка: в порядке.'
    rows = []
    for raw, subject, target in DESCRIPTIONS:
        native = raw.lower()
        line = ('An ' if native.startswith('upturned-') else 'A ') + native
        rows.append((line, subject))
        assert grammar[b'conversation_descriptor'](enc(line), 1) == enc(subject.lower()), raw
        assert grammar[b'conversation_descriptor'](enc(raw), 3) == enc(target), raw
        for short in (False, True):
            for source, expected in [
                (raw + ': Приветствую.', subject + ': Приветствую.'),
                ('Урист (к ' + native + '): Приветствую.',
                 ('Урист > ' + target.capitalize() if short else 'Урист (кому — ' + target + ')') + ': Приветствую.'),
            ]:
                value = render('announcement', source, short)
                assert value == expected, (source, short, value, expected)
                assert len(enc(value)) <= 80 and render('announcement', value, short) == value
        for suffix in (' встаёт.', ' stands up.'):
            for handler, args in [('translate_report', ()), ('announcement', (False,)), ('announcement', (True,))]:
                value = render(handler, raw + suffix, *args)
                assert value == subject + ' встаёт.', (raw, suffix, handler, args, value)
                assert (render(handler, value, *args) or value) == value
    for raw, subject, target in [
            ('Upturned-nose king', 'Курносый король', 'курносому королю'),
            ('Upturned-nosed queen', 'Курносая королева', 'курносой королеве'),
            ('Tangled-tooth merchant', 'Кривозубый купец', 'кривозубому купцу'),
            ('Long-борода стражник', 'Длиннобородый стражник', 'длиннобородому стражнику'),
            ('Skinny фермер', 'Худой фермер', 'худому фермеру'),
            ('Lanky прядильщица', 'Долговязая прядильщица', 'долговязой прядильщице'),
            ('Curly-волосы сыровар', 'Сыровар с кудрявыми волосами', 'сыровару с кудрявыми волосами'),
            ('Low-voiced diagnostician', 'Диагност с низким голосом', 'диагносту с низким голосом')]:
        for case, expected in [(1, subject.lower()), (3, target)]:
            assert grammar[b'conversation_descriptor'](enc(raw), case) == enc(expected), (raw, case)
        rows.append(('The ' + raw.lower(), subject))
    for raw in ('Upturned-Nose King', 'Skinny Hunter', 'Chubby Урист', 'Tangled-зубы фермер Омба',
                'Low-voiced диагност Омба', 'Low-Voiced Diagnostician',
                'Long-Bearded Guard', '«Curly-волосы травница»', 'Broad-нос Синий Камень', 'Muscular Bronze'):
        assert not grammar[b'conversation_descriptor'](enc(raw)), raw
        source = raw + ': Приветствую.'
        assert render('announcement', source, False) == source, raw
        assert not grammar[b'combat'](enc(raw + ' встаёт.')), raw
        rows.append(('A ' + raw, 'A ' + raw))
    for names, words, short in [
            ('Hanging-lobed-уши гравёр (к curly-волосы травница)', 'Стоит подождать ещё несколько минут.',
             'Гравёр с отвисшими мочками ушей > Травнице'),
            ('Wide-set-глаза фермер (к close-set-глаза гравёр)', 'Стоит подождать ещё несколько минут.',
             'Фермер > Гравёру'),
            ('Thin-губы травница (к curly-волосы травница)', 'Приветствую.',
             'Травница с тонкими губами > Травнице с кудрявыми волосами')]:
        value = render('announcement', names + ': ' + words, True, 80)
        assert value == short + ': ' + words and len(enc(value)) <= 80, value
    replay(rows)
    print(len(DESCRIPTIONS), 'derived speakers and addressees, standing up, Look and OptionList at both widths')


def recorded(tag, actors, count):
    folder = W / 'screens' / tag
    by_id, speakers = {}, set()
    for line in read(folder / 'actual.txt').split('\n'):
        if not line:
            continue
        _, ident, _, kind, _, text = line.split('\t', 5)
        if kind == 'STAND_UP':
            by_id[ident] = text
        if kind == 'REGULAR_CONVERSATION':
            speakers.add(text.partition(':')[0].partition(' (к ')[0])
    assert set(by_id.values()) == {actor + ' встаёт.' for actor in actors}
    assert len(by_id) == count and actors.keys() - {'Slim законодатель'} <= speakers
    journal = {row.strip() for row in read(folder / 'journal.txt').split('\n')}
    seen = set()
    for line in read(folder / 'notices.txt').split('\n'):
        if not line:
            continue
        page, _, _, ident, source, shown = line.split('\t', 5)
        if ident in by_id:
            assert source == by_id[ident] and (shown or source) in journal, (ident, source)
            seen.add((ident, page == 'journal'))
    assert seen == {(ident, page) for ident in by_id for page in (False, True)}
    return list(by_id.items())


def enraged():
    folder = W / 'screens/liveOutside2Q'
    events = {columns[1]: (columns[3], columns[-1]) for row in read(folder / 'actual.txt').splitlines()
              if (columns := row.split('\t', 5)) and len(columns) == 6}
    actor = 'Muscular глазуровщик'
    assert events['11'] == ('STAND_UP', actor + ' встаёт.')
    kind, text = events['12']
    assert kind == 'COMBAT_EVENT_ENRAGED' and text == 'The ' + actor.lower() + ' has впадаете в ярость!'
    seen = set()
    journal = read(folder / 'journal.txt')
    for row in read(folder / 'notices.txt').splitlines():
        frame, _, _, ident, source, shown = row.split('\t', 5)
        if ident == '12':
            assert source == text and shown in journal and shown == actor + ' впадает в ярость!'
            seen.add(frame)
    assert 'journal' in seen and len(seen) > 1
    return '12', text


def templates(render):
    # X can also name a missing item, a pet or an unnamed group. Classify
    # by the Russian context independently of the English report matcher.
    person = [('muscular глазуровщик', 'Мускулистый глазуровщик'),
              ('curly-волосы травница', 'Травница с кудрявыми волосами')]
    names = ['Low-Voiced Diagnostician', 'Эман Мишенекусов']
    subjects = embedded = protected = recast = 0
    for row in read(BUILD / 'df-ru/adaptation/reports.tsv').splitlines():
        if '{X}' not in row:
            continue
        src, dst = row.split('\t', 1)
        line = src.replace('{A}', 'кирка').replace('{B}', 'каменщик')
        baseline = render('translate_report', line.replace('{X}', 'Урист'))
        assert baseline and 'Урист' in baseline, line
        for name in names:
            text = render('translate_report', line.replace('{X}', name))
            assert text == baseline.replace('Урист', name), (name, line, text)
        # Combat keeps a name with no known declension in the nominative,
        # even where the generic report template takes an oblique case.
        named = src.endswith(('spotted sneaking around!', 'partially paralyzed!', 'completely paralyzed!',
                              'overcome the paralysis.', 'is no longer stunned.'))
        leading = dst.startswith('{X} ')
        keep = '«{X}»' in dst or dst.startswith(('Вой разносится', 'Теперь у ', 'Участнику по имени ',
                                              'Потревожены обитатели ', 'Поблизости бродит '))
        if named:
            assert baseline.startswith('Урист '), line
            recast += 1
        if leading:
            assert baseline.startswith('Урист '), line
            subjects += 1
        elif keep:
            protected += 1
        else:
            embedded += 1
        for raw, expected in person:
            text = render('translate_report', line.replace('{X}', raw))
            label = expected if leading or named else raw if keep else expected.lower()
            assert text == baseline.replace('Урист', label), (line, text)
            assert (render('translate_report', text) or text) == text
    assert subjects >= 318 and embedded >= 42 and protected >= 25 and recast == 13
    print(subjects, 'subjects,', embedded, 'embedded labels,', protected, 'other X slots x 2 labels and 2 names')


def check():
    lua, grammar, handlers, render = initial()
    actual = recorded('liveOutside1Q', ACTORS, 3) + recorded('liveOutside2F', WALKERS, 3)
    actual += recorded('liveOutside2Q', NEIGHBOURS, 2)
    extra = {'Long-нос ребёнок': 'Ребёнок с длинным носом'}
    cases = []
    for original, label in (ACTORS | WALKERS | NEIGHBOURS | extra).items():
        for suffix in (' встаёт.', ' stands up.'):
            cases.append((original + suffix, label + ' встаёт.'))
    actual.append(enraged())
    cases.extend([
        (actual[-1][1], 'Мускулистый глазуровщик впадает в ярость!'),
        ('The muscular glazer has become enraged!', 'Мускулистый глазуровщик впадает в ярость!'),
        ('The muscular глазуровщик is enraged.', 'Мускулистый глазуровщик в ярости.'),
        ('The muscular глазуровщик is no longer enraged.', 'Мускулистый глазуровщик больше не в ярости.'),
        ('The muscular глазуровщик has calmed down.', 'Мускулистый глазуровщик успокаивается.'),
        ('The muscular глазуровщик has been stunned!', 'Мускулистый глазуровщик оглушён!'),
        ('The Muscular Glazer has become enraged!', 'Muscular Glazer впадает в ярость!'),
        ('The muscular глазуровщик Урист has become enraged!', 'Muscular глазуровщик Урист впадает в ярость!'),
        ('The muscular глазуровщик 2 has become enraged!', 'Muscular глазуровщик 2 впадает в ярость!'),
        ('The muscular глазуровщик was seen being stolen!', 'Свидетели видели, как украли предмет «muscular глазуровщик»!'),
        ('The muscular глазуровщик has been hidden away here.', 'Здесь спрятан предмет «muscular глазуровщик».'),
        ('The Muscular Glazer has been hidden away here.', 'Здесь спрятан предмет «Muscular Glazer».'),
        ('You have впадаете в ярость!', 'Вы впадаете в ярость!'),
        ('Вы have впадаете в ярость!', 'Вы впадаете в ярость!'),
        ('You have become enraged!', 'Вы впадаете в ярость!'),
        ('You are enraged.', 'Вы в ярости.'),
        ('You are no longer enraged.', 'Ярость отступает.'),
        ('You have calmed down.', 'Вы успокаиваетесь.'),
        ('You lose hold of the iron short sword!', 'Вы выпускаете из рук железный короткий меч!'),
        ('You are caught in a cloud of flames!', 'Вы оказываетесь в облаке пламени!'),
        ('You are caught in a burst of steam!', 'Вы попадаете под струю пара!'),
    ])
    for source, expected in cases:
        for handler, args in [('translate_report', ()), ('announcement', (False,)), ('announcement', (True,))]:
            value = render(handler, source, *args)
            assert value == expected, (source, handler, value, expected)
            assert (render(handler, value, *args) or value) == expected
    for actor in ('Dry-волосы Урист', 'Frail Urist', 'Frail гравёр Омба',
                  'Dry-волосы травник (к ребёнку)', 'Слова «Frail гравёр»', 'The dry oak'):
        assert not grammar[b'combat'](enc(actor + ' встаёт.')), actor
    for source, expected in [('You stand up.', 'Вы встаёте.'), ('The goblin stands up.', 'Гоблин встаёт.')]:
        assert render('translate_report', source) == expected, source
    print(len(actual)-1, 'recorded STAND_UP and one COMBAT_EVENT_ENRAGED,', len(cases), 'cases x 3 routes, repeat stable')
    preview = lua.eval(br"""function(draw, kind, id, text)
        local event={id=id,text=text}
        local v=setmetatable({[0]={parent=event,str=text}},{__len=function() return 1 end})
        draw(v,kind)
        local first=v[0].str
        draw(v,kind)
        assert(v[0].parent==event and event.id==id and event.text==text and first==v[0].str)
        return first
    end""")
    for ident, text in actual:
        expected = enc(dict(cases)[text])
        for kind, width in ((b'upper', 96), (b'journal', 80)):
            assert len(expected) <= width
            assert preview(handlers[b'previews'], kind, int(ident), enc(text)) == expected

    roles = [
        ('травница', 'хилая травница', 'хилой травнице'),
        ('прядильщица', 'хилая прядильщица', 'хилой прядильщице'),
        ('queen', 'хилая королева', 'хилой королеве'),
        ('мальчик', 'хилый мальчик', 'хилому мальчику'),
        ('девочка', 'хилая девочка', 'хилой девочке'),
        ('ребёнок', 'хилый ребёнок', 'хилому ребёнку'),
        ('head doctor', 'хилый главный врач', 'хилому главному врачу'),
        ('metal crafter', 'хилый чеканщик', 'хилому чеканщику'),
        ('holy beginning', 'хилый носитель титула «Священное начало»',
         'хилому носителю титула «Священное начало»'),
    ]
    for role, subject, target in roles:
        raw = enc('Frail ' + role)
        for case, expected in [(1, subject), (3, target)]:
            assert grammar[b'conversation_descriptor'](raw, case) == enc(expected), (role, case)
        assert not grammar[b'conversation_descriptor'](raw, 2)
    print(len(roles), 'speaker roles in two cases, original IDs and both notice panels stable')
    descriptions(grammar, render)
    templates(render)


if __name__ == '__main__':
    check()

"""Replay the high-priority DF-RU 1.2.1 audit cases against the rebuilt tables."""
from common import BUILD, W, dec, enc, read, rows
from test_114_fortress import legend_replay
from test_114_world import preview_factory
from test_adventure_text import initial


def extra(name):
    return dict(line.split('\t', 1) for line in
                read(BUILD / f'df-ru/adaptation/{name}.tsv').splitlines() if line)


def interface(ui, exe):
    tips = {key: value for _, _, key, value in rows('wrap', BUILD)}
    furnace = ('Furnaces are used for smelting, glassmaking, pottery, ashmaking, or to make fuel '
               'from wood or raw coal.  Furnaces require fuel to function, or they can be set above magma.')
    tantrum = 'You are throwing a tantrum.'
    assert ui[furnace] == exe[furnace] == tips[furnace]
    assert 'из древесины или необработанного угля' in ui[furnace] and 'над магмой' in ui[furnace]
    assert ui[tantrum] == exe[tantrum] == tips[tantrum] == extra('reports')[tantrum] == 'У вас истерика.'

    mission = ('Stolen [C:6:0:1]Artifacts[C:7:0:0] and kidnapped citizens can be recovered '
               'by preparing missions from this screen.')
    assert exe[mission + ' '] == ui[mission] + ' '
    assert 'вернуть украденные [C:6:0:1]артефакты[C:7:0:0] и похищенных жителей' in ui[mission]

    def wildcard(s):
        return s.replace('[C:6:0:1]', '[C:*]').replace('[C:7:0:0]', '[C:*]')

    variants = [r[2] for r in rows('phrases', BUILD) if r[:2] == ['T', wildcard(mission)]]
    assert variants and all(v == wildcard(ui[mission]) for v in variants), variants


def performances(ui, exe):
    # The music description uses a modal verb. Poetry uses a plural subject.
    music = exe['The entire performance '] + exe['should ']
    poetry = exe['Certain lines'] + ' '
    assert poetry.lower() == exe['certain lines ']
    names = extra('names-en')
    for lead, key, sentence in (
        (music, 'be forceful', 'Исполнение в целом должно звучать с напором.'),
        (music, 'be broad', 'Исполнение в целом должно звучать широко.'),
        (music, 'bring a sense of motion', 'Исполнение в целом должно создавать ощущение движения.'),
        (poetry, 'often contrast underlying meaning', 'Некоторые строки часто противопоставлены друг другу по смыслу.'),
        (poetry, 'often share an underlying meaning', 'Некоторые строки часто имеют общий подтекст.'),
        (poetry, 'sometimes have reversed word orders', 'Некоторые строки иногда имеют обратный порядок слов.'),
        (poetry, 'use the same placement of allusions', 'Некоторые строки содержат аллюзии в одних и тех же местах.'),
    ):
        assert ui[key] == exe[key], key
        if len(key.split()) <= 5:  # j_gloss excludes longer expressions
            assert names[key] == ui[key], key
        assert lead + exe[key] + '.' == sentence, key
    reply = "There's some value in leisure, but one also has to engage with other aspects of life."
    assert ui[reply] == exe[reply] == extra('say')[reply] and '  ' not in ui[reply]


def characters(ui, exe, render):
    for kind, key, required in (
        ('facet', 'sometimes acts with little determination and confidence', ('робко', 'нерешительно')),
        ('facet', 'drops any activity at the slightest hint of difficulty or even the suggestion of effort being required',
         ('трудности', 'усилия')),
        ('value', 'is disgusted by tranquility and would that the world would constantly churn with noise and activity',
         ('ненавидит покой', 'шумно', 'кипела жизнь')),
        ('value', 'finds the whole idea of introspection completely offensive and contrary to the ideals of a life well-lived',
         ('оскорбительным', 'достойной жизнью')),
    ):
        assert ui[key] == exe[key] and all(word in ui[key] for word in required), key
        for sex, subject, pronoun in ((1, 'He ', 'Он '), (0, 'She ', 'Она ')):
            if kind == 'value':
                result = render('personal_values_text', subject + 'personally ' + key + '.', sex)
                assert result == 'Лично ' + pronoun.lower() + ui[key] + '.', result
            else:
                result = render('personality_text', subject + key + '.', sex)
                assert result == pronoun + ui[key] + '.', result


def books(lua, handlers):
    replay = legend_replay(lua, handlers)  # checks the actual word and link vectors
    essay = next(p for p in replay('menuGold1', 'lex4p1547') if 'Жанр — очерк.' in p)
    assert 'в середине зимы 150 года' in essay and essay.count('Сорус Катслеткил') == 2, essay
    assert 'из страха перед смертью начинает одержимо искать способ продлить себе жизнь' in essay, essay
    assert any('нюансы приличий.' in p for p in replay('menuGold1', 'lex4p1185'))


def projectiles(lua, handlers):
    preview = preview_factory(lua)
    for tag, number, item in (('combatUIRange06', 14, 'боевого молота'), ('combatUIRange05', 11, 'копья')):
        fields = read(W / 'screens' / tag / 'reportLast.txt').splitlines()[number - 1].split('\t')
        source = enc(fields[4])
        assert b'jumps away from The spinning ' in source
        expected = f'Генерал (Зулбан Кибурмим) отпрыгивает от вращающегося железного {item}!'
        for kind in (b'upper', b'journal'):
            data = preview(source, int(fields[3]))
            data[0][b'str'] = enc(fields[5])
            handlers[b'previews'](data, kind)
            assert dec(data[0][b'str']) == expected and len(data[0][b'str']) <= 80
            assert data[0][b'parent'][b'text'] == source


def habitats(lua, grammar, handlers, event, exe):
    places = 'Гранитный Холм and Охряный Гребень.'
    expected = 'Места обитания — Гранитный Холм и Охряный Гребень.'
    for key in ('This creature can be found in ', 'This creature lives in '):
        for prefix in (key, exe[key]):
            assert event('log_event', prefix + places) == expected, prefix
            assert event('log_event', prefix + 'Берег.') == 'Место обитания — Берег.'
    assert event('log_event', 'Место обитания — ' + places) == expected
    assert event('log_event', 'Места обитания — Мыс, Холм, and Берег.') == 'Места обитания — Мыс, Холм и Берег.'
    for keep in (expected, 'Место обитания — Берег.', 'Рассказ про Гору and Холм.',
                 'Место обитания — «Rock and Stone».', 'Место обитания — Холм. Рассказ про Гору and Холм.'):
        assert event('log_event', keep) == keep

    # A053 is already wrapped in the save. Pass all paragraphs to the real log handler.
    show = lua.eval(br"""function(log,wrap,body)
        local box={text={}}
        for line in (body..'|'):gmatch('(.-)|') do box.text[#box.text+1]={value=line} end
        local entries=setmetatable({[0]={main_text_box=box}},{__len=function() return 1 end})
        local screen=setmetatable({bestiary_entry=entries},{__index=function(_,k)
            if k:find('^scroll_') then return 0 end
            return {}
        end})
        log(screen,function(b,text,width)
            assert(b==box and width==51)
            body=table.concat(wrap(text,width),'|')
        end)
        return body
    end""")
    saved = read(W / 'screens/playAlmanacN2/whole.txt').splitlines()
    body = next(r.split('\t')[4] for r in saved if r.startswith('bestiary_entry\t44\t'))

    def display(raw):
        return dec(show(handlers[b'log'], grammar[b'wrap'], enc(raw)))

    result = display(body)
    sighting = exe['You have encountered these creatures in the past but not recently.']
    assert sighting == 'Вы уже встречали таких существ, но давно.'
    assert result.endswith('||' + sighting + '||' + expected), result
    assert display(result) == result and max(map(len, result.split('|'))) <= 51


if __name__ == '__main__':
    ui, exe = (dict(rows(name, BUILD)) for name in ('dictionary', 'exe_dict'))
    interface(ui, exe)
    performances(ui, exe)
    lua, grammar, handlers, event = initial()
    characters(ui, exe, event)
    books(lua, handlers)
    habitats(lua, grammar, handlers, event, exe)
    projectiles(lua, handlers)
    print('I099 I111 I155 L147 L127 A053 B005 B014, music, poetry, character descriptions and dialogue OK')

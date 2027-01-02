"""Replay edits to translation values without touching the actual build."""
import shutil
import tempfile
from pathlib import Path

from common import BUILD, REP, dec, enc
from test_grammar import lua_init
import test_legend_events


def revise(root, name, translations):
    """Keep the original keys, order, delimiters and line endings."""
    file = root / (name + '.txt')
    seen = set()
    lines = []
    for line in file.read_bytes().splitlines(keepends=True):
        body = line.rstrip(b'\r\n')
        key, sep, old = body.rpartition(b'\t')
        text = translations.get(dec(key))
        if text is not None:
            assert sep and old != enc(text), (name, dec(key))
            seen.add(dec(key))
            line = key + sep + enc(text) + line[len(body):]
        lines.append(line)
    assert translations.keys() == seen, (name, translations.keys() - seen)
    file.write_bytes(b''.join(lines))


def legends(root):
    variants = {}
    dates = [('In {T@when} of {Y}', '{T} {Y} года'), ('In {Y}', 'В {Y} году'),
             ('In a time before time', 'В незапамятные времена')]
    for i, (source, target) in enumerate(dates):
        values = {
            '{A} was made a family heirloom by {B}.': [
                '{B} объявляет {A:acc} реликвией семьи',
                '{B} называет {A:acc} родовой ценностью.',
                '{B} признаёт {A:acc} достоянием семьи.'][i],
            '{A} was claimed by {B}.': '{B} притязает на {A:acc}.',
            '{A} was claimed by {B} from afar.': '{B} заочно претендует на {A:acc}.',
            '{A} was offered to {B} of {C} by {D}.': '{D} прочит {A:acc} в подарок {B:dat} из числа {C:gen}.',
            '{A} was made a symbol of the {R@office} by {B}.': '{B} провозглашает {A:acc} знаком поста «{R}»!',
            '{A} was made a symbol of a {R}, {C} by {B}.': '{B} признаёт {A:acc} знаком «{R}» в {C:pre}.',
            '{A} was stored in {B} in {C} by {D}.': '{D} сдаёт {A:acc} в хранилище «{B}» при {C:pre}.',
            '{A} was stored in {B} in {S}.': '{A} покоится в здании «{B}» при {S:pre}.',
        }
        for key, value in values.items():
            variants['T\t' + source + ', ' + key] = target + ' ' + value
    revise(root, 'phrases', variants)
    # Also run the old 1.2.1 text, passive English and all negative cases
    # against the changed tables, including all three replaced family lines.
    test_legend_events.unit(root, edited_events)


def edited_events(lua, render, date):
    def plain(text):
        return (-1, -1, text)
    stamp = plain('Ранним летом 22 года')
    actor = (0, 412, 'Миструм Ученосиренова')
    item = (2, 19, 'Погребённую Судьбу')
    start = date + 'Миструм Кандошал '
    title = 'артефакт «Погребённая Судьба»'
    lua.execute(b'''page.mode=3; page.index=0; set_events(claim)
        claim.entity=-1; claim.position_profile=-1; claim.claim_type=1; claim.histfig=412''')
    family = [stamp, actor, plain('объявляет'), item, plain('реликвией семьи')]
    assert render(family) == start + 'объявила ' + title + ' семейной реликвией.', render(family)
    for tail in ('родовой ценностью.', 'семейной реликвией.', 'реликвией семьи и страны'):
        assert not render(family[:-1] + [plain(tail)]).startswith(date)
    for edit, restore in [(b'claim.histfig=307', b'claim.histfig=412'),
                          (b'claim.seconds=0', b'claim.seconds=117600'),
                          (b'set_events(claim,claim)', b'set_events(claim)'),
                          (b'page.index=7', b'page.index=0'),
                          (b'slab.name.nickname="player"', b'slab.name.nickname=""')]:
        lua.execute(edit)
        assert not render(family).startswith(date), edit
        lua.execute(restore)
    lua.execute(b'claim.claim_type=2')
    personal = [stamp, actor, plain('притязает на'), item]
    assert render(personal) == start + 'заявила права на ' + title + '.', render(personal)
    far = [stamp, actor, plain('заочно претендует на'), item]
    assert not render(far).startswith(date)
    lua.execute(b'claim.circumstance.type=251')
    assert render(far) == start + 'издалека заявила права на ' + title + '.', render(far)
    lua.execute(b'claim.circumstance.type=-1; set_events(gift)')
    offer = [stamp, actor, plain('прочит'), item, plain('в подарок'),
             (0, 307, 'Тикесу Зекдуэдину'), plain('из числа'), (6, 87, 'Угольных Вёсел.')]
    assert render(offer) == start + 'предложила ' + title + ' в дар Тикесу Зекдуэдину из цивилизации «Угольные Вёсла».', render(offer)
    assert not render(offer[:6] + [plain('из'), offer[7]]).startswith(date)
    lua.execute(enc("""set_events(claim); claim.claim_type=0; claim.entity=88
        claim.position_profile=9; claim.histfig=-1
        council.positions.own=fighters(role(48,'CUSTOM_LAW_MAKER','законодатель'))"""))
    badge = [stamp, (6, 88, 'Ущелье Материков'), plain('провозглашает'), item, plain('знаком поста «законодатель»!')]
    assert render(badge).endswith('объявили ' + title + ' знаком власти законодателя.'), render(badge)
    assert not render(badge[:-1] + [plain('знаком поста «законодатель»?')]).startswith(date)
    lua.execute(enc("council.positions.own=fighters(role(48,'BARON','барон'))"))
    province = badge[:2] + [plain('признаёт'), item, plain('знаком «барон» в Хватохвостах.')]
    assert render(province).endswith('знаком власти барона в Хватохвостах.'), render(province)
    lua.execute(b'structure_id=0; set_events(stored)')
    place = [(7, 40, '«Рог Лесов»'), plain('при'), (1, 40, 'Приманке.')]
    deposit = [stamp, actor, plain('сдаёт'), item, plain('в хранилище')] + place
    assert render(deposit) == start + 'оставила на хранение ' + title + ' на рынке «Рог Лесов» в селении Киксиосплек.', render(deposit)
    assert not render(deposit[:6] + [plain('в'), place[2]]).startswith(date)
    lua.execute(b'stored.histfig=-1')
    passive = [stamp, (2, 19, 'Погребённая Судьба'), plain('покоится в здании')] + place
    assert render(passive) == date + title + ' поступил на хранение на рынок «Рог Лесов» в селении Киксиосплек.', render(passive)
    lua.execute(b'stored.histfig=412')


def workshop(root):
    revise(root, 'short_ui', {'185A59\tЗадания': 'Заказы+', '39FA15\tЗадания': 'Чужое'})
    revise(root, 'exe_dict', {'Workers': 'Персонал', 'Craftsman': 'Умелец'})
    revise(root, 'dictionary', {'Workers': 'Мастера', 'Craftsman': 'Мастер', 'Tasks': 'Работы'})
    lua, module, grammar, _ = lua_init(root)
    lua.execute(b"""
        package.preload['plugins.overlay']=function() return {} end
        function defclass() return {ATTRS=function()end} end
        local mi=setmetatable({view_sheets={open=true,scroll_position_building_job=-1},
            adventure={inventory={},option_list={},attack={}}}, {__index=function()return {}end})
        df={global={game={main_interface=mi},gps={dimx=180,dimy=56}}}
        local focus='dwarfmode/ViewSheets/BUILDING/Workshop/Craftsdwarfs'
        dfhack={printerr=error, gui={getCurViewscreen=function()return focus end,
            matchFocusString=function(key,scr)return scr:sub(1,#key)==key end},
            screen={getWindowSize=function()return 180,56 end}}
        function draw_panel(lines)
            local output={}
            dfhack.screen.readTile=function(x,y)
                assert(x>=0 and x<180 and y>=0 and y<56)
                return {ch=(lines[y] or ''):byte(x+1) or 32}
            end
            dfhack.screen.paintString=function(p,x,y,text)
                output[#output+1]={x,y,text}
            end
            TranslationLabels:onRenderFrame()
            return output
        end
    """)
    module('ru-view')
    lua.globals()[b'attach'](grammar, lua.eval(b'{compact_labels=function()end,roster_draw=function()end}'))

    def frame(*panels):
        lines = {}
        for x, y, tabs, heading in panels:
            lines[y] = enc(' ' * x + tabs)
            lines[y-2] = enc(' ' * (x+5) + heading)
        painted = lua.globals()[b'draw_panel'](lua.table_from(lines))
        return [(p[1], p[2], dec(p[3])) for p in painted.values()]

    expected = [(55, 9, 'Ремесленная мастерская')]
    original = (50, 11, 'Задачи     Работники', 'Ремесленник')
    assert frame(original) == expected
    assert frame((50, 11, 'Задачи     События', 'Ремесленник')) == []
    assert frame((50, 11, 'Задания    Работники', 'Ремесленник')) == expected
    assert frame((50, 11, 'Задачи     Персонал', 'Умелец')) == expected
    assert frame((50, 11, 'Работы     Мастера', 'Мастер')) == expected
    edited = (50, 11, 'Заказы+   Персонал', 'Умелец')
    assert frame(edited) == frame(edited) == expected
    assert frame((50, 11, 'Заказы+   Заказы+   Персонал', 'Умелец')) == []
    moved = (103, 16, 'Заказы+   Персонал', 'Умелец')
    assert frame((50, 11, 'Заказы+   Персоналу', 'Умелец'), moved) == [(108, 14, expected[0][2])]
    for bad in ['Чужое   Персонал', 'Заказы+   Персоналу', 'Заказы+   ВесьПерсонал',
                'Заказы+', 'МоиЗаказы+   Персонал', 'Заказы++  Персонал', 'Заказы+  ' + ' '*60 + 'Персонал']:
        assert frame((103, 16, bad, 'Умелец')) == [], bad
    assert frame((50, 11, 'Заказы+   Персонал', 'Умелецкий')) == []


def journal(root):
    revise(root, 'exe_dict', {
        'This creature can be found in ': 'Встречается (редко) в ',
        'This creature lives in ': 'Ареал [А+] — ',
        'You have encountered these creatures in the past but not recently.': 'Встречались давно (100%).',
        'It was last rumored to be ': 'По слухам (последним), был ',
        'It is traditionally thought to be ': 'Издавна его ищут ',
        'It was last seen ': 'Свидетели видели его ',
        'held by ': 'в руках у ',
        'You first heard this ': 'Первое известие — ',
        'You last': 'Позднее вы',
        ' heard this ': ' узнали об этом ',
        'This event occurred on the ': 'Событие пришлось на ',
        ' in the year ': ' в году ',
    })
    revise(root, 'dictionary', {' from ': ' со слов ', 'on the ': 'в день ', ' and ': ' а также '})
    lua, _, grammar, handlers = lua_init(root)

    def event(text):
        return dec(handlers[b'log_event'](enc(text)))

    when = '1st of Granite в году 30'
    places = 'Места обитания — Гранитный Холм и Охряный Гребень.'
    for raw, expected in [
        ('Ареал [А+] — Гранитный Холм and Охряный Гребень.', places),
        ('Встречается (редко) в Гранитный Холм а также Охряный Гребень.', places),
        ('Встречается (редко) в Холм.', 'Место обитания — Холм.'),
        ('Место обитания — Гранитный Холм and Охряный Гребень.', places),
        ('Это существо живет в Гранитный Холм and Охряный Гребень.', places),
        ('По слухам (последним), был в руках у Миструм Кандошал.',
         'По последним слухам, артефакт был у того, кого зовут Миструм Кандошал.'),
        ('Издавна его ищут в Медная Гора.', 'По преданию, артефакт находится в местности «Медная Гора».'),
        ('Свидетели видели его в Каменный Мост.', 'В последний раз артефакт видели в местности «Каменный Мост».'),
        ('Первое известие — в день ' + when + ' со слов Урист.',
         'Впервые вы услышали об этом 1 Гранита 30-го года. Источник — Урист.'),
        ('Позднее вы узнали об этом со слов Урист в день ' + when + '.',
         'В последний раз вы слышали об этом 1 Гранита 30-го года. Источник — Урист.'),
        ('You last узнали об этом from Урист.', 'Источник последних сведений — Урист.'),
        ('Событие пришлось на ' + when + '.', 'Это случилось 1 Гранита 30-го года.'),
    ]:
        assert event(raw) == expected, (raw, event(raw))
        assert event(expected) == expected, (expected, event(expected))
    for raw in ('Рассказ про Гору and Холм.', 'Ареал А — Река and Море.',
                'Ареал [А+] — «Гора and Холм».', 'Позднее вы путешествовали.',
                'Дневник «Событие пришлось на вчера».', 'Слово и слово.'):
        assert event(raw) == raw, (raw, event(raw))

    # Check the display filters as well as the single-sentence translator.
    show = lua.eval(br"""function(log,kind,title,body)
        local item={p_list_name=title,p_list_box={text={}},main_text_box={text={}}}
        for line in (body..'|'):gmatch('(.-)|') do
            table.insert(item.main_text_box.text,{value=line})
        end
        local list=setmetatable({[0]=item},{__len=function()return 1 end})
        local scr=setmetatable({[kind]=list},{__index=function(_,k)
            if k:match('^scroll_') then return 0 end
            return {}
        end})
        log(scr,function(box,text,width)
            if box==item.main_text_box then body=text end
        end)
        return item.p_list_name,body
    end""")
    title, body = show(handlers[b'log'], b'adventure_log_event', enc('Позднее вы узнали об этом со слов Урист.'),
                       enc('Первое известие — со слов Урист.'))
    assert dec(title) == 'Источник последних сведений — Урист.' and dec(body) == 'Источник первых сведений — Урист.'
    _, body = show(handlers[b'log'], b'bestiary_entry', b'', enc('Описание.||Ареал [А+] — Холм.'))
    assert dec(body) == 'Описание.\n\nМесто обитания — Холм.', dec(body)
    for label in ('You have encountered these creatures in the past but not recently.',
                  'Когда-то вы встречали таких существ.', 'Встречались давно (100%).'):
        _, body = show(handlers[b'log'], b'bestiary_entry', b'', enc('Описание.||' + label))
        assert dec(body).replace('||', '\n\n') == 'Описание.\n\nВстречались давно (100%).', dec(body)


def combat(root):
    revise(root, 'dictionary', {
        ' is smashed into the body, an unrecognizable mass!': ' сминается [сильно + 100%]!',
        'The force bends the ': 'Удар (сильный) гнёт ',
        'The force twists the ': 'Удар выворачивает ',
        'The force pulls the ': 'Рывок [А+] смещает ',
        ' away from ': ' в сторону от ', ' away': ' прочь отсюда', ' out of ': ' наружу из ',
    })
    changes = {}
    for action, phrase in [('twists', 'Выкручено'), ('bends', 'Согнуто'), ('pulls', 'Потянуло')]:
        source = 'T\tThe force ' + action + ' the {Q}'
        changes[source + '!'] = phrase + ' ударом {Q:acc}!'
        changes[source + ', {W@wound*}!'] = phrase + ' при ударе {Q:acc} — {W}!'
    revise(root, 'phrases', changes)
    lua, _, grammar, handlers = lua_init(root)

    def show(fn, s, *args):
        result = handlers[fn](enc(s), *args)
        return dec(result) if result else s

    for source, expected in [
        ('Человек 1 пинает Гоблин 1 in the шея with her левая ступня and раненая часть тела сминается [сильно + 100%]!',
         'Человек 1 бьёт гоблина 1 левой ногой в шею, и повреждённая часть тела вдавливается внутрь, превращаясь в бесформенное месиво!'),
        ('Удар (сильный) гнёт левая лодыжка!', 'Сила удара сгибает левую лодыжку!'),
        ('Удар выворачивает правый локоть, раздробив кость и раздробив кость!',
         'Сила удара выкручивает правый локоть, дважды раздробив кость!'),
        ('Рывок [А+] смещает левая кисть в сторону от Гоблин 1!',
         'Сила удара оттягивает левую кисть от гоблина 1!'),
        ('Рывок [А+] смещает левая рука прочь от тела!', 'Сила удара оттягивает левую руку от тела!'),
        ('Рывок [А+] смещает левая кисть прочь отсюда!', 'Сила удара тянет левую кисть в сторону!'),
        ('Рывок [А+] смещает «-железо копьё-» прочь от Гоблин 1!',
         'Сила удара выбивает «-железное копьё-» у гоблина 1 из рук!'),
        ('Рывок [А+] смещает железная стрела наружу из раны!', 'Сила удара вырывает железную стрелу из раны!'),
        ('Рывок [А+] смещает меч из железа!', 'Сила удара тянет меч из железа!'),
        ('Выкручено ударом левая кисть!', 'Сила удара выкручивает левую кисть!'),
        ('Согнуто ударом правая лапа!', 'Сила удара сгибает правую лапу!'),
        ('Потянуло ударом железная стрела из раны!', 'Сила удара вырывает железную стрелу из раны!'),
        ('Согнуто при ударе левая лодыжка — ушибая мышцу!', 'Сила удара сгибает левую лодыжку, ушибая мышцу!'),
        ('Выкручено при ударе правый локоть — раздробив кость и раздробив кость!',
         'Сила удара выкручивает правый локоть, дважды раздробив кость!'),
        ('Потянуло при ударе your левая кисть — ушибая the мышца!',
         'Удар резко оттягивает вашу левую кисть, ушибая мышцу!'),
        ('От удара сгибается левая лодыжка!', 'Сила удара сгибает левую лодыжку!'),
        ('The force pulls the left arm away from the body!', 'Сила удара оттягивает левую руку от тела!'),
    ]:
        for fn, args in [(b'combat_text', ()), (b'translate_report', ()), (b'announcement', (False,)), (b'announcement', (True,))]:
            actual = show(fn, source, *args)
            assert actual == expected, (fn, source, actual, expected)
            assert show(fn, actual, *args) == expected, (fn, 'repeat', actual, show(fn, actual, *args))
    for raw in ('Урист сказал: «Рывок [А+] смещает левая кисть!»', '«Согнуто ударом левая кисть!»',
                'Рывок А смещает левая кисть!', 'От удара потеряно сознание.', 'Удар сильный гнёт левая лодыжка!'):
        assert show(b'translate_report', raw) == raw and show(b'combat_text', raw) == raw, raw


def check():
    with tempfile.TemporaryDirectory(dir=REP) as scratch:
        root = Path(scratch) / 'df-ru'
        shutil.copytree(BUILD / 'df-ru', root)
        legends(root)
        workshop(root)
        journal(root)
        combat(root)
    print('Edited Lua translation tables OK')


if __name__ == '__main__':
    check()

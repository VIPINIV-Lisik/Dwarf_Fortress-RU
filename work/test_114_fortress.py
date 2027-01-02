"""Use --archives for the eight history captures, --earlier for the six
partially translated history archives, --written for five early collections
with their original work records, --libraries for six
collections of written works and two earlier versions, --native for 1.1.4,
--careers for social status, --town for three early indexes, --people for
the full biographical collections, --sites for the six settlement archives
and --workshop for the common popup.
"""
from history_rows import glob_pages, page_file
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache

from common import BUILD, W, dec, enc, read
from leg_corpus import Page
from test_adventure_text import initial
from test_fort_stores import metadata
from test_legoffline import page_renderer
from test_music import corpus


def storage(lua, g, f):
    for raw, expected in (
        ('Это необыкновенный камень.', 'Это необыкновенный камень.'),
        ('This is a хорошего качества гранит дверь.', 'Это гранитная дверь хорошей работы.'),
        ('Это пачка 22 прудовая черепаха, \x0b.', 'Прудовая черепаха (самец). Здесь 22 порции.'),
        ('Это пачка 11 прудовая черепаха, \x0c.', 'Прудовая черепаха (самка). Здесь 11 порций.'),
    ):
        assert (f('item_desc', raw) or raw) == expected, raw

    p = W/'screens/fortUIRoom72'
    shown = read(p/'thirdPage.txt').split('\n')[1 + 22][66:].strip()
    assert shown == 'гранитная статуя of a бука'
    info = metadata(p, 'info01')
    raw = next(row[4] for row in (s.split('\t') for s in read(p/'galleryItems.txt').split('\n') if s)
               if row[1] == info['active_id'])
    assert raw == 'гранит статуя of a бука' and raw in info['raw_description']
    assert f('item_desc', info['raw_description']) == 'Это гранитная статуя с изображением буки.'
    # Native statue ID and display callbacks, as in test_fort_gallery.
    render = lua.eval(b"""function(g,raw,shown,cap)
        local olddf,oldhack=df,dfhack
        df={item_type={STATUE=22}}
        dfhack={items={getDescription=function() return raw end}}
        local value=shown
        g.statue_row({getType=function() return 22 end},66,22,cap,
            function(x,y,width) return (shown..string.rep(' ',width)):sub(1,width) end,
            function(x,y,old,new)
                assert(x==66 and y==22 and old==shown and #new<=cap)
                value=new
            end)
        df,dfhack=olddf,oldhack
        return value
    end""")
    for width in (40, 53):
        assert dec(render(g, enc(raw), enc(shown), width)) == 'гранитная статуя буки'
        assert dec(render(g, enc(raw), enc('Моя статуя'), width)) == 'Моя статуя'
    assert f('stock_label', 'FoodEgg', 'Белый аист egg') == 'Яйца белого аиста'
    print('P5-01..03, fish glyphs, statue 548 in stock and on item card OK')


def workshops(f):
    raw = read(W/'screens/fortUILink25/reportsLog.txt').split('CANCEL_JOB\t0\t')[1].split('\n')[0]
    assert f('translate_report', raw) == (
        'Мастер по дереву Ниш Асдугузол отменяет задание «Изготовить деревянную бочку». '
        'На связанном складе нужны брёвна.')
    for src, dst in (
        ('Урист, Carpenter has claimed a Carpentry Workshop.',
         'Плотник Урист занимает мастерскую плотника.'),
        ('The dwarves suspended the construction of a granite Gem Cutting Workshop.',
         'Дварфы приостанавливают строительство гранитной ювелирной мастерской.'),
        ('Урист has claimed an Animal Workshop.', 'Урист занимает питомник.'),
        ('The dwarves suspended the construction of a wooden Armorsmithing Workshop.',
         'Дварфы приостанавливают строительство деревянной мастерской бронника.'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
        assert not f('translate_report', dst)
    assert not f('translate_report', 'Урист has claimed a Named Workshop.')


def instruments(f):
    # The job list has a reaction token, but the same task in a report
    # is plain text. The display hook can reverse the order of the words.
    for src, dst in (
        ('Урист, Carpenter cancels Изготовить: head стеттад: Needs leather.',
         'Плотник Урист отменяет задание «Изготовить мембрану для "стеттад"». Нужна кожа.'),
        ('Forge кабат strings (5) has been completed.',
         'Выполнен заказ «Выковать струны для "кабат"» (5).'),
        ('Изготовить: console зулаш (4) has been completed.',
         'Выполнен заказ «Изготовить пульт для "зулаш"» (4).'),
        ('Урист cancels Forge зулаш pump: Needs 2 bars of iron.',
         'Урист отменяет задание «Выковать насос для "зулаш"». Нужно 2 железных слитка.'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
        assert not f('translate_report', dst)
    for src, dst in (
        ('Make wooden chest', 'Изготовить деревянный сундук'),
        ('Make four granite blocks', 'Изготовить 4 гранитных блока'),
        ('Forge iron spear', 'Выковать железное копьё'),
    ):
        assert f('work_label', src) == dst, src
    assert not f('work_label', 'Forge UNKNOWN pump')


def reaction_catalogues(lua, g, tr, f):
    # The menu knows the reaction code. Reports only receive the job name.
    # Both must identify the same instrument, including names like "лист".
    worlds = defaultdict(list)
    for world, kind, _, code, job, _, _ in corpus():
        if kind == 'r' and re.match(r'^MAKE_ENT\d+ IN', code):
            worlds[world].append((code, job))
    mount = lua.eval(b"""function(entries)
        local n=#entries
        local vector=setmetatable({},{__len=function() return n end})
        for i,v in ipairs(entries) do vector[i-1]=v end
        df={global={world={raws={reactions={reactions=vector}}}}}
    end""")
    total = irregular = pieces = 0
    prefixes = {'make': 'Изготовить: ', 'assemble': 'Собирать ', 'forge': 'Ковать '}
    for world, jobs in worlds.items():
        tr[b'catalog_clear']()
        entries = [lua.table_from({b'code': enc(code), b'name': enc(raw)}) for code, raw in jobs]
        entries.append(lua.table_from({b'code': b'OTHER', b'name': b'make unknown pump'}))
        mount(lua.table_from(entries))
        for (code, raw), entry in zip(jobs, entries):
            expected = f('order_title', raw, code)
            out = f('work_label', raw.capitalize())
            assert expected and out == expected, (world, raw, expected, out)
            assert entry[b'code'] == enc(code) and entry[b'name'] == enc(raw)
            verb, name, *rest = raw.split()
            part = ' '.join(rest)
            prefix = prefixes[verb]
            assert f('work_label', prefix+raw.split(' ', 1)[1]) == expected
            if part:
                piece = g[b'music_part'](enc(part))
                local = dec(piece[b'n'])
                for alias in (part+' '+name, local+' '+name, name+' '+local):
                    out = f('work_label', prefix+alias)
                    assert out == expected, (world, prefix+alias, expected, out)
                for count in ('', '2 ', '11 ', '21 '):
                    need = f('cancel_cause', 'Needs '+count+name+' '+part)
                    other = f('cancel_cause', 'Needs '+count+name+' '+local)
                    assert need and need == other, (raw, need, other)
                pieces += 1
            if part in ('body', 'plectrum'):
                plural, noun = {'body': ('bodies', 'корпуса'), 'plectrum': ('plectra', 'медиаторы')}[part]
                request = name+' '+plural
                needed = f('cancel_cause', 'Needs '+request)
                assert needed and needed.startswith('нужны '+noun+' для «'), (request, needed)
                for count in ('1 ', '2 ', '5 ', '11 ', '21 '):
                    due = f('cancel_cause', 'Needs '+count+name+' '+part)
                    out = f('cancel_cause', 'Needs '+count+request)
                    assert due and out == due, (world, request, due, out)
                irregular += 1
            total += 1
        assert not f('work_label', 'Make unknown pump')
        if world == 'mus20701':
            unknown = 'Изготовить: табост медиатор'
            assert f('work_label', unknown) in (None, unknown)
            assert not f('cancel_cause', 'Needs 2 табост plectra')
            assert f('cancel_cause', 'Needs 2 flalorsner hammers') == 'нужно 2 молоточка для «флалорснер»'
        if world == 'mus91':
            assert f('work_label', 'Изготовить: клавиатура зулаш') == 'Изготовить клавиатуру для «зулаш»'
            assert f('work_label', 'Ковать одроз') == 'Выковать инструмент «одроз»'
            assert not f('work_label', 'Make flalorsner hammer')
    tr[b'catalog_clear']()
    lua.execute(b'df=nil')
    assert not f('work_label', 'Make flalorsner hammer')
    assert total == 1287 and len(worlds) == 5
    assert irregular == 112 and pieces == 862
    print(total, 'instrument jobs agree with order menu across', len(worlds), 'worlds')


def components(f):
    for src, dst in (
        ('Урист, Carpenter cancels Assemble ремрит: Потребности Ремрит bellows in linked stockpile.',
         'Плотник Урист отменяет задание «Собрать инструмент "ремрит"». '
         'На связанном складе нужны мехи для «ремрит».'),
        ('Урист cancels Assemble зулаш: Needs Зулаш pump.',
         'Урист отменяет задание «Собрать инструмент "зулаш"». Нужен насос для «зулаш».'),
        ('Урист cancels Assemble кабат: Needs Кабат плектр.',
         'Урист отменяет задание «Собрать инструмент "кабат"». Нужен медиатор для «кабат».'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    for raw, expected in (
        ('Зулаш pump', 'нужен насос для «зулаш»'),
        ('Ремрит bellows', 'нужны мехи для «ремрит»'),
        ('Стеттад молоточки', 'нужны молоточки для «стеттад»'),
        ('1 кабат strings', 'нужна 1 струна для «кабат»'),
        ('22 кабат strings', 'нужно 22 струны для «кабат»'),
        ('111 кабат strings', 'нужно 111 струн для «кабат»'),
        ('2 Зулаш pump and 5 Зулаш keyboards in linked stockpile',
         'на связанном складе нужно 2 насоса для «зулаш» и 5 клавиатур для «зулаш»'),
        ('3 ремрит bellows', 'нужно 3 комплекта мехов для «ремрит»'),
        ('2 железный bar', 'нужно 2 железных слитка'),
        ('2 granite blocks', 'нужно 2 гранитных блока'),
    ):
        out = f('cancel_cause', 'Needs '+raw)
        assert out == expected, (raw, out)
    assert not f('cancel_cause', 'Needs Зулаш pump and unknown supply')


def materials(f):
    for raw, expected in (
        ('Восковой glob предмет', 'нужен комок воска'),
        ('Свежий жировой пригодный для перетопки glob предмет', 'нужен свежий кусок жира для перетопки'),
        ('Молочный of lime-containing предмет', 'нужна ёмкость с известковым молоком'),
        ('Металлические металлические слитки', 'нужны металлические слитки'),
        ('Брёвна', 'нужны брёвна'),
        ('Свежая пригодная для дубления часть тела', 'нужна свежая шкура для дубления'),
        ('Свежая костяная часть тела', 'нужна свежая кость'),
    ):
        assert f('shop_need', '[Требуется '+raw+']') == '['+expected.capitalize()+']'
        got = f('cancel_cause', 'Потребности '+raw)
        assert got == expected, (raw, got)
    for raw, expected in (
        ('21 wax glob items', 'нужен 21 комок воска'),
        ('2 Восковой glob предмет', 'нужно 2 комка воска'),
        ('11 wax glob items', 'нужно 11 комков воска'),
        ('2 unrotten renderable fat glob items', 'нужно 2 свежих куска жира для перетопки'),
        ('5 Свежий жировой пригодный для перетопки glob предмет', 'нужно 5 свежих кусков жира для перетопки'),
        ('3 milk of lime-containing items', 'нужно 3 ёмкости с известковым молоком'),
        ('5 metal metal bars', 'нужно 5 металлических слитков'),
        ('22 sand bags', 'нужно 22 мешка с песком'),
        ('1 tanned hide', 'нужна 1 выделанная шкура'),
        ('2 Выделанная шкура', 'нужно 2 выделанные шкуры'),
        ('14 tanned hides', 'нужно 14 выделанных шкур'),
        ('22 scroll rollers', 'нужно 22 комплекта валиков для свитка'),
        ('21 Валики для свитка', 'нужен 21 комплект валиков для свитка'),
        ('11 pieces of cloth', 'нужно 11 лоскутов ткани'),
        ('2 silk cloth', 'нужно 2 единицы шёлковой ткани'),
        ('3 bars of charcoal', 'нужно 3 бруска древесного угля'),
        ('1 charcoal and 2 iron bars', 'нужно 1 единица древесного угля и 2 железных слитка'),
        ('1 sand bag and 2 wax glob items in linked stockpile',
         'на связанном складе нужно 1 мешок с песком и 2 комка воска'),
        ('1 bag of gypsum plaster powder', 'нужен 1 мешок с гипсовым порошком'),
        ('gypsum plaster powder', 'нужен гипсовый порошок'),
        ('3 units of gypsum plaster and 11 units of plant oil', 'нужно 3 единицы гипса и 11 единиц растительного масла'),
    ):
        out = f('cancel_cause', 'Needs '+raw)
        assert out == expected, (raw, out)
    assert not f('cancel_cause', 'Needs 2 wax glob items or 3 unknown supplies')
    assert f('cancel_cause', 'Needs 2 bars of iron') == 'нужно 2 железных слитка'
    assert f('cancel_cause', 'Needs 2 logs of ash') == 'нужно 2 бревна из ясеня'
    print('Workshops, orders, components, supplies and linked stockpile cancellations OK')


def site_types(lua, tr):
    p = W/'screens/tryWorldBook4/L2at85i85.txt'
    rows = read(p).split('\n')[1:]
    draw = lua.eval(b"""function(fn,lines)
        local page={index=-1,mode=2}
        local src={active_page_index=0,page={[0]=page,true}}
        local out={}
        local function read(x,y,w)
            return (lines[y+1]..string.rep(' ',160)):sub(x+1,x+w)
        end
        local function paint(x,y,old,new)
            assert(x==135 and read(x,y,#old)==old and #new<23)
            out[y]=new
        end
        fn(src,160,66,read,paint)
        return out
    end""")
    shown = draw(tr[b'legend_list'], lua.table_from([enc(s) for s in rows]))
    for y in (25, 34, 37, 40, 61):
        assert dec(shown[y]) == ('Тёмная крепость' if y in (25, 37) else 'Тёмные ямы')
    assert 'Нгокангаснам, "Проклятеязык"' in rows[37]
    rows[37] = '   Dark Крепость'.ljust(135)+'Крепость'
    assert not draw(tr[b'legend_list'], lua.table_from([enc(s) for s in rows]))[37]
    # F0443 is clipped on the old list. The corresponding record supplies
    # the complete material, which the wider list shows on the next line.
    before = read(W/'screens/tryWorldBook1/listL3.txt').split('\n')[1:]
    after = read(W/'screens/legUIMerge110B8/listL3.txt').split('\n')[1:]
    assert 'Убиеухаж' in before[16] and 'Small Висмутовая...' in before[16]
    assert 'Убиеухаж' in after[16]
    full = dec(tr[b'legend_item_text'](enc('small висмутовая бронза сапог'), b'SHOES'))
    assert full == 'Малый сапог из висмутовой бронзы' == ' '.join(s[135:].strip() for s in after[16:18])


def legend_folder(world):
    return W/'screens'/('tryWorldBook'+str(world) if isinstance(world, int) else world)


def legend_replay(lua, tr):
    render = page_renderer(lua)
    # Check the actual Lua link vector and every word, not just the saved
    # TSV prefix that page_renderer carries over from the original capture.
    checked = lua.eval(b"""function(fn)
        return function(box)
            local links,words={},{}
            for k,v in pairs(box.link) do links[k]={v.type,v.id,v.subid} end
            for i,w in ipairs(box.word) do words[i]=w.link_index end
            fn(box)
            assert(#box.word==#words)
            for i,k in ipairs(words) do assert(box.word[i].link_index==k) end
            for k,v in pairs(box.link) do
                local old=links[k]
                assert(old[1]==v.type and old[2]==v.id and old[3]==v.subid)
                links[k]=nil
            end
            assert(not next(links))
        end
    end""")(tr[b'translate'])

    @lru_cache(maxsize=256)
    def replay(world, stem):
        src = page_file(legend_folder(world)/(stem+'.txt')).read_bytes().replace(b'\r', b'')
        dst = render(src, checked)
        paragraphs, words = [], []
        targets, visible = set(), set()
        for old, new in zip(src.rstrip(b'\n').split(b'\n')[1:], dst.split(b'\n')[1:], strict=True):
            fields = new.split(b'\t', 8)
            if len(fields) != 9:
                continue
            assert old.split(b'\t', 8)[:8] == fields[:8]
            if words and b'1' in fields[2:4]:
                paragraphs.append(' '.join(words))
                words = []
            if fields[5] != b'-1':
                key = tuple(fields[5:8])
                targets.add(key)
                if fields[-1].strip():
                    visible.add(key)
            if fields[-1]:
                words.append(dec(fields[-1]))
        if words:
            paragraphs.append(' '.join(words))
        assert targets == visible, (world, stem, targets - visible)
        return paragraphs
    return replay


def destinations(replay):
    for world, dest, n in ((3, 'Раздавленные Сердца', 15), (4, 'Терзотёмный', 14)):
        text = replay(world, 'lex8p0')
        assert sum(row.endswith('в поселение '+dest+'.') for row in text) == n
        assert all('brought to' not in row for row in text)
        if world == 3:
            assert text[17].startswith('В 61 году из здания «Ненавистный Дворец» в поселении Челюстебич')
            assert 'кобольд Джритлайрус' in text[17] and 'галенитовое кольцо' in text[17]
        else:
            assert text[15].startswith('В 58 году') and 'кобольд Блирбис' in text[15]
            assert text[16].startswith('В 61 году') and 'кобольд Сагадастрайлмин' in text[16]
    print('Dark site types, 29 destinations, actors, dates and links OK')


def alliances(replay):
    bio = replay(1, 'lex1p0')
    assert bio[14] == ('В середине осени 8 года Гелу Зимодолов — Необузданный '
                       'становится врагом сообщества «Группа Быстроты».'), bio[14]
    events = replay(1, 'lex9p0')
    assert events[48] == ('В середине весны 1 года сообщество «Волна Нейтралитета» '
                          'отклоняет предложение мира от сообщества «Прорезанные Ужасы».'), events[48]
    assert events[50] == ('Поздней весной 1 года сообщество «Прорезанные Ужасы» '
                          'принимает предложение мира от сообщества «Волна Нейтралитета».'), events[50]


def leadership(replay):
    events = replay(1, 'lex9p0')
    assert events[1] == ('В 1 году дварф Эндок Трудоносова получает титул «королева» '
                         'в сообществе «Обжигающий Труд».'), events[1]
    assert events[4].endswith('Озор возглавляет сообщество «Прорезанные Ужасы».'), events[4]
    assert events[47] == ('В середине весны 1 года оленеподобный громила Озор из сообщества '
                          '«Прорезанные Ужасы» в обычном порядке учреждает должность '
                          '«повелитель зверей».'), events[47]
    assert events[101].endswith('учреждает должность «камергер».'), events[101]
    people = replay(1, 'lex7p0')
    assert 'получает должность «генерал»' in people[1] and 'получает титул «барон»' in people[7]
    assert people[17] == ('Ранней весной 12 года сообщество «Обжигающий Труд» поклялось поддержать '
                          'сообщество «Комнаты Суровости» в войне при условии взаимной поддержки.')


def places(replay):
    assert replay(1, 'lex1p0')[1] == ('В 1 году Гелу Зимодолов — Необузданный поселяется '
                                      'в краю «Острия Брожения».')
    assert replay(1, 'lex2p0')[0] == '«Валотёмный — Эхо Прихоти» — пещера.'
    assert replay(1, 'lex5p0')[5].endswith('начало странствовать по краю «Быстрые Холмы».')
    assert replay(1, 'lex6p0')[0].endswith('начал странствовать по глубинам мира.')
    places = replay(3, 'lex5p0')
    assert places[52].endswith('бежит в край «Бежевые Метели».')
    assert places[11].endswith('начинает охоту на великих зверей в краю «Бежевые Метели».')
    assert replay(1, 'lex8p0')[0] == '«Адский Бастион» — шпиль преисподней в поселении «Рождённые Ады».'
    assert replay(3, 'lex2p164')[1] == ('Ранним летом 64 года сообщество «Низменное Освобождение» '
                                       'возводит поселение «Крадообъединённый».')
    assert replay(1, 'lex9p0')[119] == ('В 11 году община «Мифический Шакал» из цивилизации '
                                       '«Главный Клещ» снаряжает поход, чтобы вернуть поселение '
                                       '«Оборотнеокроплённый».')


def casualties(replay):
    bio = replay(1, 'lex1p0')
    assert bio[3] == ('Поздней осенью 3 года Гелу Зимодолов — Необузданный сражает гоблина по имени '
                      'Нгоканг Союзобеспощаднова в поселении «Рождённые Ады».'), bio[3]
    region = replay(3, 'lex5p0')
    assert region[14] == ('В 21 году дварф Ког Трудокасов погибает в бою. Убийца — титан тундры '
                          'Наза Прериекопытов — Одичалый. Место гибели — край «Бежевые Метели».'), region[14]
    assert region[85].endswith('Убийца — громила алебастра. Место гибели — край «Бежевые Метели».')
    relic = replay(3, 'lex3p0')[8]
    assert relic == ('Ранней весной 47 года дварф Иден Мешкопитов погибает в бою. Убийца — '
                     'сиреневое исчадие Ухо Паутинозанозов — Хмурый. Орудие убийства — '
                     '«Омытые Шрамы». Это произошло в краю «Бежевые Метели».'), relic
    assert replay(4, 'lex1p0')[22].endswith('Эрит Пикокоренов в краю «Деревянные Зубы».')


def conflicts(replay):
    assert replay(1, 'lex1p0')[13].endswith(
        'разбивает силы общины «Рок Запора» из цивилизации «Прорезанные Ужасы» '
        'и разрушает поселение «Древние Дьяволы».')
    region = replay(1, 'lex9p0')[54]
    assert ('в краю «Степь Жестокостей». Гоблин Нако Соблазномостов командует нападающими, '
            'а защитниками командует эльф Типи Чашешелковистова.') in region, region
    solo = replay(3, 'lex9p0')[270]
    assert solo.endswith('Ухо Паутинозанозов — Хмурый командует нападающими.'), solo
    two = replay(4, 'lex7p0')[97]
    assert two.endswith('Отряд «Ненависть Надежды» наняли нападающие. '
                        'Защитники наняли отряд «Вольный Зов».'), two
    assert replay(4, 'lex9p0')[378].endswith('Защитники наняли отряд «Ненависть Надежды».')
    assert replay(3, 'lex7p0')[168].endswith('Новое правительство получило имя «Тихие Злодеяния».')


def tallies(replay):
    relic = replay(3, 'lex3p1')
    assert relic[10] == 'Убийства: 3', relic[10]
    assert relic[15] == 'Ухо Паутинозанозов — Хмурый, сиреневое исчадие. Убийств — 3', relic[15]
    assert replay(1, 'lex3p0')[6] == 'Убийство: 1'
    bio = replay(1, 'lex1p0')
    assert bio[144] == 'Известные убийства: 7' and bio[152] == 'Прочие убийства: 53'
    assert bio[145] == 'Нгоканг Союзобеспощаднова, гоблин, ум. 3'
    assert bio[153] == 'болтуны (\x0b): 4 — Рождённые Ады', repr(bio[153])
    assert replay(4, 'lex1p0')[248] == 'Известные убийства: 21'


def raids(replay):
    a, b, c = (replay(w, 'lex1p0') for w in (1, 3, 4))
    assert a[16] == ('В середине осени 8 года во время набега на поселение «Пуговочернила» '
                     'кражу совершает рух Гелу Зимодолов — Необузданный. Добыча — платиновый браслет.'), a[16]
    assert a[19].endswith('обработанная селезёнка клювопса.')
    assert a[21].endswith('сырая пещерная рыба, \x0c.') and a[27].endswith('сырой пещерный рак, \x0b.')
    assert b[16].endswith('рыба-клоун, \x0c.') and c[51].endswith('сырая прудовая черепаха, \x0b.')
    assert b[26].startswith('Ранней зимой 60 года во время второго набега на поселение «Огороженные Подати»')
    assert b[29].endswith('яйцо утки.') and c[77].endswith('яйцо гуся.')
    assert c[4].endswith('поджелудочная железа альпаки.') and c[7].endswith('рубленая печень свиньи.')
    assert c[56].endswith('кольцо из рога коровы.')
    assert sum('кражу совершает рух' in r for r in a+b+c) == 22


def disguises(replay):
    a, b, c = (replay(w, 'lex7p0') for w in (1, 3, 4))
    d = replay(3, 'lex9p0')
    assert b[189] == ('Ранней осенью 50 года дварф Годен Ремесломчев обманывает членов сообщества '
                      '«Угольные Вёсла». Они принимают его за дварфа по имени Удил Покровогородова, '
                      'наёмника из сообщества «Угольные Вёсла».'), b[189]
    assert 'принимают её за дварфа по имени Менг Фонтанотрудов, истребителя чудовищ' in a[73]
    assert '«Кузнец Древних»' in c[57] and c[57].endswith('монаха из сообщества «Обжигающий Орден».')
    assert sum('Они принимают' in r for r in a+b+c+d+replay(4, 'lex9p0')) == 17
    assert d[329] == 'В 62 году человек Иструл Усоухажев начинает действовать под именем «Унзо Сокрытый».'
    assert b[147].endswith('начинает присваивать деньги, занимая должность связного в сообществе «Угольные Вёсла».')


def trophies(replay):
    a = replay(1, 'lex3p1')
    assert a[8] == ('В середине зимы 25 года на артефакт «Убиеухаж» заявляет права '
                    'гоблин Нгуслу Ужасомолниова, находясь далеко от него.'), a[8]
    assert sum('находясь далеко от него' in r for r in a) == 6
    for stem, i in [('lex3p0', 6), ('lex3p1', 5)]:
        b = replay(3, stem)[i]
        assert b.endswith('при завоевании поселения «Грубый Натиск» забирает '
                          'сиреневое исчадие Ухо Паутинозанозов — Хмурый в качестве трофея.'), b
    assert replay(4, 'lex3p0')[5] == (
        'Ранней осенью 31 года артефакт «Малоумерший — Ужасы Пленения» забирает как трофей '
        'человек Керо Яснорезнов. Побеждённый противник — дварф Ингиз Пытохватов.')


def expeditions(replay):
    a = replay(3, 'lex7p0')
    assert a[70] == ('Ранней весной 36 года несколько сообществ, в том числе «Угольные Вёсла», '
                     'поклялись поддержать сообщество «Фолиант Оправдания» в войне при условии взаимной поддержки.'), a[70]
    assert 'несколько сообществ поклялись поддержать' in replay(3, 'lex9p0')[147]
    assert 'сообщества «Кактусы Распри» и «Великая Застёжка» поклялись поддержать' in replay(4, 'lex9p0')[107]
    breach = ('Поздним летом 46 года община «Ущелье Материков» из цивилизации «Угольные Вёсла» '
              'пробивает проход в Преисподнюю в поселении «Грубый Натиск».')
    assert a[167] == replay(3, 'lex6p75')[0] == replay(3, 'lex9p0')[192] == breach
    elf = replay(4, 'lex5p94')
    assert elf[1].endswith('отправляется в путешествие в край «Поле Мелькания».')
    assert elf[2].endswith('приручает леопардов из края «Поле Мелькания».')


def rituals(replay):
    a = replay(1, 'lex4p0')[4]
    assert a == ('В 1 году Одичалая Корона помогает оленеподобному громиле по имени Озор '
                 'навсегда обосноваться в мире живых ради вечной войны. Обряд проходит в поселении '
                 '«Спасосведённый». В нём используют «Порез Дикарей».'), a
    assert 'дьяволу цвета морской волны по имени Сахтет Загадоауров' in replay(3, 'lex4p0')[4]
    assert 'чтобы посеять хаос' in replay(3, 'lex4p0')[4]
    d = replay(4, 'lex4p0')
    assert 'ящероподобному чудищу по имени Сут Хороночерепова' in d[4]
    assert 'артефакт «Благородная вспарывания»' in d[3], d[3]
    assert d[4].endswith('В нём используют «Благородная вспарывания».'), d[3:5]
    assert replay(1, 'lex9p0')[105].endswith('постигает тайны жизни и смерти из текста на артефакте «Мёртвое погребение».')
    b = replay(3, 'lex5p0')
    assert b[31].endswith('Дону Стрелокружев погибает от выстрела. Стреляет дварф Этур Чернилемолодов. '
                          'Место гибели — край «Бежевые Метели».'), b[31]
    assert 'человека по имени Дону Стрелокружев' in b[221] and 'гоблина по имени Нгебзо Грозосемов' in b[223]
    assert all('возвращает из мира мёртвых человек-некромант Ракбин Восточношариков. '
               'Новый облик — бесплотный мясник. Это произошло в краю «Бежевые Метели».' in b[i]
               for i in (221, 222, 223)), b[221:224]


def lists_of_people(replay):
    coup = replay(1, 'lex9p0')[124]
    assert coup == ('Поздней зимой 11 года дварф-некромант Зулбан Греболысов свергает правительство, '
                    'которое возглавляет дварф Лор Косокинжалов из сообщества «Комнаты Суровости», '
                    'и захватывает власть в поселении «Достойнощит». Переворот поддерживают '
                    'дварф Либаш Суднобюстов, дварф Зулбан Блокадолевова и дварф Тосид Рысеблоков. '
                    'Их помощь решает исход переворота.'), coup
    a = replay(4, 'lex7p0')[99:104]
    for row in a:
        assert row.startswith('Поздним летом 57 года тела погибших'), row
        assert row.endswith('члены сообщества «Ужасы Брызг» в поселении «Изумодамба».'), row
    for row, tree in zip(a, ['берёзе', 'миндале', 'восковнице']):
        assert 'подвешивают на '+tree+' на верёвках из рами.' in row
    assert 'дварф Этур Юнострелов и дварф Тун Пажелучев.' in a[2]
    assert 'зверски уродуют' in a[3] and 'вмуровывают в чудовищную колонну' in a[4]


def introductions(replay):
    for w in (1, 3, 4):
        roc = replay(w, 'lex1p0')[0]
        assert 'по прозвищу «' in roc and '— рух. Он — единственный в своём роде.' in roc, roc
        assert roc.endswith('связывали с охотой, ветром и небом.'), roc
        assert '— цивилизация дварфов в мире «' in replay(w, 'lex7p0')[0]
        assert replay(w, 'lex9p0')[0] == ('Эпоха мифов — время, когда живые боги и могучие чудовища '
                                          'всё ещё властвовали.')
    assert replay(1, 'lex1p910')[0] == 'Икар Цареударов — человек. Год рождения — 8. Его родители неизвестны.'
    assert replay(3, 'lex1p2396')[0].endswith('человек-слизень. Год рождения — 45. Родители этого существа неизвестны.')
    assert replay(4, 'lex1p2941')[0].endswith('гоблин. Она — одна из первых в своём роде.')
    assert replay(1, 'lex7p110')[0] == 'Питломус — банда кобольдов в мире «Зачарованные Планеты».'
    assert replay(3, 'lex7p250')[0] == (
        'Братство Объятия — религиозная община людей в мире «План Чуда». Здесь почитают бога людей '
        'по имени Исмир Атласы Эйфории. Сфера его влияния — красота.')
    assert replay(4, 'lex7p208')[0] == (
        'Ритмичный Покров — отряд наёмников из числа людей в мире «Вечные Планеты Рассвета». '
        'Отряд связан с общиной «Символ Веры Урн».')


def relics(replay):
    a = replay(1, 'lex3p0')
    assert a[1] == 'Это большой железный кинжал. Выступающие шипы из кости льва.', a[1]
    assert replay(1, 'lex3p1')[1] == (
        'Это малый сапог из висмутовой бронзы. Размер рассчитан на гоблинов. '
        'Инкрустация — ил. Выступающие шипы из цитрина.')
    assert replay(3, 'lex3p0')[1].endswith('Работа безупречна. По краю идут полосы из рога овцы.')
    assert replay(3, 'lex3p1')[1].endswith('Работа безупречна. По краю идут полосы из кости овцы.')
    assert replay(4, 'lex3p0')[1].endswith('Украшения из кости болтуна. Выступающие шипы из капока и селенита.')
    assert replay(4, 'lex3p11')[1].endswith('Выступающие шипы из кости серого лангура.')
    for w, body, god in ((1, 'плита из необработанного адамантина', 'Одичалой Короны'),
                         (3, 'алевролитовая плита', 'Идека'), (4, 'плита из самородного алюминия', 'Бомрека')):
        slab = replay(w, 'lex4p0')
        assert slab[1] == 'Это '+body+'. Работа безупречна.', slab[1]
        assert slab[2].endswith('Именем '+god+' я связываю себя с этим местом».'), slab[2]
    for w, stem, material, title, pages, author in (
        (1, 'lex4p8', 'фарфора', 'очерк «Тайна. Древние Дьяволы»', 22, 'Амксу Арспунмато'),
        (3, 'lex4p41', 'микроклина', 'очерк «Отказ и мироздание»', 31, 'Азстрог Бемсмумуб'),
        (4, 'lex4p59', 'крепостного агата', 'учебник «Классификация: вся правда»', 62, 'Авири Лериавири'),
    ):
        book = replay(w, stem)
        assert book[1] == 'Это кодекс в переплёте из '+material+'.'
        assert book[2].startswith(f'Это {title} объёмом в {pages} стр. Автор — {author}. '), book[2]
    assert 'ранним летом 63 года гоблин Нгом Грозодействиов просит' in replay(3, 'lex4p41')[2]


def engravings(replay):
    a = replay(1, 'lex3p0')
    assert a[2] == ('На предмете — умело выполненное изображение из клыка кабана. На нём '
                    'Менг Заретопориков: Обычная Практика — кодекс с переплётом из огненного опала.'), a[2]
    assert a[3] == 'На предмете — изображение из копыта кабана. На нём урд.', a[3]
    b = replay(3, 'lex3p0')[2]
    assert b == ('На предмете — изображение из копыта лося. На нём дварф Моном Резохватова и другие дварфы. '
                 'Моном Резохватова в окружении дварфов. Изображено, как дварф Моном Резохватова '
                 'получает должность «командир ополчения» в сообществе «Ущелье Материков» в 1-м году.'), b


def recorded_pages(replay, all_pages=False, archive=None, expected=None):
    # Each source frame in queue 05 has a matching text box. The frozen
    # indexes keep this check independent of the working translation log.
    pages = {
        1: (910, 86, 1, 8, 57, 74, 110, 29),
        3: (2396, 164, 1, 41, 59, 75, 250, 90),
        4: (2941, 147, 11, 59, 94, 74, 208, 82),
    }
    count = links = paragraphs = latin = 0
    sides, events = Counter(), Counter()
    wound = re.compile(r"['’]s (.+?) was (?:slashed out|torn off|stabbed|slashed off|stabbed out|"
                       r"ripped|smashed|slashed|torn out|ripped off) by ")
    issues = []
    if archive:
        pages = {archive: ()}
    for world, indexes in pages.items():
        folder = legend_folder(world)
        stems = [f'lex{i}p0' for i in range(1, 10)]
        stems.extend(f'lex{i}p{n}' for i, n in enumerate(indexes, start=1))
        if all_pages or archive:
            stems = sorted(p.stem for p in glob_pages(folder, 'lex[1-9]p*.txt'))
        for stem in stems:
            path = folder/(stem+'.txt')
            original, words, prev = [], [], None
            for line in read(path).split('\n')[1:]:
                row = line.split('\t', 8)
                if len(row) != 9:
                    continue
                if words and '1' in row[2:4]:
                    original.append(' '.join(words))
                    words = []
                    prev = None
                if row[8]:
                    key = tuple(row[5:8])
                    links += key != prev and key[0] != '-1'
                    prev = key
                    words.append(row[8])
            if words:
                original.append(' '.join(words))
            count += 1
            for i, (src, dst) in enumerate(zip(original, replay(world, stem), strict=True)):
                paragraphs += 1
                latin += bool(re.search('[a-zA-Z]', src))
                assert dst.strip() and not re.search('[a-zA-Z]', dst), (path, i, dst)
                assert dst.count('«') == dst.count('»'), (path, i, dst)
                if '»»' in dst or '««' in dst:
                    issues.append((world, stem, i, dst))
                assert not Counter(re.findall(r'\d+', src)) - Counter(re.findall(r'\d+', dst)), (path, i, src, dst)
                for marker in ('\x0b', '\x0c'):
                    assert src.count(marker) == dst.count(marker), (path, i, src, dst)
                if 'сражается в ' in src or 'бороться в ' in src:
                    battle = re.search(r'(?:сражается|бороться) в (.+?)(, нападение на | в защиту )(.+)\.$', src)
                    if battle:
                        title, action, site = battle.groups()
                        title = {'Нападение Бросока': 'Нападение Броска',
                                 'Штурмы Бросока': 'Штурмы Броска'}.get(title, title)
                        attack = action.startswith(',')
                        hired = 'был нанят' in src
                        group = 'был нанят как часть' in src
                        sides[attack, hired, group] += 1
                        tail = 'нападая на' if attack else 'защищая'
                        assert dst.endswith(f'в сражении «{title}», {tail} поселение «{site}».'), (path, i, dst)
                        assert ('по найму' in dst) == hired and ('в составе отряда' in dst) == group, dst
                if ' was ' in src and (hit := wound.search(src)):
                    events['wounds'] += 1
                    if ', ' in hit[1]:
                        events['digits'] += 1
                        finger, where = hit[1].split(', ', 1)
                        limb = {'кисть': 'руке', 'ступня': 'ноге', 'лапа': 'лапе',
                                'левая': 'левой', 'правая': 'правой', 'первая': 'первой', 'вторая': 'второй'}
                        expected_digit = finger.removesuffix(' ноги')+' на '+' '.join(limb[x] for x in where.split())
                        assert expected_digit in dst.lower(), (path, i, expected_digit, dst)
                if ' was denied an apprenticeship under ' in src:
                    events['requests'] += 1
                    assert 'просится в ученики, но' in dst, (path, i, dst)
                    if src.endswith(' jealousy.'):
                        events['jealousy'] += 1
                        assert dst.endswith(' ревнует.'), dst
                    else:
                        assert dst.endswith('предпочитая работать в одиночку.'), dst
                if ' moved to study in ' in src:
                    events['study'] += 1
                    assert 'в поселение «' in dst and '», чтобы ' in dst, dst
                if any(term in src for term in (' ambushed ', ' surprised ', ' cornered ')):
                    events['ambush'] += 1
                    assert 'свою цель. Цель' not in dst, (path, i, dst)
                if 'Туман Градобойа' in src:
                    n = src.count('Туман Градобойа')
                    assert dst.count('Туман Градобоя') == n, (path, i, dst)
                    events['epithet'] += n
    if expected is None:
        expected = (7994, 185106, 305724, 116921) if all_pages else (51, 2976, 6483, 2442)
    totals = (count, paragraphs, links, latin)
    assert totals == expected, totals
    if archive == 'tryBook5':
        assert sides == {(True, False, False): 22, (False, False, False): 58}, sides
        assert events['epithet'] == 107, events
    elif all_pages:
        assert sides == {(True, False, False): 3056, (False, False, False): 1373,
                         (True, True, False): 43, (False, True, False): 28,
                         (True, True, True): 15, (False, True, True): 4}, sides
        assert events == dict(wounds=1896, digits=227, requests=564, jealousy=12,
                              study=550, ambush=408), events
    assert not issues, (len(issues), issues[:3])
    print(count, 'Legends pages,', paragraphs, 'paragraphs,', links, 'links, numbers and sex glyphs OK')


def relationships(replay):
    a = replay(1, 'lex1p337')
    assert a[1] == 'В 10 году Рит Торготирова и Моном Флагоюморова подружились ещё в детстве.', a[1]
    assert replay(1, 'lex1p498')[5].endswith('Спишаб Зноебоева и Истра Омаростоева подружились ещё в детстве.')
    assert replay(1, 'lex1p437')[2].endswith('Минкот Ободопакова и Лед Мешкогружева подружились ещё в детстве.')
    b = replay(1, 'lex1p118')
    assert b[3] == 'В 2 году Мебзут Нравственноводова и Фикод Кнутокрутов влюбились друг в друга.'
    assert b[4] == 'В 6 году вступили в брак Мебзут Нравственноводова и Фикод Кнутокрутов.'
    assert b[8] == 'В 14 году развелись Мебзут Нравственноводова и Фикод Кнутокрутов.'
    c = replay(1, 'lex1p119')
    assert c[6].endswith('подружились благодаря общей любви к спорту.') and c[8].endswith('расстались.')
    assert replay(1, 'lex1p136')[4].endswith('скрепили дружбу в пылу сражения.')


def families(replay):
    a = replay(1, 'lex1p337')[0]
    assert a == ('Рит Торготирова — дварф. Год рождения — 2. Она старшая дочь в семье. '
                 'Её родители — Тобул Толколатуннова и Стакуд Редкозывов.'), a
    assert 'Он единственный сын в семье. Его родители —' in replay(1, 'lex1p338')[0]
    assert 'Она вторая дочь в семье.' in replay(1, 'lex1p372')[0]
    assert 'Он второй сын в семье.' in replay(1, 'lex1p373')[0]
    assert 'родители — Бесмар Драконокатова и Тикут Златокобальтов.' in replay(4, 'lex1p2909')[0]
    assert 'родители — Ана Зарекругова и Илате Сонносеро-Коричневов.' in replay(4, 'lex1p2610')[0]
    assert 'Его родители — Бесе Замысловажева и Узин Мокромальвовов.' in replay(3, 'lex1p1520')[0]
    assert replay(3, 'lex1p1013')[0].endswith('Теперь вы знаете, почему боитесь ночи.')
    assert '— горлак-некромант. Год рождения — 5. Её родители неизвестны.' in replay(3, 'lex1p735')[0]
    assert 'Год рождения — 40. Её родители неизвестны. Одноглазый гуманоид.' in replay(4, 'lex1p2702')[0]


def other_journeys(replay):
    a = replay(1, 'lex1p118')
    assert a[5] == 'Поздней зимой 10 года Мебзут Нравственноводова совершает путешествие в глубины мира.', a[5]
    assert a[6].endswith('приручает прожорливых пещерных ползунов в глубинах мира.')
    assert a[12].endswith('приручает рутереров в глубинах мира.')
    assert replay(1, 'lex1p136')[8].endswith('приручает гигантских пещерных жаб в глубинах мира.')
    assert replay(1, 'lex1p346')[3].endswith('начинает скитаться по глуши.')
    assert replay(1, 'lex1p318')[5].endswith('умирает от старости.')
    assert replay(1, 'lex1p150')[1].endswith('решает стать вором и действовать из местности «Заколдованные Клоаки».')
    assert replay(1, 'lex1p134')[7] == (
        'В середине весны 12 года Ату Кольцененавидова участвует в сражении «Битвы Разгрома» в краю «Непроницаемые Дюны».')
    assert replay(1, 'lex1p222')[4].endswith('попадает в плен к сообществу «Чистое Общество».')


def other_sites(replay):
    a = replay(1, 'lex2p39')[0]
    assert a == '«Украденный Король» — тёмные ямы.', a
    assert replay(1, 'lex2p10')[0] == '«Пещеролинзы» — мистическое подземелье.'
    assert replay(1, 'lex2p41')[0] == '«Карминные Тиски» — селение.'
    assert replay(1, 'lex7p1')[0] == 'Всевидящий Город — сообщество дварфов в мире «Зачарованные Планеты».'
    for w, n, profession in ((1, 104, 'оружейников'), (1, 107, 'лучных мастеров'),
                             (4, 128, 'кузнецов'), (4, 133, 'огранщиков'), (4, 195, 'бронников')):
        assert '— гильдия '+profession+' в мире «' in replay(w, 'lex7p'+str(n))[0]


def apprentices(replay):
    a = replay(1, 'lex1p174')
    assert a[9].endswith('Фима Оскалотундров берёт в ученики Камелу Шкурохвостову.'), a[9]
    assert a[23].endswith('берёт в ученики гоблина по имени Оснун Путеведьмова.')
    assert replay(1, 'lex1p380')[12].endswith('Атифи Почтенногадюков начинает учиться у Фимы Оскалотундрова.')
    assert replay(3, 'lex1p1004')[20].endswith('Лико Изумрудоуздов перестаёт учиться у Илума Дивоорганова.')
    assert replay(3, 'lex1p173')[17].endswith('Пари Долинолесов перестаёт обучать Оду Клыкосаблова.')
    assert replay(1, 'lex1p161')[16].endswith('Окгуш Лагеремерцев влюбляется в Стрети Ущербнотанецеву.')


def captivity(replay):
    a = replay(1, 'lex1p103')
    assert a[8].endswith('похищает Обе Флейтоливову из поселения «Красновато-Бурая Скала».'), a[8]
    assert a[9].endswith('берёт в плен Обе Флейтоливову.')
    assert a[10].endswith('превращает Обе Флейтоливову из эльфа в жену мрачного чудища.')
    assert replay(1, 'lex1p320')[4].endswith('попадает в плен. Захватчик — теневое чудище Акон Беспросветные Склепы.')
    assert replay(1, 'lex1p292')[14].endswith('Тоде Чистодурнова убивает Зома Клещеволнова в поселении «Чудоход».')
    assert replay(1, 'lex1p135')[4].endswith('застреливает эльфа по имени Нело Пятнолелеева в поселении «Красновато-Бурая Скала».')
    assert replay(1, 'lex1p614')[4].endswith('по найму участвует в сражении «Битвы Разгрома» в краю «Непроницаемые Дюны».')
    assert 'принимают её за барда по имени Тобул Планосуднова' in replay(1, 'lex1p509')[3]
    assert 'принимают его за поэта по имени Акити Шёлкокружева' in replay(1, 'lex1p413')[6]


def mythology(replay):
    a = replay(1, 'lex1p19')[0]
    assert a.endswith('Имя «Ошеломительные Слизи» связывали с пещерами, кошмарами и водой.'), a
    assert 'Остерегайтесь её ядовитого укуса!' in a
    assert replay(1, 'lex1p318')[0] == 'Узод Полирозмеова — леопард.'
    assert replay(1, 'lex1p111')[0] == (
        'Арбан Шлемомогова — божество из мифов сообщества «Обжигающий Труд». '
        'Божество по имени Арбан Шлемомогова чаще всего изображали в облике дварфа женского пола. '
        'Этот образ связывали с крепостями.')
    assert 'в облике дварфа мужского пола.' in replay(1, 'lex1p114')[0]
    assert 'в виде скелета дварфа женского пола.' in replay(3, 'lex1p109')[0]
    assert replay(1, 'lex1p108')[0].endswith('в виде разлагающегося тела дварфа мужского пола. Этот образ связывали со смертью.')
    assert replay(1, 'lex1p112')[0].endswith('в облике шмеля-рабочего. Этот образ связывали с ночью, звёздами, небом, торговлей и богатством.')
    assert replay(1, 'lex1p281')[6].endswith('начинает поклоняться божеству по имени Веш Мёртвые Кости.')
    assert replay(1, 'lex1p266')[1].endswith('появляется новый почитатель. Это дварф-некромант Зулбан Греболысов.')


def courts(replay):
    a = replay(3, 'lex1p1089')
    assert a[17] == ('В середине лета 39 года Вусдом Плавомилова предстаёт перед судом сообщества '
                     '«Облачная Коалиция». Приговор за растрату — шесть лет заключения.'), a[17]
    assert replay(1, 'lex1p367')[10].endswith('Приговор за растрату — десять лет заключения.')
    assert replay(3, 'lex1p1135')[11].endswith('Приговор за кражу — девять лет заключения.')
    assert replay(4, 'lex1p185')[10].endswith('Приговор за попытку кражи — пять лет заключения.')
    assert replay(4, 'lex1p327')[6].endswith('Приговор за взяточничество — семь лет заключения.')
    assert 'после опознания и ареста гоблин Эструр Ткачекошмаров признаётся в растрате' in replay(4, 'lex1p2467')[17]
    assert 'за попытку похищения' in replay(3, 'lex1p1015')[22]
    assert replay(3, 'lex1p930')[16].endswith('сбегает из тюрьмы сообщества «Советы Ясности».')


def administration(replay):
    a = replay(1, 'lex7p100')[4]
    assert a == ('Ранней осенью 29 года члены сообщества «Кошмар Вольностей» '
                 'общими усилиями учреждают должность «лорд».'), a
    assert replay(1, 'lex1p367')[9].endswith('оставляет должность «счетовод» в сообществе «Онемевшие Кнуты».')
    assert replay(3, 'lex1p1020')[4].endswith('покидает сообщество «Культ Зеркал».')
    assert replay(1, 'lex1p284')[5].endswith('начинает присваивать казённые деньги, занимая должность «счетовод» в сообществе «Гильдии Ликования».')
    b = replay(1, 'lex1p166')[13]
    assert 'должность «начальник пожарной службы» в сообществе «Коалиция Набора».' in b, b
    assert b.endswith('К этому подстрекает Иххи Рёвогнездова. Посредник — Коруст Перчаткоуголов.')
    c = replay(3, 'lex1p1082')[15]
    assert 'начинает за взятки смягчать наказания, занимая должность «судья»' in c, c
    assert 'К этому подстрекает человек-некромант Касаст Датоступова. Посредник — Овба Палегонова.' in c
    assert 'Овба Палегонова проводит встречу. Собеседник — Зока Матерепятнов.' in c
    assert replay(3, 'lex1p441')[26].endswith('несмотря на попытки союзников помешать заговору.')
    assert replay(4, 'lex1p1724')[4].endswith('несмотря на отсутствие страха в тот момент.')


def discoveries(replay):
    a = replay(1, 'lex1p729')[6]
    assert a == 'В середине зимы 27 года Маме Порядочнопламов впервые в истории описывает фазы луны.', a
    assert replay(3, 'lex1p351')[21].endswith('впервые в истории исследует силы, определяющие направление и характер ветров.')
    assert replay(4, 'lex1p1298')[26].endswith('независимо от других описывает геодезическую съёмку местности.')
    assert replay(4, 'lex1p1153')[13].endswith('рассуждает о смысле личного счастья.')


def memorials(replay):
    a = replay(1, 'lex1p275')[18]
    assert a == ('Ранней весной 12 года тело Кадола Лёгкопотолокова и тела других погибших зверски уродуют '
                 'члены сообщества «Главный Клещ» в поселении «Почтённая Скала».'), a
    assert 'тело Олон Шлемокомоковой насаживают на миндальное копьё' in replay(1, 'lex1p279')[6]
    assert 'подвешивают на клёне на верёвках из хлопка' in replay(1, 'lex1p286')[8]
    assert 'насаживают на ореховые пики' in replay(1, 'lex1p193')[10]
    assert 'насаживают на вишнёвые пики' in replay(3, 'lex1p1255')[13]
    assert 'вмуровывают в чудовищную колонну' in replay(3, 'lex1p114')[16]
    assert 'используют для создания жуткой скульптуры' in replay(4, 'lex1p121')[8]


def stolen_goods(replay):
    a = replay(1, 'lex1p309')[4]
    assert a == ('В середине лета 8 года во время набега на поселение «Красновато-Бурая Скала» '
                 'кражу совершает великан Стремительный Судья — Выносливые Крики. Добыча — яблоко. '
                 'Её уносят в местность «Виношахты».'), a
    assert replay(1, 'lex1p3')[7].endswith('Добыча — большой жёлтый циркон. Её уносят в местность «Пещера Совращения».')
    b = replay(3, 'lex1p311')[6]
    assert 'третьего набега на поселение «Немоособый»' in b
    assert b.endswith('Добыча — скипетр из копыта козы. Её уносят в местность «Тёмный Тлен — Земля Спутывания».')
    assert replay(3, 'lex1p404')[4].endswith('белый медведь Уксо Костекрасков. Добыча — обработанное лёгкое гигантского горностая.')
    c = replay(3, 'lex1p603')[9]
    assert 'пятого набега на поселение «Грубый Натиск»' in c and c.endswith('сырой пещерный рак, \x0c.')
    assert replay(3, 'lex1p354')[18] == (
        'В 31 году артефакт «Погребённая судьба» похищают из здания «Серебряная Плитка» в поселении '
        '«Огороженные Подати». Похититель — Слишангер. Это вторая кража в этом поселении. '
        'Добычу уносят в местность «Скалосердца — Уменьшенные Глубины».')
    assert 'тело Фану Костетерзова подвешивают на восковнице на верёвке из хлопка' in replay(3, 'lex1p2324')[7]
    assert 'тело Олина Мышцегалерова зверски уродуют' in replay(3, 'lex1p1269')[18]


def intrigue(replay):
    a = replay(3, 'lex1p1606')
    assert a[2] == ('Поздней весной 51 года Мори Ясномерцева замышляет убийство. Цель — человек Зега Зноеизумова. '
                    'С таким предложением обращается Данг Рококрутова. Дело можно выполнить лично или поручить другому.'), a[2]
    assert 'замышляет похищение. Цель — человек Эмег Скромноправова.' in a[3]
    assert a[3].endswith('Предложение передаёт человек-шерстистый мамонт Зурсму Сказомедленнов.')
    assert replay(3, 'lex1p1381')[10].endswith('К этому подстрекает Касот Дёргосетков. Посредник — Кед Фонтанояркостова.')
    b = replay(3, 'lex1p1382')
    assert b[9].endswith('проникнуть в ряды сообщества «Слабые Империи», чтобы подготовить переворот. '
                         'К этому подстрекает Оло Лагересвятая Святыхов.')
    assert b[6].endswith('Поддельным уликам не верят ни Ика Уютнобитов, ни сообщество «Мокрый Совет».')
    c = replay(1, 'lex1p276')
    assert c[21].count('Кола Отражоострогова') == 2 and 'ложно обвинить в измене' in c[21]
    assert c[22].startswith('Поздней зимой 17 года Кол Отражоострогов получает смертный приговор по ложному обвинению в измене.')
    assert c[22].endswith('Поручение даёт дварф-некромант Зулбан Греболысов.')
    assert 'Поддельные улики вводят в заблуждение' in replay(3, 'lex1p391')[28]
    assert 'из-за продажности' in replay(3, 'lex1p698')[32]
    assert 'обещает человеку по имени Апуг Уздомерцева должность в сообществе «Слабые Империи».' in replay(3, 'lex7p24')[47]


def immortality(replay):
    a = replay(1, 'lex1p309')[0]
    assert 'один из немногих в своём роде' in a and a.endswith('связывали с силой и едой.'), a
    assert 'одна из немногих в своём роде' in replay(1, 'lex1p131')[0]
    assert 'Она — первая в своём роде.' in replay(3, 'lex1p99')[0]
    assert 'Он — первый в своём роде.' in replay(4, 'lex1p97')[0]
    assert replay(1, 'lex1p168')[0] == (
        'Айе Прерия Орлов — сила, которая, по преданию, пронизывала Джунгли Созидания. '
        'Имя «Айе Прерия Орлов» связывали с реками и природой.')
    assert replay(1, 'lex1p468')[0] == 'Усп Сочетнокасова — зомби. Неведомые силы оживили тело динго.'
    assert 'помогает существу по имени Озор' in replay(1, 'lex1p131')[7]
    assert 'после долгих размышлений о тайне смерти' in replay(1, 'lex1p108')[1]
    assert 'чтобы возводить великие крепости и испытывать их осадой' in replay(1, 'lex1p201')[7]
    assert 'помогает слепому громиле по имени' in replay(4, 'lex1p113')[1]
    assert 'Нгебзо Грозосемова возвращает из мира мёртвых человек-некромант Ракбин Восточношариков.' in replay(3, 'lex1p717')[7]
    b = replay(4, 'lex1p158')
    assert 'не в силах принять мысль о загробной жизни и возможном суде.' in b[20]
    assert b[51].endswith('Новый облик — вернувшийся преследователь. Это произошло в поселении «Соблазномерц».')
    assert 'считает смерть лишь мелкой помехой' in replay(3, 'lex1p214')[15]


def wanderers(replay):
    assert replay(3, 'lex1p305')[19].endswith('бежит в край «Старая Трясина».')
    assert 'попадает в рабство к цивилизации «Красновато-Бурые Империи».' in replay(1, 'lex1p452')[1]
    assert replay(3, 'lex2p97')[67] == (
        'В 50 году несколько людей-слизней из края «Джунгли Бирюзы» присоединились '
        'к сообществу «Общество Кормления» в поселении «Лопаторавный».')
    assert replay(3, 'lex1p615')[44].endswith('бесплотный мясник, род. 15')
    assert replay(3, 'lex8p76')[0] == '«Западный Вес» — счётный двор в поселении «Открытокость».'
    assert replay(3, 'lex1p987')[10] == (
        'Поздней весной 55 года артефакт «Владыка Копейщиков» в краю «Поле Искрения» получает Апап Шлёпотравова.')
    assert 'возникло сообщество «Слабые Хитросплетения».' in replay(3, 'lex7p133')[1]
    assert 'отряд «Вольный Зов» распадается после тяжёлых потерь в бою.' in replay(4, 'lex7p143')[4]
    assert replay(4, 'lex1p485')[24].endswith(
        'по найму в составе отряда «Ненависть Надежды» участвует в сражении «Разгромленная Битва» '
        'в краю «Вечная Бремя-Равнина».')


def weapons(replay):
    a = replay(3, 'lex1p1750')
    assert a[16].endswith('сражает дварфа по имени Иден Мешкопитов. Орудие убийства — «Омытые Шрамы». '
                          'Это произошло в краю «Бежевые Метели».')
    assert 'Орудие убийства — «Обезьяны Увлажняет — Плеть Ангелов». Это произошло в поселении «Порывоколокола».' in a[41]
    assert 'хоронит заживо дварфа по имени Медтоб Махорукоятова в поселении «Грубый Натиск».' in a[10]
    assert 'отдаёт дварфа по имени Номал Бюстоколова на растерзание зверям в поселении «Грубый Натиск».' in a[11]
    assert 'пожирает человека по имени Роша Желтоворожева в краю «Джунгли Бирюзы».' in replay(3, 'lex5p46')[18]
    assert 'топит человека по имени Ино Кошкотваров в поселении «Швабробогатый».' in replay(3, 'lex1p539')[26]


def friendships(replay):
    song = replay(1, 'lex1p281')[18]
    assert song.startswith('В 13 году благодаря общей любви к музыке Зулбан Греболысов и ')
    assert song.endswith('становятся друзьями после выступления в поселении «Достойнощит».')
    assert 'общей любви к поэзии' in replay(4, 'lex1p861')[9]
    lecture = replay(3, 'lex1p453')[18]
    assert 'общему увлечению инженерным делом' in lecture
    assert lecture.endswith('после научной лекции в поселении «Данепики».')
    assert 'общему увлечению философией' in replay(4, 'lex1p1337')[11]
    assert 'общему увлечению естествознанием' in replay(4, 'lex1p412')[16]
    assert replay(3, 'lex1p305')[18].endswith('испытывает глубокую ненависть к Куемер Прошлорековой из-за преследований.')
    assert 'к Комо Глазуреблесковой из-за религиозных гонений.' in replay(3, 'lex1p1564')[9]
    assert 'таит обиду на Идила Свежевозайчикова из-за любовной связи.' in replay(4, 'lex1p214')[5]
    assert 'открывает горлаку-некроманту по имени Улспа Нефритокрасова тайны жизни и смерти.' in replay(3, 'lex1p214')[33]


def ranks(replay):
    a = replay(4, 'lex1p1430')[12]
    assert 'получает звание «солдат» в сообществе «Ненависть Надежды» за боевой опыт и ратное мастерство.' in a
    assert replay(4, 'lex1p485')[26].endswith('получает звание «мастер боевого молота» в сообществе '
                                            '«Ненависть Надежды» за умение владеть боевым молотом.')
    assert 'покупает снаряжение превосходного качества.' in replay(4, 'lex1p576')[14]
    assert 'покупает снаряжение хорошей работы. Его получает Ател Рыцарекатов.' in replay(4, 'lex1p2273')[2]
    assert 'сообщество «Ненависть Надежды» в обычном порядке учреждает должность «казначей».' in replay(4, 'lex7p123')[4]
    assert replay(3, 'lex7p72')[28] == (
        'В 37 году человек Апуг Уздомерцева становится баронессой сообщества «Облачная Коалиция». '
        'Её назначает человек Усел Бечёвкореков, сдержав своё обещание.')


def corruption(replay):
    a = replay(3, 'lex1p1382')[5]
    assert a.count('Оло Лагересвятая Святыхов') == 2 and a.count('Вусдом Плавомилова') == 2, a
    assert 'встречается с Вусдом Плавомиловой' in a and 'began passing' not in a, a
    assert 'начинает передавать часть незаконно полученных денег. Получатель — Оло Лагересвятая Святыхов.' in a
    assert a.endswith('Вусдом Плавомилова соглашается под впечатлением от чужого могущества.')
    b = replay(4, 'lex1p357')[22]
    assert 'проводит встречу. Собеседник — Онги Облакогородокова.' in b
    assert 'поддаётся тщеславию, несмотря на попытки союзников помешать заговору.' in b
    c = replay(4, 'lex1p323')[13]
    assert 'начинает передавать часть незаконно полученных денег Кутсмобу Предопаукову.' in c
    assert replay(3, 'lex1p531')[20].endswith('хотя лесть не производит впечатления, а союзники пытаются помешать заговору.')
    assert replay(4, 'lex7p14')[117] == (
        'В середине осени 55 года гоблин Эструр Ткачекошмаров попадает под арест после опознания властями '
        'сообщества «Киноварная Конфедерация». Хотя допрос ведёт человек Ирал Океанопиков, '
        'гоблин Эструр Ткачекошмаров отказывается давать показания и выходит на свободу.')
    assert replay(4, 'lex1p158')[71].endswith(
        'признаёт способности и обширные связи Дуджана Полновмятинова. '
        'Теперь у помощника больше свободы в ведении интриг.')


def aliases(replay):
    a = replay(4, 'lex7p4')
    assert a[246].endswith('Они принимают его за дварфа по имени Ур Чашехрамова, разносчика из сообщества «Царство Жара».')
    assert 'принимают её за эльфа по имени Кикул Ныркоискрова, разносчика из сообщества' in a[66]
    assert 'выдавая себя за человека-слизня по имени Отдо Трясохохлатова, поэта' in replay(3, 'lex7p16')[106]
    assert 'выдавая себя за поэта по имени Отдо Трясохохлатова из сообщества «Редкие Империи».' in replay(3, 'lex1p1127')[7]
    assert replay(1, 'lex1p317')[16].endswith('эттин Фекики Крикозовов — Своевольный. '
                                              'Добыча — крупный самоцвет из прозрачного стекла.')


def ceremonies(replay):
    a = replay(3, 'lex2p97')[115]
    assert a == (
        'В середине весны 58 года сообщество «Редкие Империи» проводит обряд в поселении «Лопаторавный» '
        'на празднике «Празднество Пропитки». В программе — жертвенное подношение, рассказ о том, '
        'как в 58 году человек Истро Мелькотупов становится законодателем сообщества «Редкие Империи», '
        'знамёна, изображения, свечи и костюмы.')
    assert 'раздача подарков, рассказ о том, как в 58 году' in replay(3, 'lex7p4')[88]
    assert replay(3, 'lex7p4')[88].endswith('чтение произведения «Знающий Аметист», изображения и костюмы.')
    assert replay(1, 'lex7p18')[55].endswith('устраивает гладиаторские бои в поселении «Особнякофлаг» '
                                            'на празднике «Нескончаемое Празднество».')


def book_parts(replay):
    a = replay(1, 'lex4p6')[2]
    assert '16 стр. Автор — Фима Ранеафе. В произведении рассказано, как в 18 году ' in a
    assert 'эльф Фима Ходоклыков обосновывается в поселении «Стоекальмар». Текст проникнут' in a
    assert 'в 59 году гоблин Аслот Клеветопоследнов обосновывается в поселении «Нечестивые Страсти».' in replay(4, 'lex4p29')[2]
    for w, page, count in ((3, 40, 5), (4, 14, 4), (4, 6, 2)):
        record = replay(w, 'lex4p' + str(page))[2]
        assert f'Число глав — {count}. Глава 1.' in record
        assert all(record.count(f'Глава {i}.') == 1 for i in range(1, count + 1))
    assert replay(4, 'lex4p6')[2].endswith('Глава 2. В 29 году дварф Дакост Колесорифмова обосновывается в поселении «Знаночерт».')
    for n, material in ((16, 'висмутина'), (28, 'огненного агата'), (41, 'розового граната')):
        assert replay(4, 'lex4p' + str(n))[0] == f'Это легендарный кодекс в переплёте из {material}.'


def carved_scenes(replay):
    a = replay(4, 'lex3p2')
    assert a[2] == 'На предмете — изображение из рога лосептицы. На нём стихийная звёздная пыль.'
    assert a[3] == 'На предмете — изображение из янтарного опала. На нём финиковые пальмы.'
    assert replay(4, 'lex3p10')[2] == 'На предмете — умело выполненное изображение из розового нефрита. На нём два ромба.'
    assert 'из кости серебристого гиббона. На нём Солнцетряс Для Учеников — кодекс' in replay(4, 'lex3p5')[2]
    b = replay(4, 'lex3p7')
    assert b[2] == (
        'На предмете — изображение из криолита. На нём дварф Зан Стягомахова и другие дварфы. '
        'Дварфы отвергают Зан Стягомахову. Зан Стягомахова выглядит удручённо. '
        'Изображено, как дварф Зан Стягомахова лишается должности «управляющий» в сообществе '
        '«Раздутый Уголь» ранней весной 36-го года.')
    assert 'Кивиш Берегокорсажева в окружении дварфов.' in b[3]
    assert b[3].endswith('побеждает на выборах старосты в сообществе «Раздутый Уголь» в 15-м году.')
    c = replay(4, 'lex3p9')[2]
    assert 'из кости орла.' in c and c.endswith('получает титул «леди» в сообществе «Зловещий Обманщик» в 13-м году.')


def inlays(replay):
    a = replay(4, 'lex3p8')[1]
    assert a == (
        'Это железное копьё. Работа безупречна. Инкрустация — розовые гранаты огранки «триллион». '
        'По краю — круглые кабошоны из изумруда. Предмет усажен шипами из зелёного стекла.'), a


def book_quotes(replay):
    a = replay(1, 'lex1p520')
    assert '«И я пою: "Увядания!"». Автор — Вадане Смертебаюов.' in a[5]
    assert '«И вы пели: "Валет!"».' in a[8]
    assert '«Пленённые темой "Независимость"». Автор —' in replay(3, 'lex1p1047')[22]
    assert '««' not in a[5] and '»»' not in a[5]


def caravan_origins(f):
    # Civilization names from tryWorldBook1/lex7p18, lex7p20 and tryWorldBook4/lex7p26.
    for src, dst in (
        ('The human caravan from Красновато-Бурые Империи has arrived!',
         'Людской караван из Красновато-Бурых Империй прибыл в крепость!'),
        ('The merchants from Красновато-Бурые Империи have embarked on their journey.',
         'Торговцы из Красновато-Бурых Империй отправились в обратный путь.'),
        ('The annual tribute from Традаглумер has arrived.', 'Прибыла ежегодная дань из Традаглумера.'),
        ('The goblin caravan from Трайлмер has arrived.', 'Гоблинский караван из Трайлмера прибыл в крепость.'),
        ('The merchants from Далёких Гор will be leaving soon.', 'Торговцы из Далёких Гор скоро отправятся в путь.'),
        ('The elven caravan from Царство Жара has arrived.', 'Эльфийский караван из Царства Жара прибыл в крепость.'),
        ('The dwarven caravan from The Brass Gates has arrived.', 'Дварфийский караван из «The Brass Gates» прибыл в крепость.'),
        ('Although it is a grim reminder of the winter hardships to come, the supply caravan from Дальняя Гора is a welcome sight.',
         'Караван с припасами из Дальней Горы радует глаз, хоть и напоминает о тяготах грядущей зимы.'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
        assert not f('translate_report', out)


def office_holders(f):
    # The same nouns can name a body part, a job or a public office.
    for src, dst in (
        ('Урист, Head Priestess has been appointed to the position of high priestess.',
         'Главная жрица Урист вступает в должность верховной жрицы.'),
        ('Урист, Guard has been elected to the position of head.',
         'Стражник Урист побеждает на выборах главы.'),
        ('Урист, High Druid has assumed the position of head priest!',
         'Верховный друид Урист вступает в должность «старший жрец»!'),
        ('Урист, Adventurer has been elected high druid.',
         'По итогам выборов искатель приключений Урист занимает должность «верховный друид».'),
        ('Урист, being the rightful heir, has inherited the position of lord tomb.',
         'Урист по праву наследует должность «владыка гробницы».'),
        ('After a polite discussion with local rivals, Урист has claimed the position of lord confusion.',
         'После любезной беседы с соперниками Урист занимает должность «владыка смятения».'),
        ('Урист has assumed the position of bookkeeper.', 'Урист вступает в должность «счетовод».'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    assert f('work_label', 'Guard') == 'Стража'
    assert f('work_label', 'Make head') == 'Изготовить голову'


def hospital(f):
    # Items from the hospital zone, tutorial and healer jobs. Feed them
    # to the request parser both on their own and in a cancellation.
    for src, expected in (
        ('thread for sutures', 'нужна нить для наложения швов'),
        ('2 suture threads', 'нужно 2 нити для наложения швов'),
        ('11 threads for sutures', 'нужно 11 нитей для наложения швов'),
        ('cloth for bandages', 'нужна ткань для перевязок'),
        ('3 pieces of cloth for bandages', 'нужно 3 лоскута ткани для перевязок'),
        ('powder for casts', 'нужен гипс для повязок'),
        ('2 bags of powder for casts', 'нужно 2 мешка с гипсом для повязок'),
        ('21 traction benches', 'нужен 21 вытяжной стол'),
        ('3 traction benches', 'нужно 3 вытяжных стола'),
        ('11 traction benches', 'нужно 11 вытяжных столов'),
        ('2 orthopedic casts', 'нужно 2 гипсовые повязки'),
        ('5 plaster casts', 'нужно 5 гипсовых повязок'),
        ('3 crutches and 1 splint', 'нужно 3 костыля и 1 шина'),
        ('22 buckets of water', 'нужно 22 ведра с водой'),
    ):
        out = f('cancel_cause', 'Needs '+src)
        assert out == expected, (src, out)
    assert f('translate_report', 'Урист, Surgeon cancels Suture: Needs suture thread.') == (
        'Хирург Урист отменяет задание «Наложить швы». Нужна нить для наложения швов.')
    assert f('translate_report', 'Урист, Diagnostician cancels Diagnose patient: Patient not resting.') == (
        'Диагност Урист отменяет задание «Осмотреть больного». Больной ещё не лёг.')
    assert not f('cancel_cause', 'Needs 2 suture threads and unknown supply')


def military_stores(f):
    for src, expected in (
        ('Squad Kill List', 'Список целей отряда'),
        ('Squad Move', 'Переместиться с отрядом'),
        ('Squad Defend Burrow', 'Защищать участок в составе отряда'),
        ('Squad Patrol', 'Патрулировать в составе отряда'),
        ('Squad Station', 'Занять позицию с отрядом'),
        ('Upgrade Squad Equipment', 'Обновить экипировку отряда'),
        ('Store squad equipment', 'Убрать снаряжение отряда'),
    ):
        assert f('work_label', src) == expected
    for src, expected in (
        ('squad equipment', 'нужно снаряжение отряда'),
        ('squad ammunition', 'нужны боеприпасы отряда'),
        ('crossbow bolts', 'нужны арбалетные болты'),
        ('1 crossbow bolt', 'нужен 1 арбалетный болт'),
        ('22 crossbow bolts', 'нужно 22 арбалетных болта'),
        ('13 crossbow bolts', 'нужно 13 арбалетных болтов'),
        ('2 siege ammo', 'нужно 2 осадных снаряда'),
        ('11 ballista arrows', 'нужно 11 стрел баллисты'),
        ('2 weapon racks', 'нужно 2 оружейные стойки'),
        ('5 armor stands', 'нужно 5 доспешных стоек'),
        ('2 wooden training axes', 'нужно 2 деревянных учебных топора'),
        ('21 training swords', 'нужен 21 учебный меч'),
        ('3 training spears', 'нужно 3 учебных копья'),
        ('a pair of iron gauntlets', 'нужна пара железных латных рукавиц'),
        ('pair of leather boots', 'нужна пара кожаных сапог'),
        ('pair of socks', 'нужна пара носков'),
        ('11 pairs of leather gloves', 'нужно 11 пар кожаных перчаток'),
        ('2 steel bolts and 1 quiver in linked stockpile', 'на связанном складе нужно 2 стальных болта и 1 колчан'),
    ):
        out = f('cancel_cause', 'Needs '+src)
        assert out == expected, (src, out)
    assert not f('cancel_cause', 'Needs pair of unknown headpieces')


def compound_supplies(f):
    for src, expected in (
        ('2 building materials', 'нужно 2 строительных материала'),
        ('22 finished goods', 'нужно 22 готовых изделия'),
        ('5 musical instruments', 'нужно 5 музыкальных инструментов'),
        ('11 animal traps', 'нужно 11 ловушек для зверей'),
        ('3 trap components', 'нужно 3 детали ловушек'),
        ('4 body parts', 'нужно 4 части тела'),
        ('21 plant parts', 'нужна 21 часть растения'),
        ('2 headwear', 'нужно 2 головных убора'),
        ('2 quern', 'нужно 2 ручных жёрнова'),
        ('3 prepared meals', 'нужно 3 готовых блюда'),
        ('4 small live animals', 'нужно 4 мелких живых животных'),
        ('1 small tame animals', 'нужно 1 мелкое ручное животное'),
        ('5 extract-bearing small creatures', 'нужно 5 мелких существ с экстрактом'),
        ('2 tameable small creatures', 'нужно 2 приручаемых мелких существа'),
    ):
        out = f('cancel_cause', 'Needs '+src)
        assert out == expected, (src, out)


def plant_bills(f):
    # A conjunction inside an ingredient binds more tightly than the
    # separator between ingredients. The count belongs to the whole term.
    for src, expected in (
        ('1 leaves or fruit', 'нужен 1 лист или плод'),
        ('2 leaf or fruit', 'нужно 2 листа или плода'),
        ('11 leaves or fruit', 'нужно 11 листьев или плодов'),
        ('11 leaves and fruit', 'нужно 11 листьев и плодов'),
        ('2 leaves or fruit and 1 metal bar', 'нужно 2 листа или плода и 1 металлический слиток'),
        ('5 seeds and 3 leaves or fruit', 'нужно 5 семян и 3 листа или плода'),
        ('21 seeds', 'нужно 21 семя'),
        ('3 seeds', 'нужно 3 семени'),
        ('2 leaves', 'нужно 2 листа'),
        ('5 leaves', 'нужно 5 листьев'),
        ('5 sheets', 'нужно 5 листов'),
        ('1 fruit', 'нужен 1 плод'),
        ('5 fruits', 'нужно 5 плодов'),
        ('leaves or fruit in a linked stockpile', 'на связанном складе нужны листья или плоды'),
    ):
        out = f('cancel_cause', 'Needs '+src)
        assert out == expected, (src, out)
    assert not f('cancel_cause', 'Needs 2 leaves or fruit and unknown material')


def bulk_supplies(f):
    for src, expected in (
        ('weapons', 'нужно оружие'),
        ('webs', 'нужна паутина'),
        ('2 weapons', 'нужно 2 единицы оружия'),
        ('11 armor', 'нужно 11 предметов доспехов'),
        ('3 footwear', 'нужно 3 предмета обуви'),
        ('1 furniture', 'нужен 1 предмет мебели'),
        ('4 handwear', 'нужно 4 предмета одежды для рук'),
        ('5 legwear', 'нужно 5 предметов одежды для ног'),
        ('2 raw green glass', 'нужно 2 единицы сырого зелёного стекла'),
        ('11 raw crystal glass', 'нужно 11 единиц сырого хрусталя'),
        ('2 metal', 'нужно 2 единицы металла'),
        ('21 yarn', 'нужна 21 единица пряжи'),
        ('2 webs', 'нужно 2 паутины'),
        ('3 fish', 'нужно 3 рыбы'),
        ('5 extract-bearing fish', 'нужно 5 рыб с экстрактом'),
        ('22 cheese', 'нужно 22 порции сыра'),
        ('11 meat', 'нужно 11 порций мяса'),
        ('1 catapult parts', 'нужен 1 комплект деталей катапульты'),
        ('2 bolt thrower parts', 'нужно 2 комплекта деталей болтомёта'),
        ('5 ballista parts', 'нужно 5 комплектов деталей баллисты'),
        ('5 ballista arrow heads', 'нужно 5 наконечников стрел баллисты'),
    ):
        out = f('cancel_cause', 'Needs '+src)
        assert out == expected, (src, out)
        assert f('shop_need', '[Требуется '+src+']') == '['+expected.capitalize()+']'


def supply_catalogue(f, compare_workshop=False):
    rows = (line.split('\t') for line in read(BUILD/'df-ru/jobitems.txt').split('\n'))
    labels = [r[1] for r in rows if r[0] == 'N']
    assert len(labels) == len(set(labels)) == 245
    amounts = (1, 2, 5, 11, 14, 21, 22, 25, 101, 111, 121)
    differences = []
    for label in labels:
        variants = {}
        for n in amounts:
            what = str(n)+' '+label
            result = f('cancel_cause', 'Needs '+what)
            assert result and not re.search('[a-zA-Z{}]', result), (what, result)
            assert re.findall(r'\d+', result) == [str(n)], (what, result)
            form = 5 if 11 <= n % 100 <= 14 else 1 if n % 10 == 1 else 2 if n % 10 in (2, 3, 4) else 5
            generic = result.replace(str(n), '#')
            assert variants.setdefault(form, generic) == generic, (what, result, variants)
            if label == 'remains':
                assert result == f'нужны останки ({n} шт.)'
            elif form != 1:
                assert result.startswith(f'нужно {n} '), (what, result)
            if compare_workshop:
                expected = '['+result[0].upper()+result[1:]+']'
                actual = f('shop_need', '[Требуется '+what+']')
                if actual != expected:
                    differences.append((what, actual, expected))
    print(len(labels), 'supply terms x', len(amounts), 'quantities OK')
    if compare_workshop:
        assert not differences, (len(differences), differences[:3])
        for raw, expected in (
            ('iron bars', '[Нужны железные слитки]'),
            ('empty bag', '[Нужен пустой мешок]'),
            ('Зулаш pump', '[Нужен насос для «зулаш»]'),
            ('3 iron bars', '[Нужно 3 железных слитка]'),
            ('2 unknown things', None),
        ):
            actual = f('shop_need', '[Требуется '+raw+']')
            assert actual == expected, (raw, actual)
        print('Workshop popups agree with the report catalogue')


def instrument_counts(f):
    for src, expected in (
        ('2 Белал bag', 'нужно 2 воздушных мешка для «белал»'),
        ('21 Белал bag', 'нужен 21 воздушный мешок для «белал»'),
        ('3 Белал blowpipes', 'нужно 3 вдувные трубки для «белал»'),
        ('4 Белал melody pipes', 'нужно 4 мелодические трубки для «белал»'),
        ('14 Белал melody pipes', 'нужно 14 мелодических трубок для «белал»'),
        ('22 Озос wind chests', 'нужно 22 воздушные камеры для «озос»'),
        ('2 Алити drone pipe', 'нужно 2 бурдонные трубки для «алити»'),
        ('2 Арус neck bowl', 'нужно 2 чаши грифа для «арус»'),
        ('5 Табост body', 'нужно 5 корпусов для «табост»'),
        ('3 empty bags', 'нужно 3 пустых мешка'),
    ):
        out = f('cancel_cause', 'Needs '+src)
        assert out == expected, (src, out)


def order_captions(f):
    captions = [row.split('\t') for row in read(BUILD/'df-ru/adaptation/orders.tsv').split('\n') if '\t' in row]
    assert len(captions) == 2799  # 200 additional orders with current alloy labels
    for src, dst in captions:
        for shown in (src, src.title(), src.lower().replace('ё', 'е')):
            assert f('work_label', shown) == dst, (shown, dst, f('work_label', shown))
            assert f('order_title', shown, '') == dst, (shown, dst)
        title = '«'+dst.replace('«','"').replace('»','"')+'»'
        result = f('translate_report', 'Урист, Miner cancels '+src+': Needs 3 logs.')
        assert result == 'Шахтёр Урист отменяет задание '+title+'. Нужно 3 бревна.', (src, result)
        completed = f('translate_report', src+' (10) has been completed.')
        assert completed == 'Выполнен заказ '+title+' (10).', (src, completed)
    assert not f('order_title', 'Mint чужая монеты', '')
    assert not f('order_title', 'Именной проект', '')
    print(len(captions), 'order captions, spelling variants, quantities and cancellations OK')


def native_legends():
    # Native journal entries can move the linked subject ahead of the object.
    # Compare every target and its multiplicity in the same paragraph.
    pages = paragraphs = links = 0
    for world in (1, 3, 4):
        source = W/'screens'/f'tryWorldBook{world}'
        current = W/'screens'/f'legend114World{world}A'
        for path in sorted(glob_pages(current, 'lex[1-9]p*.txt')):
            pages += 1
            old, new = Page(source/path.name), Page(path)
            for i, (a, b) in enumerate(zip(old.paras, new.paras, strict=True)):
                assert a.links == b.links, (path, i, a.links, b.links)
                assert b.text.strip() and not re.search('[a-zA-Z]', b.text), (path, i, b.text)
                assert not Counter(re.findall(r'\d+', a.text)) - Counter(re.findall(r'\d+', b.text)), (path, i)
                for glyph in '♂♀':
                    assert a.text.count(glyph) == b.text.count(glyph), (path, i, glyph)
                paragraphs += 1
                links += a.links.total()
    assert (pages, paragraphs, links) == (52, 3025, 6597), (pages, paragraphs, links)
    dark = read(W/'screens/legend114World4A/L2at85i85.txt')
    assert re.search(r'"Проклятеязык" +Тёмная крепость', dark)
    world3 = W/'screens/legend114World3A'
    assert re.search(r'Ассмоосмат, "Раздавленные Сердца" +Пещера', read(world3/'L2at0i0.txt'))
    theft = Page(world3/'lex8p0.txt').paras[17]
    assert ('1', '9') in theft.links and ('0', '1134') in theft.links
    assert 'В 61-м году Джритлайрус' in theft.text and 'в пещеру Ассмоосмат.' in theft.text
    print(pages, 'native Legends pages,', paragraphs, 'paragraphs,', links, 'targets and multiplicities OK')


def graded_workers(g, f):
    prefix = 'Додок, '
    suffix = ' cancels Make rock door: Needs 3 logs.'
    translated = ' Додок отменяет задание «Изготовить каменную дверь». Нужно 3 бревна.'
    examples = (
        ('Master Weaponsmith', 'Мастер-оружейник'),
        ('High Master Bookkeeper', 'Высший мастер-счетовод'),
        ('Grand Master Carpenter', 'Великий мастер-плотник'),
        ('High Master Woodworker', 'Высший мастер по дереву'),
        ('Novice Miner', 'Неопытный шахтёр'),
        ('Легендарный Carpenter', 'Легендарный плотник'),
        ('Dabbling Woodcrafter', 'Начинающий резчик по дереву'),
        ('Expert Priestess', 'Опытная жрица'),
        ('Legendary Queen', 'Легендарная королева'),
        ('Legendary Judge', 'Легендарный судья'),
        ('Expert War Leader', 'Опытный воевода'),
        ('Skilled Hunting Animal', 'Умелое охотничье животное'),
        ('Professional Молоток Искусный', 'Бывалый мастер боевого молота'),
        ('Legendary Carpenter', 'Легендарный плотник'),
        ('Master Thief', 'Мастер-вор'),
        ('Master of Ceremonies', 'Распорядитель церемоний'),
        ('Master Blowgunner', 'Мастер духового ружья'),
        ('Master Lasher', 'Мастер хлыста'),
    )
    for src, title in examples:
        out = f('translate_report', prefix+src+suffix)
        assert out == title+translated, (src, out)
    assert 'Unlisted' in f('translate_report', prefix+'Grand Master Unlisted'+suffix)
    grades = (
        'Dabbling', 'Novice', 'Adequate', 'Competent', 'Skilled', 'Proficient', 'Talented', 'Adept',
        'Expert', 'Professional', 'Accomplished', 'Great', 'Master', 'High Master', 'Grand Master', 'Legendary',
    )
    labels = (
        'Начинающий', 'Неопытный', 'Сносный', 'Толковый', 'Умелый', 'Знающий', 'Талантливый', 'Искусный',
        'Опытный', 'Бывалый', 'Маститый', 'Великолепный', 'Мастер', 'Высший мастер', 'Великий мастер', 'Легендарный',
    )
    professions = sorted(dec(name).title() for name in g[b'd'][b'profession'])
    assert len(professions) >= 135
    for job in professions:
        for grade, label in zip(grades, labels, strict=True):
            out = f('translate_report', prefix+grade+' '+job+suffix)
            mixed = f('translate_report', prefix+label+' '+job+suffix)
            assert out == mixed and out.endswith(translated), (grade, job, out, mixed)
            assert not re.search(r'[a-zA-Z]| из мастера|мастер[- ]мастер', out), (grade, job, out)


def envoys(f):
    # Fragment 37746 in adv114-lits.tsv precedes the source civilization.
    for src, dst in (
        ('The human diplomat from Красновато-Бурые Империи has come!',
         'Из Красновато-Бурых Империй прибывает дипломат людей!'),
        ('An elven diplomat from Дальний Дом has come!',
         'Из Дальнего Дома прибывает дипломат эльфов!'),
        ('A dwarf diplomat from Челюстебич has come!',
         'Из Челюстебича прибывает дипломат дварфов!'),
        ('The goblin diplomat from Царство Жара has come!',
         'Из Царства Жара прибывает дипломат гоблинов!'),
        ('The дварфийский diplomat from Облачный Символ Веры has come!',
         'Из Облачного Символа Веры прибывает дипломат дварфов!'),
        ('A human diplomat from Далёких Гор has arrived.',
         'Из Далёких Гор прибывает дипломат людей.'),
        ('The elf caravan from Злобный Символ Веры has arrived.',
         'Эльфийский караван из Злобного Символа Веры прибыл в крепость.'),
        ('The dwarf caravan from Древесный Уголь Грубости has arrived!',
         'Дварфийский караван из Древесного Угля Грубости прибыл в крепость!'),
        ('The merchants from Престижный Символ Веры will be leaving soon.',
         'Торговцы из Престижного Символа Веры скоро отправятся в путь.'),
        ('The human caravan from Царство Жара has arrived.',
         'Людской караван из Царства Жара прибыл в крепость.'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
        assert not f('translate_report', out)
    assert not f('translate_report', 'The Unlisted diplomat from Лес has come!')


def petitions(f):
    # Exact priesthood and high-priest clauses from the temple location menu.
    end = " is ready to be recognized (from the temple's location menu.)  This will satisfy the agreement."
    for src, dst in (
        ('The high priest of Лунный свет'+end,
         'Чтобы выполнить соглашение, признайте верховного жреца общины «Лунный свет» в меню храма.'),
        ('The high priest of «Царство Жара»'+end,
         'Чтобы выполнить соглашение, признайте верховного жреца общины «Царство Жара» в меню храма.'),
        ('The priesthood of Лунный свет'+end,
         'Чтобы выполнить соглашение, признайте жречество общины «Лунный свет» в меню храма.'),
        ('The temple petition by «Лунный свет» has been ignored.',
         'Прошение общины «Лунный свет» о строительстве храма осталось без ответа.'),
        ('The guildhall petition by «Братство кузнецов» has been ignored.',
         'Прошение гильдии «Братство кузнецов» о собственном зале осталось без ответа.'),
        ('The guildhall agreement with «Братство кузнецов» has been satisfied.',
         'Соглашение о строительстве зала гильдии «Братство кузнецов» выполнено.'),
        ('The temple petition by The Wild Dreams has been ignored.',
         'Прошение общины «The Wild Dreams» о строительстве храма осталось без ответа.'),
        ('The priesthood of «Ветер»'+end,
         'Чтобы выполнить соглашение, признайте жречество общины «Ветер» в меню храма.'),
        ('The temple agreement with Лунный свет has been abandoned.',
         'Соглашение о строительстве храма для «Лунный свет» расторгнуто.'),
        ('The citizenship petition of Урист has been ignored.',
         'Прошение о гражданстве осталось без ответа. Заявитель — Урист.'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    assert not f('translate_report', 'The high priest of Дальний Дом is ready to be recognized')


def applicants(f):
    # The applicant has a name and a job. Their title can itself be
    # composed from a grade, a profession or a position.
    for src, dst in (
        ('Урист, Master Weaponsmith', 'Урист, мастер-оружейник'),
        ('Додок, Grand Master Carpenter', 'Додок, великий мастер-плотник'),
        ('Ниш, High Priestess', 'Ниш, верховная жрица'),
        ('Илон, Head Priestess', 'Илон, главная жрица'),
        ('Ада, Legendary Queen', 'Ада, легендарная королева'),
        ('Урист, Miner', 'Урист, шахтёр'),
        ('Ниш, Captain of the Guard', 'Ниш, капитан стражи'),
        ('Эттин, Baroness', 'Эттин, баронесса'),
        ('Урист Либаш, High Druid', 'Урист Либаш, верховный друид'),
        ('The human merchant Азод', 'людской купец Азод'),
        ('The elven diplomat Чарел', 'дипломат эльфов Чарел'),
        ('The captain of the guard Урист', 'капитан стражи Урист'),
    ):
        for kind, subject in (('residency', 'праве на проживание'), ('citizenship', 'гражданстве')):
            raw = 'The '+kind+' petition of '+src+' has been ignored.'
            out = f('translate_report', raw)
            assert out == 'Прошение о '+subject+' осталось без ответа. Заявитель — '+dst+'.', (src, out)


def visitors(f):
    for src, name in (
        ('The human merchant Азод', 'людской купец Азод'),
        ('A human trader Ниш Этос', 'людской торговец Ниш Этос'),
        ('The dwarven diplomat Ликот', 'дипломат дварфов Ликот'),
        ('The elven diplomat Чарел', 'дипломат эльфов Чарел'),
        ('The Head Priestess Ада', 'главная жрица Ада'),
        ('The High Priestess Ада', 'верховная жрица Ада'),
        ('The captain of the guard Урист', 'капитан стражи Урист'),
        ('Илон, Elven Trader', 'эльфийский торговец Илон'),
        ('Илон, Dwarf Merchant', 'дварфийский купец Илон'),
        ('Ниш, Goblin Merchant', 'гоблинский купец Ниш'),
        ('Азод, Human Merchant', 'людской купец Азод'),
        ('Урист, Miner', 'шахтёр Урист'),
    ):
        for suffix, start in ((' is visiting.', 'В крепости гостит '), (' has arrived.', 'В крепость прибывает ')):
            out = f('translate_report', src+suffix)
            assert out == start+name+'.', (src, out)
    assert 'Unlisted' in f('translate_report', 'The Unlisted merchant Азод is visiting.')
    assert f('translate_report', 'Звонкие Струны, the performance troupe, has arrived.') == (
        'В крепость прибыла труппа «Звонкие Струны».')


def welcome_caravans(f):
    for src, dst in (
        ('The human caravan from Царство Жара is a welcome sight.',
         'Как приятно видеть людской караван из Царства Жара!'),
        ('An elven caravan from Лунный свет is a welcome sight.',
         'Как приятно видеть эльфийский караван из Лунного света!'),
        ('The annual tribute from Челюстебич is a welcome sight!',
         'Как приятно видеть ежегодную дань из Челюстебича!'),
        ('The merchants from Дальний дом will be leaving soon.',
         'Торговцы из Дальнего дома скоро отправятся в путь.'),
        ('The merchants from Лунного света have embarked on their journey.',
         'Торговцы из Лунного света отправились в обратный путь.'),
        ('The annual tribute from Лунный свет is a welcome sight.',
         'Как приятно видеть ежегодную дань из Лунного света!'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)


def trade_news(f):
    # Adjacent clauses at 37795..37809 can be concatenated by the game.
    winter = ('Although it is a grim reminder of the winter hardships to come, '
              'the supply caravan from Дальний Дом is a welcome sight. ')
    prospect = ('What these merchants offer might very well be the difference between '
                'a prosperous future and a slow and meaningless death.')
    inspect = ('Their eyes are alight with the anticipation of inspecting the splendid '
               'products of your industrious craftsmen.')
    relations = 'Trade relations remain strengthened by recent negotiations.'
    advice = 'Недавние переговоры по-прежнему идут на пользу торговле.'
    goods = 'Глаза торговцев горят. Им не терпится взглянуть на лучшие изделия ваших мастеров.'
    status = (
        ('Your status as a major land has attracted much more trade than usual.',
         'Слава крупного владения привлекла к вам гораздо больше торговцев, чем обычно.'),
        ('The presence of your ruler has attracted great riches.',
         'Присутствие правителя привлекло в ваши края несметные богатства.'),
        ('Your status as a minor land has attracted a bit more trade than usual.',
         'С тех пор как вы стали малым владением, торговцев стало чуть больше.'),
        ('Your status as a middling land has attracted more trade than usual.',
         'С тех пор как вы стали средним владением, торговцев стало больше обычного.'),
    )
    for src, dst in (
        (winter+prospect, 'Караван с припасами из Дальнего Дома радует глаз, хоть и напоминает о тяготах грядущей зимы. '
         'От того, что предложат торговцы, может зависеть, ждёт ли вас процветание или медленная и бессмысленная смерть.'),
        ('The human caravan from Челюстебич is a welcome sight.  '+inspect+'  '+relations,
         'Как приятно видеть людской караван из Челюстебича! '+goods+' '+advice),
        (inspect, goods),
        (relations, advice),
        ('However, overall trade sentiments are great.', 'Однако торговцы в восторге.'),
        ('overall trade sentiments are fantastic.', 'Торговцы в полном восторге!'),
        *status,
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    for extra, dst in status:
        src = 'The dwarven caravan from Царство Жара has arrived!  '+relations+'  '+extra
        out = f('translate_report', src)
        assert out == 'Дварфийский караван из Царства Жара прибыл в крепость! '+advice+' '+dst, (src, out)
    assert not f('translate_report', winter+'The remaining message is unknown.')
    assert not f('translate_report', 'Другая запись. '+relations)
    entries = dict(line.split('\t', 1) for line in read(BUILD/'df-ru/exe_dict.txt').split('\n') if '\t' in line)
    ratings = [(src, dst) for src, dst in entries.items() if src.startswith('overall trade sentiments are ')]
    assert len(ratings) == 8
    for src, dst in ratings:
        assert f('translate_report', src) == dst[0].upper()+dst[1:], src
        assert f('translate_report', 'However, '+src) == 'Однако '+dst, src
        assert f('translate_report', 'Однако '+src) == 'Однако '+dst, src


def mixed_trade(f):
    # Rebuild the text after the executable has replaced some fragments.
    entries = dict(line.split('\t', 1) for line in read(BUILD/'df-ru/exe_dict.txt').split('\n') if '\t' in line)
    def native(*fragments):
        return ''.join(entries.get(s, s) for s in fragments).strip()
    intro = 'Although it is a grim reminder of the winter hardships to come, the supply caravan from '
    good = ' is a welcome sight. '
    value = ('What these merchants offer might very well be the difference between '
             'a prosperous future and a slow and meaningless death.')
    eager = 'Their eyes are alight with the anticipation of inspecting the splendid products of your industrious '
    greeting = 'Глаза торговцев горят. Им не терпится взглянуть на лучшие изделия ваших мастеров.'
    ties = '  Trade relations remain strengthened by recent negotiations.'
    status = '  Your status as a major land has attracted much more trade than usual.'
    for src, dst in (
        (native(intro, 'Царство Жара', good, value),
         'Караван с припасами из Царства Жара радует глаз, хоть и напоминает о тяготах грядущей зимы. '+entries[value]),
        (native('The annual tribute from ', 'Челюстебич', good, eager, 'craftsmen', '.', ties, '  However, ',
                'overall trade sentiments are fantastic.'),
         'Как приятно видеть ежегодную дань из Челюстебича! '+greeting+entries[ties].replace('  ', ' ')+
         ' Однако торговцы в полном восторге!'),
        (native('The людской ', 'caravan from ', 'Дальний Дом', good, eager, 'craftsmen', '.', status),
         'Как приятно видеть людской караван из Дальнего Дома! '+greeting+entries[status].replace('  ', ' ')),
        (native(eager, 'craftsmen', '.'), greeting),
        (native('The annual tribute from ', 'Утирдуким', good), 'Как приятно видеть ежегодную дань из Утирдукима!'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
        assert not f('translate_report', out)


def absent_delegations(f):
    for src, dst in (
        ('No elven diplomat from Дальний Дом?  How curious...',
         'Дипломат эльфов из Дальнего Дома так и не прибыл? Как странно...'),
        ('Нет дварфийский diplomat from Красновато-Бурые Империи?  Интересно...',
         'Дипломат дварфов из Красновато-Бурых Империй так и не прибыл? Как странно...'),
        ('Нет human diplomat from Царство Жара?  Интересно...',
         'Дипломат людей из Царства Жара так и не прибыл? Как странно...'),
        ('Нет эльфийский caravan from Челюстебич?  Интересно...',
         'Эльфийский караван из Челюстебича так и не прибыл? Как странно...'),
        ('No human caravan from Челюстебич?  How curious...',
         'Людской караван из Челюстебича так и не прибыл? Как странно...'),
        ('No goblin diplomat from Царство Жара has come!',
         'Дипломат гоблинов из Царства Жара так и не прибыл!'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    assert not f('translate_report', 'No historical account from Дом?  How curious...')
    assert not f('translate_report', 'The human diplomat from Дом?  How curious...')


def food_shortages(f):
    # The warning and suggestions are independently localised by DF.
    head = 'Your fortress is out of food!'
    stores = 'Take careful stock of your own stores.'
    farm = 'Are your farmplots working?  Make sure you are planting edible plants.'
    field = 'Consider placing a farmplot on some underground soil and planting seeds.'
    herds = 'Do you have any livestock to slaughter?'
    shop = "Try building a butcher's shop and slaughtering some livestock."
    pick = 'Perhaps you can gather plants, fruit, or go fishing.'
    supplies = (
        (head, 'В крепости закончилась еда!'),
        (stores, 'Внимательно проверьте свои запасы.'),
        (farm, 'Засеяны ли грядки? Убедитесь, что дварфы выращивают съедобные растения.'),
        (field, 'Разбейте грядку на подземной почве и посадите семена.'),
        (herds, 'Есть ли у вас скот, который можно пустить на мясо?'),
        (shop, 'Постройте бойню и забейте часть скота.'),
        (pick, 'Можно собирать растения и плоды или ловить рыбу.'),
    )
    for src, dst in supplies:
        assert f('translate_report', src) == dst, src
    for use_farm in (True, False):
        for use_herd in (True, False):
            lines = [supplies[0], supplies[1], supplies[2 if use_farm else 3],
                     supplies[4 if use_herd else 5], supplies[6]]
            expected = ' '.join(dst for src, dst in lines)
            for mask in range(1 << len(lines)):
                raw = '  '.join(dst if mask >> i & 1 else src for i, (src, dst) in enumerate(lines))
                translated = f('translate_report', raw)
                if mask == 31:
                    assert not translated
                else:
                    assert translated == expected, (raw, translated)
    assert not f('translate_report', head+' Unrelated message.')
    assert not f('translate_report', stores+' Consider placing a farmplot')


def guild_founding(f):
    # Names from the first and fourth books. The native prefix can leave
    # a Russian profession with the English plural suffix.
    for src, dst in (
        ('Зал Целомудрия, a оружейникs guild, has been established.',
         'Основана гильдия оружейников «Зал Целомудрия».'),
        ('Чернильная Компания, a изготовитель луковs guild, has been established.',
         'Основана гильдия лучных мастеров «Чернильная Компания».'),
        ('Гильдия Цепей, a кузнецs guild, has been established.',
         'Основана гильдия кузнецов «Гильдия Цепей».'),
        ('«Долгий Труд», an armorsmith guild, has been established.',
         'Основана гильдия бронников «Долгий Труд».'),
        ('The Iron Hands, a smiths guild, has been established.',
         'Основана гильдия кузнецов «The Iron Hands».'),
        ('Копи, a miners guild, has been established.',
         'Основана гильдия шахтёров «Копи».'),
        ('Руки Труда, a craftsdwarf guild, has been established.',
         'Основана гильдия ремесленников «Руки Труда».'),
        ('Зал Родни, a bowyers guild, has been established.',
         'Основана гильдия лучных мастеров «Зал Родни».'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    # Check every spelling recognised by the existing craftspeople table.
    forms = [line.split('\t')[2:] for line in read(BUILD/'df-ru/phrases.txt').split('\n')
             if line.startswith('D\tcraftspeople\t')]
    assert len(forms) >= 38
    for role, genitive in forms:
        message = 'Зал Родни, a '+role+' guild, has been established.'
        assert f('translate_report', message) == 'Основана гильдия '+genitive+' «Зал Родни».', role
    assert not f('translate_report', 'Зал Родни, a fictional guild, has been established.')


def royal_household(f):
    # The ruler's name and the housing and throne prompts arrive separately.
    state = ' is satisfied with their position here.'
    court = 'Everything is properly royal, properly furnished.  And yet?'
    throne = 'A true Mountainhome must have a true throne!'
    symbols = 'And a true ruler requires seven symbols, symbols not of this world. Mere steel will not suffice.'
    exe = dict(line.split('\t', 1) for line in read(BUILD/'df-ru/exe_dict.txt').split('\n') if '\t' in line)
    remarks = (court, throne, symbols)
    expected = [exe[s+' '].strip() for s in remarks]
    for name, result in (
        ('Урист, King', 'Король Урист доволен своим положением в крепости.'),
        ('Ада, Queen', 'Королева Ада довольна своим положением в крепости.'),
        ('Ниш, Baroness', 'Баронесса Ниш довольна своим положением в крепости.'),
        ('The King Додок', 'Король Додок доволен своим положением в крепости.'),
        ('The Duchess', 'Герцогиня довольна своим положением в крепости.'),
        ('Your ruler', 'Ваш правитель доволен своим положением в крепости.'),
        ('Урист Либаш', 'Урист Либаш считает своё положение в крепости вполне удовлетворительным.'),
    ):
        assert f('translate_report', name+state) == result, name
        for mask in range(8):
            src = ' '.join([name+state]+[expected[i] if mask >> i & 1 else s for i, s in enumerate(remarks)])
            out = f('translate_report', src)
            assert out == ' '.join([result]+expected), (src, out)
    assert not f('translate_report', 'Урист, King'+state+' Something unknown.')
    assert not f('translate_report', 'Урист, King is satisfied with their position')


def expired_mandates(f):
    # A mandate expiring is different from the ruler actively ending it.
    for raw, dst in (
        ("Урист, King's mandate has ended.", 'Указ, который издал король Урист, больше не действует.'),
        ("Ада, Queen's mandates have ended.", 'Указы, которые издала королева Ада, больше не действуют.'),
        ("The Baron's mandate has ended.", 'Указ, который издал барон, больше не действует.'),
        ("The Queen Ада's mandate has ended.", 'Указ, который издала королева Ада, больше не действует.'),
        ("Ниш, High Priestess's mandates have ended.", 'Указы, которые издала верховная жрица Ниш, больше не действуют.'),
        ("Урист Либаш's mandate has ended.", 'Срок действия указа истёк. Автор — Урист Либаш.'),
        ('Ниш, Baronessпоручения закончились.', 'Указы, которые издала баронесса Ниш, больше не действуют.'),
        ('Додок, Count поручение окончено.', 'Указ, который издал граф Додок, больше не действует.'),
        ('Ада, Queen has ended a mandate.', 'Королева Ада отменяет указ.'),
        ('A mandate has ended.', 'Срок действия указа истёк.'),
    ):
        out = f('translate_report', raw)
        assert out == dst, (raw, out)
    assert not f('translate_report', "Урист's mandate has ended abruptly.")


def duty_status(f):
    # Parenthesised status fragments 49909..49940, including two absent
    # from the executable's Russian table. Keep the task itself identifiable.
    causes = (
        ('cannot individually drill', 'нельзя тренироваться в одиночку'),
        ('does not exist', 'не существует'),
        ('improper barracks', 'казарма не подходит'),
        ('no activity', 'нет занятия'),
        ('unreachable location', 'место недоступно'),
        ('invalid location', 'неверно указано место'),
        ('no archery target', 'нет мишени'),
        ('improper building', 'постройка не подходит'),
        ('activity cancelled', 'занятие отменено'),
        ('no barracks', 'нет казармы'),
        ('cannot leave site', 'не удаётся покинуть поселение'),
        ('location no longer in zone', 'место теперь за пределами зоны'),
        ('no library', 'нет библиотеки'),
        ('no item', 'нет предмета'),
        ('Chained', 'на цепи'),
        ('cannot follow order', 'не может выполнить приказ'),
        ('Caged', 'в клетке'),
        ('not in squad', 'не состоит в отряде'),
        ('no patrol route', 'нет маршрута патруля'),
        ('no reachable valid target', 'нет доступной цели'),
        ('no burrow', 'нет участка'),
        ('invalid order', 'неверный приказ'),
        ('no temple', 'нет храма'),
        ('no reachable point on route', 'все точки маршрута недоступны'),
        ('not following order', 'не выполняет приказ'),
    )
    for source, expected in causes:
        assert f('cancel_cause', '('+source+')') == expected, source
        for job in ('Squad Patrol', 'Squad Station', 'Squad Move', 'Squad Defend Burrow', 'Individual Skill Drill'):
            title = f('work_label', job)
            for raw in (job+' ('+source+')', job+' ('+expected+')', title+' ('+source+')'):
                out = f('work_label', raw)
                assert out == title+' ('+expected+')', (raw, out)
    for reason in ('No patrol route', '(no patrol route)', 'нет маршрута патруля'):
        out = f('translate_report', 'Урист, Axedwarf cancels Squad Patrol: '+reason+'.')
        assert out == ('Топорщик Урист отменяет задание «Патрулировать в составе отряда». '
                       'Нет маршрута патруля.'), out
    assert f('cancel_cause', 'Chained') == 'прикован'
    assert f('work_label', 'Weave thread into silk (dyed only)') == 'Соткать шёлк только из крашеных нитей'
    assert not f('work_label', 'Squad Patrol (custom text)')
    assert not f('work_label', 'Unlisted Order (invalid order)')


def duty_cancellations(f):
    for src, dst in (
        ('Урист, Axedwarf cancels Squad Patrol (no patrol route).',
         'Топорщик Урист отменяет задание «Патрулировать в составе отряда». Нет маршрута патруля.'),
        ('Додок, Soldier cancels Squad Station (invalid order)!',
         'Солдат Додок отменяет задание «Занять позицию с отрядом». Неверный приказ!'),
        ('Урист, Axedwarf cancels Squad Patrol (нет маршрута патруля).',
         'Топорщик Урист отменяет задание «Патрулировать в составе отряда». Нет маршрута патруля.'),
        ('You cancel Squad Move (not in squad).',
         'Вы отменяете задание «Переместиться с отрядом». Вы не состоите в отряде.'),
        ('You cancel Squad Station: Cannot follow order.',
         'Вы отменяете задание «Занять позицию с отрядом». Вы не можете выполнить приказ.'),
        ('You cancel Squad Defend Burrow (not following order).',
         'Вы отменяете задание «Защищать участок в составе отряда». Вы не выполняете приказ.'),
        ('Squad Patrol (no patrol route)', 'Патрулировать в составе отряда (нет маршрута патруля)'),
        ('Squad Move (not in squad)', 'Переместиться с отрядом (не состоит в отряде)'),
        ('Squad Station (invalid order)', 'Занять позицию с отрядом (неверный приказ)'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)
    assert not f('translate_report', 'Урист cancels Squad Station (2).')
    assert not f('translate_report', 'Урист cancels Unknown (no patrol route).')


def other_duties(f):
    # Other unit activities share these suffixes with squad orders.
    for src, dst in (
        ('Attend Parley (unreachable location)', 'Участвовать в переговорах (место недоступно)'),
        ('Attend Meeting (improper building)', 'Присутствовать на встрече (постройка не подходит)'),
        ('Conduct Meeting (activity cancelled)', 'Провести встречу (занятие отменено)'),
        ('Return Treasure (no item)', 'Вернуть сокровище (нет предмета)'),
        ('Read (no library)', 'Читать (нет библиотеки)'),
        ('Prayer (no temple)', 'Молиться (нет храма)'),
        ('Individual Combat Drill (cannot individually drill)', 'Личная боевая подготовка (нельзя тренироваться в одиночку)'),
        ('Combat Training (improper barracks)', 'Боевая подготовка (казарма не подходит)'),
        ('Individual Skill Drill (no barracks)', 'Отработать навык самостоятельно (нет казармы)'),
        ('Squad Kill List (no reachable valid target)', 'Список целей отряда (нет доступной цели)'),
        ('Squad Defend Burrow (no burrow)', 'Защищать участок в составе отряда (нет участка)'),
        ('Leave site for squad order (cannot leave site)',
         'Покинуть поселение по приказу отряда (не удаётся покинуть поселение)'),
    ):
        for shown in (src, src.split(' (')[0]+' ('+dst.split(' (')[1], dst.split(' (')[0]+' ('+src.split(' (')[1]):
            actual = f('work_label', shown)
            assert actual == dst, (shown, actual)
    assert f('work_label', 'Attend Meeting') == 'Присутствовать на встрече'
    assert f('work_label', 'Conduct Meeting') == 'Провести встречу'
    assert f('work_label', 'Attend Parley') == 'Участвовать в переговорах'
    assert f('work_label', 'Return Treasure') == 'Вернуть сокровище'
    assert f('translate_report', 'A diplomat could not complete a meeting and has left unhappy.') == (
        'Дипломат не смог завершить встречу и уехал недовольным.')


def duty_catalogue(g, f):
    # A status can follow a label that already contains parentheses. The
    # suffix must not change which of two exact translations won for the job.
    checked = 0
    for group in (b'fort_activity', b'job'):
        for raw, title in g[b'd'][group].items():
            if b'{' in raw:
                continue
            for src in (dec(raw), dec(title)):
                base = f('work_label', src)
                assert base, src
                for reason in (' (invalid location)', ' (неверно указано место)'):
                    out = f('work_label', src+reason)
                    assert out == base+' (неверно указано место)', (src, base, out)
            checked += 1
    assert checked >= 400
    assert not f('work_label', 'User Project (climb) (invalid location)')


def social_status(lua, g):
    # The same status can be printed by the past-tense event renderer or
    # by the fallback that retains the four linked segments in the present.
    def past(old, new=None, woman=False):
        result = g[b'past_career'](enc(old), enc(new) if new else None, woman)
        return dec(result) if result else None

    for role, male, female in (('гость', 'гостем', 'гостьей'), ('житель', 'жителем', 'жительницей'),
                               ('гражданин', 'гражданином', 'гражданкой'), ('посетитель', 'посетителем', 'посетительницей')):
        assert past(role) == 'перестал быть '+male, (role, past(role))
        assert past(role, woman=True) == 'перестала быть '+female, (role, past(role, woman=True))
        assert past(role, 'исполнитель', True) == 'перестала быть '+female+' и стала исполнительницей'
    assert past('артист') == 'перестал работать артистом'
    assert past('исполнитель', woman=True) == 'перестала работать исполнительницей'
    present = lua.eval(b"""function(parser,src,woman)
        local p={{link=-1},{link=1,kind=0,id=1134},{link=-1,new=src},{link=2,kind=1,id=9}}
        local j={linked_person=function() return 'Ada',woman end, linked_site=function() return nil end}
        parser(p,j)
        assert(p[2].id==1134 and p[2].link==1 and p[4].id==9 and p[4].link==2)
        return p[3].new
    end""")
    for role, woman, expected in (('guest', False, 'гостем'), ('visitor', True, 'посетительницей'),
                                  ('citizen', True, 'гражданкой'), ('resident', False, 'жителем')):
        raw = 'gave up being a '+role+' to become a performer in'
        result = dec(present(g[b'career'], enc(raw), woman))
        job = 'исполнительницей' if woman else 'исполнителем'
        assert result == 'перестаёт быть '+expected+' и становится '+job+' в поселении', (raw, result)
    print('Four social statuses, both genders, present and past, two actual professions OK')


def domestic_animals(f):
    # Recreate the labels from the actual localised raw and name table.
    # Split on LF, never on a glyph such as a biological sex marker.
    species = read(BUILD/'data/vanilla/vanilla_creatures/objects/creature_domestic.txt')
    english = {ru: src for src, ru in (line.split('\t', 1) for line in
               read(BUILD/'df-ru/adaptation/names-en.tsv').split('\n') if '\t' in line)}
    acc = {
        'DOG': ('щенка', 'щенков'), 'CAT': ('котёнка', 'котят'), 'DONKEY': ('жеребёнка', 'жеребят'),
        'HORSE': ('жеребёнка', 'жеребят'), 'COW': ('телёнка', 'телят'), 'SHEEP': ('ягнёнка', 'ягнят'),
        'PIG': ('поросёнка', 'поросят'), 'GOAT': ('козлёнка', 'козлят'), 'CAVY': ('щенка', 'щенков'),
        'WATER_BUFFALO': ('телёнка', 'телят'), 'REINDEER': ('телёнка', 'телят'), 'YAK': ('телёнка', 'телят'),
        'LLAMA': ('детёныша', 'детёнышей'), 'ALPACA': ('детёныша', 'детёнышей'),
        'RABBIT': ('крольчонка', 'крольчат'),
    }
    tested = set()
    for entry in species.split('[CREATURE:')[1:]:
        animal = entry.split(']', 1)[0]
        if animal not in acc:
            continue
        mother = entry.split('[CASTE_NAME:', 1)[1].split(':', 1)[0]
        subject = 'ослица' if animal == 'DONKEY' else mother
        child = entry.split('[GENERAL_CHILD_NAME:', 1)[1].split(']', 1)[0].split(':')
        for i, noun in enumerate(child):
            for src in (english[noun], noun):
                for parent in ('The stray '+english[mother]+' (Tame)', 'The stray '+mother+' (Tame)',
                               'The ничей '+mother+' (приручено)', 'Ничей '+mother+' (Tame)'):
                    raw = parent+' has given birth to '+('' if i else 'a ')+src+'.'
                    expected = 'Ручная '+subject+' без хозяина рожает '+acc[animal][i]+'.'
                    out = f('translate_report', raw)
                    assert out == expected, (raw, expected, out)
        tested.add(animal)
    assert tested == set(acc)
    assert f('translate_report', 'Урист, Farmer has given birth to a girl.') == 'Фермер Урист рожает девочку.'
    assert f('translate_report', 'The cat has given birth to kittens.') == 'Кошка рожает котят.'


def hatchlings(f):
    # Each tuple contains the native child plural and the egg label.
    for chicks, eggs, one, few, many, plural in (
        ('chicks', 'chicken eggs', 'цыплёнок', 'цыплёнка', 'цыплят', 'цыплята'),
        ('goslings', 'goose eggs', 'гусёнок', 'гусёнка', 'гусят', 'гусята'),
        ('ducklings', 'duck eggs', 'утёнок', 'утёнка', 'утят', 'утята'),
        ('poults', 'turkey eggs', 'индюшонок', 'индюшонка', 'индюшат', 'индюшата'),
        ('keets', 'guineahen eggs', 'цесарёнок', 'цесарёнка', 'цесарят', 'цесарята'),
        ('blue peachicks', 'blue peafowl eggs', 'павлинёнок', 'павлинёнка', 'павлинят', 'павлинята'),
    ):
        for label in ('The '+chicks, chicks.capitalize(), plural.capitalize()):
            assert f('translate_report', label+' have hatched.') == 'Вылупились '+plural+'.', label
        for n, verb, noun in ((2, 'Вылупились', few), (5, 'Вылупилось', many), (11, 'Вылупилось', many),
                              (21, 'Вылупился', one), (23, 'Вылупились', few)):
            out = f('translate_report', str(n)+' '+chicks+' have hatched!')
            assert out == f'{verb} {n} {noun}!', (chicks, n, out)
        assert f('translate_report', 'The '+eggs+' have hatched.') == 'Из яиц вылупились '+plural+'.', eggs
    assert not f('translate_report', 'The secret plans have hatched.')
    assert f('translate_report', 'Лютик has given birth to a yak calf.') == 'Лютик рожает телёнка яка.'


def growing_up(f):
    for src, dst in (
        ('The stray kitten (Tame) has grown to become a cat.',
         'Ручной котёнок без хозяина вырастает. Теперь это кошка.'),
        ('The ничей котёнок (приручено) has grown to become a кошка.',
         'Ручной котёнок без хозяина вырастает. Теперь это кошка.'),
        ('Ничей жеребёнок осла (приручено) has grown to become a осёл.',
         'Ручной жеребёнок осла без хозяина вырастает. Теперь это осёл.'),
        ('The stray poult (Tame) has grown to become a turkey hen.',
         'Ручной индюшонок без хозяина вырастает. Теперь это индейка.'),
        ('The stray baby alpaca (Tame) has grown to become an alpaca.',
         'Ручной детёныш альпаки без хозяина вырастает. Теперь это альпака.'),
        ('The stray puppy (Tame) has grown to become a dog.',
         'Ручной щенок без хозяина вырастает. Теперь это собака.'),
        ('The stray bunny (Tame) has grown to become a doe rabbit.',
         'Ручной крольчонок без хозяина вырастает. Теперь это крольчиха.'),
        ('The stray puppy (Tame) has reverted to a wild state!',
         'Ручной щенок без хозяина снова дичает!'),
        ('The dwarven baby has grown to become a dwarven child.',
         'Младенец-дварф вырастает. Теперь это ребёнок-дварф.'),
        ('Урист has grown to become a Miner.',
         'Урист вырастает. Теперь это шахтёр.'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)


def growing_catalogue(f):
    # Russian and English variants retain the same child and adult species.
    names = {ru: src for src, ru in (line.split('\t', 1) for line in
             read(BUILD/'df-ru/adaptation/names-en.tsv').split('\n') if '\t' in line)}
    raw = read(BUILD/'data/vanilla/vanilla_creatures/objects/creature_domestic.txt')
    tested = 0
    for entry in raw.split('[CREATURE:')[1:]:
        if '[GENERAL_CHILD_NAME:' not in entry:
            continue
        child = entry.split('[GENERAL_CHILD_NAME:', 1)[1].split(':', 1)[0]
        adult = entry.split('[CASTE_NAME:', 1)[1].split(':', 1)[0]
        expected = 'Ручной '+child+' без хозяина вырастает. Теперь это '+adult+'.'
        for who, kind in (('The stray '+names[child]+' (Tame)', names[adult]),
                          ('The ничей '+child+' (приручено)', adult)):
            src = who+' has grown to become a '+kind+'.'
            out = f('translate_report', src)
            assert out == expected, (src, out)
        tested += 1
    assert tested == 22


def animal_training(f):
    for src, dst in (
        ('The stray dog (Tame) has forgotten its training!',
         'Ручная собака без хозяина забывает всё, чему её учили!'),
        ('Ничей кошка (приручено) has forgotten its training!',
         'Ручная кошка без хозяина забывает всё, чему её учили!'),
        ('The horse has forgotten its training!', 'Лошадь забывает всё, чему её учили!'),
        ('The stray kitten (Tame) has forgotten its training!',
         'Ручной котёнок без хозяина забывает всё, чему его учили!'),
        ('The stray pig (Tame) has forgotten her training!',
         'Ручная свинья без хозяина забывает всё, чему её учили!'),
        ('Ничей щенок (приручено) has reverted to a wild state!',
         'Ручной щенок без хозяина снова дичает!'),
        ('Ничей утёнок (приручено) has forgotten its training!',
         'Ручной утёнок без хозяина забывает всё, чему его учили!'),
        ('The stray goat (Tame) has reverted to a wild state!',
         'Ручная коза без хозяина снова дичает!'),
        ('Урист has forgotten his training!', 'Урист забывает всё, чему его учили!'),
        ('Ниш has forgotten her training!', 'Ниш забывает всё, чему её учили!'),
    ):
        out = f('translate_report', src)
        assert out == dst, (src, out)


def battle_sides(replay):
    # Each source already contains Cyrillic, including the untranslated case
    # after "сражается в". A company remains before the site in the link vector.
    for world, page, index, want in (
        (1, 132, 2, 'Бер Мерзоливов участвует в сражении «Натиск Сожжения», нападая на поселение «Дубовое Дерево».'),
        (1, 134, 2, 'Ату Кольцененавидова участвует в сражении «Штурм Опасностей», нападая на поселение «Красновато-Бурая Скала».'),
        (1, 170, 8, 'Конибо Резораковинов участвует в сражении «Изрешечённый Штурм», защищая поселение «Ясные Шквалы».'),
        (1, 450, 7, 'Кусит Деворысова по найму участвует в сражении «Осада Шрамов», нападая на поселение «Приглушённый Дворец».'),
        (3, 1104, 10, 'Онаф Зубовладов по найму участвует в сражении «Нападение Пекл», защищая поселение «Творцецерковь».'),
        (4, 1430, 11, 'Каттен Сферобаюова по найму в составе отряда «Ненависть Надежды» участвует в сражении «Лютый Штурм», нападая на поселение «Соблазномерц».'),
        (4, 1256, 12, 'Ровод Греборажева по найму в составе отряда «Вольный Зов» участвует в сражении «Расплавленный Штурм», защищая поселение «Изумодамба».'),
    ):
        line = replay(world, 'lex1p'+str(page))[index]
        assert line.endswith(want), line


def study_destinations(replay):
    # A site gloss can be feminine, plural or indeclinable. Retain the gloss
    # in quotation marks when no live journal supplies a locative form.
    for world, page, index, tail in (
        (1, 695, 3, 'Фима Ходоклыков переезжает учиться в поселение «Тюленеакула», чтобы быть рядом с наставником.'),
        (1, 380, 13, 'Атифи Почтенногадюков переезжает учиться в поселение «Стоекальмар», чтобы быть рядом с наставником.'),
        (4, 1337, 9, 'Ририли Флейтоскользова переезжает в поселение «Сырокрас», чтобы заняться наукой.'),
    ):
        line = replay(world, 'lex1p'+str(page))[index]
        assert line.endswith(tail), line


def wounded_figures(replay):
    # The first link is the wounded figure. The attacker follows the body
    # part. A line break before the verb used to reverse the apparent roles.
    for world, page, index, fragment in (
        (1, 100, 10, 'кобольду по имени Стлибибипугин раздробляет рот Горбе Призракокостова.'),
        (1, 1, 6, 'человеку по имени Окда Лагерерядов разрывает левую голень Вийи Комолохмотьова'),
        (1, 0, 8, 'гоблину по имени Стозу Ненавистозлонравиова отрывает левую голень Гелу Зимодолов'),
        (1, 118, 15, 'Мебзут Нравственноводовой раздробил верхний передний зуб забытый зверь Булифо'),
        (1, 51, 16, 'дварфу по имени Мебзут Нравственноводова раздробляет четвёртый палец на левой руке Булифо'),
        (3, 95, 78, 'кобольду по имени Слагафашрогер раздробляет первый палец на правой ноге Наза'),
        (3, 104, 34, 'человеку по имени Арта Смертевершева отрывает второй палец на правой руке Слабые Тени'),
        (1, 143, 4, 'Срубушрайрбер получает травму. Левую голень раздробляет лунный ужас Ибрук'),
    ):
        line = replay(world, 'lex1p'+str(page))[index]
        assert fragment in line, line


def ambushes(replay):
    for world, page, index, tail in (
        (1, 105, 6, 'дварф Феб Пажебрызов нападает из засады. Цель — Акон Беспросветные Склепы.'),
        (1, 314, 22, 'гоблин Оста Полосковоров нападает из засады. Цель — Анлар Молвокопова — Наибольшая Лощина.'),
        (3, 1748, 5, 'Ибон Святосклепов застаёт врасплох человека-некроманта по имени Тохвот Правостоев.'),
        (3, 1846, 4, 'Атир Валоплесков застаёт врасплох гоблина по имени Ксуспгас Злоставова.'),
        (3, 300, 12, 'Эпо Гребопевов загоняет в угол гоблина по имени Нгерксунг Безднокошмарова.'),
        (3, 421, 10, 'человек Эпо Гребопевов загоняет в угол Нгерксунг Безднокошмарову.'),
    ):
        line = replay(world, 'lex1p'+str(page))[index]
        assert line.endswith(tail), line


def apprentice_requests(replay):
    for page, index, phrase in (
        ('lex1p174', 12, 'Титу Полоскочетов просится в ученики, но Фима Оскалотундров в поселении «Стоекальмар» отказывает, предпочитая работать в одиночку.'),
        ('lex1p175', 13, 'Сареве Усолесова просится в ученики, но Амане Водопризракова в поселении «Стоекальмар» отказывает, поскольку Йараре Папоротникодюймов ревнует.'),
        ('lex2p74', 35, 'эльф Сареве Усолесова просится в ученики, но эльф Амане Водопризракова в поселении «Стоекальмар» отказывает, поскольку эльф Йараре Папоротникодюймов ревнует.'),
    ):
        line = replay(1, page)[index]
        assert line.endswith(phrase), line


def old_rituals(replay):
    # These are four views of each event, including the artefact page.
    for stem, index, detail in (
        ('lex1p28', 1, 'обезьяноподобному громиле по имени Канавоборов — Пепел Сумерек'),
        ('lex1p75', 7, 'существу по имени Канавоборов — Пепел Сумерек'),
        ('lex2p9', 2, 'обезьяноподобному громиле по имени Канавоборов — Пепел Сумерек'),
        ('lex4p0', 4, 'обезьяноподобному громиле по имени Канавоборов — Пепел Сумерек'),
    ):
        line = replay('tryBook5', stem)[index]
        assert line == ('В 1 году Мингтут по прихоти помогает '+detail+
                        ' навсегда обосноваться в мире живых. Обряд проходит в поселении «Искоупыри». '
                        'В нём используют «Паукогроз — Соревновательное Погребение».'), line
    for stem, index in (('lex1p28', 2), ('lex1p95', 7), ('lex2p10', 2), ('lex4p1', 4)):
        line = replay('tryBook5', stem)[index]
        subject = 'существу' if stem == 'lex1p95' else 'хамелеоноподобному чудищу'
        assert line == ('В 1 году Мингтут помогает '+subject+' по имени Собус Ученоаббатствова — Беспощадный '
                        'навсегда обосноваться в мире живых, чтобы умножить число жертв. '
                        'Обряд проходит в поселении «Отзывчивые Состязания». В нём используют «Чуморазвлечения».'), line


def old_betrothals(replay):
    for stem, index in (('lex1p179', 4), ('lex1p22', 21)):
        line = replay('tryBook5', stem)[index]
        assert line == ('В середине весны 5 года Рупола Соболепылова превращает Ингиша Ключекрасова '
                        'из дварфа в суженого теневой огрицы.'), line


def old_artifact_name(replay):
    for page, index, giver, foe in (
        ('lex1p199', 21, 'Мато Беспощаднодубов', 'дварфа по имени Тобул Бастионокинжалов'),
        ('lex1p263', 8, 'гоблин Мато Беспощаднодубов', 'Тобула Бастионокинжалова'),
        ('lex3p0', 2, 'гоблин Мато Беспощаднодубов', 'дварфа по имени Тобул Бастионокинжалов'),
        ('lex9p1', 37, 'гоблин Мато Беспощаднодубов', 'дварфа по имени Тобул Бастионокинжалов'),
    ):
        line = replay('tryBook5', page)[index]
        assert line == ('В середине весны 29 года артефакт получает имя «Оплотокоготь — Торговля Тревог». '
                        'Так его называет '+giver+', победив '+foe+'.'), line


def old_eras(replay):
    # A linked introduction names either one or two powers. The older
    # plural verb cannot be carried across when there is a single link.
    dual = replay('tryBook5', 'lex9p0')[0]
    assert dual == ('Эпоха руха и титана холмов — время, когда в мире оставались лишь две великие силы — '
                    'рух Сленши Щетинооров — Сильное Дерево и титан холмов Озосм Родоскачоков — Туман Градобоя.'), dual
    solo = replay('tryBook5', 'lex9p1')[0]
    assert solo == ('Эпоха Сленши — время, когда в мире оставалась лишь одна великая сила — '
                    'рух Сленши Щетинооров — Сильное Дерево.'), solo


def partial_studies(replay):
    # A previous formatter treated a figure link as a community and the
    # English word "study" as a quoted destination. The linked site is
    # already in the prepositional case in these rows.
    for page, index, line in (
        (1004, 13, 'В середине весны 51 года Лико Изумрудоуздов переезжает, чтобы учиться в Рубежемире рядом с наставником.'),
        (1004, 18, 'Поздней весной 58 года Лико Изумрудоуздов переезжает, чтобы учиться в Потрясённой Приманке рядом с наставником.'),
        (1058, 18, 'Ранней осенью 58 года Инефа Призракокактусова переезжает, чтобы учиться в Грезящей Коже рядом с наставником.'),
        (1017, 9, 'Ранним летом 46 года Бусбел Страсточистов переезжает, чтобы учиться в Подсмотренных Ларях рядом с наставником.'),
    ):
        out = replay('tryWorldBook8', 'lex1p'+str(page))[index]
        assert out == line, out
    for page, index, destination in ((380, 13, 'Стоекальмар'), (695, 3, 'Тюленеакулу')):
        out = replay('tryWorldBook2', 'lex1p'+str(page))[index]
        assert out.endswith('переезжает учиться в '+destination+', чтобы быть рядом с наставником.'), out


def padded_possessives(replay):
    # Empty word slots after the linked possessive must not prevent
    # recognition of the same event in the partly translated capture.
    original = replay(1, 'lex2p74')[35]
    mixed = replay('tryWorldBook2', 'lex2p74')[35]
    assert mixed == original, mixed
    assert mixed.endswith('поскольку эльф Йараре Папоротникодюймов ревнует.')


def partial_writing(replay):
    # A previous formatter sometimes put the prepositional ending outside
    # the site link. A fully inflected name must not receive it twice.
    for person, index, phrase in (
        (168, 3, 'пишет сочинение «Страхи и единственный корень» в поселении «Тюленеакула», '
                 'чтобы прославить божество по имени Айе Прерия Орлов. Этому предшествовала молитва божеству по имени Айе Прерия Орлов.'),
        (168, 2, 'пишет сочинение «Перед нами — невежество» в поселении «Тюленеакула», чтобы прославить божество по имени Айе Прерия Орлов.'),
        (168, 7, 'пишет сочинение «Скандальный воздух» в поселении «Лесопоэмы», чтобы прославить божество по имени Айе Прерия Орлов.'),
        (152, 1, 'в Империях Опаляет, чтобы прославить божество по имени Эпо.'),
        (221, 1, 'в Радостном Аромате, чтобы прославить божество по имени Мятная Лесная Долинка Рождений. '
                 'Этому предшествовала молитва божеству по имени Мятная Лесная Долинка Рождений.'),
        (271, 2, 'в поселении «Достойнощит», чтобы прославить божество по имени Атор Влияние Соперничества. '
                 'Этому предшествовал сон о божестве по имени Атор Влияние Соперничества.'),
    ):
        out = replay('tryWorldBook2', 'lex1p'+str(person))[index]
        assert out.endswith(phrase), out


def partial_memorials(replay):
    for folder, page, index, phrase in (
        ('tryWorldBook2', 193, 10, 'Прорезанные Ужасы насадили тела Узол Паропещеровой и других погибших на ореховые пики в Приглушённом Дворце.'),
        ('tryWorldBook2', 275, 18, 'Главный Клещ зверски изуродовал тела Кадола Лёгкопотолокова и других погибших в Почтённой Скале.'),
        ('tryBook1', 0, 5, 'Искусственный Бич вмуровал тела Думат Потолкоражевой и других погибших в жуткую скульптуру в Тихокирке.'),
    ):
        line = replay(folder, 'lex1p'+str(page))[index]
        assert line.endswith(phrase), line


def partial_festivals(replay):
    for folder, page, index, tail in (
        ('tryBook1', 'lex1p330', 26, 'на празднике «Творческое Празднество». Число участников — 9. Среди них — '
         'Канавоборов — Пепел Сумерек. Победитель — гоблин Усбу Обморокрадова.'),
        ('tryBook4', 'lex1p329', 3, 'на празднике «Творческое Празднество». Число участников — 10. Среди них — '
         'Оснун Вороговоров. Победитель — Стосбуб Оборотнемолвов.'),
        ('tryWorldBook2', 'lex1p244', 11, 'устроили состязание по исполнению произведения «Мальвовые Роскоши» в поселении '
         '«Особнякофлаг» на празднике «Нескончаемое Празднество». Число участников — 5. Среди них — '
         'Куенир Обыденостранов. Победитель — Куенир Обыденостранов.'),
        ('tryWorldBook2', 'lex2p32', 17, 'Число участников — 5. Победитель — человек Куенир Обыденостранов.'),
        ('tryWorldBook2', 'lex2p32', 21, 'устроили гладиаторские бои в Особнякофлаге на празднике «Нескончаемое Празднество».'),
    ):
        line = replay(folder, page)[index]
        assert line.endswith(tail) and not re.search('[a-zA-Z]', line), line


def partial_deaths(replay):
    for folder, page, index, phrase in (
        ('tryWorldBook8', 'lex1p1763', 1, 'Киб Скободорогову топит гоблин Озуд Прериеоклеветаннова в Руслосыпе.'),
        ('tryWorldBook8', 'lex1p558', 18, 'Ино Кошкотварова топит эльф Билало Сферопламова в Швабробогатом.'),
        ('tryWorldBook8', 'lex2p91', 51, 'дварфа по имени Киб Скободорогова топит гоблин Озуд Прериеоклеветаннова в Руслосыпе.'),
        ('tryBook1', 'lex1p330', 12, 'Канавоборов — Пепел Сумерек застреливает дварфа по имени Тобул Маслодивова в поселении «Тихокирка».'),
    ):
        out = replay(folder, page)[index]
        assert out.endswith(phrase), out


def partial_family(replay):
    # A year was once translated as a place of origin ending in -а.
    # Both parents and both links must be identical to the original page.
    for stem, child in (('lex1p328', 'Она единственная дочь'), ('lex1p330', 'Он младший сын')):
        line = replay('tryBook4', stem)[0]
        assert line == replay('tryBook5', stem)[0], line
        assert 'Год рождения — 26. '+child+' в семье.' in line


def partial_deities(replay):
    for folder, page, figure, appearance in (
        ('tryWorldBook2', 108, 'Раш', 'в виде разлагающегося тела дварфа мужского пола. Этот образ связывали со смертью.'),
        ('tryWorldBook2', 235, 'Мертвецы Кости', 'в виде разлагающегося тела человека мужского пола. Этот образ связывали со смертью.'),
        ('tryWorldBook2', 179, 'Касбен', 'в виде разлагающегося тела человека-толстошлемника мужского пола. '
         'Этот образ связывали с рыбалкой, рыбой, водой и смертью.'),
        ('tryBook4', 50, 'Каккаст', 'в облике человека мужского пола. Этот образ связывали с ложью.'),
    ):
        out = replay(folder, 'lex1p'+str(page))[0]
        assert out.endswith('Божество по имени '+figure+' чаще всего изображали '+appearance), out


def unnamed_scrolls(replay):
    for index, skin in ((1440, 'человека-броненосца'), (96, 'тапира')):
        opening = replay('classicBooks1', 'lex4p'+str(index))[0]
        assert opening == 'Это легендарный пергаментный свиток из кожи '+skin+'.', opening
    titled = replay('classicBooks1', 'lex4p132')[0]
    assert titled.endswith('— легендарный кодекс в переплёте из морганита.'), titled


def library_rituals(replay):
    for folder, page, title in (
        ('classicBooks1', 10, 'Смертефантомы — Могила Урн'),
        ('classicBooks1', 26, 'Предначертанные черепа'),
        ('classicRef2', 13, 'Мёртвый череп'),
        ('classicRef3', 107, 'Судьба Погребений'),
        ('classicRef4', 10, 'Судьбочерепа — Пепел Фантомов'),
    ):
        line = replay(folder, 'lex4p'+str(page))[5]
        assert line.endswith('постигает тайны жизни и смерти из текста на артефакте «'+title+'».'), line
    line = replay('classicRef4', 'lex4p1')[4]
    assert line == ('В 1 году Мед Трюконенавидова помогает ящероподобному демону по имени Эмеро Богом Забытое Зло Порч '
                    'навсегда обосноваться в мире живых после долгих размышлений о природе ревности. '
                    'Обряд проходит в поселении «Покровокрапинки». В нём используют «Соблазнитель Яда».'), line


def library_symbols(replay):
    office = replay('classicRef2', 'lex4p15')[12]
    assert office.endswith('становится знаком должности «граф» в поселении «Оловянная Сила». '
                           'Такое решение принимает сообщество «Восточные Кирки».'), office
    for folder, page, index, settlement, figure in (
        ('classicBooks1', 26, 14, 'Рекопесни', 'эльф Дипане Градограбова'),
        ('classicRef4', 4, 17, 'Стоешестерни', 'дварф Кивиш Муштрозлатова'),
    ):
        line = replay(folder, 'lex4p'+str(page))[index]
        assert line.endswith('при втором завоевании поселения «'+settlement+'» забирает '+figure+' в качестве трофея.'), line


def library_thefts(replay):
    # A theft can repeat the title and site inside its event name. Retain
    # the distinct links to the object, origin, thief and destination.
    for folder, page, index, fragment in (
        ('classicBooks1', 6, 7, '«Урна Склепов» похищают из поселения «Обителешайки». Похититель — кобольд Блеерис. '
         'Добычу уносят в местность «Толкоглубина — Лощина Блоков».'),
        ('classicRef2', 53, 7, '«Урны Пыли» похищают из здания «Механический Лимон» в поселении «Флаг Приручает». '
         'Похититель — кобольд Блеерис. Добычу уносят в местность «Толкоглубина — Лощина Блоков».'),
        ('classicRef3', 5, 7, 'похищают во время набега на поселение «Выдолбленная Печать». Похититель — '
         'дракон Факи Златовсполохов — Усыпанное Каменьями Сокровище. Добычу уносят в местность «Мрак Льна».'),
        ('classicRef5', 23, 10, '«Смертомор» похищают из поселения «Молототруды». Похититель — кобольд Тронкус. '
         'Добычу уносят в местность «Толкоглубина — Лощина Блоков».'),
        ('classicRef5', 4, 11, 'похищают из поселения «Замученный Кузнец». Похититель — кобольд Сиклалбин. '
         'Добычу уносят в местность «Воспарившие Полумраки — Костяная Шахта».'),
        ('classicRef6', 19, 16, 'похищают во время восьмого набега на поселение «Руслопозабавленный». '
         'Похититель — эттин Ата Пажевладова — Прославленные Учёные. Добычу уносят в местность «Прошёптанный Ад».'),
    ):
        out = replay(folder, 'lex4p'+str(page))[index]
        assert out.endswith(fragment), out


def library_settling(replay):
    # Landing in a region and moving to a settlement use different targets.
    for folder, page, words in (
        ('classicBooks1', 1788, 'как поздней осенью 219 года дварф-некромант Тобул Зеркалокопейщиков '
         'обосновывается в поселении «Посохоклещи». Текст откровенно'),
        ('classicBooks1', 1935, 'как в 218 году горлак Уки Сверлотревожева обосновывается в краю «Заколдованные Острия».'),
        ('classicBooks1', 235, 'как в середине лета 113 года дварф Киб Подвалоударова обосновывается в поселении «Скользкомят».'),
        ('classicBooks1', 1612, 'Число глав — 7. Глава 1. Ранней весной 192 года дварф Момуз Стреломертвецева '
         'обосновывается в поселении «Маслоразожжённый». Глава 2. Ранней весной 192 года дварф Менг Оградохватова '
         'обосновывается в поселении «Маслоразожжённый». Глава 3. В 196 году'),
        ('classicBooks1', 894, 'чтобы быть рядом с наставником. Глава 7. Поздней зимой 185 года гоблин Кутсмоб Клеветополова '
         'обосновывается в поселении «Скованная Ненависть».'),
        ('classicRef3', 17, 'Число глав — 9. Глава 1. В 5 году гоблин Снамоз Знаменопаукова '
         'обосновывается в поселении «Чудовище Ведёт». Глава 2. В 5 году гоблин Бакс Урокогрозова '
         'обосновывается в поселении «Чудовище Ведёт». Глава 3. В 5 году гоблин Ксуспгас Ладонекрадова '
         'обосновывается в поселении «Чудовище Ведёт». Глава 4. В 6 году'),
        ('classicRef6', 823, 'в 120 году женщина-слон Бунгек Зноедова обосновывается в краю «Радостные Прерии».'),
    ):
        out = replay(folder, 'lex4p'+str(page))[2]
        assert words in out, out


def register_library(lua, g, which):
    from test_saved_books import CASES
    from test_subjects import populate, records, name
    from test_parchment import inputs, REFS

    save, folder, count = CASES[which]
    g[b'clear_subjects']()
    populate(lua, g, save)
    # Creature materials use the patron's historical figure id from the
    # original save. Keep the two sets of subject records paired by folder.
    source = next(k for k, ref in REFS.items() if ref == folder)
    patrons = {r[1]: r for r in records(source) if r[0] == 'hf'}
    for row in inputs(folder):
        match = re.search(r'CREATURE_MAT:HF(\d+)[ _]DIVINE_', row[7])
        if match:
            a = patrons[match[1]]
            g[b'register_subject'](b'hf', name(lua, a), enc(a[3]), enc(a[2]), int(a[8]), True)
    return folder, count


def libraries(lua, g, tr):
    counts = {
        1: (9777, 17884, 7929), 2: (6334, 11376, 5138), 3: (5272, 9373, 4267),
        4: (759, 1360, 627), 5: (16171, 35103, 13130), 6: (12368, 22155, 9903),
    }
    try:
        for which, totals in counts.items():
            folder, count = register_library(lua, g, which)
            replay = legend_replay(lua, tr)
            if which == 4:
                for paragraph in replay(folder, 'lex4p131')[:2]:
                    assert 'пергаментный свиток из кожи вестника Банспоатак' in paragraph, paragraph
            recorded_pages(replay, archive=folder, expected=(count, *totals))
            if which == 2:
                recorded_pages(replay, archive='classicLex2', expected=(1298, 6334, 11376, 353))
            if which == 5:
                recorded_pages(replay, archive='classicF1', expected=(3051, 16171, 35103, 1164))
    finally:
        g[b'clear_subjects']()


def annotated_titles(lua, g, tr):
    # Rebuild the annotated titles under their own world's subject index.
    try:
        folder, _ = register_library(lua, g, 1)
        replay = legend_replay(lua, tr)
        for page, title in (
            (1177, 'пишет сочинение «И оно пело: "Труба!"» в поселении'),
            (1212, 'пишет сочинение «Введение в поселение "Птицепроклятие"» в поселении'),
            (1552, 'пишет сочинение «Дайте мне сообщество "Орден Леопардов"» в поселении'),
            (1715, 'текст «Ждать ли миру спасения от поселения "Посохоклещи"?». Жанр'),
        ):
            out = replay(folder, 'lex4p'+str(page))[2]
            assert title in out, out
    finally:
        g[b'clear_subjects']()


def quoted_artifacts(replay):
    for folder, page, index, line in (
        ('classicRef5', 1029, 5, 'снимает копию с оригинала «Время, Отданное Теме "Световой День"» из здания'),
        ('classicRef6', 1857, 2, 'артефакт «Время, Отданное Теме "Городок"» в поселении'),
    ):
        out = replay(folder, 'lex4p'+str(page))[index]
        assert line.lower() in out.lower(), out


def old_book_topics(replay):
    # The first capture already has the date and author in Russian.
    # The second is the same page before the old renderer padded its words.
    for saved, source, pages in (
        ('classicF1', 'classicRef5', (1182, 2203, 368, 376, 665, 713, 773)),
        ('classicLex2', 'classicRef2', (1184, 504)),
    ):
        for index in pages:
            page = 'lex4p'+str(index)
            before, after = replay(source, page)[2], replay(saved, page)[2]
            expected = before[before.index('В произведении рассказано, как '):].split('. Текст')[0].split('. Проза')[0]
            assert expected in after, (page, expected, after)


def quoted_covers(replay):
    # Already quoted covers also recur in creation, custody and office records.
    for index, title in (
        (1052, 'Исследование леса'), (1103, 'Исследование приливов и Солнца'),
        (1153, 'Запись о пищевом поведении'), (301, 'Исследование деревьев'),
        (294, 'Подношение дереву'), (905, 'Курс по движению Солнца'),
    ):
        page = replay('classicLex2', 'lex4p'+str(index))
        assert page[0].startswith('«'+title+'» — '), page[0]
        assert not any(re.search('[a-zA-Z]', text) for text in page), page
        assert sum('«'+title+'»' in text for text in page) >= 3, page


def old_mixed_covers(lua, g, tr):
    # Verify both the cover and every later mention of the same book
    # against the corresponding playLibrary110Q2 recording.
    try:
        register_library(lua, g, 2)
        replay = legend_replay(lua, tr)
        for page in (1113, 1199, 327, 329, 392, 424, 426, 460, 472, 552, 56, 633, 731, 755, 758, 839, 1136, 855):
            stem = 'lex4p'+str(page)
            live = Page(W/'screens'/'playLibrary110Q2'/(stem+'.txt')).paras[2].full[0]
            title = re.search('«([^«»]+)»', live)[0]
            if page == 472:
                assert title == '«Скромное подношение мерной рейке»'
                title = '«Скромное подношение геодезической рейке»'
            rows = replay('classicLex2', stem)
            assert rows[0].startswith(title+' — '), (page, title, rows[0])
            assert title in rows[2], (page, title, rows[2])
            assert title in rows[3], (page, title, rows[3])
            assert not any(re.search('[a-zA-Z]', text) for text in rows), (page, rows)
    finally:
        g[b'clear_subjects']()


def old_chapters(replay):
    chapter = replay('classicF1', 'lex4p2015')[2]
    assert chapter.endswith('Глава 4. В 50 году здание «Тактическое Воспламенение» заменяют зданием «Замок Скромности» '
                            'в поселении «Редкодув». Работы ведёт группа «Общество Везения» из сообщества «Империя Соратников».'), chapter
    ambush = replay('classicF1', 'lex4p486')[2]
    assert 'Вуток Вспышкокиркова загоняет в угол' in ambush and 'Оддом Переливоклещиова.' in ambush, ambush
    goal = replay('classicLex2', 'lex4p1010')[2]
    assert goal.endswith('В произведении одна глава. В середине весны 160 года дварф Эрит Порталокропова '
                         'переезжает учиться в поселение «Ученопланка», чтобы заняться наукой.'), goal


def old_lineage(replay):
    # The same creature has an inflected origin in the event and blank
    # layout words after the final comma in the linked life dates.
    sword = replay('classicTown2', 'lex3p8')
    assert 'сражает творение Асмела Арструк Паукотягов в Полях Полировки.' in sword[26], sword[26]
    assert sword[47] == 'Арструк Паукотягов, творение Асмела, род. 79 ум. 97', sword[47]


def risen_figures(replay):
    for index, n, new_form, place in (
        (1003, 7, 'мрачный мясник', 'краю «Зазубренная Пустыня»'),
        (10768, 20, 'мрачный мясник', 'поселении «Океанохват»'),
        (10456, 12, 'могильный вурдалак', 'краю «Обжигающая Дюна»'),
        (11095, 43, 'охотник из склепа', 'поселении «Ласковыпитый»'),
    ):
        text = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert 'возвращает из мира мёртвых' in text, text
        assert text.endswith(f'Новый облик — {new_form}. Это произошло в {place}.'), text
    assert replay('classicPeople1', 'lex1p1003')[7].startswith(
        'В середине весны 168 года Зуттана Схваткофолиантова возвращает из мира мёртвых дварф-некромант Асен Копьевлажева.')


def register_town(lua, g):
    from test_subjects import records, name
    register_library(lua, g, 1)
    # This sculpted figure is absent from the book title vocabulary.
    subject = next(r for r in records(52) if r[:2] == ['hf', '6340'])
    assert subject[3] == 'Tumwist Boldbreaches'
    g[b'register_subject'](b'hf', name(lua, subject), enc(subject[3]), enc(subject[2]), int(subject[8]))


def old_towns(lua, g, tr):
    try:
        register_town(lua, g)
        replay = legend_replay(lua, tr)
        for page, index, phrase in (
            (145, 657, '«Вскрытое Железо. Новый подход»'),
            (281, 19, '«Правда о поселении "Проглоченный Полумрак"»'),
            (292, 9, '. Полное руководство» в Ларцесовете.'),
            (79, 115, '«Киб Ушатабод. Полное руководство»'),
        ):
            text = replay('classicTown2', 'lex2p'+str(page))[index]
            assert phrase in text, text
        for line in replay('classicTown2', 'lex3p62')[:2]:
            assert 'аргиллитовая статуэтка с изображением персонажа по имени Тумвист Рингостси.' in line, line
        recorded_pages(replay, archive='classicTown1', expected=(1854, 220670, 542855, 220418))
        recorded_pages(replay, archive='classicTown2', expected=(1854, 220670, 542855, 2507))
        recorded_pages(replay, archive='classicTown3', expected=(1854, 220670, 542855, 352))
    finally:
        g[b'clear_subjects']()


def quoted_societies(replay):
    for stem, index in (('lex2p34', 1018), ('lex7p24', 891)):
        event = replay('classicTown2', stem)[index]
        assert 'на посту связного с поселением в сообществе «Восточные Кирки».' in event, event
        assert '««' not in event and '»»' not in event, event


def archived_blackmail(replay):
    for stem, index in (('lex2p34', 1018), ('lex7p24', 891)):
        event = replay('classicTown2', stem)[index]
        assert event.endswith('относится с уважением к дварфу-некроманту по имени Тоб Санустобул и соглашается.'), event
        assert 'вовлекает в заговор товарища по спорту' in event, event
    assert 'дварфа по имени Урист Уббуладаг, чтобы найти в Оловянной Силе' in replay('classicTown2', 'lex7p24')[891]


def risen_biographies(replay):
    for index, phrase in (
        (1003, 'Зуттан Схваткофолиантов — мрачный мясник-дварф. Год рождения — 29. Он третий сын в семье. Его родители — Теккуд Кольценырокова и Киб Гребосказов.'),
        (10768, 'Рег Толпохлестова — мрачный мясник-дварф. Год рождения — 148. Она младшая дочь в семье. Её родители — Инод Комнатоалмазова и Олин Группоколесов.'),
        (12187, 'Зон Перчаткопарова — больной вурдалак-дварф. Год рождения — 156. Она младшая дочь в семье.'),
        (12975, 'Думед Дверелодыжков — мрачный мясник-дварф. Год рождения — 104. Его родители неизвестны.'),
        (14026, 'Нгахен Мечтоигрова — мрачный мясник-человек. Год рождения — 150. Её родители неизвестны.'),
        (1077, 'Тилу Солнцетанецев — мрачный мясник-эльф. Он — один из первых в своём роде.'),
        (11369, 'Асти Схваткосогнутов — дварф-некромант. Год рождения — 152. Он пятый сын в семье.'),
        (11536, 'Зурко Охрокотловинов — могильный вурдалак-человек. Год рождения — 153. Он единственный сын в семье.'),
    ):
        out = replay('classicPeople1', 'lex1p'+str(index))[0]
        assert out.startswith(phrase), out


def changes_of_form(replay):
    for index, n, outcome in (
        (10952, 46, 'гоблина по имени Стозу Демоноловова в кулака ночи'),
        (10456, 7, 'дварфа по имени Кадол Маслоторгов в око Сенама'),
        (10239, 40, 'эльфа по имени Гика Береготрясинова в супругу ночного громилы'),
        (1135, 18, 'эльфа по имени Лебейу Лоскокрестов — Пещерная Муть в мужа сумеречного ужаса'),
        (11493, 20, 'дварфа по имени Додок Кистечертова в воина ночи'),
        (1699, 47, 'эльфа по имени Пево Безумнопапоротникова — Хватка Плача в длань ночи'),
        (10414, 11, 'человека по имени Усбу Шлемоворов в ошибку ночи'),
        (3633, 20, 'дварфа по имени Олон Речекопьёова в длань ночи'),
        (10228, 20, 'дварфа по имени Шораст Звереорудиов в мужа лунной женщины'),
    ):
        out = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert out.endswith('превращает '+outcome+'.'), out


def grisly_mounds(replay):
    for index, n, who in (
        (10084, 15, 'Кимена Кружевопыхова'),
        (10185, 16, 'Серид Трансоконовой'),
        (10354, 26, 'Гострима Трясинодикарова'),
    ):
        text = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert text == ('В середине осени 177 года тело '+who+' и тела других погибших складывают в страшную груду '
                       'члены сообщества «Позолоченная Чума» в поселении «Мазескорпионы».'), text


def collective_journeys(replay):
    for index, n, first, last, actor in (
        (10038, 23, 'Призванные Демоны', 'Пучкочудовища', 'Поздней зимой 222 года Оснун Жимоложев'),
        (10148, 32, 'Пучкочудовища', 'Кузнезна', 'В середине лета 248 года Золак Кошмароровова'),
        (10450, 23, 'Красомех', 'Сечамешок', 'Поздним летом 174 года Лурит Дождедавов'),
    ):
        page = replay('classicPeople1', 'lex1p'+str(index))
        assert page[n] == actor+' и другие отправились в поселение «'+first+'».', page[n]
        home = page[26 if index == 10038 else n+1]
        assert home == actor+' и другие вернулись в поселение «'+last+'».', home


def new_governments(replay):
    for index, n, expected in (
        (10717, 9, 'Ранним летом 185 года сообщество «Орехи Ремесла» победило сообщество «Бронзовые Воски» '
         'и назначило Мифаву Крабогибову главой поселения «Самоцвет Сливает». Новое правительство получило название «Решающий Грот».'),
        (11084, 11, 'В середине осени 177 года сообщество «Позолоченная Чума» победило сообщество «Весёлые Перчатки» '
         'и назначило Золак Кошмародуову главой поселения «Мазескорпионы». Новое правительство получило название «Варварство Вступлений».'),
        (3067, 47, 'В середине лета 113 года сообщество «Народы Влияния» победило группу «Группа Требования» из сообщества '
         '«Гармоничные Царства» и назначило Рулака Грубообожева главой поселения «Губкопояса». '
         'Новое правительство получило название «Коалиция Смертных».'),
    ):
        text = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert text == expected, text


def incorporation(replay):
    events = replay('classicPeople1', 'lex1p14764')
    assert events[8] == ('Ранним летом 178 года сообщество «Ад Озёр» начинает действовать по указанию сообщества '
                         '«Искушённый Ужас» под руководством Достнгосп Гоготоподземельовой.'), events[8]
    assert events[9] == ('В середине лета 178 года сообщество «Ад Озёр» полностью входит в состав сообщества '
                         '«Искушённый Ужас» под руководством Достнгосп Гоготоподземельовой.'), events[9]
    assert '«Кошмар Яда» начинает действовать по указанию' in events[12], events[12]
    assert '«Кошмар Яда» полностью входит в состав' in events[19], events[19]


def bare_casualties(replay):
    # No weapon or place link. Passive sentences start at the victim.
    for index, n, expected in (
        (10285, 43, 'В 168 году Низвергнутая Верёвка — Механический сражает эльфа по имени Куите Рогомастеров.'),
        (11128, 80, 'В 170 году Мечтательные Машины — Цепи Посрамления сражает дварфа по имени Локум Древотрудова.'),
        (10521, 11, 'В 169 году Итон Завододосков погибает в бою. Убийца — тираннозавр Лирический Годовик — Недостойный Краб.'),
    ):
        text = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert text == expected, text


def archived_relatives(replay):
    # A non-negative target id with type -1 survives in the archive when
    # one or both figures are missing. Preserve those references verbatim.
    for index, n, expected in (
        (11259, 48, 'В 244 году Стозу Беспощаднодыханиова влюбляется в Достнгоспа Смуглонечестивова.'),
        (10714, 9, 'В 198 году Титу Сосномужев влюбляется в Немо Обожопроволокову.'),
        (15070, 0, 'Бакс Ликопроклятиова — гоблин. Год рождения — 174. Она пятая дочь в семье. '
         'Её родители — Достнгосп Алчнопорчева и Достнгосп Мухозмеев.'),
        (15655, 0, 'Нгебзо Ненавистотов — гоблин. Год рождения — 177. Он второй сын в семье. '
         'Его родители — Достнгосп Алчнопорчева и Достнгосп Мухозмеев.'),
        (10168, 0, 'Олнго Подземноперова — гоблин. Год рождения — 144. Её родители — Достнгосп Клещеслепова и Ид Строеносов.'),
    ):
        out = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert out == expected, out


def wild_journeys(replay):
    for index, n, expected in (
        (11430, 14, 'В середине зимы 210 года Снанг Прорезопривидениова просится в ученики, но Смунсту Глянцедьяволов '
         'в краю «Обжигающие Трясины» отказывает, предпочитая работать в одиночку.'),
        (15616, 20, 'В середине зимы 224 года дварф Достнгосп Тоноблазнов просится в ученики, но '
         'Гита Дюймоцарствова в глуши отказывает, предпочитая работать в одиночку.'),
        (15353, 44, 'В середине лета 222 года Мато Оборотнепоясов и другие отправились в край «Отвлекающие Равнины».'),
    ):
        out = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert out == expected, out


def scholars(replay):
    for index, n, area, site in (
        (1108, 24, 'географией', 'Палевая Кирка'), (1108, 21, 'математикой', 'Палевая Кирка'),
        (1108, 27, 'астрономией', 'Палевая Кирка'), (122, 11, 'медициной', 'Столподухи'),
    ):
        out = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert 'благодаря общему увлечению '+area+' ' in out, out
        assert out.endswith('становятся друзьями после научной лекции в поселении «'+site+'».'), out


def changes_with_creators(replay):
    for index, n, outcome in (
        (3102, 1, 'эльфа по имени Немиле Яроапельсинова в творение Асмела'),
        (4937, 40, 'дварфа по имени Униб Концезнамов (мрачный мясник) в око Сенама'),
        (4937, 54, 'дварфа по имени Месттос Косострелова (могильный вурдалак) в око Сенама'),
        (3633, 18, 'дварфа по имени Этур Палемостов в ошибку Добара'),
        (12621, 1, 'дварфа по имени Иден Пикохлестов в творение Онгэта'),
        (16367, 11, 'эльфа по имени Авафи Родобурова в солдата Эдема'),
        (7962, 25, 'дварфа по имени Кумил Столпобоев (могильный вурдалак) в воина ночи'),
        (2726, 55, 'эльфа по имени Эсломе Складочешуов в творение Стинтада'),
        (3633, 22, 'дварфа по имени Тикут Шестернезадачев (мрачный мясник) в длань ночи'),
    ):
        out = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert out.endswith('превращает '+outcome+'.'), out


def food_raids(replay):
    for index,n,attack,species,item in (
        (1700, 16, 'набега на поселение «Ясногородок»', 'гигантский гризли', 'клюква'),
        (1700, 18, 'набега на поселение «Природолохмотья»', 'гигантский гризли', 'обработанная почка овцы'),
        (1700, 21, 'второго набега на поселение «Ясногородок»', 'гигантский гризли', 'яйцо чёрного ворона'),
        (4601, 6, 'третьего набега на поселение «Гравиекульминация»', 'гигантский гризли', 'клубника'),
        (8296, 9, 'второго набега на поселение «Гравиекульминация»', 'гигантский чёрный медведь', 'очищенные кишки лисы'),
        (17100, 18, 'набега на поселение «Ясногородок»', 'человек-чёрный медведь', 'яйцо чёрного ворона'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert 'во время '+attack+' кражу совершает '+species+' ' in result, result
        assert result.endswith('Добыча — '+item+'.'), result


def undead_raids(replay):
    page = replay('classicPeople1', 'lex1p0')
    for n, item in (
        (6, 'крупный самоцвет из хрусталя'), (13, 'серьга из зуба слона'),
        (31, 'большой цитрин'), (34, 'большая жёлтая яшма'),
        (54, 'корона из копыта овцы'), (67, 'статуэтка из кости медоеда'),
    ):
        assert 'кражу совершает рух-зомби Улде Оскалоизваяннов — Копыта Забавы.' in page[n], page[n]
        assert page[n].endswith('Добыча — '+item+'.'), page[n]
    assert 'второго набега на поселение «Удержанный Город»' in page[54], page[54]


def repeated_raiders(replay):
    for index, n, description in (
        (303, 13, 'артефакт «Держобалки — Бородатое Перо» похищают во время набега на поселение «Чешуехват». '
         'Похититель — эттин Аде Стилеписов — Метеоры Дерзания. Добычу уносят в местность «Прошёптанный Ад».'),
        (303, 35, 'артефакт «Пикоработники» похищают во время второго набега на поселение «Красомех». '
         'Похититель — эттин Аде Стилеписов — Метеоры Дерзания. Добычу уносят в местность «Прошёптанный Ад».'),
        (305, 46, 'артефакт «Ценомуштр» похищают из здания «Перчаточный Собор» во время набега на поселение '
         '«Сотворённые Пауки». Похититель — великан Хеджу Скоромужествов — Выносливость Стоек. '
         'Добычу уносят в местность «Толкоглубина — Лощина Блоков».'),
        (310, 87, 'артефакт «Канувшее Племя» похищают из здания «Часовня Блока» во время пятого набега на поселение '
         '«Оловянная Сила». Похититель — великанша Мела Храброгордынова — Зенит Уверенности. '
         'Добычу уносят в местность «Воспарившие Полумраки — Костяная Шахта».'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result.endswith(description), result


def raid_conflicts(lua, g):
    # A title repeats the linked location and raider. A conflicting
    # location, actor, order or link type must not be silently discarded.
    original = ['В 143 году', 'Держобалки', 'was stolen from', 'Чешуехват', 'by',
                'Аде Стилеписов', 'during The Rampage of the эттин Аде Стилеписов in Чешуехват and brought to',
                'Прошёптанный Ад.']
    kinds = [-1, 2, -1, 1, -1, 0, -1, 1]

    def render(text, types):
        parts = lua.table_from([
            lua.table_from({b'raw': enc(value), b'new': enc(value), b'kind': kind,
                            b'link': i if kind >= 0 else -1, b'id': i})
            for i, (value, kind) in enumerate(zip(text, types, strict=True))
        ])
        g[b'annals'](parts)
        return [dec(parts[i][b'new']) for i in range(1, len(text)+1)]

    assert 'похищают во время набега' in render(original, kinds)[2]
    for slot, old, new in (
        (6, 'Чешуехват', 'Песочная Крепость'), (6, 'Аде', 'Тобул'), (6, 'эттин', 'Рукопись'),
        (6, 'Rampage', 'Unknown Rampage'), (0, 'В 143 году', 'Сочинение «В 143 году»'),
    ):
        changed = original.copy()
        changed[slot] = changed[slot].replace(old, new)
        assert render(changed, kinds) == changed, changed
    for slot, kind in ((1, 0), (3, 0), (5, 6), (7, 4)):
        types = kinds.copy()
        types[slot] = kind
        assert render(original, types) == original, types


def creature_biographies(replay):
    # A translated introductory sentence must not hide the rest of the
    # creature description from the ordinary bestiary parser.
    for index, phrase in (
        (19, 'Это единственное существо в своём роде. Огромный чешуйчатый омар. У существа круглый панцирь. Тело раздуто.'),
        (94, 'Огромное человекоподобное существо из снега. У существа пара веерообразных усиков. Двигается небрежно.'),
        (100, 'Она — единственная в своём роде. Чешуйчатое человекоподобное существо. У существа тонкие перепончатые крылья.'),
        (1219, 'Она — одна из первых в своём роде. Крупное чешуйчатое человекоподобное существо.'),
        (14012, 'Её родители неизвестны. Крупное чешуйчатое человекоподобное существо. У существа два длинных спиральных рога.'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[0]
        assert phrase in result, result


def combined_creatures(replay):
    # A later undead form and the original creator can share a caption.
    for index, phrase in (
        (3102, 'Немиле Яроапельсинова — творение Асмела. Год рождения — 70. Она единственная дочь в семье.'),
        (12621, 'Иден Пикохлестов — творение Онгэта. Год рождения — 159. Он старший сын в семье.'),
        (3599, 'Эсломе Складочешуов — творение Стинтада. Год рождения — 78. Он третий сын в семье.'),
        (8399, 'Засит Драгописьмов — ошибка Добара. Год рождения — 132. Он единственный сын в семье.'),
        (16367, 'Авафи Родобурова — солдат Эдема. Год рождения — 153. Её родители неизвестны.'),
        (10456, 'Кадол Маслоторгов — могильный вурдалак (око Сенама). Год рождения — 146. Он единственный сын в семье.'),
        (12221, 'Атлел Орденоизумов — могильный вурдалак (воин ночи). Год рождения — 9. Его родители неизвестны.'),
        (5850, 'Тикут Шестернезадачев — мрачный мясник (длань ночи). Год рождения — 108. Он пятый сын в семье.'),
        (3078, 'Мудунг Обитележрецев — мрачный мясник (человек-парацератерий). Год рождения — 46. Его родители неизвестны.'),
        (3152, 'Аруг Заретова — могильный вурдалак (женщина-орёл). Год рождения — 67. Её родители неизвестны.'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[0]
        assert result.startswith(phrase), result


def trade_boxes(replay):
    for index, n, action, material in (
        (3996, 15, 'терпит убытки', 'дуба'),
        (3996, 16, 'получает прибыль', 'древесины песчаной груши'),
        (3998, 12, 'остаётся при своих', 'дуба'),
        (4738, 11, 'наживает состояние', 'дуба'),
        (4483, 22, 'терпит убытки', 'древесины миндаля'),
        (4483, 23, 'остаётся при своих', 'древесины персика'),
        (4991, 30, 'наживает состояние', 'древесины восковницы'),
        (7503, 10, 'получает прибыль', 'древесины гинкго'),
        (8468, 8, 'остаётся при своих', 'древесины сливы'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert action in result and result.endswith('Товар — сундуки из '+material+'.'), result


def sentenced_figures(replay):
    for index, n, clause in (
        (10965, 25, 'Стукос Руслоимова предстаёт перед судом сообщества «Рифлёное Братство». '
         'Приговор за измену — смертная казнь. Стукос Руслоимова на допросе называет сообщника. Это гоблин Снамоз Хрящеблазнова.'),
        (10546, 41, 'получает обвинительный приговор за взяточничество. Его вынес суд сообщества «Защищённые Кошмары». '
         'Озуд Равниноадова — Шквал Вспарывания на допросе ничего не выдаёт.'),
        (14293, 19, 'Приговор за попытку похищения — смертная казнь.'),
        (6000, 59, 'Приговор за шпионаж — смертная казнь.'),
        (11707, 22, 'Приговор за измену — смертная казнь.'),
        (3328, 49, 'Приговор за растрату — пять лет заключения. Элана Хватомерцева на допросе ничего не выдаёт.'),
        (2350, 29, 'Приговор за растрату — шесть лет заключения. Дегну Заруборажева на допросе ничего не выдаёт.'),
        (361, 4, 'Приговор за растрату — семь лет заключения. Нако Латунноужасова на допросе ничего не выдаёт.'),
        (328, 4, 'Приговор за растрату — девять лет заключения. Оснун Кошмаротрясов на допросе ничего не выдаёт.'),
        (24312, 11, 'Приговор за взяточничество — десять лет заключения. Минат Складомутов на допросе ничего не выдаёт.'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result.endswith(clause), result


def plot_pressure(replay):
    for index, n, action in (
        (13253, 7, 'пренебрегает законом и охотно соглашается, хотя не испытывает страха'),
        (13440, 46, 'поддаётся тщеславию, хотя уважает закон'),
        (12223, 2, 'пренебрегает законом и охотно соглашается, хотя не испытывает страха'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result.endswith(action+', а союзники пытаются помешать заговору.'), result
    money = replay('classicPeople1', 'lex1p10397')[11]
    assert money.endswith('Озуд Грозовозлюбленныев начинает передавать часть незаконно полученных денег Тулон Оградоорудиовой. '
                          'Тулон Оградоорудиова проводит встречу. Собеседник — Озуд Грозовозлюбленныев. '
                          'Шантажист пригрозил предать огласке растрату на посту главного повара в сообществе «Рифлёное Братство». '
                          'План сработал.'), money


def repeated_conspirators(replay):
    for index, n, ending in (
        (2190, 12, 'из страха не решается ослушаться. При этом Амсан Рывокончиков не боится Зомут Пляжекоротковой, '
         'а союзники пытаются помешать заговору.'),
        (3742, 45, 'пренебрегает законом и охотно соглашается, хотя Бакс Красомучева не боится дварфа по имени '
         'Озуд Равниноадова — Шквал Вспарывания, а союзники пытаются помешать заговору.'),
        (6501, 41, 'поддаётся тщеславию, хотя Атера Мятопаков — Захват Братьев ненавидит гоблина по имени '
         'Достнгосп Гоготоподземельова, а союзники пытаются помешать заговору.'),
        (462, 15, 'пренебрегает законом и охотно соглашается, хотя в этот момент не испытывает страха. '
         'Боса Мчоядова — Чопорная Ровня не боится Осты Числожестокостовой, а союзники пытаются помешать заговору.'),
        (2042, 3, 'поддаётся тщеславию, хотя уважает закон. Габат Влажношквалова не доверяет гоблину по имени Стасост Личинопауков.'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result.endswith(ending), result


def possessive_roles(replay):
    for index, n, phrase in (
        (11631, 24, 'могильному вурдалаку по имени Ате Спиралезмеова (око Сенама) разрывает рот Аст Стрелобегов.'),
        (12991, 9, 'мрачному мяснику по имени Униб Концезнамов (око Сенама) вырезает глаз Итеб Духогородоков.'),
        (11369, 25, 'могильному вурдалаку по имени Нако Узороклеветова (око Сенама) пронзает рот Асти Схваткосогнутов.'),
        (2217, 21, 'могильному вурдалаку по имени Сете Музыкоскромнова (око Сенама) отрывает верхний левый коренной зуб Омо Поясогорова.'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result.endswith(phrase), result


def restored_titles(replay):
    events = replay('classicPeople1', 'lex1p1108')
    for n, name in ((52, 'Липи Сеятелевязов'), (53, 'Атлел Орденоизумов'), (63, 'Кумил Столпобоев')):
        assert 'воина ночи по имени '+name+' возвращает из мира мёртвых Бекор Отрокотолков.' in events[n], events[n]
        assert events[n].count('могильный вурдалак') == 1, events[n]
    assert events[52].endswith('Новый облик — могильный вурдалак. Это произошло в краю «Холмы Различения».'), events[52]


def related_casualties(replay):
    # The hunter's and the bear's pages recount the same event in the
    # active and passive voices. The IDs and order on each page differ.
    for index, n, expected in (
        (14184, 14, 'В 227 году Лимул Фонтанопропастов застреливает гигантского чёрного медведя по имени Узоросвязанный.'),
        (20873, 37, 'В 227 году Узоросвязанный погибает от выстрела. Стреляет дварф Лимул Фонтанопропастов.'),
        (1015, 6, 'Ранней зимой 48 года Ату Ненавистоколотов распинает дварфа по имени Мебзут Чердакомоева в поселении «Кузнезна».'),
        (1239, 26, 'Ранней весной 189 года Момуз Пикомащев распинает Шема Соратнокругова в поселении «Крыша Поклоняется».'),
        (13727, 13, 'В середине осени 209 года тело Зана Глазуреликова подвешивают к дереву кешью на верёвке из рами '
         'члены сообщества «Позолоченная Чума» в поселении «Соблазноотвращение».'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result == expected, result


def retreats(replay):
    for index, n, expected in (
        (434, 14, 'Ранней весной 26 года Мафол Правогородокова возвращается в край «Лес Болтов».'),
        (434, 18, 'Ранней зимой 29 года Мафол Правогородокова возвращается в край «Лес Болтов».'),
        (5130, 5, 'В середине лета 135 года Экод Глотоубежищева бежит из рабства в сообществе «Народы Влияния».'),
        (6845, 66, 'В 245 году гоблин Нгоканг Богомолепроклятиов испытывает глубокую ненависть к Нако Рокоизверговой из-за религиозных гонений.'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert result == expected, result


def recovered_objects(replay):
    # Both passages refer to the same named object, found in a region
    # and later taken from a particular building during a conquest.
    found = replay('classicPeople1', 'lex1p17648')[12]
    assert found == ('В середине лета 222 года артефакт «Шлемонефрит — Старая Наколка» возвращает '
                     'Кека Блестовратов в краю «Отвлекающие Равнины».'), found
    taken = replay('classicPeople1', 'lex1p22673')[17]
    assert taken == ('Ранним летом 249 года артефакт «Шлемонефрит — Старая Наколка» из здания «Своенравные Пальцы» '
                     'при завоевании поселения «Зардевшиеся Рёвы» забирает Иджам Яблокотрапезова в качестве трофея.'), taken


def additional_links(replay):
    for index, n in ((277, 179), (5896, 51)):
        text = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert text.endswith('Место написания — край «Обжигающие Трясины». Цель — прославить божество по имени '
                             'Арбан Щитоострогов — Доспехи Раковины. Этому предшествовала молитва божеству по имени '
                             'Арбан Щитоострогов — Доспехи Раковины.'), text
    for index, n in ((13389, 10), (1977, 6)):
        text = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert text.endswith('Защитники наняли отряд «Узкие Покровы» для разведки.'), text


def additional_spheres(replay):
    for index, name, beast, topics in (
        (0, 'Улде Оскалоизваяннов — Копыта Забавы', 'руха', 'с охотой, ветром и небом'),
        (2, 'Онсмост Суроканьонов — Сталь Скал', 'гидры', 'с силой, возрождением и грязью'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[0]
        first, nickname = name.split(' — ')
        assert result == (first+' по прозвищу «'+nickname+'» — зомби. Неведомые силы оживили тело '+beast
                          +'. Имя «'+name+'» связывали '+topics+'.'), result
    for index, name in ((24439, 'Вимара'), (24485, 'Литеме')):
        result = replay('classicPeople1', 'lex1p'+str(index))[0]
        assert result.endswith('Имя «'+name+'» связывали с ночью и уродством.'), result


def threatened_comrades(replay):
    for index, n, leader in (
        (1255, 54, 'дварфом-некромантом по имени Стинтад Болтобоев'),
        (2726, 28, 'Стинтадом Болтобоевым'),
    ):
        result = replay('classicPeople1', 'lex1p'+str(index))[n]
        assert 'вовлекает в заговор товарища по оружию Дегел Богозапорову, чтобы найти исполнителей своих замыслов в поселении «Столподухи».' in result, result
        assert 'проводит встречу. Собеседник — Дегел Богозапорова. В ход идут угрозы.' in result, result
        assert result.endswith('Дегел Богозапорова подчиняется из страха перед '+leader+', хотя в этот момент не испытывает страха '
                               'и уважает закон, а союзники пытаются помешать заговору.'), result


def people_pages():
    from test_night_creatures import world
    from test_subjects import populate

    # Both captures are from the same world. Restore the names used in
    # work titles as well as the separate list of historical figures.
    lua, g, tr, _ = world(70)
    g[b'clear_subjects']()
    populate(lua, g, 70)
    replay = legend_replay(lua, tr)
    recorded_pages(replay, archive='classicPeopleDetail1', expected=(989, 74240, 155855, 378))
    recorded_pages(replay, archive='classicPeopleDetail2', expected=(989, 74240, 155855, 10))
    recorded_pages(replay, archive='classicPeople1', expected=(24670, 751835, 1202397, 458884))


def old_generated_captions(replay):
    # Linked communities, buildings, territories, artefacts and figures.
    # A two-word action takes precedence over its final noun on its own.
    for world, page, index, text in (
        ('classicPeople1', '1p14026', 1, 'в сообществе «Советы Палящего Зноя».'),
        ('classicPeople1', '1p1', 387, 'Усадьба Палящего Зноя (враг)'),
        ('classicPeople1', '1p1', 416, 'Ненависть Плетения Сетей (враг)'),
        ('classicPeople1', '1p14173', 11, 'Снодуб Буропауков — Аура Палящего Зноя'),
        ('classicPeople1', '1p10354', 11, 'Мертвецы Прокладки Туннеля'),
        ('classicPeople1', '1p11248', 16, 'Золак Бедоклеветова — Простоты Рывка'),
        ('classicPeople1', '1p10239', 105, 'Хватки Тычка (враг)'),
        ('classicPeople1', '1p24328', 74, 'Шрамы Поисков (логово)'),
        ('classicPeople1', '1p178', 15, 'Фонтаны Оползня'),
        ('classicPeopleDetail1', '1p2513', 21, 'в заведении «Финик Наведения Моста»'),
        ('classicPeopleDetail1', '1p10622', 93, 'из Ненависти Плетения Сетей'),
        ('classicPeopleDetail1', '1p1504', 1, 'в Усадьбе Палящего Зноя.'),
        ('classicPeopleDetail1', '1p104', 1, '«Холм Зноя».'),
        (1, '1p118', 19, 'Отвратительная Судьба Брызг.'),
        (3, '1p1336', 6, 'Каньоны Мыльной Пены'),
        (3, '1p1105', 37, 'Учение Ливня (член)'),
        (4, '1p0', 162, 'Природы Оползня (враг)'),
        (4, '1p100', 3, 'Сумрачная Смерть — Кость Прокладки Туннеля'),
        (4, '5p63', 0, 'Холмы Глотка'),
    ):
        actual = replay(world, 'lex'+page)[index]
        assert text in actual, (page, index, actual)
    assert 'Титийаре.' in replay('classicPeopleDetail1', 'lex1p10213')[4]
    assert 'Ийати Хваточу' in replay('classicPeople1', 'lex1p11339')[0]


def retold_deaths(replay):
    # The short account is plain text. The ceremony refers to the same
    # two figures and both locations through four additional links.
    story = ('Жертва — гоблин Амксу Трудозлонравиов, убийца — дварф Теккуд Сферогадова. '
             'Убийство произошло в поселении «Заманенный Вор» в краю «Плещущиеся Степи» ранней весной 81 года.')
    for page, year, simple, ceremony in (('2p25', 82, 1066, 1068), ('7p0', 185, 2518, 2520)):
        rows = replay('classicTown1', 'lex'+page)
        start = f'Ранней весной {year} года сообщество «Гранитные Лодки» '
        assert rows[simple] == (start+'на празднике «Празднество Кирок» в поселении «Столподухи» '
                               'рассказывает об убийстве. '+story), rows[simple]
        assert rows[ceremony] == (start+'проводит обряд в поселении «Столподухи» на празднике «Празднество Кирок». '
                                 'Звучит рассказ об убийстве. '+story+' Также в программе — исполнение «Лазурный Лепесток», '
                                 'изображения, чтение произведения «Знающая Сирень» и свечи.'), rows[ceremony]


def old_action_titles(replay):
    # These are generated titles embedded inside the historical wording,
    # including a linked group of events and an old link with blank slots.
    for world, page, index, phrase in (
        ('classicTown2', '2p49', 747, 'исполнение «Жаворонки Оттенка».'),
        ('classicTown2', '2p49', 748, 'исполнили «Жаворонки Оттенка» в городке'),
        ('classicTown2', '2p26', 234, 'Лийийи Дождехмурова — Мертвецы Прокладки Туннеля'),
        ('classicTown2', '2p203', 1041, 'создаёт «Капельки Оттенка» в'),
        ('classicTown2', '9p0', 466, '"Схватка Палящего Зноя"'),
        ('classicPeople1', '1p10354', 37, 'Мертвецы Прокладки Туннеля, супруга ночного громилы,'),
        ('classicPeople1', '1p1006', 40, 'в сражении «Нападение Броска»'),
        ('classicPeople1', '1p1006', 28, 'в сражении «Штурмы Броска»'),
        ('classicPeople1', '1p1033', 6, 'в сражении «Схватка Палящего Зноя»'),
        ('classicPeople1', '1p17546', 21, 'произведение «Капельки Оттенка»'),
        ('classicPeople1', '1p1901', 2, 'под именем «Лабиринт Раскопок»'),
        ('classicPeople1', '1p3659', 63, 'произведение «Ладан Мыльной Пены»'),
        ('classicPeopleDetail1', '1p2800', 0, 'по прозвищу «Мертвецы Прокладки Туннеля»'),
        (1, '9p0', 155, 'Отвратительная Судьба Брызг'),
        (1, '9p0', 157, 'Отвратительная Судьба Брызг'),
        (3, '2p30', 21, 'на дороге «Дороги Брызг»'),
        (4, '2p30', 39, 'объекта «Мост Броска»'),
    ):
        result = replay(world, 'lex'+page)[index]
        assert phrase in result, (world, page, index, result)


def troll_partners(replay):
    # Both links are to male historical figures. The words after "of"
    # designate their partners, not a second figure at this event.
    for world, page, index, phrase in (
        (1, '2p101', 282, 'супруг теневого тролля Темийи Именовесёлов совершает нападение'),
        (1, '2p101', 283, 'супруг теневого тролля Темийи Именовесёлов вступает в бой'),
        (1, '2p181', 144, 'супруг теневого тролля Темийи Именовесёлов поселяется'),
        (1, '5p52', 2466, 'супруг теневого тролля Темийи Именовесёлов нападает из засады'),
        (2, '5p14', 4, 'супруг мерзкой огрицы Лурит Дароголосов начинает странствовать'),
    ):
        result = replay('classicSites'+str(world), 'lex'+page)[index]
        assert phrase in result, (world, page, index, result)


def night_creators(replay, g):
    # A non-ASCII first byte in a generated name belongs to the old
    # character set. It still has to resolve to a known name root.
    for page, index, phrase in (
        ('2p30', 133, 'солдат Оксута Зон Гребосладова погибает в бою. Убийца — ошибка Эзума.'),
        ('2p101', 42, 'Убийца — пёс Эзума.'),
        ('5p12', 86, 'ошибка Эзума Йаре Теплонебов бежит'),
        ('2p97', 39, 'солдат ночи Атера Группопервозданнов погибает'),
        ('2p109', 24, 'Убийца — кошмар ночи.'),
        ('2p101', 44, 'Убийца — ночное чудовище.'),
        ('2p30', 146, 'Убийца — ночное создание.'),
    ):
        result = replay('classicSites3', 'lex'+page)[index]
        assert phrase in result, (page, index, result)
    for name in ('mistake of Кzzz', 'фраза «nightmare of night»', '«night\'s soldier»'):
        assert dec(g[b'english_label'](enc(name))) == name


def other_night_creatures(replay, g):
    for page, index, phrase in (
        ('2p106', 54, 'супруг злобной карги Удиб Судноуроков совершает нападение'),
        ('2p109', 13, 'безумие Оксута Тран Нравственнодымов поселяется'),
        ('2p109', 57, 'Убийца — безумие Оксута Стипот Смелогрибова.'),
        ('2p30', 162, 'Убийца — безумие Оксута.'),
    ):
        result = replay('classicSites3', 'lex'+page)[index]
        assert phrase in result, result
    assert dec(g[b'english_label'](b"Oxut's folly", enc('от руки'))) == 'безумия Оксута'
    assert dec(g[b'english_label'](b"Unknown's folly")) == "Unknown's folly"


def site_raiders(replay):
    # On a site page the raider already carries a species in its
    # clickable name. Keep the link intact and use the species just once.
    for world, page, index, during, actor, item in (
        (2, '2p25', 624, 'набега', 'чёрный медведь Ору Поединкобыстротов', 'очищенные кишки гигантской пещерной жабы'),
        (4, '2p25', 6, 'набега', 'гризли Эзар Держодоспехов', 'яйцо воробья'),
        (4, '2p50', 26, 'второго набега', 'гризли Кезкиг Вееходов', 'обработанная почка пумы'),
        (5, '2p126', 115, 'седьмого набега', 'эттин Азкоб Имоладанова — Стили Владычества', 'клубника'),
        (5, '2p126', 217, 'одиннадцатого набега', 'эттин Выносливошелковистый — Соревновательное Искрение', 'яйцо крапивника'),
        (5, '2p126', 554, 'четырнадцатого набега', 'эттин Ата Пажевладова — Прославленные Учёные', 'сырая миксина, \x0b'),
        (5, '2p262', 34, 'набега', 'эттин Азкоб Имоладанова — Стили Владычества', 'гнейсовая серьга'),
    ):
        result = replay('classicSites'+str(world), 'lex'+page)[index]
        assert 'во время '+during+' на поселение' in result, result
        assert 'кражу совершает '+actor+'. Добыча — '+item+'.' in result, result
        assert ('Её уносят в местность «Прошёптанный Ад».' in result) == (world == 5), result


def traded_equipment(replay, g):
    # The noun describing the traded goods shares a slot with the
    # destination. Only that noun phrase can change.
    for source, expected in (
        ('верёвочный тростник bodywear', 'верхняя одежда из волокон верёвочного тростника'),
        ('верёвочный тростник cloth', 'ткань из волокон верёвочного тростника'),
        ('свинохвост headwear', 'головные уборы из волокон свинохвоста'),
        ('тролль кожа headwear', 'головные уборы из кожи тролля'),
        ('лён headwear', 'головные уборы из волокон льна'),
        ('железо leg armor', 'железные поножи'),
        ('железо ammunition', 'железные боеприпасы'),
        ('железо hand armor', 'железные латные рукавицы'),
        ('верёвочный тростник legwear', 'штаны из волокон верёвочного тростника'),
        ('свинохвост bodywear', 'верхняя одежда из волокон свинохвоста'),
        ('олово crafts', 'оловянные поделки'),
        ('тролль кожа bodywear', 'верхняя одежда из кожи тролля'),
        ('тролль кожа legwear', 'штаны из кожи тролля'),
        ('медь foot armor', 'медная латная обувь'),
        ('медь armor', 'медные доспехи'),
        ('лосептица кожа headwear', 'головные уборы из кожи лосептицы'),
        ('лён handwear', 'перчатки из волокон льна'),
        ('железо наручи', 'железные латные рукавицы'),
        ('медь бронежилет', 'медная латная обувь'),
        ('медь латная обувь', 'медная латная обувь'),
        ('железо латные рукавицы', 'железные латные рукавицы'),
        ('кварц unknowngoods', 'кварц unknowngoods'),
    ):
        def goods(s):
            return dec(g[b'trade_goods'](enc(s)))
        prefix = 'Соснообитель. Товар — '
        result = goods(prefix+source+'.')
        assert result == prefix+expected+'.', result
        assert goods(result) == result
        assert goods('Название «'+source+'».') == 'Название «'+source+'».'
    for number, page, index, ending in (
        (1, '2p80', 44, 'железные латные рукавицы'),
        (2, '2p188', 312, 'верхняя одежда из волокон верёвочного тростника'),
        (4, '2p69', 5972, 'медная латная обувь'),
        (5, '2p31', 1795, 'головные уборы из кожи лосептицы'),
    ):
        text = replay('classicSites'+str(number), 'lex'+page)[index]
        assert text.endswith('. Товар — '+ending+'.'), text


def reanimated_figures(replay):
    # Reanimating a body and bringing a figure back in a new form are
    # different events. The caster follows the subject on both pages.
    for index, person in ((689, 'эльфа по имени Ифери Змеебаюова'),
                          (690, 'человека по имени Генам Пятножимова'),
                          (692, 'дварфа по имени Солон Клинкокраскова')):
        line = replay('classicSites3', 'lex5p34')[index]
        assert line == ('Поздней осенью 97 года тело '+person+' оживляет дварф-некромант Униб Бюстовершева '
                        'в краю «Отвлекающие Равнины».'), line
    for world, page, index, line in (
        (4, '2p188', 219, 'Ранней весной 187 года демона ночи по имени Годен Строемутов — Хрящеватый '
                          'возвращает из мира мёртвых дварф-некромант Мафол Мечтомешоков. '
                          'Новый облик — сгубленный преследователь. Это произошло в поселении «Крепкожар».'),
        (5, '2p173', 318, 'Поздней осенью 229 года воина ночи по имени Экафе Мылодавов '
                          'возвращает из мира мёртвых дварф-некромант Коган Правопращева. '
                          'Новый облик — озлобленный преследователь. Это произошло в поселении «Пикокрыша».'),
    ):
        result = replay('classicSites'+str(world), 'lex'+page)[index]
        assert result == line, result


def other_arrivals(replay):
    for number, page, index, line in (
        (3, '2p32', 164, 'В 65 году несколько солдат Оксута из края «Отвлекающие Равнины» '
                         'присоединились к сообществу «Группа Погружения» в поселении «Упакованная Радость».'),
        (3, '2p34', 390, 'В 61 году десятки солдат Оксута из края «Отвлекающие Равнины» '
                         'присоединились к сообществу «Океанские Порталы» в поселении «Убывший Каньон».'),
        (4, '2p90', 1129, 'В 188 году несколько демонов ночи из края «Отвлекающие Равнины» '
                          'присоединились к сообществу «Благоговейная Лига» в поселении «Наполненная Пасть».'),
        (5, '2p106', 2782, 'В 244 году несколько солдат Тулона из края «Отвлекающие Равнины» '
                           'присоединились к сообществу «Проклятие Разбойников» в поселении «Злонаносы».'),
        (4, '6p75', 1, 'В середине осени 104 года гоблин Эструр Злобрызов возвращается в Преисподнюю.'),
        (2, '2p27', 955, 'В середине зимы 127 года человек Куистра Народорешетова отправляется в поселение «Призванные Демоны».'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert result == line, result


def weapons_on_site_pages(replay):
    # Each weapon is an artifact link between the shooter and the place.
    for number, page, index, line in (
        (4, '2p208', 892, 'Ранним летом 129 года эльф Дафо Сиропомедведова погибает от выстрела. '
                          'Стреляет сгубленный преследователь Мас Месозарубкова — Лоснящаяся Аура Смолы (человек). '
                          'Оружие — «Лютнеслучайности — Колонны Насилия». Место гибели — поселение «Атласомог».'),
        (4, '5p18', 1256, 'В 214 году суженый раздутого создания Иво Древосандалиов погибает от выстрела. '
                          'Стреляет эльф Эпеве Шлёпонебов. Оружие — «Шампуроблюдо». Место гибели — край «Лес Болтов».'),
        (2, '2p68', 2561, 'В 116 году человека по имени Русна Правозефирова распинают в поселении «Бедрозайчики».'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert result == line, result


def memorial_materials(replay):
    for number, page, index, phrase in (
        (1, '2p113', 612, 'к дереву гинкго на верёвках из верёвочного тростника'),
        (2, '2p267', 12, 'к кактусу сагуаро на верёвках из хлопка'),
        (3, '2p89', 913, 'к дереву гинкго на верёвке из джута'),
        (4, '2p117', 458, 'к дереву авокадо на верёвках из хлопка'),
        (5, '2p164', 301, 'к берёзе на верёвке из кожи скунса'),
        (5, '2p208', 221, 'к вишне на верёвке из шёлка пещерного паука'),
        (5, '2p99', 211, 'к вишне на верёвке из кожи какапо'),
        (3, '2p89', 906, 'Среди них — эльф Элана Цветоприветов, дварф Устут Своенравноводов и дварф Асен Розообителов. '
                         'Кожу натягивают на здание «Нескончаемые Башни». Это делают члены сообщества «Рифлёный Соблазн» '
                         'в поселении «Златозаплетённый».'),
        (5, '2p34', 4479, 'Кожу натягивают на здание «Дворец Уравнения». Это делают члены сообщества «Едкий Ужас» '
                          'в поселении «Бережливая Зарубка».'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result, result


def cursed_figures(replay):
    for number, page, index, phrase in (
        (3, '2p126', 4, 'безумие ночи Удил Оградохаосов'),
        (1, '2p31', 196, 'пожирает демона-варана из общины «Варварские Веса»'),
        (1, '2p31', 373, 'пожрало чудовище-осла из общины «Варварские Веса»'),
        (1, '2p31', 399, 'пожрало крылатое чудовище из общины «Варварские Веса»'),
        (1, '2p108', 6284, 'в каждое полнолуние жертва превращается в оборотня-виверру.'),
        (1, '2p69', 671, 'в каждое полнолуние жертва превращается в оборотня-муравьеда.'),
        (1, '2p69', 1046, 'в каждое полнолуние жертва превращается в оборотня-бизона.'),
        (1, '2p193', 125, 'Через укус передалось проклятие оборотня-бизона'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result, result


def recruited_scouts(replay):
    for number, page, index, phrase in (
        (2, '2p247', 37, 'Отряд «Возмущение Опрыскивания» нападающие наняли для разведки. Защитники наняли отряд «Замок Мечтаний».'),
        (5, '2p126', 265, 'Отряд «Ледниковая Комета» нападающие наняли для разведки. Защитники наняли отряд «Сияние Сокровищ».'),
        (5, '2p66', 2433, 'Отряд «Лоск-Тайфун Прогалин» нападающие наняли для разведки. Защитники наняли отряд «Ледниковая Комета».'),
        (4, '2p184', 241, 'командует нападающими. Защитники наняли отряд «Атласные Друзья».'),
        (5, '5p99', 6, 'в краю «Отшельническая Трясина». Дварф Эдзул Дружеоградов командует нападающими. '
                       'Защитники наняли отряд «Уединённый Венок-Оплот».'),
        (5, '2p227', 313, 'напало на неизвестную цивилизацию из сообщества «Империя Соратников» в поселении «Сапогоперец». '
                           'Гоблин Нако Орехозлова командует нападающими, а защитниками командует человек Атлел Лагереперецева.'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result, result


def tribute_and_power(replay):
    # The settlement supplying tribute, the parent polity and the
    # actual community paying it have distinct links in the event.
    for number, page, index, phrase in (
        (5, '2p110', 322, 'сообщество «Смуглая Коалиция» обязало общину «Бородатая Группа» из государства '
                          '«Багровая Империя» платить дань. Её доставляют из поселения «Поцелуй Калечит» каждую зиму.'),
        (5, '2p66', 26, 'сообщество «Отряд Укрепления» обязало общину «Махагоновая Коалиция» из государства '
                        '«Империя Соратников» платить дань. Её доставляют из поселения «Мудрелодки» каждую осень.'),
        (5, '2p28', 112, 'свергает правительство, которое возглавляет человек Сас Тупослучаев из сообщества '
                         '«Гармоничное Общество», и захватывает власть в поселении «Сечамешок». '
                         'Решающую роль в перевороте играет человек Лема Звукообычаева.'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result, result


def seized_artifacts(replay):
    # No destination is shown here. The settlement repeated in the
    # event title identifies the source, not a second move.
    for number, page, index, phrase in (
        (4, '2p27', 1070, 'артефакт «Остриженные Секты — Сложенные Награды» похищают из здания «Роковая Крепость» '
                          'во время шестого набега на поселение «Вопледьявол». Похититель — великан Тур Верхосудов — Скорый.'),
        (4, '2p50', 126, 'артефакт «Стихоотказы» при завоевании поселения «Творцепаж» конфискует'),
        (5, '2p63', 594, 'артефакт «Раковиносырость» при завоевании поселения «Первая Гробница» конфискует'),
        (5, '2p116', 292, 'артефакт «Буесырой — Величественные Воды» при втором разрушении поселения «Пуговоомут» '
                          'забирает гоблин Эструр Редкоужасов в качестве трофея.'),
        (5, '2p227', 406, 'артефакт «Яростная Добродетель» при втором разрушении поселения «Сапогоперец» '
                          'забирает гоблин Нако Орехозлова в качестве трофея.'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result and 'Добычу уносят в' not in result, result


def performances(replay):
    for number, page, index, phrase in (
        (1, '2p70', 51, 'рассказ о том, как в 41 году человек Нгира Небомашинов становится законодателем сообщества '
                       '«Народы Влияния», знамёна, изображения и свечи.'),
        (1, '2p70', 406, 'чтение произведения «Принц Рогов» и исполнение «Карминная Сестра».'),
        (1, '2p70', 507, 'в 136 году человек Сатар Ветрокостянова становится законодателем'),
        (1, '2p70', 936, 'в 178 году человек Итрит Зимогородокова становится законодателем'),
        (5, '2p35', 2448, 'состязание по метанию струн инструмента «сенг» в поселении Пытомост'),
        (5, '5p6', 2370, 'Место написания — край «Холмы Различения». Цель — прославить божество по имени '
                         'Ид Охросеребров — Шахты Кристалла.'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result, result


def retold_victories(replay):
    # Repeated town names are part of the tale. They can coincide with
    # the current venue without denoting a second event in the same year.
    for number, page, index, line in (
        (2, '2p94', 182, 'В середине лета 70 года сообщество «Народы Влияния» на празднике «Празднество Царствований» '
                         'в поселении «Путанолистья» рассказывает о том, как поздней зимой 69 года община «Старое Братство» '
                         'из государства «Гармоничные Царства» терпит поражение от сообщества «Народы Влияния», '
                         'а человек Мита Радоузов получает власть над поселением «Путанолистья».'),
        (2, '2p94', 317, 'В середине зимы 100 года сообщество «Народы Влияния» проводит обряд в поселении «Путанолистья» '
                         'на празднике «Усталое Празднество». Звучит рассказ о том, как в середине весны 99 года сообщество '
                         '«Луковицы Беспощадности» терпит поражение, а поселение «Лютообъединённый» разрушают войска сообщества '
                         '«Народы Влияния». Также в программе — жертвенное подношение, исполнение «Карминная Сестра», изображения и костюмы.'),
        (5, '2p34', 4271, 'Поздней осенью 233 года сообщество «Багровая Империя» проводит обряд в поселении «Бережливая Зарубка» '
                          'на празднике «Празднество Ликов». Звучит рассказ о том, как в середине весны 232 года сообщество '
                          '«Сферы Умиротворения» терпит поражение от сообщества «Багровая Империя», а человек Касмко Давотрясинова '
                          'получает власть над поселением «Морозосжатый». Также в программе — исполнение «Ладаны Объятия», '
                          'чтение произведения «Пурпурный Провидец», знамёна и костюмы.'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert result == line, result


def site_pages():
    lua, g, tr, _ = initial()
    # The six site captures start with the SECOND of the library saves.
    # Their creature, author and title registers must rotate with the world.
    for number, library, totals in (
        (1, 2, (517, 99375, 236525, 99224)),
        (2, 3, (488, 63823, 149683, 63689)),
        (3, 4, (379, 23853, 56512, 23735)),
        (4, 5, (552, 165501, 412181, 165351)),
        (5, 6, (565, 171179, 416860, 171008)),
        (6, 1, (547, 156622, 374756, 156460)),
    ):
        register_library(lua, g, library)
        replay = legend_replay(lua, tr)
        recorded_pages(replay, archive='classicSites'+str(number), expected=totals)
    g[b'clear_subjects']()


def numbered_limbs(replay):
    # A paw and a second hand belong to different anatomies. Both the
    # finger number and the limb number have to survive the rewrite.
    for number, page, index, phrase in (
        (2, '2p67', 86, 'первый палец на второй левой руке'),
        (2, '5p8', 150, 'первый палец на второй левой руке'),
        (3, '2p41', 41, 'второй палец на первой правой руке'),
        (3, '2p32', 390, 'пятый палец на правой лапе'),
        (3, '5p34', 776, 'пятый палец на правой лапе'),
        (5, '2p41', 88, 'пятый палец на правой лапе'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert phrase in result.lower(), result


def past_caption(text):
    """Only the introductory verb differs from the original capture."""
    for old, past in [('начинается война', 'началась война'), ('завершается война', 'завершилась война'),
                      ('происходит событие', 'произошло событие')]:
        text = text.replace(' '+old+' «', ' '+past+' «', 1)
    return text


def dated_event_captions(replay):
    # Use the actual display wording of later captures for links to
    # whole events. A war link can appear twice, at its start and end.
    for world, archive, page, indices in (
        (1, 'legUIMerge110B8', '9p0', (41, 42, 51, 59, 114, 155, 157)),
        (3, 'legUIMerge110B3', '9p0', (197, 292)),
        ('classicTown1', 'classicTown5', '9p0', (0, 551)),
        ('classicTown1', 'classicTown5', '9p1', (0,)),
    ):
        from leg_corpus import Page
        now = Page(W/'screens'/archive/('lex'+page+'.txt')).paras
        result = replay(world, 'lex'+page)
        for i in indices:
            expected = past_caption(now[i].text)
            assert result[i] == expected, (world, page, i, result[i], expected)


def creature_namespaces():
    # Load the historical label parser on its own, without the shared entry point.
    # It must leave the Russian declension handler available for e.g. death reports.
    from test_grammar import lua_init
    _, module, grammar, _ = lua_init()
    module('english')(grammar)
    for name, case, expected in (('дварф', 2, 'дварфа'), ('собака', 2, 'собаки'), ('гоблин', 3, 'гоблину')):
        value = grammar[b'creature_form'](enc(name), case)
        assert value == enc(expected), (name, value)
    pair = grammar[b'legend_creature_forms'](b'crypt stalker')
    assert tuple(map(dec, pair)) == ('охотник из склепа', 'охотника из склепа')


def night_targets(replay):
    for number, page, index, tail in (
        (4, '2p77', 1239, 'застаёт врасплох угрюмого охотника по имени Джол Дымоутров (человек).'),
        (5, '2p33', 2075, 'застаёт врасплох безумие ночи по имени Амксу Круторокова.'),
    ):
        result = replay('classicSites'+str(number), 'lex'+page)[index]
        assert result.endswith(tail), result


def early_item_captions(replay):
    for page, label in (
        (13, 'малая бронзовая кольчуга'),
        (6, 'малая железная левая латная рукавица'),
        (67, 'малый стальной шлем'),
        (74, 'малое платье из волокон кенафа'),
        (69, 'кружка из красного циркона'),
        (76, 'висмутиновая кружка'),
        (72, 'инструмент «уну» из кунцита'),
        (79, 'инструмент «гивел» из цаворита'),
    ):
        result = replay('classicTown1', 'lex3p'+str(page))[0]
        assert result.endswith(' — легендарное изделие: '+label+'.'), result


def early_kill_totals(replay):
    for page, index, dates, number in (
        (12, 15, 'род. 103, ум. 124', 2),
        (66, 14, 'род. 177, ум. 209', 2),
        (26, 45, 'род. 199', 3),
        (3, 161, 'ум. 102', 2),
    ):
        result = replay('classicTown1', 'lex3p'+str(page))[index]
        assert result.endswith(f', {dates}. Убийств — {number}'), result


def early_ceremonies(replay):
    for page, source in ((55, 'кости пещерного крокодила'), (69, 'лимонита'), (72, 'бурого угля')):
        result = replay('classicTown1', 'lex3p'+str(page))[2]
        assert result.startswith('На предмете — изображение из '+source+'. На нём гоблин Утес Скорпионовстречева'), result
        assert 'Утес Скорпионовстречева в окружении гоблинов.' in result, result
        assert result.endswith('получает титул «леди» в сообществе «Беспощадность Костей» в середине лета 1-го года.'), result
    manager = replay('classicTown1', 'lex3p2')[2]
    assert 'из зуба слона.' in manager and 'в окружении дварфов.' in manager, manager
    assert manager.endswith('получает должность «управляющий» в сообществе «Балка Низин» в 3-м году.'), manager
    for index, material in ((2, 'точечного опала'), (3, 'зуба чёрного медведя')):
        result = replay('classicTown1', 'lex3p34')[index]
        assert result.startswith('На предмете — изображение из '+material+'. На нём трудятся дварфы.'), result
        assert 'основание поселения «Звездосталь»' in result and result.endswith('«Восточные Кирки» в 131-м году.'), result


def early_motifs(replay):
    for page, scene in (
        (3, 'кости кошки. На нём длинная шестигранная призма.'),
        (13, 'кобальтина. На нём длинные четырёхгранные призмы.'),
        (45, 'электрума. На нём самоцвет квадратной бриллиантовой огранки.'),
        (79, 'панциря прудовой черепахи. На нём два толстых полумесяца.'),
        (54, 'микроклина. На нём гоблин Боса Мчоядова — Чопорная Ровня.'),
        (73, 'чёрношляпника. На нём дварф Оддом Мятокопьёов.'),
    ):
        result = replay('classicTown1', 'lex3p'+str(page))[2]
        assert result == 'На предмете — изображение из '+scene, result


def engraved_scroll(replay):
    # The figure in the engraving is the same scroll as item 244, library row 210.
    book = replay('classicBooks1', 'lex4p210')
    title = '«Течение болезни под сомнением»'
    assert title in book[2] and 'человека-кетцалькоатля' in book[0], book[:3]
    assert title in replay('playLibrary110Q1', 'lex4p210')[0]
    scene = replay('classicTown1', 'lex3p26')[4]
    assert scene == ('На предмете — изображение из кости гигантской летучей мыши. '
                     'На нём свиток '+title+' из пергамента человека-кетцалькоатля.'), scene


def early_instruments(replay):
    # Each part has its own material. The comma in the raw text separates
    # a decoration from a cut gem, rather than a second material of the gem.
    result = replay('classicTown1', 'lex3p72')[1]
    assert result.startswith('Это инструмент «уну» из кунцита. Работа безупречна.'), result
    assert 'Инкрустация — прямоугольные кабошоны из буры. Украшения из зуба льва.' in result, result
    for part in ('полосы из зуба слона', 'Мехи сделаны из кожи кабана', 'Воздушный мешок сделан из кунцита',
                 'из кости тигра', 'из кости гигантской пещерной жабы'):
        assert part in result, result
    other = replay('classicTown1', 'lex3p79')[1]
    assert 'инструмент «гивел» из цаворита' in other and 'Украшения из рога яка.' in other, other
    assert other.endswith('Клавиатура сделана из мела. Корпус сделан из цаворита. Струны сделаны из стали.'), other


def early_figurines(lua, g, tr):
    try:
        register_town(lua, g)
        replay = legend_replay(lua, tr)
        for page, sentence, end in (
            (45, 'Это статуэтка из коричневого циркона, изображающая листрозавра.',
             'Инкрустация — бесцветные турмалины столовой огранки.'),
            (62, 'Это аргиллитовая статуэтка с изображением персонажа по имени Тумвист Рингостси.',
             'Работа безупречна.'),
            (78, 'Это статуэтка из перистого агата, изображающая тираннозавра.',
             'из суглинка. На нём кодекс.'),
        ):
            result = replay('classicTown1', 'lex3p'+str(page))[1]
            assert result.startswith(sentence) and result.endswith(end), result
            assert 'вырезали' not in result, result
    finally:
        g[b'clear_subjects']()


def early_inlays(replay):
    for page, evidence in (
        (47, ('Это большой стальной кинжал.', 'прямоугольные кабошоны из огненного агата.',
              'умело выполненное изображение из розового нефрита. На нём лаймы.')),
        (56, ('Это железная кольчуга.', 'Заклёпки из платины. Украшения из кости дральты.',
              'из рогового серебра. На нём два трона.', 'из талька. На нём миндаль.')),
        (81, ('Это стол из кости человека.', 'Выступающие шипы из копыта лошади.',
              'из кости собаки. На нём четыре рогатые дыни.')),
        (86, ('Это скипетр из зелёного нефрита.', 'сардониксов столовой огранки.',
              'Подвесные кольца из пейзажной яшмы.', 'из копыта буйвола. На нём три побега спаржи.')),
    ):
        result = replay('classicTown1', 'lex3p'+str(page))[1]
        assert all(term in result for term in evidence), result


def dated_expulsions(replay):
    # Some type 11 captions include an ordinal, an organization and a site.
    # Both the caption itself and the surrounding sentence need translation.
    seen = Counter()
    for page in ('lex9p0', 'lex9p1'):
        archive = page+'.txt'
        before = Page(W/'screens/classicTown1'/archive).paras
        later = Page(W/'screens/classicTown5'/archive).paras
        current = replay('classicTown1', page)
        for i, entry in enumerate(before):
            if len(entry.full) == 3 and 'Изгнание ' in entry.full[1] and ' in ' in entry.full[1]:
                assert entry.links == later[i].links, (page, i)
                expected = past_caption(later[i].text)
                assert current[i] == expected, (page, i, current[i], expected)
                seen['plain' if entry.full[1].startswith('The Изгнание ') else 'numbered'] += 1
    assert seen == {'plain': 121, 'numbered': 78}, seen


def partial_identities(replay):
    # A previous formatter mistook "formed a false friendship" for the
    # foundation of a community. Compare both people with the English run.
    for stem, index, first, second, scene in (
        ('1p1023', 9, 'Зото Скакуностолова', 'к Ато Гибонаходову', 'Направленном Лесе'),
        ('1p1069', 8, 'Фамиме Гибопылова', 'к Муйа Цветоакулову', 'Солнцетрясе'),
        ('1p1651', 22, 'Ковема Цветохолмова', 'к Каммат Ротопапоротниковой', 'Амане Деянотрясинова'),
        ('1p1018', 26, 'Ковема Пучковратова', 'к эльфу по имени Ифери Тироюдолов', 'Фамиме Гибопылова'),
        ('1p1069', 14, 'Ковема Пучковратова', 'к Ифери Тироюдолову', 'Фамиме Гибопылова'),
        ('2p25', 304, 'Мелбил Бумагооборков', 'к дварфу по имени Теккуд Тупометаллов', 'Локум Искатеколесова'),
    ):
        src, mixed = [Page(W/'screens'/('tryWorldBook'+str(w))/('lex'+stem+'.txt')).paras[index] for w in (4, 10)]
        assert src.links == mixed.links and 'formed a false friendship with' in src.text, (src.text, mixed.text)
        result = replay(10, 'lex'+stem)[index]
        for part in (first, second, scene, 'втирается в доверие', 'чтобы выведать тайны в'):
            assert part in result, result
        assert 'основывает' not in result and result.count('«') == result.count('»'), result


def partial_journeys(replay):
    for page, index, name in ((1337, 9, 'Ририли Флейтоскользова'), (1458, 12, 'Лида Брызгорыкова'),
                              (1629, 25, 'Горбе Путемятнов')):
        result = replay(7, 'lex1p'+str(page))[index]
        assert result.endswith(name+' поселяется в Сырокрасе, чтобы заняться наукой.'), result
        assert 'сообщество' not in result, result
    for page, index, name in (('1p1487', 8, 'Буромерц'), ('1p1487', 10, 'Силообиталище'), ('2p103', 11, 'Буромерц')):
        result = replay(6, 'lex'+page)[index]
        assert result.endswith('во время паломничества посещает поселение «'+name+'».'), result
    for page, index, book, person in ((1458, 19, 'Вопросы о труде', 'Лида Брызгорыкова'),
                                      (423, 18, 'Книга. Осадки', 'Райали Спиночудова'),
                                      (670, 14, 'Раздумья. Противоречие', 'Кестинг Греболовушкова')):
        result = replay(10, 'lex1p'+str(page))[index]
        assert result.endswith('«'+book+'» остаётся на хранении в здании «Поэтический Бастион» '
                               'в поселении «Сырокрас». На хранение передаёт '+person+'.'), result


def partial_attacks(replay):
    for world, page, index, phrase, ending in (
        (13, 1024, 6, 'Моном Лучегробницева погибает в бою. Убийца — сиреневое исчадие',
         'в Бежевых Метелях. Орудие убийства — «Обезьяны Увлажняет — Плеть Ангелов».'),
        (13, 1529, 8, 'Катет Шлеморифмова погибает в бою. Убийца — сиреневое исчадие',
         'в Порывоколоколе. Орудие убийства — «Обезьяны Увлажняет — Плеть Ангелов».'),
        ('tryBook7', 154, 16, 'Иво Циклонокорова погибает от выстрела.', 'Стреляет гоблин Нако Дьяволопрозрениов. Это происходит в Гранитном Холме.'),
        ('tryBook7', 214, 10, 'Зом Извергокрабов становится жертвой убийства.', 'Убийца — Оснун Вспышкочудовищев. Это происходит в Славодьяволах.'),
        (6, 1750, 16, 'Хмурый убивает дварфа Иден Мешкопитов.', 'Орудие убийства — «Омытые Шрамы». Это происходит в Бежевых Метелях.'),
        (6, 1015, 21, 'Ур Бродолиова одерживает верх в схватке.', 'Противник — Эм Клеветоподатова.'),
    ):
        result = replay(world, 'lex1p'+str(page))[index]
        assert phrase in result and result.endswith(ending), result


def partial_rulers(replay):
    for page, index, faction in ((104, 12, 'Яркие Пауки'), (76, 4, 'Искусственный Бич')):
        result = replay('tryBook7', 'lex1p'+str(page))[index]
        assert result.endswith('получает должность «повелитель зверей» в сообществе «'+faction+'».'), result
    money = replay('tryBook7', 'lex1p77')[22]
    assert 'на посту повелителя зверей в сообществе «Искусственный Бич» начинает присваивать' in money, money
    for page, index in (('1p653', 11), ('7p72', 28)):
        result = replay(6, 'lex'+page)[index]
        assert 'Апуг Уздомерцева становится баронессой сообщества «Облачная Коалиция».' in result, result
        assert 'Её назначает' in result and result.endswith('Усел Бечёвкореков, сдержав своё обещание.'), result
    for page, index, term in (('1p261', 13, 5), ('1p327', 6, 7), ('7p87', 25, 7)):
        result = replay(7, 'lex'+page)[index]
        assert 'суд в Полосатой Коалиции по итогам постоянного наблюдения за заговорщиками осуждает' in result, result
        assert result.endswith(f'на срок в {term} лет.'), result


def partial_local_events(replay):
    for page, index, person in ((107, 4, 'Кола Гладкобашнова'), (32, 6, 'Месттоса Бумагоремеслова')):
        result = replay('tryBook6', 'lex1p'+str(page))[index]
        assert result.endswith('члены сообщества «Искусственный Бич» вмуровывают в жуткую колонну тело '
                               +person+' и тела других погибших в Тихокирке.'), result
    for page, index in ((144, 4), (160, 6), (176, 4)):
        result = replay('tryBook6', 'lex1p'+str(page))[index]
        assert 'состязание по метанию короткого меча в Тихокирке' in result, result
        assert 'Число участников — 7. Среди них —' in result and 'Победитель —' in result, result
    for page, index, venue, site in (('1p1099', 6, 'Бронзовое Брюхо', 'Хомуте Заклинает'),
                                     ('2p33', 250, 'Паучий Пекарь', 'Кудрегрозе'),
                                     ('8p69', 5, 'Ужин Помощи', 'Сырокрасе')):
        result = replay(10, 'lex'+page)[index]
        assert result.endswith('проигрывается и влезает в долги в заведении «'+venue+'» в '+site+'.'), result


def partial_masks(replay):
    for world, page, index, identity, org in (
        ('tryBook6', 127, 15, 'поэт Моном Натискомостова', 'Праведное Золото'),
        ('tryBook7', 127, 15, 'поэт Моном Натискомостов', 'Праведное Золото'),
        ('tryBook6', 152, 9, 'поэт Делер Цветолатуннов', 'Праведное Золото'),
        ('tryBook7', 83, 8, 'охотник на чудовищ Нако Сонночудовищева', 'Яркие Пауки'),
    ):
        result = replay(world, 'lex1p'+str(page))[index]
        assert 'под именем «'+identity+' из сообщества "'+org+'"» заводит мнимую дружбу с' in result, result
    for world, page, index, pronoun, group in (
        ('tryBook6', 127, 7, 'он', 'Праведное Золото'),
        ('tryBook6', 152, 11, 'он', 'Яркие Пауки'),
        ('tryBook6', 83, 5, 'она', 'Яркие Пауки'),
        (6, 1127, 7, 'оно', 'Редкие Империи'),
    ):
        result = replay(world, 'lex1p'+str(page))[index]
        assert 'убеждает членов сообщества «'+group+'», будто '+pronoun+' —' in result, result
        assert result.endswith(' из сообщества "'+group+'"».'), result


def partial_topics(replay):
    # A partial phrase must express the same idea as the complete English event.
    original = replay(3, 'lex1p1047')
    partial = replay(6, 'lex1p1047')
    for index in (11, 15, 18, 24, 25):
        assert partial[index] == original[index] and 'впервые в истории' in partial[index], partial[index]
    for world, page, phrase in (
        ('tryBook6', 31, 'в облике муравья-рабочего. Этот образ связывали с животными.'),
        (6, 109, 'в виде скелета дварфа женского пола. Этот образ связывали с вулканами'),
        (6, 141, 'в виде скелета человека мужского пола. Этот образ связывали с бурями'),
        (7, 110, 'в виде скелета дварфа мужского пола. Этот образ связывали со смертью.'),
    ):
        result = replay(world, 'lex1p'+str(page))[0]
        assert phrase in result and result.count('«') == result.count('»'), result


def earlier_histories(replay):
    for folder, totals in (
        ('tryBook6', (426, 9563, 17342, 772)),
        ('tryBook7', (426, 9563, 17342, 29)),
        ('tryWorldBook6', (3085, 72856, 120750, 356)),
        ('tryWorldBook7', (3625, 91794, 151629, 638)),
        ('tryWorldBook10', (486, 22568, 42948, 251)),
        ('tryWorldBook13', (3085, 72856, 120750, 19)),
    ):
        recorded_pages(replay, archive=folder, expected=totals)


def loaded_titles():
    replay = written_replay(1)
    for page, title in ((100, 'Жестокие Кочегары для учащихся'), (1000, 'Приливы в лучшем виде')):
        for index, result in enumerate(replay('classicBooks2', 'lex4p'+str(page))):
            assert result.count('«') == result.count('»'), (page, index, result)
            if index in (0, 2, 3):
                assert '«'+title+'»' in result, result


def written_replay(which):
    # Rebuild actual artifact -> content -> title links from the corresponding
    # read-only save. Only a sole work with an unchanged cover supplies a title.
    from test_saved_books import CASES
    from test_subjects import records
    lua, g, tr, _ = initial()
    register_library(lua, g, which)
    rows = records(CASES[which][0])
    works = {int(r[1]): enc(r[2]) for r in rows if r[0] == 'book'}
    copies = [r for r in rows if r[0] == 'copy']
    assert len({r[1] for r in copies}) == len(copies)
    setup = lua.eval(b"""function()
        local books,art={},{}
        df={global={world={written_contents={all=books},artifacts={all=art}}},
            item_bookst={is_instance=function(_,item) return item.title~='' end},
            written_content={find=function(k) return books[k] end},
            artifact_record={find=function(k) return art[k] end}}
        return function(id,work,cover,title)
            books[work]={id=work,title=title}
            art[id]={id=id,item={title=cover,improvements={{contents={[0]=work,1}}}}}
        end
    end""")()
    for _, aid, wid, cover, *_ in copies:
        title = works[int(wid)]
        assert not cover or enc(cover) == title
        setup(int(aid), int(wid), enc(cover), title)
    # The archive renderer uses Lua arrays starting at 1 for words and
    # zero-based link IDs, while DF starts both arrays at zero.
    translate = lua.eval(b"""function(fn,g)
        return function(box)
            local link=box.link[box.word[1].link_index]
            local work=link and link.type==3 and g.codex_title(link.id) or nil
            return fn(box,nil,work)
        end
    end""")(tr[b'translate'], g)
    return legend_replay(lua, {b'translate': translate})


def embedded_work_titles():
    render = written_replay(1)
    for page, title in (
        (120, 'Город и другие темы'),
        (1552, 'Дайте мне сообщество "Орден Леопардов"'),
        (1612, 'Особые Леса без прикрас'),
        (1652, 'Монастырь и многое другое'),
        (177, 'Знаток человека'),
        (1802, 'Просто о башне'),
        (1975, 'Подлинная суть поселения "Птицепроклятие"'),
    ):
        result = render('classicBooks2', 'lex4p'+str(page))[2]
        assert '«'+title+'»' in result and not re.search('[a-zA-Z]', result), result
    for folder in ('classicBooks2', 'classicBooks3', 'classicBooks3Check'):
        for page in (67, 71, 148, 676):
            result = render(folder, 'lex4p'+str(page))[2]
            assert 'восстаёт из мёртвых в облике мрачного мясника в поселении' in result, result
    result = render('classicBooks3', 'lex4p61')[2]
    assert 'завершено строительство участка «Мост Добродетели» дороги «Путь Освобождения». Он соединяет поселения' in result, result


def written_collections():
    # Use the actual work records for collections where an old caption
    # already contains both quotation marks or a partially translated title.
    for folder, which, totals in (
        ('classicBooks2', 1, (1993, 9777, 17884, 7105)),
        ('classicBooks3', 1, (1993, 9777, 17884, 55)),
        ('classicBooks3Check', 1, (52, 282, 694, 4)),
        ('classicLex3', 2, (1298, 6334, 11376, 10)),
        ('classicD1', 3, (1085, 5272, 9373, 4)),
    ):
        recorded_pages(written_replay(which), archive=folder, expected=totals)


def shared_inlays(replay, g):
    # The card and Legends must keep gemstone, hoof, shell and silk in
    # their own improvements even in a multi-material description.
    for number, phrase in (
        (1, 'из подушковидных кабошонов из гранита и копыта буйвола.'),
        (2, 'полосы из шёлка пещерного паука.'),
        (3, 'По краю — овальные кабошоны из полосатого опала.'),
        (5, 'Выступающие шипы из копыта яка.'),
        (6, 'Украшения из копыта буйвола.'),
        (8, 'По краю — круглые кабошоны из изумруда.'),
        (9, 'Подвесные кольца из шёлка гигантского пещерного паука.'),
        (10, 'овальные кабошоны хорошего качества из зелёного нефрита. По краю — овальные кабошоны из микроклина.'),
    ):
        stem = 'lex3p'+str(number)
        desc = Page(W/'screens/tryWorldBook4'/(stem+'.txt')).paras[1]
        assert not desc.links
        expected = dec(g[b'item_inlay'](enc(desc.text)))
        assert phrase in expected, expected
        result = replay(4, stem)[1]
        assert result == expected, (stem, result, expected)
    box = replay('classicTown1', 'lex3p32')[1]
    assert box == (
        'Это кобальтиновая шкатулка-головоломка. Работа безупречна. '
        'Инкрустация — прямоугольные кабошоны из тетраэдрита. Украшения из шёлка пещерного паука. '
        'По краю идут полосы из кости гуся. Выступающие шипы из кости свиньи.'), box


def check(all_pages=False, compare_workshop=False):
    lua, g, tr, f = initial()
    storage(lua, g, f)
    workshops(f)
    instruments(f)
    components(f)
    materials(f)
    reaction_catalogues(lua, g, tr, f)
    site_types(lua, tr)
    replay = legend_replay(lua, tr)
    destinations(replay)
    alliances(replay)
    leadership(replay)
    places(replay)
    casualties(replay)
    conflicts(replay)
    tallies(replay)
    raids(replay)
    disguises(replay)
    trophies(replay)
    expeditions(replay)
    rituals(replay)
    lists_of_people(replay)
    introductions(replay)
    relics(replay)
    engravings(replay)
    recorded_pages(replay, all_pages)
    if all_pages:
        recorded_pages(replay, archive='tryBook5', expected=(426, 9563, 17342, 6655))
        recorded_pages(replay, archive='tryWorldBook2', expected=(1284, 20456, 33345, 294))
        recorded_pages(replay, archive='tryWorldBook8', expected=(451, 17538, 33414, 260))
        recorded_pages(replay, archive='tryBook1', expected=(36, 1406, 3461, 34))
        recorded_pages(replay, archive='tryBook4', expected=(42, 1513, 3372, 19))
    relationships(replay)
    families(replay)
    other_journeys(replay)
    other_sites(replay)
    apprentices(replay)
    captivity(replay)
    mythology(replay)
    courts(replay)
    administration(replay)
    discoveries(replay)
    memorials(replay)
    stolen_goods(replay)
    intrigue(replay)
    immortality(replay)
    wanderers(replay)
    weapons(replay)
    friendships(replay)
    ranks(replay)
    corruption(replay)
    aliases(replay)
    ceremonies(replay)
    book_parts(replay)
    carved_scenes(replay)
    inlays(replay)
    book_quotes(replay)
    caravan_origins(f)
    office_holders(f)
    hospital(f)
    military_stores(f)
    compound_supplies(f)
    plant_bills(f)
    bulk_supplies(f)
    supply_catalogue(f, compare_workshop)
    instrument_counts(f)
    order_captions(f)
    graded_workers(g, f)
    envoys(f)
    petitions(f)
    applicants(f)
    visitors(f)
    welcome_caravans(f)
    trade_news(f)
    mixed_trade(f)
    absent_delegations(f)
    food_shortages(f)
    guild_founding(f)
    royal_household(f)
    expired_mandates(f)
    duty_status(f)
    duty_cancellations(f)
    other_duties(f)
    duty_catalogue(g, f)
    if '--careers' in sys.argv[1:]:
        social_status(lua, g)
    domestic_animals(f)
    hatchlings(f)
    growing_up(f)
    growing_catalogue(f)
    animal_training(f)
    battle_sides(replay)
    study_destinations(replay)
    wounded_figures(replay)
    ambushes(replay)
    apprentice_requests(replay)
    old_rituals(replay)
    old_betrothals(replay)
    old_artifact_name(replay)
    old_eras(replay)
    partial_studies(replay)
    padded_possessives(replay)
    partial_writing(replay)
    partial_memorials(replay)
    partial_festivals(replay)
    partial_deaths(replay)
    partial_family(replay)
    partial_deities(replay)
    unnamed_scrolls(replay)
    library_rituals(replay)
    library_symbols(replay)
    library_thefts(replay)
    library_settling(replay)
    if '--libraries' in sys.argv[1:]:
        libraries(lua, g, tr)
    annotated_titles(lua, g, tr)
    quoted_artifacts(replay)
    old_book_topics(replay)
    quoted_covers(replay)
    old_mixed_covers(lua, g, tr)
    old_chapters(replay)
    old_lineage(replay)
    risen_figures(replay)
    if '--town' in sys.argv[1:]:
        old_towns(lua, g, tr)
    quoted_societies(replay)
    archived_blackmail(replay)
    risen_biographies(replay)
    changes_of_form(replay)
    grisly_mounds(replay)
    collective_journeys(replay)
    new_governments(replay)
    incorporation(replay)
    bare_casualties(replay)
    archived_relatives(replay)
    wild_journeys(replay)
    scholars(replay)
    changes_with_creators(replay)
    food_raids(replay)
    undead_raids(replay)
    repeated_raiders(replay)
    raid_conflicts(lua, g)
    creature_biographies(replay)
    combined_creatures(replay)
    trade_boxes(replay)
    sentenced_figures(replay)
    plot_pressure(replay)
    repeated_conspirators(replay)
    possessive_roles(replay)
    restored_titles(replay)
    related_casualties(replay)
    retreats(replay)
    recovered_objects(replay)
    additional_links(replay)
    additional_spheres(replay)
    threatened_comrades(replay)
    old_generated_captions(replay)
    retold_deaths(replay)
    old_action_titles(replay)
    troll_partners(replay)
    night_creators(replay, g)
    other_night_creatures(replay, g)
    site_raiders(replay)
    traded_equipment(replay, g)
    reanimated_figures(replay)
    other_arrivals(replay)
    weapons_on_site_pages(replay)
    memorial_materials(replay)
    cursed_figures(replay)
    recruited_scouts(replay)
    tribute_and_power(replay)
    seized_artifacts(replay)
    performances(replay)
    retold_victories(replay)
    numbered_limbs(replay)
    dated_event_captions(replay)
    creature_namespaces()
    night_targets(replay)
    early_item_captions(replay)
    early_kill_totals(replay)
    early_ceremonies(replay)
    early_motifs(replay)
    engraved_scroll(replay)
    early_instruments(replay)
    early_figurines(lua, g, tr)
    early_inlays(replay)
    dated_expulsions(replay)
    partial_identities(replay)
    partial_journeys(replay)
    partial_attacks(replay)
    partial_rulers(replay)
    partial_local_events(replay)
    partial_masks(replay)
    partial_topics(replay)
    if '--earlier' in sys.argv[1:]:
        earlier_histories(replay)
    loaded_titles()
    embedded_work_titles()
    if '--written' in sys.argv[1:]:
        written_collections()
    shared_inlays(replay, g)


if __name__ == '__main__':
    check('--archives' in sys.argv[1:], '--workshop' in sys.argv[1:])
    if '--native' in sys.argv[1:]:
        native_legends()
    if '--people' in sys.argv[1:]:
        people_pages()
    if '--sites' in sys.argv[1:]:
        site_pages()

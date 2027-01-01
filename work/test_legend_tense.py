"""Replay dated events with real name links, including old and mixed pages."""
import re
from common import W, enc, dec, read
from test_grammar import lua_init
from test_legoffline import page_renderer


def page(number, source='classicPeople4'):
    return read(W/'screens'/source/f'lex1p{number}.txt')


def figures(lua):
    # Page indices are not historical IDs. Verify every ID against the
    # corresponding recorded heading and a real link in that biography.
    records = {}
    for number, ident in ((2513,2513), (4547,4547), (1108,1108), (8721,8744),
                          (10003,10041), (15079,15202), (10302,10343)):
        text = page(number)
        name, sex = re.match(r'^([^,]+), "[^"]+", \(([жм])\.\)', text).groups()
        assert f'\t0\t{ident}\t{name.split()[0]}\n' in text, (name, ident)
        records[ident] = int(sex == 'м')
    set_figures(lua, records)


def set_figures(lua, records):
    lua.eval(b'''function(data)
        local ids,figures={},{}
        for id in pairs(data) do ids[#ids+1]=id end
        table.sort(ids)
        for i,id in ipairs(ids) do figures[i-1]={id=id,sex=data[id]} end
        setmetatable(figures,{__len=function() return #ids end})
        df={global={world={history={figures=figures}}}}
    end''')(lua.table_from(records))


def checked_translate(lua, translate):
    # page_renderer retains the original metadata for output. Check the
    # actual Lua objects as well as the serialized page on both passes.
    return lua.eval(b'''function(translate)
        return function(box,journal,work,card,header)
            local keys,links={},{}
            for i,w in ipairs(box.word) do keys[i]=w.link_index end
            for i,k in pairs(box.link) do links[i]={k.type,k.id} end
            translate(box,journal,work,card,header)
            assert(#box.word==#keys)
            for i,w in ipairs(box.word) do assert(w.link_index==keys[i]) end
            for i,k in pairs(box.link) do
                assert(k.type==links[i][1] and k.id==links[i][2])
            end
            for i in pairs(links) do assert(box.link[i]) end
        end
    end''')(translate)


def check():
    lua, _, g, h = lua_init()
    render = page_renderer(lua)
    tr = checked_translate(lua, h[b'translate'])
    terms = g[b'terms'][b'past']
    assert [dec(terms[enc('гибнет')][n]) for n in range(1,5)] == ['погиб','погибла','погибло','погибли']
    links = 0

    def replay(source):
        nonlocal links
        first = dec(render(enc(source),tr))
        second = dec(render(enc(first),tr))
        def metadata(s):
            return [line.split('\t',8)[:8] for line in s.rstrip('\n').split('\n')[1:]]
        def text(s):
            return ' '.join(' '.join(line.split('\t',8)[-1] for line in s.splitlines()[1:]).split())
        assert metadata(source) == metadata(first) == metadata(second)
        assert text(first) == text(second), source.splitlines()[0]
        links += len({row[5] for row in metadata(first) if row[5] != '-1'})
        return text(first)

    # Without a world, the heading may identify the subject but not other actors.
    source = page(2513,'classicPeopleDetail1')
    offline = replay(source)
    assert 'Стасост Осурар издалека заявила свои права' in offline
    assert 'Усбу Нгосооза заводит мнимую дружбу' in offline
    figures(lua)
    story = replay(source)
    for phrase in ('В 107-м году Стасост Осурар развелась с Аслотом Теллоаслотом.',
                   '108 года Стасост Осурар издалека заявила свои права на Тень Топит.',
                   '115 года Стасост Осурар проигралась в заведении «Финик Наведения Моста» в Кузнезне и влезла в долги.',
                   '119 года Усбу Нгосооза завёл мнимую дружбу',
                   'мумия-человек Бекор Омоденкот вернул Стасост Осурар из мира мёртвых'):
        assert phrase in story, phrase
    original = page(2513,'classicPeople1')
    assert '\tdivorced\n' in original and '\tclaimed\n' in original
    mixed = replay(original)
    for phrase in ('В 107 году развелись','на артефакт «Тень Топит» заявила права',
                   'потерпела убытки','и влезла в долги.','вернул из мира мёртвых'):
        assert phrase in mixed, phrase
    assert 'Усбу Нгосооза завёл мнимую дружбу' in replay(page(4547))
    assert 'Бекор Омоденкот вернул' in replay(page(1108))
    assert 'Грядущее Брезжит — Дурной убило' in replay(page(143))
    festival = replay(page(10020))
    assert 'Хитросплетение Прав устроило забег' in festival and 'Победу одержала Тоде Лубомбоса.' in festival
    intrigue = replay(page(10003))
    assert 'Русна Джулосмкуемер неверно оценил обстановку и прибегнул к угрозам.' in intrigue
    assert 'Эриб Каттенрерит из уважения к закону ответила отказом.' in intrigue
    assert 'по найму участвовал в сражении «Штурм Хваток»' in replay(page(10302))

    def row(*spans):
        rows = ['page']
        for i,(kind,idx,s) in enumerate(spans):
            link = -1 if kind == -1 else i
            rows.append(f'{i}\t0\t{int(i==0)}\t0\t0\t{link}\t{kind}\t{idx}\t{s}')
        return replay('\n'.join(rows))

    def plain(s):
        return (-1,-1,s)
    date, who = plain('В 52 году'), (0,2513,'Стасост Осурар')
    assert row(date,who,plain('независимо от других описывает, как меняется продолжительность дня.')).endswith(
        'описала, как меняется продолжительность дня.')
    assert row(date,who,plain('пишет сочинение «Кто убивает дракона?» в'),(1,86,'Кузнезне.')).endswith(
        'написала сочинение «Кто убивает дракона?» в Кузнезне.')
    assert row(date,(6,82,'Гранитные Лодки'),plain('устраивают забег в'),(1,86,'Кузнезне.')).endswith(
        'Гранитные Лодки устроили забег в Кузнезне.')
    other, town = (0,1108,'Бекор Омоденкот'), (1,86,'Кузнезне')
    assert row(plain('В 52 году после выступления в'),town,who,plain('и'),other,
               plain('становятся друзьями благодаря общему увлечению поэзией.')).endswith(
        'стали друзьями благодаря общему увлечению поэзией.')
    assert row(date,(0,2513,'Стасост Осурар,'),plain('после того как умирает'),(0,1108,'Бекор Омоденкот,'),
               plain('наследует реликвию рода.')).endswith(
        'после того как умер Бекор Омоденкот, унаследовала реликвию рода.')
    instrumental = (0,1108,'Бекором Омоденкотом')
    assert row(plain('В 52 году после победы над'),instrumental,who,plain('забирает'),
               (2,18,'Тень Топит'),plain('как трофей.')).endswith('забрала Тень Топит как трофей.')
    assert row(plain('В 52 году артефакт'),(2,18,'«Кто говорит?»'),plain('получает имя от'),
               (0,2513,'Стасост Осурар.')).endswith('«Кто говорит?» получил имя от Стасост Осурар.')
    assert row(date,who,plain('восстала из мёртвых в облике мумии. Вечный покой нарушает'),other,
               plain('в поселении'),town).endswith('Вечный покой нарушил Бекор Омоденкот в поселении Кузнезне')
    assert row(date,other,plain('начал передавать'),who,plain('часть денег.'),who,plain('встречается с'),
               instrumental,plain('и пользуется полномочиями на посту «управляющий» в сообществе'),
               (6,82,'«Гранитные Лодки».')).endswith(
        'встретилась с Бекором Омоденкотом и воспользовалась полномочиями на посту «управляющий» в сообществе «Гранитные Лодки».')
    assert row(plain('В 52 году в'),town,plain('все начинают подозревать неладное, заметив, что'),
               who,plain('совсем не стареет.')).endswith(
        'все начали подозревать неладное, заметив, что Стасост Осурар совсем не стареет.')
    assert row(plain('В 52 году в'),town,who,plain('охватывает зловещее вдохновение.')).endswith(
        'охватило зловещее вдохновение.')
    assert row(date,other,plain('предложил бессмертие.'),who,
               plain('из зависти не желает мириться со смертью и соглашается.')).endswith(
        'Стасост Осурар из зависти не желала мириться со смертью и согласилась.')
    assert row(date,who,plain('в ужасе думает о том, что ждёт после смерти. '
                             'Желание любой ценой продлить жизнь становится навязчивым.')).endswith(
        'в ужасе думала о том, что ждёт после смерти. Желание любой ценой продлить жизнь стало навязчивым.')
    assert row(date,who,plain('в знак власти в сообществе'),(6,82,'«Гранитные Лодки»'),
               plain('получает'),(3,18,'«Знак»')).endswith('получила «Знак»')
    assert row(plain('В 122 году тело'),who,plain('оживляет'),(0,1108,'Бекор Омоденкот.')).endswith(
        'Стасост Осурар оживил Бекор Омоденкот.')
    assert row(date,who,plain('участвует в сражении  ')).endswith('Стасост Осурар участвовала в сражении')
    assert row(date,(0,99999,'Мира'),plain('участвует в сражении.')).endswith('Мира участвует в сражении.')
    assert row(plain('Автор —'),who,plain('живёт в крепости.')).endswith('живёт в крепости.')
    assert row(date,who,(3,37,'Становится темно.')).endswith('Становится темно.')
    assert row(date,who,plain('стала шахтёром.')).endswith('стала шахтёром.')
    print(f'Legends tense: 8 full pages, link metadata and second pass verified ({links} link spans with repeats).')


if __name__ == '__main__':
    check()

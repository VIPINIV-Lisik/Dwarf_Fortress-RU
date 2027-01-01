"""Storytelling, contests and processions, including ambiguous and stale records."""
from legend_fixture import fixture as scenario, plain, runtime


def fixture():
    return scenario("""
        function name(adj,noun,plural)
            return {has_name=true,nickname='',first_name='',language=2,
                words=vector(-1,-1,adj,-1,-1,noun,-1),
                parts_of_speech=vector(0,0,2,0,0,plural and 1 or 0,0)}
        end
        local function named(id,s,sex)
            return {id=id,sex=sex,race=0,name={has_name=true,nickname='',value=s}}
        end
        town=named(40,'киксиосплек')
        town.type=5
        town.flag={HAS_MARKET=false}
        first=named(307,'тикес зекдуэдин',1)
        second=named(412,'миструм кандошал',0)
        show={type=1,reference=12,reference2=-1,reference3=-1,reference4=-1,start_year_tick=138400}
        occasion={id=4,site=40,name=name(2029,1831),schedule=vector(show)}
        host={id=9,type=0,name=name(1264,341),occasion_info={occasions=vector(occasion)}}
        form={id=12,name=name(2194,2040,true)}
        event={id=498,kind=81,entity=9,site=40,occasion=4,schedule=0,region=-1,layer=-1,
               year=5,seconds=138400,getType=function(s) return s.kind end}
        world={entities={all=vector(host)},world_data={sites=vector(town)},
            history={figures=vector(first,second),events=vector(event)},
            musical_forms={all=vector(form)},raws={creatures={all=vector({name={[0]='человек'}})}}}
        df={global={world=world},history_event_type={[81]='PERFORMANCE',[82]='COMPETITION',
                [83]='PROCESSION',[84]='CEREMONY'},
            occasion_schedule_type={[0]='DANCE_PERFORMANCE',[1]='MUSICAL_PERFORMANCE',[2]='POETRY_RECITAL',
                [3]='STORYTELLING',[7]='FOOT_RACE',[10]='WRESTLING_COMPETITION',[11]='THROWING_COMPETITION',
                [4]='DANCE_COMPETITION',[5]='MUSICAL_COMPETITION',[6]='POETRY_COMPETITION',[12]='GLADIATORY_COMPETITION',
                [13]='PROCESSION',[14]='CEREMONY'}}
        scr={histfigs=vector(412,307),sites=vector(40),entities=vector(9)}
        page={mode=6,index=0}
    """)


date = plain('В середине лета 5 года')
group = (6, 9, 'Праведное Золото')
site = (1, 40, 'Потрясённой Приманке')
heading = 'В середине лета 5-го года цивилизация «Праведное Золото» '
occasion = 'в рамках события «Творческое Празднество».'
performance = [date, group, plain('устраивает исполнение «Праздничные Рифмы» в'), site, plain(occasion)]


def music():
    run, render = fixture()
    expected = heading + 'устроила в селении Киксиосплек выступление музыкантов в стиле «Праздничные Рифмы» на празднике «Творческое Празднество».'
    assert render(performance) == expected, render(performance)
    run('page.mode=2')
    assert render(performance) == expected
    run('world.dance_forms={all=vector(form)};show.type=0')
    dance = expected.replace('музыкантов', 'танцоров')
    assert render(performance) == dance, render(performance)
    run('world.poetic_forms={all=vector(form)};show.type=2')
    verse = [date, group, plain('устраивает декламацию «Праздничные Рифмы» в'), site, plain(occasion)]
    assert render(verse) == expected.replace('выступление музыкантов в стиле', 'чтение стихов в форме')
    run('show.type=3;show.reference=-1')
    stories = [date, group, plain('устраивает чтение историй в'), site, plain(occasion)]
    assert render(stories) == expected.replace('выступление музыкантов в стиле «Праздничные Рифмы»', 'чтение рассказов')
    run('show.reference=37')
    assert heading not in render(stories)


def guards():
    run, render = fixture()
    before = 'В середине лета 5 года Праведное Золото устроило исполнение «Праздничные Рифмы» в Потрясённой Приманке ' + occasion
    assert render(performance, repeat=2) == before + ' ' + before
    for bad, restore in [
        ('event.entity=11', 'event.entity=9'), ('event.site=41', 'event.site=40'),
        ('event.occasion=0', 'event.occasion=4'), ('event.schedule=1', 'event.schedule=0'),
        ('event.year=6', 'event.year=5'), ('event.seconds=138401', 'event.seconds=138400'),
        ('event.id=-1', 'event.id=498'), ('occasion.site=41', 'occasion.site=40'),
        ('form.name.nickname="player"', 'form.name.nickname=""'),
        ('occasion.name.nickname="player"', 'occasion.name.nickname=""'),
        ('host.name.nickname="player"', 'host.name.nickname=""'),
        ('town.name.nickname="player"', 'town.name.nickname=""'),
        ('scr.entities[0]=10', 'scr.entities[0]=9'), ('page.mode=1', 'page.mode=6'),
        ('show.type=99', 'show.type=1'), ('show.reference=0', 'show.reference=12'),
        ('show.reference2=11', 'show.reference2=-1'), ('show.reference4=11', 'show.reference4=-1'),
        ('show.features=vector({feature=16,reference=-1})', 'show.features=nil'),
        ('world.history.events=vector(event,event)', 'world.history.events=vector(event)'),
        ('world.history.events=vector()', 'world.history.events=vector(event)'),
    ]:
        run(bad)
        assert render(performance) == before, bad
        run(restore)
    for slot, replacement in [
        (0, plain('В середине лета 6 года')), (1, (6, 9, 'Другое имя')),
        (2, plain('устраивает исполнение «Летние Рифмы» в')), (3, (4, 40, 'Равнине')),
        (3, (1, 40, 'Потрясённой Приманке. Затем гости ушли.')),
        (3, (1, 40, 'Потрясённой Приманке 123')), (3, (1, 40, 'Settlement Name')),
        (4, plain(occasion + ' Позже ведущий ушёл.')), (4, plain('в рамках события «Другой Праздник».')),
    ]:
        row = performance.copy()
        row[slot] = replacement
        assert heading not in render(row), row
    assert render(performance).startswith(heading)
    run('event.kind=82')
    assert render(performance, reset=False) == before
    run('event.kind=81')
    assert render(performance).startswith(heading)
    run("""occasion.schedule=vector(show,show);event.schedule=1""")
    assert render(performance, reset=False) == before


def partial_index():
    _, grammar, _, _ = runtime()
    run, render = fixture()
    run("""local records={event}
        local ignored={kind=999,getType=event.getType}
        for i=2,2049 do records[i]=ignored end
        world.history.events=vector(table.unpack(records))""")
    assert heading not in render(performance)
    grammar[b'chronicle'][b'step']()
    assert render(performance, reset=False).startswith(heading)
    run('world.history.events[2048]=event')
    assert heading not in render(performance)
    grammar[b'chronicle'][b'step']()
    assert heading not in render(performance, reset=False)


race = [date, group, plain('устраивает забег в'), site, plain(occasion + ' Участники:'),
        (0, 307, 'Тикес Зекдуэдин'), plain('и'), (0, 412, 'Миструм Кандошал.'),
        plain('Победу одерживает'), (0, 412, 'Миструм Кандошал.')]


def contests():
    run, render = fixture()
    run('event.kind=82;show.type=7;show.reference=-1;event.competitor_hf=vector(307,412);event.winner_hf=vector(412)')
    expected = heading + ('провела в селении Киксиосплек забег на празднике «Творческое Празднество». '
                          'Участники — Тикес Зекдуэдин и Миструм Кандошал. Победила Миструм Кандошал.')
    for mode, index in [(6,0), (2,0), (1,0), (1,1)]:
        run(f'page.mode={mode};page.index={index}')
        assert render(race) == expected, render(race)
    run('event.winner_hf=vector(307)')
    assert heading not in render(race)
    male = race[:-1] + [(0, 307, 'Тикес Зекдуэдин.')]
    assert render(male) == expected.replace('Победила Миструм Кандошал.', 'Победил Тикес Зекдуэдин.')
    run('show.type=10')
    assert heading not in render(male)
    wrestle = male.copy()
    wrestle[2] = plain('устраивает состязание по борьбе в')
    assert 'состязание по борьбе на празднике' in render(wrestle)
    run('event.winner_hf=vector(307,412)')
    assert heading not in render(wrestle)
    run('event.winner_hf=vector(307);event.competitor_hf=vector(412,307)')
    assert heading not in render(wrestle)


def short_lists():
    run, render = fixture()
    run('event.kind=82;show.type=7;show.reference=-1;event.competitor_hf=vector(412);event.winner_hf=vector(412)')
    lead = heading + 'провела в селении Киксиосплек забег на празднике «Творческое Празднество». '
    single = race[:4] + [plain(occasion + ' Победу одерживает'), race[-1]]
    assert render(single) == lead + 'Победила Миструм Кандошал.', render(single)
    run('event.competitor_hf=vector(77,131,238,307,412)')
    count = occasion + ' Число участников — 5.'
    listing = race[:4] + [plain(count + ' Победу одерживает'), race[-1]]
    assert render(listing) == lead + 'Число участников — 5. Победила Миструм Кандошал.'
    assert heading not in render(single)
    run('page.mode=1;page.index=1')
    bio = race[:4] + [plain(count + ' Среди них —'), (0, 307, 'Тикес Зекдуэдин.'), *race[-2:]]
    assert render(bio) == lead + 'Число участников — 5. Среди них — Тикес Зекдуэдин. Победила Миструм Кандошал.'
    assert heading not in render(listing)
    run('page.index=0')
    assert heading not in render(bio)
    run('page.index=1;event.competitor_hf[0]=307')
    assert heading not in render(bio)
    run('event.competitor_hf[0]=77;event.competitor_hf[4]=413')
    assert heading not in render(bio)
    run('event.competitor_hf[4]=412;second.name.nickname="player"')
    assert heading not in render(bio)
    run('second.name.nickname=""')
    bio[4] = plain(occasion + ' Число участников — 6. Среди них —')
    assert heading not in render(bio)


def throwing():
    run, render = fixture()
    run("""event.kind=82;show.type=11;show.reference=24;show.reference2=0
        event.competitor_hf=vector(307,412);event.winner_hf=vector(412)
        df.item_type={[24]='WEAPON'}
        weapon={id='ITEM_WEAPON_SWORD_SHORT',name='короткий меч'}
        world.raws.itemdefs={weapons=vector(weapon)}""")
    row = race.copy()
    for label, genitive in [('короткий меч', 'короткого меча'), ('боевой топор', 'боевого топора'),
                            ('кувалда', 'кувалды'), ('копьё', 'копья'), ('цеп', 'цепа')]:
        run(f'weapon.name="{label}"')
        row[2] = plain(f'устраивает состязание по метанию ({label}) в')
        assert f'состязание по метанию {genitive} на празднике' in render(row), render(row)
    run('weapon.name="копьё"')
    assert heading not in render(row)
    run('weapon.name="цеп";show.reference2=1')
    assert heading not in render(row)
    run('show.reference2=0;show.reference=-1')
    assert heading not in render(row)
    run("""show.reference=86;df.item_type[86]='TOOL'
           tool={id='ENT96 INK1_BODY',name='neth case'}
           world.raws.itemdefs.tools=vector(tool)""")
    row[2] = plain('устраивает состязание по метанию (neth case) в')
    assert 'состязание по метанию корпуса инструмента «нэт» на празднике' in render(row), render(row)
    long = [plain('In the midsummer of 5,'), group, plain('held a neth case throwing competition in'), site,
            plain('as part of Творческое Празднество. Competing were'), race[5], plain('and'), race[7],
            (0, 412, 'Миструм Кандошал'), plain('was the victor.')]
    assert 'состязание по метанию корпуса инструмента «нэт» на празднике' in render(long), render(long)
    run('tool.name="old case"')
    assert heading not in render(row)
    run('tool.name="neth case";df.item_type[86]="OTHER"')
    assert heading not in render(row)


def long_pages():
    run, render = fixture()
    run('page.mode=2')
    suffix = 'as part of Творческое Празднество.'
    start = [plain('In the midsummer of 5,'), group, plain('held a performance of Праздничные Рифмы in'), site]
    assert render(start + [plain(suffix)]) == render(performance), render(start + [plain(suffix)])
    run('event.kind=82;show.type=7;show.reference=-1;event.competitor_hf=vector(307,412);event.winner_hf=vector(412)')
    start[2] = plain('held a foot race in')
    raw = start + [plain(suffix + ' Competing were'), race[5], plain('and'), *race[7:8],
                   (0, 412, 'Миструм Кандошал'), plain('was the victor.')]
    result = render(raw)
    assert result.startswith(heading) and result.endswith('Миструм Кандошал одержала победу.'), result
    run('event.competitor_hf=vector(307,412,551,555,600)')
    raw = start + [plain(suffix + ' There were 5 competitors.'), *raw[-2:]]
    result = render(raw)
    assert result.endswith('Число участников — 5. Миструм Кандошал одержала победу.'), result
    assert heading not in render(raw[:-1] + [plain('was the victor. Additional text.')])
    for role in ['человек', 'человек-некромант', 'человек тёмный зомби']:
        caption = f'Миструм Кандошал ({role})'
        raw[-2] = (0, 412, caption)
        assert render(raw).endswith(caption + ' одержала победу.'), render(raw)
    raw[-2] = (0, 412, 'Миструм Кандошал. Затем она ушла.')
    assert heading not in render(raw)
    raw[-2] = (0, 412, 'Лена Кандошал (человек)')
    assert heading not in render(raw)
    raw[-2] = (0, 412, 'могильный вурдалак Миструм Кандошал (око Сенама)')
    assert render(raw).endswith('Миструм Кандошал (могильный вурдалак, око Сенама) одержала победу.'), render(raw)


def old_names():
    run, render = fixture()
    run("""host.name.words[2]=2139;host.name.words[4]=1028;host.name.parts_of_speech[4]=2;host.name.words[5]=1280
        occasion.name.words[2]=-1;occasion.name.words[4]=1017;occasion.name.parts_of_speech[4]=2
        occasion.name.words[5]=2194;occasion.name.words[6]=65;occasion.name.parts_of_speech[6]=1""")
    row = [date, (6, 9, 'Красновато-Бурый Слоновая Кость-Народ'), performance[2], site,
           plain('в рамках события «Гранит-Празднество Болтов».')]
    result = render(row)
    assert 'цивилизация «Красновато-Бурый Костяной Народ»' in result, result
    assert 'на празднике «Гранитное Празднество Болтов».' in result
    run('assert(host.name.parts_of_speech[4]==2 and occasion.name.parts_of_speech[4]==2)')
    row[1] = (6, 9, 'Красновато-Бурый Слоновая Кость-Город')
    assert 'цивилизация' not in render(row)
    run, render = fixture()
    run('form.name.words[2]=-1;form.name.words[4]=1017;form.name.parts_of_speech[4]=2')
    old = performance.copy()
    old[2] = plain('устраивает исполнение «Гранит-Рифмы» в')
    assert 'выступление музыкантов в стиле «Гранитные Рифмы»' in render(old), render(old)
    assert heading not in render(performance)
    run('assert(form.name.parts_of_speech[4]==2)')


def ceremony():
    run, render = fixture()
    run("""event.kind=84;show.type=14;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           show.features=vector(feature(10),feature(9),feature(14))""")
    row = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
           (6, 9, '«Праведное Золото»'), plain('проводит обряд. В программе — изображения, знамёна и воскурение благовоний.')]
    expected = ('В середине лета 5-го года в селении Киксиосплек цивилизация «Праведное Золото» '
                'провела обряд на празднике «Творческое Празднество». '
                'В обряде использовали изображения и знамёна. Участники воскуряли благовония.')
    assert render(row) == expected, render(row)
    run('page.mode=2')
    assert render(row) == expected
    run('show.features[0].reference3=11')
    assert '5-го года' not in render(row)
    run('show.features[0].reference3=-1')
    run('show.features[0].feature=16')
    assert '5-го года' not in render(row)
    run('show.features[0].feature=10;show.type=13')
    assert '5-го года' not in render(row)
    run('show.type=14;event.kind=83')
    assert '5-го года' not in render(row)


def parade():
    run, render = fixture()
    run("""event.kind=83;show.type=13;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           show.features=vector(feature(16),feature(9))
           df.abstract_building_type={[2]='KEEP',[9]='MARKET'}
           palace={id=11,name=name(607,1599),getType=function() return 2 end}
           market={id=23,name=name(-1,797),getType=function() return 9 end}
           market.name.words[6]=2112
           town.buildings=vector(palace,market)""")
    base = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
            (6, 9, '«Праведное Золото»')]
    lead = ('В середине лета 5-го года в селении Киксиосплек цивилизация «Праведное Золото» '
            'устроила шествие на празднике «Творческое Празднество». ')
    details = 'Участники несли свечи и знамёна.'
    def show(route=''):
        return render(base + [plain('устраивает шествие. ' + route + 'В программе — свечи и знамёна.')])
    assert show() == lead + details, show()
    run('show.features=vector(feature(7),feature(16),feature(8),feature(15),feature(10))')
    parade_row = base + [plain('устраивает шествие. В программе — глашатаи во главе шествия, свечи, '
                               'шествие по старшинству, костюмы и изображения.')]
    assert render(parade_row).endswith('Впереди шли глашатаи. Участники в праздничных костюмах '
        'шли по старшинству, неся свечи и изображения.'), render(parade_row)
    run('show.features=vector(feature(16),feature(9))')
    run('show.reference=11;show.reference2=11')
    assert '5-го года' not in show()
    loop = 'Пройдя по всему маршруту, участники шествия возвращаются к месту сбора в Мирном Дворце. '
    assert show(loop) == lead + 'Маршрут начинался и заканчивался у крепости «Мирный Дворец». ' + details, show(loop)
    run('show.reference2=23')
    assert '5-го года' not in show(loop)
    way = 'Путь шествия пролегает от Мирного Дворца до Пряности Кобальта. '
    path = 'Путь пролегал от крепости «Мирный Дворец» до рынка «Пряность Кобальта». '
    assert show(way) == lead + path + details, show(way)
    assert '5-го года' not in show(way.replace('Дворца', 'Храма'))
    assert '5-го года' not in show(way + 'Позже прибыли гости. ')
    run('market.name.nickname="player"')
    assert '5-го года' not in show(way)
    run('market.name.nickname="";show.reference2=24')
    assert '5-го года' not in show(way)
    run('show.reference2=23;page.mode=2')
    long = [plain('In the midsummer of 5,'), group, plain('held a procession in'), site,
            plain('as part of Творческое Празднество. It started at Мирный Дворец and ended at Пряность Кобальта. '
                  'The event featured candles and banners.')]
    assert render(long) == heading + 'устроила в селении Киксиосплек шествие на празднике «Творческое Празднество». ' + path + details, render(long)
    run('show.reference2=11')
    assert heading not in render(long)


def arts():
    run, render = fixture()
    run("""event.kind=84;show.type=14;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           world.poetic_forms={all=vector({id=25,name=name(607,1599)})}
           world.dance_forms={all=vector({id=12,name=name(398,1593)})}
           show.features=vector(feature(4,12),feature(9),feature(3,25),feature(5,12))""")
    row = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
           (6, 9, '«Праведное Золото»'),
           plain('проводит обряд. В программе — исполнение «Праздничные Рифмы», знамёна, '
                 'декламация «Мирный Дворец» и исполнение «Отвратительная Цитадель».')]
    details = ('В обряде использовали знамёна. Участники исполняли музыку в стиле «Праздничные Рифмы», '
               'читали стихи в форме «Мирный Дворец» и танцевали в стиле «Отвратительная Цитадель».')
    assert render(row).endswith(details), render(row)
    run('show.features[0].feature=5')
    assert '5-го года' not in render(row)
    run('show.features[0].feature=4;show.features[2].reference=12')
    assert '5-го года' not in render(row)
    run('show.features[2].reference=25;page.mode=2')
    long = [plain('In the midsummer of 5,'), group, plain('held a ceremony in'), site,
            plain('as part of Творческое Празднество. The event featured a performance of Праздничные Рифмы, '
                  'banners, a recital of Мирный Дворец and a performance of Отвратительная Цитадель.')]
    assert render(long) == heading + 'провела в селении Киксиосплек обряд на празднике «Творческое Празднество». ' + details, render(long)
    run('form.name.nickname="player"')
    assert heading not in render(long)


def art_contests():
    run, render = fixture()
    run("""event.kind=82;show.type=5
           event.competitor_hf=vector(307,412);event.winner_hf=vector(412)
           world.poetic_forms={all=vector({id=12,name=name(607,1599)})}
           world.dance_forms={all=vector({id=12,name=name(398,1593)})}""")
    for kind, title, action in [
            (5, 'Праздничные Рифмы', 'состязание музыкантов в стиле'),
            (6, 'Мирный Дворец', 'конкурс стихов в форме'),
            (4, 'Отвратительная Цитадель', 'состязание танцоров в стиле')]:
        run(f'show.type={kind}')
        target = f'{action} «{title}» на празднике «Творческое Празднество».'
        row = [date, group, plain('устраивает в'), site,
               plain(f'состязание «{title}» на празднике «Творческое Празднество». Участники:'), *race[5:]]
        assert target in render(row) and render(row).endswith('Победила Миструм Кандошал.'), render(row)
        long = [plain('In the midsummer of 5,'), group, plain(f'held a competition involving {title} in'), site,
                plain('as part of Творческое Празднество. Competing were'), race[5], plain('and'), race[7],
                (0, 412, 'Миструм Кандошал'), plain('was the victor.')]
        assert target in render(long), render(long)
    run('show.type=5')
    assert heading not in render(row)
    run('show.type=12;show.reference=-1;event.competitor_hf=vector();event.winner_hf=vector()')
    row = [date, group, plain('устраивает гладиаторские бои в'), site,
           plain('на празднике «Творческое Празднество».')]
    assert render(row) == heading + 'провела в селении Киксиосплек гладиаторские бои на празднике «Творческое Празднество».', render(row)
    run('event.winner_hf=vector(307)')
    assert heading not in render(row)


def linked_images():
    run, render = fixture()
    run("""event.kind=84;show.type=14;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           show.features=vector(feature(4,12),feature(10,307),feature(14))""")
    base = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
            (6, 9, '«Праведное Золото»')]
    row = base + [plain('проводит обряд. В программе — исполнение «Праздничные Рифмы, images of'),
                  (0, 307, 'Тикес Зекдуэдин'), plain('» и воскурение благовоний.')]
    wanted = ('В обряде использовали изображения божества по имени Тикес Зекдуэдин. '
              'Участники исполняли музыку в стиле «Праздничные Рифмы» и воскуряли благовония.')
    assert render(row).endswith(wanted), render(row)
    run('show.features[1].reference=412')
    assert '5-го года' not in render(row)
    run('show.features[1].reference=307')
    assert '5-го года' not in render(row[:-1] + [plain('» и воскурение благовоний. Затем гости ушли.')])
    run('show.features=vector(feature(18),feature(2),feature(9),feature(16),feature(10,307))')
    row = base + [plain('проводит обряд. The event featured the sacrifice of предметs, storytelling, '
                        'banners, candles and images of'), (0, 307, 'Тикес Зекдуэдин.')]
    assert '5-го года' in render(row) and render(row).endswith('божества по имени Тикес Зекдуэдин.'), render(row)
    run('page.mode=2;show.features=vector(feature(16),feature(10,307),feature(4,12),feature(9),feature(14))')
    long = [plain('In the midsummer of 5,'), group, plain('held a ceremony in'), site,
            plain('as part of Творческое Празднество. The event featured candles, images of'),
            (0, 307, 'Памнот Клубок Укрытия,'), plain('a performance of Праздничные Рифмы, banners and incense burning.')]
    assert render(long).endswith('Памнот Клубок Укрытия и знамёна. Участники исполняли музыку в стиле «Праздничные Рифмы» и воскуряли благовония.'), render(long)
    run('first.name.nickname="player"')
    assert heading not in render(long)


def throne():
    run, render = fixture()
    run("""show.type=3;show.reference=137
           df.history_event_type[92]='ADD_HF_ENTITY_LINK'
           df.histfig_entity_link_type={[10]='POSITION'}
           earlier={id=137,kind=92,histfig=412,civ=9,position_id=25,link_type=10,year=3,seconds=-1,
                    getType=event.getType}
           throne={id=25,code='MONARCH',name=vector('монарх'),name_male=vector('король'),name_female=vector('королева')}
           host.positions={own=vector(throne)}
           world.history.events=vector(earlier,event)""")
    row = [date, group, plain('рассказывает историю о восшествии человека Миструм Кандошал '
                              'на должность «королева» (Праведное Золото) в 3 году в'), site, plain(occasion)]
    story = 'рассказ о том, как в 3-м году Миструм Кандошал (человек) стала королевой цивилизации «Праведное Золото».'
    assert render(row).endswith(story), render(row)
    for bad, restore in [
            ('earlier.histfig=307', 'earlier.histfig=412'), ('earlier.civ=10', 'earlier.civ=9'),
            ('earlier.year=4', 'earlier.year=3'), ('earlier.position_id=26', 'earlier.position_id=25'),
            ('earlier.link_type=20', 'earlier.link_type=10'), ('earlier.id=138', 'earlier.id=137'),
            ('second.name.nickname="player"', 'second.name.nickname=""'),
            ('host.positions.own=vector(throne,throne)', 'host.positions.own=vector(throne)')]:
        run(bad)
        assert '5-го года' not in render(row), bad
        run(restore)
    run('page.mode=2')
    long = [plain('In the midsummer of 5,'), group, plain('held the story of the ascension of the человек '
            'Миструм Кандошал to the position of королева of Праведное Золото in 3 in'), site,
            plain('as part of Творческое Празднество.')]
    assert render(long).endswith(story), render(long)
    run('earlier.year=6')
    assert '5-го года' not in render(long)
    run('earlier.year=3')
    unusual = row.copy()
    unusual[2] = plain(row[2][2].replace('человека Миструм', 'человека некромант Миструм'))
    assert '(человек-некромант) стала королевой' in render(unusual), render(unusual)
    run("""event.kind=84;show.type=14;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           show.features=vector(feature(2,137),feature(9),feature(4,12))""")
    nested = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
              (6, 9, '«Праведное Золото»'), plain('проводит обряд. В программе — рассказ о восшествии'),
              (0, 412, 'человека Миструм Кандошал'), plain('на должность «королева»'),
              (6, 9, '(Праведное Золото)'), plain('в 3 году, знамёна и исполнение «Праздничные Рифмы».')]
    result = ('Участникам рассказали, как в 3-м году Миструм Кандошал (человек) стала королевой цивилизации '
              '«Праведное Золото». В обряде использовали знамёна. Звучала музыка в стиле «Праздничные Рифмы».')
    assert render(nested).endswith(result), render(nested)
    long = [plain('In the midsummer of 5,'), group, plain('held a ceremony in'), site,
            plain('as part of Творческое Празднество. The event featured a telling of the story of the ascension of'),
            (0, 412, 'the человек Миструм Кандошал'), plain('to the position of королева of'), group,
            plain('in 3, banners and a performance of Праздничные Рифмы.')]
    assert render(long).endswith(result), render(long)
    run('show.features[0].reference=138')
    assert '5-го года' not in render(nested)
    run('show.features[0].reference=137;show.features[2].feature=16')
    assert '5-го года' not in render(nested)
    run('show.features[2].feature=4')
    nested[5] = (0, 307, 'человека Миструм Кандошал')
    assert '5-го года' not in render(nested)
    run('earlier.histfig=307')
    nested[5:7] = [(0, 307, 'человека Тикеса Зекдуэдина'), plain('на должность «король»')]
    assert 'Тикес Зекдуэдин (человек) стал королём цивилизации' in render(nested), render(nested)


def fallen():
    run, render = fixture()
    run("""show.type=3;show.reference=137
           df.history_event_type[95]='HIST_FIGURE_DIED';df.death_type={}
           earlier={id=137,kind=95,victim_hf=307,slayer_hf=412,site=72,subregion=0,year=3,seconds=0,
                    death_cause=1,getType=event.getType}
           far={id=72,type=1,name=name(607,1599),flag={HAS_MARKET=false}}
           far.name.value='снангсер'
           land={index=0,name=name(1766,1050,true)}
           world.history.events=vector(earlier,event);world.world_data.sites=vector(town,far)
           world.world_data.regions=vector(land)""")
    row = [date, group, plain('рассказывает историю об убийстве человека Тикес Зекдуэдин рукой человека '
            'Миструм Кандошал в Мирном Дворце в краю «Плещущиеся Степи» в начале весны 3-го года. '
            'Рассказ звучит в поселении'), site, plain(occasion)]
    story = ('как в начале весны 3-го года Тикес Зекдуэдин (человек) погиб от руки человека по имени '
             'Миструм Кандошал в тёмных ямах Снангсер (край «Плещущиеся Степи»).')
    assert render(row).endswith(story), render(row)
    run('earlier.victim_hf=412;earlier.slayer_hf=307')
    assert '5-го года' not in render(row)
    run("""earlier.victim_hf=307;earlier.slayer_hf=412;event.kind=84;show.type=14;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           show.features=vector(feature(2,137),feature(9),feature(16))""")
    nested = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
              (6, 9, '«Праведное Золото»'), plain('проводит обряд. В программе — рассказ об убийстве'),
              (0, 307, 'человека Тикеса Зекдуэдина'), plain('рукой'), (0, 412, 'человека Миструм Кандошал'),
              plain('в'), (1, 72, 'Мирном Дворце'), (4, 0, '(Плещущиеся Степи)'),
              plain('ранней весной 3 года, знамёна и свечи.')]
    assert render(nested).endswith(story + ' В обряде использовали знамёна и свечи.'), render(nested)
    for bad, restore in [
            ('earlier.site=40', 'earlier.site=72'), ('earlier.subregion=1', 'earlier.subregion=0'),
            ('earlier.seconds=138400', 'earlier.seconds=0'), ('land.index=1', 'land.index=0'),
            ('earlier.slayer_hf=307', 'earlier.slayer_hf=412'), ('far.name.nickname="player"', 'far.name.nickname=""')]:
        run(bad)
        assert '5-го года' not in render(nested), bad
        run(restore)


def lost_site():
    run, render = fixture()
    run("""show.type=3;show.reference=137
           df.history_event_type[96]='WAR_DESTROYED_SITE'
           earlier={id=137,kind=96,defender_civ=56,site_civ=56,attacker_civ=9,site=72,year=3,seconds=58800,
                    getType=event.getType}
           far={id=72,type=10,name=name(-1,2099)}
           far.name.words[0]=1331;far.name.words[1]=2099;far.name.words[5]=-1
           far.name.parts_of_speech[0]=2;far.name.value='аталатод'
           defenders={id=56,type=1,name=name(1535,506,true)}
           world.history.events=vector(earlier,event);world.world_data.sites=vector(town,far)
           world.entities.all=vector(host,defenders)""")
    row = [plain('In the midsummer of 5,'), group, plain('held the story of the defeat of Гармоничные Мужи '
           'and destruction of Облачная Латунь by Праведное Золото in the midspring of 3 in'), site,
           plain('as part of Творческое Празднество.')]
    expected = ('рассказ о том, как в середине весны 3-го года войска цивилизации «Праведное Золото» '
                'разгромили сообщество «Гармоничные Мужи» и разрушили поселение Аталатод.')
    assert render(row).endswith(expected), render(row)
    run('earlier.defender_civ=9')
    assert '5-го года' not in render(row)
    run("""earlier.defender_civ=56;event.kind=84;show.type=14;show.reference=-1
           function feature(k,id) return {feature=k,reference=id or -1} end
           show.features=vector(feature(2,137),feature(18),feature(9),feature(4,12))""")
    nested = [plain('В середине лета 5 года в'), site, plain('на празднике «Творческое Празднество» сообщество'),
              (6, 9, '«Праведное Золото»'),
              plain('проводит обряд. The event featured a telling of the story of the defeat of'),
              (6, 56, 'Гармоничные Мужи'), plain('and destruction of'), (1, 72, 'Облачная Латунь'),
              plain('by'), group, plain('in the midspring of 3, the sacrifice of предметs, banners and a performance of Праздничные Рифмы.')]
    assert render(nested).endswith('сообщество «Гармоничные Мужи» потерпело поражение, а поселение Аталатод '
        'разрушили войска цивилизации «Праведное Золото». В обряде использовали знамёна. '
        'Участники приносили жертвенные дары и исполняли музыку в стиле «Праздничные Рифмы».'), render(nested)
    for bad, restore in [
            ('earlier.site=40', 'earlier.site=72'), ('earlier.attacker_civ=56', 'earlier.attacker_civ=9'),
            ('earlier.site_civ=57', 'earlier.site_civ=56'), ('earlier.year=2', 'earlier.year=3'),
            ('defenders.name.nickname="player"', 'defenders.name.nickname=""')]:
        run(bad)
        assert '5-го года' not in render(nested), bad
        run(restore)


def simultaneous():
    run, render = fixture()
    run("""dance={type=0,reference=12,start_year_tick=138401}
           twin={id=12,name=name(2194,2040,true)}
           world.dance_forms={all=vector(twin)}
           occasion.schedule=vector(show,dance)
           later={id=601,kind=81,entity=9,site=40,occasion=4,schedule=1,year=5,seconds=138401,getType=event.getType}
           world.history.events=vector(event,later)""")
    # Two indistinguishable paragraphs in the same part of the season.
    assert heading not in render(performance)
    run('twin.name=name(607,1599)')
    assert 'выступление музыкантов' in render(performance)
    other = performance.copy()
    other[2] = plain('устраивает исполнение «Мирный Дворец» в')
    assert 'выступление танцоров в стиле «Мирный Дворец»' in render(other)
    run('dance.start_year_tick=138400')
    assert heading not in render(other)
    assert 'выступление музыкантов' in render(performance)


def neuter():
    run, render = fixture()
    run("""event.kind=82;show.type=7;show.reference=-1
           event.competitor_hf=vector(307,412);event.winner_hf=vector(412)
           second.sex=-1;second.race=1
           world.raws.creatures.all=vector({name=vector('человек')},
               {creature_id='DEMON_2',name=vector('трёхглазое исчадие')})""")
    assert 'Победило трёхглазое исчадие по имени Миструм Кандошал.' in render(race), render(race)
    run('world.raws.creatures.all[1].creature_id="UNKNOWN"')
    assert heading not in render(race)


if __name__ == '__main__':
    music()
    guards()
    partial_index()
    contests()
    short_lists()
    throwing()
    long_pages()
    old_names()
    ceremony()
    parade()
    arts()
    art_contests()
    linked_images()
    throne()
    fallen()
    lost_site()
    simultaneous()
    neuter()
    print('Legends festivals OK')

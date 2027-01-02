"""World constructions can have the same endpoints and several named parts."""
from legend_fixture import fixture, plain


def scenario():
    return fixture("""
        function generated(i, k, j, tail)
            return {has_name=true,nickname='',first_name='',language=2,
                words=vector(-1,-1,-1,-1,-1,i,j or -1),parts_of_speech=vector(0,0,0,0,0,k,tail or 0)}
        end
        local function town(id,value)
            return {id=id,type=5,flag={HAS_MARKET=true},name={has_name=true,nickname='',value=value}}
        end
        start=town(28,'осушлапип')
        finish=town(77,'дуртетал')
        civ={id=90,type=0,name=generated(1080,1)}
        civ.name.words[2]=2180;civ.name.parts_of_speech[2]=2
        guild={id=168,type=1,name=generated(1904,0,1665,8)}
        local function category(s) return s.kind end
        road={id=1,name=generated(2147,0,1189,1),kind=0,getType=category}
        bridge={id=2,name=generated(1607,0,1178,1),kind=2,getType=category}
        function built(id,subject,whole)
            return {id=id,kind=901,year=20,seconds=-1,civ=90,site_civ=168,
                site1=28,site2=77,construction=subject,master_construction=whole,
                getType=function(s) return s.kind end}
        end
        root=built(2678,1,-1)
        part=built(2679,2,1)
        world={entities={all=vector(civ,guild)},world_data={sites=vector(start,finish)},
               history={figures=vector(),events=vector(root,part)}}
        world.world_data.constructions={list=vector(road,bridge)}
        df={global={world=world},history_event_type={[901]='CREATED_WORLD_CONSTRUCTION'},
            world_construction_type={[0]='ROAD',[1]='TUNNEL',[2]='BRIDGE',[3]='WALL'}}
        scr={histfigs=vector(),sites=vector(28,77),entities=vector(90,168)}
        page={mode=6,index=0}
    """)


route = [plain('В 20 году'), (6, 168, 'Братство Расцвета'), plain('из'), (6, 90, 'Знающих Империй'),
         plain('завершает строительство «Стезя Животиков», связав'), (1, 28, 'Схваткодав'),
         plain('и'), (1, 77, 'Империи Опаляет.')]
intro = 'В 20-м году община «Братство Расцвета» из цивилизации «Знающие Империи» '
ends = ' от городка Осушлапип до городка Дуртетал.'
crossing = route.copy()
crossing[4] = plain('завершает строительство «Мост Эха» (Стезя Животиков), связав')


def road():
    run, render = scenario()
    expected = intro + 'проложила дорогу «Стезя Животиков»' + ends
    for mode in (6, 2):
        for index in (0, 1):
            run(f'page.mode={mode};page.index={index}')
            assert render(route) == expected, render(route)


def underground():
    run, render = scenario()
    # A name alone cannot tell a tunnel and a surface route apart.
    run('road.kind=1;start.type=3;start.min_depth=2;start.max_depth=8;finish.type=1')
    expected = (intro + 'проложила туннель «Стезя Животиков» от горного города Осушлапип '
                'до тёмной крепости Дуртетал.')
    assert render(route) == expected, render(route)
    run('road.kind=3')
    assert intro not in render(route)
    run('road.kind=1;finish.type=99')
    assert intro not in render(route)


def linked_bridge():
    run, render = scenario()
    expected = intro + 'построила мост «Мост Эха». Он стал частью дороги «Стезя Животиков»' + ends
    for mode in (2, 6):
        for index in (0, 1):
            run(f'page.mode={mode};page.index={index}')
            assert render(crossing) == expected, render(crossing)
    run('part.master_construction=9')
    assert intro not in render(crossing)
    run('part.master_construction=1;root.site2=88')
    assert intro not in render(crossing)
    run('root.site2=77;world.history.events=vector(part)')
    assert intro not in render(crossing)


def capitalization():
    run, render = scenario()
    run("""bridge.name=generated(1607,0)
           bridge.name.words[2]=2143;bridge.name.parts_of_speech[2]=2""")
    mixed = crossing.copy()
    mixed[4] = plain('завершает строительство «Сепиевый мост» (Стезя Животиков), связав')
    expected = intro + 'построила мост «Сепиевый Мост». Он стал частью дороги «Стезя Животиков»' + ends
    assert render(mixed) == expected, render(mixed)
    mixed[4] = plain('завершает строительство «Сепиевый мост» (Стезя Телят), связав')
    assert intro not in render(mixed)


def long_history():
    run, render = scenario()
    foreign = [plain('In 20,'), route[1], plain('of'), (6, 90, 'Знающие Империи'),
               plain('finished the construction of Стезя Животиков connecting'),
               route[5], plain('and'), route[7]]
    for mode in (2, 6):
        run(f'page.mode={mode}')
        assert render(foreign) == render(route), render(foreign)
        segment = foreign.copy()
        segment[4] = plain('finished the construction of Мост Эха as a part of Стезя Животиков connecting')
        assert render(segment) == render(crossing), render(segment)
        segment[4] = plain('finished the construction of Мост Эха as a part of Чужая Дорога connecting')
        assert intro not in render(segment)


def guards():
    run, render = scenario()
    # Even without a unique construction record we know the subject's
    # grammatical gender. Keep the two place links and the original title.
    before = ('В 20 году Братство Расцвета из Знающих Империй завершило строительство '
              '«Стезя Животиков», связав Схваткодав и Империи Опаляет.')
    assert render(route, repeat=2) == before + ' ' + before
    for bad, restore in [
        ('root.civ=91', 'root.civ=90'), ('root.site_civ=167', 'root.site_civ=168'),
        ('root.site1=77;root.site2=28', 'root.site1=28;root.site2=77'),
        ('root.year=21', 'root.year=20'), ('root.seconds=122', 'root.seconds=-1'),
        ('root.construction=999', 'root.construction=1'), ('root.master_construction=1', 'root.master_construction=-1'),
        ('road.name.nickname="player"', 'road.name.nickname=""'),
        ('guild.name.nickname="player"', 'guild.name.nickname=""'),
        ('finish.name.nickname="player"', 'finish.name.nickname=""'),
        ('civ.type=1', 'civ.type=0'), ('guild.type=0', 'guild.type=1'),
        ('scr.entities[0]=91', 'scr.entities[0]=90'), ('page.mode=5', 'page.mode=6'),
        ('world.history.events=vector(root,root)', 'world.history.events=vector(root,part)'),
    ]:
        run(bad)
        assert render(route) == before, bad
        run(restore)
    for i, bad in [
        (0, plain('В 23 году')), (1, (6, 168, 'Братство Богатства')), (3, (6, 90, 'Иной Империи')),
        (4, plain('завершает строительство «Иная Дорога», связав')), (5, (4, 28, 'Схваткодав')),
        (5, (1, 28, 'Схваткодав. В тот же год')), (6, plain('а также')),
        (7, (1, 77, 'Империи Опаляет. Затем началось наводнение.')),
    ]:
        changed = route.copy()
        changed[i] = bad
        assert intro not in render(changed), (i, bad)
    assert render(route).startswith(intro)
    run('root.site2=11')
    assert render(route, reset=False) == before
    run('root.site2=77')
    assert render(crossing).startswith(intro)
    run('root.year=11')
    assert intro not in render(crossing, reset=False)


def identical_bridges():
    run, render = scenario()
    run("""twin={id=51,name=bridge.name,kind=2,getType=bridge.getType}
           twin_event=built(2965,51,1)
           world.history.events=vector(root,part,twin_event)
           world.world_data.constructions.list=vector(road,bridge,twin)""")
    # Two distinct structures on the same road, with exactly the same title.
    # Both records must be visible and yield identical statements.
    expected = intro + 'построила мост «Мост Эха». Он стал частью дороги «Стезя Животиков»' + ends
    assert intro not in render(crossing)
    assert render(crossing, repeat=2) == expected + ' ' + expected
    assert intro not in render(crossing, repeat=3)
    run('twin_event.construction=2')
    assert intro not in render(crossing, repeat=2)
    run('twin_event.construction=51;twin_event.id=2679')
    assert intro not in render(crossing, repeat=2)
    run('twin_event.id=2965;twin.kind=3')
    assert intro not in render(crossing)
    assert intro not in render(crossing, repeat=2)


if __name__ == '__main__':
    road()
    underground()
    linked_bridge()
    capitalization()
    long_history()
    guards()
    identical_bridges()
    print('Legends roads OK')

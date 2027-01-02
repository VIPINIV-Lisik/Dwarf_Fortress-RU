"""A translated surname may change between loads. The identity's own name must not."""
from legend_fixture import fixture, plain


def setup():
    return fixture("""
        function person(id,text)
            return {id=id,sex=0,race=0,name={has_name=true,nickname='',value=text}}
        end
        town=person(32,'адисэн')
        town.type=5
        town.flag={HAS_MARKET=false}
        host={id=9,type=0,name={has_name=true,nickname='',first_name='',language=2,
            words=vector(-1,-1,1264,-1,-1,341,-1),parts_of_speech=vector(0,0,2,0,0,0,0)}}
        cover=person(19,'болли икарнилун')
        cover.histfig_id=436
        cover.name.first_name='болли'
        cover.caste=0
        cover.profession=113
        cover.entity_id=9
        cover.impersonated_hf=-1
        cover.type=3
        plot={id=77,year=56,seconds=311000,corruptor_hf=1608,target_hf=436,corruptor_identity=-1,
            target_identity=19,site=32,kind=929,getType=function(s)return s.kind end}
        people=vector(person(254,'сеток'),person(436,'атлел шасттолпуджа'),person(1608,'тума теталтиксил'))
        people[0].sex=1
        race={creature_id='HUMAN',name={[0]='человек'},caste=vector({sex=0,caste_name={[0]='человек'}})}
        world={entities={all=vector(host)},world_data={sites=vector(town)},identities={all=vector(cover)},
            history={figures=people,events=vector(plot)},raws={creatures={all=vector(race)}}}
        df={global={world=world},history_event_type={[929]='HFS_FORMED_INTRIGUE_RELATIONSHIP'},
            profession={[113]='MONSTER_SLAYER'}}
        scr={histfigs=vector(436,1608),sites=vector(32)}
        page={mode=2,index=0}
    """)


def words(surname):
    return [plain('In the early winter of 56,'), (0, 1608, 'the человек Тума Палохлопокова'),
            plain('коррумпирован дружественный верующий'), (0, 436, 'the человек Атлел Чернегибова,'),
            plain('as "the человек the охотник на монстров Болли ' + surname + ' of Праведное Золото", '
                  'для того, чтобы найти исполнителей своих коварных планов в'),
            (1, 32, 'Затворённые Легенды.'), (0, 1608, 'The человек Тума Палохлопокова'),
            plain('встретился'), (0, 436, 'the человек Атлел Чернегибова'),
            plain('and сыграв на симпатии апеллируя к общим верованиям'),
            (0, 254, 'Сеток.'), plain('План сработал.')]


def guards():
    run, render = setup()
    normal = words('Бивнесоветов')
    expected = render(normal)
    for bad, reset in [
        ('cover.impersonated_hf=241', 'cover.impersonated_hf=-1'),
        ('cover.histfig_id=1608', 'cover.histfig_id=436'),
        ('cover.caste=2', 'cover.caste=0'), ('cover.race=-1', 'cover.race=0'),
        ('cover.profession=114', 'cover.profession=113'), ('cover.type=1', 'cover.type=3'),
        ('cover.name.nickname="player"', 'cover.name.nickname=""'),
        ('host.name.nickname="player"', 'host.name.nickname=""'),
        ('cover.entity_id=-1', 'cover.entity_id=9'),
        ('race.caste[0].sex=-1', 'race.caste[0].sex=0'),
        ('plot.year=55', 'plot.year=56'), ('plot.target_identity=18', 'plot.target_identity=19'),
        ('plot.corruptor_identity=21', 'plot.corruptor_identity=-1'),
        ('plot.site=31', 'plot.site=32'), ('plot.target_hf=254', 'plot.target_hf=436'),
        ('world.history.events=vector(plot,plot)', 'world.history.events=vector(plot)'),
        ('scr.sites=vector(33)', 'scr.sites=vector(32)'),
    ]:
        run(bad)
        value = render(normal)
        assert 'Болли Икарнилун' not in value and 'Бивнесоветов' in value, (bad, value)
        run(reset)
        assert render(normal) == expected
    for a, b in [('Болли', 'Зулбан'), ('охотник на монстров', 'поэт'), ('Праведное Золото', 'Старые Царства'),
                 ('человек the', 'дварф the'), ('Бивнесоветов', 'Бивнесоветов. Другой')]:
        altered = normal.copy()
        altered[4] = plain(altered[4][2].replace(a, b))
        value = render(altered)
        assert 'Болли Икарнилун' not in value, (a, value)
    for at, new in [(9, plain('Произошло что-то ещё.')), (8, (0, 254, 'Сеток.')),
                    (11, plain('Исход встречи неизвестен.')), (10, (0, 436, 'Атлел.')),
                    (5, (1, 32, 'Затворённые Легенды. Неизвестное событие.'))]:
        altered = normal.copy()
        altered[at] = new
        value = render(altered)
        assert 'Болли Икарнилун' not in value and 'Бивнесоветов' in value, (at, value)


def check():
    guards()
    run, render = setup()
    first = render(words('Бивнесоветов'))
    other = render(words('Бивнесоветова'))
    assert first == other, (first, other)
    assert 'Болли Икарнилун' in first, first
    expected = ('В начале зимы 56-го года Тума Теталтиксил (человек) вовлекла в заговор свою единоверку '
                'Атлел Шасттолпуджу (человек), выдававшую себя за истребительницу чудовищ по имени '
                'Болли Икарнилун из цивилизации «Праведное Золото», чтобы найти исполнителей своих замыслов '
                'в селении Адисэн. Тума Теталтиксил встретилась с Атлел Шасттолпуджей. '
                'В надежде на сочувствие Тума напомнила об их общей вере в божество по имени Сеток. План сработал.')
    assert first == expected, first
    assert 'Бивнесоветов' not in first
    assert 'Сеток.' in first and first.endswith('План сработал.'), first
    for mode in ('page.mode=1', 'page.mode=2'):
        run(mode)
        assert render(words('Бивнесоветов')) == first
    run('page.mode=1')
    bio = [plain('Ранней зимой 56 года'), (0, 1608, 'Тума Палохлопокова'),
           plain('вовлекает в заговор своего единоверца'), (0, 436, 'Атлела Чернегибова,'),
           plain('под личиной «охотник на монстров Болли Бивнесоветова из Праведного Золота», чтобы найти в'),
           (1, 32, 'Затворённых Легендах'), plain('исполнителей своих замыслов. При встрече с'),
           (0, 436, 'Атлел Чернегибовой'), (0, 1608, 'Тума Палохлопокова'),
           plain('взывает к сочувствию, напоминая об общей вере в'), (0, 254, 'Сетока.'), plain('План сработал.')]
    expected_intro = expected.split(' Адисэн.')[0].replace(' (человек)', '') + ' Адисэн. '
    expected_bio = (expected_intro + 'При встрече с Атлел Шасттолпуджей Тума Теталтиксил попыталась вызвать '
                    'сочувствие, напомнив об их общей вере в божество по имени Сеток. План сработал.')
    assert render(bio) == expected_bio, render(bio)
    pride = bio[:9] + [plain('предлагает бессмертие.'), (0, 436, 'Атлел Чернегибова'),
                      plain('из гордости не желает мириться со смертью и соглашается, несмотря на уважение к закону.')]
    got = render(pride)
    assert 'из гордости не желала мириться со смертью и согласилась' in got, got
    flattery = bio[:9] + [plain('пускает в ход лесть.'), (0, 436, 'Атлел Чернегибова'),
                          plain('соглашается из любви к'), (0, 1608, 'Тума Палохлопоковой,'),
                          plain('несмотря на уважение к закону.')]
    result = render(flattery)
    assert result.startswith(expected_intro), result
    assert result.endswith('При встрече с Атлел Шасттолпуджей Тума Теталтиксил пустила в ход лесть. '
                           'Атлел Шасттолпуджа согласилась из любви к Туме Теталтиксил, несмотря на уважение к закону.'), result
    trust = flattery[:11] + [plain('доверяет'), (0, 1608, 'Тума Палохлопоковой'),
                             plain('и соглашается, несмотря на уважение к закону.')]
    trust[2] = plain('вовлекает в заговор дружественный спортсмен')
    result = render(trust)
    assert 'Атлел Шасттолпуджа доверилась Туме Теталтиксил и согласилась' in result, result
    assert 'вовлекла в заговор подругу по спорту' in result, result
    run('page.mode=2')
    run('cover.histfig_id=1608;plot.corruptor_identity=19;plot.target_identity=-1')
    run('df.history_event_type[929]="FAILED_INTRIGUE_CORRUPTION"')
    attempted = words('Бивнесоветова')[:10]
    attempted[2] = plain('под личиной «охотник на монстров Болли Бивнесоветова из Праведного Золота», '
                         'пытается вовлечь в заговор своего друга детства')
    attempted[4] = plain('чтобы спрятать присвоенные средства в селении')
    attempted[-1] = plain('Инициатор встречи неверно оценивает обстановку и пускает в ход лесть. План провалился.')
    # This short form doesn't establish who met whom. Keep its description.
    assert 'Болли Икарнилун' not in render(attempted), render(attempted)
    failed = attempted[:7] + [plain('встречается с'), attempted[8], attempted[9]]
    result = render(failed)
    assert 'попыталась вовлечь в заговор свою подругу детства' in result, result
    assert result.endswith('Тума неверно оценила обстановку и пустила в ход лесть. План провалился.'), result
    mediator = failed[:6] + [(0, 254, 'Сеток Иден'), plain('встречается с'), failed[8],
                              plain('Инициатор встречи неверно оценивает обстановку и прибегает к угрозам.'),
                              (0, 436, 'Атлел Чернегибова'), plain('уважает закон и отказывается, несмотря на страх.')]
    run('people[0].name.value="сеток иден"')
    result = render(mediator)
    assert 'Сеток Иден встретился с Атлел Шасттолпуджей. Сеток неверно оценил обстановку и прибег к угрозам.' in result, result
    assert result.endswith('Атлел Шасттолпуджа из уважения к закону отказалась, несмотря на страх.'), result
    run('cover.histfig_id=436;plot.identity1=-1;plot.identity2=19;plot.rep1=27;plot.rep2=5')
    run('plot.histfig1=1608;plot.histfig2=436;df.history_event_type[929]="HFS_FORMED_REPUTATION_RELATIONSHIP"')
    for action, continuation in [('изображает дружбу с', '. Цель — выведать сведения в селении'),
                                 ('заводит мнимую дружбу с', ', ради сведений в')]:
        story = words('Бивнесоветов')[:6]
        story[2] = plain(action)
        story[4] = plain('под личиной «охотник на монстров Болли Бивнесоветов из Праведного Золота»' + continuation)
        assert 'Болли Икарнилун' in render(story), render(story)
    run('df.history_event_type[929]="HFS_FORMED_INTRIGUE_RELATIONSHIP"')
    appointment = attempted[:6]
    appointment[2] = plain('под личиной «охотник на монстров Болли Бивнесоветов из Праведного Золота», подчинялся')
    appointment[4] = plain('в качестве члена')
    appointment[5:] = [(6, 9, 'Праведное Золото'), plain('к выполнению замышляемых планов в'), appointment[5]]
    run('cover.histfig_id=1608')
    assert 'Болли Икарнилун' in render(appointment), render(appointment)
    original = appointment.copy()
    original[5] = (6, 9, 'Другое сообщество')
    assert 'Болли Икарнилун' not in render(original)
    promoted = attempted[:6] + [plain('исполнителей своих замыслов.'), (0, 1608, 'Тума Теталтиксил'),
        plain('встречается с'), (0, 436, 'Атлел Шасттолпуджей'),
        plain('и получает звание «хранитель печати» в сообществе'), (6, 9, '«Праведное Золото'),
        plain('».'), (0, 436, 'Атлел Шасттолпуджа'), plain('под впечатлением от чужого могущества даёт согласие.')]
    promoted[2] = plain('под личиной «охотник на монстров Болли Бивнесоветов из Праведного Золота», вовлекает в заговор свою мать')
    promoted[4] = plain('чтобы найти в')
    run('page.mode=6;scr.entities=vector(9)')
    result = render(promoted)
    assert 'Болли Икарнилун' in result, result
    assert 'получает звание' not in result, result
    assert 'воспользовалась полномочиями хранителя печати' in result, result
    assert 'Атлел Шасттолпуджа согласилась под впечатлением от чужой власти.' in result, result
    change = promoted.copy()
    change[10] = plain('и получает звание «правитель» в сообществе')
    assert 'полномочиями' not in render(change), render(change)
    run('scr.entities=vector(22)')
    assert 'Болли Икарнилун' not in render(promoted)
    print('Stable identity names OK')


if __name__ == '__main__':
    check()

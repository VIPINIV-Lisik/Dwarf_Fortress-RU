"""Replay the same Legends resolver with zero-based world vectors and actual UI rows."""

from common import W, dec, enc
from history_rows import page_file
from test_grammar import lua_init
from test_legoffline import page_renderer


def casualties(lua,render,date):
    """IDs, evidence on the page and the underlying cause must all agree."""
    lua.execute(enc("""
        df.history_event_type[900]='HIST_FIGURE_DIED'
        df.history_event_type[901]='CREATURE_DEVOURED'
        df.death_type={[0]='OLD_AGE',[3]='SHOT',[7]='STRUCK_DOWN',[20]='MURDER',[33]='BURY_ALIVE',
                       [34]='DROWN_BY',[36]='FEED_TO_BEASTS',[54]='EXECUTION_GENERIC'}
        page.mode=1;page.index=7
        who.name={has_name=true,nickname='',value='миструм кандошал'}
        who.sex=0;mentor.sex=1;mentor.race=0
        mentor.name={has_name=true,nickname='',value='тикес зекдуэдин'}
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='DWARF';creature.name[0]='дварф'
        creature.caste=fighters({caste_name={[0]='дварф'}},2)
        creature.caste[1]={caste_name={[0]='собака'}}
        loss={id=951,year=22,seconds=117600,site=40,subregion=-1,feature_layer=-1,slayer_race=-1,
            slayer_caste=-1,death_cause=7,victim_hf=412,slayer_hf=307,getType=function()return 900 end}
        prey={id=952,year=22,seconds=117600,site=40,region=-1,layer=-1,eater=307,victim=412,
            race=0,caste=0,entity=-1,getType=function()return 901 end}
        scr.histfigs[1]=307
        set_events(loss,prey)"""))
    stamp=(-1,-1,'Ранним летом 22 года')
    victim=(0,412,'Миструм Ученосиренова')
    slayer=(0,307,'Тикес Зекдуэдин')
    site=(1,40,'Потрясённой Приманке.')
    def incident(verb,active=False,where=site,tail='в',repeat=1):
        a,b=(slayer,victim) if active else (victim,slayer)
        return render([stamp,a,(-1,-1,verb),b,(-1,-1,tail),where],repeat)
    def single(verb,where=site):
        return render([stamp,victim,(-1,-1,verb)]+([where] if where else []))
    loc=' в селении Киксиосплек.'
    fallen=date+'Миструм Кандошал '
    killer=date+'Тикес Зекдуэдин '
    armed=[stamp,slayer,(-1,-1,'сражает'),victim,(-1,-1,'в'),site,(-1,-1,'Орудие убийства —')]
    weapon=(2,31,'«Оскалопут — Соразмерное Эхо')
    expected=killer+'сразил Миструм Кандошал'+loc+' Орудие убийства — «Оскалопут — Соразмерное Эхо».'
    assert render(armed+[weapon,(-1,-1,'».')])==expected,render(armed+[weapon,(-1,-1,'».')])
    assert render(armed+[(2,31,weapon[2]+'».')])==expected
    assert not render(armed+[weapon,(-1,-1,'». После этого')]).startswith(date)
    assert not render(armed+[(3,31,'«Подмена».')]).startswith(date)
    for mode,index in [(1,7),(1,1),(2,1)]:
        lua.execute(f'page.mode={mode};page.index={index};loss.death_cause=7'.encode())
        assert incident('гибнет от руки')==fallen+'погибла при нападении Тикеса Зекдуэдина'+loc,incident('гибнет от руки')
        assert incident('убивает',True)==killer+'сразил Миструм Кандошал'+loc
        assert incident('пожирает',True)==killer+'пожрал Миструм Кандошал'+loc
        assert not incident('пожирает').startswith(date)
        assert not incident('убивает').startswith(date)
        assert not incident('гибнет от выстрела').startswith(date)
        assert not incident('гибнет от руки',repeat=2).startswith(date)
        assert not incident('гибнет от руки',where=(4,40,'Равнинах.')).startswith(date)
        assert not incident('гибнет от руки',where=(1,41,'Пещере.')).startswith(date)
        assert not incident('гибнет от руки',tail='возле').startswith(date)
        lua.execute(b'loss.death_cause=3')
        assert incident('гибнет от выстрела')==fallen+'погибла от выстрела Тикеса Зекдуэдина'+loc
        assert incident('убивает выстрелом',True)==killer+'застрелил Миструм Кандошал'+loc
        assert not incident('убивает',True).startswith(date)
        lua.execute(b'loss.death_cause=20')
        assert incident('гибнет от руки убийцы')==fallen+'погибла от руки Тикеса Зекдуэдина'+loc
        assert incident('убивает',True)==killer+'убил Миструм Кандошал'+loc
        lua.execute(b'loss.death_cause=33')
        assert incident('погребает',True,tail='заживо в')==killer+'похоронил Миструм Кандошал заживо'+loc
        assert not incident('погребает',True).startswith(date)
    lua.execute(b'page.mode=1;page.index=0;loss.death_cause=7')
    assert not incident('убивает',True).startswith(date)
    lua.execute(b'page.index=7;loss.year=21')
    assert not incident('убивает',True).startswith(date)
    lua.execute(b'loss.year=22;set_events(loss,loss)')
    assert not incident('убивает',True).startswith(date)
    lua.execute(b'set_events(loss);who.name.nickname="player"')
    assert not incident('убивает',True).startswith(date)
    lua.execute(b'who.name.nickname="";mentor.name.nickname="player"')
    assert not incident('гибнет от руки').startswith(date)
    lua.execute(b'mentor.name.nickname="";loss.subregion=0;loss.site=-1')
    region=(4,0,'Роге Лесов.')
    assert incident('убивает',True,region)==killer+'сразил Миструм Кандошал в краю «Рог Лесов».'
    lua.execute(b'page.mode=5;page.index=0;scr.regions[0]=1')
    assert not incident('гибнет от руки',False,region).startswith(date)
    lua.execute(b'scr.regions[0]=0')
    assert incident('гибнет от руки',False,region)==fallen+'погибла при нападении Тикеса Зекдуэдина в краю «Рог Лесов».'
    lua.execute(b'page.mode=1;page.index=7;loss.site=40;loss.subregion=-1;loss.slayer_hf=-1;loss.slayer_race=0;loss.slayer_caste=0')
    assert single('гибнет от руки дварфа в')==fallen+'погибла при нападении дварфа'+loc
    assert not single('гибнет от руки собаки в').startswith(date)
    lua.execute(b'loss.slayer_caste=1')
    assert single('гибнет от руки собаки в')==fallen+'погибла при нападении собаки'+loc
    lua.execute(b'loss.death_cause=54')
    assert single('гибнет на казни в')==fallen+'была казнена'+loc
    lua.execute(b'loss.site=-1;loss.death_cause=0;loss.slayer_race=-1;loss.slayer_caste=-1')
    assert single('умирает от старости.',None)==fallen+'умерла от старости.'
    lua.execute(b'who.sex=1')
    assert single('умирает от старости.',None)==fallen+'умер от старости.'
    lua.execute(b'who.sex=0;loss.death_cause=999')
    assert not single('умирает от старости.',None).startswith(date)
    lua.execute(b'page.index=1;set_events(prey);prey.victim=-1;prey.entity=88;prey.caste=1')
    def herd(label='собаку',repeat=1):
        return render([stamp,slayer,(-1,-1,'пожирает '+label+' из'),(6,88,'Ущелья Материков'),(-1,-1,'в'),site],repeat)
    expected=killer+'пожрал собаку из сообщества «Ущелье Материков»'+loc
    assert herd()==expected,herd()
    assert not herd('дварфа').startswith(date)
    assert not herd(repeat=2).startswith(date)
    lua.execute(b'prey2={};for k,v in pairs(prey) do prey2[k]=v end;prey2.id=953;set_events(prey,prey2)')
    assert not herd().startswith(date)
    assert herd(repeat=2).count(expected)==2
    lua.execute(b'prey2.caste=0')
    assert herd()==expected
    assert herd('дварфа')==expected.replace('собаку','дварфа')
    lua.execute(b'prey2.caste=1;prey2.id=952')
    assert not herd(repeat=2).startswith(date)
    lua.execute(enc("""page.index=7;loss.death_cause=7;loss.site=40;loss.slayer_hf=307;set_events(loss)
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='DEMON_10';creature.name[0]='сиреневое исчадие';mentor.sex=-1
        mentor.name.value='ухо азанин'"""))
    assert incident('убивает',True)==date+'сиреневое исчадие по имени Ухо Азанин сразило Миструм Кандошал'+loc,incident('убивает',True)
    assert incident('гибнет от руки')==fallen+'погибла при нападении сиреневого исчадия по имени Ухо Азанин'+loc
    lua.execute(b'loss.death_cause=33')
    assert incident('погребает',True,tail='заживо в')==date+'сиреневое исчадие по имени Ухо Азанин похоронило Миструм Кандошал заживо'+loc
    lua.execute(enc("""loss.death_cause=7;mentor.sex=1;who.sex=-1
        mentor.name.value='тикес зекдуэдин'
        df.global.world.raws.creatures.all[0].name[0]='дьявол цвета морской волны'"""))
    assert incident('гибнет от руки')==date+'дьявол цвета морской волны по имени Миструм Кандошал погиб при нападении Тикеса Зекдуэдина'+loc
    assert incident('убивает',True)==killer+'сразил дьявола цвета морской волны по имени Миструм Кандошал'+loc
    lua.execute(b'df.global.world.raws.creatures.all[0].creature_id="UNKNOWN_10"')
    assert not incident('убивает',True).startswith(date)


def locations(lua,render,date):
    """The occupation is attached to one building, even if other IDs coincide."""
    lua.execute(enc("""
        df.history_event_type[910]='ADD_HF_SITE_LINK'
        df.history_event_type[911]='REMOVE_HF_SITE_LINK'
        df.history_event_type[912]='HIST_FIGURE_TRAVEL'
        df.histfig_site_link_type={[0]='OCCUPATION',[1]='SEAT_OF_POWER',[3]='HOME_SITE_ABSTRACT_BUILDING'}
        df.abstract_building_type[0]='MEAD_HALL'
        df.abstract_building_type[9]='LIBRARY'
        df.profession.BEAST_HUNTER=108
        who.name={has_name=true,nickname='',value='миструм кандошал'};who.sex=0
        page.mode=1;page.index=7
        structure_id=0;scr.structure_sites[0]=40;scr.structures_indices[0]=0
        scr.regions[0]=0;scr.layers[0]=0
        hall.kind=8
        post={histfig=412,site=40,structure=0,civ=-1,type=0,year=22,seconds=117600,
              event=910,getType=function(s)return s.event end}
        voyage={group=fighters(412),year=22,seconds=117600,site=-1,region=0,layer=-1,
                reason={is_escape=false,is_return=false},getType=function()return 912 end}
        hunt={hfid=412,old_job=102,new_job=108,site=-1,region=0,layer=-1,
              year=22,seconds=117600,getType=function()return 45 end}
        set_events(post,voyage,hunt)"""))
    first=[(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова')]
    begin='начинает работать в месте под названием'
    def workplace(verb=begin,civ=None,site=40,holder=40):
        result=first+[(-1,-1,verb),(7,holder,'«Рог Лесов»'),(-1,-1,'в'),(1,site,'Приманке'+(',' if civ else '.'))]
        if civ:
            result+=[(-1,-1,'владение'),(6,civ,'Ущелья Материков.')]
        return render(result)
    lead=date+'Миструм Кандошал '
    here=' «Рог Лесов» в селении Киксиосплек.'
    community=' Здание принадлежало сообществу «Ущелье Материков».'
    for mode,index in [(1,7),(2,1),(8,0)]:
        lua.execute(f'page.mode={mode};page.index={index};post.event=910;post.type=0;post.civ=-1;hall.kind=8'.encode())
        assert workplace()==lead+'начала работать в таверне'+here,workplace()
        assert not workplace(site=41).startswith(date)
        assert not workplace(holder=41).startswith(date)
        assert not workplace('оставляет работу в заведении').startswith(date)
        lua.execute(b'post.event=911;hall.kind=9')
        assert workplace('оставляет работу в заведении')==lead+'перестала работать в библиотеке'+here
        lua.execute(b'post.type=1;post.civ=88;hall.kind=0')
        assert workplace('перестаёт править из',88)==lead+'перестала править из медового зала'+here+community
        lua.execute(b'post.event=910')
        assert workplace('правит из',88)==lead+'правила из медового зала'+here+community
        assert not workplace('правит из',87).startswith(date)
        assert not workplace('поселяется в',88).startswith(date)
    lua.execute(b'page.mode=6;page.index=1;post.type=3;hall.kind=8')
    assert workplace('поселяется в',88)==lead+'поселилась в таверне'+here+community
    lua.execute(b'post.event=911')
    assert workplace('съезжает из',88)==lead+'съехала из таверны'+here+community
    for setup in ('page.index=0','page.mode=8;page.index=0;scr.structures_indices[0]=12',
                  'scr.structures_indices[0]=0;structure_id=1','structure_id=0;post.type=2',
                  'post.type=3;hall.name.nickname="player"','hall.name.nickname="";council.name.nickname="player"',
                  'council.name.nickname="";set_events(post,post)'):
        lua.execute(setup.encode())
        assert not workplace('съезжает из',88).startswith(date),setup
    def travel(text='совершает путешествие в',kind=4,idx=0,place='Рог Лесов.'):
        return render(first+[(-1,-1,text),(kind,idx,place)])
    hunting='начинает охоту на великих зверей в'
    lua.execute(b'set_events(voyage,hunt);page.mode=5;page.index=0')
    assert travel()==lead+'отправилась в край «Рог Лесов».',travel()
    assert travel(hunting)==lead+'начала охоту на великих зверей в краю «Рог Лесов».'
    assert not travel(idx=1).startswith(date)
    lua.execute(b'page.mode=1;page.index=7;voyage.group=fighters(412,2);hunt.old_job=13')
    assert not travel().startswith(date) and not travel(hunting).startswith(date)
    lua.execute(b'voyage.group=fighters(412);voyage.reason.is_escape=true')
    assert not travel().startswith(date)
    lua.execute(b'voyage.reason.is_escape=false;voyage.region=-1;voyage.layer=0;page.mode=12;page.index=0')
    assert travel(kind=5,place='глубины мира.')==lead+'отправилась в глубины мира.'
    assert not travel(kind=5,place='к другим глубинам.').startswith(date)
    lua.execute(b'voyage.layer=-1;voyage.site=40;page.mode=2;page.index=1')
    assert not travel('возвращается в',1,40,'Приманку.').startswith(date)
    lua.execute(b'voyage.reason.is_return=true')
    assert travel('возвращается в',1,40,'Приманку.')==lead+'вернулась в селение Киксиосплек.'
    lua.execute(b'who.sex=1;town.type=3;town.min_depth=0;town.max_depth=0')
    assert travel('возвращается в',1,40,'Приманку.')==lead+'вернулся на пригорки Киксиосплек.'
    lua.execute(b'who.sex=0;town.type=5;page.mode=1;page.index=7;set_events(voyage,voyage)')
    assert not travel('возвращается в',1,40,'Приманку.').startswith(date)
    home=first+[(-1,-1,'возвращается в'),(1,40,'Приманку.')]
    lua.execute(b'voyage.id=14;again={};for k,v in pairs(voyage) do again[k]=v end;set_events(voyage,again)')
    assert not render(home,2).startswith(date)
    lua.execute(b'again.id=15')
    assert not render(home,2).startswith(date)
    lua.execute(b'again.seconds=118000')
    assert not render(home).startswith(date) and not render(home,3).startswith(date)
    assert render(home,2)==' '.join([lead+'вернулась в селение Киксиосплек.']*2),render(home,2)
    lua.execute(b'again.id=14')
    assert not render(home,2).startswith(date)


def offices(lua,render,date):
    """Positions use IDs local to an entity, and the same person can be promoted twice a month."""
    lua.execute(enc("""
        df.history_event_type[913]='REMOVE_HF_ENTITY_LINK'
        page.mode=1;page.index=7
        mentor.name.value='тикес зекдуэдин';mentor.name.nickname='';mentor.sex=1
        who.sex=0;who.name.nickname=''
        function role(id,code,common,male,female)
            return {id=id,code=code,name={[0]=common},name_male={[0]=male or ''},name_female={[0]=female or ''}}
        end
        local mayor=role(13,'MAYOR','староста')
        local priest=role(21,'PRIEST','священный shore')
        local baron=role(40,'BARON','барон','барон','баронесса')
        local seal=role(5,'CUSTOM_OFFICIAL_1','royal keeper of the seal')
        council.positions={own=setmetatable({[0]=mayor,priest,baron,seal},{__len=function()return 4 end})}
        job1={histfig=412,civ=88,position_id=13,link_type=10,year=22,seconds=117600,
              appointer_hfid=-1,promise_to_hfid=-1,event=32,getType=function(s)return s.event end}
        job2={};for k,v in pairs(job1) do job2[k]=v end;job2.position_id=40
        set_events(job1,job2)"""))
    def office(verb='получает должность «староста» в',id=88,num=1):
        return render([(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),(-1,-1,verb),
                       (6,id,'Ущелье Материков.')],num)
    promoted='получает титул «баронесса» в'
    who=date+'Миструм Кандошал '
    group=' сообщества «Ущелье Материков».'
    for mode,index in [(1,7),(6,1)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert office()==who+'стала старостой'+group,office()
        assert office(promoted)==who+'стала баронессой'+group,office(promoted)
        assert not office('получает титул «барон» в').startswith(date)
        assert not office(id=87).startswith(date)
        assert not office(num=2).startswith(date)
    lua.execute(b'job1.event=913')
    assert office('оставляет пост «староста» в')==who+'перестала быть старостой'+group
    assert not office().startswith(date)
    lua.execute(b'job1.event=32;job1.position_id=5')
    assert office('получает должность «королевский хранитель печати» в')==who+(
        'стала королевским хранителем печати в сообществе «Ущелье Материков».')
    lua.execute(b'job1.position_id=21;council.type=5')
    assert office('получает титул «священный берег» в')==who+(
        'получила титул «священный берег» в религиозной общине «Ущелье Материков».')
    lua.execute(b'council.type=1;job2.appointer_hfid=307;job2.promise_to_hfid=412')
    promised=[(-1,-1,'Ранним летом 22 года'),(0,307,'Тикес Зекдуэдин,'),
              (-1,-1,'исполняя обещание, назначает'),(0,412,'Миструм Ученосиренову'),
              (-1,-1,'на должность «баронесса» в сообществе'),(6,88,'«Ущелье Материков».')]
    assert render(promised)==date+'Тикес Зекдуэдин сдержал обещание и назначил Миструм Кандошал баронессой'+group
    external=promised[:-1]+[(6,88,'«Ущелье Материков'),(-1,-1,'».')]
    assert render(external)==render(promised),render(external)
    assert not render(external[:-1]+[(-1,-1,'». Другая запись.')]).startswith(date)
    assert not office(promoted).startswith(date)
    lua.execute(b'job2.promise_to_hfid=-1')
    assert not render(promised).startswith(date)
    assert not render(external).startswith(date)
    lua.execute(b'job2.appointer_hfid=-1;job1.position_id=13;page.index=0')
    assert not office().startswith(date)
    for setup in ('page.index=1;job1.position_id=0','job1.position_id=13;job1.link_type=9',
                  'job1.link_type=10;who.name.nickname="player"',
                  'who.name.nickname="";council.name.nickname="player"',
                  'council.name.nickname="";set_events(job1,job1)'):
        lua.execute(setup.encode())
        assert not office().startswith(date),setup


def battles(lua,render,date):
    lua.execute(enc("""
        local function vec(...)
            local a={...}
            local v={}
            for i,x in ipairs(a) do v[i-1]=x end
            return setmetatable(v,{__len=function() return #a end})
        end
        page.mode=1; page.index=7
        who.sex=0; who.name.nickname=''; who.name.value='миструм кандошал'
        town.name.nickname=''; town.name.value='киксиосплек'; town.type=5
        town.flag.HAS_MARKET=false
        df.history_event_collection_type={[6]='BATTLE'}
        local function battle()
            return {site=40,region=-1,start_year=22,start_seconds=117600,
                getType=function()return 6 end,attacker_hf=vec(307),defender_hf=vec(412),
                noncombat_hf=vec(7)}
        end
        local a,b=battle(),battle()
        battleA,battleB=a,b
        df.global.world.history.event_collections={all=vec(a,b)}
        set_events()
    """))
    def row(title='Осада',tail='защищая',place=40):
        return [(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),
                (-1,-1,f'участвует в сражении «{title}», {tail}'),(1,place,'Потрясённую Приманку.')]
    expected=date+'Миструм Кандошал участвовала в сражении «Осада», защищая селение Киксиосплек.'
    assert render(row())==expected,render(row())
    assert render(row('Штурм'))==expected.replace('Осада','Штурм')
    assert render(row(),2)==expected+' '+expected
    assert not render(row(tail='нападая на')).startswith(date)
    assert not render(row(place=99)).startswith(date)
    lua.execute(b'who.name.nickname="player"')
    assert not render(row()).startswith(date)
    lua.execute(b'who.name.nickname="";battleA.attacker_hf[0]=412')
    assert not render(row()).startswith(date)
    lua.execute(b'battleA.defender_hf[0]=307;battleB.defender_hf[0]=307')
    assert render(row(tail='нападая на'))==expected.replace('защищая','атакуя')
    lua.execute(b'battleA.start_year=23')
    assert not render(row(tail='нападая на')).startswith(date)
    lua.execute(b'df.global.world.history.event_collections=nil')


def disguises(lua,render,date):
    """Use the persona in this event, even if the same person used two that month."""
    lua.execute(enc("""
        local w=df.global.world
        page.mode=1;page.index=7
        df.history_event_type[926]='ASSUME_IDENTITY'
        df.profession[113]='POET'
        local race=w.raws.creatures.all[0]
        race.creature_id='DWARF';race.name[0]='дварф'
        race.caste=fighters({sex=0,caste_name={[0]='дварф'}},2)
        race.caste[1]={sex=1,caste_name={[0]='дварф'}}
        mask={id=19,histfig_id=412,race=0,caste=0,profession=113,entity_id=87,impersonated_hf=-1,type=3,
              name={has_name=true,nickname='',value='килоб экемдастот',first_name='килоб'}}
        w.identities={all=fighters(mask)}
        fooled={year=22,seconds=117600,trickster=412,identity=19,target=87,getType=function()return 926 end}
        set_events(fooled)
    """))
    words=[(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),
           (-1,-1,'вводит в заблуждение сообщество'),(6,87,'«Угольные Вёсла'),
           (-1,-1,'». Вымышленная личность — поэт Килоб Трубомечева из Угольных Вёсел.')]
    lead=date+'Миструм Кандошал обманула представителей цивилизации «Угольные Вёсла», '
    expected=lead+'выдав себя за местную поэтессу по имени Килоб Экемдастот.'
    for mode,index in [(1,7),(6,0)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert render(words)==expected,render(words)
    titled=words.copy()
    titled[1]=(0,412,'дварф окаянное создание Миструм Ученосиренова')
    assert render(titled)==expected.replace('Кандошал','Кандошал (дварф, окаянное создание)'),render(titled)
    lua.execute(b'page.mode=1;page.index=7')
    for edit,restore in [('mask.histfig_id=307','mask.histfig_id=412'),('mask.impersonated_hf=7','mask.impersonated_hf=-1'),
                         ('mask.name.nickname="player"','mask.name.nickname=""'),('who.name.nickname="player"','who.name.nickname=""'),
                         ('mask.profession=-1','mask.profession=113'),('mask.caste=2','mask.caste=0'),
                         ('fooled.seconds=0','fooled.seconds=117600'),('fooled.target=88','fooled.target=87'),
                         ('page.index=6','page.index=7')]:
        lua.execute(edit.encode())
        assert not render(words).startswith(date),edit
        lua.execute(restore.encode())
    # A slug person has no recorded sex. Its explicit species noun
    # provides grammatical agreement in both the figure and the disguise.
    lua.execute(enc("""
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='SLUG_MAN';creature.name[0]='человек-слизень'
        creature.caste[0].sex=-1;who.sex=-1
    """))
    assert render(words)==(date+'человек-слизень Миструм Кандошал обманул представителей цивилизации '
        '«Угольные Вёсла», выдав себя за местного поэта по имени Килоб Экемдастот.'),render(words)
    lua.execute(enc("""
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='DWARF';creature.name[0]='дварф'
        creature.caste[0].sex=0;who.sex=0
        mask2={id=21,histfig_id=412,race=0,caste=1,profession=114,entity_id=87,impersonated_hf=-1,type=3,
              name={has_name=true,nickname='',value='пирни утраэнгдул',first_name='пирни'}}
        df.profession[114]='BARD'
        df.global.world.identities.all=fighters(mask,2)
        df.global.world.identities.all[1]=mask2
        fooled2={year=22,seconds=119000,trickster=412,identity=21,target=87,getType=fooled.getType}
        set_events(fooled2,fooled)
    """))
    other=words[:-1]+[(-1,-1,'». Вымышленная личность — бард Пирни Ваянодуров из Угольных Вёсел.')]
    assert render(words)==expected
    assert render(other)==lead+'выдав себя за местного барда по имени Пирни Утраэнгдул.',render(other)
    lua.execute(b'set_events(fooled,fooled)')
    assert not render(words).startswith(date)
    lua.execute(b'''
        df.history_event_type[927]='HFS_FORMED_REPUTATION_RELATIONSHIP'
        friend={year=22,seconds=117600,histfig1=412,histfig2=307,identity1=19,identity2=-1,
                rep1=27,rep2=5,site=40,getType=function()return 927 end}
        mask2.histfig_id=307
        mentor.sex=1;mentor.race=0
        set_events(friend)
    ''')
    group='из цивилизации «Угольные Вёсла»'
    link=words[:2]+[(-1,-1,'заводит мнимую дружбу с'),(0,307,'дварфом Тикесом Зекдуэдином,'),
                   (-1,-1,'чтобы выведать тайны в'),(1,40,'Потрясённой Приманке.'),
                   (-1,-1,'Вымышленная личность — поэт Килоб Трубомечев из Угольных Вёсел.')]
    trick=date+'Миструм Кандошал выдала себя за поэтессу по имени Килоб Экемдастот '+group
    expected=trick+' и втёрлась в доверие к Тикесу Зекдуэдину (дварф), чтобы выведать тайны в селении Киксиосплек.'
    assert render(link)==expected,render(link)
    sorcerer=link.copy()
    sorcerer[3]=(0,307,'дварфом-некромантом Тикесом Зекдуэдином,')
    assert render(sorcerer)==expected.replace('(дварф)','(дварф-некромант)'),render(sorcerer)
    for role,base in [('мумией-дварфом','дварф-мумия'),('мрачным мясником-дварфом','мрачный мясник-дварф'),
                      ('дланью ночи','длань ночи'),('дварфом охотником из склепа','дварф, охотник из склепа'),
                      ('мужем сумеречного ужаса','муж сумеречного ужаса'),
                      ('дварфу окаянное создание','дварф, окаянное создание'),
                      ('дварфом чахнущий труп','дварф, чахнущий труп'),
                      ('дварф мавзолейный мясник','дварф, мавзолейный мясник')]:
        mystic=link.copy()
        mystic[3]=(0,307,role+' Тикесом Зекдуэдином,')
        assert render(mystic)==expected.replace('(дварф)','('+base+')'),render(mystic)
    lua.execute(b'mentor.caste=1')
    for role,base in [('супругу теневого тролля','супруг теневого тролля'),
                      ('спутником мерзкого тролля','спутник мерзкого тролля')]:
        mystic=link.copy()
        mystic[3]=(0,307,role+' Тикесу Зекдуэдину,')
        lua.execute(enc("df.global.world.raws.creatures.all[0].caste[1].caste_name[0]='"+base+"'"))
        assert render(mystic)==expected.replace('(дварф)','('+base+')'),render(mystic)
    # A different caste cannot be substituted even if the description starts the same.
    mystic[3]=(0,307,'спутником синего тролля Тикесом Зекдуэдином,')
    assert 'мерзкого' not in render(mystic)
    lua.execute(enc("""
        local creature=df.global.world.raws.creatures.all[0]
        creature.caste[1].caste_name[0]='дварф'
        creature.name[0]='человек-волк'
        creature.caste[0].caste_name[0]='женщина-волк'
        mentor.caste=0;mentor.sex=0;mentor.name.value='сана упурэллум'
    """))
    wolf=link.copy()
    wolf[3]=(0,307,'женщиной-волком Саной Упурэллум,')
    assert render(wolf)==expected.replace('Тикесу Зекдуэдину (дварф)','Сане Упурэллум (женщина-волк)'),render(wolf)
    lua.execute(enc("df.global.world.raws.creatures.all[0].caste[0].caste_name[0]='жена неуклюжего громилы'"))
    wolf[3]=(0,307,'жене неуклюжего громилы Сане Упурэллум,')
    assert 'Сане Упурэллум (жена неуклюжего громилы)' in render(wolf),render(wolf)
    lua.execute(enc("""
        local creature=df.global.world.raws.creatures.all[0]
        creature.name[0]='дварф';creature.caste[0].caste_name[0]='дварф';mentor.caste=1
        mentor.sex=1;mentor.name.value='тикес зекдуэдин'
    """))
    other_side=link[:2]+[(-1,-1,'выдаёт себя за другого (дварф, поэт Килоб Трубомечева из Угольных Вёсел) и втирается в доверие к'),
                           (0,307,'дварфу Тикесу Зекдуэдину,')]+link[4:6]
    for mode,index in [(2,1),(1,6)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert render(other_side)==expected,render(other_side)
    lua.execute(b'friend.identity1=21')
    assert not render(other_side).startswith(date)
    lua.execute(b'friend.identity1=19;friend.site=41')
    assert not render(other_side).startswith(date)
    lua.execute(b'friend.site=40;friend.identity2=21')
    both=link.copy()
    both[4]=(-1,-1,'под личиной «бард Пирни Ваянодурова из Угольных Вёсел», чтобы выведать тайны в')
    goal='выведать тайны в селении Киксиосплек.'
    assert render(both)==(trick+' и втёрлась в доверие к Тикесу Зекдуэдину (дварф), который сам '
        'выдавал себя за барда по имени Пирни Утраэнгдул '+group+'. Миструм хотела '+goal),render(both)
    # A missing second alias must never make this a one-sided disguise.
    assert not render(link).startswith(date)
    lua.execute(b'friend.rep2=27')
    mutual=link[:2]+[(-1,-1,'под личиной «поэт Килоб Трубомечева из Угольных Вёсел», и'),(0,307,'Тикес Зекдуэдин,'),
        (-1,-1,'под личиной «бард Пирни Ваянодуров из Угольных Вёсел», притворяются друзьями, чтобы выведать друг у друга тайны в'),link[5]]
    left='Миструм Кандошал под видом поэтессы по имени Килоб Экемдастот '+group
    right='Тикес Зекдуэдин под видом барда по имени Пирни Утраэнгдул '+group
    ending=' притворились друзьями, чтобы выведать друг у друга тайны в селении Киксиосплек.'
    assert render(mutual)==date+left+' и '+right+ending,render(mutual)
    lua.execute(b'friend.identity1=-1')
    mutual[2]=(-1,-1,'и')
    assert render(mutual)==date+'Миструм Кандошал и '+right+ending
    lua.execute(b'friend.identity2=-1')
    assert not render(mutual).startswith(date)
    lua.execute(b'''
        df.history_event_type[928]='FAILED_INTRIGUE_CORRUPTION'
        df.history_event_type[929]='HFS_FORMED_INTRIGUE_RELATIONSHIP'
        plot={year=22,seconds=117600,corruptor_hf=412,target_hf=307,corruptor_identity=-1,
              target_identity=21,site=40,kind=928,getType=function(s)return s.kind end}
        set_events(plot)
    ''')
    attempt=words[:2]+[(-1,-1,'пытается вовлечь в заговор'),(0,307,'Тикеса Дремотного,'),
        (-1,-1,'под личиной «бард Пирни Ваянодуров из Угольных Вёсел», чтобы спрятать в'),(1,40,'Приманке'),
        (-1,-1,'присвоенные деньги. При встрече с'),(0,307,'Тикесом Дремотным'),
        (0,412,'Миструм Ученосиренова'),(-1,-1,'неверно оценивает обстановку и прибегает к угрозам. План провалился.')]
    failed=(date+'Миструм Кандошал попыталась вовлечь в заговор Тикеса Зекдуэдина, выдававшего себя за барда '
        'по имени Пирни Утраэнгдул '+group+', чтобы спрятать в селении Киксиосплек присвоенные деньги. '
        'При встрече с Тикесом Зекдуэдином Миструм Кандошал неверно оценила обстановку и прибегла к угрозам. План провалился.')
    assert render(attempt)==failed,render(attempt)
    lua.execute(b'plot.kind=929')
    assert not render(attempt).startswith(date)
    lua.execute(b'plot.corruptor_identity=19;plot.target_identity=-1;mentor.sex=0')
    accepted=words[:2]+[(-1,-1,'под личиной «поэт Килоб Трубомечева из Угольных Вёсел», вовлекает в заговор своего возлюбленного'),
        (0,307,'Тикес Дремотная,'),(-1,-1,'чтобы найти в'),(1,40,'Приманке'),(-1,-1,'исполнителей своих замыслов. При встрече с'),
        (0,307,'Тикес Дремотная'),(0,412,'Миструм Ученосиренова'),(-1,-1,'пускает в ход лесть.'),
        (0,307,'Тикес Дремотная'),(-1,-1,'доверяет'),(0,412,'Миструм Ученосиренова'),
        (-1,-1,'и соглашается, несмотря на попытки союзников помешать заговору.')]
    success=(date+left+' вовлекла в заговор свою возлюбленную Тикес Зекдуэдин, чтобы найти в селении Киксиосплек '
        'исполнителей своих замыслов. При встрече с Тикес Зекдуэдин Миструм Кандошал пустила в ход лесть. '
        'Тикес Зекдуэдин доверяла Миструм Кандошал и согласилась, несмотря на попытки союзников помешать заговору.')
    assert render(accepted)==success,render(accepted)


def incidents(lua,render,date):
    """Multiple incidents at the same place do not share the victim or loot."""
    lua.execute(enc("""
        page.mode=1; page.index=7; structure_id=0; hall.kind=4; hall.name.nickname=''
        df.history_event_type[920]='HIST_FIGURE_WOUNDED'
        df.history_event_type[921]='HIST_FIGURE_NEW_PET'
        df.history_event_type[922]='ITEM_STOLEN'
        local w=df.global.world
        local race=w.raws.creatures.all[0]
        race.name[1]='пещерные драконы'
        digit={value='второй палец ноги, правая ступня'}
        race.caste=fighters({body_info={body_parts=fighters({name_singular=fighters(digit)})}})
        local function event(self) return self.kind end
        injury={wounder=412,woundee=307,year=22,seconds=117600,site=40,region=-1,
          woundee_race=0,woundee_caste=0,body_part=0,injury_type=1,getType=event,kind=920}
        tame={group=fighters(412),pets=fighters(0),year=22,seconds=117600,
          region=-1,layer=0,getType=event,kind=921}
        theft={histfig=412,year=22,seconds=117600,site=40,structure=-1,stash_site=-1,
          item=-1,theft_method=0,getType=event,kind=922}
        set_events(injury,tame,theft)
    """))
    first=[(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова')]
    lead=date+'Миструм Кандошал '
    loss=first+[(-1,-1,'отсекает второй палец ноги, правая ступня'),(0,307,'Тикеса Зекдуэдина.')]
    assert render(loss)==lead+'отсекла второй палец на правой ноге у Тикеса Зекдуэдина.',render(loss)
    for edit in ('injury.injury_type=0','injury.woundee=412','injury.body_part=4','who.name.nickname="player"'):
        lua.execute(edit.encode())
        assert not render(loss).startswith(date)
        lua.execute(b'injury.injury_type=1;injury.woundee=307;injury.body_part=0;who.name.nickname=""')
    pet=first+[(-1,-1,'приручает местных животных (пещерные драконы) в'),(5,0,'глубинах мира.')]
    assert render(pet)==lead+'приручила пещерных драконов в глубинах мира.',render(pet)
    lua.execute(b'tame.pets=fighters(0,2)')
    assert not render(pet).startswith(date)
    lua.execute(b'set_events(theft,theft)')
    def item(name):
        return first+[(-1,-1,'похищает '+name+' из'),(1,40,'Приманки'),(-1,-1,'во время события «Набег».')]
    tail=' в селении Киксиосплек во время события «Набег».'
    assert render(item('рог лося серьга'))==lead+'похитила серьгу из рога лося'+tail
    assert render(item('кольцо из рога козы'))==lead+'похитила кольцо из рога козы'+tail
    # A generated raid title repeats the linked attacker and town using
    # alternate names. Its ordinal belongs to the raid, not the thief.
    lua.execute(enc("""
        theft.id=4345
        who.caste=0
        local race=df.global.world.raws.creatures.all[0]
        original_species=race.name[0]
        race.name[0]='рух'
        race.caste[0].caste_name={[0]='рух'}
        df.history_event_collection_type[10]='BEAST_ATTACK'
        raid={id=504,site=40,ordinal=2,events=fighters(4345),attacker_hf=fighters(412),
              getType=function()return 10 end}
        df.global.world.history.event_collections={all=fighters(raid)}
        set_events(theft)
    """))
    attack=item('кальцитовый амулет')
    attack[-1]=(-1,-1,'во время события «Второй набег на Приманку. Нападающий — рух Миструм Ученосиренова».')
    wanted=date+'Миструм Кандошал (рух) похитила кальцитовый амулет во время второго набега на селение Киксиосплек.'
    assert render(attack)==wanted,render(attack)
    for bad in (b'raid.events[0]=4346',b'raid.site=41',b'raid.ordinal=3',b'raid.attacker_hf[0]=307'):
        lua.execute(bad)
        assert 'во время события «Второй набег' in render(attack)
        lua.execute(b'raid.events[0]=4345;raid.site=40;raid.ordinal=2;raid.attacker_hf[0]=412')
    assert render(item('рог лося серьга'))==lead+'похитила серьгу из рога лося'+tail
    # Two distinct attacks on this town occurred within the same part
    # of the season. Only the matching ordinal may be used for each item.
    lua.execute(b"""
        local second={}
        for k,v in pairs(theft) do second[k]=v end
        second.id=4346;second.seconds=119000
        local more={id=505,site=40,ordinal=3,events=fighters(4346),attacker_hf=fighters(412),
                    getType=raid.getType}
        df.global.world.history.event_collections.all=fighters(raid,2)
        df.global.world.history.event_collections.all[1]=more
        set_events(theft,second)
    """)
    assert render(attack)==wanted,render(attack)
    third=item('мраморную корону')
    third[-1]=(-1,-1,attack[-1][2].replace('Второй','Третий'))
    assert render(third)==wanted.replace('кальцитовый амулет','мраморную корону').replace('второго','третьего')
    lua.execute(b'set_events(theft);df.global.world.history.event_collections.all=fighters(raid)')
    lua.execute(b"""
        df.history_event_collection_type[10]='THEFT'
        raid.thief_hf=fighters(307,2)
        raid.thief_hf[1]=412
    """)
    theft=item('кальцитовый амулет')
    theft[-1]=(-1,-1,'во время события «Вторая кража в Приманке».')
    loss=lead+'похитила кальцитовый амулет в селении Киксиосплек.'
    assert render(theft)==loss+' Это была вторая кража в истории селения.',render(theft)
    lua.execute(b'raid.ordinal=25')
    theft[-1]=(-1,-1,'во время события «Кража в Приманке (25-й случай)».')
    assert render(theft)==loss+' Это была 25-я кража в истории селения.',render(theft)
    lua.execute(b'raid.ordinal=3')
    assert '25-й случай' in render(theft)
    lua.execute(b'raid.ordinal=25;set_events(theft,theft)')
    assert '25-й случай' in render(theft)
    lua.execute(b'df.global.world.history.event_collections=nil')
    lua.execute(b'theft.theft_method=2')
    assert not render(item('кольцо')).startswith(date)
    lua.execute(b'''
        theft.theft_method=0; theft.structure=0; theft.item=19
        df.item_type={SLAB=87};scr.codices=fighters(19)
        local words={[0]=95,2150,-1,-1,-1,-1,-1}
        slab={id=19,name=generated(words,{[0]=7,[1]=0}),item={getType=function()return 87 end}}
        df.global.world.artifacts={all=fighters(slab)}
        page.mode=4;page.index=0
    ''')
    named=first+[(-1,-1,'похищает'),(3,19,'Погребённую Судьбу'),(-1,-1,'из'),(7,40,'Рога Лесов'),
                 (-1,-1,'в'),(1,40,'Приманке'),(-1,-1,'во время события «Набег».')]
    expected=lead+'похитила плиту «Погребённая судьба» на рынке «Рог Лесов» селения Киксиосплек во время события «Набег».'
    assert render(named)==expected,render(named)
    lua.execute(b'raid.ordinal=1;df.global.world.history.event_collections={all=fighters(raid)};set_events(theft)')
    labeled=named[:-1]+[(-1,-1,'во время события «Кража предмета "Погребённая Судьба" в поселении "Приманка"».')]
    assert render(labeled)==expected.replace(' во время события «Набег»',''),render(labeled)
    lua.execute(b'df.global.world.history.event_collections=nil')
    # A named artifact uses a different link kind from a written work.
    # Its name in isolation is the page heading, not the declined caption.
    lua.execute(b'''
        page.mode=3;scr.artifacts=fighters(19)
        slab.item.getType=function()return 37 end
    ''')
    artifact=named[:-1]
    artifact[3]=(2,19,'Погребённую Судьбу')
    artifact[-1]=(1,40,'Приманке.')
    wanted=lead+'похитила артефакт «Погребённая Судьба» на рынке «Рог Лесов» селения Киксиосплек.'
    assert render(artifact)==wanted,render(artifact)
    # In long site histories the link to the thief comes last. The site,
    # the building and the artifact must still point at the same records.
    lua.execute(b'page.mode=2;page.index=1')
    reverse=[(-1,-1,'In the early summer of 22,'),(2,19,'Погребённая Судьба'),(-1,-1,'was stolen from'),
             (7,40,'Рог Лесов'),(-1,-1,'in'),(1,40,'Приманка'),(-1,-1,'by'),(0,412,'Миструм Ученосиренова.')]
    end='похитила Миструм Кандошал.'
    start=date+'артефакт «Погребённая Судьба» '
    assert render(reverse)==start+'на рынке «Рог Лесов» селения Киксиосплек '+end,render(reverse)
    lua.execute(b'theft.structure=-1')
    assert not render(reverse).startswith(date)
    assert render(reverse[:3]+reverse[5:])==start+'в селении Киксиосплек '+end
    lua.execute(b'slab.name.nickname="player"')
    assert not render(reverse[:3]+reverse[5:]).startswith(date)
    lua.execute(b'''
        slab.name.nickname=""
        theft.item=-1
        df.history_event_collection_type[10]='BEAST_ATTACK'
        df.global.world.history.event_collections={all=fighters(raid)}
    ''')
    raid=[(-1,-1,'In the early summer of 22, a улитка панцирный кольцо was stolen from'),
          (1,40,'Приманка'),(-1,-1,'by'),(0,412,'the рух Миструм Ученосиренова'),
          (-1,-1,'during The Rampage of the рух Миструм Ученосиренова in Приманка.')]
    want=date+'во время набега на селение Киксиосплек кольцо из раковины улитки похитила Миструм Кандошал (рух).'
    assert render(raid)==want,render(raid)
    for species,material in [('прудовая черепаха','панциря прудовой черепахи'),('краб','панциря краба')]:
        other=[(-1,-1,raid[0][2].replace('улитка',species))]+raid[1:]
        assert render(other)==want.replace('раковины улитки',material),render(other)
    for ore,object_name in [('полосчатый агат','большой полосчатый агат'),('бирюза','большую бирюзу')]:
        gem=[(-1,-1,'In the early summer of 22, a large '+ore+' was stolen from')]+raid[1:]
        assert render(gem)==want.replace('кольцо из раковины улитки',object_name),render(gem)
    lua.execute(b'raid.ordinal=2')
    assert not render(raid).startswith(date)
    lua.execute(enc("""
        local w=df.global.world
        before_sites=w.world_data.sites
        den={id=51,type=2,name={value='алейафира рураменимо',has_name=true,nickname=''}}
        w.world_data.sites=fighters(town,2)
        w.world_data.sites[1]=den
        theft.stash_site=51;theft.item=19;theft.structure=0
    """))
    raid_tail=[(-1,-1,'during The Второй Rampage of the рух Миструм Ученосиренова in Приманка and brought to'),
               (1,51,'Гроты.')]
    named_raid=reverse[:-1]+raid[3:4]+raid_tail
    stolen=start+'на рынке «Рог Лесов» во время второго набега на селение Киксиосплек '
    carried='унесла добычу в пещеру Алейафира Рураменимо.'
    assert render(named_raid)==stolen+'похитила Миструм Кандошал (рух) и '+carried,render(named_raid)
    lua.execute(b'den.name.nickname="player"')
    assert not render(named_raid).startswith(date)
    lua.execute(b'den.name.nickname="";theft.item=-1;df.history_event_collection_type[10]="THEFT"')
    by_market=[(-1,-1,'In the early summer of 22, a буйвол костяной серьга was stolen from')]+reverse[3:7]+[
        (0,412,'Миструм Ученосиренова'),(-1,-1,'during The Второй Кража at Приманка and brought to'),(1,51,'Гроты.')]
    assert render(by_market)==(date+'на рынке «Рог Лесов» селения Киксиосплек серьгу из кости буйвола '+end+
        ' Это была вторая кража в истории селения. Затем она '+carried),render(by_market)
    lua.execute(b'''
        page.mode=4;page.index=0;theft.item=19;theft.structure=0
        theft.stash_site=-1
        df.global.world.world_data.sites=before_sites
        df.global.world.raws.creatures.all[0].name[0]=original_species
        df.global.world.history.event_collections=nil
        slab.item.getType=function()return 87 end
    ''')
    lua.execute(b'slab.name.nickname="player"')
    assert 'плиту «' not in render(named)
    lua.execute(b'slab.name.nickname="";scr.codices[0]=18')
    assert not render(named).startswith(date)
    lua.execute(b'scr.codices[0]=19;structure_id=2')
    assert not render(named).startswith(date)
    lua.execute(b'''
        df.history_event_type[923]='ARTIFACT_STORED'
        df.history_event_type[924]='ARTIFACT_CREATED'
        df.history_event_type[925]='ARTIFACT_LOST'
        structure_id=0
        stored={year=22,seconds=117600,histfig=412,artifact=19,site=40,building=0,getType=function()return 923 end}
        made={year=22,seconds=117600,creator_hfid=412,artifact_id=19,site=40,getType=function()return 924 end}
        lost={year=22,seconds=117600,artifact=19,site=40,subregion_id=-1,getType=function()return 925 end}
        set_events(stored,made,lost)
    ''')
    keeping=first+[(-1,-1,'оставляет'),(3,19,'Погребённая судьба'),(-1,-1,'на хранение в здании'),
                   (7,40,'«Рог Лесов»'),(-1,-1,'в'),(1,40,'Приманке.')]
    want=lead+'оставила на хранение плиту «Погребённая судьба» на рынке «Рог Лесов» в селении Киксиосплек.'
    assert render(keeping)==want,render(keeping)
    native=first[:1]+[(3,19,'Погребённая судьба')]
    authorship=native+[(-1,-1,'появляется в местности'),(1,40,'Приманке.'),(-1,-1,'Создатель —'),
                       (0,412,'человек Миструм Ученосиренова.')]
    opening=date+'плита «Погребённая судьба» '
    assert render(authorship)==opening+'появилась в селении Киксиосплек. Её создала Миструм Кандошал (человек).',render(authorship)
    assert render(native+[(-1,-1,'теряется в'),(1,40,'Приманке.')])==opening+'была утрачена в селении Киксиосплек.'
    for edit in ('stored.artifact=20','stored.site=42','stored.building=1','stored.histfig=307',
                 'stored.seconds=0','slab.name.nickname="player"','town.name.nickname="custom"'):
        lua.execute(edit.encode())
        assert not render(keeping).startswith(date),edit
        lua.execute(b'stored.artifact=19;stored.site=40;stored.building=0;stored.histfig=412;stored.seconds=117600;slab.name.nickname="";town.name.nickname=""')
    lua.execute(b'set_events(stored,stored)')
    assert not render(keeping).startswith(date)
    lua.execute(b"""
        another_site={}
        for k,v in pairs(stored) do another_site[k]=v end
        another_site.site=41
        set_events(stored,another_site)
    """)
    assert render(keeping)==want,render(keeping)
    lua.execute(b'another_site.site=40;another_site.building=1')
    assert render(keeping)==want,render(keeping)
    lua.execute(b'another_site.building=0;another_site.histfig=307')
    assert render(keeping)==want,render(keeping)
    lua.execute(b'another_site.histfig=412')
    assert not render(keeping).startswith(date)


def possessions(lua,render,date):
    """Rebuild the claimant and the artifact name from independent records."""
    lua.execute(b"""
        page.mode=3;page.index=0;scr.artifacts=fighters(19)
        slab.item.getType=function()return 37 end
        df.history_event_type[930]='ARTIFACT_CLAIM_FORMED'
        claim={year=22,seconds=117600,histfig=412,entity=-1,position_profile=-1,
               claim_type=2,artifact=19,circumstance={type=251},reason={type=-1},
               getType=function()return 930 end}
        set_events(claim)
    """)
    first=[(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова')]
    obj=(2,19,'Погребённую Судьбу.')
    far=first+[(-1,-1,'издалека заявляет свои права на'),obj]
    wanted=date+'Миструм Кандошал издалека заявила права на артефакт «Погребённая Судьба».'
    assert render(far)==wanted,render(far)
    lua.execute(b'claim.circumstance.type=-1')
    assert not render(far).startswith(date)
    nearby=first+[(-1,-1,'присваивает'),obj]
    assert render(nearby)==wanted.replace('издалека ',''),render(nearby)
    lua.execute(b'claim.claim_type=1')
    assert not render(nearby).startswith(date)
    family=first+[(-1,-1,'делает'),(2,19,'Погребённую Судьбу'),(-1,-1,'семейной реликвией.')]
    inherited=date+'Миструм Кандошал объявила артефакт «Погребённая Судьба» семейной реликвией.'
    assert render(family)==inherited,render(family)
    for mode,index in [(3,0),(1,7)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert render(family)==inherited
    for edit,restore in [('slab.name.nickname="player"','slab.name.nickname=""'),
                         ('who.name.nickname="player"','who.name.nickname=""'),
                         ('claim.histfig=307','claim.histfig=412'),('claim.artifact=20','claim.artifact=19'),
                         ('claim.seconds=0','claim.seconds=117600'),('claim.reason.type=5','claim.reason.type=-1'),
                         ('page.index=6','page.index=7'),('set_events(claim,claim)','set_events(claim)')]:
        lua.execute(edit.encode())
        assert not render(family).startswith(date),edit
        lua.execute(restore.encode())
    lua.execute(b'claim.claim_type=2;claim.histfig=-1;claim.entity=87;page.mode=6;page.index=0')
    group=nearby.copy()
    group[1]=(6,87,'Угольные Вёсла')
    group[2]=(-1,-1,'присваивают')
    civic=date+'представители цивилизации «Угольные Вёсла» заявили права на артефакт «Погребённая Судьба».'
    assert render(group)==civic,render(group)
    lua.execute(b'claim.entity=88')
    assert not render(group).startswith(date)
    lua.execute(b"""
        page.mode=3;page.index=0
        df.history_event_type[931]='ARTIFACT_GIVEN'
        gift={artifact=19,giver_hf=412,giver_entity=-1,receiver_hf=307,receiver_entity=-1,
              year=22,seconds=117600,circumstance={type=-1},reason={type=-1},
              spec_flag={inherited=false},getType=function()return 931 end}
        set_events(gift)
    """)
    # The passive form starts with the item and puts the giver last.
    offered=[(-1,-1,'In the early summer of 22,'),(2,19,'Погребённая Судьба'),(-1,-1,'was offered to'),
             (0,307,'Тикес Зекдуэдин'),(-1,-1,'by'),(0,412,'Миструм Ученосиренова.')]
    lead=date+'артефакт «Погребённая Судьба» '
    expected=lead+'в дар Тикесу Зекдуэдину предложила Миструм Кандошал.'
    assert render(offered)==expected,render(offered)
    # Two distinct days can carry identical offers and the same displayed date.
    lua.execute(b'second_gift=setmetatable({seconds=126000},{__index=gift});set_events(gift,second_gift)')
    assert render(offered)==expected,render(offered)
    lua.execute(b'set_events(gift)')
    for edit,restore in [('gift.spec_flag.inherited=true','gift.spec_flag.inherited=false'),
                         ('gift.receiver_hf=412','gift.receiver_hf=307'),('gift.giver_hf=307','gift.giver_hf=412'),
                         ('gift.receiver_entity=87','gift.receiver_entity=-1'),
                         ('mentor.name.nickname="player"','mentor.name.nickname=""'),
                         ('gift.circumstance.type=10','gift.circumstance.type=-1')]:
        lua.execute(edit.encode())
        assert not render(offered).startswith(date),edit
        lua.execute(restore.encode())
    lua.execute(b'gift.receiver_hf=-1;gift.receiver_entity=87')
    guild=offered.copy()
    guild[3]=(6,87,'Угольные Вёсла')
    assert render(guild)==lead+'в дар цивилизации «Угольные Вёсла» предложила Миструм Кандошал.',render(guild)
    lua.execute(b'df.item_type.BOOK=37;page.mode=4;scr.codices=fighters(19)')
    untitled=guild.copy()
    untitled[1]=(3,19,'Untitled')
    assert render(untitled)==date+'кодекс без названия в дар цивилизации «Угольные Вёсла» предложила Миструм Кандошал.',render(untitled)
    lua.execute(b'page.mode=3;df.item_type.BOOK=nil;gift.receiver_hf=307')
    active=first+[(-1,-1,'преподносит'),(2,19,'Погребённую Судьбу'),(-1,-1,'в дар'),
                  (0,307,'Тикесу Зекдуэдину'),(-1,-1,'из'),(6,87,'Угольных Вёсел.')]
    receipt='Тикесу Зекдуэдину из цивилизации «Угольные Вёсла»'
    assert render(active)==date+'Миструм Кандошал предложила артефакт «Погребённая Судьба» в дар '+receipt+'.',render(active)
    lua.execute(b'mentor.race=0;mentor.caste=0;local r=df.global.world.raws.creatures.all[0];r.creature_id="DEMON_8"')
    for base,dative in [('ящероподобное чудище','ящероподобному чудище'),('оленеподобный громила','оленеподобному громила')]:
        lua.execute(enc(f"df.global.world.raws.creatures.all[0].name[0]='{base}'"))
        titled=active.copy()
        titled[5]=(0,307,dative+' Тикесу Зекдуэдину')
        assert 'Тикесу Зекдуэдину ('+base+') из цивилизации' in render(titled),render(titled)
    lua.execute(enc("mentor.sex=-1;df.global.world.raws.creatures.all[0].name[0]='трёхглазое исчадие'"))
    assert 'трёхглазому исчадию по имени Тикес Зекдуэдин из цивилизации' in render(active),render(active)
    lua.execute(b'df.global.world.raws.creatures.all[0].name[0]="monitor monster"')
    assert 'вараноподобному чудовищу по имени Тикес Зекдуэдин из цивилизации' in render(active),render(active)
    lua.execute(b'mentor.race=-1;mentor.sex=1')
    dual=offered[:4]+[(-1,-1,'of'),(6,87,'Угольные Вёсла')]+offered[4:]
    assert render(dual)==lead+'в дар '+receipt+' предложила Миструм Кандошал.',render(dual)
    lua.execute(b'set_events(claim);claim.entity=87')
    own=offered[:2]+[(-1,-1,'was claimed by'),(6,87,'Угольные Вёсла.')]
    assert render(own)==date+'на артефакт «Погребённая Судьба» заявили права представители цивилизации «Угольные Вёсла».',render(own)
    lua.execute(b'claim.entity=-1;claim.histfig=412')
    own[3]=(0,412,'Миструм Ученосиренова.')
    assert render(own)==date+'на артефакт «Погребённая Судьба» заявила права Миструм Кандошал.',render(own)
    lua.execute(b'claim.claim_type=1')
    own[2]=(-1,-1,'was made a family heirloom by')
    assert render(own)==lead+'объявила семейной реликвией Миструм Кандошал.',render(own)
    # A claim identifies a position assignment. Its ID is not a position ID.
    lua.execute(enc("""
        claim.claim_type=0;claim.entity=88;claim.histfig=-1;claim.position_profile=9
        assignment={id=9,position_id=48}
        local title=role(48,'CUSTOM_LAW_MAKER','законодатель')
        council.positions={assignments=fighters(assignment),own=fighters(title)}
    """))
    badge=first[:1]+[(6,88,'Ущелье Материков'),(-1,-1,'делает'),(2,19,'Погребённую Судьбу'),
                     (-1,-1,'символом законодатели.')]
    sign=date+'представители сообщества «Ущелье Материков» объявили артефакт «Погребённая Судьба» знаком власти законодателя.'
    assert render(badge)==sign,render(badge)
    other=offered[:2]+[(-1,-1,'was made a symbol of the законодатель by'),(6,88,'Ущелье Материков.')]
    assert render(other)==lead+'стал знаком власти законодателя в сообществе «Ущелье Материков».',render(other)
    lua.execute(b'assignment.position_id=9')
    assert not render(badge).startswith(date)
    lua.execute(enc("assignment.position_id=48;council.positions.own=fighters(role(48,'BARON','барон'))"))
    region=badge.copy()
    region[2]=(-1,-1,'объявляет')
    region[4]=(-1,-1,'символом должности «барон» в Хватохвостах.')
    assert render(region)==sign.replace('законодателя.', 'барона в Хватохвостах.'),render(region)
    for word,gen in [('master','главы'),('chieftain','вожака'),('boss','главаря')]:
        lua.execute(enc(f"council.positions.own=fighters(role(48,'CUSTOM_LAW_MAKER','{word}'))"))
        badge[4]=(-1,-1,'знаком власти мастера.' if word=='master' else 'символом должности «'+('вожак' if word=='chieftain' else 'главарь')+'».')
        assert render(badge)==sign.replace('законодателя.',gen+'.'),render(badge)
    lua.execute(b'claim.entity=87')
    assert not render(region).startswith(date)


def trophies(lua,render,date):
    """The same item may be named, looted or recovered on the day of a fight."""
    lua.execute(b"""
        page.mode=3;page.index=0
        take={year=22,seconds=117600,id=784,item=19,histfig=412,site=40,structure=-1,
            region=-1,layer=-1,stash_site=-1,theft_method=2,circumstance={type=232,data={Murdered=307}},
            reason={type=-1},getType=function()return 922 end}
        set_events(take)
    """)
    time=(-1,-1,'In the early summer of 22,')
    obj=(2,19,'Погребённая Судьба')
    site=(1,40,'Потрясённая Приманка')
    owner=(0,412,'Миструм Ученосиренова')
    other=(0,307,'Тикес Зекдуэдин.')
    intro=[time,obj,(-1,-1,'was looted from'),site,(-1,-1,'by'),owner]
    kill=intro+[(-1,-1,'after murdering'),other]
    label='артефакт «Погребённая Судьба» '
    base=date+label+'из селения Киксиосплек '
    prize=base+'забрала как добычу Миструм Кандошал, убив Тикеса Зекдуэдина.'
    assert render(kill)==prize,render(kill)
    for edit,back in [
            ('take.circumstance.data.Murdered=7','take.circumstance.data.Murdered=307'),
            ('take.histfig=7','take.histfig=412'),('take.site=41','take.site=40'),
            ('take.item=27','take.item=19'),('take.structure=0','take.structure=-1'),
            ('take.year=21','take.year=22'),('take.theft_method=3','take.theft_method=2'),
            ('take.reason.type=69','take.reason.type=-1'),('take.stash_site=40','take.stash_site=-1'),
            ('page.index=1','page.index=0'),('mentor.name.nickname="player"','mentor.name.nickname=""'),
            ('who.name.nickname="player"','who.name.nickname=""'),('slab.name.nickname="player"','slab.name.nickname=""')]:
        lua.execute(edit.encode())
        assert not render(kill).startswith(date),edit
        lua.execute(back.encode())
    lua.execute(b'take.theft_method=3')
    returned=kill.copy()
    returned[2]=(-1,-1,'was recovered from')
    assert render(returned)==base+'вернула Миструм Кандошал, убив Тикеса Зекдуэдина.',render(returned)
    lua.execute(b'take.circumstance={type=229,data={Defeated=307}}')
    returned[6]=(-1,-1,'after defeating')
    assert render(returned)==base+'вернула Миструм Кандошал, победив Тикеса Зекдуэдина.',render(returned)
    lua.execute(b'take.theft_method=2')
    fought=[(-1,-1,'Ранним летом 22 года'),owner,(-1,-1,'побеждает'),other,
            (-1,-1,'в'),site,(-1,-1,'и забирает в качестве трофея'),obj,(-1,-1,'».')]
    first=date+'Миструм Кандошал победила Тикеса Зекдуэдина в селении Киксиосплек '
    assert render(fought)==first+'и забрала как трофей '+label.strip()+'.',render(fought)
    lua.execute(b'take.site=-1')
    duel=[(-1,-1,'Ранним летом 22 года после победы над'),other,owner,
          (-1,-1,'забирает'),obj,(-1,-1,'как трофей.')]
    won=date.rstrip()+', победив Тикеса Зекдуэдина, Миструм Кандошал забрала '+label+'как трофей.'
    assert render(duel)==won,render(duel)
    assert not render(fought).startswith(date)
    lua.execute(b'take.site=40')
    assert not render(duel).startswith(date)
    lua.execute(b"""
        made.flags2={name_only=true};made.circumstance=take.circumstance
        made.reason={type=-1};made.entity=-1
        set_events(made)
    """)
    name=[(-1,-1,'Ранним летом 22 года'),obj,(-1,-1,'получает имя в'),site,(-1,-1,'от'),
          owner,(-1,-1,'после победы над'),other]
    got=date+'артефакт получил имя «Погребённая Судьба»'
    ending='. Так его назвала Миструм Кандошал, победив Тикеса Зекдуэдина.'
    assert render(name)==got+' в селении Киксиосплек'+ending,render(name)
    lua.execute(b'made.site=-1')
    short=name[:2]+[(-1,-1,'получает имя от')]+name[5:]
    assert render(short)==got+ending,render(short)
    assert not render(name).startswith(date)
    lua.execute(b'made.flags2.name_only=false; made.site=40')
    assert not render(name).startswith(date)
    lua.execute(b"""
        made.flags2.name_only=true;made.circumstance={type=230}
        made.reason={type=69,data={sanctify_hf=307}}
    """)
    memorial=[name[0],obj,(-1,-1,'получает имя от'),owner,(-1,-1,'in order to sanctify'),other,
              (-1,-1,'as the item was a favorite possession в'),site]
    head=date+'имя «Погребённая Судьба» Миструм Кандошал дала '
    tail='Тикеса Зекдуэдина, почтив его память в селении Киксиосплек.'
    loved=head+'любимой вещи '+tail
    assert render(memorial)==loved,render(memorial)
    lua.execute(b'made.circumstance.type=231')
    assert not render(memorial).startswith(date)
    memorial[6]=(-1,-1,'by preserving a part of the body в')
    body=head+'реликвии с частицей останков '+tail
    assert render(memorial)==body,render(memorial)
    lua.execute(b'made.reason.data.sanctify_hf=7')
    assert not render(memorial).startswith(date)
    # A site history keeps all links in English order. The chronology
    # must agree with the item and both people even in this layout.
    lua.execute(b'page.mode=2;page.index=1;made.circumstance.type=230;made.reason.data.sanctify_hf=307')
    in_town=[time,obj,(-1,-1,'received its name in'),site,(-1,-1,'from'),owner]
    tribute=in_town+[(-1,-1,'in order to sanctify'),other,
                     (-1,-1,'as the item was a favorite possession.')]
    remembered=got+' в селении Киксиосплек. Так Миструм Кандошал почтила память Тикеса Зекдуэдина, '
    assert render(tribute)==remembered+'дав имя его любимой вещи.',render(tribute)
    lua.execute(b'made.circumstance.type=231')
    tribute[-1]=(-1,-1,'by preserving a part of the body.')
    assert render(tribute)==remembered+'сохранив частицу его останков как реликвию.',render(tribute)
    lua.execute(b'made.circumstance=take.circumstance;made.reason={type=-1}')
    fight=in_town+[(-1,-1,'after defeating'),other]
    assert render(fight)==got+' в селении Киксиосплек'+ending,render(fight)
    lua.execute(b'page.mode=3;page.index=0;made.flags2=nil;made.reason=nil;made.circumstance=nil')
    lua.execute(b"""
        take.circumstance={type=-1}; take.theft_method=1
        set_events(take)
    """)
    seizure=[time,obj,(-1,-1,'was confiscated from'),site,(-1,-1,'by'),owner]
    verb='конфисковала Миструм Кандошал.'
    assert render(seizure)==date+label+'в селении Киксиосплек '+verb,render(seizure)
    lua.execute(b'take.theft_method=2')
    assert not render(seizure).startswith(date)
    lua.execute(b"""
        df.history_event_collection_type[14]='SITE_CONQUERED'
        conquered={getType=function()return 14 end,events=fighters(784),id=62,ordinal=1,site=40,
                   start_year=22,start_seconds=117600,main_event_type=1}
        df.global.world.history.event_collections={all=fighters(conquered)}
        take.theft_method=1;take.circumstance={type=233,data={HistEventCollection=62}}
    """)
    razed=seizure+[(-1,-1,'during The Разрушение of Потрясённая Приманка.')]
    assert render(razed)==date+label+'при разрушении селения Киксиосплек '+verb,render(razed)
    lua.execute(b'conquered.site=41')
    assert not render(razed).startswith(date)
    lua.execute(b'conquered.site=40;conquered.main_event_type=47;conquered.ordinal=4;take.theft_method=2')
    assert not render(razed).startswith(date)
    spoils=[name[0],owner,(-1,-1,'вывозит'),obj,(-1,-1,'из'),site,
            (-1,-1,'как добычу. Событие носит имя «Четвёртый разгром потрясённой приманки».')]
    start=date+'Миструм Кандошал захватила как добычу '+label
    end='при четвёртом разгроме селения Киксиосплек.'
    assert render(spoils)==start+end,render(spoils)
    lua.execute(b'page.mode=2;page.index=1')
    sacked=intro+[(-1,-1,'during The Четвёртый Мародёрство of Потрясённая Приманка.')]
    past=date+label+'при четвёртом разгроме селения Киксиосплек захватила как добычу Миструм Кандошал.'
    assert render(sacked)==past,render(sacked)
    lua.execute(b'page.mode=3;page.index=0')
    for edit,back in [
            ('conquered.ordinal=3','conquered.ordinal=4'),('conquered.main_event_type=48','conquered.main_event_type=47'),
            ('conquered.events=fighters(985)','conquered.events=fighters(784)'),
            ('conquered.start_year=19','conquered.start_year=22'),
            ('conquered.start_seconds=127600','conquered.start_seconds=117600'),
            ('take.circumstance.data.HistEventCollection=61','take.circumstance.data.HistEventCollection=62'),
            ('town.name.nickname="player"','town.name.nickname=""')]:
        lua.execute(edit.encode())
        assert not render(spoils).startswith(date),edit
        lua.execute(back.encode())
    lua.execute(b'take.structure=0;structure_id=0')
    inside=spoils[:4]+[(-1,-1,'из здания'),(7,40,'«Рог Лесов»'),(-1,-1,'в поселении')]+spoils[5:]
    assert render(inside)==start+'с рынка «Рог Лесов» '+end,render(inside)
    at_market=intro[:3]+[(7,40,'«Рог Лесов»'),(-1,-1,'in')]+sacked[3:]
    assert render(at_market)==past.replace('при четвёртом','с рынка «Рог Лесов» при четвёртом'),render(at_market)
    lua.execute(b'structure_id=1')
    assert not render(at_market).startswith(date)
    lua.execute(b'structure_id=0')
    assert not render(spoils).startswith(date)
    lua.execute(b'conquered.main_event_type=50;conquered.ordinal=2')
    inside[-1]=(-1,-1,'как добычу. Событие носит имя «Второе завоевание Потрясённой Приманки».')
    assert render(inside)==start+'с рынка «Рог Лесов» при втором завоевании селения Киксиосплек.',render(inside)
    lua.execute(b'df.global.world.history.event_collections=nil')


def steal_plots(lua,render,date):
    """Party indices refer to slots of one agreement. They need not be consecutive figure IDs."""
    lua.execute(b"""
        page.mode=3;page.index=0
        df.history_event_type[936]='AGREEMENT_FORMED'
        df.agreement_details_type={[6]='PlotStealArtifact',[8]='PlotAssassination'}
        function party(id,n)
            return {id=id,histfig_ids=fighters(n),entity_ids=fighters(nil,0)}
        end
        plan={actor_index=1,influencer_index=0,intermediary_index=-1,artifact_id=19}
        detail={type=6,year=22,year_tick=117600,data={PlotStealArtifact=plan}}
        pact={id=38,parties=fighters(party(0,307),2),details=fighters(detail)}
        pact.parties[1]=party(1,412)
        df.global.world.agreements={all=fighters(pact)}
        form_pact={agreement_id=38,year=22,seconds=117600,getType=function()return 936 end}
        set_events(form_pact)
    """)
    intro=[(-1,-1,'In the early summer of 22,'),(0,412,'Миструм Ученосиренова'),
        (-1,-1,'plotted to steal'),(2,19,'Погребённая Судьба')]
    patron=(0,307,'Тикес Зекдуэдин')
    influence=intro+[(-1,-1,'under the influence of'),patron]
    clause=date+'Миструм Кандошал задумала похитить артефакт «Погребённая Судьба» '
    direct=clause+'под влиянием Тикеса Зекдуэдина.'
    assert render(influence)==direct,render(influence)
    request=intro+[(-1,-1,'approached by'),patron]
    task='to handle the matter directly or through another party'
    plain=request+[(-1,-1,task+'.')]
    asked=clause+'по просьбе Тикеса Зекдуэдина. Кражу можно было совершить лично или поручить другому.'
    assert render(plain)==asked,render(plain)
    lua.execute(b"""
        pact.parties=fighters(party(0,307),3);pact.parties[1]=party(1,412)
        pact.parties[2]=party(2,7);plan.intermediary_index=2
    """)
    middle=(0,7,'Иной')
    via=influence+[(-1,-1,'via'),middle]
    arranged=request+[(-1,-1,task+' via'),middle]
    agent=' Посредником выступил Иной.'
    assert render(via)==direct+agent,render(via)
    assert render(arranged)==asked+agent,render(arranged)
    assert not render(influence).startswith(date)
    for edit,back in [('plan.actor_index=0','plan.actor_index=1'),('plan.influencer_index=1','plan.influencer_index=0'),
            ('plan.intermediary_index=3','plan.intermediary_index=2'),('plan.artifact_id=10','plan.artifact_id=19'),
            ('pact.id=16','pact.id=38'),('detail.type=8','detail.type=6'),('detail.year_tick=120033','detail.year_tick=117600'),
            ('pact.parties[0].histfig_ids=fighters(307,2)','pact.parties[0].histfig_ids=fighters(307)'),
            ('pact.parties[0].entity_ids=fighters(88)','pact.parties[0].entity_ids=fighters(nil,0)'),
            ('who.name.nickname="player"','who.name.nickname=""'),('slab.name.nickname="player"','slab.name.nickname=""'),
            ('page.index=1','page.index=0')]:
        lua.execute(edit.encode())
        assert not render(via).startswith(date),edit
        lua.execute(back.encode())
    lua.execute(b'set_events(form_pact,form_pact)')
    assert render(via)==direct+agent


def succession(lua,render,date):
    """The heir, the deceased and the person who gave a family its name can differ."""
    lua.execute(b"""
        page.mode=4;page.index=0;scr.codices=fighters(19)
        slab.item.getType=function()return 87 end
        df.history_event_type[935]='ARTIFACT_POSSESSED'
        transfer={year=22,seconds=117600,histfig=412,artifact=19,site=40,subregion_id=-1,feature_layer_id=-1,
                  reason={type=77,data={artifact_is_symbol_of_entity_position=87}},
                  circumstance={type=-1},getType=function()return 935 end}
        set_events(transfer)
    """)
    time=(-1,-1,'Ранним летом 22 года')
    en=(-1,-1,'In the early summer of 22,')
    item=(3,19,'Погребённая судьба')
    site=(1,40,'Приманке.')
    actor=(0,412,'Миструм Ученосиренова')
    group=(6,87,'Угольные Вёсла')
    symbol=(-1,-1,'as a symbol of authority within')
    first=[time,actor,symbol,group,(-1,-1,'получает'),item,(-1,-1,'в'),site]
    other=[en,item,(-1,-1,'was acquired in'),site,(-1,-1,'by'),actor,symbol,group]
    office='знак власти цивилизации «Угольные Вёсла»'
    thing='плиту «Погребённая судьба»'
    where='в селении Киксиосплек'
    name='Миструм Кандошал'
    assert render(first)==date+name+' получила '+office+' — '+thing+' '+where+'.',render(first)
    assert render(other)==date+thing+' '+where+' получила '+name+' как '+office+'.',render(other)
    for edit,back in [('transfer.site=41','transfer.site=40'),('transfer.histfig=307','transfer.histfig=412'),
                      ('transfer.reason.data.artifact_is_symbol_of_entity_position=86','transfer.reason.data.artifact_is_symbol_of_entity_position=87'),
                      ('transfer.reason.type=-1','transfer.reason.type=77')]:
        lua.execute(edit.encode())
        assert not render(first).startswith(date)
        assert not render(other).startswith(date)
        lua.execute(back.encode())
    simple=other[:6]
    assert not render(simple).startswith(date)
    lua.execute(b'transfer.reason.type=-1')
    assert render(simple)==date+thing+' '+where+' получила '+name+'.',render(simple)
    lua.execute(b'transfer.circumstance.type=4')
    assert not render(simple).startswith(date)
    lua.execute(b"""
        page.mode=3;slab.item.getType=function()return 37 end
        transfer.reason={type=70,data={artifact_is_heirloom_of_family_hfid=412}}
        transfer.circumstance={type=4,data={Death=307}}
    """)
    heir=(-1,-1,'as an heirloom of the Миструм Ученосиренова family after the death of')
    previous=(0,307,'Тикес Зекдуэдин')
    item=(2,19,'Погребённую Судьбу')
    first=[time,actor,heir,previous,(-1,-1,'получает'),item,(-1,-1,'в'),site]
    other=[en,item,(-1,-1,'was acquired in'),site,(-1,-1,'by'),actor,heir,previous]
    after='после смерти Тикеса Зекдуэдина'
    family='реликвию семьи Миструм Кандошал'
    label='артефакт «Погребённая Судьба»'
    assert render(first)==date+name+' '+after+' унаследовала '+family+' — '+label+' '+where+'.',render(first)
    assert render(other)==date+label+', '+family+', '+where+' унаследовала '+name+' '+after+'.',render(other)
    lua.execute(b'page.mode=1;page.index=0')
    assert not render(first).startswith(date)
    lua.execute(b'scr.histfigs[0]=7;transfer.reason.data.artifact_is_heirloom_of_family_hfid=7')
    assert render(first).startswith(date+name+' '+after+' унаследовала реликвию семьи '),render(first)
    assert render(other).startswith(date+label+', реликвию семьи '),render(other)
    lua.execute(b'page.mode=3;scr.histfigs[0]=0;transfer.reason.data.artifact_is_heirloom_of_family_hfid=412')
    for edit,back in [('transfer.circumstance.data.Death=412','transfer.circumstance.data.Death=307'),
                      ('transfer.reason.data.artifact_is_heirloom_of_family_hfid=993','transfer.reason.data.artifact_is_heirloom_of_family_hfid=412'),
                      ('transfer.reason.type=77','transfer.reason.type=70'),('mentor.name.nickname="player"','mentor.name.nickname=""')]:
        lua.execute(edit.encode())
        assert not render(first).startswith(date)
        assert not render(other).startswith(date)
        lua.execute(back.encode())


def written_custody(lua,render,date):
    """Distinguish a home inside a site from a generic loss there."""
    lua.execute(b"""
        page.mode=4;page.index=0;scr.codices=fighters(19)
        slab.item.getType=function()return 87 end
        lost.site_property_id=12;lost.layer_id=-1
        set_events(lost)
    """)
    time=(-1,-1,'Ранним летом 22 года')
    item=(3,19,'Погребённая судьба')
    site=(1,40,'(Приманка).')
    plain=[time,item,(-1,-1,'теряется в доме'),site]
    passive=[(-1,-1,'In the early summer of 22,'),item,(-1,-1,'was lost in дом in'),(1,40,'Приманка.')]
    title='плита «Погребённая судьба» '
    where='в селении Киксиосплек.'
    split=plain[:3]+[(1,40,'(Приманка'),(-1,-1,').')]
    for case in (plain,passive,split):
        assert render(case)==date+title+'была утрачена в доме '+where,render(case)
    extra=split[:4]+[(-1,-1,'без свидетелей).')]
    assert not render(extra).startswith(date)
    lua.execute(b'lost.site_property_id=-1')
    assert not render(plain).startswith(date)
    assert not render(passive).startswith(date)
    lua.execute(b'lost.site_property_id=12;lost.site=41')
    assert not render(plain).startswith(date)
    lua.execute(b"""
        lost.site=40;lost.site_property_id=-1
        found.site=40;recovered.structure=0;made.site=-1
        stored.histfig=-1;stored.building=-1
        set_events(found,recovered,made,stored)
    """)
    actor=(0,412,'Миструм Ученосиренова')
    active=[time,actor]
    native=[(-1,-1,'In the early summer of 22,'),item]
    short=native+[(-1,-1,'was created by'),actor]
    acc='плиту «Погребённая судьба» '
    subject='Миструм Кандошал'
    assert render(short)==date+acc+'создала '+subject+'.',render(short)
    lua.execute(enc("""local r=df.global.world.raws.creatures.all[0]
        restore_race={who.sex,who.race,who.caste,r.creature_id,r.name[0]}
        who.sex=-1;who.race=0;who.caste=0
        r.creature_id='DEMON_7';r.name[0]='медведеподобный громила'
    """))
    beast='медведеподобный громила по имени '+subject
    assert render(short)==date+acc+'создал '+beast+'.',render(short)
    lua.execute(b'df.global.world.raws.creatures.all[0].creature_id="UNKNOWN"')
    assert not render(short).startswith(date)
    lua.execute(b"""local r=df.global.world.raws.creatures.all[0]
        who.sex,who.race,who.caste,r.creature_id,r.name[0]=table.unpack(restore_race,1,5)
        made.site=40
    """)
    assert not render(short).startswith(date)
    lua.execute(b'made.site=-1')
    placement=native+[(-1,-1,'was stored in'),(1,40,'Приманка.')]
    assert render(placement)==date+title+'поступила на хранение в селение Киксиосплек.',render(placement)
    discover=active+[(-1,-1,'находит'),item,(-1,-1,'в'),site]
    assert render(discover)==date+subject+' нашла '+acc+where,render(discover)
    reverse=native+[(-1,-1,'was found in'),site,(-1,-1,'by'),actor]
    assert render(reverse)==date+acc+where[:-1]+' нашла '+subject+'.',render(reverse)
    building=(7,40,'Рога Лесов')
    restore=active+[(-1,-1,'возвращает'),item,(-1,-1,'из'),building,(-1,-1,'в'),site]
    origin='с рынка «Рог Лесов» '+where
    assert render(restore)==date+subject+' вернула '+acc+origin,render(restore)
    reverse=native+[(-1,-1,'was recovered by'),actor,(-1,-1,'from'),building,(-1,-1,'in'),site]
    assert render(reverse)==date+acc+'вернула '+subject+' '+origin,render(reverse)
    for edit,back in [('recovered.structure=1','recovered.structure=0'),('recovered.layer=2','recovered.layer=-1'),
                      ('recovered.histfig=307','recovered.histfig=412'),('slab.name.nickname="player"','slab.name.nickname=""')]:
        lua.execute(edit.encode())
        assert not render(reverse).startswith(date)
        lua.execute(back.encode())
    lua.execute(b'slab.item.getType=function()return 37 end;stored.histfig=412;stored.building=0;made.site=40')


def custody(lua,render,date):
    """The same item can appear in the maker, site, building and era histories."""
    lua.execute(b"""
        page.mode=3;page.index=0;structure_id=0
        set_events(stored,made,lost)
    """)
    time=(-1,-1,'Ранним летом 22 года')
    who=(0,412,'Миструм Ученосиренова')
    item=(2,19,'Погребённую Судьбу')
    place=(1,40,'Приманке.')
    first=[time,who]
    intro=date+'Миструм Кандошал '
    title='артефакт «Погребённая Судьба» '
    where='в селении Киксиосплек.'
    created=first+[(-1,-1,'создаёт'),item,(-1,-1,'в'),place]
    assert render(created)==intro+'создала '+title+where,render(created)
    placed=first+[(-1,-1,'оставляет'),item,(-1,-1,'на хранение в здании'),
                  (7,40,'«Рог Лесов»'),(-1,-1,'в'),place]
    building='на рынке «Рог Лесов» '
    assert render(placed)==intro+'оставила на хранение '+title+building+where,render(placed)
    native=[time,(2,19,'Погребённая Судьба')]
    lost=native+[(-1,-1,'теряется в'),place]
    assert render(lost)==date+title+'был утрачен '+where,render(lost)
    lua.execute(b'page.mode=2;page.index=1')
    reverse=native+[(-1,-1,'остаётся на хранении в здании'),(7,40,'Рог Лесов'),
                    (-1,-1,'в поселении'),place,(-1,-1,'На хранение передаёт'),who]
    wanted=date+title+'поступил на хранение на рынок «Рог Лесов» '+where+' Его передала Миструм Кандошал.'
    assert render(reverse)==wanted,render(reverse)
    lua.execute(b"""
        page.mode=3;page.index=0
        df.history_event_type[932]='ARTIFACT_FOUND'
        df.history_event_type[933]='HF_ACT_ON_ARTIFACT'
        df.history_event_type[934]='ARTIFACT_RECOVERED'
        found={year=22,seconds=117600,artifact=19,histfig=412,site=40,site_property_id=-1,
               subregion_id=-1,layer_id=-1,getType=function()return 932 end}
        viewed={year=22,seconds=117600,action=0,artifact=19,histfig=412,site=40,
                structure=0,getType=function()return 933 end}
        recovered={year=22,seconds=117600,artifact=19,histfig=412,site=40,
                   structure=0,region=-1,layer=-1,getType=function()return 934 end}
        set_events(stored,found,viewed,recovered)
    """)
    discovery=first+[(-1,-1,'находит'),item,(-1,-1,'в'),place]
    assert render(discovery)==intro+'нашла '+title+where,render(discovery)
    discovery=[(-1,-1,'In the early summer of 22,'),(2,19,'Погребённая Судьба'),
               (-1,-1,'was found in'),place,(-1,-1,'by'),who]
    assert render(discovery)==date+title+where[:-1]+' нашла Миструм Кандошал.',render(discovery)
    examine=first+[(-1,-1,'viewed'),item,(-1,-1,'in'),(7,40,'Рог Лесов'),(-1,-1,'in'),place]
    assert render(examine)==intro+'осмотрела '+title+building+where,render(examine)
    recovery=first+[(-1,-1,'возвращает'),item,(-1,-1,'из'),(7,40,'Рога Лесов'),(-1,-1,'в'),place]
    assert render(recovery)==intro+'вернула '+title+'с рынка «Рог Лесов» '+where,render(recovery)
    reverse=[(-1,-1,'In the early summer of 22,'),(2,19,'Погребённая Судьба'),(-1,-1,'was recovered by'),
             who,(-1,-1,'from'),(7,40,'Рог Лесов'),(-1,-1,'in'),place]
    assert render(reverse)==date+title+'вернула Миструм Кандошал с рынка «Рог Лесов» '+where,render(reverse)
    lua.execute(b'recovered.structure=-1')
    short=first+[(-1,-1,'in'),(1,40,'Приманка'),(-1,-1,'возвращает'),(2,19,'Погребённую Судьбу.')]
    assert render(short)==intro+where[:-1]+' вернула '+title.rstrip()+'.',render(short)
    plain=[(-1,-1,'In the early summer of 22,'),(2,19,'Погребённая Судьба'),
           (-1,-1,'was recovered by'),who,(-1,-1,'in'),place]
    lua.execute(b'page.mode=2;page.index=1')
    assert render(plain)==date+title+'вернула Миструм Кандошал '+where,render(plain)
    lua.execute(b'recovered.structure=0')
    assert not render(plain).startswith(date)
    lua.execute(b'page.mode=3;page.index=0;recovered.structure=-1')
    lua.execute(b'viewed.action=1')
    assert not render(examine).startswith(date)
    lua.execute(b'viewed.action=0;viewed.histfig=307')
    assert not render(examine).startswith(date)
    lua.execute(b'viewed.histfig=412;viewed.structure=1')
    assert not render(examine).startswith(date)
    lua.execute(b'viewed.structure=0;found.site=41')
    assert not render(discovery).startswith(date)
    for edit,restore in [('stored.histfig=307','stored.histfig=412'),('stored.site=10','stored.site=40'),
                         ('stored.building=1','stored.building=0'),('structure_id=1','structure_id=0'),
                         ('slab.name.nickname="player"','slab.name.nickname=""'),
                         ('page.index=1','page.index=0')]:
        lua.execute(edit.encode())
        assert not render(placed).startswith(date),edit
        lua.execute(restore.encode())


def unit(table_root=None, edited=None):
    lua,_,g,h=lua_init(table_root)
    assert g[b'chronicle'], 'missing Legends event resolver'
    # A translated profession in an otherwise English paragraph must work for
    # either sex, including occupations introduced by the resident sheets.
    career=g[b'past_career']
    for old,new,sex,expected in [
        (None,'портной',True,'стала портнихой'),
        ('портной',None,True,'перестала работать портнихой'),
        ('портной','препаратор рыбы',True,'оставила работу портнихи и стала препаратором рыбы'),
        (None,'портной',False,'стал портным'),
        ('управляющий','наёмник',True,'оставила работу управляющей и стала наёмницей'),
        (None,'искатель приключений',True,'стала искательницей приключений'),
    ]:
        actual=career(enc(old) if old else None,enc(new) if new else None,sex)
        assert actual==enc(expected),(old,new,sex,dec(actual) if actual else None)
    for n,f in g[b'feminine_job'].items():
        if g[b'inflect'](n,5)!=n:
            assert g[b'inflect'](f,5)!=f,dec(f)
    for text,lead,expected in [
        ('бормочущой женщина Уно','спасается от натиска','бормочущей женщины Уно'),
        ('большой женщина Уно','спасается от натиска','большой женщины Уно'),
        ('вывернутой женщина Лозу','гибнет от руки','вывернутой женщины Лозу'),
        ('теневому чудище Акон','попадает в плен к','теневому чудищу Акон'),
        ('полуночного человек Ану','гибнет от выстрела','полуночного человека Ану'),
        ('«бормочущой женщина Уно»','гибнет от руки','«бормочущой женщина Уно»'),
        ('бормочущая женщина Уно','спасается от натиска','бормочущая женщина Уно'),
    ]:
        assert dec(h[b'legend_creature'](enc(text),enc(lead)))==expected,text
    # Page 7 points at figure 412. A gap in figure IDs must not bind it to a neighbour.
    lua.execute(enc("""
    local function vector(t)
        local v={}
        for i,k in ipairs(t) do v[i-1]=k end
        return setmetatable(v,{__len=function() return #t end})
    end
    local function rec(id,s,g)
        return {id=id,name={has_name=true,nickname='',value=s},sex=g}
    end
    who=rec(412,'миструм кандошал',0)
    mentor=rec(307,'тикес зекдуэдин',1)
    town=rec(40,'киксиосплек')
    town.type=5
    town.flag={HAS_MARKET=false}
    local learn={hf=412,hf_target=307,type=8,year=22,seconds=117600,getType=function() return 34 end}
    move={hfid=412,state=1,reason=47,site=40,year=22,seconds=117600,getType=function() return 44 end}
    who.race=0
    mentor.race=0
    book={histfig=412,site=40,content=16,year=24,seconds=84000,reason={type=-1},
        circumstance={type=-1},getType=function() return 93 end}
    text={id=16,author=412,title='The Wind Foretells'}
    local history={figures=vector({rec(7,'иной',1),mentor,who}),events=vector({learn,move,book})}
    df={global={world={history=history,world_data={sites=vector({town})},
        written_contents={all=vector({text})},raws={creatures={all=vector({{name={[0]='человек'}}})}}}},
        history_event_type={[34]='ADD_HF_HF_LINK',[44]='CHANGE_HF_STATE',[93]='WRITTEN_CONTENT_COMPOSED',[45]='CHANGE_HF_JOB'},
        whereabouts_type={settler=1,visitor=5},history_event_reason={none=-1,flight=45,be_with_master=47,scholarship=46,
            prefers_working_alone=49,on_a_pilgrimage=73,gather_information=74},
        histfig_hf_link_type={MASTER=8,APPRENTICE=9,FORMER_MASTER=11,FORMER_APPRENTICE=12},
        profession={POET=113,STANDARD=102,[0]='MINER',[13]='HUNTER',[107]='SCOUT',[102]='STANDARD'}}
    dfhack={translation={translateName=function(n,en) assert(not en) return n.value end}}
    scr={histfigs=vector({0,1,2,3,4,5,6,412}),sites=vector({41,40})}
    page={mode=1,index=7}
    function duplicate() history.events=vector({learn,move,move}) end
    """))
    prepare=lua.eval(b"""function(c,fn)
        c.clear()
        c.step()
        return function(box)
            local indices,refs={},{}
            for i,word in ipairs(box.word) do indices[i]=word.link_index end
            for i,link in pairs(box.link) do refs[i]={link.type,link.id} end
            for _,link in pairs(box.link) do
                if link.type==7 then link.subid=structure_id end
            end
            fn(box,c.page(scr,page))
            assert(#box.word==#indices)
            for i,word in ipairs(box.word) do assert(indices[i]==word.link_index) end
            for i,ref in pairs(refs) do assert(box.link[i].type==ref[1] and box.link[i].id==ref[2]) end
        end
    end""")
    process=page_renderer(lua)
    source=page_file(W/'screens/tryWorldBook13/lex1p412.txt').read_bytes().replace(b'\r',b'')
    rows=source.split(b'\n')
    sel=[k for k,x in enumerate(rows) if len(x.split(b'\t'))==9 and x.split(b'\t')[5]==b'20']
    assert sel
    end=next(k for k in range(sel[-1]+1,len(rows)) if b'1' in rows[k].split(b'\t')[2:4])
    start=max(k for k in range(sel[0]) if b'1' in rows[k].split(b'\t')[2:4])
    line=b'\n'.join(rows[start:end])
    fragment=rows[0]+b'\n'+line
    original='Ранним летом 22 года Миструм Ученосиренова переехала учиться в Потрясённую Приманку, чтобы быть рядом с наставником.'
    expected='В начале лета 22-го года Миструм Кандошал переехала в селение Киксиосплек, чтобы быть ближе к наставнику.'
    def resolve(words=fragment):
        out=process(words,prepare(g[b'chronicle'],h[b'translate']))
        assert [x.split(b'\t')[:8] for x in out.splitlines()]==[x.split(b'\t')[:8] for x in words.splitlines()]
        return ' '.join(dec(x.split(b'\t')[8]) for x in out.split(b'\n')[1:] if x.split(b'\t')[8])
    assert resolve()==expected,resolve()
    site=page_file(W/'screens/tryWorldBook13/lex2p39.txt').read_bytes().replace(b'\r',b'')
    expected_work='В конце весны 24-го года Миструм Кандошал написала сочинение «Ветер предрекает» в селении Киксиосплек.'
    assert expected_work in resolve(source)
    lua.execute(enc("""page.header='Миструм Кандошал, "Миструм Ученосиренова", (ж.) человек'"""))
    story=resolve(source)
    for conserved in ('Миструм Кандошал — человек. Год рождения — 4.',
                      'нападает на Миструм Кандошал.', 'сражается с Миструм Кандошал.',
                      'Она потерпела поражение, но ушла невредимой.'):
        assert conserved in story,conserved
    lua.execute(b'who.name.nickname="player"')
    assert 'Миструм Ученосиренова — человек.' in resolve(source)
    lua.execute(b'who.name.nickname="";page.header=nil')
    # The second fighter loses. Its sex is an attribute of the linked
    # figure even when the reader is viewing the other fighter or a site.
    for mode,index in [(1,6),(2,1),(5,0),(6,0),(8,0),(9,0),(12,0)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert 'Она потерпела поражение, но ушла невредимой.' in resolve(source),mode
    lua.execute(b'who.sex=1')
    assert 'Он потерпел поражение, но ушёл невредимым.' in resolve(source)
    lua.execute(b'who.sex=-1')
    assert 'Побеждённый, однако, ушёл невредимым.' in resolve(source)
    lua.execute(b'who.sex=0')
    lua.execute(b'page.mode=2;page.index=1')
    lua.execute(enc("""page.header='Киксиосплек, "Потрясённая Приманка", селение'"""))
    assert 'Киксиосплек — селение.' in resolve(site)
    for event in (expected,expected_work):
        assert event.replace('Кандошал','Кандошал (человек)') in resolve(site),event
    lua.execute(b'page.index=0')
    assert 'переехала в селение Киксиосплек' not in resolve(site)
    lua.execute(b'page.mode=1;page.index=7;page.header=nil')
    for change in (b'text.author=307',b'text.title="My Own Title"',b'book.content=12',b'book.circumstance.type=210',
                   b'book.year=25',b'book.site=60',b'book.histfig=7',b'book.reason.type=5'):
        field=change.split(b'=')[0]
        snap=lua.eval(b'function() local prev='+field+b';return function() '+field+b'=prev end end')()
        lua.execute(change)
        assert expected_work not in resolve(source),change
        snap()
    assert expected_work in resolve(source)
    for change in (b'move.seconds=500',b'move.site=39',b'move.year=23',b'move.reason=46',
                   b'who.sex=-1',b'who.name.nickname="player"',b'town.name.has_name=false',
                   b'page.index=6',b'page.mode=2',b'town.type=99',b'town.name.value="Lureshocked"'):
        snap=lua.eval(b'function() local prev='+change.split(b'=')[0]+b';return function() '+change.split(b'=')[0]+b'=prev end end')()
        lua.execute(change)
        # A link to another figure may still receive its verified name. It
        # must not turn a different person's page into this biography.
        fallback=original.replace('Ученосиренова','Кандошал') if change==b'page.index=6' else original
        # A missing or ambiguous event keeps the original place and date.
        # Only the linked figure supplies gender for the predicate.
        if change==b'who.sex=-1':
            fallback=fallback.replace('переехала','переезжает')
        assert resolve()==fallback,(change,resolve())
        snap()
    assert resolve(fragment+b'\n'+line)==original+' '+original
    lua.execute(b'mentor.sex=0')
    assert resolve()==expected.replace('наставнику','наставнице')
    lua.execute(b'duplicate()')
    assert resolve()==original
    lua.execute(b'''move.reason=-1
        job={hfid=412,site=40,old_job=0,new_job=13,year=22,seconds=117600,getType=function() return 45 end}
        function set_events(...)
            local ev={...}; local data={}
            for i,e in ipairs(ev) do data[i-1]=e end
            df.global.world.history.events=setmetatable(data,{__len=function()return #ev end})
        end
        set_events(move,job)''')
    def render_labels(labels,repeat=1):
        lines=[b'page']
        x=0
        for i,(kind,idx,s) in enumerate(labels):
            for t in s.split():
                lines.append(enc(f'{x}\t0\t{int(x==0)}\t0\t0\t{i if kind>=0 else -1}\t{kind}\t{idx}\t{t}'))
                x+=len(t)+1
        return resolve(b'\n'.join([lines[0]]+lines[1:]*repeat))
    def example(verb,tail=None):
        labels=[(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),
                (-1,-1,verb),(1,40,'Потрясённая Приманка'+(',' if tail else '.'))]
        if tail:
            labels.append((-1,-1,tail))
        return render_labels(labels)
    move_text='В начале лета 22-го года Миструм Кандошал поселилась в селении Киксиосплек.'
    assert example('поселяется в')==move_text,example('поселяется в')
    lua.execute(b'who.sex=-1')
    assert example('поселяется в')=='Ранним летом 22 года Миструм Ученосиренова поселяется в селении Киксиосплек.'
    lua.execute(b'who.sex=0')
    def job_text():return example('меняет занятие «шахтёр» на «охотник» в')
    assert job_text()=='В начале лета 22-го года Миструм Кандошал оставила работу шахтёра и стала охотницей в селении Киксиосплек.',job_text()
    lua.execute(b'job.new_job=107')
    fallback_job='Ранним летом 22 года Миструм Кандошал оставила работу шахтёра и стала охотницей в селении Киксиосплек.'
    assert job_text()==fallback_job,job_text()
    lua.execute(b'job.new_job=13;set_events(move,move,job,job)')
    assert example('поселяется в')=='Ранним летом 22 года Миструм Ученосиренова поселилась в Потрясённая Приманка.'
    assert job_text()==fallback_job
    lua.execute(b'set_events(move,job);move.state=5;move.reason=74')
    assert 'побывала в селении Киксиосплек, чтобы собрать сведения.' in example('посещает','чтобы собрать сведения.')
    assert 'побывала' not in example('посещает')
    lua.execute(b'move.state=1;move.reason=45;who.sex=1')
    assert 'бежал в селение Киксиосплек.' in example('бежит в')
    lua.execute(b'who.name.nickname="player"')
    assert example('бежит в').startswith('Ранним летом 22 года Миструм Ученосиренова бежал в ')
    lua.execute(b'''who.name.nickname="";who.sex=0;mentor.sex=1;scr.histfigs[6]=307
        df.histfig_hf_link_type.SPOUSE=2
        df.history_event_type[35]='REMOVE_HF_HF_LINK'
        pair={hf=412,hf_target=307,year=22,seconds=117600,type=2,getType=function()return 34 end}
        split={hf=412,hf_target=307,year=22,seconds=117600,type=2,getType=function()return 35 end}
        set_events(pair,split)''')
    def line(verb,reverse=False,other=307,kind=0):
        lua.execute(b'page.index=6' if reverse else b'page.index=7')
        a=(0,412,'Миструм Ученосиренова')
        b=(kind,other,'Тикес Зекдуэдин')
        if reverse:
            a,b=b,a
        labels=[(-1,-1,'Ранним летом 22 года'),a,(-1,-1,verb),(*b[:2],b[2]+'.')]
        return render_labels(labels)
    date='В начале лета 22-го года '
    marriage='вступает в брак с'
    assert line(marriage)==date+'Миструм Кандошал вступила в брак с Тикесом Зекдуэдином.',line(marriage)
    assert line(marriage,True)==date+'Тикес Зекдуэдин вступил в брак с Миструм Кандошал.'
    assert line('разводится с')==date+'Миструм Кандошал развелась с Тикесом Зекдуэдином.'
    assert line('разводится с',True)==date+'Тикес Зекдуэдин развёлся с Миструм Кандошал.'
    assert not line(marriage,other=7).startswith(date)
    assert not line(marriage,kind=6).startswith(date)
    lua.execute(b'mentor.name.nickname="friend"')
    assert not line(marriage).startswith(date)
    lua.execute(b'mentor.name.nickname="";set_events(pair,pair)')
    assert not line(marriage).startswith(date)
    lua.execute(enc("mentor.name.value='стас зекдуэдин'; set_events(pair)"))
    assert line(marriage).endswith('со Стасом Зекдуэдином.')
    lua.execute(enc("mentor.name.value='тикес зекдуэдин'; pair.type=8"))
    assert line('становится наставником',True)==date+'Тикес Зекдуэдин стал наставником Миструм Кандошал.'
    assert not line('становится наставником').startswith(date)
    lua.execute(b'pair.type=9;pair.hf=307;pair.hf_target=412;mentor.sex=0')
    assert line('становится наставником',True)==date+'Тикес Зекдуэдин стала наставницей Миструм Кандошал.'
    lua.execute(b'pair.type=12')
    assert line('перестаёт быть наставником',True)==date+'Тикес Зекдуэдин перестала быть наставницей Миструм Кандошал.'
    assert line('перестаёт быть учеником')==date+'Миструм Кандошал перестала быть ученицей Тикес Зекдуэдин.'
    lua.execute(b'''page.index=7;df.profession[110]="MERCENARY";df.profession[109]="SNATCHER"
        df.profession[101]="THIEF";set_events(job)''')
    for code,base,verb in [(110,'решает стать наёмником и действовать из','решила стать наёмницей и действовать из'),
                           (101,'решает стать вором и действовать из','решила стать воровкой и действовать из'),
                           (109,'решает похищать детей, действуя из','решила похищать детей, действуя из')]:
        lua.execute(f'job.new_job={code}'.encode())
        assert example(base)==date+'Миструм Кандошал '+verb+' селения Киксиосплек.',example(base)
        assert not example('поселяется в').startswith(date)
    assert not example('решает стать наёмником и действовать из').startswith(date)
    lua.execute(b'''set_events();mentor.sex=1
        df.vague_relationship_type={[0]='childhood_friend',[4]='lover',[5]='former_lover',
            [2]='jealous_obsession',[1]='war_buddy',[8]='athlete_buddy',[10]='business_rival'}
        bond={next_element=2,source_hf={[0]=307,307,307},target_hf={[0]=412,412,412},
            relationship={[0]=4,5,4},year={[0]=21,21,21}}
        df.global.world.history.relationship_events=setmetatable({[0]=bond},{__len=function() return 1 end})
    ''')
    def union_text(verb,own=7,first=307,year=21):
        lua.execute(f'page.index={own}'.encode())
        labels=[(-1,-1,f'В {year} году'),(0,first,'Тикес Зекдуэдин'),(-1,-1,'и'),
                (0,412,'Миструм Ученосиренова'),(-1,-1,verb)]
        return render_labels(labels)
    # The same visible surname ending translates to different cases in
    # the widow and travel events. Check both biographies and both link IDs.
    lua.execute(enc("""who.name.value='миструм кандоша'
        page.header='Миструм Кандоша, "Миструм Ученосиренова", (ж.) человек'"""))
    actor=(0,307,'Тикес Зекдуэдин')
    other=(0,412,'Миструм Ученосиреновой')
    for own in (6,7):
        lua.execute(f'page.index={own}'.encode())
        for stamp in ('В 21 году','Ранним летом 21 года','В незапамятные времена'):
            row=[(-1,-1,stamp+' после смерти'),other,actor,(-1,-1,'овдовевает.')]
            assert render_labels(row)==stamp+' после смерти Миструм Кандоши Тикес Зекдуэдин овдовел.'
            for verb,settled,surname in [('овдовевает после смерти','овдовел после смерти','Кандоши'),
                                         ('начинает путешествовать вместе с','начал путешествовать вместе с','Кандошей'),
                                         ('прекращает совместное путешествие с','прекратил совместное путешествие с','Кандошей')]:
                row=[(-1,-1,stamp),actor,(-1,-1,verb),(0,412,other[2]+'.')]
                assert render_labels(row)==stamp+' Тикес Зекдуэдин '+settled+' Миструм '+surname+'.'
        assert render_labels([(-1,-1,'В другой истории'),other]).endswith(other[2])
    lua.execute(enc("who.name.value='миструм кандошал';page.header=nil"))
    lovers={'влюбляются друг в друга.':'влюбились друг в друга.','заводят роман.':'завели роман.'}
    for own in [6,7]:
        for verb,past in lovers.items():
            assert union_text(verb,own)=='В 21-м году Тикес Зекдуэдин и Миструм Кандошал '+past
        assert union_text('расстаются.',own).endswith('Миструм Кандошал расстались.')
    assert not union_text('заводят роман.',own=0).startswith('В 21-м')
    assert not union_text('заводят роман.',first=7).startswith('В 21-м')
    assert not union_text('заводят роман.',year=22).startswith('В 22-м')
    assert not union_text('заводят роман. По слухам.').startswith('В 21-м')
    assert not union_text('расстаются.',own=0).startswith('В 21-м')
    assert not union_text('расстаются.',first=7).startswith('В 21-м')
    assert not union_text('расстаются.',year=22).startswith('В 22-м')
    lua.execute(b'bond.next_element=3')
    for verb in lovers:
        assert not union_text(verb).startswith('В 21-м')
    assert union_text('расстаются.').startswith('В 21-м')
    lua.execute(b'bond.next_element=1;bond.relationship[0]=0')
    assert union_text('ещё детьми становятся друзьями.').endswith('подружились ещё в детстве.')
    lua.execute(b'mentor.sex=-1;bond.relationship[0]=1')
    assert union_text('скрепляют дружбу в пылу сражения.').endswith('скрепили дружбу в пылу сражения.')
    lua.execute(b'mentor.sex=1;bond.relationship[0]=0')
    lua.execute(b'who.name.nickname="A friend"')
    assert not union_text('ещё детьми становятся друзьями.').startswith('В 21-м')
    lua.execute(b'who.name.nickname="";bond.relationship[0]=2')
    labels=[(-1,-1,'В 21 году'),(0,307,'Тикес Зекдуэдин'),(-1,-1,'влюбляется в'),(0,412,'Миструм Ученосиренову.')]
    assert render_labels(labels)=='В 21-м году Тикес Зекдуэдин влюбился в Миструм Кандошал.'
    lua.execute(b'mentor.sex=-1')
    assert not render_labels(labels).startswith('В 21-м')
    lua.execute(b'mentor.sex=1')
    lua.execute(b'bond.source_hf[0]=412;bond.target_hf[0]=307')
    assert not render_labels(labels).startswith('В 21-м')
    lua.execute(b'''page.index=7;df.history_event_type[22]='HIST_FIGURE_SIMPLE_BATTLE_EVENT'
        function fighters(id,count) return setmetatable({[0]=id},{__len=function() return count or 1 end}) end
        fight={year=22,seconds=117600,subtype=1,site=40,group1=fighters(412),group2=fighters(307),
            getType=function()return 22 end}
        set_events(fight)''')
    def exchange(verb,end='',swap=False,owner=7,mode=1):
        lua.execute(f'page.mode={mode};page.index={owner}'.encode())
        first=(0,412,'Миструм Ученосиренова')
        last=(0,307,'Тикес Зекдуэдин')
        if swap:
            first,last=last,first
        words=[(-1,-1,'Ранним летом 22 года'),first,(-1,-1,verb),last]
        if end:
            words.append((-1,-1,end))
        return render_labels(words)
    attack=date+'Миструм Кандошал напала на Тикеса Зекдуэдина.'
    for mode,index in [(1,6),(1,7),(2,1)]:
        assert exchange('нападает на',owner=index,mode=mode)==attack
    for mode in [1,2]:
        assert not exchange('нападает на',owner=0,mode=mode).startswith(date)
    assert not exchange('нападает на',swap=True).startswith(date)
    assert not exchange('нападает из засады на').startswith(date)
    lua.execute(b'fight.subtype=0')
    result='Побеждённый, однако, уходит невредимым.'
    assert exchange('сражается с',result)==date+'Миструм Кандошал сразилась с Тикесом Зекдуэдином. Её противник потерпел поражение, но ушёл невредимым.'
    assert not exchange('сражается с','Другая концовка.').startswith(date)
    lua.execute(b'fight.subtype=7')
    assert exchange('спасается от натиска',swap=True)==date+'Тикес Зекдуэдин сумел спастись от натиска Миструм Кандошал.'
    assert not exchange('спасается от натиска').startswith(date)
    lua.execute(b'fight.subtype=8')
    assert exchange('отступает, хотя противник,','ранен.',True)==date+'Тикес Зекдуэдин был вынужден отступить, хотя Миструм Кандошал была ранена.'
    retreat='приходится отступить перед'
    injuries='несмотря на раны противника.'
    for mode,index in [(1,6),(1,7),(2,1)]:
        assert exchange(retreat,injuries,True,index,mode)==date+'Тикесу Зекдуэдину пришлось отступить перед Миструм Кандошал, '+injuries
    assert not exchange(retreat,injuries).startswith(date)
    assert not exchange(retreat,'ранен.',True).startswith(date)
    assert not exchange('отступает, хотя противник,',injuries,True).startswith(date)
    assert not exchange(retreat,'',True).startswith(date)
    assert not exchange(retreat,injuries,True,0).startswith(date)
    lua.execute(b'page.index=7')
    retreat_links=[(-1,-1,'Ранним летом 22 года'),(0,307,'дварфу Тикесу Зекдуэдину'),(-1,-1,retreat),
                   (0,412,'человеком Миструм Ученосиреновой,'),(-1,-1,injuries)]
    assert render_labels(retreat_links)==date+'дварфу Тикесу Зекдуэдину пришлось отступить перед человеком Миструм Кандошал, '+injuries
    lua.execute(b'fight.subtype=1;set_events(fight,fight)')
    assert not exchange('нападает на').startswith(date)
    lua.execute(b'set_events(fight);fight.group1=fighters(412,2)')
    assert not exchange('нападает на').startswith(date)
    lua.execute(b'fight.group1=fighters(412);mentor.sex=-1')
    assert not exchange('нападает на').startswith(date)
    lua.execute(b'mentor.sex=1;mentor.name.nickname="nickname"')
    assert not exchange('нападает на').startswith(date)
    lua.execute(b'mentor.name.nickname=""')
    # A generated species may still have an English raw name. Its
    # translated description is already present in the link, unchanged.
    lua.execute(enc("""page.mode=12;page.index=0
        mentor.name.value='собус унгноксенму озуд';mentor.sex=0
        mentor.name.first_name='собус';mentor.name.words={[0]=11,12,13,-1,-1,-1,-1}
        df.global.world.raws.creatures.all[0].name[0]='chameleon monster'"""))
    alias='Собус Ученоаббатствова — Беспощадный'
    link=[(-1,-1,'В 8 году'),(0,307,'хамелеоноподобное чудище '+alias),(-1,-1,'идёт в'),(5,11,'глубины мира.')]
    assert 'хамелеоноподобное чудище Собус Унгноксенму Озуд пошло' in render_labels(link),render_labels(link)
    lua.execute(b'mentor.name.nickname="player"')
    assert alias in render_labels(link)
    lua.execute(b'mentor.name.nickname="";page.mode=1;page.index=7;who.sex=-1;mentor.sex=0')
    incoming=[(-1,-1,'Ранним летом 22 года'),(0,412,'Противник'),(-1,-1,'нападает на'),(0,307,alias+'.')]
    assert render_labels(incoming)=='Ранним летом 22 года Противник нападает на Собус Унгноксенму Озуд.'
    lua.execute(enc("""who.sex=0;page.mode=1;page.index=7
        df.history_event_type[32]='ADD_HF_ENTITY_LINK'
        df.histfig_entity_link_type={[0]='MEMBER',[4]='SLAVE',[6]='PRISONER',[8]='ENEMY',[10]='POSITION'}
        org={id=307,type=4,name={has_name=true,nickname='',first_name='джлилилмус',
             language=-1,type=-1,words={[0]=-1,-1,-1,-1,-1,-1,-1}}}
        df.global.world.entities={all=setmetatable({[0]=org},{__len=function() return 1 end})}
        scr.entities=setmetatable({[0]=24,307},{__len=function()return 2 end})
        join={histfig=412,civ=307,link_type=0,year=22,seconds=117600,getType=function()return 32 end}
        set_events(join)"""))
    def group(verb,kind=6):
        return render_labels([(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),
                              (-1,-1,verb),(kind,307,'Джлилилмус.')])
    joined=date+'Миструм Кандошал вступила в банду «Джлилилмус».'
    assert group('вступает в')==joined,group('вступает в')
    assert not group('вступает в',0).startswith(date)
    lua.execute(b'page.mode=6;page.index=1')
    assert group('вступает в')==joined
    lua.execute(b'page.index=0')
    assert not group('вступает в').startswith(date)
    lua.execute(b'page.index=1;join.link_type=8;org.type=1')
    assert group('становится врагом')==date+'Миструм Кандошал стала врагом сообщества «Джлилилмус».'
    lua.execute(b'join.link_type=6;org.type=0;who.sex=1')
    assert group('попадает в плен к')==date+'Миструм Кандошал попал в плен к цивилизации «Джлилилмус».'
    lua.execute(b'join.link_type=4')
    assert group('попадает в рабство к')==date+'Миструм Кандошал попал в рабство к цивилизации «Джлилилмус».'
    lua.execute(b'org.name.nickname="player"')
    assert not group('попадает в рабство к').startswith(date)
    lua.execute(b'org.name.nickname="";join.link_type=10')
    assert not group('вступает в').startswith(date)
    lua.execute(b'join.link_type=0;set_events(join,join)')
    assert not group('вступает в').startswith(date)
    lua.execute(enc("""page.mode=2;page.index=1
        df.history_event_type[62]='CREATED_SITE'
        df.history_event_type[63]='CREATED_BUILDING'
        function generated(words,parts)
            return {has_name=true,nickname='',first_name='',language=0,words=words,parts_of_speech=parts}
        end
        local civ={id=87,type=0,name=generated({[0]=-1,-1,2107,-1,-1,1138,-1},{[2]=2,[5]=1})}
        council={id=88,type=1,name=generated({[0]=-1,-1,-1,-1,-1,344,1286},{[5]=0,[6]=1})}
        df.abstract_building_type={[4]='MARKET',[8]='INN_TAVERN',[11]='GUILDHALL'}
        hall={id=0,name=generated({[0]=-1,-1,-1,-1,-1,414,298},{[5]=0,[6]=1}),kind=8,
              getType=function(self)return self.kind end}
        town.buildings=fighters(hall)
        df.global.world.entities.all=setmetatable({[0]=civ,council},{__len=function() return 2 end})
        scr.entities=setmetatable({[0]=87,88,24},{__len=function()return 3 end})
        founder={site_civ=88,civ=87,builder_hf=-1,site=40,year=22,seconds=117600,getType=function()return 62 end}
        build={site_civ=88,civ=87,builder_hf=-1,site=40,structure=0,year=22,seconds=117600,getType=function()return 63 end}
        structure_id=0
        set_events(founder,build)"""))
    def construction(build=False,loc=40,civ=87,holder=88,verb='возводит'):
        labels=[(-1,-1,'Ранним летом 22 года'),(6,holder,'Ущелье Материков'),(-1,-1,'из'),(6,civ,'Угольных Вёсел')]
        labels+=([(-1,-1,verb),(7,40,'«Рог Лесов»'),(-1,-1,'в'),(1,loc,'Потрясённой Приманке.')]
                if build else [(-1,-1,'основывает поселение'),(1,loc,'«Потрясённая Приманка».')])
        return render_labels(labels)
    by=date+'община «Ущелье Материков» из цивилизации «Угольные Вёсла» '
    lua.execute(b'scr.structure_sites=fighters(40);scr.structures_indices=fighters(0)')
    for mode,index in [(2,1),(6,0),(6,1),(9,0),(8,0)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        if mode!=8:
            assert construction()==by+'основала селение Киксиосплек.',construction()
        else:
            assert not construction().startswith(date)
        if mode!=9:
            assert construction(True)==by+'возвела таверну «Рог Лесов» в селении Киксиосплек.',construction(True)
        else:
            assert not construction(True).startswith(date)
        assert not construction(civ=88,holder=87).startswith(date)
        assert not construction(True,loc=41).startswith(date)
    for mode,index in [(2,0),(6,2),(1,7)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert not construction().startswith(date)
        assert not construction(True).startswith(date)
    lua.execute(b'page.mode=2;page.index=1;founder.builder_hf=412;build.structure=1')
    assert not construction().startswith(date)
    assert not construction(True).startswith(date)
    lua.execute(b'founder.builder_hf=-1;build.structure=0;set_events(founder,founder,build,build)')
    assert not construction().startswith(date)
    assert not construction(True).startswith(date)
    lua.execute(b'set_events(founder,build);council.name.nickname="player"')
    assert not construction().startswith(date)
    assert not construction(True).startswith(date)
    lua.execute(b'council.name.nickname="";hall.name.nickname="player"')
    assert not construction(True).startswith(date)
    lua.execute(b'hall.name.nickname="";structure_id=1')
    assert not construction(True).startswith(date)
    lua.execute(b'structure_id=nil')
    assert not construction(True).startswith(date)
    lua.execute(b'''structure_id=0;later={}
        for k,v in pairs(build) do later[k]=v end
        later.structure=1
        set_events(founder,build,later)''')
    assert construction(True,verb='возводят')==by+'возвела таверну «Рог Лесов» в селении Киксиосплек.'
    lua.execute(b'hall.kind=4;defaultname=hall.name;hall.name={has_name=true,nickname="",language=-1,type=-1,'
                b'first_name="Chubulraylin",words={[0]=-1,-1,-1,-1,-1,-1,-1}}')
    assert construction(True)==by+'возвела рынок «Чубулрайлин» в селении Киксиосплек.'
    lua.execute(enc("""hall.name.first_name='чубулрайлин'"""))
    assert construction(True)==by+'возвела рынок «Чубулрайлин» в селении Киксиосплек.'
    lua.execute(b'hall.name=defaultname;hall.kind=11;build.civ=-1;council.type=10')
    single=[(-1,-1,'Ранним летом 22 года'),(6,88,'Ущелье Материков'),(-1,-1,'возводит'),
            (7,40,'«Рог Лесов»'),(-1,-1,'в'),(1,40,'Потрясённой Приманке.')]
    assert render_labels(single)==date+'гильдия «Ущелье Материков» возвела зал гильдии «Рог Лесов» в селении Киксиосплек.'
    lua.execute(b'build.civ=87;council.type=5')
    assert construction(True)==by.replace('община','религиозная община')+'возвела зал гильдии «Рог Лесов» в селении Киксиосплек.'
    lua.execute(b'council.type=1;town.type=8;town.subtype_info={fortress_type=0}')
    castle=[(-1,-1,'Ранним летом 22 года'),(6,88,'Ущелье Материков'),(-1,-1,'из'),(6,87,'Угольных Вёсел'),
            (-1,-1,'возводит'),(1,40,'«Потрясённая Приманка».')]
    assert render_labels(castle)==by+'возвела замок Киксиосплек.'
    lua.execute(b'town.type=5')
    assert not render_labels(castle).startswith(date)
    lua.execute(b'hall.name.nickname="";town.name.nickname="player"')
    assert not construction().startswith(date)
    lua.execute(b'town.name.nickname="";town.id=26;scr.sites[1]=26;founder.site=26;founder.year=1;founder.seconds=-1')
    # The final full stop occupies its own slot. The earlier punctuation
    # pass moves it onto the site and clears the old unlinked slot.
    actual=page_file(W/'screens/tryWorldBook52/lex2p25.txt').read_bytes().replace(b'\r',b'').split(b'\n')
    pos=[i for i,line in enumerate(actual) if b'1' in line.split(b'\t')[2:4]]
    assert 'В 1-м году община «Ущелье Материков» из цивилизации «Угольные Вёсла» основала селение Киксиосплек.' in resolve(
        b'\n'.join([actual[0]]+actual[pos[0]:pos[1]]))
    lua.execute(enc("""page.mode=1;page.index=7;town.id=40;scr.sites[1]=40
        mentor.name.value='тикес зекдуэдин';mentor.sex=1;who.sex=0
        df.whereabouts_type.wanderer=0
        df.profession.MONSTER_SLAYER=106
        df.history_event_type[72]='HIST_FIGURE_ABDUCTED'
        abduction={target=307,snatcher=412,site=40,year=22,seconds=117600,getType=function()return 72 end}
        roam={id=80,hfid=412,region=0,layer=-1,site=-1,state=0,reason=-1,year=22,seconds=117600,getType=function()return 44 end}
        monster={id=81,hfid=412,region=-1,layer=-1,site=-1,old_job=102,new_job=106,year=22,seconds=117600,getType=function()return 45 end}
        df.global.world.world_data.regions=fighters({index=0,name=hall.name})
        scr.regions=fighters(0)
        set_events(roam,abduction)"""))
    def venture(action,region=0):
        return render_labels([(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),
                             (-1,-1,action),(4,region,'Рогу Лесов.')])
    for mode,index in [(1,7),(5,0)]:
        lua.execute(f'page.mode={mode};page.index={index};roam.state=0'.encode())
        assert venture('начинает скитаться по')==date+'Миструм Кандошал отправилась странствовать по краю «Рог Лесов».'
        assert not venture('поселяется в').startswith(date)
        assert not venture('начинает скитаться по',3).startswith(date)
        lua.execute(b'roam.state=1')
        assert venture('поселяется в')==date+'Миструм Кандошал поселилась в краю «Рог Лесов».'
        lua.execute(b'roam.reason=45')
        assert not venture('поселяется в').startswith(date)
        lua.execute(b'roam.reason=-1')
    lua.execute(b'scr.regions[0]=1')
    assert not venture('поселяется в').startswith(date)
    lua.execute(b'page.mode=1;page.index=7;roam.state=0;roam.region=-1;set_events(roam,monster)')
    def wild(n=2):
        return render_labels([(-1,-1,'Ранним летом 22 года'),(0,412,'Миструм Ученосиренова'),
                              (-1,-1,'начинает скитаться по глуши.')],n)
    journey=date+'Миструм Кандошал отправилась странствовать по диким землям.'
    vocation=date+'Миструм Кандошал стала истребительницей чудовищ.'
    assert wild()==journey+' '+vocation,wild()
    assert not wild(1).startswith(date)
    assert not wild(3).startswith(date)
    lua.execute(b'monster.id=82')
    assert 'истребитель' not in wild()
    lua.execute(b'monster.id=81;monster.new_job=13')
    assert 'истребитель' not in wild()
    lua.execute(b'monster.new_job=106;monster.hfid=307')
    assert 'истребитель' not in wild()
    lua.execute(b'monster.hfid=412;set_events(monster,roam)')
    assert 'истребитель' not in wild()
    lua.execute(b'set_events(abduction)')
    def abduct(a=412,b=307,c=40):
        return render_labels([(-1,-1,'Ранним летом 22 года'),(0,a,'Миструм Ученосиренова'),
            (-1,-1,'похищает'),(0,b,'гоблина Тикеса Зекдуэдина'),(-1,-1,'из'),(1,c,'Потрясённой Приманки.')])
    for mode,index in [(1,6),(1,7),(2,1),(9,0)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert abduct()==date+'Миструм Кандошал похитила гоблина Тикеса Зекдуэдина из селения Киксиосплек.',abduct()
        assert not abduct(307,412).startswith(date)
        assert not abduct(c=41).startswith(date)
    lua.execute(b'page.mode=1;page.index=0')
    assert not abduct().startswith(date)
    lua.execute(b'page.index=7;set_events(abduction,abduction)')
    assert not abduct().startswith(date)
    lua.execute(b'set_events(abduction);mentor.name.nickname="player"')
    assert not abduct().startswith(date)
    lua.execute(enc("""set_events(roam);page.mode=1;page.index=7
        who.sex=-1;who.name.value='куамунгулшеб';roam.layer=0
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='FORGOTTEN_BEAST_19';creature.name[0]='забытый зверь'
        scr.layers=fighters(0)"""))
    deep=[(-1,-1,'Ранним летом 22 года'),(0,412,'Ошеломительные Слизи'),
          (-1,-1,'начинает скитаться по'),(5,0,'глубинам мира.')]
    for mode,index in [(1,7),(12,0)]:
        lua.execute(f'page.mode={mode};page.index={index}'.encode())
        assert render_labels(deep)==date+'забытый зверь Куамунгулшеб отправился странствовать по глубинам мира.'
    lua.execute(b'scr.layers[0]=1')
    assert not render_labels(deep).startswith(date)
    lua.execute(b'scr.layers[0]=0;who.name.nickname="player"')
    assert not render_labels(deep).startswith(date)
    lua.execute(b'who.name.nickname="";df.global.world.raws.creatures.all[0].creature_id="UNKNOWN"')
    assert not render_labels(deep).startswith(date)
    lua.execute(enc("""page.mode=1;page.index=7;roam.layer=-1;roam.region=0
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='TITAN_1';creature.name[0]='горный титан'
        who.name.value='рифа одаимепе имаапаси'"""))
    assert venture('начинает скитаться по')==date+'горный титан Рифа Одаимепе Имаапаси отправился странствовать по краю «Рог Лесов».'
    lua.execute(enc("""set_events(fight);mentor.race=-1
        mentor.name.value='тикес зекдуэдин';mentor.name.nickname=''
        fight.subtype=1"""))
    assert exchange('нападает на')==date+'горный титан Рифа Одаимепе Имаапаси напал на Тикеса Зекдуэдина.'
    lua.execute(b'fight.group1=fighters(307);fight.group2=fighters(412)')
    assert exchange('нападает на',swap=True)==date+'Тикес Зекдуэдин напал на горного титана по имени Рифа Одаимепе Имаапаси.'
    for adjective,acc,inst in [('болотный','болотного','болотным'),('лесной','лесного','лесным')]:
        lua.execute(enc(f"df.global.world.raws.creatures.all[0].name[0]='{adjective} титан';fight.subtype=1"))
        assert exchange('нападает на',swap=True)==date+f'Тикес Зекдуэдин напал на {acc} титана по имени Рифа Одаимепе Имаапаси.'
        lua.execute(b'fight.subtype=6')
        assert exchange('вступает в стычку с',swap=True)==date+f'Тикес Зекдуэдин вступил в стычку с {inst} титаном по имени Рифа Одаимепе Имаапаси.'
    lua.execute(enc("df.global.world.raws.creatures.all[0].name[0]='титан топей';fight.subtype=1"))
    assert exchange('нападает на',swap=True)==date+'Тикес Зекдуэдин напал на титана топей по имени Рифа Одаимепе Имаапаси.'
    lua.execute(b'fight.subtype=6')
    assert exchange('вступает в стычку с',swap=True)==date+'Тикес Зекдуэдин вступил в стычку с титаном топей по имени Рифа Одаимепе Имаапаси.'
    lua.execute(enc("""fight.subtype=0
        local creature=df.global.world.raws.creatures.all[0]
        creature.creature_id='FORGOTTEN_BEAST_20';creature.name[0]='забытый зверь'
        who.name.value='куамунгулшеб'"""))
    assert exchange('сражается с',result,True)==date+'Тикес Зекдуэдин сразился с забытым зверем по имени Куамунгулшеб. Его противник потерпел поражение, но ушёл невредимым.'
    lua.execute(b'who.name.nickname="player"')
    assert not exchange('сражается с',result,True).startswith(date)
    lua.execute(b'who.name.nickname="";df.global.world.raws.creatures.all[0].creature_id="UNKNOWN"')
    assert not exchange('сражается с',result,True).startswith(date)
    casualties(lua,render_labels,date)
    locations(lua,render_labels,date)
    offices(lua,render_labels,date)
    battles(lua,render_labels,date)
    incidents(lua,render_labels,date)
    possessions(lua,render_labels,date)
    if edited:
        edited(lua,render_labels,date)
    custody(lua,render_labels,date)
    written_custody(lua,render_labels,date)
    succession(lua,render_labels,date)
    steal_plots(lua,render_labels,date)
    trophies(lua,render_labels,date)
    disguises(lua,render_labels,date)
    print('Chronicle: bio + site, books, link 20, sparse IDs, sex, dates, deaths, duplicates, unknown and custom names OK')


if __name__=='__main__':
    unit()

import re
import sys

from common import W, dec, enc, read
from test_grammar import lua_init


def fixture(folder):
    p=W/'screens'/folder
    if not (p/'status.txt').exists():
        p=W/folder/'qa'
    def txt(name):
        return read(p/(name+'.txt'))
    def view(name,f=None):
        data=txt(name).splitlines()
        if f:
            assert f in data[0],(name,f,data[0])
        return [s.ljust(198) for s in data[1:]]
    return txt,view
def zones(folder):
    txt,view=fixture(folder)
    names='Место встреч|Кабинет|Спальня|Общая спальня|Столовая|Казарма|Загон/пастбище|Стрельбище|Яма/пруд|Свалка|Источник воды|Дрессировка|Темница|Гробница|Рыбалка|Сбор плодов|Песок|Глина'.split('|')
    titles='Место встреч|Кабинет|Спальня|Общая спальня|Столовая|Казарма|Загон или пастбище|Стрельбище|Яма или пруд|Свалка|Источник воды|Зона дрессировки|Темница|Гробница|Место рыбалки|Место сбора плодов|Место сбора песка|Место сбора глины'.split('|')
    kinds='MeetingHall Office Bedroom Dormitory DiningHall Barracks Pen ArcheryRange Pond Dump WaterSource AnimalTraining Dungeon Tomb FishingArea PlantGathering SandCollection ClayCollection'.split()
    menu=view('zNew','dwarfmode/Zone')
    for i,(name,ttl,kind) in enumerate(zip(names,titles,kinds)):
        x=29 if i%2 else 10
        assert menu[23+(i//2)*3][x:x+15].strip()==name,(i,name)
        for part in ('Start','Draw','Made'):
            v=view('v'+str(i)+part,'Zone/'+('Some/' if part=='Made' else 'Paint/')+kind)
            if part=='Made':
                assert v[6][6:40].strip()==ttl+' без названия',(i,ttl,v[6][6:40])
                assert v[9][10:32].strip()==name,(i,v[9][10:32])
        assert 'cur_bld\t<building_civzonest>' in txt('v'+str(i)+'M')
    def rows(tag):
        return [z[13:54].strip() for z in view(tag,'BUILDINGS/ZONES')[11:63:3] if z[13:54].strip()]
    first,end=rows('zoneList'),rows('lastZones')
    assert set(first+end)==set(names),(first,end)
    for i,what,out in [(1,'кресла','кабинетов и тронных залов.'),(4,'столы','столовых.'),(13,'гробы','гробниц.'),(2,'кровати','спален.')]:
        v=view('mr'+str(i)+'Multi','Zone/Paint/'+kinds[i])
        assert [x[6:34].strip() for x in v[5:9]]==['Выделите рамкой','нужные '+what,'для создания',out]
        assert v[13][36:43]=='Комнаты'
    if 'penOn ' in txt('status') and 'officeSelect ' in txt('status'):
        for key in ('officeSelect','bedroomSelect','diningSelect'):
            a=view(key,'UnitSelector/ZONE_')
            for n in range(7):
                row=a[11+n*3][52:111].strip()
                assert row and not re.search(', [А-ЯЁ]|,$| По ',row),(key,n,row)
        assert view('officeWho')[13][11:36].strip()=='Лидер экспедиции'
        assert view('bedroomWho')[13][11:36].strip()=='Мастер по дереву'
        assert 'assigned_unit_id\t834' in txt('officeWhoI')
        assert 'assigned_unit_id\t830' in txt('bedroomWhoI')
        assert 'assigned_units\t<vector<int32_t>[1]>' in txt('penOn1')
        for key in ('penSelect','pitSelect'):
            a=view(key,'UnitSelector/ZONE_')
            assert sum('Без хозяина' in row for row in a)==10
            assert 'Козлёнок   (ручной)' in a[32]
        assert 'отрядам использовать' in view('trainingSelect')[6]
    print(folder,'18/18 zone types, 18 titles, 18 list entries, 4 multi-room guides')
def locations(folder):
    L,M,G,tr=lua_init()
    v=M('venues')(G)
    guild=v[b'guild_label']
    txt,view=fixture(folder)
    keys=[s.split('\t')[-1] for s in txt('guildsQA').splitlines()]
    assert len(set(keys))==len(keys)==69
    expected=[dec(guild(enc(k),-1,29)) for k in keys]
    assert len(set(expected))==69
    assert (expected[0],expected[4],expected[-1])==('Зал шахтёров','Зал металлургов','Зал хирургов')
    for length in (22,29,55):
        for tier in range(3):
            values=[dec(guild(enc(k),tier,length)) for k in keys]
            assert all(len(s)<=length and not re.search('[a-zA-Z]',s) for s in values)
            assert len(set(values))==len(keys),(tier,length)
    seen=set()
    for i in [0,10,20,30,40,50,59]:
        lines=view('guildPage'+str(i),'LocationSelector/Guildhall')
        scroll=int(dict(line.split('\t',1) for line in txt('g'+str(i)+'Data').splitlines())['scroll_position_guild'])
        for j in range(10):
            val=lines[9+3*j][54:83].strip()
            assert val==expected[j+scroll],(scroll,j,expected[j+scroll],val)
            seen.add(val)
    assert len(seen)==69
    available=view('fishFirst','LocationSelector/Guildhall')
    assert 'Уже есть место встреч' in available[10] and 'Уже есть место встреч' in available[13]
    temples=view('godFirst','LocationSelector/Temple')
    assert 'Уже есть святилище' in temples[10] and 'Уже есть святилище' in temples[16]
    for name in 'guild miner craft fish'.split():
        key={'guild':'ENGINEER','miner':'MINER','craft':'WOODWORKER','fish':'FISHERY_WORKER'}[name]
        full=dec(guild(enc(key),0,59))
        compact=dec(guild(enc(key),0,22))
        details=view(name+'Info','LocationDetails')
        assert details[6][54:113].strip()==full
        assert 'В крепости ' in details[7],details[7].strip()
        assert details[10][10:32].strip()==compact,(compact,details[10][10:32])
    intro=view('choiceVat','LocationSelector/Default')
    assert all(len(line[48:87].rstrip())<=35 for line in intro[8:14])
    assert 'Библиотека' in view('libraryInfo','LocationDetails')[7]
    assert 'главного лекаря' in view('hospitalInfo','LocationDetails')[11]
    assert 'Таверна' in view('tavernInfo','LocationDetails')[7]
    assert 'Нет прихожан' in view('templeInfo','LocationDetails')[14]
    for name in ('faithInfo','godInfo'):
        assert '4 прихожанина' in view(name,'LocationDetails')[14]
    allv=view('extraGroups','BUILDINGS/LOCATIONS')
    desc=[line[13:69].strip() for line in allv[12:41:3]]
    assert len(desc)==10 and all(desc) and len(set(desc))==10
    assert all(not re.search('[a-zA-Z]',line) for line in desc),desc
    assert sum('Святыня «' in s for s in desc)==2 and sum('Место встреч ' in s for s in desc)==4,desc
    for n,form in ((1,'прихожанин'),(2,'прихожанина'),(4,'прихожанина'),(5,'прихожан'),(11,'прихожан'),(12,'прихожан'),(21,'прихожанин'),(32,'прихожанина'),(101,'прихожанин'),(111,'прихожан')):
        assert dec(v[b'venue_people'](enc(str(n)+' верующие')))==f'{n} {form}'
    med=view('treatment','LocationDetails')
    for j,k in enumerate(['Нитки','Ткань','Шины','Костыли','Гипс','Вёдра','Мыло']):
        assert med[20+j*3][49:].startswith(k),(j,k)
    assert 'Ниш Асдугузол' in view('assignedDoc','LocationDetails')[41]
    print(folder,'69/69 guild choices, 621 generated labels, 10 venues, counts, 7 hospital stocks, doctor assignment')
def run(s):
    if s.startswith('v:'):
        locations(s[2:])
    else:
        zones(s)
if __name__=='__main__':
    for s in sys.argv[1:]:
        run(s)

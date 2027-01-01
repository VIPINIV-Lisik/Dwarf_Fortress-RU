import re
import sys

from common import enc
from test_grammar import lua_init
from test_venues import fixture


def wrapped_rows():
    lua,_,_,tr=lua_init()
    probe=lua.eval(enc("""function(draw,w,h)
        local lines,calls={},{}
        local function seed(x,y,s) lines[y]=string.rep(' ',x)..s end
        local function text(x,y,n) return ((lines[y] or '')..string.rep(' ',w)):sub(x+1,x+n) end
        local function paint(x,y,old,val,sx,sy)
            if y==14 and sy==13 then assert(not calls[13],'sex marker already replaced') end
            calls[y]={x,val,sx or x,sy or y}
        end
        local function expect(x,y,val,sx,sy)
            local c=assert(calls[y],'missing row '..y)
            assert(c[1]==x and c[2]==val and c[3]==(sx or x) and c[4]==(sy or y),'bad row '..y)
        end
        local mi={help={},location_details={},info={open=true},view_sheets={}}
        local marker=11+#'Ничья собака'+2
        local sex=11
        df={unit={find=function() end},profession={[1]='WOODWORKER'}}
        dfhack={gui={matchFocusString=function(key,s) return s==key or s:sub(1,#key+1)==key..'/' end},
            job={getWorker=function() return {custom_profession='',profession=1} end},
            screen={readTile=function(x,y) return {ch=x==marker and y==13 and sex or 32} end,
                    paintString=function() error('unsafe roster paintString') end}}
        for _,status in ipairs({'','Требуется пастбище','Занято'}) do
            calls={}
            seed(11,13,'Ничья собака,   (ручная)')
            seed(12,14,status)
            draw(mi,'dwarfmode/Info/CREATURES',w,h,text,paint)
            if status=='Занято' then assert(not calls[14])
            else
                expect(11,13,'Собака '..string.char(sex)..' (ручная)')
                if status=='' then expect(12,14,'Без хозяина',marker,13)
                else expect(12,14,'Без хозяина. Нужно пастбище') end
                sex=12
            end
        end
        mi.info.jobs={scroll_position_cri_job=0,cri_job={[0]={jb=1},true}}
        seed(57,9,'Ниш Асдугузол, Мастер по д...')
        draw(mi,'dwarfmode/Info/JOBS',w,h,text,paint)
        expect(57,9,'Ниш Асдугузол')
        expect(57,10,'Мастер по дереву',57,9)
        calls={}
        seed(57,10,'Занято')
        draw(mi,'dwarfmode/Info/JOBS',w,h,text,paint)
        assert(not calls[10])
        local x,name=w-89,'Урист Серебряноостровский'
        local raw=name..', Мастер по дереву'
        mi.view_sheets={open=true,active_id=-1,scroll_position_relations=0,
            rel_name={[0]={value=raw},true},rel_unid={},rel_hf={}}
        seed(x,18,raw:sub(1,36)..'...')
        draw(mi,'dwarfmode/ViewSheets/UNIT/Relations',w,h,text,paint)
        expect(x,18,name)
        expect(x,20,'Мастер по дереву',x,18)
        calls={}
        seed(x,20,'Занято')
        draw(mi,'dwarfmode/ViewSheets/UNIT/Relations',w,h,text,paint)
        assert(not calls[18] and not calls[20])
    end"""))
    for w,h in ((192,67),(182,68)):
        probe(tr[b'roster_draw'],w,h)
    print('Roster continuation lines and colour sources passed at 192x67 and 182x68')
def symbols(doc):
    return {int(line.split('\t')[0]):[int(s) for s in line.split('\t')[1:] if s in ('11','12')] for line in doc.splitlines()}
def run(folder):
    prev,_=fixture('tryCritters2')
    txt,view=fixture(folder)
    errors=[s for s in txt('status').splitlines() if s.startswith('ERROR')]
    if errors:
        print('QA script errors',errors[:2])
    for key,n in [('penHex',10),('petHex',10),('officeHex',6)]:
        old=symbols(prev(key))
        new=symbols(txt(key))
        assert old==new,(key,old,new)
        assert sum(len(v) for v in new.values())>=n,(key,n)
    for name,x,start in [('penSelect',52,8),('livestock',11,13)]:
        a=view(name)
        for j,nm in enumerate(('Собака','Собака','Собака','Кошка','Кошка','Козёл','Самка яка','Самка яка','Козлёнок','Детёныш ламы')):
            y=start+3*j
            second='Без хозяина'+('. Нужно пастбище' if j>=5 else '')
            adj='ручной' if j in (5,8,9) else 'ручная'
            assert a[y][x:x+29].strip()==nm+'   ('+adj+')',(name,y,a[y][x:x+29])
            assert a[y+1][x:x+29].strip()==second,(name,y+1,a[y+1][x:x+29])
            if name=='livestock':
                assert a[y][50:70].strip()==('Одомашненный' if j in (5,8,9) else 'Одомашненная')
    header=view('kidSheet','UNIT/Overview')
    assert 'Ручной козлёнок без хозяина' in header[6]
    assert 'Меньше года' in header[17],header[17]
    assert symbols(txt('kidHex'))[17]==[12]
    assert 'Ручная собака без хозяина' in view('dogViewA')[6]
    a=view('rsMenu','Info/CREATURES')
    assert 'мастер по дереву' in a[17].lower() and 'Мастер По' not in a[17]
    assert 'Ниш Асдугузол, мастер по дереву' in view('rsUnit')[6]
    assert 'Ниш Асдугузол, мастер по дереву' in view('rsCandidates')[15]
    officials=view('rsMedical')
    assert 'Стодир Идтад' in officials[12] and '...' not in officials[12][:68]
    assert 'Ниш Асдугузол' in officials[27] and '...' not in officials[27][:68]
    assert 'Мастер По' not in officials[27]
    assert 'Ниш Асдугузол, главный лекарь' in view('rsAssign')[14]
    assert 'Рисен Иденробер, шахтёр' in view('rsAssigned')[12]
    for key,x,y,n in [('rsMenu',11,13,31),('rsCandidates',13,12,48),('rsAssign',52,11,45)]:
        lines=view(key)
        for k in range(7):
            line=lines[y+3*k][x:x+n].strip()
            assert line and not re.search(', [А-ЯЁ]|,$| По ',line),(key,k,line)
    def ids(s):
        return sorted(tuple(line.split('\t')[:4]) for line in s.splitlines())
    assert ids(prev('rawCitizen'))==ids(txt('rawCitizen'))
    for tag,phrase in [('buOne','1 житель'),('buTwo','2 жителя'),('buFive','5 жителей')]:
        v=view(tag,'Burrow')
        assert v[14][12:30].strip()==phrase,(tag,v[14])
    assert 'Рисен Иденробер, шахтёр' in view('rsBuUnits')[11]
    assert 'Выберите вагонетку' in view('rsCartChoice')[6]
    assert 'Маршрут 1' in view('rsCartChoice')[6]
    print(folder,'20 animal rows, 26 sex symbols, 7 citizens/3 lists, titles, assignments, 3 counts, route selection')
if __name__=='__main__':
    wrapped_rows()
    for s in sys.argv[1:]:
        run(s)

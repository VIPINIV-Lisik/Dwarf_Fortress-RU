"""Crop names, four independent seasons, seed availability and fertilizer."""

import collections
import sys

from common import BUILD, W, dec, enc, read, rows
from screens import verify_finished, verify_overlay
from test_botany import plant_names
from test_grammar import lua_init


def check():
    lua,_,_,tr=lua_init()
    for tag in ('dictionary','exe_dict'):
        d=dict(rows(tag,BUILD))
        assert d['Farm plot']=='Грядка'
        assert d['Fertilize field']=='Удобрить грядку'
        assert d['Leave fallow']=='Не засевать'
        assert d['Set to fertilize']=='Удобрение назначено'
        assert d['Not set to fertilize']=='Без удобрения'
    assert any('грибница' in v and 'поташ' in v for k,v in d.items() if k.startswith('Plant crops at the farmplot.'))
    assert any('Засеяны ли грядки?' in v for k,v in d.items() if 'Are your farmplots working?' in k)
    names=dict(row.split('\t') for row in read(BUILD/'df-ru/adaptation/names-en.tsv').splitlines())
    for key in ('Leave fallow','Set to fertilize','Not set to fertilize','Fertilize field'):
        assert names[key.lower()]==d[key].lower()
    msg=tr[b'translate_report'](enc('Урист, Farmer cancels Fertilize field: Needs potash.'))
    assert dec(msg)=='Фермер Урист отменяет задание «Удобрить грядку». Нужен поташ.'

    # Recreate just the text cells touched by the crop sheet. Exercise the
    # actual building dispatcher and verify that coordinates outside it stay put.
    lua.execute(b'''
        local p={current_fertilization=0,max_fertilization=1,getType=function() return 4 end}
        df={building_type={FarmPlot=4},building={find=function(id) if id==1 then return p end end}}
    ''')
    b=lua.globals()[b'df'][b'building'][b'find'](1)
    view=lua.table_from({b'active_id':1,b'viewing_bldid':1})
    def draw(w,items,ratio=(0,1),buttons=True,display=None):
        h=66 if w==160 else 67
        grid=[' '*w for _ in range(h)]
        expect=grid.copy()
        x=w-89
        def put(target,i,y,s):
            target[y]=target[y][:i]+s+target[y][i+len(s):]
        for j,(raw,label) in enumerate(items):
            assert len(raw)<=44 and len(label)<=44
            put(grid,x,17+3*j,raw)
            put(expect,x,17+3*j,label if buttons else raw)
        have,total=ratio
        b[b'current_fertilization']=have
        b[b'max_fertilization']=total
        count=f'{have}/{total}'
        old='Количество: '+(count if display is None else display)
        goal='Внесено поташа '+count
        if len(goal)>23:
            goal='Поташ '+count
        put(grid,x-2,40,old)
        put(expect,x-2,40,goal if buttons and display is None else old)
        for surface in (grid,expect):
            put(surface,w-68,40,'*')
            put(surface,w-65,39,'Удобрять' if buttons else 'Другое')
            put(surface,w-65,40,'каждый сезон')
            put(surface,w-78,6,'Верёвочные тростники')
            put(surface,x,21,'Нет семян')
        def text(i,y,n):
            return enc(grid[y][i:i+n])
        def paint(i,y,before,after,*_):
            assert text(i,y,len(before))==before
            limit=23 if y==40 else 44
            assert max(len(before),len(after))<=limit
            put(grid,i,y,dec(after).ljust(len(before)))
        for _ in range(2):
            tr[b'access_panel'](view,w,h,text,paint)
            assert grid==expect,[(y,a,b) for y,(a,b) in enumerate(zip(grid,expect)) if a!=b][:2]

    data=[(many,one[0].upper()+one[1:]) for key,(one,many) in plant_names().items() if key.startswith('PLANT/')]
    assert len(data)==225
    for w in (160,192):
        for start in range(0,len(data),7):
            draw(w,data[start:start+7])
        draw(w,data[:7],buttons=False)
        draw(w,[('грядки Эммы','грядки Эммы'),('Не засевать','Не засевать')])
        draw(w,[],ratio=(10,101),display='10/10')
        for n in ((0,12),(12,27),(101,125),(1234,5678)):
            draw(w,[],n)
    print('Farm plot labels',len(data),'at two widths, count bounds and outside cells checked')


def trial(name):
    p=W/'screens'/name
    verify_finished(p)
    verify_overlay(p)
    parts=read(p/'buildings.txt').splitlines()
    assert any(' FarmPlot 91 122 180 0/3 1' in x for x in parts)
    assert sum(' FarmPlot 91 122 180 3/3 0' in x for x in parts)>=2
    assert 'dwarfmode/Default' in read(p/'closed.txt').splitlines()[0]
    stock=collections.Counter(line.split('\t')[0] for line in read(p/'fixture.txt').splitlines())
    assert stock=={'WHITE_MILLET':4,'REED_ROPE':3,'BLUEBERRY':2}
    crops=['Не засевать','Белое просо','Верёвочный тростник','Голубика',
           'Вздутый клубень','Виноградная лоза','Грязекорень']
    changed={'millet':(0,'WHITE_MILLET'),'reed':(1,'REED_ROPE'),'berry':(2,'BLUEBERRY'),
             'winterCrop':(3,'WHITE_MILLET'),'leave':(0,'-'),'missing':(0,'ROOT_MUCK')}
    ratios={'ratio12':'0/12','ratio27':'12/27','ratio125':'101/125'}
    labels=plant_names()
    state=['-']*4
    records=[s.split('\t') for s in read(p/'history.txt').splitlines()]
    assert [r[0] for r in records]==('farm millet summer reed autumn berry winter winterCrop spring leave '
        'missing fertilize unfertilize automatic manual ratio12 ratio27 ratio125 normal').split()
    results={}
    for point,bid,stage,maximum,have,cap,*values in records:
        assert (bid,stage,maximum)==('1','3','3')
        if point in changed:
            season,crop=changed[point]
            state[season]=crop
        assert values[:8:2]==state,(point,values,state)
        assert values[1:8:2]==[labels['PLANT/'+x][1] if x!='-' else '-' for x in state]
        assert values[8:]==(['seasonal_fertilize'] if point=='automatic' else []),(point,values)
        ratio=ratios.get(point,'0/1')
        assert f'{have}/{cap}'==ratio
        meta,*grid=read(p/(point+'.txt')).splitlines()
        assert 'dwarfmode/ViewSheets/BUILDING/FarmPlot/Items' in meta,(point,meta)
        width=int(meta.split()[0])
        x=width-89
        grid=[row.ljust(width) for row in grid]
        assert [grid[9][x-6+i*15:x+9+i*15].strip() for i in range(4)]==['Весна (сейчас)','Лето','Осень','Зима']
        assert grid[9][x-6:x+54]==grid[10][x-6:x+54]
        items=[grid[y][x:x+44].strip() for y in range(17,36,3)]
        assert items==crops,(point,items)
        assert [i for i in range(17,38) if grid[i][x:x+44].strip()=='Нет семян']==[30,33,36]
        left=grid[39][x-2:x+21].strip()
        assert left==('Удобрение назначено' if point=='fertilize' else 'Без удобрения'),(point,left)
        assert grid[40][x-2:x+21].strip()=='Внесено поташа '+ratio,(point,grid[40])
        assert grid[39][x+24:x+41].strip()=='Удобрять'
        assert grid[40][x+24:x+41].strip()=='каждый сезон'
        results[point]=(tuple(state),tuple(values[8:]),ratio,tuple(items),left)
    print(name,'width',width,'screens',len(records),'season changes',len(changed),'display ratios',len(ratios)+1)
    return results

if __name__=='__main__':
    check()
    runs=[trial(name) for name in sys.argv[1:]]
    if runs:
        assert all(x==runs[0] for x in runs)

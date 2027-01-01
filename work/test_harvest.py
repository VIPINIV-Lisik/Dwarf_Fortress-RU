"""Compare 790 raw entries to real inventory rows, sheets and their containers."""

import collections
import re
import sys

from common import W, dec, enc, read
from harvest_plan import BAGS, CARDS, HEIGHTS, plan
from raw120_fixtures import crop_capture, recorded_description, recorded_title
from screens import verify_finished, verify_overlay
from test_botany import plant_names
from test_grammar import lua_init

COUNTS=(1,2,5,11,21,22)
KINDS={'S':'SEEDS','P':'PLANT','G':'PLANT_GROWTH'}
NUTS={'MACADAMIA','ALMOND','GINKGO','HAZEL','PECAN','WALNUT','OAK','CANDLENUT'}
# Raw, singular caption, plural caption and the three counting forms.
EXAMPLES="""
P|голубика|куст голубики|кусты голубики|куст голубики|куста голубики|кустов голубики
G|голубика|ягода голубики|ягоды голубики|ягода голубики|ягоды голубики|ягод голубики
S|семена голубики|семя голубики|семена голубики|семя голубики|семени голубики|семян голубики
P|лук|растение репчатого лука|растения репчатого лука|растение репчатого лука|растения репчатого лука|растений репчатого лука
G|лук|луковица|луковицы|луковица|луковицы|луковиц
S|семена лука|семя репчатого лука|семена репчатого лука|семя репчатого лука|семени репчатого лука|семян репчатого лука
P|гречиха|гречиха|гречиха|растение гречихи|растения гречихи|растений гречихи
G|лист гречихи|лист гречихи|листья гречихи|лист гречихи|листа гречихи|листьев гречихи
S|зёрна гречихи|зерно гречихи|зёрна гречихи|зерно гречихи|зерна гречихи|зёрен гречихи
P|томат|растение томата|растения томата|растение томата|растения томата|растений томата
G|томат|томат|томаты|томат|томата|томатов
P|капуста|кочан капусты|кочаны капусты|кочан капусты|кочана капусты|кочанов капусты
P|грецкий орех|дерево грецкого ореха|деревья грецкого ореха|дерево грецкого ореха|дерева грецкого ореха|деревьев грецкого ореха
S|грецкие орехи|грецкий орех|грецкие орехи|грецкий орех|грецких ореха|грецких орехов
S|жёлуди|жёлудь|жёлуди|жёлудь|жёлудя|желудей
S|рис|зерно риса|зёрна риса|зерно риса|зерна риса|зёрен риса
S|грибница толстошлемника|грибница толстошлемника|грибница толстошлемника|порция грибницы толстошлемника|порции грибницы толстошлемника|порций грибницы толстошлемника
S|нут|горошина нута|горошины нута|горошина нута|горошины нута|горошин нута
S|горох|горошина|горошины|горошина|горошины|горошин
S|стручковая фасоль|семя стручковой фасоли|семена стручковой фасоли|семя стручковой фасоли|семени стручковой фасоли|семян стручковой фасоли
S|кешью|орех кешью|орехи кешью|орех кешью|ореха кешью|орехов кешью
G|виноград|виноградина|виноградины|виноградина|виноградины|виноградин
G|пух пернатого дерева|пух пернатого дерева|пух пернатого дерева|клочок пуха пернатого дерева|клочка пуха пернатого дерева|клочков пуха пернатого дерева
G|плод мангра|плод мангра|плоды мангра|плод мангра|плода мангра|плодов мангра
G|авокадо|плод авокадо|плоды авокадо|плод авокадо|плода авокадо|плодов авокадо
""".strip().splitlines()


def records(folder,name):
    return [s.split('\t') for s in read(folder/(name+'.txt')).split('\n') if s]


def frame(folder,name,mode):
    header,*body=read(folder/(name+'.txt')).rstrip('\n').split('\n')
    assert header.endswith('dwarfmode/'+mode),header
    w,_,h=header.split()[:3]
    assert int(w) in (160,192) and len(body)<=int(h)
    return int(w),body


def check(trials):
    lua,_,G,tr=lua_init()
    # Inventory lists and item sheets share the same plant label. The
    # inventory also receives a decorated version for contained items.
    supply=lua.eval(b"""function(G,kind,name)
        local olddf,oldhack=df,dfhack
        df={item_type={[42]=kind}}
        dfhack={items={getDescription=function(_,_,marks)
            return marks and '('..name..')' or name end}}
        local obj={getType=function() return 42 end}
        local plain,full=G.owned_supply(obj,true),G.owned_supply(obj,false)
        df,dfhack=olddf,oldhack
        return plain,full
    end""")
    def title(kind,text,header=False):
        return dec(G[b'harvest_title'](enc(text),enc(kind),header) or b'')
    def describe(kind,text,n):
        return dec(G[b'harvest_description'](enc(text),enc(kind),n) or b'')
    def body(kind,text,n):
        return dec(tr[b'item_desc'](enc(text),enc(kind),n) or b'')

    for line in EXAMPLES:
        code,name,one,many,single,few,lots=line.split('|')
        kind=KINDS[code]
        for n in (1,2,3,4,5,10,11,12,13,14,20,21,22,25,101,111,112,121,124):
            which=2 if 11<=n%100<=14 else 0 if n%10==1 else 1 if n%10 in (2,3,4) else 2
            label=name if n==1 else f'{name} [{n}]'
            target=one if n==1 else f'{many} [{n}]'
            assert title(kind,label)==target,(kind,label,target,title(kind,label))
            assert title(kind,label.capitalize(),True)==target.capitalize()
            assert title(kind,'('+label+')')=='('+target+')'
            raw=('These are '+name if n==1 else f'Это пачка {n} {name}')+'.'
            want='Это '+one+'.' if n==1 else f'Здесь {n} '+(single,few,lots)[which]+'.'
            assert describe(kind,raw,n)==body(kind,raw,n)==want,(line,n,body(kind,raw,n),want)
    for k,s in [('WEAPON','лук'),('SEEDS','лук'),('PLANT','жёлуди'),('PLANT_GROWTH','камень'),
                ('SEEDS','неизвестные семена'),('PLANT','other mod'),('TOOL','виноград')]:
        assert not title(k,s) and not describe(k,'These are '+s+'.',1)
    assert not describe('SEEDS','Это пачка 5 семена лука.',2)
    assert not describe('PLANT','This is a лук. Extra detail.',1)
    assert not title('SEEDS','семена лука [0]')
    print('Manual plant, seed and fruit examples',len(EXAMPLES),'counts',19)

    plants=plant_names()
    # SEEDS is also the physical item produced by eight edible growths.
    def key_info(key):
        letter,rest=key.split('/',1)
        plant=rest.partition('/')[0]
        kind=KINDS[letter]
        one,many=plants[kind+'/'+rest]
        if letter=='G' and plant in NUTS and plants['SEEDS/'+plant]==(one,many):
            kind='SEEDS'
        return kind,one,many

    raw={}
    changes=collections.Counter()
    for path in plants:
        k,rest=path.split('/',1)
        key=next(a for a,b in KINDS.items() if b==k)+'/'+rest
        kind,one,many=key_info(key)
        base=many if kind=='SEEDS' else one
        values=[]
        for n in COUNTS:
            name=base if n==1 else f'{many} [{n}]'
            values.append(name)
            caption=title(kind,name)
            plain,packed=supply(G,enc(kind),enc(name))
            assert dec(plain)==caption and dec(packed)=='('+caption+')',(key,name,caption)
            if n==1:
                rawtext=('These are ' if kind=='SEEDS' else 'This is a ')+base+'.'
            else:
                rawtext=f'Это пачка {n} {base}.'
            phrase=describe(kind,rawtext,n)
            assert phrase and caption and not re.search(r'[a-zA-Z]|\.\.\.|\(\d+ ед\.',phrase+caption),(key,n,phrase,caption)
            assert body(kind,rawtext,n)==phrase
            if n==1:
                assert phrase=='Это '+caption+'.' and '[' not in caption
            else:
                assert caption.endswith(f' [{n}]') and phrase.startswith(f'Здесь {n} '),(key,n,phrase)
            if caption!=name:
                changes[kind]+=1
        raw[key]=(kind,one,many,values)
    assert len(raw)==790
    assert collections.Counter(x[0] for x in raw.values())=={'PLANT':225,'SEEDS':165,'PLANT_GROWTH':400}
    assert sum(o!=m for k,(kind,o,m,_) in raw.items() if k.startswith('S/'))==135
    assert sum(o!=m for k,(kind,o,m,_) in raw.items() if k.startswith('G/') and kind=='SEEDS')==7
    print('Plant records',len(raw),'typed labels and descriptions',len(raw)*len(COUNTS),'revised',dict(changes))

    def pages(folder,stock):
        checked,groups,changed=set(),0,0
        for kind,height in HEIGHTS.items():
            items=records(folder,'groups'+kind)
            positions={}
            previous=None
            units=0
            for index,count,j,idx,n,row,base,decorated in items:
                assert idx in stock and stock[idx][2:6]==[kind,n,base,decorated],(kind,idx)
                assert idx not in checked
                checked.add(idx)
                y=int(row)
                if previous!=index:
                    assert units==0 and int(index)==(int(previous)+1 if previous else 0)
                    previous=index
                    units=int(count)
                    header=base.partition(' [')[0].capitalize()+(' ['+count+']' if count!='1' else '')
                    positions[y-3]=(0,header,idx)
                    groups+=1
                units-=int(n)
                assert units>=0
                positions[y]=(5,decorated,idx)
            assert set(positions)==set(range(10,height+10,3)) and units==0
            seen=set()
            for off in [*range(0,height-48,48),height-48]:
                w,lines=frame(folder,'p'+kind+str(off),'Stocks')
                x=w//3-3
                for y in range(10,58,3):
                    indent,src,idx=positions[y+off]
                    actual=lines[y][x:w-52].rstrip()
                    want=title(kind,src,indent==0)
                    want=recorded_title(folder.name,kind,src,want,indent==0)
                    assert want and actual==' '*indent+want,(folder.name,idx,kind,off,y,src,actual,want)
                    if y+off not in seen and want!=src:
                        changed+=1
                    seen.add(y+off)
            assert seen==positions.keys()
        assert checked==stock.keys() and len(checked)==826 and groups==782
        print(folder.name,'groups',groups,'items',len(checked),'revised',changed)

    def cards(folder,case,stock,ids):
        picks=records(folder,'harvestpicks')
        samples=records(folder,'cardmemory')
        if case=='wrap':
            link=dict(records(folder,'link0'))
            assert link['item']==picks[0][2] and link['type']=='BAG' and len(samples)==120
            assert link['item']=='135' and all(m[1]==link['parent'] for m in samples)
            widths=collections.Counter()
            for i,(card,idx,width,src,memory) in enumerate(samples):
                assert card=='card'+str(i)
                widths[width]+=1
                w,view=frame(folder,card,'ViewSheets/ITEM')
                x=w-96
                want=dec(tr[b'item_desc'](enc(src)) or b'')
                assert want=='Это мешок из шерсти альпаки. Внутри — семена свинохвоста.'
                rendered=' '.join(' '.join(s[x-2:x+56] for s in view[10:16]).split())
                assert rendered==want,(card,width,rendered)
                for pos in range(24,39,3):
                    assert view[pos][x+5:x+45].strip()=='(семя свинохвоста)'
            assert set(widths)=={'0','54'}
            print(folder.name,'bag and individual seeds',len(samples),'native widths',dict(widths))
            return
        names=BAGS if case=='bags' else {'SEEDS':('S/BUCKWHEAT',)} if case=='refresh' else CARDS
        expected=[key for group in names.values() for key in group]
        assert [r[1] for r in picks]==expected
        assert len(samples)==(120 if case=='refresh' else len(expected))
        parents=set()
        widths=collections.Counter()
        for i,(card,idx,width,src,memory) in enumerate(samples):
            page,key,chosen,off,row=picks[0 if case=='refresh' else i]
            assert idx==chosen==(key.split('/')[1] if key.startswith('saved/') else ids[key])
            assert card=='card'+str(i) and width in (('0','54') if case=='refresh' else ('54',))
            widths[width]+=1
            _,_,kind,n,plain,decorated,_=stock[idx]
            w,grid=frame(folder,page,'Stocks')
            want=title(kind,decorated)
            want=recorded_title(folder.name,kind,decorated,want)
            assert want==grid[int(row)][w//3+2:w-52].strip(),(page,key,want)
            w,view=frame(folder,card,'ViewSheets/ITEM')
            x=w-91
            caption=view[6][x:x+40].strip()
            assert caption==want and caption and len(caption)<=40,(card,key,caption,want)
            shown=' '.join(' '.join(line[x-5:x+51] for line in view[10:16]).split())
            rendered=body(kind,src,int(n))
            assert describe(kind,src,int(n))==rendered
            assert recorded_description(folder.name,key,rendered)==shown and shown,(card,key,src,shown,rendered)
            assert not re.search(r'[a-zA-Z]|\.\.\.|\(\d+ ед\.',caption+shown)
            if int(n)==1:
                assert shown=='Это '+caption.strip('()')+'.'
            if case=='bags':
                link=dict(records(folder,'link'+str(i)))
                assert link['item']==idx and link['type']=='BAG' and link['parent'] not in parents
                parents.add(link['parent'])
                parent=dict(r for r in records(folder,'box'+str(i)) if len(r)==2)
                assert parent['active_id']==link['parent'] and parent['active_sheet']=='1'
                assert view[20][x:x+40].strip().startswith('В мешке из ')
                assert view[20][x+41:x+49]=='Смотреть'
                _,group=frame(folder,'parent'+str(i),'ViewSheets/ITEM')
                contents=' '.join(' '.join(s[x-7:x+51] for s in group[10:16]).split())
                assert contents==dec(tr[b'item_desc'](enc(parent['raw_description'])))
                assert contents.endswith('Внутри — '+plain+'.')
                assert 'мешок' in group[6][x:x+40] and '...' not in group[6][x:x+40]
                for pos in range(24,39,3):
                    assert group[pos][x:x+40].strip()==caption,(i,pos,caption,group[pos])
        if case=='bags':
            assert len(parents)==6
        if case=='refresh':
            assert set(widths)=={'0','54'}
        print(folder.name,'sheets',len(samples),'parents',len(parents),'native widths',dict(widths))

    for trial in trials:
        assert trial.isalnum()
        folder=W/'screens'/trial
        verify_finished(folder)
        verify_overlay(folder)
        assert 'no display match' not in read(folder/'status.txt')
        seq=read(folder/'plan.txt').strip().splitlines()
        wide=frame(folder,'stock','Stocks')[0]==192
        case=next(c for c in ('cards','bags','pages','singles','refresh','wrap') if seq==plan(c,wide))
        stock={r[1]:r for r in records(folder,'contentsItems') if r[2] in HEIGHTS}
        assert len(stock)==826
        ids={}
        captured=crop_capture(trial,plants)
        for row in records(folder,'things'):
            key,kind,idx,sub,mt,mi,one,many,n,*values=row
            original=KINDS[key[0]]+key[1:]
            x,y=captured[original]
            assert key not in ids and (kind,one,many)==(raw[key][0],x,y),key
            first=y if kind=='SEEDS' else x
            assert values==[first if c==1 else f'{y} [{c}]' for c in COUNTS],key
            assert int(sub)==(int(key.rsplit('/',1)[1]) if kind=='PLANT_GROWTH' else -1)
            ids[key]=idx
            assert stock[idx][2:5]==[kind,n,values[COUNTS.index(int(n))]],key
        assert ids.keys()==raw.keys() and len(set(ids.values()))==790
        if case in ('pages','singles'):
            assert (case=='singles')==all(stock[i][3]=='1' for i in ids.values())
            pages(folder,stock)
        else:
            cards(folder,case,stock,ids)


if __name__=='__main__':
    check(sys.argv[1:])

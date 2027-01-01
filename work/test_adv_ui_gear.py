"""Verify the supply list against the selected adventure world and item catalog."""

import collections
import re
import sys

from common import BUILD, REP, W, dec, enc, read, to_tsv, write
from evidence import Evidence


def comparable_offer(row, text):
    # Saved offers before the wording change contain only these three
    # older labels. Keep prices, quality marks and every other item exact.
    if row[3]=='ROUGH' and row[9] in ('GLASS_GREEN','GLASS_CLEAR','GLASS_CRYSTAL'):
        return {'грубое зелёное стекло':'необработанное зелёное стекло',
                'грубое прозрачное стекло':'необработанное прозрачное стекло',
                'грубый хрусталь':'необработанный хрусталь'}.get(text,text)
    return text


def labels():
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    path=BUILD/'df-ru'
    prefix=(path.relative_to(W.parent).as_posix()+'/').encode('ascii')
    def module(name):
        src=(path/'adaptation'/(name+'.lua')).read_bytes()
        return lua.execute(src.replace(b"'df-ru/",b"'"+prefix))
    g=module('grammar')
    g[b'load'](prefix+b'phrases.txt')
    for name in ('bestiary','english','names','winter','gemstones','items','music'):
        module(name)(g)
    supplies=module('supplies')(g)
    packed=module('pack')(g)[b'pack_label']
    return supplies[b'supply_label'],g[b'item_name'],packed,(lua,supplies,g)


def variants(render,article,packed,context):
    examples=[]
    for kind,noun in [('AMULET','амулеты'),('BRACELET','браслеты'),('CROWN','короны'),
                      ('SCEPTER','скипетры'),('FIGURINE','статуэтки'),('RING','кольца'),('EARRING','серьги')]:
        for material,case in [('amber','янтаря'),('coral','коралла')]:
            examples.append(((3,kind,material,material.upper(),'','','','',''),noun+' из '+case))
    for suffix,adj,phrase in [('', '', 'юбки'),('_LONG','длинный','длинные юбки'),
                              ('_SHORT','короткий','короткие юбки')]:
        examples.append(((20,'PANTS','койот кожа','CREATURE_MAT:COYOTE:LEATHER','койот',
                          'юбка','юбки',adj,'ITEM_PANTS_SKIRT'+suffix),phrase+' из кожи койота'))
    for k,kind,mat,token,expected in [
        (4,'WOOD','древесина апельсинового дерева','ORANGE:WOOD','брёвна апельсинового дерева'),
        (4,'WOOD','древесина ребра сагуаро','SAGUARO:WOOD','брёвна из рёбер сагуаро'),
        (4,'WOOD','кокос','PALM:WOOD','брёвна кокосовой пальмы'),
        (3,'AMULET','кокос','PALM:WOOD','амулеты из древесины кокосовой пальмы'),
        (27,'POWDER_MISC','краситель из листьев красного шпината','RED_SPINACH:LEAF_DYE',
            'краситель из листьев красного шпината'),
    ]:
        examples.append(((k,kind,mat,'PLANT_MAT:'+token,'','','','',''),expected))
    errors=[]
    for args,expected in examples:
        got=dec(render(args[0],*(enc(v) for v in args[1:])) or b'')
        if got!=expected:
            errors.append((got,expected))
    owned=0
    for mat,base,case in [('amber','янтарь','янтаря'),('coral','коралл','коралла')]:
        for key in (mat,base):
            for name in ('амулет','браслет','скипетр','корона','статуэтка','кольцо','серьга'):
                actual=article(enc(key+' '+name))
                result=dec(actual[0]) if actual else ''
                if result!=name+' из '+case:
                    errors.append((key,name,result))
                owned+=1
    for kind,token,raw,target in [
        ('WOOD','ORANGE:WOOD','древесина апельсинового дерева брёвна','бревно апельсинового дерева'),
        ('WOOD','ORANGE:WOOD','древесина апельсинового дерева брёвна [4]','брёвна апельсинового дерева [4]'),
        ('WOOD','PALM:WOOD','кокос брёвна','бревно кокосовой пальмы'),
        ('WOOD','DATE_PALM:WOOD','древесина финиковой пальмы брёвна','бревно финиковой пальмы'),
        ('WOOD','OAK:WOOD','дуб брёвна','бревно дуба'),
        ('AMULET','PALM:WOOD','пальмовый амулет','амулет из древесины кокосовой пальмы'),
        ('AMULET','DATE_PALM:WOOD','пальмовый амулет','амулет из древесины финиковой пальмы'),
        ('AMULET','OTHER:WOOD','пальмовый амулет','пальмовый амулет'),
        ('POWDER_MISC','RED_SPINACH:LEAF_DYE','краситель из листьев красного шпината',
            'краситель из листьев красного шпината')]:
        for mark in ('','+'):
            got=packed(enc(raw),enc(mark+raw+mark),enc(kind),None,enc('PLANT_MAT:'+token))
            if dec(got or b'')!=mark+target+mark:
                errors.append((raw,dec(got or b''),target))
            owned+=1
    print('Equipment forms',len(examples),'owned',owned,'failures',len(errors))
    assert not errors,errors[:3]
    wood_names(render)
    animal_materials(render,packed)
    equipment_styles(*context)


def equipment_styles(lua,supplies,grammar):
    # Exercise the actual subtype reader as well as both label functions.
    sample=lua.eval(b"""function(mod,owned,kind,mat,sg,pl,adj)
        local def={name=sg,name_plural=pl,adjective=adj,id='QA'}
        local item={item_type=7,item_subtype=2,mattype=0,matindex=0,
            getType=function() return 7 end,getSubtype=function() return 2 end}
        df={item_type={[7]=kind}}
        dfhack={items={getSubtypeDef=function() return def end,
                       getDescription=function() return adj..' '..mat..' '..sg end},
                matinfo={decode=function() return {toString=function() return mat end,
                    getToken=function() return 'INORGANIC:IRON' end} end}}
        return mod.supply_label(1,mod.supply_values(item)),owned(item,true)
    end""")
    cases=[
        ('ARMOR','кираса','кирасы','зазубренный','зазубренные железные кирасы','зазубренная железная кираса'),
        ('HELM','шлем','шлемы','зазубренный','зазубренные железные шлемы','зазубренный железный шлем'),
        ('GLOVES','латная рукавица','латные рукавицы','громоздкий','громоздкие железные латные рукавицы','громоздкая железная латная рукавица'),
        ('SHOES','ботинок','ботинки','угловатый','угловатые железные ботинки','угловатый железный ботинок'),
        ('PANTS','поножи','поножи','округлый','округлые железные поножи','округлые железные поножи'),
        ('SHIELD','щит','щиты','высокий','высокие железные щиты','высокий железный щит'),
        ('WEAPON','кинжал','кинжалы','большой','большие железные кинжалы','большой железный кинжал'),
    ]
    errors=[]
    for kind,sg,pl,adj,display,selected in cases:
        got=sample(supplies,grammar[b'owned_supply'],enc(kind),enc('железо'),enc(sg),enc(pl),enc(adj))
        if not isinstance(got,tuple):
            got=(got,None)
        for actual,expected in zip(got,(display,selected)):
            if dec(actual or b'')!=expected:
                errors.append((kind,dec(actual or b''),expected))
    for adj,number in [('одногорбого',1),('двугорбого',2)]:
        label='молоко гигантского '+adj+' верблюда'
        got=supplies[b'supply_label'](28,b'LIQUID_MISC',enc(label),f'CREATURE_MAT:GIANT_CAMEL_{number}_HUMP:MILK'.encode(),
                                    b'',b'',b'',b'',b'')
        if got!=enc(label):
            errors.append(('milk',dec(got or b''),label))
    print('Equipment styles',len(cases)*2,'long milk names',2,'failures',len(errors))
    assert not errors,errors[:5]


def animal_materials(render,packed):
    examples=[
        (0,'SKIN_TANNED','LEATHER','кожа','лось кожа','кожа','кожа'),
        (48,'BACKPACK','LEATHER','кожа','лось кожаный рюкзак','рюкзаки из кожи','рюкзак из кожи'),
        (3,'AMULET','BONE','кость','лось кость амулет','амулеты из кости','амулет из кости'),
        (3,'AMULET','HORN','рог','лось рог амулет','амулеты из рога','амулет из рога'),
        (3,'AMULET','HOOF','копыто','лось копыто амулет','амулеты из копыта','амулет из копыта'),
        (29,'MEAT','MUSCLE','мышечная ткань','лось мясо','мясо','мясо'),
        (29,'MEAT','HEART','сердечная ткань','приготовленный лось сердце','приготовленные сердца','приготовленное сердце'),
        (62,'SHEET','PARCHMENT','пергамент','лось пергаментный лист бумаги','пергамент из кожи','пергамент из кожи'),
    ]
    errors=[]
    n=0
    for race,species in [('ELK','вапити'),('MOOSE','лося')]:
        for k,kind,mat,piece,raw,label,owned in examples:
            token='CREATURE_MAT:'+race+':'+mat
            args=(kind,'лось '+piece,token,'лось','','','','')
            actual=dec(render(k,*(enc(v) for v in args)) or b'')
            if actual!=label+' '+species:
                errors.append((token,actual,label+' '+species))
            n+=1
            for mark in ('','+'):
                actual=dec(packed(enc(raw),enc(mark+raw+mark),enc(kind),None,enc(token)) or b'')
                expected=mark+owned+' '+species+mark
                if actual!=expected:
                    errors.append((token,raw,actual,expected))
                n+=1
    bird=render(0,enc('SKIN_TANNED'),enc('лосептица кожа'),b'CREATURE_MAT:ELK_BIRD:LEATHER',
                enc('лосептица'),b'',b'',b'',b'')
    assert dec(bird)=='кожа лосептицы',dec(bird)
    print('Elk and moose labels',n,'failures',len(errors))
    assert not errors,errors[:4]


def wood_names(render):
    plain={
        'MANGROVE':'мангра', 'PINE':'сосны', 'CEDAR':'кедра', 'OAK':'дуба',
        'MAHOGANY':'красного дерева', 'ACACIA':'акации', 'KAPOK':'капока', 'MAPLE':'клёна',
        'WILLOW':'ивы', 'TOWER_CAP':'башнешляпника', 'BLACK_CAP':'чёрношляпника',
        'NETHER_CAP':'глубиношляпника', 'GOBLIN_CAP':'гоблиношляпника', 'FUNGIWOOD':'грибодрева',
        'TUNNEL_TUBE':'туннельной трубки', 'SPORE_TREE':'спорового дерева', 'BLOOD_THORN':'кровошипа',
        'GLUMPRONG':'хмуророга', 'HIGHWOOD':'высокодрева', 'LARCH':'лиственницы',
        'CHESTNUT':'каштана', 'ALDER':'ольхи', 'BIRCH':'берёзы', 'ASH':'ясеня',
        'CANDLENUT':'свечного ореха', 'PALM':'кокосовой пальмы', 'SAGUARO':'из рёбер сагуаро',
    }
    found={}
    for path in (BUILD/'data/vanilla/vanilla_plants/objects').glob('plant*.txt'):
        for entry in read(path).split('[PLANT:')[1:]:
            key=entry.partition(']')[0]
            mat=entry.partition('[USE_MATERIAL_TEMPLATE:WOOD:WOOD_TEMPLATE]')[2]
            if not mat:
                continue
            match=re.search(r'\[STATE_NAME(?:_ADJ)?:ALL_SOLID:([^\]]+)\]',mat)
            assert match,key
            name=match[1]
            assert key not in found and (key in plain or name.startswith('древесина ')),(key,name)
            target='брёвна '+plain.get(key,name.removeprefix('древесина '))
            actual=render(4,b'WOOD',enc(name),enc('PLANT_MAT:'+key+':WOOD'),b'',b'',b'',b'',b'')
            label=dec(actual or b'')
            assert target==label and not re.search('[a-zA-Z]',label),(key,name,label,target)
            found[key]=label
    print('Log names',len(found),'distinct',len(set(found.values())))
    assert len(set(found.values()))==len(found)==70 and set(plain)<=found.keys()


def data(test):
    entries=collections.defaultdict(list)
    for r in test.table('offers'):
        k,j=map(int,r[1:3])
        test.expect(len(r)==15 and len(entries[k])==j,'catalog order',k,j,len(r))
        entries[k].append(r)
    return entries


def read_pages(test,entries):
    shown={}
    pages=collections.defaultdict(list)
    for tag,group,offset,count,height in test.table('gearPages'):
        k,start,n,size=map(int,(group,offset,count,height))
        w,h,page=test.snap(tag)
        x=w//2+22
        col=w-(21 if n>size else 19)
        test.expect(size==(h-28)//3 and n==len(entries[k]) and start%size==0,tag,'dimensions')
        pages[k].append(start)
        for i in range(size):
            j=start+i
            y=22+i*3
            lines=[line[x:col].rstrip() for line in page[y-1:y+2]]
            name=' '.join(s for s in lines if s)
            price=page[y][col:col+11].strip()
            if j>=n:
                test.expect(not name and not price,tag,'past last item',y,name,price)
                continue
            test.expect(name and len([s for s in lines if s])<=2,tag,j,'row',lines)
            test.expect(all(len(s)<col-x for s in lines),tag,j,'name reaches price',name)
            test.expect(re.fullmatch(r'\d+ очк\.?',price) is not None,tag,j,'price',name,price)
            test.expect((k,j) not in shown,tag,'duplicate',k,j)
            shown[k,j]=name,price
            if lines[0] or lines[2]:
                test.stats['wrapped']+=1
    route=re.search(r'^gearwalk (\w+)$',test.raw('plan').replace('gearwalk open',''),re.M)
    mode=route[1] if route else ''
    test.expect(mode in ('all','edges','targets') or mode.isdecimal(),'unknown coverage',mode)
    for k,options in entries.items():
        starts=list(range(0,len(options),size))
        if mode=='edges':
            starts=sorted({starts[0],starts[-1]})
        if mode=='targets':
            starts=sorted({i//size*size for i,r in enumerate(options)
                           if (k==3 and r[9] in ('AMBER','CORAL')) or
                           (k==20 and r[14].startswith('ITEM_PANTS_SKIRT'))})
            if not starts:
                continue
        if mode.isdecimal() and k!=int(mode):
            continue
        test.expect(pages[k]==starts,'missing pages',k,pages[k][:5],starts[:5])
    test.stats.update(categories=len(pages),rows=len(shown),catalog=sum(map(len,entries.values())))
    return shown


def fish_symbols(test,entries,shown):
    expected={key for key in shown if entries[key[0]][key[1]][3]=='FISH'}
    if not expected:
        return
    width,height=test.table('gearState')[0][-2:]
    x=int(width)//2+22
    size=(int(height)-28)//3
    recorded=set()
    for tag,k,j,race,sex,mark in test.table('gearMarks'):
        k,j,sex=map(int,(k,j,sex))
        key=k,j
        test.expect(key in expected and key not in recorded and race,tag,'fish record',key,race)
        if key not in expected:
            continue
        recorded.add(key)
        test.expect(tag==f'offer{k}_{j//size*size}',tag,'fish page',key)
        name=shown[key][0]
        base=entries[k][j][10]
        if sex in (0,1):
            test.expect(name==base+',' and mark==f'{x+len(name)+1}:{12-sex}',tag,'fish symbol',j,name,mark)
            test.stats['fish_symbols']+=1
        else:
            test.expect(sex==-1 and not mark and name==base and not name.endswith(','),
                        tag,'no sex symbol',j,name,mark)
            test.stats['fish_without_symbol']+=1
    test.expect(recorded==expected,'fish coverage',len(recorded),len(expected))


def searches(test,options,shown):
    results=test.table('gearMatches')
    for tag,q in [('allLong','длинные юбки'),('amber','из янтаря'),('coral','из коралла')]:
        panels=[r for r in results if r[:2]==[tag,'P']]
        actual=[tuple(map(int,r[2:4])) for r in results if r[:2]==[tag,'I']]
        if tag=='allLong':
            expected=[(k,i) for k,rows in options.items() for i,r in enumerate(rows)
                      if r[14]=='ITEM_PANTS_SKIRT_LONG']
        else:
            expected=[(k,i) for k,rows in options.items() for i,r in enumerate(rows)
                      if k==3 and r[9]==tag.upper()]
        test.expect(len(expected)>0 and actual==expected,tag,'filter',len(actual),len(expected))
        test.expect(len(panels)==1 and panels[0][2]==q and panels[0][4]=='0',tag,'filter state',panels)
        if not actual:
            continue
        test.expect(int(panels[0][3])==actual[0][0],tag,'active category')
        w,h,page=test.snap(tag)
        x=w//2+22
        size=(h-28)//3
        col=w-(21 if len(expected)>size else 19)
        for i,key in enumerate(actual[:size]):
            y=22+3*i
            name=' '.join(s[x:col].strip() for s in page[y-1:y+2] if s[x:col].strip())
            price=page[y][col:col+11].strip()
            test.expect(shown.get(key)==(name,price) and q in name,tag,'filtered label',key,name,price)
        test.stats['matches']+=len(actual)


def check(trial,render,reference=None):
    test=Evidence(trial)
    log=test.table('gearState')
    test.expect(len(log)==2 and log[0][0]=='open' and log[-1][0]=='close'
                and log[0][1:]==log[-1][1:],'equipment or point balance changed',log)
    packs=test.table('packs')
    test.expect([r[2:] for r in packs if r[:2]==['first','I']]==[r[2:] for r in packs if r[:2]==['last','I']],
                'selected items changed')
    status=test.raw('status')
    marker=re.search(r'^savecheck (region\d+) (\d+)$',test.raw('plan'),re.M)
    test.expect(marker and f'verified {marker[1]} year {marker[2]} sites ' in status,'test world mismatch')
    test.expect('Ваши предметы' in test.raw('gear1') and 'Доступные предметы' in test.raw('gear1'),'panels')
    options=data(test)
    shown=read_pages(test,options)
    fish_symbols(test,options,shown)
    metals={t[9] for t in options.get(5,())}
    check_prices={}
    if reference:
        baseline=Evidence(reference)
        prior=data(baseline)
        old=read_pages(baseline,prior)
        check_prices={tuple(prior[k][j][1:7]):price for (k,j),(name,price) in old.items()}
        test.expect(not baseline.errors,'control',baseline.errors[:3])
    output=[]
    for (k,j),(name,price) in sorted(shown.items()):
        r=options[k][j]
        values=r[8:15]
        if r[3]=='GOBLET' and r[9] in metals:
            values[-1]='metal'
        v=render(k,enc(r[3]),*(enc(it) for it in values))
        want=dec(v) if v else ''
        test.expect(name and not re.search(r'[a-zA-Z]|\.\.\.|\s{2,}',name),'language',k,j,r[3],name)
        if r[14].startswith('ITEM_PANTS_SKIRT'):
            start={'ITEM_PANTS_SKIRT':'юбки','ITEM_PANTS_SKIRT_LONG':'длинные юбки',
                   'ITEM_PANTS_SKIRT_SHORT':'короткие юбки'}[r[14]]
            test.expect(name.startswith(start+' '),'skirt style',k,j,name,start)
            test.stats['skirts']+=1
        if k==3 and r[9] in ('AMBER','CORAL'):
            end=' из янтаря' if r[9]=='AMBER' else ' из коралла'
            test.expect(name.endswith(end),'material',k,j,r[9],name)
            test.stats[r[9].lower()]+=1
        if want:
            test.expect(comparable_offer(r,name)==want,'name',k,j,r[3],name,want)
            test.stats['labels']+=1
        else:
            test.stats['native']+=1
        key=tuple(r[1:7])
        if key in check_prices:
            test.expect(price==check_prices[key],'changed price',key,price,check_prices[key])
            test.stats['prices']+=1
        output.append([k,j,r[3],r[9],name,price,want])
    if reference:
        # Two screen widths may share only part of the last target page.
        # A complete pair of catalogs must agree on every item.
        if 'gearwalk all' in test.raw('plan') and 'gearwalk all' in baseline.raw('plan'):
            test.expect(test.stats['prices']==len(shown)==len(old)==len(check_prices),'full price coverage')
        else:
            test.expect(test.stats['prices']>=len(shown)*.9,'price coverage')
    if 'gearwalk matches ' in test.raw('plan'):
        searches(test,options,shown)
    write(REP/('adv-gear-'+trial+'.tsv'),to_tsv(output))
    return test.result('adv-gear')


def compare_sizes(first,second):
    a,b=Evidence(first),Evidence(second)
    for t in (a,b):
        assert 'gearwalk all' in t.raw('plan') and not t.errors,t.trial
    widths={int(t.table('gearState')[0][-2]) for t in (a,b)}
    assert widths=={160,192},widths
    assert a.raw('offers')==b.raw('offers'),'different raw catalogs'
    # check() has joined wrapped lines and checked the sex glyphs.
    # Include the rows where the game supplies the entire name.
    def report(name):
        rows=(REP/('adv-gear-'+name+'.tsv')).read_text('utf8').splitlines()
        return [r.split('\t')[:6] for r in rows]
    left,right=report(first),report(second)
    assert len(left)==len(right)==len(a.table('offers'))>0
    for ls,rs in zip(left,right):
        assert ls==rs,(ls,rs)
    print('Same catalog, labels and prices at both widths:',len(left))


def timber_search(test):
    catalog=data(test)
    panels=test.table('gearMatches')
    expected=[
        ('allTimber','бревна',lambda r:r[3]=='WOOD'),
        ('orangeLogs','брёвна апельсинового',lambda r:r[3]=='WOOD' and r[9]=='PLANT_MAT:ORANGE:WOOD'),
        ('palmLogs','брёвна кокосовой',lambda r:r[3]=='WOOD' and r[9]=='PLANT_MAT:PALM:WOOD'),
        ('dateLogs','брёвна финиковой',lambda r:r[3]=='WOOD' and r[9]=='PLANT_MAT:DATE_PALM:WOOD'),
        ('dateWood','из древесины финиковой',lambda r:r[3]!='WOOD' and r[9]=='PLANT_MAT:DATE_PALM:WOOD'),
        ('palmWood','из древесины кокосовой',lambda r:r[3]!='WOOD' and r[9]=='PLANT_MAT:PALM:WOOD'),
        ('leafDye','листьев красного шпината',lambda r:r[9]=='PLANT_MAT:RED_SPINACH:LEAF_DYE'),
    ]
    for tag,q,match in expected:
        rows=[r for r in panels if r[:2]==[tag,'P']]
        actual=[tuple(map(int,r[2:4])) for r in panels if r[:2]==[tag,'I']]
        want=[(k,i) for k,options in catalog.items() for i,r in enumerate(options) if match(r)]
        test.expect(want and actual==want,tag,'filtered rows',len(actual),len(want))
        if not want:
            continue
        test.expect(rows==[[tag,'P',q,str(want[0][0]),'0']],tag,'query',rows)
        w,h,page=test.snap(tag)
        count=sum(k==want[0][0] for k,i in want)
        visible=(h-28)//3
        price=w-(21 if count>visible else 19)
        for i in range(min(count,visible)):
            y=22+3*i
            name=' '.join(s[w//2+22:price].strip() for s in page[y-1:y+2] if s[w//2+22:price].strip())
            test.expect(q.replace('ё','е') in name.replace('ё','е') and '...' not in name,tag,'label',i,name)
        test.stats['matches']+=len(actual)


def cart(trial):
    test=Evidence(trial)
    timber='gearwalk matches allTimber' in test.raw('plan')
    if timber:
        timber_search(test)
    history=test.table('cart')
    items={r[9] for r in history if r[:2]==['initial','I']}
    start=int(dict(test.table('heroInitial'))['eqpet_points'])
    additions={}
    orders=[
        ('skirt','PANTS','длинная юбка из кожи койота',46,20),
        ('amber','AMULET','амулет из янтаря',22,20),
        ('coral','AMULET','амулет из коралла',43,20)]
    if timber:
        orders=[
            ('orange','WOOD','бревно апельсинового дерева',25,3),
            ('date','WOOD','бревно финиковой пальмы',31,3),
            ('palm','WOOD','бревно кокосовой пальмы',55,3),
            ('pigment','POWDER_MISC','краситель из листьев красного шпината',25,20),
            ('dateAmulet','AMULET','амулет из древесины финиковой пальмы',25,10),
            ('pendant','AMULET','амулет из древесины кокосовой пальмы',25,10)]
    balance=start
    for tag,kind,name,y,price in orders:
        state=dict(test.table('hero'+tag))
        w,h,page=test.snap('before'+tag)
        if tag=='palm' and h==60:
            # At 720p the twelfth entry is on the next page.
            y=25
        amount=page[y][w-21:w-11].strip()
        balance-=price
        test.expect(amount==str(price)+' очк.' and int(state['eqpet_points'])==balance,
                    tag,'price or balance',amount,state['eqpet_points'],balance)
        now={r[9]:r for r in history if r[:2]==[tag,'I']}
        extra=set(now)-items
        test.expect(items<set(now) and len(extra)==1,tag,'one item',len(extra))
        if not extra:
            continue
        code=next(iter(extra))
        test.expect(now[code][5]==kind,tag,'type',now[code][5])
        additions[code]=name
        items=set(now)
    seen=set()
    for offset in range(0,81 if timber else 41,10):
        tag='cart'+str(offset)
        w,h,page=test.snap(tag)
        test.expect({r[9] for r in history if r[:2]==[tag,'I']}==items,tag,'changed inventory')
        left=' '.join(k[7:w//2-42].strip() for k in page[17:h-8])
        test.expect(not re.search(r'\b(?:amber|coral)\b',left),tag,'English material')
        for code,name in additions.items():
            if name in left:
                seen.add(code)
    test.expect(len(seen)==len(orders),'missing items',[v for k,v in additions.items() if k not in seen])
    test.stats.update(items=len(seen),points_spent=start-int(state['eqpet_points']))
    return test.result('adv-gear-cart')


if __name__=='__main__':
    args=sys.argv[1:]
    render,article,packed,context=labels()
    if not args:
        variants(render,article,packed,context)
    elif args[0]=='--cart':
        assert len(args)>1 and all([cart(name) for name in args[1:]])
    elif args[0]=='--compare':
        _,before,after=args
        assert check(after,render,before)
    elif args[0]=='--pair':
        _,first,second=args
        assert all([check(name,render) for name in (first,second)])
        compare_sizes(first,second)
    else:
        assert all([check(name,render) for name in args])

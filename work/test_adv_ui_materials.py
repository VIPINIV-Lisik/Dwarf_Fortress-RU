"""Filter by visible Russian terms, buy each item and verify it by id in the left pane."""

import collections
import re
import sys

from evidence import Evidence
from test_adv_ui_gear import data

DEER=[
    ('hideElk',0,78,'SKIN_TANNED',10,'кожа вапити'),
    ('hideMoose',0,84,'SKIN_TANNED',5,'кожа лося'),
    ('packElk',48,8,'BACKPACK',20,'рюкзак из кожи вапити'),
    ('packMoose',48,2,'BACKPACK',10,'рюкзак из кожи лося'),
    ('hoofElk',3,2508,'AMULET',20,'амулет из копыта вапити'),
    ('hoofMoose',3,2585,'AMULET',10,'амулет из копыта лося'),
    ('hornElk',3,2515,'AMULET',20,'амулет из рога вапити'),
    ('hornMoose',3,2592,'AMULET',10,'амулет из рога лося'),
    ('boneElk',3,2522,'AMULET',20,'амулет из кости вапити'),
    ('boneMoose',3,2599,'AMULET',10,'амулет из кости лося'),
]
PARCHMENT=[
    ('meatElk',29,860,'MEAT',4,'мясо вапити'),
    ('meatMoose',29,912,'MEAT',2,'мясо лося'),
    ('sheetElk',62,81,'SHEET',100,'пергамент из кожи вапити'),
    ('sheetMoose',62,87,'SHEET',50,'пергамент из кожи лося'),
]
STYLES=[
    ('dagger',11,82,'WEAPON',20,'большой медный кинжал'),
    ('shield',21,11,'SHIELD',20,'высокий медный щит'),
    ('breastplate',16,11,'ARMOR',20,'зазубренная медная кираса'),
    ('legs',20,11,'PANTS',20,'округлые медные поножи'),
    ('helmet',17,15,'HELM',20,'зазубренный медный шлем'),
    ('gauntlet',18,7,'GLOVES',10,'громоздкая медная латная рукавица'),
    ('boot',19,11,'SHOES',10,'угловатый медный ботинок'),
]
MILK=[
    ('oneHump',28,24,'LIQUID_MISC',1,'молоко гигантского одногорбого верблюда'),
    ('twoHump',28,25,'LIQUID_MISC',1,'молоко гигантского двугорбого верблюда'),
    ('smallOne',28,26,'LIQUID_MISC',1,'молоко одногорбого верблюда'),
    ('smallTwo',28,23,'LIQUID_MISC',1,'молоко двугорбого верблюда'),
]


PLURALS={
    'dagger':'большие медные кинжалы',
    'shield':'высокие медные щиты',
    'breastplate':'зазубренные медные кирасы',
    'helmet':'зазубренные медные шлемы',
    'gauntlet':'громоздкие медные латные рукавицы',
    'boot':'угловатые медные ботинки',
}


def filters(plan):
    if 'gearwalk matches elk' in plan:
        return DEER,[
            ('elk','вапити',lambda r:':ELK:' in r[9]),
            ('other','лося',lambda r:':MOOSE:' in r[9]),
            ('moose','лось',lambda r:':MOOSE:' in r[9]),
            ('skin','кожа вапити',lambda r:r[9]=='CREATURE_MAT:ELK:LEATHER'),
            ('leather','из кожи вапити',lambda r:r[3]!='SKIN_TANNED' and
             r[9] in {'CREATURE_MAT:ELK:LEATHER','CREATURE_MAT:ELK:PARCHMENT'}),
        ]
    if 'gearwalk matches scroll' in plan:
        return PARCHMENT,[
            ('scroll','пергамент из кожи лося',lambda r:r[9]=='CREATURE_MAT:MOOSE:PARCHMENT'),
            ('sheet','пергамент из кожи вапити',lambda r:r[9]=='CREATURE_MAT:ELK:PARCHMENT'),
            ('steak','мясо вапити',lambda r:r[9]=='CREATURE_MAT:ELK:MUSCLE'),
        ]
    if 'gearwalk matches jagged' in plan:
        return STYLES,[
            ('jagged','зазубренные',lambda r:r[13]=='зазубренный'),
            ('high','высокие медные щиты',lambda r:r[13]=='высокий' and r[9]=='INORGANIC:COPPER'),
            ('bulky','громоздкие',lambda r:r[13]=='громоздкий'),
            ('angular','угловатые',lambda r:r[13]=='угловатый'),
            ('round','округлые',lambda r:r[13]=='округлый'),
            ('large','большие медные кинжалы',lambda r:r[13]=='большой' and r[9]=='INORGANIC:COPPER'),
        ]
    assert 'gearwalk matches allMilk' in plan
    return MILK,[
        ('allMilk','молоко',lambda r:r[9].endswith(':MILK') and r[3]=='LIQUID_MISC'),
        ('milkOne',MILK[0][-1],lambda r:r[9]=='CREATURE_MAT:GIANT_CAMEL_1_HUMP:MILK'),
        ('milkTwo',MILK[1][-1],lambda r:r[9]=='CREATURE_MAT:GIANT_CAMEL_2_HUMP:MILK'),
    ]


def search(test,catalog,expected):
    filters=test.table('gearMatches')
    test.expect([r[0] for r in filters if r[1]=='P']==[r[0] for r in expected],'query order')
    for tag,term,match in expected:
        states=[r[2:] for r in filters if r[:2]==[tag,'P']]
        actual=[tuple(map(int,r[2:4])) for r in filters if r[:2]==[tag,'I']]
        want=[(k,i) for k,options in catalog.items() for i,r in enumerate(options) if match(r)]
        diff=set(want)^set(actual)
        test.expect(want and actual==want,tag,'filter',len(actual),len(want),sorted(diff)[:4])
        if not want:
            continue
        test.expect(states==[[term,str(want[0][0]),'0']],tag,'search box',states)
        w,h,page=test.snap(tag)
        count=sum(k==want[0][0] for k,i in want)
        rows=(h-28)//3
        price=w-(21 if count>rows else 19)
        for i in range(min(count,rows)):
            y=22+3*i
            label=' '.join(s[w//2+22:price].strip() for s in page[y-1:y+2] if s[w//2+22:price].strip())
            visible={'moose':'лося','skin':'кожи вапити'}.get(tag,term)
            test.expect(visible in label and '...' not in label,tag,'label',i,label)
            test.expect(re.match(r'^\d+ очк\.',page[y][price:].strip()),tag,'price',i)
        test.stats['matches']+=len(actual)
        test.stats['queries']+=1


def inspect_pack(test,history,items,added):
    checked=set()
    pages=[r for r in history if r[1]=='P' and r[0].startswith('cart')]
    test.expect(pages and pages[0][0]=='cart0','missing inventory pages')
    for tag,_,mode,section,offset,*other in pages:
        w,h,page=test.snap(tag)
        price=w//2-42
        by_category=collections.defaultdict(list)
        for r in history:
            if r[:2]==[tag,'I']:
                by_category[int(r[3])].append(r)
        actual={r[9]:r[5:13] for group in by_category.values() for r in group}
        test.expect(actual==items,tag,'inventory changed')
        y=18-int(offset)
        for k,group in sorted(by_category.items()):
            y+=2
            if group[0][10]=='0':
                continue
            for r in group:
                pos=y+1
                y+=3
                if r[9] not in added or not 19<=pos<h-9:
                    continue
                title=' '.join(s[7:price].strip() for s in page[pos-1:pos+2] if s[7:price].strip())
                cost=page[pos][price:price+10].strip()
                name,points=added[r[9]]
                test.expect(title==name,tag,'owned label',r[9],title,name)
                test.expect(cost==f'{points} очк.',tag,'owned price',r[9],cost,points)
                checked.add(r[9])
                test.stats['owned_rows']+=1
    test.expect(checked==set(added),'not visible',[v for k,v in added.items() if k not in checked])


def check(trial):
    test=Evidence(trial)
    plan=test.raw('plan')
    orders,terms=filters(plan)
    marker=re.search(r'^savecheck (region\d+) (\d+)$',plan,re.M)
    test.expect(marker and f'verified {marker[1]} year {marker[2]} sites ' in test.raw('status'),'world')
    catalog=data(test)
    log=test.table('gearState')
    test.expect(len(log)==2 and log[0][0]=='open' and log[-1][0]=='close'
                and log[0][1:]==log[-1][1:],'balance after search',log)
    packs=test.table('packs')
    test.expect([r[2:] for r in packs if r[:2]==['first','I']]==[r[2:] for r in packs if r[:2]==['last','I']],
                'inventory after search')
    search(test,catalog,terms)
    history=test.table('cart')
    items={r[9]:r[5:13] for r in history if r[:2]==['initial','I']}
    balance=start=int(dict(test.table('heroInitial'))['eqpet_points'])
    test.expect(start==int(log[0][3]),'balance before purchases')
    added={}
    for tag,k,j,kind,amount,label in orders:
        offer=catalog[k][j]
        test.expect(offer[3]==kind,tag,'offer type',offer[3],kind)
        w,h,page=test.snap('before'+tag)
        price=w-21
        name=' '.join(s[w//2+22:price].strip() for s in page[24:27] if s[w//2+22:price].strip())
        amount_seen=page[25][price:price+10].strip()
        expected=PLURALS.get(tag,label.replace('амулет из ','амулеты из ').replace('рюкзак из ','рюкзаки из '))
        test.expect(name==expected,tag,'offer',name,expected)
        now={r[9]:r[5:13] for r in history if r[:2]==[tag,'I']}
        extra=set(now)-set(items)
        test.expect(len(extra)==1,tag,'added count',len(extra))
        test.expect(all(now.get(code)==content for code,content in items.items()),tag,'prior goods changed')
        for code in extra:
            test.expect(now[code][:4]==offer[3:7],tag,'wrong item',now[code][:4],offer[3:7])
            added[code]=label,amount
        items=now
        balance-=amount
        points=int(dict(test.table('hero'+tag))['eqpet_points'])
        test.expect(points==balance and amount_seen==f'{amount} очк.',tag,'price',amount_seen,points,balance)
    inspect_pack(test,history,items,added)
    test.stats.update(items=len(added),points=start-points)
    return test.result('adv-gear-materials')


if __name__=='__main__':
    assert len(sys.argv)>1 and all([check(name) for name in sys.argv[1:]])

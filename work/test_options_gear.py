"""Arena equipment. Compare displayed captions with live item/material identities."""

import collections
import re
import sys

from common import BUILD, W, dec, enc
from evidence import Evidence
from screens import verify_overlay

CATS={3,11,12,13,16,17,18,19,20,21,54,60}
SELECT=["16 CREATURE_MAT:ELK:LEATHER 1","16 CREATURE_MAT:MOOSE:LEATHER 1","16 CREATURE_MAT:ELK_MAN:LEATHER 1","16 CREATURE_MAT:MOOSE~MAN:LEATHER 1","20 CREATURE_MAT:GIANT_BROWN_RECLUSE_SPIDER:SILK 1","11 INORGANIC:IRON 13","16 CREATURE_MAT:TROLL:HAIR 0","16 CREATURE_MAT:BIRD_VULTURE:LEATHER 1","16 CREATURE_MAT:SHARK_REEF_BLACKTIP:LEATHER 1","16 CREATURE_MAT:NIGHT_CREATURE_1:LEATHER 1","16 CREATURE_MAT:NIGHT_CREATURE_2:SILK 0","16 CREATURE_MAT:NIGHT_CREATURE_3:LEATHER 1","11 PLANT_MAT:PALM:WOOD 0","11 PLANT_MAT:DATE_PALM:WOOD 0","11 PLANT_MAT:WALNUT:WOOD 0","11 PLANT_MAT:HAZEL:WOOD 0","11 CREATURE_MAT:EQUIPMENT_WAGON:WOOD 0","16 CREATURE_MAT:GIANT_ELK:LEATHER 1","16 CREATURE_MAT:MOOSE,~GIANT:LEATHER 1"]
ROUTE=[
    'кафтан из кожи вапити','кафтан из кожи лося',
    'кафтан из кожи человека-вапити','кафтан из кожи человека-лося',
    'набедренная повязка из шёлка гигантского коричневого паука-отшельника',
    'большой железный кинжал','кафтан из меха тролля','кафтан из кожи грифа',
    'кафтан из кожи чернопёрой рифовой акулы','кафтан из кожи буки','кафтан из шёлка кошмара',None,
    'хлыст из древесины кокосовой пальмы','хлыст из древесины финиковой пальмы',
    'хлыст из древесины грецкого ореха','хлыст из древесины лещины',
    'хлыст из древесины повозки','кафтан из кожи гигантского вапити','кафтан из кожи гигантского лося',
]
SOURCE={
    'PLANT_MAT:PALM:WOOD':'древесины кокосовой пальмы',
    'PLANT_MAT:DATE_PALM:WOOD':'древесины финиковой пальмы',
    'PLANT_MAT:WALNUT:WOOD':'древесины грецкого ореха',
    'PLANT_MAT:HAZEL:WOOD':'древесины лещины',
    'CREATURE_MAT:EQUIPMENT_WAGON:WOOD':'древесины повозки',
    'CREATURE_MAT:TROLL:HAIR':'меха тролля',
    'CREATURE_MAT:BIRD_VULTURE:LEATHER':'кожи грифа',
    'CREATURE_MAT:SHARK_REEF_BLACKTIP:LEATHER':'кожи чернопёрой рифовой акулы',
    'CREATURE_MAT:ELK:LEATHER':'кожи вапити',
    'CREATURE_MAT:GIANT_ELK:LEATHER':'кожи гигантского вапити',
    'CREATURE_MAT:ELK_MAN:LEATHER':'кожи человека-вапити',
    'CREATURE_MAT:NIGHT_CREATURE_1:LEATHER':'кожи буки',
    'CREATURE_MAT:NIGHT_CREATURE_2:LEATHER':'кожи кошмара',
    'CREATURE_MAT:NIGHT_CREATURE_2:SILK':'шёлка кошмара',
}


def grammar():
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    path=BUILD/'df-ru'
    prefix=(path.relative_to(W.parent).as_posix()+'/').encode('ascii')
    def module(name):
        src=(path/'adaptation'/(name+'.lua')).read_bytes()
        return lua.execute(src.replace(b"'df-ru/",b"'"+prefix))
    g=module('grammar')
    g[b'load'](prefix+b'phrases.txt')
    for name in ('bestiary','english','names','items','music','supplies'):
        module(name)(g)
    gear=module('arena_gear')(g)
    return g,gear


def material(g,r):
    token,animal=r[8:10]
    if token=='CREATURE_MAT:NIGHT_CREATURE_3:LEATHER':
        assert animal.endswith('-оборотень'),animal
        name=animal.removesuffix('-оборотень')
        return 'кожи '+dec(g[b'item_genitive'](enc(name)))+'-оборотня'
    return SOURCE.get(token)


def table(t):
    native={(int(r[0]),int(r[1])):r for r in t.table('catalog')}
    labels={}
    counts=collections.Counter()
    for k,i,label,page,n,tries in t.table('equipment'):
        idx=int(k),int(i)
        t.expect(idx in native,'outside catalog',idx)
        if idx in labels:
            t.expect(labels[idx]==label,'overlap',idx,labels[idx],label)
        counts[int(page)]+=1
        labels[idx]=label
    t.expect(set(k for k,i in native)==CATS and len(native)>32000,'tabs',len(native))
    t.expect(native.keys()==labels.keys(),'catalog coverage',len(labels),len(native))
    t.expect(t.raw('status').count('arena equipment complete')==1,'incomplete equipment scan')
    return native,labels,counts


def check_catalog(t,base,g,gear):
    raw,shown,pages=table(t)
    old,previous,_=table(base)
    reference={(r[0],*r[6:]):previous[index] for index,r in old.items()}
    w,h,_=t.snap('gear')
    width=w-33-(w//3+2)
    t.expect(set(pages.values())=={(h-40)//3},'page sizes',len(pages))
    tokens=set()
    by_caption=collections.defaultdict(set)
    for idx,r in raw.items():
        kind,mat,token,sp,sg,pl,ad,itemid=r[6:]
        actual=shown[idx]
        t.expect(actual and len(actual)<=width and not re.search('[a-zA-Z]|[.]{3}',actual),'invalid name',idx,actual)
        t.expect(not re.search(r' (?:кожаные|шёлковые|деревянные|мех) ',actual),'unparsed material',idx,actual)
        by_caption[(idx[0],actual)].add(token)
        expected=material(g,r)
        if expected:
            tokens.add(token)
            word='костыли' if kind=='CRUTCH' else pl
            if ad:
                word=' '.join(dec(g[b'agree'](enc(a),4)) for a in ad.split())+' '+word
            desired=word+' из '+expected
            t.expect(actual==desired,idx,token,'wording',actual,desired)
            t.stats['target_rows']+=1
        key=(r[0],*r[6:])
        if key in reference:
            if not expected:
                t.expect(actual==reference[key],'unintended change',idx,actual,reference[key])
            if actual!=reference[key]:
                t.stats['different']+=1
            t.stats['compared']+=1
    # The arena creates a new set of night creatures each time. Their
    # leather always exists, but only some of them produce silk.
    required=set(SOURCE)
    if not any(r[8]=='CREATURE_MAT:NIGHT_CREATURE_2:SILK' for r in raw.values()):
        required.remove('CREATURE_MAT:NIGHT_CREATURE_2:SILK')
    t.expect(required<=tokens,'missing materials',required-tokens)
    for (k,name),ids in by_caption.items():
        t.expect(len(ids)==1,'ambiguous materials',k,name,ids)
    t.stats['pages']=len(pages)
    t.stats['catalog']=len(raw)
    t.stats['materials']=len(tokens)
    return raw,shown


def check_selection(t,g,raw,shown=None):
    state={}
    selections=collections.defaultdict(list)
    for tag,k,*row in t.table('chosen'):
        if k=='P':
            state[tag]=list(map(int,row))
        if k=='S':
            selections[tag].append(row)
    width,_,lines=t.snap('wolf')
    t.expect('Оборотень (приручено)' in lines[6] and '...' not in lines[6],'condition heading',lines[6])
    t.expect(int(t.table('wolfTitle')[0][13])==12,'missing sex marker')
    selected=[]
    route=list(ROUTE)
    picks=list(SELECT)
    if 'optfind 16 CREATURE_MAT:NIGHT_CREATURE_2:LEATHER 1' in t.raw('plan'):
        picks[10]='16 CREATURE_MAT:NIGHT_CREATURE_2:LEATHER 1'
        route[10]='кафтан из кожи кошмара'
    for i,plan in enumerate(picks):
        k,token,n=plan.split()
        k=int(k)
        token=token.replace('~',' ')
        first=min(pos for (cat,pos),r in raw.items() if cat==k and r[8]==token)
        offset=first+int(n)
        row=raw[k,offset]
        offer='offer'+str(i)
        item='item'+str(i)
        t.expect(state[offer][:2]==[k,offset] and state[item][:2]==[k,offset],'category',i)
        t.expect(selections[offer]==selected,'before choice',i)
        selected.append([str(i),*row[2:6],'1'])
        t.expect(selections[item]==selected,'selected ID or material',i)
        panel=t.snap(offer)[2]
        name=panel[36][width//3+2:width-33].strip()
        if shown is not None:
            t.expect(name==shown[k,offset],'caption',i,name,shown[k,offset])
        if i not in (4,5):
            gen=material(g,row)
            if not gen:
                gen={'MOOSE':'кожи лося','MOOSE MAN':'кожи человека-лося',
                     'MOOSE, GIANT':'кожи гигантского лося'}[token.split(':')[1]]
            t.expect(name==row[11]+' из '+gen,'first row',i,name,row[11],gen)
        line=13+3*(i-state[item][2])
        result=t.snap(item)[2]
        actual=result[line][13:width-33].strip()
        expected=route[i] or 'кафтан из '+material(g,row)
        t.expect(actual==expected,'chosen caption',i,actual,expected)
        t.expect(result[7][13:width-65].strip()==f'Снаряжение — {i+1} шт.','equipment total',i)
        t.stats['selected']+=1
    for i in range(4):
        tag='repeat'+str(i)
        selected[0][-1]=str(i+2)
        t.expect(selections[tag]==selected,'quantity or adjacent ID changed',i)
        panel=t.snap(tag)[2]
        t.expect(panel[13][13:width-33].strip()==f'кафтаны из кожи вапити [{i+2}]','stack',i,panel[13])
        t.expect(panel[16][13:width-33].strip()=='кафтан из кожи лося','neighbour',i)
        t.stats['repeat']+=1


def check(spec,g,gear):
    trial,_,control=spec.partition(':')
    t=Evidence(trial)
    verify_overlay(t.path)
    t.expect(not re.search(r'no display match|STOPPED',t.raw('status')),'synchronization')
    if control:
        base=Evidence(control)
        t.expect(not base.errors,'baseline')
        raw,shown=check_catalog(t,base,g,gear)
    else:
        raw={(int(r[0]),int(r[1])):r for r in t.table('catalog')}
        shown=None
    check_selection(t,g,raw,shown)
    return t.result('arena-equipment')


if __name__=='__main__':
    g,gear=grammar()
    results=[check(s,g,gear) for s in sys.argv[1:]]
    assert results and all(results)

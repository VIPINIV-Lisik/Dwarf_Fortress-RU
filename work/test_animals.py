import collections
import re
import sys

from common import dec, enc
from evidence import Evidence
from test_grammar import lua_init


def money(s):
    m=re.fullmatch(r'(\d+) очк\.',s.strip())
    return int(m[1]) if m else -1

def check(tag,tr):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    raw=t.table('livestock')
    menu=collections.defaultdict(list)
    chosen=collections.defaultdict(list)
    names={}
    for r in raw:
        if r[1]=='A':
            key,k,i,race,caste,p,n,id,c,prof,sg,pl,cs,cp,sex=r
            name=tr[b'animal_name'](enc(id),int(sex),enc(prof),0,enc(sg))
            ok(name is not None,'missing species',id,c,prof)
            word=dec(name) if name else '?'
            i=int(i)
            names[i]=word
            menu[key].append((i,(race,caste,p),int(n),word))
            if prof=='CHILD' and sex in ['0','1']:
                ok(word.endswith('(самка)' if sex=='0' else '(самец)'),'sex',id,c,word)
            if prof=='TRAINED_HUNTER':
                ok(word.startswith('Охотнич'),'hunt',id,word)
            if prof=='TRAINED_WAR':
                ok(word.startswith('Боев'),'war',id,word)
        if r[1]=='C':
            key,k,i,pet,n=r
            chosen[key].append((int(pet),int(n)))
    ok(len(names)>=90 and len(set(names.values()))==len(names),'animal names',len(names))
    for sample in ['Телёнок яка (самка)','Кот','Кошка','Котёнок (самец)','Охотничья собака (самка)','Боевая собака (самец)','Гусыня','Гусак']:
        ok(sample in names.values(),'species',sample)
    stats['animals']=len(names)
    prices={}
    def label(i,n):
        return names[i]+(f' [{n}]' if n else '')
    for row in raw:
        if row[1]!='P':
            continue
        key,k,start,size,points,active,pos,count=row
        start,size,points,count=map(int,(start,size,points,count))
        w,h,a=t.snap(key)
        ok('setupdwarfgame/Animals' in t.raw(key).splitlines()[0],'screen',key)
        ok(len(menu[key])==size and len(chosen[key])==count,'size',key,size,count)
        ok('Осталось очков: '+str(points) in a[5],'balance',key,points)
        available={i:n for i,_,n,_ in menu[key] if n}
        ok(available==dict(chosen[key]),'selection',key,available,chosen[key])
        for j,(i,ref,n,name) in enumerate(menu[key][start:start+16]):
            ok(ref==menu['petsFirst'][i][1],'reordered',key,i,ref)
            line=a[9+3*j]
            value=money(line[w-25:])
            word=line[w//2+13:w-25].strip()
            ok(word==label(i,n) and not re.search('[a-zA-Z,]',word),'label',key,i,word,label(i,n))
            ok(value>0 and prices.setdefault(i,value)==value,'price',key,i,value)
            stats['rows']+=1
        for j,(i,n) in enumerate(chosen[key]):
            line=a[9+3*j]
            word=line[14:w//2-18].strip()
            ok(word==label(i,n) and money(line[w//2-18:w//2])==prices[i],'basket',key,i,n,word)
            stats['chosen']+=1
        ok(384-points==sum(prices[i]*n for i,n in chosen[key]),'budget',key,points)
        if key.startswith(('bought','sold')):
            stats['transactions']+=1
    ok(len(prices)==len(names),'coverage',len(prices))
    ok(chosen['boughtHunter2']==[(6,2)] and chosen['boughtWar']==[(6,2),(7,1)],'training')
    ok(chosen['boughtYoung']==[(6,2),(7,1),(5,1)] and not chosen['soldYoung'],'young')
    ok(stats['transactions']==12 and chosen['boughtYak1']==[(0,2)] and not chosen['soldYak1'],'transactions')
    return t.result('animals')

if __name__=='__main__':
    _,_,_,tr=lua_init()
    assert all([check(tag,tr) for tag in sys.argv[1:]])

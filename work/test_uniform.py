import re
import sys

from common import W, dec, enc, read
from test_grammar import lua_init


def split(p):
    for line in read(p).splitlines():
        if line:
            yield line.split('\t')
def run(trial,logic=True):
    p=W/'screens'/trial
    if not p.exists():
        p=W/trial/'qa'
    L,m,G,tr=lua_init()
    rows=list(split(p/'milMaterials.txt'))
    items={(int(cat),int(sub)):(name,plural,ad) for ty,cat,key,sub,token,name,plural,ad in [r for r in rows if r[0]=='I']}
    met={int(r[1]):r[3] for r in rows if r[0]=='M'}
    col={int(r[1]):r[3] for r in rows if r[0]=='C'}
    base={'Wood':'дерево','Armor':'металл','Bone':'кость','PlantFiber':'растительное волокно',
          'Wool':'пряжа','Silk':'шёлк','Leather':'кожа','None':''}
    def label(cat,sub,flag,mat='',tint='',limit=None):
        data=items[cat,sub] if (cat,sub) in items else ('','','')
        v=tr[b'uniform_label'](cat,*[enc(s) for s in data],flag,enc(mat),enc(tint),limit)
        assert v,(cat,sub)
        return dec(v)
    tests=[
        ((0,-1,0,'железо'),'железные доспехи'),((1,-1,0,'кожа','палевый'),'палевый кожаный головной убор'),
        ((2,-1,0,'пряжа'),'защита ног из пряжи'),((3,0,0,'сталь'),'стальные латные рукавицы'),
        ((3,-1,0,'шёлк'),'шёлковая защита рук'),((4,-1,0,'кожа'),'кожаная обувь'),
        ((5,-1,0,'металл'),'металлический щит или баклер'),((5,1,0,'дерево'),'деревянный баклер'),
        ((6,6,0,'кость'),'костяной арбалет'),((6,6,0,'дерево'),'деревянный арбалет'),
        ((6,6,0,'древесина карамболы'),'арбалет из древесины карамболы'),
        ((6,4,0,'сталь'),'стальное копьё'),((7,0,0,'железо'),'железные болты'),
        ((0,0,0,'висмутовая бронза'),'кираса из висмутовой бронзы'),((6,1,0,'железо','красный'),'красный железный боевой топор')]
    if logic:
        faults=[]
        for args,target in tests:
            v=label(*args)
            if v!=target:
                faults.append((args,v,target))
        print(len(tests),'examples',len(faults),'differences',faults[:3])
        count=0
        bad=[]
        for k in list(items.keys())+[(i,-1) for i in range(7)]:
            for a,b in [(m,'') for m in set(met.values())|set(base.values())]+[('кожа',c) for c in col.values()]:
                z=label(*k,0,a,b,30)
                if len(z)>30 or re.search('[a-zA-Z]',z) or not z or z[-1:]==' ':
                    bad.append((k,a,b,z))
                count+=1
        print(len(items),'items',len(met),'metals',len(col),'colors',count,'combinations',len(bad),'issues',bad[:4])
    tags=dict(start='tuneOne',iron='withIron',color='withColor',fabric='withFabric',cuirass='withCuirass',
              bubbly='cuirassLong',bow='withBow',second='eqLeaderTwo',bone='boneBow',wood='woodBow',
              silk='silkHand',yarn='yarnLeg',tree='treeBow')
    errors=[]
    hits=0
    bykey={}
    for fields in split(p/'uniforms.txt'):
        tag,i,c,ty,sub,spec,flag,fam,fname,mt,mg,ci,tint=fields
        if tag not in tags:
            continue
        row=24+3*int(i)
        screen_rows=read(p/(tags[tag]+'.txt')).splitlines()
        x=int(screen_rows[0].split()[0])-121
        s=screen_rows[row+1]
        y=s.find('Ничего не назначено')
        if y<0:
            errors.append((tag,i,'no label'))
            continue
        observed=s[x:y].rstrip()
        if mt=='0':
            mat=met[int(mg)]
        elif mt=='420' and mg=='134':
            mat='древесина карамболы'
        elif mt=='-1':
            mat=base.get(fname,'')
        else:
            errors.append((tag,i,mt,mg))
            continue
        v=label(int(c),int(sub),int(flag),mat,tint,y-x-1)
        if observed!=v:
            errors.append((tag,i,observed,v))
        hits+=1
        bykey[tag,i]=fields[2:]
    print(trial,hits,'screen rows',len(errors),'differences',errors[:4])
    latin=[]
    pages=set()
    for line in read(p/'status.txt').splitlines():
        if line.startswith('ERROR'):
            latin.append(line)
            continue
        if not any(k in line for k in ['dwarfmode/Squads','dwarfmode/AssignUniform','dwarfmode/Info/ADMINISTRATORS']):
            continue
        f=p/(line.split()[0]+'.txt')
        if not f.exists():
            continue
        pages.add(f.stem)
        for t in read(f).splitlines()[1:]:
            if re.search('[A-Za-z]',t):
                latin.append((f.stem,t.strip()[:95]))
    print(len(pages),'pages',len(latin),'english or errors',latin[:5])
    return bykey
if __name__=='__main__':
    fst=None
    for name in sys.argv[1:]:
        data = run(name, fst is None)
        if fst is not None:
            print('settings mismatches',len(set(data)^set(fst))+sum(v!=data[k] for k,v in fst.items() if k in data))
        else:
            fst=data


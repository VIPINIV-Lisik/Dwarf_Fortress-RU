import collections
import re
import sys

from collect_pack import catalog, lines
from common import REP, W, dec, enc, to_tsv, write
from test_grammar import lua_init


def check(trial):
    q=W/'leanqa20701/qa' if trial=='active' else W/'leanqa91/qa' if trial=='fort' else W/'screens'/trial
    stats=collections.Counter()
    errors=[]
    def expect(cond,*info):
        if not cond:
            errors.append(info)
    def snap(k):
        a=lines(q,k)
        w,h=map(int,a[0].split()[:3:2])
        return w,h,[r.ljust(w) for r in a[1:]]
    L,M,G,tr=lua_init()
    skill=tr[b'skill_label']
    known=tr[b'skill_names']
    data=collections.defaultdict(list)
    pages=[]
    for line in lines(q,'heroRaw'):
        if not line:
            continue
        row=line.split('\t')
        if row[1]=='P':
            pages.append(row)
        else:
            data[row[0]].append(row)
    adventure=any(k[0]=='playerOverview' for k in pages)
    if adventure:
        fields=[s.split('\t')[0] for s in lines(q,'skillFlags') if s and not re.match('MODSKILL|UNUSED',s)]
        expect(len(fields)==137 and set(fields)=={dec(k) for k,v in known.items()},'skill names',len(fields))
        for code in fields:
            for rank in range(21):
                for actual in [rank,max(rank-3,0)]:
                    for width in (27,44):
                        s=skill(enc(code),rank,actual,width)
                        if not s:
                            errors.append(('skill',code,rank,actual,width))
                            continue
                        name=dec(s)
                        expect(not re.search('[a-zA-Z]',name) and len(name)<=width,'skill text',code,name)
                        nums=list(map(int,re.findall('[0-9]+',name)))
                        expect((rank==0 and 'азы' in name) or (nums==[rank] if rank==actual else nums==[rank,actual]),'values',code,rank,actual,name)
                        stats['combinations']+=1
        catalog_by_kind=catalog(q)
    def gear(r):
        defn=None
        if r[5] in ['INSTRUMENT','TOOL']:
            group=23 if r[5]=='INSTRUMENT' else 60
            entry=next((x for x in catalog_by_kind[group] if x[4]==r[6]),None)
            if entry and entry[14].startswith('ENT'):
                defn=L.table_from({b'name':enc(entry[11])})
        ru=tr[b'pack_label'](enc(r[10]),None,enc(r[5]),defn)
        return dec(ru) if ru else None
    ids=set()
    gear_ids=set()
    for tag,_,unit,gearpos,skillpos in pages:
        w,h,a=snap(tag)
        rows=data[tag]
        focus=lines(q,tag)[0]
        if 'UNIT/Overview' in focus:
            x,y,g=(w-67,31,'combat') if adventure else (w-97,38,'labor')
            for n,r in enumerate([z for z in rows if z[1]=='U' and z[3]==g][:5]):
                val=skill(enc(r[4]),int(r[5]),int(r[6]),27)
                name=dec(val) if val else ''
                s=a[y+n][x:x+27].rstrip()
                expect(s==name,'overview',tag,n,s,name)
                stats['overview']+=1
        elif 'UNIT/Skills' in focus:
            for y,r in zip(range(20,h-5,3),rows[int(skillpos):]):
                val=skill(enc(r[4]),int(r[5]),int(r[6]),44)
                name=dec(val) if val else ''
                if trial in ('tryAbility3','tryAbility4') and r[4]=='MAKE_MUSIC':
                    assert name.startswith('Музыка — '),name
                    name=name.replace('Музыка — ','Сочинение музыки — ',1)
                s=a[y][w-96:w-52].rstrip()
                expect(s==name,'skill label',tag,r[2],s,name)
                stats['skills']+=1
        elif 'UNIT/Items' in focus:
            for r in rows:
                gear_ids.add(r[4])
            for y,r in zip(range(18,h-6,3),rows[int(gearpos):]):
                depth=int(r[3])
                x=w-89+depth
                s=a[y][x:w-50].rstrip()
                name=gear(r)
                expect(s and not re.search(r'[a-zA-Z]|\.\.\.',s),'gear row',tag,r[2],s)
                if name and len(name)<=38-depth:
                    expect(s==name,'gear',tag,r[2],r[4],s,name)
                if name and len(name)>38-depth:
                    expect(s.split()[1]==name.split()[1] or s.split()[0]==name.split()[0],'abbreviation',s,name)
                loc=a[y+1][x:w-50].strip()
                expect(not re.search('Пристёгнут к|[a-zA-Z]',loc),'position',tag,s,loc)
                ids.add(r[4])
                stats['worn']+=1
        else:
            errors.append(('focus',tag,focus))
    if adventure:
        expect(len(ids)>=20 and ids==gear_ids,'gear ids',len(ids),len(gear_ids))
        expect(stats['overview']>=5 and stats['skills']>=8,'counts')
        stats['distinct']=len(ids)
    print(trial,dict(stats),'failures',len(errors))
    if errors:
        write(REP/('hero-miss-'+trial+'.tsv'),to_tsv(errors))
        for err in errors[:13]:
            print(str(err)[:194])
    return not errors
if __name__=='__main__':
    ok=True
    for trial in sys.argv[1:]:
        ok=check(trial) and ok
    if not ok:
        sys.exit(1)

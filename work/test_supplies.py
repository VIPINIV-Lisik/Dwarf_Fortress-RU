import collections
import re
import sys

from collect_pack import catalog, collected, lines
from common import REP, W, dec, enc, to_tsv, write
from test_adv_ui_gear import comparable_offer
from test_grammar import lua_init


def allchecks(trial):
    q=W/'screens'/trial if trial!='active' else W/'leanqa20701/qa'
    L,M,G,tr=lua_init()
    S=M('supplies')(G)
    B=M('pack')(G)
    data=catalog(q)
    baseline={tuple(t[:3]):t for t in collected(W/'screens/tryBag2')[0]}
    metals={t[9] for t in data[5]}
    stats=collections.Counter()
    errors=[]
    def expect(cond,*info):
        if not cond:
            errors.append(info)
    def label(t):
        values=t[8:15]
        if t[3]=='GOBLET' and t[9] in metals:
            values[-1]='metal'
        v=S[b'supply_label'](int(t[1]),enc(t[3]),*(enc(x) for x in values))
        return dec(v) if v else None
    def pairs(fn):
        return [s.split('\t') for s in lines(q,fn) if s]
    def width(t):
        return int(lines(q,t)[0].split()[0])
    def itempage(t):
        return [v.ljust(198) for v in lines(q,t)[1:]]
    opts,dupes=collected(q)
    expect(not dupes,'Repeated',dupes[:5])
    expect(len(opts)==sum(map(len,data.values())),'Incomplete',len(opts))
    for t in opts:
        stats['offers']+=1
        k,j=map(int,t[1:3])
        o=baseline[tuple(t[:3])]
        expect(t[:10]==o[:10] and t[11]==o[11],'entry or price',k,j,t[:12],o[:12])
        expect(not t[12],'visibility',k,j,t[10:13])
        dest=label(data[k][j])
        expect(comparable_offer(data[k][j],t[10])==(dest or o[10]),'text',k,j,t[10],dest,o[10])
        if t[10]!=o[10]:
            stats['revised']+=1
        if t[10]!=o[10] and re.search('[a-zA-Z]',o[10]):
            stats['translated']+=1
        if len(t[10])>width0:
            stats['wrapped-length']+=1
    # Each step of the reference run advances by 12. On a taller display
    # compare the thirteenth offer with its copy at the top after scrolling.
    for k,entries in data.items():
        for start in range(0,len(entries)-12,12):
            tag='m%d_%d'%(k,start)
            w,h=map(int,lines(q,tag)[0].split()[:3:2])
            a=itempage(tag)
            x=w//2+22
            price=w-21
            def offer_row(panel,y):
                return (' '.join(s[x:price].strip() for s in panel[y-1:y+2] if s[x:price].strip()),
                        panel[y][price:price+10].strip())
            here=offer_row(a,58)
            if h==66:
                expect(here==('',''),'past last row',tag,here)
                stats['empty margins']+=1
            elif h==67:
                following=offer_row(itempage('m%d_%d'%(k,start+12)),22)
                expect(here==following and here[0] and here[1],'page overlap',tag,here,following)
                stats['overlap rows']+=1
            else:
                errors.append(('unexpected height',tag,h))
    expect(stats['overlap rows']+stats['empty margins']==613,'coverage',dict(stats))
    snippets=['мелкие камни с огранкой','крупные камни с огранкой','мешки из раст. ткани']
    sample=' '.join('\n'.join(lines(q,'list'+str(j))).lower() for j in [0,12,24,36,48])
    for s in snippets:
        expect(s in sample,'category',s)
    searches={'fursQ':'filteredOffer'}
    searches.update({p.stem[5:]:p.stem for p in q.glob('offerQ*.txt')})
    pack=pairs('myPacks')
    history={t[0]:t for t in pack if t[1]=='P'}
    filtered={}
    for tag,fn in searches.items():
        state=history[tag]
        current=int(state[3])
        shown=[r for r in pairs(fn) if r[7]=='1']
        filtered[tag]=[r[:7] for r in shown]
        stats['searches']+=1
        if tag=='Qnone':
            expect(not shown,'nonempty')
            continue
        if tag=='Qall':
            expect(len(shown)==len(opts),'did not restore')
        expect(bool(shown),'no results',tag)
        panel=itempage(tag)
        w=width(tag)
        subset=[r for r in shown if int(r[1])==current]
        visible=12 if int(lines(q,tag)[0].split()[2])==66 else 13
        price=w-(21 if len(subset)>visible else 19)
        for i,t in enumerate(subset[:visible]):
            pos=i*3+22
            name=' '.join(r[w//2+22:price].strip() for r in panel[pos-1:pos+2] if r[w//2+22:price].strip())
            target=label(t)
            amount=panel[pos][price:price+10].strip()
            expect(not re.search('[a-zA-Z]',name) and name and '...' not in name,'mixed search',tag,pos,name)
            if target:
                expect(name==target,'search text',tag,pos,name,target)
            expect(amount==baseline[tuple(t[:3])][11],'search price',tag,pos,amount)
            stats['search-rows']+=1
    expect(filtered['Qsilk']==filtered['Qyolk'],'ё mismatch')
    expect(len(filtered['Qkeys'])==189 and len(filtered['Qegg'])==23,'search count')
    for tag,initial in [('furBuy','fursQ'),('eggBuy','Qegg')]:
        choice=filtered[initial][0]
        before={r[9] for r in pack if r[0]==tag+'Before' and r[1]=='I'}
        new=[r for r in pack if r[0]==tag+'After' and r[1]=='I' and r[9] not in before]
        expect(len(new)==1 and new[0][5:9]==choice[3:7],'buy',choice,new)
        stats['purchases']+=1
    for tag,t in history.items():
        if tag=='initial':
            path='gear1'
        elif (q/(tag+'.txt')).is_file():
            path=tag
        else:
            continue
        table=lines(q,path)
        w,h=map(int,table[0].split()[:3:2])
        y=18-int(t[4])
        group=collections.defaultdict(list)
        for r in pack:
            if r[0]==tag and r[1]=='I':
                group[int(r[3])].append(r)
        panel=itempage(path)
        for k,rw in sorted(group.items()):
            y+=2
            if rw[0][10]=='0':
                continue
            for r in rw:
                pos=y+1
                y+=3
                if pos<18 or pos>(56 if h==66 else 59):
                    continue
                price=w//2-42
                title=' '.join(s[7:price].strip() for s in panel[pos-1:min(pos+2,h-7)] if s[7:price].strip())
                if pos==h-8:
                    pairs_of_buttons = (('Улучшить качество','Ухудшить качество'),
                                        ('Повысить качество','Снизить качество'))
                    expect(any(a in panel[h-7] and b in panel[h-7] for a,b in pairs_of_buttons),'buttons',path)
                cost=panel[pos][price:price+10].strip()
                expect(re.match('^[0-9]+ очк',cost),'missing cost',path,k,pos,cost)
                expect(title and '...' not in title and not re.search('[a-zA-Z]',title),'left',path,pos,title)
                defn=None
                if r[5] in ['INSTRUMENT','TOOL']:
                    rec=next((x for x in data[k] if x[4]==r[6]),None)
                    if rec and rec[14].startswith('ENT'):
                        defn=L.table_from({b'name':enc(rec[11])})
                label0=B[b'pack_label'](enc(r[11]),enc(r[12]),enc(r[5]),defn)
                if label0:
                    expect(title==dec(label0),'left text',path,pos,title,dec(label0))
                stats['owned-rows']+=1
    print(trial,dict(stats),'failures',len(errors))
    if errors:
        write(REP/('supply-miss-'+trial+'.tsv'),to_tsv(errors))
        for err in errors[:9]:
            print(str(err)[:224])
    return not errors
if __name__=='__main__':
    ok=True
    for t in sys.argv[1:]:
        q=W/'screens'/t if t!='active' else W/'leanqa20701/qa'
        width0=int(lines(q,'gear1')[0].split()[0])//2-44
        ok=allchecks(t) and ok
    if not ok:
        sys.exit(1)

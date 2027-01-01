import collections
import re
import sys

from common import dec, enc
from evidence import Evidence
from test_grammar import lua_init

# Each of the two historical catalogues contains one renamed plant growth.
# Verify the current caption and its layout separately from the captured row.
ARCHIVED_GROWTH={
    'playCargo110S':('PLANT_MAT:ONION:BULB','лук','репчатый лук'),
    'playCargo110W':('PLANT_MAT:ELEPHANT-HEAD_AMARANTH:LEAF',
                     'листья слоновьего амаранта','листья трёхцветного амаранта'),
}

def split(s):
    # Male and female symbols in item descriptions use codes 11 and 12,
    # neither of which terminates a DF line.
    return [line.split('\t') for line in s.split('\n') if line]

def check(tag,tr):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    goods=split(t.raw('outpostGoods'))
    metals={r[9] for r in goods if r[1]=='5'}
    cat=collections.defaultdict(list)
    for r in goods:
        k,i=map(int,r[1:3])
        ok(len(r)==15 and i==len(cat[k]),'index',k,i)
        cat[k].append(r)
    def label(r,sex):
        v=r[8:15]
        if r[3]=='GOBLET' and r[9] in metals:
            v[-1]='metal'
        result=tr[b'outfit_name'](int(r[1]),enc(r[3]),*(enc(k) for k in v),int(r[4]),int(sex),tr[b'supply_label'])
        return dec(result) if result else ''
    def fit(s,centre,outer):
        parts=tr[b'outfit_lines'](enc(s),centre,outer,True,True)
        return tuple(dec(x) for x in parts) if parts else ()
    def capture(name):
        tabs={}
        scrolls=collections.Counter()
        for row in split(t.raw(name)):
            if row[0]=='P':
                _,k,start,n,width,height=map_or_str(row)
                ok(n==len(cat[k]) and start<=n-1,'range',name,k,start,n)
                scrolls[k]+=1
                cursor=start
                continue
            key=(k,cursor)
            ok(len(row)==14 and row[1:8]==cat[k][cursor][1:8],'identity',name,key,row[:8],cat[k][cursor][:8])
            ok(re.fullmatch(r'\d+ очк\.',row[12]),'price',name,key,row[12])
            ok(tabs.setdefault(key,row)==row,'unstable',name,key)
            cursor+=1
        stats[name+' pages']=sum(scrolls.values())
        return tabs
    def map_or_str(row):
        return [row[0],*map(int,row[1:])]
    native=capture('defaults')
    rendered=capture('shown')
    ok(native.keys()==rendered.keys(),'row set',len(native),len(rendered))
    w,h,_=t.snap('equipFirst')
    translated={}
    for (k,i),row in rendered.items():
        src=native[k,i]
        ok(src[:9]==row[:9] and src[12:]==row[12:],'price or controls',k,i,src[12:],row[12:])
        r=cat[k][i]
        word=label(r,row[8])
        x=w//2+37
        cost=w-(25 if len(cat[k])>(h-24)//3+1 else 23)
        output=fit(word,cost-x-1,cost+8-x)
        if tag in ARCHIVED_GROWTH and (k,i)==(33,8):
            material,old,new=ARCHIVED_GROWTH[tag]
            ok(r[3]=='PLANT_GROWTH' and r[9]==material,'growth ID',r)
            ok(word==new and output==('',new,''),'updated growth',word,output)
            word=old
            output=fit(word,cost-x-1,cost+8-x)
            stats['renamed growth']+=1
        ok(bool(word) and output==tuple(row[9:12]),'label',k,i,word,row[9:12],output)
        full=' '.join(s for s in row[9:12] if s)
        base=' '.join(s for s in src[9:12] if s)
        ok(not re.search(r'[a-zA-Z]|\.\.\.',full) and full,'raw',k,i,full)
        ok(len(row[10])<cost-x and max(len(row[9]),len(row[11]))<cost+9-x,'spacing',k,i,full)
        if re.search('[a-zA-Z]',base):
            stats['latin removed']+=1
        if full!=base:
            stats['changed']+=1
        if row[9] or row[11]:
            stats['wrapped']+=1
        translated[k,i]=word
    stats['catalog']=len(goods)
    stats['rows']=len(translated)
    if tag in ARCHIVED_GROWTH:
        ok(stats['renamed growth']==1,'missing archived growth')
    ok(len(goods)==len(translated)>7000,'coverage',len(goods),len(translated))
    search=collections.defaultdict(list)
    pages={}
    for r in split(t.raw('outMatches')):
        if r[1]=='M':
            search[r[0]].append(tuple(map(int,r[2:])))
        elif r[1]=='P':
            pages[r[0]]=(int(r[2]),int(r[3]),r[4])
    ok(search['request2']==search['request3'] and search['request2'],'ё/е')
    ok(not search['request9'] and len(search['request10'])==len(goods),'empty / reset')
    ok(len(search['request5'])>0 and all('боевые топоры' in translated[k,i] for k,i in search['request5']),'axe')
    for key,(k,start,query) in pages.items():
        w,h,a=t.snap(key)
        stats['searches']+=1
        found=search[key]
        if query and key!='request9':
            ok(found,'missing matches',key,query)
        if key=='request9':
            ok(not any(row[w//2+37:].strip() for row in a[11:56]),'results on miss')
        if found:
            ok(k==found[0][0],'focus',key,k,found[0])
        ok(query in a[9],'input',key,query,a[9])
        x=w//2+37
        ids=[j for a1,j in found if a1==k]
        count=(h-24)//3+1
        cost=w-(25 if len(ids)>count else 23)
        for pos,i in enumerate(ids[start:start+count]):
            y=12+3*pos
            actual=(a[y-1][x:cost+9].rstrip(),a[y][x:cost].rstrip(),a[y+1][x:cost+9].rstrip())
            price=a[y][cost:cost+9].strip()
            ok(price==native[k,i][12],'filter price',key,i,price)
            ok(fit(translated[k,i],cost-x-1,cost+8-x)==actual,'filtered',key,i,actual,translated[k,i])
            stats['found visible']+=1
    packs=collections.defaultdict(list)
    marks={}
    for r in split(t.raw('teamPack')):
        if r[1]=='P':
            marks[r[0]]=r
        elif r[1]=='I':
            packs[r[0]].append(r)
    def money(k):
        return int(marks[k][2])
    def ids(k):
        return {r[9] for r in packs[k]}
    before=ids('equipFirst')
    ok(len(before)>12 and money('equipFirst')==384,'initial')
    for i in range(3):
        prefix='target'+str(i)
        left,right,end=[prefix+s for s in ('Before','After','End')]
        k,j=search[left][0]
        p=int(native[k,j][12].split()[0])
        delta=[r for r in packs[right] if r[9] not in ids(left)]
        ok(len(delta)==1 and delta[0][5:9]==cat[k][j][3:7],'buy',prefix,delta)
        ok(ids(left)==ids(end)==before and money(left)==money(end)==384 and money(right)+p==384,'return',prefix,p)
        stats['search purchases']+=1
    for i,num in enumerate([1,2,1,0]):
        key='pickBag'+str(i)
        extra=[r for r in packs[key] if r[9] not in before]
        ok(len(extra)==bool(num) and money(key)==384-num*int(native[0,0][12].split()[0]),'price',key)
        if extra:
            ok(extra[0][5:9]==cat[0][0][3:7],'item',key)
    ok(ids('cleanList')==before and money('cleanList')==384,'end')
    checked=set()
    variations={}
    for key,meta in marks.items():
        if key not in ('equipFirst','cleanList','teamBack') and not key.startswith(('pickBag','remaining','target','carry')):
            continue
        w,h,a=t.snap(key)
        pos=8-int(meta[4])
        lists=collections.defaultdict(list)
        for row in packs[key]:
            lists[int(row[3])].append(row)
        for k,items in sorted(lists.items()):
            pos+=2
            if items[0][10]=='0':
                continue
            for r in items:
                y=pos+1
                pos+=3
                # The scrolling pane has a whole number of 3-line slots.
                # 160x66 and 192x67 both end at row 55.
                last=7+3*((h-18)//3)
                if y<8 or y>last:
                    if last<y<=h-11:
                        ok('очк.' not in a[y][14:w//2-10],'unexpected clipped item',key,y)
                    continue
                cost=w//2-35
                if not a[y][cost].isdigit() and a[y][cost+2].isdigit():
                    cost+=2
                amount=a[y][cost:cost+9].strip()
                title=' '.join(s for s in [a[row_index][14:cost if row_index==y else cost+9].strip()
                                             for row_index in range(max(y-1,8),min(y+1,h-11)+1)] if s)
                ok(re.fullmatch(r'\d+ очк\.',amount),'chosen price',key,y,r[9],amount)
                ok(title and not re.search(r'[a-zA-Z]|\.\.\.',title),'chosen title',key,y,r[9],title)
                count=re.search(r' \[(\d+)\]$',r[11])
                if count:
                    ok(title.endswith(count[0]),'quantity',key,y,r[11],title)
                kind,st,mt,mi=r[5:9]
                keyid=(k,kind,st,mt,mi)
                val=next((x for x in cat[k] if x[3:7]==r[5:9]),None)
                if val:
                    expected=native[k,int(val[2])][12]
                    ok(expected==amount,'chosen cost',key,y,keyid,amount,expected)
                stable=(r[9],r[11])
                ok(variations.setdefault(stable,(title,amount))==(title,amount),'changed after scroll',key,title,variations[stable])
                checked.add(r[9])
                stats['chosen rows']+=1
    ok(before<=checked,'uncaptured',before-checked)
    stats['chosen items']=len(checked)
    return t.result('fortress-kit')

if __name__=='__main__':
    _,_,_,tr=lua_init()
    assert all([check(tag,tr) for tag in sys.argv[1:]])

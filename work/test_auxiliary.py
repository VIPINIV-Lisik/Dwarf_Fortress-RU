import collections
import re
import sys

from collect_pack import lines
from common import W, dec, enc
from test_grammar import lua_init


def check(trial):
    q=W/'screens'/trial if trial!='active' else W/'leanqa20701/qa'
    stats=collections.Counter()
    errors=[]
    def expect(cond,*info):
        if not cond:
            errors.append(info)
    def snap(k):
        a=lines(q,k)
        w,h=map(int,a[0].split()[:3:2])
        return w,h,[r.ljust(w) for r in a[1:]]
    panels={}
    rows=collections.defaultdict(list)
    for x in lines(q,'auxRows'):
        if not x:
            continue
        r=x.split('\t')
        if r[1]=='P':
            panels[r[0]]=r
        elif r[1]=='I':
            rows[r[0]].append(r)
    commands=dict(INV_PUTIN='положить',INV_WEAR='надеть',INV_EATDRINK='съесть или выпить',INV_REMOVE='снять',INV_DROP='выбросить',THROW='бросить')
    m={}
    for kk,verb in commands.items():
        k='listing'+kk
        if k not in panels:
            errors.append(('missing',kk))
            continue
        obj=panels[k]
        w,h,a=snap(k)
        left=w//2-44
        pos,count=map(int,obj[3:5])
        visible=min((h-32)//3,count)
        first=h-8-3*visible
        header=a[first][left:left+82].strip()
        expect(a[first][left+82:left+88]=='Готово','header',k,header)
        expect(header=='Что вы хотите '+verb+'?','prompt',k,header)
        stats['lists']+=1
        for i,r in enumerate(rows[k][pos:pos+visible]):
            y=first+3*(i+1)
            off=left+6+int(r[4])
            v=a[y][off:off+2]
            text=a[y][off+2:left+84].strip()
            expect(v==chr(ord('a')+i)+' ','key',k,r[2],v,text)
            expect(text and not re.search(r'[a-zA-Z]|\.\.\.',text),'language',k,r[2],text)
            expect(text==m.setdefault(r[9],text),'identity',r[9],m[r[9]],text)
            stats['items']+=1
    w,h,a=snap('whereFirst')
    text='\n'.join(a)
    L,M,G,tr=lua_init()
    obj=m[rows['listingINV_PUTIN'][0][9]]
    first=dec(tr[b'inventory_acc'](enc(obj)))
    for s in ['Куда положить '+first+'?','Убрать в рюкзак из кожи ','Убрать в кубок из зелёного стекла']:
        expect(s in text,'target',s)
    w,h,a=snap('everythingSaid')
    text=' '.join(' '.join(r[left-5:left+91].split()) for r in a[h//2:])
    for r in [v for v in lines(q,'lastAnnounce') if v][-3:]:
        if not r:
            continue
        s=r.split('\t')[-1]
        expect(s in text and not re.search('[a-zA-Z]',s),'message',s)
        stats['messages']+=1
    expect(stats['messages']==3,'count')
    w,h,a=snap('advFull')
    if trial!='tryBag8':
        for y in range(1,10):
            token=a[y][3:6].strip()
            if token:
                expect(re.fullmatch('[СВЮЗ]{1,3}',token),'compass',y,token)
            if token:
                stats['bearings']+=1
    print(trial,dict(stats),'failures',len(errors))
    for err in errors[:9]:
        print(str(err)[:180])
    return not errors
if __name__=='__main__':
    ok=True
    for trial in sys.argv[1:]:
        ok=check(trial) and ok
    if not ok:
        sys.exit(1)

import collections
import re
import sys

from collect_pack import catalog, lines
from common import REP, W, dec, enc, to_tsv, write
from test_grammar import lua_init


def check(trial):
    q=W/'screens'/trial if trial!='active' else W/'leanqa20701/qa'
    L,M,G,tr=lua_init()
    for mod in ('supplies','pack','coins','inventory'):
        for k,f in M(mod)(G).items():
            tr[k]=f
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
    for x in lines(q,'invRaw'):
        if not x:
            continue
        r=x.split('\t')
        if r[1]=='P':
            panels[r[0]]=r
        elif r[1]=='I':
            rows[r[0]].append(r)
    original=rows['inventory0']
    entries=catalog(q)
    def name(r):
        defn=None
        if r[5] in ['INSTRUMENT','TOOL']:
            group=23 if r[5]=='INSTRUMENT' else 60
            entry=next((x for x in entries[group] if x[4]==r[6]),None)
            if entry and entry[14].startswith('ENT'):
                defn=L.table_from({b'name':enc(entry[11])})
        ru=tr[b'pack_label'](enc(r[11]),None,enc(r[5]),defn)
        return dec(ru) if ru else None
    names=[name(r) for r in original]
    for k,obj in panels.items():
        if int(obj[2])==9 and not re.fullmatch('actInv[0-9]+',k):
            continue
        w,h,a=snap(k)
        left=w//2-44
        pos,count=map(int,obj[3:5])
        visible=min((h-32)//3,count)
        first=h-8-3*visible
        header=a[first][left:left+82].strip()
        expect(a[first][left+82:left+88]=='Готово','header',k,header)
        expect(not re.search('[a-zA-Z]',header),'header language',k,header)
        if int(obj[2])==0:
            expect([r[2:] for r in rows[k]]==[r[2:] for r in original],'inventory order',k)
        if int(obj[2])==9:
            selected=int(k[6:])
            expect(rows[k][0][9]==original[selected][9],'wrong selected',k)
            if names[selected]:
                expect(names[selected] in header or names[selected] in header[:1].lower()+header[1:],'action name',k,header,names[selected])
        for i,r in enumerate(rows[k][pos:pos+visible]):
            y=first+3*(i+1)
            off=left+6+int(r[4])
            v=a[y][off:off+2]
            text=a[y][off+2:left+84].strip()
            expect(v==chr(ord('a')+i)+' ','key',k,r[2],v,text)
            expect(text and not re.search(r'[a-zA-Z]|\.\.\.',text),'language',k,r[2],text)
            if int(obj[2])==0:
                expected=names[i+pos]
                if expected:
                    expect(text==expected,'label',k,r[2],text,expected)
                stats['items']+=1
            if int(obj[2])==9:
                if i==0:
                    expect(text.startswith('Осмотреть '),'action',k,text)
                    if names[selected]:
                        aimed='Осмотреть '+dec(tr[b'inventory_acc'](enc(names[selected])))
                        expect(text==aimed,'accusative',k,text,aimed)
                stats['actions']+=1
    for i,r in enumerate(original):
        name='cardInv'+str(i)
        if not (q/(name+'.txt')).is_file():
            errors.append(('card missing',name))
            continue
        w,h,a=snap(name)
        expect('ViewSheets/ITEM' in lines(q,name)[0],'focus',name)
        title=a[5][w-91:w-51].strip() or a[6][w-91:w-51].strip()
        if names[i] and len(names[i])<=38:
            expect(names[i]==title,'item card',i,names[i],title)
        if int(r[10])>1:
            expect(title.endswith(' ['+r[10]+']'),'stack count',i,title,r[10])
            stats['stack counts']+=1
        if names[i] and len(names[i])>38 and names[i].startswith('приготовленн'):
            compact=names[i].replace('приготовленн','готов',1)
            if len(compact)<=38:
                expect(title==compact,'compact label',title,compact)
        for y in range(5,24):
            text=a[y][w-96:w-16].strip()
            expect(not re.search('[A-Za-z]',text),'mixed card',i,y,text)
        weight=a[7][w-91:w-61].strip()
        expect(re.fullmatch(r'Вес: <?[0-9]+(?:[.,][0-9]+)?',weight),'weight',i,weight)
        oldtrial='tryBag8' if w==192 else 'tryBag7'
        saved=W/'screens'/oldtrial
        if not i:
            raw_items=[s.split('\t') for s in lines(saved,'invRaw') if s.startswith('inventory0\tI\t')]
        if raw_items[i][5:9]==r[5:9] and raw_items[i][10:]==r[10:] and r[5]!='BACKPACK':
            oldweight=lines(saved,name)[8][w-91:w-61].strip()
            expect(oldweight==weight+'т','weight value',i,weight,oldweight)
            stats['numbers compared']+=1
        stats['weights']+=1
        # The contents list shows only immediate children, even when the
        # inventory tree also lists their contents (e.g. water in a flask).
        children=[]
        for j in range(i+1,len(original)):
            depth=int(original[j][4])-int(r[4])
            if depth<=0:
                break
            if depth==1:
                children.append(j)
        if children:
            stats['containers']+=1
            for n,j in enumerate(children):
                y=24+3*n
                item=' '.join(s[w-91:w-55].strip() for s in a[y:y+2] if s[w-91:w-55].strip())
                expect(item and item==names[j],'contained item',i,j,item,names[j])
                expect(not re.search(r'[a-zA-Z]|\.\.\.',item),'mixed contents',i,j,item)
                stats['contents']+=1
                if a[y+1][w-91:w-55].strip():
                    stats['multiline']+=1
        source=next((v.split('\t',1)[1] for v in lines(q,'cardFields'+str(i)) if v.startswith('raw_description\t')),'')
        desc=tr[b'item_desc'](enc(source))
        if desc:
            ru=dec(desc)
            expect(not re.search('[A-Za-z]',ru),'mixed description',i,ru)
            expect(sorted(re.findall(r'\d+',source))==sorted(re.findall(r'\d+',ru)) or r[5] in ('INSTRUMENT','COIN'),'numbers',i,source,ru)
        stats['cards']+=1
    expect(stats['weights']==len(original) and stats['numbers compared']>=10,'weight count',dict(stats))
    expect(stats['containers']>=2 and stats['contents']==sum(int(r[4])>0 for r in original),'missing children',dict(stats))
    expect(stats['multiline']==sum(bool(n) and len(n)>35 and int(r[4])>0 for n,r in zip(names,original)),'line breaks')
    expect('afterInspections' in panels and len(original)==int(panels['inventory0'][4]),'incomplete')
    print(trial,dict(stats),'failures',len(errors))
    if errors:
        write(REP/('backpack-miss-'+trial+'.tsv'),to_tsv(errors))
        for err in errors[:11]:
            print(str(err)[:219])
    return not errors
def card_names():
    L,M,G,tr=lua_init()
    # Use the same shortening function the overlay passes to item sheets.
    code=(W/'adaptation/ru-view.lua').read_text('utf8')
    fn=code[code.index('local function compact_title('):code.index('local function item_label(')]
    short=L.execute(enc(fn+'return compact_title'))
    def label(s):
        return dec(tr[b'item_card_label'](enc(s),38,short))
    assert label('готовые сердца большой крысы [5]')=='готовые сердца большой крысы [5]'
    assert label('приготовленные сердца большой крысы [5]')=='готовые сердца большой крысы [5]'
    assert label('приготовленные селезёнки снежной козы [5]')=='готовые селезёнки снежной козы [5]'
    count=0
    for raw,full in [('приготовленный большая крыса сердца','приготовленные сердца большой крысы'),
                     ('приготовленный снежная коза селезёнки','приготовленные селезёнки снежной козы'),
                     ('приготовленный большая крыса поджелудочная железа','приготовленные поджелудочные железы большой крысы'),
                     ('рубленый большая крыса поджелудочные железы','рубленые поджелудочные железы большой крысы')]:
        for n in (2,3,5,11,101,999,10000):
            tail=f' [{n}]'
            result=dec(tr[b'pack_label'](enc(raw+tail),None,b'MEAT',None))
            assert result==full+tail,result
            title=label(result)
            assert len(title)<=38 and title.endswith(tail),title
            parts=tr[b'pack_fit'](enc(result),35)
            lines=[dec(v) for v in parts] if isinstance(parts,tuple) else [dec(parts)]
            assert ' '.join(lines)==result and all(len(v)<=35 for v in lines),lines
            count+=1
    print('Long food titles and exact stack counts:',count)
if __name__=='__main__':
    card_names()
    ok=True
    for trial in sys.argv[1:]:
        ok=check(trial) and ok
    if not ok:
        sys.exit(1)

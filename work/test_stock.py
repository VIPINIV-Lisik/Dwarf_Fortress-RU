import collections
import re
import sys

from common import REP, W, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def split(p,n):
    for line in read(p).split('\n'):
        if not line:
            continue
        row=line.split('\t')
        assert len(row)==n,(p,row)
        yield row
def sample(trial):
    base=W/'screens'/trial
    if not (base/'cSpecKinds.txt').exists():
        base=W/trial/'qa'
    kinds={}
    types={}
    sizes={}
    for tag,i,m,j,name,n,on in split(base/'cSpecKinds.txt',7):
        kinds[tag]=name
        types[tag]=(i,m,j)
        sizes[tag]=int(n)
    data=collections.defaultdict(list)
    for tag,i,raw,simple,on in split(base/'cSpec.txt',5):
        if tag not in kinds:
            continue
        assert int(i)==len(data[tag])
        data[tag].append((raw,simple,on))
    return base,kinds,types,sizes,data
def test(reference,compare=None,strict=False):
    p,keys,types,sizes,data=sample(reference)
    L,m,G,tr=lua_init()
    for raw,expected_name in [('Приготовленный глаз','Обработанный глаз'),
                              ('Приготовленный глиптодон глаз','Обработанный глаз глиптодона'),
                              ('Рубленый печень','Рубленая печень')]:
        def display(s):
            return dec(tr[b'stock_label'](b'FoodMeat',enc(s)) or enc(s))
        assert display(raw)==expected_name and display(expected_name)==expected_name,(raw,display(raw))
    for kind in (b'FurnitureType',b'RefuseItems'):
        for raw in ('Тракционный столes','Вытяжной столes','Вытяжной столы'):
            assert tr[b'stock_label'](kind,enc(raw))==enc('Вытяжные столы'),(kind,raw)
    expected=collections.defaultdict(list)
    faults=collections.Counter()
    processed=[]
    for tag,group in data.items():
        name=keys[tag]
        assert len(group)==sizes[tag],tag
        for raw,simple,on in group:
            y=tr[b'stock_label'](enc(name),enc(raw))
            ru=dec(y) if y else raw
            show=dec(tr[b'stock_short'](enc(ru))) if ru!=raw else ru
            second=tr[b'stock_label'](enc(name),enc(show))
            if second and dec(second)!=show:
                faults['not idempotent']+=1
            expected[tag].append((show,simple if ru==raw else ru.lower().replace('ё','е'),on))
            if len(show)>44:
                faults['long']+=1
            if re.search('[a-zA-Z]',ru):
                faults['latin']+=1
            if re.search(r'\b([а-яё]+) \1\b',ru.lower()):
                faults['double']+=1
            if not ru:
                faults['empty']+=1
            processed.append((tag,name,raw,ru))
    write(REP/'stock-catalog.tsv',to_tsv(processed))
    print(len(keys),'sublists',len(set(i for i,_,_ in types.values())),'groups',len(processed),'options',sum(r!=s for _,_,r,s in processed),'adapted',faults)
    if not compare:
        return
    q,k2,t2,z2,d2=sample(compare)
    if compare=='tryRelicsRU3':
        # The 1.1 recording predates the expanded equipment and food labels.
        old={'Штаны, юбки и поножи':'Штаны и юбки','Головные уборы и шлемы':'Головные уборы',
             'Обувь и носки':'Обувь','Перчатки, варежки и рукавицы':'Перчатки','Разделанная рыба':'Рыба'}
        changed=0
        for tag in ('c6s0','c12s0'):
            for i,(name,search,on) in enumerate(expected[tag]):
                if name in old:
                    assert search==name.lower()
                    expected[tag][i]=(old[name],old[name].lower(),on)
                    changed+=1
        assert changed==9,changed
    count=0
    misses=[]
    input_count=0
    for tag,group in d2.items():
        exp=expected[tag]
        if len(group)!=len(exp) or t2[tag]!=types[tag]:
            faults['shape']+=1
            print('size',tag,len(exp),len(group),types[tag],t2[tag])
        for i,(real,ref) in enumerate(zip(group,exp)):
            input_count+=1
            if real!=ref:
                misses.append((tag,i,ref[0],real[0],ref[1],real[1]))
                if real[0]!=ref[0]:
                    faults['wrong name']+=1
                if real[1]!=ref[1]:
                    faults['wrong filter']+=1
                if real[2]!=ref[2]:
                    faults['flag']+=1
            else:
                count+=1
    print(compare,len(k2),'sublists',count,'of',input_count,'exact',faults)
    write(REP/'stock-diff.tsv',to_tsv(misses))
    actual=[]
    for tag in k2:
        file=q/(tag+'.txt' if not tag.endswith('x') else ('cm'+tag[1:-1]+'.txt'))
        if not file.exists():
            continue
        for i,line in enumerate(read(file).split('\n')[11:59:3]):
            shown=line[80:137].strip()
            if not shown:
                continue
            ref=expected[tag][i][0] if i<len(expected[tag]) else ''
            display=re.sub('[\x0b\x0c]',' ',ref).strip()
            if shown!=display:
                actual.append((tag,i,display,shown))
            if re.search('[A-Za-z]',shown):
                faults['screen-latin']+=1
    write(REP/'stock-screen.tsv',to_tsv(actual))
    print('screen differences',len(actual),'latin',faults['screen-latin'])
    print('label examples',misses[:2],actual[:2])
    if strict:
        # --verify-stock records changes to the strings alongside the
        # number of unchanged flags and the number of valid pointers.
        checks=[row.split() for row in read(q/'stderr.log').split('\n') if row.startswith('RUQA stock ')]
        assert checks and all(len(r)==7 and r[-1]==r[-2]==r[-3] for r in checks)
        assert sum(int(r[-3]) for r in checks)>=sum(a!=b for _,_,a,b in processed)
        assert len(k2)==len(keys)==94 and count==input_count==29181
        assert not misses and not actual and not any(faults.values()),faults
        print('Flag and pointer checks',len(checks))
if __name__=='__main__':
    if len(sys.argv)==3:
        test(sys.argv[1],sys.argv[2],strict=True)
    else:
        test('tryPile1',sys.argv[1] if len(sys.argv)>1 else None)

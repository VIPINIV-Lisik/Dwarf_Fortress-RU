import collections
import re
import sys

from common import REP, W, read, to_tsv, write


def lines(q,n):return read(q/(n+'.txt')).split('\n')
def catalog(q):
    items=collections.defaultdict(list)
    for s in lines(q,'offers'):
        if not s:
            continue
        row=s.split('\t')
        items[int(row[1])].append(row)
    return items
def collected(q,prefix='m'):
    labels=[]
    seen={}
    dupes=[]
    for k,entries in sorted(catalog(q).items()):
        for start in range(0,len(entries),12):
            tag=prefix+str(k)+'_'+str(start)
            if not (q/(tag+'.txt')).exists():
                continue
            u=lines(q,tag)
            w,h=map(int,u[0].split()[:3:2])
            x=w//2+22
            price=w-(19 if len(entries)<=12 else 21)
            a=[s.ljust(w) for s in u[1:]]
            page=tuple(s[x:price+7] for s in a[21:57])
            if page in seen:
                dupes.append((tag,seen[page]))
            seen[page]=tag
            for i,t in enumerate(entries[start:start+12]):
                y=22+i*3
                name=' '.join(s[x:price].rstrip() for s in a[y-1:y+2] if s[x:price].strip())
                cost=a[y][price:price+10].strip()
                end=max(len(s[x:price].rstrip()) for s in a[y-1:y+2])
                flags=[]
                if end>=price-x:
                    flags.append('max')
                if '...' in name:
                    flags.append('short')
                if not name or not re.match('^[0-9]+ очк',cost):
                    flags.append('miss')
                if re.search(r'[a-zA-Z]',name):
                    flags.append('eng')
                labels.append(t[:10]+[name,cost,','.join(flags)]+t[10:])
    return labels,dupes
def main():
    q=W/'screens'/sys.argv[1] if sys.argv[1]!='active' else W/'leanqa20701/qa'
    rows,dupes=collected(q,sys.argv[2] if len(sys.argv)>2 else 'm')
    flag=collections.Counter()
    for r in rows:
        if r[12]:
            flag.update([r[1]+':'+r[12]])
    print('Captured',len(rows),'pages repeated',len(dupes),dupes[:6],flag)
    write(REP/('pack-'+sys.argv[1]+'.tsv'),to_tsv(rows))
    examples=collections.defaultdict(list)
    for t in rows:
        if t[12]:
            examples[(t[1],t[12])].append(t[10])
    for key,v in examples.items():
        print(*key,'/'.join(v[:3])[:138])
if __name__=='__main__':
    main()

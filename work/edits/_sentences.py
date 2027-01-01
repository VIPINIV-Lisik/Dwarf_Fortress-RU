import collections

from common import BASE, rows


def clauses(t,domain,text):
    source=[r for r in rows('phrases',BASE) if r[:2]==['D',domain]]
    cur=collections.defaultdict(list)
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D',domain]:
            cur[r[2]].append(r)
    done=set()
    for line in text.splitlines():
        if not line.strip():
            continue
        pos,words=line.split(' ',1)
        vals=words.split('/')
        start=int(pos)
        for j,s in enumerate(vals,start):
            if s=='-':
                continue
            k=source[j][2]
            assert j not in done and s and s==s.strip() and cur[k], (domain,j,s)
            done.add(j)
            for x in {k,k.replace('{refl}','себя'),k.replace('from {obj}','from себя')}:
                for r in cur[x]:
                    t.change(r,3,s,'D/'+domain,x)
    t.meta['reviewed_'+domain]=len(done)


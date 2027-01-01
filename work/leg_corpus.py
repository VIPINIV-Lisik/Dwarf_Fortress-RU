import collections
import itertools
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from history_rows import glob_pages, write_rows


class Paragraph:
    def __init__(self,bag):
        self.bag=bag
        self.links=collections.Counter()
        self.mapped=[]
        self.full=[]
        for (ref,typ,lid),group in itertools.groupby(bag,lambda p:p[5:8]):
            text=' '.join(s[-1] for s in group)
            self.full.append(text)
            if ref!='-1':
                self.links[(typ,lid)]+=1
                self.mapped.append('{'+typ+'}')
            else:
                self.mapped.append(text)
        self.text=' '.join(self.full)
        self.raw=' '.join(self.mapped)
        self.key=re.sub(r'^In (?:the [^,]*? of )?\d+, ?', '',self.raw)
        self.key=re.sub(r'\d+','N',self.key)
        self.key=re.sub(r'[^a-zA-Z0-9{ }]+(?=[^a-zA-Z]|$)','*',self.key)
        self.key=re.sub(r'(\*\s*)+','* ',self.key).strip()
    def __str__(self):return self.text
class Page:
    def __init__(self,p):
        # The font uses CP437 positions 11 and 12 for male and female.
        # Convert them for the UTF-8 test report before splitting on LF.
        lines=read(p).replace('\x0b','♂').replace('\x0c','♀').split('\n')
        self.title=lines[0] if lines else ''
        self.paras=[]
        a=[]
        self.n=0
        self.slots=0
        self.file=p
        for line in lines[1:]:
            tag=line.split('\t',8)
            if len(tag)<9:
                continue
            self.slots+=1
            if tag[2]=='1' or tag[3]=='1':
                if a:
                    self.paras.append(Paragraph(a))
                    a=[]
            if tag[-1]:
                a.append(tag)
                self.n+=1
        if a:
            self.paras.append(Paragraph(a))
def files(trial,folder=None):
    for p in sorted(glob_pages(folder or W/'screens'/trial),key=lambda path:path.name):
        yield p.stem,Page(p)
def verify(trial,plain=None,visit=None):
    # A long history can contain millions of phrases. Write rows as they are
    # checked so that the source, translations and TSV need not coexist in RAM.
    dest=REP/trial
    dest.mkdir(parents=True,exist_ok=True)
    with write_rows(dest) as stream:
        return _verify(trial,W/'screens'/plain if plain else None,visit,stream)

def _verify(trial,plain,visit,stream):
    # Large generated worlds have thousands of entries. Keep reference
    # paths, not all the words and links for every page, resident at once.
    baseline={p.stem:p for p in glob_pages(plain)} if plain else {}
    folder=W/'screens'/trial
    home=folder/'homeL.txt'
    grid=int(read(home).split()[0]) if home.is_file() else 160
    status=folder/'status.txt'
    widths={key:int(n) for key,n in re.findall(r'leg (lex\d+p\d+) \d+ width (\d+)',read(status))} if status.exists() else {}
    assert grid>=80 and all(v<=grid-2 for v in widths.values()), (trial,grid,set(widths.values()))
    probs=[]
    groups=collections.Counter()
    unique=set()
    missing=[]
    links=[]
    stats=collections.Counter()
    sizes=[]
    headings=[]
    headlatin=[]
    layout=[]
    tags=[]
    for page,p in files(trial):
        flow=widths.get(page,grid-7)
        q=Page(baseline[page]) if page in baseline else None
        if visit:
            visit(page,p,q)
        if plain and q is None:
            stats['missing_reference']+=1
        if q and q.title!=p.title:
            headings.append((page,p.title,q.title))
        if re.search('[a-zA-Z]',p.title):
            headlatin.append((page,p.title))
        if q and len(q.paras)!=len(p.paras):
            sizes.append((page,len(p.paras),len(q.paras)))
        if q and abs(len(q.paras)-len(p.paras))>0:
            q=None
        stats['pages']+=1
        stats['words']+=p.n
        for i,b in enumerate(p.paras):
            a=q.paras[i] if q else b
            stats['paragraphs']+=1
            r=(page,i,b.text,a.text,a.raw)
            stream.write(to_tsv([r]))
            unique.add(b.text)
            stats['links']+=sum(b.links.values())
            prev=-1
            row=-1
            first_y=int(b.bag[0][1])
            indent=int(b.bag[0][0])
            for record in b.bag:
                pos,y=int(record[0]),int(record[1])
                # DF adds an initial four-column paragraph indent after the
                # initial line break calculation. Use the actual box width
                # (153 or 185) and independently check the window's edge.
                width=min(grid-2,flow+(4 if indent==4 and y==first_y else 0))
                if y==row and pos<prev or pos<0 or pos+len(record[-1])>width:
                    layout.append((page,i,record[-1],pos,y,prev))
                prev=pos+len(record[-1])
                row=y
            if re.search('[a-zA-Z]',b.text):
                stats['latin']+=1
                probs.append(r)
                if a.key not in groups:
                    missing.append((a.key,r))
                groups[a.key]+=1
            if a.links!=b.links:
                links.append((page,i,str(a.links-b.links),str(b.links-a.links),a.text,b.text))
            if re.search(r'[{}]|\[(?:LPAGE|C:|B\])',b.text):
                tags.append(r)
    folder=REP/trial
    write(folder/'miss.tsv',to_tsv(probs))
    write(folder/'issues.tsv',to_tsv((i,groups[k],*r,k) for i,(k,r) in enumerate(sorted(missing,key=lambda x:-groups[x[0]]),start=1)))
    write(folder/'links.tsv',to_tsv(links))
    write(folder/'tagleaks.tsv',to_tsv(tags))
    write(folder/'headers.tsv',to_tsv(headings))
    write(folder/'missingheads.tsv',to_tsv(headlatin))
    write(folder/'layout.tsv',to_tsv(layout))
    stats['latin']=len(probs)
    stats['linkdiffs']=len(links)
    stats['tagleaks']=len(tags)
    stats['mismatchlen']=len(sizes)
    stats['headlatin']=len(headlatin)
    stats['overflow']=len(layout)
    stats['types']=len(groups)
    stats['unique']=len(unique)
    stats['unique_miss']=len(set(x[2] for x in probs))
    savejson(folder/'summary.json',dict(stats))
    print(trial,dict(stats),sizes[:5])
if __name__=='__main__':
    verify(*sys.argv[1:])


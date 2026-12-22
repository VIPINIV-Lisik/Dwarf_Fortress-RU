from test_grammar import *
def check():
    L,m,g,t=lua_init()
    data=[]
    unknown=collections.Counter()
    titles=set()
    for path in sorted([*(W/'screens').glob('*/titles.txt'),*(W/'screens').glob('*/bFort.txt')]):
        for line in read(path).splitlines():
            if '\t' not in line:continue
            i,title=line.split('\t',1)
            if not title.strip() or title in titles:continue
            titles.add(title)
            v=dec(g[b'booktitle'](enc(title)))
            data.append([i,title,v])
            unknown.update(re.findall('[A-Za-z]+',v))
    errors=[r for r in data if re.search('[a-zA-Z]',r[-1])]
    write(REP/'titles.tsv',to_tsv(data))
    write(REP/'titles-miss.tsv',to_tsv(errors))
    savejson(REP/'title-counts.json',dict(samples=len(data),miss=len(errors),words=dict(unknown)))
    print('Titles',len(data),'misses',len(errors),'unknown tokens',len(unknown))
    print(' '.join(k+'('+str(v)+')' for k,v in unknown.most_common(45)))
if __name__=='__main__':check()


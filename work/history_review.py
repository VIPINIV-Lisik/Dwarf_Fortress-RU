"""Collect and replay visible English fragments from complete pages in a paired local QA run."""
from leg_corpus import Page
from common import *
import argparse

PAIRS = {
    'menuSmall2':('gameWorld50C','menuSmall1'),
    'menuSmall5':('gameWorld50C','menuSmall1'),
    'menuBig3':('gameWorld250A','menuBig2'),
    'menuBig4':('gameWorld250A','menuBig2'),
    'menuBig5':('gameWorld250A','menuBig2'),
    'menuSmall6':('gameWorld50C','menuSmall1'),
    'menuGold2':('gameWorld250B','menuGold1'),
    'menuGold3':('gameWorld250B','menuGold1'),
    'menuGoldDetail1':('gameWorld250B','menuGoldDetail0'),
    'classicBooks2':('classicAenglish','classicBooks1'),
    'classicBooks3':('classicAenglish','classicBooks1'),
    'classicLex3':('classicAdfhack','classicRef2'),
    'classicTown2':('classicAenglish','classicTown1'),
    'classicTown3':('classicAenglish','classicTown1'),
    'classicPeople2':('classicAenglish','classicPeople1'),
    'classicPeople3':('classicAenglish','classicPeople1'),
    'classicPeople4':('classicAenglish','classicPeople1'),
    'classicPeopleDetail1':('classicAenglish','classicPeople1'),
    'classicPeopleDetail2':('classicAenglish','classicPeople1'),
    'classicPeopleDetail3':('classicAenglish','classicPeople1'),
    'classicPeopleDetail4':('classicAenglish','classicPeople1'),
    'classicPeopleDetail5':('classicAenglish','classicPeople1'),
    'classicTown4':('classicAenglish','classicTown1'),
    'classicTown5':('classicAenglish','classicTown1'),
    'menuBig6':('gameWorld250A','menuBig2'),
    'classicPeople107':('classicAenglish','classicPeople1'),
    'menuGold107':('gameWorld250B','menuGold1'),
    'menuGold4':('gameWorld250B','menuGold1'),
}


def roots(trial):
    # While an isolated run is in progress, consume only completed pages. A
    # manifest line records a finished capture, not the page being rendered.
    world,control=PAIRS[trial]
    runs=[W/f'leanqa_menu_{world}_ru/qa',W/f'leanqa_menu_{world}/qa']
    if world.startswith('classic'):
        runs=[W/f'leanqa_world_{world}_ru/qa',W/f'leanqa_world_{world}/qa']
        if 'Detail' in trial:runs[0]=runs[0].parent.with_name(runs[0].parent.name+'_inspect')/'qa'
    elif 'Detail' in trial:
        runs=[path.parent.with_name(path.parent.name+'_inspect')/'qa' for path in runs]
    labels=[trial,control]
    for i,name in enumerate(labels):
        path=W/'screens'/name
        if (path/'summary.json').is_file():runs[i]=path
    return runs


def collect(trial):
    local,base=roots(trial)
    def finished(q):
        return {k:int(n) for k,n in re.findall(r'leg (lex\d+p\d+) (\d+) width \d+',read(q/'status.txt'))}
    after,before=finished(local),finished(base)
    folder=REP/(trial+'-review')
    folder.mkdir(exist_ok=True,parents=True)
    state=folder/'checked.txt'
    previous=set(state.read_text('ascii').splitlines()) if state.exists() else set()
    new=sorted(after.keys()&before.keys()-previous)
    stats=collections.Counter()
    with ((folder/'samples.jsonl').open('a',encoding='utf8',newline='') as out,
          state.open('a',encoding='ascii') as done):
        for name in new:
            file=name+'.txt'
            dest=Page(local/file)
            if dest.slots!=after[name]:continue
            entries=[]
            for j,text in [(-1,dest.title),*((i,p.text) for i,p in enumerate(dest.paras))]:
                if re.search('[a-zA-Z]',text):entries.append((j,text))
            if entries:
                src=Page(base/file)
                if src.slots!=before[name]:continue
                for j,t in entries:
                    if j==-1:
                        obj=(name,j,t,src.title,[])
                    else:
                        p=dest.paras[j]
                        parts=[(int(k[1]),int(k[2]),' '.join(x[8] for x in group if x[8]))
                               for k,group in itertools.groupby(p.bag,lambda x:tuple(x[5:8]))]
                        obj=(name,j,t,src.paras[j].text if j<len(src.paras) else '',parts)
                    out.write(json.dumps(obj,ensure_ascii=False)+'\n')
                    stats['issues']+=1
                out.flush()
            done.write(name+'\n')
            stats['fresh']+=1
    print(trial,'local',len(after),'reference',len(before),'previous',len(previous),dict(stats))


def formatter(L,h):
    # Re-run the actual paragraph formatter, leaving links as distinct words.
    convert=L.eval(b"""function(rows,fn)
        local box={word={}}
        for i,p in ipairs(rows) do
            p.raw=p[3]
            p.kind=p[1]
            p.link=p.kind>=0 and i or -1
            p.id=p[2]
            p.first=i
            p.last=i
            p.tmp={p.raw}
            box.word[i]={str=p.raw}
        end
        fn(box,rows)
        local result={}
        for i,p in ipairs(box.word) do result[#result+1]=p.str end
        return table.concat(result,' ')
    end""")
    def render(parts):
        data=L.table_from([(k,idx,enc(s.replace('♂','\x0b').replace('♀','\x0c'))) for k,idx,s in parts],recursive=True)
        return dec(convert(data,h[b'paragraph'])).replace('\x0b','♂').replace('\x0c','♀')
    return render


def replay(trial):
    from test_grammar import lua_init
    L,_,g,h=lua_init()
    render=formatter(L,h)
    folder=REP/(trial+'-review')
    counts=collections.Counter()
    patterns=collections.Counter()
    samples={}
    seen=set()
    with (folder/'after.tsv').open('w',encoding='utf8',newline='') as log, (folder/'left.tsv').open('w',encoding='utf8',newline='') as remaining:
        for line in (folder/'samples.jsonl').read_text('utf8').splitlines():
            name,j,t,orig,parts=json.loads(line)
            if (name,j) in seen:continue
            seen.add((name,j))
            result=t if j<0 else render(parts)
            wrong=' '.join(re.findall('[A-Za-z]+',result))
            counts['seen']+=1
            row=to_tsv([(name,j,result,orig,t)])
            if wrong:
                patterns[wrong]+=1
                samples[wrong]=(name,j,result)
                remaining.write(row)
                counts['left']+=1
            if re.findall(r'\d+',result)!=re.findall(r'\d+',t):counts['check digits']+=1
            if result.count('«')!=result.count('»'):counts['check quotes']+=1
            if re.findall('[♂♀]',result)!=re.findall('[♂♀]',t):counts['check sex']+=1
            log.write(row)
    print(trial,'old snapshot replay',dict(counts),'patterns',len(patterns))
    write(folder/'patterns.tsv',to_tsv((count,key,*samples[key]) for key,count in patterns.most_common()))
    print(patterns.most_common(6))


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('trial',choices=sorted(PAIRS))
    args.add_argument('--collect',action='store_true')
    args.add_argument('--replay',action='store_true')
    a=args.parse_args()
    if a.collect:collect(a.trial)
    if a.replay:replay(a.trial)

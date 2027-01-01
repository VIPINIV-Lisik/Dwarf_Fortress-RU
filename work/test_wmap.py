import collections
import re
import sys

from common import REP, W, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def dataset(trial):
    base=W/'screens'/trial
    if not base.exists():
        base=W/trial/'qa'
    rows={}
    for line in read(base/'ownerTexts.txt').split('\n'):
        if not line:
            continue
        tag,mode,uid,ent,rx,desc,rumor,miss=line.split('\t')
        rows[int(tag[4:])]=uid,desc
    return base,rows
def game_heading(base,tag,x,y,width=48):
    lines=read(base/(tag+'.txt')).split('\n')
    w=int(lines[0].split()[0])
    x=w+x
    return lines[y+1][x:x+width].strip()
def test(trial=''):
    p,A=dataset('tryClans2')
    q,B=dataset(trial) if trial else (None,{})
    L,m,G,T=lua_init()
    rows=[]
    faults=collections.Counter()
    diff=[]
    for i,(ident,raw) in A.items():
        dest=dec(T[b'relic_description'](enc(raw)))
        if re.search('[a-zA-Z]',dest):
            faults['latin']+=1
        if not dest or not dest.endswith(('.','?','!')):
            faults['end']+=1
        if dest!=dec(T[b'relic_description'](enc(dest))):
            faults['repeat']+=1
        if dest.count('«')!=dest.count('»'):
            faults['quotes']+=1
        for num in re.findall('[0-9]+',raw):
            if num not in dest:
                faults['lost number']+=1
        if trial and i in B:
            uid,desc=B[i]
            if uid!=ident:
                faults['wrong id']+=1
            if desc!=dest:
                faults['difference']+=1
                diff.append((i,uid,dest,desc))
            pages=min(24,9*(i//9))
            y=2+3*(i-pages)
            display=game_heading(q,'arPage'+str(pages),-56,y)
            owner=game_heading(q,'arPage'+str(pages),-55,y+1,47)
            job=game_heading(q,'jobArt'+str(i),-56,1)
            if not all((display,job,owner)):
                faults['empty label']+=1
            if re.search('[a-zA-Z]',display+owner+job):
                faults['screen-latin']+=1
            if i>=19:
                if not display.startswith('«') or not display.endswith('»') or display not in desc:
                    faults['title-descr']+=1
                if display not in job:
                    faults['title-job']+=1
            rows.append((i,ident,display,owner,job,raw,desc))
        else:
            rows.append((i,ident,'','','',raw,dest))
    print(len(A),'artifacts',len(B),'read back',len(B)-len(diff),'identical',dict(faults))
    write(REP/'map-artifacts.tsv',to_tsv(rows))
    write(REP/'map-diff.tsv',to_tsv(diff))
    if trial:
        print('differences',[r[0] for r in diff][:22])
        if (q/'chart.txt').exists():
            for s in read(q/'chart.txt').split('\n'):
                if not s:
                    continue
                label,mode,art,ent,rx,desc,news,miss=s.split('\t')
                if news:
                    print('news',label,news[:148])
if __name__=='__main__':
    test(*sys.argv[1:])


import collections
import re
import sys

from common import BUILD, REP, W, dec, enc, read, to_tsv, write
from test_grammar import lua_init


def fold(s):
    return s.lower().replace("ё","е")
def options(path):
    if not path.is_file():
        return {}
    res={}
    for source_line in read(path).splitlines():
        x=source_line.split('\t')
        if x[1]=='V':
            assert x[0] not in res,x
            res[x[0]]={'rows':[],'shown':[],'meta':x[2:]}
        elif x[1] in ('filtered_button','press_button'):
            r=res[x[0]]['rows' if x[1]=='press_button' else 'shown']
            assert len(r)==int(x[2]),source_line
            r.append(x[3:])
    return res
def test(after=None):
    L,m,G,tr=lua_init()
    def proc(fn,*args):
        r=tr[b'shop_'+fn.encode('ascii')](*(enc(s) for s in args))
        return dec(r) if r else None
    def title(src,token):
        return proc("title",src,token) or src
    def detect(s):
        return bool(re.search('[a-zA-Z]',s))
    db=[]
    spills=[]
    bad=[]
    for source_line in read(BUILD/'df-ru/adaptation/orders.tsv').splitlines():
        s,v=source_line.split('\t')
        out=title(fold(s),'')
        disp=proc("short",out)
        if out!=v:
            bad.append([s,v,out])
        if len(disp)>54:
            spills.append(disp)
    print('order mismatches',len(bad),bad[:4],'long',len(spills),spills[:12])
    faults=collections.Counter()
    records=[]
    seen=set()
    for i in range(3,10):
        p=W/'screens'/('trySites'+str(i))
        for tag,group in options(p/'optionList.txt').items():
            for kind,src,job,token,why,info,mat in group['rows']:
                if (src,job,token,why) in seen:
                    continue
                seen.add((src,job,token,why))
                name=title(src,token)
                show=proc("short",name)
                check=title(fold(name),token)
                note=proc('need',why) or why
                rec=(tag,src,show,why,note)
                if detect(show):
                    faults['english']+=1
                if detect(note) or len(note)>53 or note.startswith('[Требуется '):
                    faults['objection']+=1
                if len(show)>54:
                    faults['width']+=1
                if fold(name)!=fold(check):
                    faults['twice']+=1
                if len(show)>54 or len(note)>53 or detect(show+note) or fold(name)!=fold(check) or note.startswith('[Требуется '):
                    records.append(rec)
                db.append(rec)
    print('unique',len(seen),'bad',faults,records[:5])
    write(REP/'shop-names.tsv',to_tsv(db))
    if after:
        for i,j in [x.split(':') for x in after]:
            a=W/'screens'/i
            b=W/'screens'/j
            if not b.exists():
                b=W/j/'qa'
            old=options(a/'optionList.txt')
            new=options(b/'optionList.txt')
            errs=[]
            count=0
            valid=0
            for tag,group in old.items():
                if tag not in new:
                    continue
                x2=new[tag]['rows']
                x1=group['rows']
                if len(x1)!=len(x2):
                    errs.append((tag,'num',len(x1),len(x2)))
                for k,(u,v) in enumerate(zip(x1,x2)):
                    expected=u.copy()
                    expected[1]=fold(title(u[1],u[3]))
                    if expected!=v:
                        errs.append((tag,k,expected,v))
                    else:
                        valid+=1
                    count+=1
            issues=[]
            n=0
            checked=0
            labels=[]
            for s in read(b/'status.txt').splitlines():
                if s.startswith('ERROR '):
                    issues.append(s)
                if 'dwarfmode/ViewSheets/BUILDING/' not in s:
                    continue
                log=b/(s.split(' ')[0]+'.txt')
                if not log.is_file():
                    continue
                n+=1
                screen=read(log).splitlines()[1:]
                for source_line in screen:
                    if detect(source_line) or '[Требуется ' in source_line:
                        issues.append((log.stem,source_line.strip()))
                tag=log.stem
                aliases={'craftAdd':'craftMain','optstone':'stone','optwood':'wood','optbone':'bone','optshell':'shell','optparts':'parts','optinst':'inst','wideAdd':'craftMain'}
                if tag.endswith('Jobs'):
                    tag=tag[:-4]
                if tag in aliases:
                    tag=aliases[tag]
                if tag not in new or tag not in old:
                    continue
                if new[tag]['meta'][-2]:
                    continue
                if 'Задачи' not in screen[8]:
                    continue
                x=screen[8].index('Задачи')
                # The native sorter uses the localised names for recipes
                # which have already been loaded from world definitions.
                lookup={}
                for u in old[tag]['rows']:
                    v=u.copy()
                    name=title(u[1],u[3])
                    v[1]=fold(name)
                    lookup[tuple(v)]=name
                if collections.Counter(map(tuple,new[tag]['rows']))!=collections.Counter(map(tuple,new[tag]['shown'])):
                    issues.append((tag,'native filtering mismatch without search'))
                for slot,u in enumerate(new[tag]['shown'][:14]):
                    if 15+3*slot>=len(screen):
                        break
                    line=screen[15+3*slot][x:x+54].strip()
                    val=proc('short',lookup[tuple(u)]) if tuple(u) in lookup else 'MISSING'
                    checked+=1
                    if fold(line)!=fold(val):
                        labels.append((tag,slot,line,val))
            print(i,j,'equal',valid,'of',count,'differences',len(errs),errs[:1],'pages',n,'raw lines',len(issues),issues[:4])
            print('labels',checked,'errors',len(labels),labels[:2])
if __name__=='__main__':
    test(sys.argv[1:])

import collections
import re
import sys

from common import W, dec, enc, read
from evidence import Evidence
from test_grammar import lua_init


def check(trial):
    test=Evidence(trial)
    ok,stats=test.expect,test.stats
    header,choices={},collections.defaultdict(list)
    for r in test.table('masks'):
        if r[1]=='P':
            header[r[0]]=r
        elif r[1]=='M':
            choices[r[0]].append(r)
    baseline=[r for r in (s.split('\t') for s in read(W/'screens/tryTalk1/masks.txt').splitlines()) if r[:2]==['maskCareer','M']]
    _,_,_,tr=lua_init()
    expected={r[3]:(r[4],dec(tr[b'identity_job'](enc(r[4]),enc(r[6])))) for r in baseline}
    if re.fullmatch(r'mask114S|tryMask[1-5]',trial):
        # Original captions are fixed in the captures. Keep the ID and
        # the profession token from the unmodified game for every row.
        for key,caption in {'11':'Ветеринар','64':'Артиллерист',
                            '68':'Торговый посредник','111':'Кастратор'}.items():
            expected[key]=(expected[key][0],caption)
    jobs=set()
    seen=collections.defaultdict(set)
    full={}
    for tag,hdr in header.items():
        if hdr[2]!='true':
            continue
        mode,offset,count=map(int,hdr[3:6])
        w,h,a=test.snap(tag)
        x=w//2-49
        top=next(y for y,line in enumerate(a) if line[x+89:x+95]=='Отмена')
        if mode==1:
            block=[z[x:x+96].strip() for z in a[top+2:top+6]]
            ok(not re.search('[a-zA-Z]',''.join(block)),tag,'English',block)
            ok(block[2].startswith('Профессия: '),tag,'profession',block)
            if tag.startswith('full'):
                ok(block[0].startswith('Имя: «') and block[0].endswith('»'),tag,'name',block)
                full[tag[4:]]=(block[0].removeprefix('Имя: '),block[2].removeprefix('Профессия: ').lower())
                ok(expected[hdr[7]][1].lower()==full[tag[4:]][1],tag,'role',block)
                if tag=='fullBard':
                    ok(block[1]=='Родина: '+choices['origins'][6][6],tag,'origin',block)
                    ok(block[3]=='Божество: '+choices['gods'][0][6],tag,'worship',block)
                    ok((hdr[8],hdr[9])==(choices['origins'][6][5],choices['gods'][0][5]),tag,'ids',hdr)
            continue
        records=choices[tag]
        ok(len(records)==count,tag,'count')
        for k,r in enumerate(records[offset:offset+11]):
            y=top+6+k*3
            label=a[y][x+3:x+93].strip()
            ok(a[y][x+1]==chr(97+k),tag,'shortcut',k,a[y][x+1])
            ok(r[6]==label and not re.search('[a-zA-Z]|[.]{3}',label),tag,'row',r[6],label)
            if mode==2:
                jobs.add((r[3],label))
                ok(expected[r[3]]==(r[4],label),tag,'job',r[3],r[4],label,expected[r[3]])
                ok(r[7]==label and label.lower() in r[8],tag,'lookup',r)
            else:
                seen[mode].add(r[5])
            stats['rows']+=1
        if mode==2 and hdr[6]:
            stats['queries']+=1
            query=hdr[6].lower().replace('ё','е')
            should=[r[3] for r in choices['job0'] if query in r[8].replace('ё','е')]
            ok(should and should==[r[3] for r in records],tag,hdr[6],should,[r[3] for r in records])
        if mode==0:
            for r in records:
                ok(r[6].count('«')==1 and r[6].count('»')==1,tag,'double formatting',r[6])
    saved=choices['savedSpear']
    for name in ('Bard','Engraver','Spear'):
        formatted=', '.join(full[name])
        ok(any(r[6].startswith(formatted) for r in saved),name,formatted)
    ok([r[5:7] for r in saved]==[r[5:7] for r in choices['resetFilter']],'cleared filter')
    ok(len(choices['selectedFilter'])==1 and choices['selectedFilter'][0][5]==choices['savedEngraver'][1][5],'identity result')
    ok([header[tag][7] for tag in ('fullBard','fullEngraver','fullSpear')]==['114','8','78'],'selected IDs')
    ok(len(jobs)==len(expected)==len({name for _,name in jobs})==131,'profession coverage',len(jobs))
    ok(len(seen[0])==3 and len(seen[4])==7 and len(seen[3])==16,'other coverage',seen)
    ok(header['realSelf'][2]=='false','close')
    stats.update(jobs=len(jobs),profiles=len(seen[0]),origins=len(seen[4]),deities=len(seen[3]))
    return test.result('identity')

if __name__=='__main__':
    sys.exit(not all([check(k) for k in sys.argv[1:]]))

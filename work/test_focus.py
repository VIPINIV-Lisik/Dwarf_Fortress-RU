import re
import sys

from common import dec
from evidence import Evidence
from test_needs import captured_needs, english, entries, offline, sentence
from test_sheets import readpanels


def check(trial,parts):
    t=Evidence(trial)
    parts=captured_needs(trial,parts)
    ok,stats=t.expect,t.stats
    meta={r[0]:r[2:] for r in t.table('sheetLog') if r[1]=='P'}
    levels=set()
    summaries=set()
    cases=set()
    sexes=set()
    things=set()
    ok('QA need focus restored' in t.raw('status'),'restore temporary focus')
    for name in meta:
        if name.endswith('More'):
            continue
        first,other=name,name+'More'
        u,g,cur,offset,nbox,nneeds=meta[name]
        sexes.add(g)
        ok(int(cur)==3 and int(offset)==0,'first',name)
        ok(meta[other][:3]==meta[first][:3],'panel change',name)
        ok(t.raw('raw'+first)==t.raw('raw'+other),'text or colour change',name)
        boxes=list(readpanels(t.path/('raw'+name+'.txt')))
        ok(len(boxes)==int(nbox)>0,'size',name)
        lines=[]
        total=0
        for j,width,kind,raw,rows in boxes:
            ok(kind==b'personality','body type',name,kind)
            en=dec(raw)
            text=' '.join(dec(s) for s,c in rows if s)
            for s,col in rows:
                ok(len(s)<=width and len(s)==len(col),'width',name,j,dec(s),len(s),width)
                lines.append(dec(s))
            if not en:
                continue
            ok(text and not re.search(r'[a-zA-Z{}|\[\]]',text),'Latin text',name,j,text[:120])
            total+=1
            try:
                value,form,key=sentence(en,parts)
            except (AssertionError,ValueError,KeyError):
                ok(False,name,'unrecognised',en)
                continue
            ok(value==text,'meaning',name,en,text,value)
            if form=='summary':
                summaries.add(key)
            else:
                level=english(en).split(' is ',1)[1].split(' after ',1)[0]
                levels.add(level)
                cases.add((level,key,g))
                things.add(key)
            stats[form]+=1
            initial=re.match(r'\[C:(\d+):(\d+):(\d+)\]',en)
            if initial:
                x,y,z=map(int,initial.groups())
                ok(set(b''.join(c for _,c in rows))=={x+8*y+64*z},'colour',name,en)
                stats['colors']+=1
        ok(total==1+int(nneeds),'need count',name,total,nneeds)
        covered=set()
        for tag in [first,other]:
            w,h,screen=t.snap(tag)
            pos=int(meta[tag][3])
            visible=[s[w-96:w-36].rstrip() for s in screen[20:h-5]]
            expected=lines[pos:pos+len(visible)]
            covered.update(range(pos,pos+len(expected)))
            expected+=['']*(len(visible)-len(expected))
            stats['lines']+=sum(bool(s) for s in visible)
            for y,(s,r) in enumerate(zip(visible,expected)):
                ok(s==r,'screen',tag,y+20,s,r)
        ok(len(covered)==len(lines),'missing end',name,len(covered),len(lines))
    stats.update({'levels':len(levels),'summaries':len(summaries),'cases':len(cases),'distinct':len(things),'sexes':len(sexes)})
    ok(levels==set(parts['needlvl']),'missing levels',set(parts['needlvl'])-levels)
    ok(summaries==set(parts['needsum']),'missing summaries',set(parts['needsum'])-summaries)
    ok(sexes=={'0','1'},'male and female')
    ok(things==set(parts['needcause']),'missing needs',set(parts['needcause'])-things)
    ok(len(cases)>=308 and stats['colors']==stats['summary']+stats['needplus']+stats['needlack'],'colour coverage')
    return t.result('focus')

if __name__=='__main__':
    data=entries()
    offline(data)
    sys.exit(not all([check(tag,data) for tag in sys.argv[1:]]))

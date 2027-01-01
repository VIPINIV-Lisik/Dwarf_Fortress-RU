"""Verify the arena creature chooser against DF's raw IDs, castes and gender tiles."""

import re
import sys

from common import dec, enc
from evidence import Evidence
from screens import verify_overlay

TARGETS=["GIANT_ELK","ELK","ELK_MAN","MOOSE","BADGER","DWARF","DOG","GIANT_BROWN_RECLUSE_SPIDER","COLOSSUS_BRONZE"]
QUERIES=["ДВАР","ЛОСЬ","ВАПИТИ","СОБАК","СЛОН","ЛЁН","ПРОВЕРКА","ЛОСИХА","человек-вапити","жЕнЩиНа-ВАпити","ЛОСЬ-САМЕЦ","ГИГАНТСКИЙ ВАПИТИ","ВаПиТи",""]
PICKED={1,2,7,9,10,11,12}
ELK={'ELK':'вапити','GIANT_ELK':'гигантский вапити','ELK_MAN':'человек-вапити'}
MOOSE={'MOOSE','MOOSE, GIANT','MOOSE MAN'}


def translated(entry):
    _,_,_,code,_,name,sex=entry
    if code=='ELK_MAN' and sex=='0':
        return 'женщина-вапити'
    return ELK.get(code,name)


def fold(s):
    return s.lower().replace('ё','е')


def matches(entry,word):
    species=entry[3]
    if fold(word) in fold(translated(entry)):
        return True
    if species in ELK or species in MOOSE:
        return fold(word) in fold(ELK.get(species,entry[4]))
    return False


def label(entry):
    name=translated(entry)
    result=enc(name[:1].upper()+name[1:])
    if entry[6] in ('0','1'):
        result+=b', '+bytes([12-int(entry[6])])
    return result


def compare(t,where,entry,codes):
    # glyphs starts one cell before the row caption. Check the gender
    # directly, since ordinary text captures discard control characters.
    expected=label(entry)
    values=list(map(int,codes[2:]))
    actual=bytes(c%256 for c in values[:len(expected)])
    t.expect(expected==actual,where,entry[3],expected,actual)
    t.expect(all(x in (0,32) for x in values[len(expected):len(expected)+3]),where,'tail')
    t.stats['labels']+=1
    if entry[6] in ('0','1'):
        t.stats['gender_tiles']+=1


def check(trial):
    t=Evidence(trial)
    verify_overlay(t.path)
    t.expect(not re.search(r'no display match|STOPPED',t.raw('status')),'synchronization')
    rows=t.table('races')
    states={tag:r for tag,k,*r in t.table('raw') if k=='P'}
    by_id={(r[1],r[2]):r for r in rows}
    t.expect(len(rows)==len(by_id) and len(rows)>1500,'duplicates or missing rows')
    t.expect(all(str(i)==r[0] for i,r in enumerate(rows)),'indexes')
    seen=set()
    for pos,s,gender,offset in t.table('creatureRows'):
        entry=rows[int(pos)]
        expected=label(entry)
        if entry[6] in ('0','1'):
            symbol=expected[-1]
            text=dec(expected[:-2])
            x=len(expected)-1
        else:
            symbol,x=-1,-1
            text=dec(expected)
        t.expect(text==s and int(gender)==symbol and int(offset)==x,'creature page',pos,
                 text,s,symbol,gender,x,offset)
        seen.add(int(pos))
    t.expect(seen==set(range(len(rows))),'missing creatures',len(seen))
    t.stats['visible_creatures']=len(seen)
    t.stats['rows']=len(rows)
    t.stats['species']=len({r[3] for r in rows})
    t.expect(not any(re.search('[a-zA-Z]',translated(r)) for r in rows),'non-Russian name')
    t.expect({r[3] for r in rows if r[3] in ELK or r[3] in MOOSE}==MOOSE|ELK.keys(),'six species')
    for tag,n,caption in [('team9999','9999','Сторона №9999'),('neutral','0','Сам за себя')]:
        width,_,grid=t.snap(tag)
        t.expect(states[tag][3]==n and grid[6][width-64:width-49].strip()==caption,tag,states[tag],grid[6])
        t.expect(grid[6][width-38:].strip()=='Создать',tag,'button')
        t.stats['teams']+=1
    for i,code in enumerate(TARGETS):
        k=str(i)
        row=rows[int(states['race'+k][0])]
        t.expect(row[3]==code and row[2]=='0','scroll',k,row)
        compare(t,'row'+k,row,t.table('raceMeta'+k)[0])
        chosen=states['sel'+k]
        t.expect(chosen[1:3]==row[1:3],'selection',k,row,chosen)
        compare(t,'sel'+k,row,t.table('selMeta'+k)[0])
        t.stats['selections']+=1
    for i,word in enumerate(QUERIES):
        k=str(i)
        page=t.table('list'+k)
        current=states['match'+k]
        t.expect(current[0]=='0' and current[7]==word and int(current[6])==len(page),'filter state',word,current)
        source=[r[1:3] for r in rows if matches(r,word)]
        result=[r[1:3] for r in page]
        t.expect(source==result,'filter order',word,len(source),len(result),source[:8],result[:8])
        for row in page:
            t.expect(by_id[tuple(row[1:3])][1:]==row[1:],'pair changed',row)
        glyphs=t.table('gmatch'+k)
        for j,r in enumerate(page[:9]):
            compare(t,'search'+k+'-'+str(j),r,glyphs[3*j])
        if i in PICKED:
            chosen=states['picked'+k]
            t.expect(page and chosen[1:3]==page[0][1:3],'selection after filtering',word,chosen,page[:1])
            t.stats['selections']+=1
        t.stats['queries']+=1
    return t.result('arena-creatures')


if __name__=='__main__':
    results=[check(trial) for trial in sys.argv[1:]]
    assert results and all(results)

"""Paired Legends captures of entire worlds including every filtered index."""

import collections
import itertools
import json
import re
import sys

from common import REP
from evidence import Evidence
from leg_corpus import verify
from test_book import navigation

INDEX={
    # One 250-year English save split into three complete captures.
    # The 24,670 biographies and the written works have separate controls.
    'classicTown1':((0,0,310,87,0,162,75,928,290,2),220670,542855,220477,18),
    'classicPeople1':((0,24670,0,0,0,0,0,0,0,0),751835,1202397,620085,18196),
    'menuSmall1':((0,1731,136,8,37,84,76,164,60,1),48594,79985,34439,655),
    'menuBig2':((0,26726,273,31,1082,125,75,827,337,2),1052509,1857123,903523,18626),
    'menuGold1':((0,27189,389,81,2879,147,76,1254,398,4),1182321,2071678,1004400,20422),
    'enPocket2':((0,400,19,1,5,16,12,20,6,1),9466,15637,6791,125),
    'enShort2':((0,1611,105,7,24,85,76,149,42,1),43247,72191,31349,863),
    'tryWorldBook1':((0,911,87,2,9,58,75,111,30,1),20456,33345,13618,403),
    'tryWorldBook3':((0,2397,165,2,42,60,76,251,91,1),72856,120750,53473,1123),
    'tryWorldBook4':((0,2942,148,12,60,95,75,209,83,1),91794,151629,70361,1320),
}

ONES='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'
WRITTEN={s:i for i,s in enumerate(ONES.split())}
WRITTEN.update({s:10*i for i,s in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split(),2)})

def tally(text):
    """Parse the original English tally independently of the game dictionary."""
    value=total=0
    for word in text.lower().replace('-',' ').split():
        if word in WRITTEN:
            value+=WRITTEN[word]
        elif word=='hundred':
            value*=100
        elif word=='thousand':
            total+=value*1000
            value=0
        elif word!='and':
            break
    return total+value

def inspect(trial,reference):
    counts,paras,links,numbers,marks=INDEX[reference]
    raw,ru=Evidence(reference),Evidence(trial)
    source=navigation(raw,counts)
    target=navigation(ru,counts)
    assert raw.result('world_reference') and source.keys()==target.keys()
    seen=set()
    ok=ru.expect
    def visit(key,after,before):
        seen.add(key)
        ok(before and after.title==target.get(key) and before.title==source.get(key),
           'page title mismatch',key,after.title)
        if not before:
            return
        for i,(a,b) in enumerate(zip(after.paras,before.paras)):
            r,e=a.text,b.text
            ok(r and not re.search(r'\s[.](?: |$)|« | »',r),'spacing',key,i,r)
            for x,y in ['()','[]','«»']:
                ok(r.count(x)==r.count(y),'punctuation',key,i,r)
            d=re.findall(r'\d+',e)
            ok(not collections.Counter(d)-collections.Counter(re.findall(r'\d+',r)),'numbers',key,i,e,r)
            sex=re.findall('[♂♀]',e)
            ok(re.findall('[♂♀]',r)==sex,'sex',key,i,e,r)
            if sex and re.search(r'\([♂♀]\) in ',e) and (count:=tally(e)):
                ok(re.search(r'\([♂♀]\): '+str(count)+r' —',r),'kill count',key,i,e,r)
                ru.stats['written kill counts']+=1
            if e.endswith((' Other Kills',' Notable Kills')) and (count:=tally(e)):
                ok(r.endswith(': '+str(count)),'kill total',key,i,e,r)
                ru.stats['kill totals']+=1
            if re.search(r'\{0\} was struck down by \{0\} with \{2\} in \{[14]\}$',b.raw):
                def targets(unit):
                    return [target for target,_ in itertools.groupby(tuple(q[6:8]) for q in unit.bag)
                            if target[0]!='-1']
                victim,killer,weapon,where=targets(b)
                neuter=re.search(r' (?:исчадие|чудище) по имени [^.,]+ сразило ',r)
                active=targets(a)==[killer,victim,where,weapon] and (
                    ' сражает ' in r or re.search(r' сразил(?:а)? ',r) or neuter)
                # On long histories the native pass can skip a paragraph.
                # The Lua pass can only edit words in the original link order.
                passive=(targets(a)==[victim,killer,weapon,where] and
                         re.search(r'погибает в бою. Убийца — .+. Орудие убийства — «.+». Это происходит в ',r))
                ok((active or passive) and 'Орудие убийства — «' in r,'killer, victim, location and weapon',key,i,e,r)
                if passive:
                    ru.stats['retained passive order']+=1
                ru.stats['passive cases']+=1
            ru.stats['numbers']+=len(d)
            ru.stats['sex']+=len(sex)
    verify(trial,reference,visit)
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    ru.stats.update({k:summary[k] for k in ('pages','paragraphs','links')})
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss','missing_reference'):
        ok(summary.get(k,0)==0,k,summary.get(k))
    ok(seen==set(source),'missing or extra pages',len(seen),len(source))
    for k,v in [('pages',sum(counts)),('paragraphs',paras),('links',links),('numbers',numbers),('sex',marks)]:
        if v is not None:
            ok(ru.stats[k]==v,'coverage',k,v,ru.stats[k])
    return ru.result('world')

if __name__=='__main__':
    assert len(sys.argv)>1 and len(sys.argv)%2
    assert all([inspect(k,ref) for k,ref in zip(sys.argv[1::2],sys.argv[2::2])])

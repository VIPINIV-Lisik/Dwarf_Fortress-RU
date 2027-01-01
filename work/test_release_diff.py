"""Compare corresponding Russian paragraphs on the same four fixed saves.

Count appearances, including repeated mentions in other biographies. The
number of paragraphs touched is not a measure of game-wide completion.
"""

import collections
import json
import re
import sys

from common import REP, savejson
from history_rows import open_rows

BASELINE=('tryWorldBook34','tryWorldBook35','tryWorldBook36','tryBook45')
RELEASE_102=('tryWorldBook74','tryWorldBook75','tryWorldBook76','tryBook68')
RELEASE_106=tuple('legUIMerge106A'+key for key in '3689')
DATE=re.compile(r'^В (?:\d+-м году|(?:начале|середине|конце) (?:весны|лета|осени|зимы) \d+-го года) ')
FIELDS=('pages','paragraphs','links')


def rows_of(trial):
    with open_rows(REP/trial) as stream:
        for line in stream:
            page,index,text,source,template=line.rstrip('\n').split('\t')
            yield page,index,text,source,template


def measure(before,after):
    a,b=[json.loads((REP/trial/'summary.json').read_text('utf8')) for trial in (before,after)]
    for field in FIELDS:
        assert a[field]==b[field],(after,field,a[field],b[field])
    for field in ('latin','linkdiffs','tagleaks','mismatchlen','headlatin','overflow','missing_reference'):
        assert a.get(field,0)==b.get(field,0)==0,(after,field)
    changed=set()
    pages=set()
    counts=collections.Counter()
    for prev,now in zip(rows_of(before),rows_of(after),strict=True):
        page,index,new,source,template=now
        assert prev[:2]==now[:2] and prev[3:]==now[3:],(after,page,index,'source mismatch')
        old=prev[2]
        pages.add(page)
        counts['paragraphs']+=1
        counts['dated_before']+=bool(DATE.match(old))
        counts['dated_after']+=bool(DATE.match(new))
        if old!=new:
            changed.add(page)
            counts['changed']+=1
            counts['changed_'+page.split('p')[0]]+=1
        if DATE.match(old) and not DATE.match(new):
            counts['lost_date_form']+=1
    assert counts['paragraphs']==b['paragraphs'] and len(pages)==b['pages']
    counts.update(pages=b['pages'],links=b['links'],changed_pages=len(changed))
    return counts


def check(trials,previous='1.0.1'):
    baseline={'1.0.1':BASELINE,'1.0.2':RELEASE_102,'1.0.6':RELEASE_106}[previous]
    assert len(trials)==len(baseline)
    total=collections.Counter()
    results=[]
    for before,after in zip(baseline,trials):
        row=measure(before,after)
        results.append({'before':before,'after':after,'measurements':row})
        total.update(row)
    print(dict(total))
    assert tuple(total[f] for f in FIELDS)==(8420,194669,323066)
    assert total['changed']>0 and total['dated_after']>total['dated_before']
    assert total['lost_date_form']==0,total
    savejson(REP/('diff-'+previous+'-'+trials[0]+'.json'),{'pairs':results,'total':total})


if __name__=='__main__':
    if sys.argv[1:2]==['--from-102']:
        check(sys.argv[2:],'1.0.2')
    elif sys.argv[1:2]==['--from-106']:
        check(sys.argv[2:],'1.0.6')
    else:
        check(sys.argv[1:])

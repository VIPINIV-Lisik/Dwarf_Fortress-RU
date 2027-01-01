"""Read the paired game captures and check job identity, case and direction of change."""

import collections
import re
import sys
from functools import lru_cache

from beast_forms import morph
from common import REP, to_tsv, write
from history_rows import open_rows

FEMALE={'преступник':'преступница','прядильщик':'прядильщица','трактирщик':'трактирщица',
        'травник':'травница','охотник':'охотница','монах':'монахиня','паломник':'паломница',
        'разведчик':'разведчица','поэт':'поэтесса','дояр':'доярка','дрессировщик':'дрессировщица',
        'танцор':'танцовщица','пророк':'пророчица','земледелец':'земледелица',
        'разносчик':'разносчица','рыбак':'рыбачка','торговец':'торговка','писатель':'писательница'}


@lru_cache(maxsize=None)
def matches(origin,label,case):
    origin='разведчик' if origin=='scout' else origin.lower()
    head,_,tail=label.partition(' ')
    for parse in morph.parse(head):
        if parse.tag.number!='sing' or parse.tag.case!=case:
            continue
        term=(parse.normal_form+' '+tail).strip()
        if term==origin:
            return 'regular'
        if term==FEMALE.get(origin):
            return 'feminine'
    return ''


def check(trial):
    stats=collections.Counter()
    errors=[]
    roles=set()
    with open_rows(REP/trial) as f:
        for line in f:
            page,i,t,orig,s=line.rstrip('\n').split('\t',4)
            ref=re.search(r'\{0\} (became|stopped being|gave up being) an? (.+?) in \{1\}$',s)
            if not ref:
                continue
            action,body=ref.groups()
            roles.update(re.split(r' to become an? ',body))
            stats[action]+=1
            invalid=False
            if action=='gave up being':
                a,b=re.split(r' to become an? ',body)
                out=re.search(r' (остав(?:ляет|ил[а]?) работу|переста(?:ёт|л[а]?) быть) (.+?) и (?:становится|стал[а]?) (.+?) (?:в|на пригорках) ',t)
                slots=[(a,out[2],'gent' if out[1].endswith('работу') else 'ablt'),(b,out[3],'ablt')] if out else []
            else:
                token='(?:становится|стал|стала)' if action=='became' else 'переста(?:ёт|ла?) (?:быть|работать)'
                out=re.search(' '+token+' (.+?) (?:в|на пригорках) ',t)
                slots=[(body,out[1],'ablt')] if out else []
            if not slots or 'титул «' in t:
                invalid=True
            for source,form,case in slots:
                found=matches(source,form,case)
                if not found:
                    invalid=True
                else:
                    stats[found]+=1
            if invalid:
                errors.append((page,i,orig,t))
    print(trial,dict(stats),'distinct jobs',len(roles),'errors',len(errors))
    write(REP/f'career-{trial}.tsv',to_tsv(errors))
    assert not errors,errors[:2]
    assert stats['became']>0 and stats['regular']+stats['feminine']==(
        stats['became']+2*stats['gave up being']+stats['stopped being'])


if __name__=='__main__':
    assert sys.argv[1:]
    for trial in sys.argv[1:]:
        check(trial)

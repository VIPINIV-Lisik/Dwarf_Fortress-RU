import collections
import re
import sys

from common import REP, to_tsv, write
from evidence import Evidence
from test_adv_ui_mind import clean, load, valid


def study(trial,convert):
    t=Evidence(trial)
    plan=t.raw('plan')
    t.expect('picklocal region' in plan and 'savecheck region' in plan and 'pickhero ' in plan,'selection')
    kinds={'personal_values_text','personality_text','civ_values_text'}
    examples=[]
    missed=collections.Counter()
    seen=set()
    profiles=0
    for role,sex,source in t.table('stories'):
        if role=='appearance_text':
            profiles+=1
        if role not in kinds:
            continue
        original=clean(source)
        if role=='personality_text':
            seen.add(original)
        result=convert(original,sex)
        t.stats[role]+=1
        if not valid(result):
            for part in re.split(r'(?<=[.!?]) ',result):
                if re.search(r'[a-zA-Z]',part):
                    missed[part]+=1
            examples.append([profiles-1,sex,role,original,result])
    t.stats.update(profiles=profiles,distinct=len(seen),unknown=len(missed))
    if 'snap mind640' in plan:
        t.expect(profiles==641 and len(seen)>=620,'profiles',profiles,len(seen))
    write(REP/('mind-sample-errors-'+trial+'.tsv'),to_tsv(examples))
    write(REP/('mind-sample-en-'+trial+'.tsv'),to_tsv(missed.most_common()))
    t.expect(not examples,'bad summaries',len(examples),list(missed)[:1])
    return t.result('mind-sample')


if __name__=='__main__':
    grammar,convert=load()
    assert len(sys.argv)>1 and all([study(trial,convert) for trial in sys.argv[1:]])

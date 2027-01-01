from collections import Counter, defaultdict

from survey import HERE, TRIALS, load
from common import to_tsv, write


def pages(n):
 with (HERE/f'rows{n}.tsv').open('r',encoding='utf-8') as f:
    for line in f:
        idx,hf,pi,y,refs,s=line.rstrip('\n').split('\t',5)
        yield idx,hf,pi,y,refs,s

dates=['early spring','midspring','late spring','early summer','midsummer','late summer','early autumn','midautumn','late autumn','early winter','midwinter','late winter']
def audit(n,world,base):
 props,obs,ev,get=load(n)
 lines=list(pages(n))
 keys=defaultdict(list)
 compare=Counter()
 truth=Counter()
 kinds={'study':'moved to study in {1} in order to be with the master.',
        'science':'moved to study in {1} in order to pursue scholarship.',
        'poem':'a поэт in {1}',
        'refusal':'was denied an apprenticeship under {0} in {1} as the latter prefers to work alone.',
        'student':'began an apprenticeship under {0}',
        'book':'was authored by {0} in {1}'}
 for li in lines:
    idx,hf,pi,y,refs,s=li
    keys[hf,y,refs].append(li)
    for k,v in kinds.items():
        if v in s:
            truth[k]+=1
 out=[]
 cols=['id','kind','hf','year','sec','refs','candidates','correct','exact_date','correct_date','match_idx','match_para']
 def test(e,ty,hf,refs):
    y=e['y']
    sec=int(e['s'])
    date='In '+(('the '+dates[(sec//100800)*3+int(sec%100800>33600)+int(sec%100800>67200)]+' of ') if sec!=-1 else '')+y+','
    cand=keys[hf,y,refs]
    same=[r for r in cand if r[-1].startswith(date)]
    ok=[r for r in cand if kinds[ty] in r[-1]]
    both=[r for r in same if r in ok]
    compare[ty,'total']+=1
    compare[ty,'unique' if len(cand)==1 else 'ambiguous' if len(cand)>1 else 'missing']+=1
    if ok:
       compare[ty,'ok']+=1
    if both:
       compare[ty,'same_ok']+=1
    if len(cand)==1 and ok:
       compare[ty,'unique_ok']+=1
    if len(same)==1 and both:
       compare[ty,'dated_ok']+=1
    one=both[0] if len(both)==1 else None
    out.append([e['id'],ty,hf,y,sec,refs,len(cand),len(ok),len(same),len(both),one[0] if one else '-',one[2] if one else '-'])
 for e in ev:
    t=e['kind']
    if t=='CHANGE_HF_STATE' and e['state']=='1' and e['reason'] in ('46','47'):
        test(e,'study' if e['reason']=='47' else 'science',e['hfid'],'0_'+e['hfid']+'/1_'+e['site'])
    if t=='CHANGE_HF_JOB' and e['new_job']=='113':
        test(e,'poem',e['hfid'],'0_'+e['hfid']+'/1_'+e['site'])
    if t=='HF_RELATIONSHIP_DENIED' and e['type']=='40' and e['reason.type']=='49':
        test(e,'refusal',e['seeker_hf'],'0_'+e['seeker_hf']+'/0_'+e['target_hf']+'/1_'+e['site'])
    if t=='ADD_HF_HF_LINK' and e['type'] in ('8','9'):
        h,r=e['hf'],e['hf_target']
        if e['type']=='9':
            h,r=r,h
        test(e,'student',h,'0_'+h+'/0_'+r)
    if t=='WRITTEN_CONTENT_COMPOSED' and e['site']!='-1':
        test(e,'book',e['histfig'],'0_'+e['histfig']+'/1_'+e['site'])
 write(HERE/f'match{n}.tsv',to_tsv([cols]+out))
 return compare,truth
if __name__=='__main__':
 allstats=Counter()
 for args in TRIALS:
    counts,truth=audit(*args)
    allstats+=counts
    print(args[:2],truth,'rows',sum(x for (y,key),x in counts.items() if key=='total'))
 for ty in sorted(set(k[0] for k in allstats)):
    print(ty,{k:v for (t,k),v in allstats.items() if t==ty})

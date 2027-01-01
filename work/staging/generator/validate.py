import csv
import json
import re
from collections import Counter, defaultdict

from survey import HERE, TRIALS, load
from common import W, read, savejson
from leg_corpus import Page
from match import dates, pages


def rows(n,filename):
 return [line.split('\t') for line in read(W/'screens'/f'tryGenAccess{n}'/(filename+'.txt')).split('\n') if line]
def check(n,world):
 q=W/'screens'/f'tryGenAccess{n}'
 assert read(q/'status.txt').strip().endswith('test finished')
 assert 'ERROR' not in read(q/'status.txt')
 assert json.loads((q/'summary.json').read_text('utf8'))['rc']==666
 a=json.loads((q/'audit.json').read_text('utf8'))
 assert a['world']==world and a['unchanged_test_save_files']>0
 return a
def day(sec):
 return dates[3*(sec//100800)+(sec%100800>33600)+(sec%100800>67200)] if sec>=0 else ''
def measure():
 stats=Counter()
 ids=set()
 info=[]
 probes=set()
 for (n,w,base),k in zip(TRIALS,[13,14,15,16]):
    original=check(n,w)
    final=check(k,w)
    assert original['unchanged_test_save_files']==final['unchanged_test_save_files']
    probes.add(final['probe'])
    props,obs,ev,get=load(n)
    ts=set(e['kind'] for e in ev)
    ids.update(ts)
    byid={e['id']:e for e in ev}
    assert len(byid)==len(ev) and all(0<=int(e['y']) and -1<=int(e['s'])<403200 for e in ev)
    stats['events']+=len(ev)
    stats['no_tick']+=sum(e['s']=='-1' for e in ev)
    stats['book_latin']+=sum(bool(re.search('[a-zA-Z]',t[-1])) for t in obs['text'].values())
    for key in ('hf','site','civ','art','text'):
       stats[key]+=len(obs[key])
    for e in ev:
        for key,kind in [('hfid','hf'),('hf','hf'),('hf_target','hf'),('histfig','hf'),('site','site'),('content','text'),('civ','civ'),('victim_hf','hf'),('slayer_hf','hf'),('seeker_hf','hf'),('target_hf','hf'),('creator_hfid','hf'),('group1','hf'),('group2','hf')]:
            if key in e and e[key]!='-1':
                for j in e[key].split(','):
                    assert j in obs[kind],(e,kind,j)
                    stats['refs_'+kind]+=1
        if e['kind']=='WRITTEN_CONTENT_COMPOSED':
            assert obs['text'][e['content']][1]==e['histfig']
            stats['author']+=1
    created=rows(k,'created')
    assert len(created)==len(set(line[0] for line in created))
    info.append([w,len(ev),len(ts),len(obs['hf']),len(obs['site']),len(created),final['unchanged_test_save_files']])
    with (HERE/f'match{n}.tsv').open(encoding='utf8') as f:
       matched={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
    catalog=defaultdict(list)
    for idx,hf,pi,y,refs,s in pages(n):
        stats['paragraphs']+=1
        catalog[hf,y,refs].append(s)
    stats['biographies']+=len({t[2] for t in get('properties') if t[:2]==['ui','hf']})
    for i,ty,y,sec,u,ref,v,s in created:
        r=matched[i]
        e=byid[i]
        assert (r['hf'],r['refs'],r['year'],r['sec'],r['kind'])==(u,'0_'+u+'/'+ref+'_'+v,y,sec,ty)
        assert e['s']==sec and e['y']==y
        assert ' '.join(s.split())==s and not re.search('[a-zA-Z]',s) and s.endswith('.')
        a=obs['hf'][u]
        b=obs['hf' if ref=='0' else 'site'][v]
        assert a[-2].lower() in s.lower() and b[-2].lower() in s.lower()
        fem=a[0]=='0'
        if ty=='student':
            assert ('начала обучение.' if fem else 'начал обучение.') in s
            assert ('наставницей стала' if b[0]=='0' else 'наставником стал') in s
        if ty in ('study','science'):
            assert ('переехала в' if fem else 'переехал в') in s
        if ty=='poem':
            assert ('стала поэтессой' if fem else 'стал поэтом') in s
        if int(sec)<0:
            assert s.startswith('В '+y+'-м году ')
        else:
            d=dates.index(day(int(sec)))
            expected='В '+['начале','середине','конце'][d%3]+' '+['весны','лета','осени','зимы'][d//3]+' '+y+'-го года '
            assert s.startswith(expected)
        assert int(r['correct_date'])==1,(r,i)
        stats['generated']+=1
        stats[ty]+=1
        if int(r['candidates'])==1:
            stats[ty+'_unique']+=1
        if int(r['exact_date'])==1:
            stats[ty+'_date']+=1
        if 'ради учёбы.' in s:
            stats['neutral']+=1
 assert len(probes)==1
 stats['types']=len(ids)
 return stats,info
def demonstrate():
 q=W/'screens/tryGenAccess13'
 placed=rows(13,'placements')
 assert [line for line in placed if line[0]=='skip']==[['skip','3692','350','2']]
 assert len(placed)==7
 expected={line[0]:line[-1] for line in rows(13,'created')}
 changed=[]
 for who in ('350','412'):
    a,b=(Page(q/f'{name}{who}.txt') for name in ('before','after'))
    assert len(a.paras)==len(b.paras)
    grid=read(q/f'grid{who}.txt')
    for idx,(left,right) in enumerate(zip(a.paras,b.paras)):
        assert left.links==right.links
        if left.text==right.text:
            continue
        targets=[r for r in placed if r[0]=='placed' and r[2]==who and int(r[3])==idx]
        assert len(targets)==1
        e=targets[0]
        assert right.text==expected[e[1]]==e[-1]
        assert right.text in ' '.join(grid.split()),(idx,right.text)
        changed.append((e[1],right.text))
    def refs(z):
        return [r[5:8] for r in rows(13,z+who)[1:]]
    assert refs('before')==refs('after')
 assert len(changed)==6
 assert rows(13,'followed')[0][1:3]==['1','40']
 assert read(q/'destination.txt').startswith('Киксиосплек,')
 return changed
def other():
 for k,w in [(4,91),(7,20701),(10,20701)]:
  check(k,w)
 fort=Counter(line[0] for line in rows(4,'fort') if line[0] in ('citizen','item'))
 fort.update(Counter(line[1] for line in rows(4,'personality')))
 chat=[line for line in rows(7,'choiceDataMeta') if line[0] in ('greeting','topics','values','rumors')]
 assert len(chat)==160 and len(set(line[3] for line in chat))==32
 assert sum(line[0]=='rumorref' for line in rows(7,'speech'))==30
 assert any(line[0]=='record' and line[3]=='REGULAR_CONVERSATION' and line[6]!='-1' for line in rows(10,'utterances'))
 assert (fort["needs"],fort["emotions"],fort["values"])==(152,7,28)
 return fort
if __name__=='__main__':
 ex=demonstrate()
 print(ex[-1])
 print(other())
 stats,info=measure()
 print(stats)
 print(info)
 savejson(HERE/'measured.json',dict(stats=stats,worlds=info,examples=ex))

"""Verify daily life events against an independent survey of the same four worlds."""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from history_rows import glob_pages
from leg_corpus import Page
from omegat_project import pairs
from staging.generator.survey import TRIALS, load
from test_careers import FEMALE, matches
from test_chronicle_live import dates
from test_site_forms import places as site_forms

STATES={('settler','none'):'settled in {1}',('settler','flight'):'fled to {1}',
        ('visitor','none'):'visited {1}',('visitor','gather_information'):'visited {1} to gather information.',
        ('visitor','on_a_pilgrimage'):'visited {1} on a pilgrimage.'}
ENGLISH={k:v for kind,k,v in pairs() if kind=='occupation'}
JOBS={'ANIMAL_CARETAKER':'ветеринар','MERCHANT':'торговец','CHEESE_MAKER':'сыровар',
      'SCOUT':'scout','STANDARD':''}


def facts(props,events):
    def title(code):
        name=props['profession'][code]
        if name in JOBS:
            return JOBS[name]
        return ENGLISH.get(name.lower().replace('_',' '))
    for e in events:
        if e.get('site','-1')=='-1':
            continue
        if e['kind']=='CHANGE_HF_STATE':
            kind=props['whereabouts_type'][e['state']],props['history_event_reason'][e['reason']]
            if kind not in STATES:
                continue
            yield e,STATES[kind],None
        if e['kind']!='CHANGE_HF_JOB':
            continue
        a,b=title(e['old_job']),title(e['new_job'])
        if a is None or b is None or a==b:
            continue
        if not a:
            action=f'became a {b} in {{1}}'
        elif not b:
            action=f'stopped being a {a} in {{1}}'
        else:
            action=f'gave up being a {a} to become a {b} in {{1}}'
        yield e,action,(a,b)


def career(a,b,verb,female):
    def valid(label,text,case):
        label='разведчик' if label=='scout' else label
        return matches(label,text,case)==('feminine' if female and label in FEMALE else 'regular')
    became='стала ' if female else 'стал '
    stopped='перестала ' if female else 'перестал '
    left='оставила работу ' if female else 'оставил работу '
    if a in ('преступник','паломник','монах','пророк'):
        left=stopped+'быть '
    if not a:
        return verb.startswith(became) and valid(b,verb[len(became):],'ablt')
    if not b:
        start=stopped+('быть ' if left==stopped+'быть ' else 'работать ')
        return verb.startswith(start) and valid(a,verb[len(start):],'ablt')
    if not verb.startswith(left):
        return False
    old,sep,new=verb[len(left):].partition(' и '+became)
    return sep and valid(a,old,'ablt' if left==stopped+'быть ' else 'gent') and valid(b,new,'ablt')


def inspect(n,trial):
    base=next(q for k,world,q in TRIALS if k==n)
    props,objects,events,get=load(n)
    idx={key:{t[2]:t[3] for t in get('properties') if t[:2]==['ui',key]} for key in ('site','hf')}
    places=site_forms(base,{v:k for k,v in idx['site'].items()})
    # The game's independent name renderer supplies the phonetic form.
    # A generated kobold first name is the only name in this kind of record.
    captions={line.split('\t')[0]:line.split('\t')[-1] for line in
              read(W/'screens'/base/'pages.txt').split('\n') if line}
    kobolds={u:captions['lex1p'+pos].partition(',')[0] for pos,u in idx['hf'].items()
             if objects['race'].get(objects['hf'][u][1],[''])[0]=='KOBOLD'}
    origins=collections.defaultdict(list)
    for e,action,roles in facts(props,events):
        stamp,when=dates(e['y'],e['s'])
        origins[e['hfid'],e['site'],stamp,action].append((e['id'],when,roles))
    stats=collections.Counter()
    seen=collections.defaultdict(set)
    missed=[]
    errors=[]
    directory=W/'screens'/trial
    assert read(directory/'status.txt').strip().endswith('test finished')
    for f in glob_pages(directory, 'lex[12]p*.txt'):
        current=Page(f)
        control=Page(W/'screens'/base/f.name)
        assert len(current.paras)==len(control.paras)
        bio=f.name.startswith('lex1')
        own=idx['hf' if bio else 'site'][f.stem[5:]]
        for number,(p,q) in enumerate(zip(current.paras,control.paras)):
            t=q.raw.partition(', {0} ')
            if not t[1] or '{1}' not in t[2] or len(q.links)!=2:
                continue
            u=next((x for kind,x in q.links if kind=='0'),None)
            v=next((x for kind,x in q.links if kind=='1'),None)
            if not u or not v or (u if bio else v)!=own:
                continue
            m=re.fullmatch(r'In (?:the (early |mid|late )(spring|summer|autumn|winter) of )?(\d+)',t[0])
            if not m:
                continue
            season=('spring','summer','autumn','winter').index(m[2]) if m[2] else None
            moment=-1 if season is None else season*100800+('early ','mid','late ').index(m[1])*33600+1
            date=dates(m[3],moment)[0]
            action=t[2].replace(' an ',' a ').replace('Разносчик','разносчик')
            group=origins.get((u,v,date,action))
            if not group:
                continue
            assert p.links==q.links
            if len(group)>1:
                stats['ambiguous']+=1
                assert not p.text.startswith(group[0][1]+' '),(f.stem,p.text)
                continue
            eid,stamp,role=group[0]
            person=objects['hf'][u]
            home=objects['site'][v][-2]
            actor=person[-2]
            race=objects['race'][person[1]][1]
            if u in kobolds and person[6]==actor==person[-1]:
                stats['kobold names']+=1
                actor=kobolds[u]
            female=person[0]=='0'
            if (person[0] not in ('0','1') or v not in places or
                not all(re.fullmatch('[А-ЯЁа-яё -]+',s) for s in (actor,home)) or
                not bio and re.search('[a-zA-Z]',race)):
                stats['unverified identity']+=1
                continue
            def cap(text):
                return ' '.join(w[:1].upper()+w[1:] for w in text.split(' '))
            first=stamp+' '+cap(actor)+('' if bio else f' ({race})')+' '
            end=' '+places[v][0 if action=='fled to {1}' else 1]+' '+cap(home)+'.'
            if action.endswith('to gather information.'):
                end=end[:-1]+', чтобы собрать сведения.'
            if role:
                kind='change' if all(role) else ('start' if role[1] else 'stop')
            else:
                kind='settle' if action.startswith('settled') else 'flee' if action.startswith('fled') else 'visit'
            if not p.text.startswith(stamp+' '):
                missed.append((f.stem,number,eid,kind,action,p.text))
                continue
            text=p.text[len(first):-len(end)]
            match=p.text.startswith(first) and p.text.endswith(end)
            if role:
                match=match and career(*role,text,female)
            else:
                wanted={'settle':('поселился','поселилась'),'flee':('бежал','бежала'),
                        'visit':('побывал','побывала')}[kind][female]
                if action.endswith('on a pilgrimage.'):
                    wanted='во время паломничества '+wanted
                match=match and text==wanted
            if not match:
                errors.append((f.stem,number,eid,action,first,end,p.text))
            view='bio' if bio else 'site'
            assert eid not in seen[view],(eid,view)
            seen[view].add(eid)
            stats[view+' '+kind]+=1
            stats['women' if female else 'men']+=1
    stats['both views']=len(seen['bio'] & seen['site'])
    stats['unique events']=len(seen['bio'] | seen['site'])
    print(trial,dict(stats),'failures',len(errors),'fallbacks',len(missed))
    write(REP/f'life-{trial}.tsv',to_tsv(errors))
    write(REP/f'life-fallback-{trial}.tsv',to_tsv(missed))
    savejson(REP/f'life-{trial}.json',stats)
    for sample in errors[:3]+missed[:2]:
        print(sample)
    return not errors and not missed and stats['both views']>0


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([inspect(int(i),t) for i,t in (s.split(':') for s in sys.argv[1:])])

"""Verify both participants' Legends pages against the archived DF event IDs.

Use the unmodified English link order to identify a row, not its Russian
wording. The two orientations of a marriage or mentorship are separate
checks on one historical event. Occupation decisions also appear at a site.
"""

import collections
import itertools
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_site_forms import ORIGINS, title

PREVIOUS={3:'tryWorldBook34',6:'tryWorldBook35',8:'tryWorldBook36',9:'tryBook45'}
EXPECTED={3:588,6:711,8:125,9:36}
START='began an apprenticeship under'
TEACH='became the master of'
LEAVE='ceased being the apprentice of'
STOP='ceased being the master of'
ROLES={'MERCENARY':'mercenary','SNATCHER':'baby-snatcher','THIEF':'thief'}
VERBS={
    'married':('вступил в брак с','вступила в брак с'),
    'divorced':('развёлся с','развелась с'),
    TEACH:('стал наставником','стала наставницей'),
    STOP:('перестал быть наставником','перестала быть наставницей'),
    LEAVE:('перестал быть учеником','перестала быть ученицей'),
    'mercenary':('решил стать наёмником и действовать','решила стать наёмницей и действовать'),
    'thief':('решил стать вором и действовать','решила стать воровкой и действовать'),
    'baby-snatcher':('решил похищать детей, действуя','решила похищать детей, действуя'),
}


def source_date(e):
    if int(e['s'])<0:
        return 'In '+e['y']+','
    season,t=divmod(int(e['s']),100800)
    prefix=('early ','mid','late ')[max(0,t-1)//33600]
    name=('spring','summer','autumn','winter')[season]
    return f"In the {prefix}{name} of {e['y']},"


def rows_for(e,props):
    if e['kind']=='CHANGE_HF_JOB':
        occupation=ROLES.get(props['profession'][e['new_job']])
        if occupation and int(e['site'])>=0:
            verb=f'decided to become a {occupation}, operating out of'
            yield 'hf',e['hfid'],e['hfid'],e['site'],verb,occupation
            yield 'site',e['site'],e['hfid'],e['site'],verb,occupation
        return
    if e['kind'] not in ('ADD_HF_HF_LINK','REMOVE_HF_HF_LINK'):
        return
    first,last=e['hf'],e['hf_target']
    kind=props['histfig_hf_link_type'][e['type']]
    if kind=='SPOUSE':
        a=b='married' if e['kind'].startswith('ADD') else 'divorced'
    elif kind in ('MASTER','APPRENTICE','FORMER_MASTER','FORMER_APPRENTICE') and e['kind'].startswith('ADD'):
        if kind.endswith('APPRENTICE'):
            first,last=last,first
        a,b=(LEAVE,STOP) if kind.startswith('FORMER') else (START,TEACH)
    else:
        return
    yield 'hf',first,first,last,a,a
    yield 'hf',last,last,first,b,b


def pieces(paragraph):
    return [(kind,key,' '.join(x[-1] for x in group)) for (_,kind,key),group in
            itertools.groupby(paragraph.bag,lambda row:row[5:8])]


def form(base,female,instrumental):
    """Check that the name retains the native roots and the required ending."""
    def inflected(word):
        if word.endswith('а') and word[-2:-1] in 'бвгджзклмнпрстфхцчшщ':
            ending=('ей' if word[-2] in 'жчшщц' else 'ой') if instrumental else ('и' if word[-2] in 'гкхжчшщ' else 'ы')
            return word[:-1]+ending
        if word.endswith('я'):
            return word[:-1]+('ей' if instrumental else 'и')
        if not female:
            if word[-1] in 'бвгджзклмнпрстфхцчшщ':
                return word+('ом' if instrumental else 'а')
            if word[-1] in 'ьй':
                return word[:-1]+('ем' if instrumental else 'я')
        return word
    return ' '.join(inflected(w) for w in base.split())


def check(n,trial):
    props,objects,events,get=load(n)
    base=next(q for k,world,q in TRIALS if k==n)
    directory=W/'screens'/trial
    assert read(directory/'status.txt').strip().endswith('test finished')
    reference=W/'screens'/base
    prior=W/'screens'/PREVIOUS[n]
    index={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','site')}
    headers={s.split('\t')[0]:s.split('\t')[-1] for s in read(reference/'pages.txt').split('\n') if s}
    def name(key):
        person=objects['hf'][key]
        raw=person[-2]
        if objects['race'][person[1]][0]=='KOBOLD' and raw==person[6]:
            return headers['lex1p'+index['hf'][key]].partition(',')[0]
        return raw.title()
    requested=collections.defaultdict(list)
    for event in events:
        for kind,owner,actor,target,action,mode in rows_for(event,props):
            path=('lex1p' if kind=='hf' else 'lex2p')+index[kind][owner]+'.txt'
            column='1' if mode in ROLES.values() else '0'
            requested[path].append((event,actor,target,action,mode,column))
    stats=collections.Counter()
    seen=collections.Counter()
    errors=[]
    for path,entries in requested.items():
        src,out,old=(Page(d/path) for d in (reference,directory,prior))
        assert len(src.paras)==len(out.paras)==len(old.paras)
        mapping=collections.defaultdict(list)
        for i,p in enumerate(src.paras):
            if len(p.links)!=2:
                continue
            u=pieces(p)
            if len(u)==4:
                mapping[u[0][2],u[1][:2],u[2][2],u[3][:2]].append(i)
        for e,actor,target,action,mode,column in entries:
            key=source_date(e),('0',actor),action,(column,target)
            matches=mapping.get(key,[])
            if len(matches)!=1:
                errors.append(('placement',path,e['id'],key,matches))
                continue
            i=matches[0]
            before,priorrow,after=src.paras[i],old.paras[i],out.paras[i]
            assert before.links==after.links
            assert [x[:2] for x in pieces(before)]==[x[:2] for x in pieces(after)]
            person=objects['hf'][actor]
            female=person[0]=='0'
            who=name(actor)
            if path.startswith('lex2'):
                who+=' ('+objects['race'][person[1]][1]+')'
            when=dates(e['y'],e['s'])[1]
            if column=='1':
                place=title(reference/('lex2p'+index['site'][target]+'.txt'))
                other=ORIGINS[place]+' '+objects['site'][target][-2].title()
                verb=VERBS[mode][female]
            elif mode==START:
                verb=('начала обучение. Её ' if female else 'начал обучение. Его ')+(
                    'наставницей стала' if objects['hf'][target][0]=='0' else 'наставником стал')
                other=name(target)
            else:
                partner=objects['hf'][target]
                indirect=mode in ('married','divorced')
                other=form(name(target),partner[0]=='0',indirect)
                shown=pieces(priorrow)[3][2]
                prefix=re.match('^([а-яё -]+) [А-ЯЁ]',shown)
                if prefix:
                    text=prefix[1].replace('спутницой ','спутницей ')
                    other=text+' '+other
                    stats['preserved descriptors']+=1
                verb=VERBS[mode][female]
                if indirect and re.match('[сзшж][бвгджзйклмнпрстфхцчшщ]',other,re.I):
                    verb+='о'
                    stats['со']+=1
            expected=f'{when} {who} {verb} {other}.'
            if after.text!=expected:
                errors.append(('text',path,i,e['id'],expected,after.text))
            stats[mode]+=1
            stats['women' if female else 'men']+=1
            if after.text!=priorrow.text:
                stats['updated rows']+=1
            seen[e['id']]+=1
    stats['both sides']=sum(v==2 for v in seen.values())
    stats['events']=len(seen)
    print(trial,dict(stats),'failures',len(errors))
    write(REP/f'relations-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'relations-{trial}.json',stats)
    for row in errors[:3]:
        print(row)
    return not errors and stats['both sides']==len(seen)==EXPECTED[n]


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(int(n),t) for n,t in (s.split(':') for s in sys.argv[1:])])

"""Follow exact position IDs from DF events to both the biography and the group."""

import re
import sys
from collections import Counter, defaultdict

from common import REP, W, read, savejson, to_tsv, write
from edits.t_english import nominative
from history_rows import glob_pages, page_file
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_duties_live import PRIOR, PROBE
from test_places_live import captions
from test_relations_live import pieces, source_date

EXPECTED={3:(682,9),6:(894,27),8:(326,3),9:(121,0)}
GROUP={
    '0':('цивилизации','в цивилизации'),'1':('сообщества','в сообществе'),
    '4':('банды','в банде'),'5':('религиозной общины','в религиозной общине'),
    '6':('отряда наёмников','в отряде наёмников'),'7':('общины изгоев','в общине изгоев'),
    '9':('торговой компании','в торговой компании'),'10':('гильдии','в гильдии'),
}
PREFIX='верховный главный королевский старший торговый полевой'.split()


def role(name,code,gender):
    if code in ('PRIEST','HIGH_PRIEST'):
        return '«'+name+'»',1
    if name in ('босс','хозяин'):
        name='главарь' if code=='CUSTOM_BANDIT_LEADER' else 'глава'
    if gender==1 and name=='послушник':
        return 'послушницей',1
    words=name.split()
    count=1+(words[0] in PREFIX)
    for i,w in enumerate(words[:count]):
        if w=='молотодварф':
            words[i]='молотодварфом'
        else:
            lemma=nominative(w,('NOUN','ADJF','PRTF'))
            assert lemma,name
            words[i]=lemma.inflect({'sing','ablt'}).word
    return ' '.join(words),int(count<len(words) or name=='послушник')


def matching(raw):
    t=pieces(raw)
    if len(t) not in (4,7) or [a[0] for a in t[:4]]!=['-1','0','-1','6']:
        return
    if not (v:=re.fullmatch(r'(became|ceased to be) (?:a|an|the) (.+) of',t[2][2])):
        return
    return t[0][2],t[1][1],t[3][1],v[2],v[1]=='became'


def check(n,trial):
    props,objs,events,get=load(n)
    home=W/'screens'
    src=home/next(f for k,w,f in TRIALS if k==n)
    prior,dest,probe=home/PRIOR[n],home/trial,home/f'tryGenAccess{PROBE[n]}'
    assert read(dest/'status.txt').strip().endswith('test finished')
    headers=captions(prior,n)
    pages={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','entity')}
    titles={u:headers['lex1p'+pos].partition(',')[0] for u,pos in pages['hf'].items()}
    groups={u:headers['lex7p'+pos] for u,pos in pages['entity'].items()}
    rows=[line.split('\t') for line in read(probe/'offices.txt').split('\n') if line.startswith('post\t')]
    posts={(v[1],v[5]):v for v in rows if v[3]=='own'}
    jobs={}
    stats=Counter()
    for e in events:
        if e['kind'] not in ('ADD_HF_ENTITY_LINK','REMOVE_HF_ENTITY_LINK') or e['link_type']!='10':
            continue
        pos=posts[e['civ'],e['position_id']]
        sex=objs['hf'][e['histfig']][0]
        title=pos[{'0':11,'1':10,'-1':9}[sex]] or pos[9]
        start=e['kind']=='ADD_HF_ENTITY_LINK'
        key=source_date(e),e['histfig'],e['civ'],title,start
        assert key not in jobs,key
        jobs[key]=e,pos[6],pos[2]
        stats['appointed' if start else 'left']+=1
    found=defaultdict(set)
    failures=[]
    for f in glob_pages(src, 'lex[17]p*.txt'):
        if f.stem not in headers:
            continue
        data=page_file(f).read_bytes()
        if b'became' not in data and b'ceased' not in data:
            continue
        entries=[(i,k) for i,p in enumerate(Page(f).paras) if ' {0} ' in p.raw and '{6}' in p.raw and (k:=matching(p)) in jobs]
        if not entries:
            continue
        before=Page(prior/f.name)
        after=Page(dest/f.name)
        for i,k in entries:
            stamp,hf,civ,title,start=k
            e,code,org=jobs[k]
            assert f.stem in ('lex1p'+pages['hf'][hf],'lex7p'+pages['entity'][civ])
            assert f.stem not in found[k],(k,f.stem,i)
            found[k].add(f.stem)
            orig,current=pieces(before.paras[i]),pieces(after.paras[i])
            assert [v[:2] for v in orig]==[v[:2] for v in current],(f.stem,i,k)
            sex,race=objs['hf'][hf][:2]
            gender=int(sex=='0')
            subject=titles[hf]
            if sex=='-1':
                label=objs['race'][race][1]
                gender={'сиреневое исчадие':2,'дьявол цвета морской волны':0}[label]
                subject=label+' по имени '+subject
            elif m:=re.match('^([а-яё -]+) [А-ЯЁ]',orig[1][2]):
                subject=m[1]+' '+subject
            if len(orig)==6:
                assert e['appointer_hfid']==orig[1][1]=='303' and hf==e['promise_to_hfid']=='653'
                assert orig[3][1]==hf and orig[5][1]==civ and code=='CUSTOM_LAW_MAKER_2'
                assert titles[hf]=='Апуг Куиспепистра'
                subject=orig[1][2].rstrip(',')
                verb='сдержал обещание и назначил '+('человека ' if f.stem[3]=='7' else '')+'Апуг Куиспепистру'
                label='баронесса'
                stats['promise']+=1
            else:
                assert orig[1][1]==hf and orig[3][1]==civ and len(orig)==4
                label='глава' if orig[2][2]=='становится главой' else orig[2][2].split('«')[1].split('»')[0]
                forms=('стал','стала','стало') if start else ('перестал быть','перестала быть','перестало быть')
                if code in ('PRIEST','HIGH_PRIEST'):
                    forms=('получил титул','получила титул','получило титул')
                    stats['religious title']+=1
                verb=forms[gender]
            position,case=role(label,code,gender)
            group=groups[civ].split('"')[1] if '"' in groups[civ] else groups[civ].split(',')[0]
            text=' '.join((dates(e['y'],e['s'])[1],subject,verb,position,GROUP[org][case],'«'+group+'».'))
            result=after.paras[i].text
            if result!=text:
                failures.append((f.stem,i,e['id'],title,text,result))
            stats['views']+=1
            stats[('male','female','neuter')[gender]]+=1
    for k,(e,*_) in jobs.items():
        if len(found[k])!=2:
            failures.append(('views',e['id'],k,found[k]))
    write(REP/f'offices-{trial}.tsv',to_tsv(failures))
    savejson(REP/f'offices-{trial}.json',stats)
    print(trial,dict(stats),'failures',len(failures))
    for report in failures[:2]:
        print(report)
    assert (stats['appointed'],stats['left'])==EXPECTED[n] and stats['views']==2*len(jobs) and not failures


if __name__=='__main__':
    assert len(sys.argv)>1
    for arg in sys.argv[1:]:
        n,t=arg.split(':')
        check(int(n),t)

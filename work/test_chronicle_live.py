"""Verify event placement against the independent survey and pre-integration captures."""

import collections
import csv
import sys

from common import W, read
from history_rows import page_file
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_site_forms import places as site_forms

PREVIOUS=['tryWorldBook13','tryWorldBook14','tryWorldBook9','tryBook16']
LEGACY_LOC={'1':('в тёмную крепость','в тёмной крепости'),'3':('в горную крепость','в горной крепости'),
            '4':('в эльфийское поселение','в эльфийском поселении'),'5':('в селение','в селении')}


def dates(year,seconds):
    """Derive both displayed dates independently from the archived ticks."""
    if int(seconds)<0:
        return f'В {year} году',f'В {year}-м году'
    season,time=divmod(int(seconds),100800)
    part=max(time-1,0)//33600
    phase=('начале','середине','конце')[part]
    month=('весны','лета','осени','зимы')[season]
    stamp=[['Ранней весной','Ранним летом','Ранней осенью','Ранней зимой'],
           ['В середине '+m for m in ['весны','лета','осени','зимы']],
           ['Поздней весной','Поздним летом','Поздней осенью','Поздней зимой']][part][season]
    return f'{stamp} {year} года',f'В {phase} {month} {year}-го года'


def links(path):
    return [s.split(b'\t')[2:8] for s in page_file(path).read_bytes().split(b'\n')[1:] if s.count(b'\t')>=8]


def check(trial,n,example,old,short=False):
    props,obs,events,get=load(n)
    screens=W/'screens'
    folder=screens/trial
    assert (folder/'summary.json').is_file() and read(folder/'status.txt').strip().endswith('test finished')
    logs=read(folder/'stderr.log')
    assert all(t not in logs for t in ('ru-local: ','stack traceback','chronicle.lua:','legends.lua:'))
    index={hf:pos for tag in get('properties') if tag[:2]==['ui','hf'] for pos,hf in [tag[2:4]]}
    places={site:pos for tag in get('properties') if tag[:2]==['ui','site'] for pos,site in [tag[2:4]]}
    labels=site_forms(old,places)
    expected=[s.split('\t') for s in read(screens/f'tryGenAccess{example}/created.txt').split('\n') if s]
    matched=W/'staging/generator'/f'match{n}.tsv'
    with matched.open(encoding='utf8') as f:
        matches={r['id']:r for r in csv.DictReader(f,delimiter='\t')}
    pages={}
    stats=collections.Counter()
    errors=[]
    def visit(pos):
        if pos not in pages:
            src=screens/old/f'lex1p{pos}.txt'
            out=folder/src.name
            a,b=Page(src),Page(out)
            assert len(a.paras)==len(b.paras) and links(src)==links(out),(trial,pos,'word slots or link targets changed')
            pages[pos]=(a,b)
        return pages[pos]
    used=set()
    for eid,kind,year,sec,u,ref,v,text in expected:
        p=matches[eid]
        pos=index[u]
        assert pos==p['match_idx'] and p['correct_date']=='1'
        if short and pos not in ('350','412'):
            continue
        oldpage,page=visit(pos)
        number=int(p['match_para'])
        a,b=oldpage.paras[number],page.paras[number]
        # The first experiment only knew the broad site type. Use the actual
        # heading as the independent reference for its current subtype.
        if ref=='1':
            site_name=obs['site'][v][-2].title()
            form=1 if kind=='poem' else 0
            previous=LEGACY_LOC[obs['site'][v][0]][form]+' '+site_name
            assert text.count(previous)==1,(kind,text,site_name)
            text=text.replace(previous,labels[v][form]+' '+site_name)
        assert (pos,number) not in used
        used.add((pos,number))
        if a.text==text or b.text!=text:
            errors.append((eid,pos,number,text,b.text))
        assert a.links==b.links==collections.Counter([('0',u),(ref,v)])
        assert text.startswith('В ') and b.text.count(year)>=1
        actor=obs['hf'][u][-2].title()
        other=obs['hf' if ref=='0' else 'site'][v][-2].title()
        target=index[v] if ref=='0' else places[v]
        header=Page(screens/old/f'lex{int(ref)+1}p{target}.txt').title
        assert page.title.startswith(actor) and header.startswith(other),(eid,page.title,header,actor,other)
        if pos!=u:
            stats['distinct UI index']+=1
        stats[kind]+=1
        stats['checked']+=1
    # A refusal is printed in the seeker's bio, with the teacher's link first.
    # Do not let two identical requests on the same date consume the same row.
    for e in events:
        if e['kind']!='HF_RELATIONSHIP_DENIED' or e['type']!='40' or e['reason.type']!='49':
            continue
        u,v,site=e['seeker_hf'],e['target_hf'],e['site']
        pos=index[u]
        if short and pos not in ('350','412'):
            continue
        a,b=visit(pos)
        p=matches[e['id']]
        if p['correct_date']!='1':
            original=dates(e['y'],e['s'])[0]
            which=[i for i,x in enumerate(a.paras) if x.text.startswith(original+' ') and
                   'отказывается брать' in x.text and x.links==collections.Counter([('0',v),('1',site),('0',u)])]
            assert len(which)==int(p['correct_date'])>1 and all(a.paras[i].text==b.paras[i].text for i in which),(pos,which)
            stats['ambiguous refused events']+=1
            continue
        i=int(p['match_para'])
        original,actual=a.paras[i],b.paras[i]
        assert original.links==actual.links==collections.Counter([('0',v),('1',site),('0',u)])
        teacher=obs['hf'][v]
        student=obs['hf'][u]
        t=actual.text
        required=[teacher[-2].title(),student[-2].title(),labels[site][1]+' '+obs['site'][site][-2].title(),
                  'предпочла работать' if teacher[0]=='0' else 'предпочёл работать',
                  'У неё' if teacher[0]=='0' else 'У него',
                  'хотела учиться' if student[0]=='0' else 'хотел учиться',
                  'получила отказ.' if student[0]=='0' else 'получил отказ.']
        if not all(x in t for x in required):
            errors.append((e['id'],pos,i,required,t))
        stats['refusal']+=1
    print(trial,dict(stats),'failures',len(errors))
    for e in errors[:3]:
        print(*e)
    if short:
        assert stats['checked']==7
        destination=Page(folder/'destination.txt')
        assert destination.title.startswith('Киксиосплек')
        bio=visit('412')[1]
        assert bio.paras[0].text.startswith('Миструм Кандошал — человек.')
        lead='В начале зимы 4-го года угрюмый человек Дисем Бекордону '
        assert bio.paras[1].text==lead+'напал на Миструм Кандошал.'
        assert bio.paras[2].text==lead+'сразился с Миструм Кандошал. Его противница потерпела поражение, но ушла невредимой.'
        assert destination.paras[0].text=='Киксиосплек — селение.'
        for i,j,text in [
            (9,76,'В начале лета 22-го года Миструм Кандошал переехала в селение Киксиосплек, чтобы быть ближе к наставнику.'),
            (10,84,'В конце весны 24-го года Миструм Кандошал написала сочинение «Ветер предрекает» в селении Киксиосплек.'),
            (12,92,'В начале зимы 25-го года Миструм Кандошал написала сочинение «Сердитые обиталища» в селении Киксиосплек.')]:
            assert bio.paras[i].text==text
            assert destination.paras[j].text==text.replace('Кандошал','Кандошал (человек)')
            assert bio.paras[i].links==destination.paras[j].links==collections.Counter([('0','412'),('1','40')])
    else:
        assert stats['checked']==len(expected)
    assert not errors


if __name__=='__main__':
    args=sys.argv[1:]
    assert 1<=len(args)<=4
    for i,trial in enumerate(args):
        check(trial,TRIALS[i][0],13+i,PREVIOUS[i],trial.startswith('checkChronicle'))

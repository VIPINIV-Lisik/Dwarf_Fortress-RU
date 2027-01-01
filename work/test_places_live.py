"""Identify place and journey events by DF IDs, not by Russian keywords.

The same fact appears under several headings. Original history data,
English page layout and the new capture of the structure sub-ID each
contribute an independent part of the key.
"""

import collections
import re
import sys

from common import REP, W, read, savejson, to_tsv, write
from history_rows import glob_pages, page_file
from leg_corpus import Page
from staging.generator.survey import TRIALS, load
from test_chronicle_live import dates
from test_duels_live import name_case
from test_generated_entities import ACTION_CAPTIONS, POSSESSIVES, action_caption
from test_relations_live import pieces, source_date
from test_site_forms import FORMS, ORIGINS, title

PRIOR={3:'tryWorldBook52',6:'tryWorldBook53',8:'tryWorldBook54',9:'tryBook55'}
NAMES={3:62,6:61,8:63,9:64}
BUILDINGS={3:68,6:69,8:67,9:66}
ACCUSATIVE={0:'медовый зал',1:'крепость',2:'храм',3:'тёмную башню',4:'рынок',5:'гробницу',
            6:'подземелье',7:'шпиль преисподней',8:'таверну',9:'библиотеку',10:'счётный двор',
            11:'зал гильдии',12:'башню',13:'больницу'}
# Site foundations, buildings, abductions, region moves, layers, paired careers.
EXPECTED={3:(130,87,150,214,75,75),6:(113,80,182,254,75,88),
          8:(59,27,6,113,75,16),9:(11,2,28,40,12,4)}
ORGANISATIONS={'0':'цивилизация','1':'община','5':'религиозная община','9':'торговая компания','10':'гильдия'}


def identify(p,tag,structures):
    text=p.raw
    if text.endswith('{6} of {6} founded {1}'):
        kind='founded'
    elif text.endswith('{6} of {6} constructed {1}'):
        kind='fort'
    elif text.endswith('{6} of {6} constructed {7} in {1}'):
        kind='built'
    elif text.endswith('{6} constructed {7} in {1}'):
        kind='independent'
    elif text.endswith('{0} abducted {0} from {1}'):
        kind='take'
    elif text.endswith('{0} was abducted from {1} by {0}'):
        kind='taken'
    elif text.endswith('{0} began wandering {4}'):
        kind='roam'
    elif text.endswith('{0} settled in {4}'):
        kind='settle'
    elif text.endswith('{0} began wandering {5}'):
        kind='depths'
    elif text.endswith('{0} began wandering the wilds.'):
        kind='wild'
    else:
        return
    t=pieces(p)
    links=[a[1] for a in t if a[0]!='-1']
    if kind in ('built','independent'):
        slot=next(row[5] for row in p.bag if row[6]=='7')
        site,sub=structures[tag,slot]
        assert links[-2:]==[site,site],(tag,links,site)
        links[-1]=sub
    if kind=='taken':
        kind='take'
        links=links[2],links[0],links[1]
    return (kind,t[0][2],*links)


def keys(e,objs):
    kind=e['kind']
    stamp=source_date(e)
    if kind=='HIST_FIGURE_ABDUCTED':
        return ('take',stamp,e['snatcher'],e['target'],e['site'])
    if kind in ('CREATED_SITE','CREATED_BUILDING') and e['builder_hf']=='-1':
        a,b,place=e['site_civ'],e['civ'],e['site']
        if kind=='CREATED_SITE':
            if '-1' in (a,b):
                return
            return ('fort' if objs['site'][place][0]=='8' else 'founded',stamp,a,b,place)
        if '-1' in (a,b):
            return ('independent',stamp,b if a=='-1' else a,place,e['structure'])
        return ('built',stamp,a,b,place,e['structure'])
    if kind!='CHANGE_HF_STATE' or e['reason']!='-1' or e['site']!='-1':
        return
    if e['state'] not in ('0','1'):
        return
    if e['layer']!='-1':
        return ('depths',stamp,e['hfid'],e['layer'])
    if e['region']=='-1':
        return ('wild',stamp,e['hfid'])
    return ('roam' if e['state']=='0' else 'settle',stamp,e['hfid'],e['region'])


def captions(path,world=None):
    headers={r[0]:r[-1] for line in read(path/'pages.txt').split('\n') if line for r in [line.split('\t')]}
    # Keep the independent pre-1.0.3 headings for event checks. Apply only the
    # reviewed possessives and action endings to those historical names.
    for (n,page),expected in POSSESSIVES.items():
        if n!=world:
            continue
        prefix,old,rest=headers[page].split('"',2)
        assert old.split()[1:]==expected.split()[1:],(n,page,old,expected)
        headers[page]=prefix+'"'+expected+'"'+rest
    for n,page in ACTION_CAPTIONS:
        if n!=world:
            continue
        prefix,old,rest=headers[page].split('"',2)
        headers[page]=prefix+'"'+action_caption(n,page,old)+'"'+rest
    return headers


def checks(n,trial):
    props,objs,events,get=load(n)
    home=W/'screens'
    src=home/next(f for k,w,f in TRIALS if k==n)
    prior=home/PRIOR[n]
    dest=home/trial
    status=read(dest/'status.txt')
    assert status.strip().endswith('test finished') and 'ERROR' not in status
    structure_links={}
    for line in read(dest/'structureLinks.txt').strip().split('\n'):
        page,slot,site,structure=line.split('\t')
        structure_links[page,slot]=(site,structure)
    tags=captions(prior,n)
    structure_rows=[line.split('\t') for line in read(home/f'tryGenAccess{BUILDINGS[n]}/structures.txt').split('\n') if line]
    kind_by_id={(r[1],r[2]):int(r[4]) for r in structure_rows if r[0]=='structure'}
    page_by_id={(r[2],r[3]):'lex8p'+r[1] for r in structure_rows if r[0]=='index'}
    idx={k:{r[3]:r[2] for r in get('properties') if r[:2]==['ui',k]} for k in ('hf','entity','site')}
    figures={key:tags['lex1p'+pos].partition(',')[0] for key,pos in idx['hf'].items()}
    entity={key:tags['lex7p'+pos].split('"')[1] for key,pos in idx['entity'].items() if '"' in tags['lex7p'+pos]}
    regions={r[2]:tags['lex5p'+r[1]].split('"')[1] for row in read(home/f'tryGenAccess{NAMES[n]}/subjects.txt').split('\n')
             if row.startswith('map\t') for r in [row.split('\t')]}
    site_types={k:title(prior/f'lex2p{v}.txt') for k,v in idx['site'].items()}
    sites={k:tags['lex2p'+v].partition(',')[0] for k,v in idx['site'].items()}
    index={}
    for i,e in enumerate(events):
        key=keys(e,objs)
        if not key:
            continue
        assert key not in index,(key,e)
        if key[0]=='wild':
            b=events[i+1]
            assert b['kind']=='CHANGE_HF_JOB' and int(b['id'])==int(e['id'])+1
            assert all(e[k]==b[k] for k in ('hfid','site','region','layer','y','s'))
            assert props['profession'][b['old_job']]=='STANDARD' and props['profession'][b['new_job']]=='MONSTER_SLAYER'
        index[key]=e
    hits=collections.defaultdict(list)
    errors=[]
    stats=collections.Counter()
    for path in glob_pages(src, 'lex[1256789]p*.txt'):
        if path.stem not in tags:
            continue
        data=page_file(path).read_bytes()
        if not any(w in data for w in (b'founded',b'constructed',b'abducted',b'wandering',b'settled')):
            continue
        tag=path.stem
        targets=[(i,key) for i,p in enumerate(Page(path).paras) if (key:=identify(p,tag,structure_links))]
        if not targets:
            continue
        old=Page(prior/path.name)
        new=Page(dest/path.name)
        assert len(new.paras)==len(old.paras)
        for i,key in targets:
            event=index[key]
            kind,_,u,*args=key
            actual=new.paras[i]
            before=old.paras[i]
            t=pieces(before)
            assert [r[:2] for r in pieces(actual)]==[r[:2] for r in t],(key,i,tag)
            date=dates(event['y'],event['s'])[1]
            parts=[date]
            if kind in ('founded','fort','built','independent'):
                place=event['site']
                typ=site_types[place]
                parts.extend([ORGANISATIONS[objs['civ'][u][0]],'«'+entity[u]+'»'])
                if kind!='independent':
                    parts.extend(['из цивилизации','«'+entity[args[0]]+'»'])
                if kind in ('founded','fort'):
                    parts.extend(['основала' if kind=='founded' else 'возвела',FORMS[typ][0].split(' ',1)[1]])
                else:
                    ident=place,event['structure']
                    if tag.startswith('lex8'):
                        assert tag==page_by_id[ident],(tag,ident)
                    building=ACCUSATIVE[kind_by_id[ident]]
                    caption=tags[page_by_id[ident]]
                    display=caption.split('"')[1] if '"' in caption else caption.partition(',')[0]
                    parts.extend(['возвела',building,'«'+display+'»',FORMS[typ][1]])
                parts.append(sites[place]+'.')
            else:
                sex=objs['hf'][u][0]
                female=sex=='0'
                role=re.match('^([а-яё -]+) [А-ЯЁ]',t[1][2])
                if sex=='-1':
                    parts.append(objs['race'][objs['hf'][u][1]][1])
                    stats['grammatical gender']+=1
                elif role:
                    parts.append(role[1])
                parts.append(figures[u])
                if kind=='take':
                    target,place=args
                    role=re.match('^([а-яё -]+) [А-ЯЁ]',t[3][2])
                    parts.append('похитила' if female else 'похитил')
                    if role:
                        parts.append(role[1])
                    parts.extend([name_case(figures[target],objs['hf'][target][0]=='0',1),
                                  ORIGINS[site_types[place]],sites[place]+'.'])
                elif kind=='wild' and hits[key]:
                    assert hits[key]==[(tag,i-1)],(tag,i,key)
                    parts.append('стала истребительницей чудовищ.' if female else 'стал истребителем чудовищ.')
                else:
                    if kind=='settle':
                        parts.append('поселилась в краю' if female else 'поселился в краю')
                    else:
                        parts.append('отправилась странствовать по' if female else 'отправился странствовать по')
                        if kind=='roam':
                            parts.append('краю')
                    if kind=='wild':
                        parts.append('диким землям.')
                    elif kind=='depths':
                        parts.append('глубинам мира.')
                    else:
                        parts.append('«'+regions[args[0]]+'».')
            required=' '.join(parts)
            if actual.text!=required:
                errors.append((tag,i,event['id'],kind,required,actual.text))
            hits[key].append((tag,i))
            stats[kind]+=1
    counts=collections.Counter()
    for key,ev in index.items():
        kind=key[0]
        views=hits[key]
        pages=sorted(t[0][3] for t in views)
        expected={'founded':'2779','fort':'2779','built':'2778','independent':'278',
                  'wild':'11','roam':'15','settle':'15','depths':'16','take':'112'}[kind]
        if kind=='take' and '9' in pages:
            expected+='9'
        if ''.join(pages)!=expected:
            errors.append(('page count',ev['id'],kind,key,expected,views))
        counts[kind]+=1
    summary=(counts['founded']+counts['fort'],counts['built']+counts['independent'],counts['take'],
             counts['roam']+counts['settle'],counts['depths'],counts['wild'])
    stats['records']=len(index)+counts['wild']
    stats['views']=sum(map(len,hits.values()))
    write(REP/f'places-{trial}.tsv',to_tsv(errors))
    savejson(REP/f'places-{trial}.json',{'events':counts,'stats':stats})
    print(trial,summary,dict(stats),'failures',len(errors))
    for problem in errors[:2]:
        print(problem)
    assert not errors and summary==EXPECTED[n],(summary,EXPECTED[n])


if __name__=='__main__':
    assert len(sys.argv)>1
    for value in sys.argv[1:]:
        n,trial=value.split(':')
        checks(int(n),trial)

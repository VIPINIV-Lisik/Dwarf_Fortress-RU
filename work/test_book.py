"""One complete Legends world. Compare navigation, text, links and numbers."""

import collections
import itertools
import json
import re
import sys

from common import REP, W, read
from evidence import Evidence
from leg_corpus import Page, files, verify

COUNTS=(0,346,18,1,2,20,12,21,4,2)
MODES={6:12,7:6}
def navigation(t,counts=COUNTS,partial=False):
    listing={}
    for s in t.raw('pages').split('\n'):
        if not s:
            continue
        k,kind,ordinal,mode,index,words,title=s.split('\t',6)
        position=int(k[3])
        t.expect(kind==mode==str(MODES.get(position,position)) and
                 ordinal==index==k[5:] and k not in listing and int(words)>0,
                 'wrong tab or position',k,mode,index,words)
        listing[k]=title
    target={f'lex{i}p{j}' for i,n in enumerate(counts) for j in range(n)}
    t.expect((set(listing)<=target if partial else set(listing)==target),'incomplete index',len(listing),len(target))
    t.stats['positions']=len(listing)
    return listing

def compare(trial,reference,counts=COUNTS):
    src,t=Evidence(reference),Evidence(trial)
    expected=navigation(src,counts)
    titles=navigation(t,counts)
    assert src.result('book_reference') and titles.keys()==expected.keys()
    # Check both spellings against the actual parent id and its own heading.
    # The translated surname remains visible there even if the body now
    # uses the original phonetic name.
    people={}
    if reference=='tryBook5':
        for line in read(W/'screens/tryGenAccess9/properties.txt').split('\n'):
            row=line.split('\t')
            if row[:2]!=['ui','hf']:
                continue
            title=expected['lex1p'+row[2]]
            m=re.match('^([^,]+), "([^"]+)", ',title)
            if m:
                people[row[3]]=m.groups()
    verify(trial,reference)
    summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
    t.stats.update({k:summary[k] for k in ('pages','paragraphs','links')})
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss','missing_reference'):
        t.expect(summary.get(k,0)==0,k,summary.get(k))
    for k,a in files(trial):
        b=Page(src.path/a.file.name)
        t.expect(a.title==titles[k] and b.title==expected[k] and len(a.paras)==len(b.paras),
                 'unexpected page',k,a.title,b.title)
        for i,(after,before) in enumerate(zip(a.paras,b.paras)):
            r,e=after.text,before.text
            ok=t.expect
            tag=f'{k}.{i}'
            ok(r and not re.search(r'[a-zA-Z]|\s[.](?: |$)|« | »',r),'text',tag,r)
            for x,y in ['()','[]','«»']:
                ok(r.count(x)==r.count(y),'punctuation',tag,r)
            digits=collections.Counter(re.findall(r'\d+',e))
            ok(not digits-collections.Counter(re.findall(r'\d+',r)),'numbers',tag,e,r)
            ok(re.findall('[♂♀]',r)==re.findall('[♂♀]',e),'sex',tag,e,r)
            t.stats['source numbers']+=sum(digits.values())
            t.stats['sex marks']+=len(re.findall('[♂♀]',e))
            if matched:=re.search(r' was (?:a|an) (.+?) born in (\d+)\. (He|She) was (.+?)\.',e):
                kind,year,sex,parentage=matched.groups()
                owner,pronoun=('Его','Он') if sex=='He' else ('Её','Она')
                ok(f' — {kind}. Год рождения — {year}. {owner} родители' in r,'birth year',tag,e,r)
                t.stats['years of birth']+=1
                if parentage=='of unknown parentage':
                    ok(f'{owner} родители неизвестны.' in r,'unknown',tag,r)
                    t.stats['unknown parents']+=1
                else:
                    found=re.fullmatch(r'the (.*?) of (.+?) and (.+)',parentage)
                    if found:
                        rank,one,two=found.groups()
                        def parents(p):
                            return [(ref,who,' '.join(token[-1] for token in group).rstrip('.'))
                                    for (ref,typ,who),group in itertools.groupby(p.bag,lambda w:w[5:8]) if typ=='0']
                        old,new=parents(before),parents(after)
                        ok([a[2] for a in old]==[one,two] and [a[:2] for a in old]==[a[:2] for a in new],
                           'parent link order',tag,old,new)
                        for orig,changed in zip(old,new):
                            if orig[2]!=changed[2]:
                                ok(people.get(orig[1])==(changed[2],orig[2]),'parent names',tag,orig,changed)
                        label=' и '.join(a[2] for a in new)
                        ok(f'{owner} родители — {label}. {pronoun} их {rank}.' in r,'family',tag,e,r)
                        t.stats['parent pairs']+=1
                    else:
                        ok(False,'unexpected relationship',tag,parentage)
            for raw,part,metric in [
                ('became lovers','влюбляются друг в друга','romances'),
                ('broke up','расстаются','breakups'),
                ('became childhood friends','ещё детьми становятся друзьями','childhood'),
                ('cemented a bond of friendship','скрепляют дружбу','battle friends'),
                ('shared love of athletics','общей любви к спорту','shared interests'),
                ('became infatuated with','влюбляется в','infatuation'),
                ('master of beasts','повелитель зверей','master of beasts'),
                ('(master,','(владыка,','standalone master'),
                ('(chief keeper of the seal,','(главный хранитель печати,','keepers'),
                ('and others were added to','и других погибших','short lists'),
                ('fooled','вводит в заблуждение','identities'),
                (' was shot and killed by ','гибнет от выстрела','passive shot'),
                (' was murdered by ','гибнет от руки убийцы','passive murder'),
                (' after a dream.','вдохновляет сон.','dreams'),
                (' after a nightmare.','вдохновляет кошмар.','nightmares'),
                ('was most often depicted as','Этот образ связывали','depictions'),
                ('recruited монахs','привлекает монахов','recruits')]:
                if raw not in e:
                    continue
                matched=part in r
                if not matched and re.match(r'^В \d+-м году ',r):
                    past={'romances':'влюбились друг в друга.','breakups':'расстались.',
                          'childhood':'подружились ещё в детстве.',
                          'battle friends':'скрепили дружбу в пылу сражения.'}
                    if metric in past:
                        matched=r.endswith(past[metric]) and ' и ' in r
                    if metric=='infatuation':
                        matched=bool(re.search(r' влюбил(?:ся|ась) во? ',r))
                if metric=='identities' and (not matched or (t.path/'aliases.txt').exists()):
                    # The native alias replaces its translated surname. Compare
                    # the civilisation, claimed occupation and first name as
                    # well as the story. test_disguises_live checks both IDs.
                    target=re.search(r' fooled (.+?) into believing (?:he|she) was "the (.+?) of (.+?)"\.',e)
                    roles={'поэт':'местного поэта','танцор':'местного танцора',
                           'пророк':'местного пророка','охотник на монстров':'местную истребительницу чудовищ',
                           'охотник на чудовищ':'местную охотницу на чудовищ'}
                    matched=False
                    if target and target[1]==target[3]:
                        alias=target[2].removeprefix('гоблин the ')
                        for occupation,role in roles.items():
                            if alias.startswith(occupation+' '):
                                first=alias[len(occupation)+1:].split()[0]
                                fragment=' представителей цивилизации «'+target[1]+'», выдав себя за '+role+' по имени '+first+' '
                                matched=bool(re.search(r' обманул[а]?'+re.escape(fragment)+r'[А-ЯЁ][а-яё-]+\.$',r))
                                break
                if metric in ('passive shot','passive murder') and not matched:
                    cause='от выстрела' if metric=='passive shot' else 'от руки'
                    matched=bool(re.match(r'^В .+-[гм](?:о)? год[ау] .+ погиб(?:ла)? '+cause+r' .+ (?:в|на) .+\.$',r))
                if metric=='master of beasts' and ' became the master of beasts of ' in e:
                    matched=matched or bool(re.match(
                        r'^В .+-(?:го года|м году) .+ стал[ао]? повелителем зверей в цивилизации «[^»]+»\.$',r))
                if metric in ('dreams','nightmares') and not matched:
                    mood='сон' if metric=='dreams' else 'кошмар'
                    matched=bool(re.search(r'(?:написал сочинение «.+».+\. Его|написала сочинение «.+».+\. Её) вдохновил '+mood+r'\.$',r))
                ok(matched,metric,tag,r)
                t.stats[metric]+=1
            if 'сражается в ' in e:
                battle=re.search(r'сражается в (.+?)( in | в защиту |, нападение на )',e)
                endings={' in ':' в ',' в защиту ':', защищая ',', нападение на ':', нападая на '}
                if ' участвовал' in r:
                    endings.update({' in ':' в краю ',', нападение на ':', атакуя '})
                ok(battle and 'в сражении «'+battle[1]+'»'+endings[battle[2]] in r,'campaign',tag,r)
                t.stats['battles']+=1
            if race:=re.search(r'There were (\d+) competitors including (.+?)\.',e):
                listed=race[2]
                head=re.match(r'^([^,]+), "([^"]+)", ',a.title)
                if head and k.startswith('lex1p') and listed==head[2] and listed+'.' not in r:
                    listed=head[1]
                def participants(p):
                    return [(ref,ident) for (ref,typ,ident),_ in itertools.groupby(p.bag,lambda w:w[5:8]) if typ=='0']
                ok('Число участников — '+race[1]+'. Среди них — '+listed+'.' in r
                   and participants(after)==participants(before),'participants',tag,e,r)
                t.stats['competitions']+=1
    return t

def run(tag):
    t=compare(tag,'tryBook5')
    checks={'positions':426,'paragraphs':9563,'links':17342,'source numbers':7023,'sex marks':100,
            'years of birth':147,'parent pairs':135,'unknown parents':12,'battles':169,
            'romances':132,'breakups':34,'competitions':86,'childhood':128,'battle friends':14,
            'infatuation':2,'shared interests':8,'identities':12,'passive shot':7,'passive murder':4,
            'master of beasts':23,'standalone master':2,'keepers':3,'depictions':16,
            'short lists':19,'dreams':4,'nightmares':2,'recruits':3}
    for key,n in checks.items():
        t.expect(t.stats[key]==n,'coverage',key,n,t.stats[key])
    return t.result('book')

def width_parity(left,right):
    # A translated alias used to depend on the wrapping of its source.
    # Compare complete paragraphs, not individual screen lines.
    from test_release_diff import rows_of
    widths={int(read(W/'screens'/tag/'homeL.txt').split()[0]) for tag in (left,right)}
    assert widths=={160,192},widths
    n=0
    for a,b in zip(rows_of(left),rows_of(right),strict=True):
        assert a[:2]==b[:2] and a[2]==b[2],(left,right,a[:2],a[2],b[2])
        n+=1
    assert n==9563
    print('Identical translated paragraphs across screen widths',n)


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([run(tag) for tag in sys.argv[1:]])
    if len(sys.argv)==3 and all((W/'screens'/q/'aliases.txt').exists() for q in sys.argv[1:]):
        width_parity(*sys.argv[1:])

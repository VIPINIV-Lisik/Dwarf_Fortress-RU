"""Live settlements, individual worship, communities and forest spirits."""

import collections
import re
import sys

from evidence import Evidence


def clean(text):
    return ' '.join(text.replace('|',' ').split())


def check(trial):
    test=Evidence(trial)
    log={row[0]:row[1:] for row in test.table('backgrounds')}
    grid={}
    species=log['home'][0]
    elf=species=='ELF'
    status=test.raw('status')
    proof=re.findall(r'^verified (region\d+) year (\d+) sites (\d+)$',status,re.M)
    requested=re.findall(r'^savecheck (region\d+) (\d+)$',test.raw('plan'),re.M)
    if requested:
        test.expect(len(proof)==len(requested)==1 and proof[0][:2]==requested[0] and int(proof[0][2])>0,
                    'unexpected world',requested,proof)
    # Humans and elves in this realm can both follow a force of nature,
    # worship a personal deity or join a religious community.
    mixed=species in ('ELF','HUMAN') and ('region20833','80') in [r[:2] for r in proof]
    hills=species=='GOBLIN' and ('region20702','50') in [r[:2] for r in proof]
    forest=species=='BROWN_RECLUSE_SPIDER_MAN' and ('region20702','50') in [r[:2] for r in proof]
    if mixed:
        test.expect('Человеческая цивилизация «Царство Жара»' in test.raw('origin0'),'wrong civilization')
    if hills:
        test.expect('Дварфийская цивилизация' in test.raw('origin0'),'wrong civilization')
    if forest:
        test.expect('Эльфийская цивилизация «Корень Органов»' in test.raw('origin2')
                    and 'Выбрать Немо Эту' in test.raw('forestCiv'),'forest civilization')
    sites={}
    residents={}
    options=collections.defaultdict(list)
    for tag,rec in log.items():
        w,h,page=test.snap(tag)
        grid[tag]=page
        test.expect(not re.search(r'[a-zA-Z]|\.\.\.|ий (лесное убежище|селение)|принадлежите к |силы, которая| - это | , ',
                                  '\n'.join(page)),tag,'language or grammar')
        paragraph=' '.join(k[:52].strip() for k in page[16:23] if k[:52].strip())
        test.expect(paragraph==clean(rec[9]),tag,'clipped text',paragraph[-55:],clean(rec[9])[-55:])
        if rec[2]=='2' and int(rec[6])>=0:
            test.expect('Усилить' in page[h-7] and 'Ослабить' in page[h-7] and 'Вера — ' in page[h-7],tag,'faith controls')

    def tooltip(tag):
        n=len(log[tag][10].split('|'))
        lines=grid[tag][h-6-n:h-6]
        return ' '.join(s[55:82].strip() for s in lines if s[55:82].strip())

    for number,what,index,y,*tail in test.table('places'):
        y=int(y)
        if what=='S':
            tag='place'+number
            site=int(index)
            test.expect(site==int(log[tag][3])==int(log['site'+number][3]),tag,'site ID',site,log[tag][3])
            title=grid[tag][y][2:49].strip()
            kind=grid[tag][y+1][4:49].strip()
            tip=tooltip(tag)
            original=clean(log[tag][10])
            owner=(original.partition('. Власть — ')[2] or original.partition('контролируется ')[2]).rstrip('.')
            kinds=('Дварфийские пригорки',) if hills else (
                'Эльфийское лесное убежище','Эльфийское селение','Человеческое селение',
                'Человеческий городок','Человеческий город','Человеческая крепость')
            test.expect(kind in kinds,tag,'kind of settlement',kind)
            if forest:
                test.expect(kind=='Эльфийское лесное убежище' and
                            clean(log[tag][9]).startswith('Вы пришли из диких земель.'),tag,'forest home')
            test.expect(title and kind.lower()+' '+title in clean(log[tag][9]),tag,'home',title,kind,log[tag][9])
            test.expect(title+' — '+kind.lower()+'.' in tip and owner and owner in tip and 'жителей' in tip,
                        tag,'site help',original,tip)
            sites[number]=site
            test.stats['homes']+=1
            continue
        test.expect(what=='F' and number in sites,number,what)
        tag='lore'+number+'x'+index
        choice='pray'+number+'x'+index
        practice=int(tail[0])
        test.expect(int(index)==len(options[number]),tag,'religious practice order',index)
        options[number].append(practice)
        body=clean(log[choice][9])
        patron,group=map(int,log[choice][6:8])
        title=grid[choice][y][2:51].strip()
        kind=grid[choice][y+1][4:47].strip()
        test.expect(int(log[choice][3])==sites[number] and log[tag][6:9]==log[choice][6:9],tag,'selection')
        test.expect(body==clean(log[tag][9]),tag,'hover changed biography')
        if practice==-1:
            test.expect(title in ('Без божества','Не поклоняться') and patron==group==-1,tag,'no faith',title)
            test.expect('Ваше божество' not in body and 'сила, пронизывающая' not in body and
                        'Усилить' not in grid[choice][h-7],tag,'no patron',body)
            test.stats['without']+=1
            continue
        tip=tooltip(tag)
        native=clean(log[tag][10])
        test.expect(title and title in tip and patron>=0,tag,'name in help',title,tip,native)
        if ' - это сила , которая пронизывает ' in native:
            test.expect(practice==0 and kind=='Сила',tag,'force kind',practice,kind)
            force,sep,land=native.partition(' - это сила , которая пронизывает ')
            test.expect(sep and force==title and force in body and land in body and 'Ваше божество' not in body
                        and 'своему божеству' not in body,tag,'nature worship',body)
            test.expect(tip==force+' — сила, пронизывающая '+land,tag,'nature help',tip)
            test.stats['forces']+=1
        elif practice==1:
            test.expect(kind=='Религия',tag,'community kind',kind)
            test.expect(not elf or mixed,tag,'unexpected forest community')
            deity=native.partition('поклоняются ')[2].partition(', the ')[0]
            test.expect(group>=0 and 'Ваша община — «'+title+'».' in body,tag,'chosen community',title,body[-122:])
            test.expect(deity and 'Ваше божество — '+deity in body and deity in tip and
                        'Божество — ' in tip,tag,'patron of community',deity,tip)
            if 'They worship at ' in native:
                place=native.partition('They worship at ')[2].rstrip('.')
                test.expect('Место поклонения — '+place in tip,tag,'place of worship',place,tip)
                test.stats['temples']+=1
            test.stats['communities']+=1
        else:
            test.expect(practice==0 and kind=='Божество',tag,'deity kind',practice,kind)
            test.expect(not elf or mixed,tag,'unexpected forest deity')
            test.expect(group==-1 and 'Ваше божество — '+title in body and 'Ваша община' not in body,
                        tag,'individual practice',title,body[-121:])
            test.stats['deities']+=1
        key=(sites[number],patron,group)
        test.expect(key not in residents,tag,'duplicate',residents.get(key))
        residents[key]=tag
    test.expect(len(set(sites.values()))==len(sites) and test.stats['without']==len(sites),
                'unique places and ability to decline worship')
    for number in sites:
        choices=options[number]
        test.expect(choices and choices[-1]==-1 and choices.count(-1)==1,number,'decline option',choices)
        if hills:
            # A hillocks site can offer no religion at all. Check each
            # first page against the actual game vector for this load.
            rows=[r[2:51].strip() for r in grid['belief'+number][26:h-10:3]]
            test.expect(len([r for r in rows if r])==min(len(choices),len(rows)),
                        number,'available choices',rows,choices)
    test.expect(sum(row.count(0) for row in options.values())==test.stats['forces']+test.stats['deities']
                and sum(row.count(1) for row in options.values())==test.stats['communities'],
                'available worship options')
    test.expect(len(sites)==4 if hills else len(sites)>=10,'all places',len(sites))
    if mixed:
        test.expect(len(sites)>=15 and test.stats['forces'] and test.stats['deities']
                    and test.stats['communities'],'all kinds of worship')
    if forest or (elf and (not mixed or 'roles' in log)):
        jobs=test.table('occupations')
        test.expect(len(jobs)==(75 if mixed else 8),'jobs available',len(jobs))
        if forest:
            test.expect({r[2] for r in jobs}=={'BOWYER','ANIMAL_CARETAKER','CRAFTSMAN','WOODCRAFTER',
                        'WEAVER','CLOTHIER','HERBALIST','TRADER'},'forest occupations')
            test.expect(len(sites)==10 and not residents and test.stats['without']==10,'forest choices')
        elif mixed:
            test.expect(log['roles'][3]==log['site0'][3],'first town')
            if 'lifelist homes zeal' in test.raw('plan'):
                selected=re.findall(r'^selected force from (lore\d+x\d+) id (\d+)$',status,re.M)
                test.expect(len(selected)==1 and 'chosen' in log,'first available force',selected)
                if len(selected)==1 and 'chosen' in log:
                    tag,patron=selected[0]
                    test.expect('пронизывает' in clean(log[tag][10]) and log[tag][3]==log['chosen'][3]
                                and patron==log[tag][6]==log['chosen'][6],'force selection',tag,patron)
        titles=set()
        for k,_,job,_ in jobs:
            tag='profession'+k
            if tag not in log:
                test.expect(False,'unvisited occupation',tag)
                continue
            ix=int(k)-int(log[tag][5])
            test.expect(0<=ix<=11,tag,'occupation outside grid',ix)
            caption=grid[tag][26+3*ix][2:48].strip() if 0<=ix<=11 else ''
            titles.add(caption)
            story=clean(log[tag][9])
            if job=='RECRUIT' and mixed:
                test.expect(caption=='Доверенное лицо' and re.match(
                    r'Вы недавно стали доверенным лицом правителя по имени [А-ЯЁ][^.]+\.',story),tag,'service',story)
            else:
                lead='Вы пришли из диких земель. Теперь вы — ' if forest else 'Вы — '
                test.expect(caption and story.startswith(lead+caption.lower()+'.'),tag,'job label',caption,story)
            test.expect(log[tag][4]==job and log[tag][3]==log['roles'][3],tag,'profession or home',job,caption)
        test.expect(len(titles)==len(jobs),'distinct occupations',len(titles))
        levels=() if forest else (100,82,50,18,1)
        for i,strength in enumerate(levels):
            tag='zeal'+str(i)
            if 'chosen' not in log or tag not in log:
                test.expect(False,'unvisited faith level',tag)
                continue
            paragraph=clean(log[tag][9])
            test.expect(log[tag][3:5]==log['chosen'][3:5] and log[tag][6:8]==log['chosen'][6:8],
                        tag,'changed home, job or patron')
            test.expect(int(log[tag][8])==strength and 'пронизыва' in paragraph and 'божеств' not in paragraph,tag,'strength',paragraph)
        if not forest:
            test.expect(test.stats['forces']>0,'worship of a force')
        test.stats.update(professions=len(titles),faith_levels=len(levels))
    elif not elf and not hills:
        test.expect(test.stats['communities'] and test.stats['deities'],'both organised and personal worship')
    return test.result('adv-realms')


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(trial) for trial in sys.argv[1:]])

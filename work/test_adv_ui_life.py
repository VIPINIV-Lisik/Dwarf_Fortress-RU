"""Adventure biography, job selection, native mouse help and levels of faith."""

import re
import sys

from common import BUILD, W, dec, enc
from evidence import Evidence


def clean(text):
    return ' '.join(text.replace('|',' ').split())


def spheres():
    # Read the same encoded scripts and noun forms as the local game build.
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    path=BUILD/'df-ru'
    prefix=(path.relative_to(W.parent).as_posix()+'/').encode('ascii')
    grammar=lua.execute((path/'adaptation/grammar.lua').read_bytes().replace(b"'df-ru/",b"'"+prefix))
    grammar[b'load'](prefix+b'phrases.txt')
    handlers=lua.execute((path/'adaptation/background.lua').read_bytes())(grammar)

    def caption(word):
        return dec(handlers[b'legend'](enc('Удил, the бог of '+word)))

    terms=[line.split('\t') for line in (W/'edits/spheres.tsv').read_text('utf8').splitlines()]
    assert len(terms)==130
    for english,src,nom,_ in terms:
        result=caption(english)
        assert result==caption(nom) and result.startswith('Удил, бог '),(english,result)
        assert result!='Удил, бог '+nom+'.' and not re.search('[a-zA-Z]',result),result
        # Both 'dusk' and 'twilight' have the same legacy translation.
        if english!='dusk':
            assert result==caption(src),english
    assert caption('hunting, war and crafts')=='Удил, бог охоты, войны и ремёсел.'
    assert caption('dusk')==caption('вечерние сумерки')=='Удил, бог угасания дня.'
    assert caption('twilight')==caption('сумерки')=='Удил, бог сумерек.'
    assert caption('fish and fishing')=='Удил, бог рыб и рыболовства.'
    assert caption('song and persuasion')=='Удил, бог песен и дара убеждения.'
    print('Verified',len(terms),'spheres and mixed forms')


def check(trial):
    test=Evidence(trial)
    log={row[0]:row[1:] for row in test.table('backgrounds')}
    species=log['home'][0]
    def no_faith(tag):
        text=test.raw(tag)
        return ('Не поклоняться' in text or 'Без божества' in text) and 'Усилить' not in text
    foreign=species=='HUMAN'
    people={'DWARF':'Дварф','HUMAN':'Человек','GOBLIN':'Гоблин'}
    test.expect(people[species]+' — герой' in test.raw('civ0'),'race and path',species)
    test.expect(('Стать чужаком' if foreign else 'Кирарлимул — «Праведное Золото»') in test.raw('civ0'),
                'civilization',species)
    pages={}
    for tag,rec in log.items():
        w,h,r=test.snap(tag)
        pages[tag]=r
        fragment=' '.join(s[:52].strip() for s in r[16:23] if s[:52].strip())
        test.expect(not re.search(r'[a-zA-Z]|\.\.\.|дварфийский крепость|человеческий селение','\n'.join(r)),
                    tag,'mixed text',fragment[:84])
        test.expect(fragment==clean(rec[9]),tag,'visible paragraph',fragment[-43:],clean(rec[9])[-43:])
        test.expect('Случайная биография' in r[17] and 'Принять биографию' in r[h-3],tag,'controls')
        if rec[2]=='2' and int(rec[6])>=0:
            level={1:'шаткая',18:'слабая',50:'умеренная',82:'крепкая',100:'непоколебимая'}[int(rec[8])]
            test.expect(r[h-7][2:15].strip()=='Усилить' and r[h-7][16:29].strip()=='Ослабить'
                        and 'Вера — '+level in r[h-7],tag,'controls for faith',r[h-7])
    def tooltip(tag,*parts):
        rows=pages[tag]
        raw=log[tag][10].split('|')
        text=' '.join(s[55:82].strip() for s in rows[h-6-len(raw):h-6] if s[55:82].strip())
        test.expect(all(s.lower() in text.lower() for s in parts) and not re.search('[a-zA-Z]',text),tag,'hover',text)
        test.stats['tooltips']+=1
    if foreign:
        for i,tag,site,id,group in [(0,'first','Лупоприветствуемый',7,'Лига Сосен'),
                                     (1,'second','Светофантомы',13,'Братство Мглы')]:
            test.expect(int(log[tag][3])==id and 'человеческое селение '+site in clean(log[tag][9]),
                        tag,'moved home',log[tag][3],clean(log[tag][9]))
            test.expect('Вы здесь '+('чужая.' if log[tag][1]=='0' else 'чужак.') in clean(log[tag][9]),
                        tag,'stranger')
            tooltip('home'+str(i),site,'человеческое селение','около 100',group)
            test.expect(pages[tag][27][4:].strip()==pages[tag][30][4:].strip()=='Человеческое селение',
                        tag,'types of sites')
        test.expect(no_faith('faith'),'no religion')
        test.stats['sites']=2
        return test.result('adv-life')
    size='Пара сотен' if 'Пара сотен' in test.raw('homeHelp') else 'около 200'
    tooltip('homeHelp','Тихокирка','дварфийская крепость',size,'Заботливая Арена')
    occupations=test.table('occupations')
    test.expect(len(occupations)==76,'job count',len(occupations))
    labels={}
    for index,kind,job,_ in occupations:
        i=int(index)
        tag='role'+index
        offset=int(log[tag][5])
        ix=i-offset
        test.expect(0<=ix<=11 and log[tag][4]==job,tag,'current job',job,log[tag][4],offset)
        line=pages[tag][26+3*ix][2:48].strip() if 0<=ix<=11 else ''
        test.expect(line and line==line.capitalize(),tag,'job label',line)
        body=clean(log[tag][9])
        lead='С недавних пор вы служите в крепостной страже.' if i==0 else 'Вы — '+line.lower()+'.'
        test.expect(body.startswith(lead) and 'Ваш дом — дварфийская крепость Тихокирка.' in body,
                    tag,'biography',line,body[:108])
        if i:
            test.expect('далеко от родных мест.' in body,tag,'home')
        labels[job]=line
    test.expect(len(set(labels.values()))==76,'distinct jobs')
    for job,title in [('BOWYER','Лучный мастер'),('PAPERMAKER','Бумажный мастер'),('CLERK','Писарь'),
                      ('SUTURER','Специалист по наложению швов')]:
        test.expect(labels.get(job)==title,job,'terminology',labels.get(job))
    test.expect('{2:7/0/true}Переплётчик' in test.raw('lastProfessions'),'selection colour')
    # Older captures use the title of the fortress broker here.
    trader=('Торговец','Торговка')
    if test.trial.startswith(('advUILife','playLife')):
        trader+=('Торговый посредник',)
    test.expect(labels.get('TRADER') in trader,
                'TRADER','terminology',labels.get('TRADER'))
    test.stats['roles']=len(labels)
    gods={30:'богиня крепостей',27:'бог щедрости, милосердия, жертвоприношений, пещер и земли',
          29:'богиня гор в облике рыжей рыси',26:'богиня драгоценностей и богатства',
          31:'божество животных в облике муравья-рабочего'}
    names=set()
    for i in range(5 if species=='GOBLIN' else 4):
        tag='deityHelp'+str(i)
        key=int(log[tag][6])
        names.add(key)
        name=pages[tag][26+3*i][2:53].strip()
        noun=gods[key]
        if species=='GOBLIN' and key in (26,27,30):
            noun=('дварфийский ' if key==27 else 'дварфийская ')+noun
        tooltip(tag,name,noun)
        for n,(strength,words) in enumerate([(100,'Ваша вера непоколебима.'),(82,'Вы верно служите'),
                                            (50,'Вы чтите своё божество.'),(18,'Вы лишь изредка'),
                                            (1,'Вы сомневаетесь')]):
            k=f'god{i}s{n}'
            who=int(log[k][6])
            body=clean(log[k][9])
            test.expect(who==key and int(log[k][8])==strength,k,'changed faith',who,log[k][8])
            test.expect('Ваше божество — '+name+', '+noun+'.' in body and words in body,k,'faith',body[-187:])
            test.stats['steps']+=1
    test.expect(names==set(gods)-({31} if species=='DWARF' else set()),'pantheon',names)
    test.stats['deities']=len(names)
    for tag in ('none','off'):
        test.expect(int(log[tag][6])==-1 and 'Ваше божество' not in test.raw(tag)
                    and no_faith(tag),tag,'no deity')
    return test.result('adv-life')


if __name__=='__main__':
    if sys.argv[1:]:
        assert all([check(trial) for trial in sys.argv[1:]])
    else:
        spheres()

import collections
import itertools
import json
import re
import sys

from common import REP
from evidence import Evidence
from leg_corpus import files, verify
from test_legends import CASES

names={'One':'1','Two':'2','Three':'3','Four':'4','Five':'5'}
plural_heads=set('Залы Башни Гильдии Плавники Комнаты Склепы Советы Мухи Проклятия Яды Орлы Жемчужины Музыки Ключи Ужасы Лохмотья Кактусы Чернила Клещи Природы Мучения Укрепление-Кошмары'.split())
singular_heads={'Причастие','Привидение','Злонравие','Мучение'}
verb={
    'нападает':'нападают','клянётся':'клянутся','принимает':'принимают','отвергает':'отвергают',
    'основывает':'основывают','присваивает':'присваивают','возводит':'возводят','побеждает':'побеждают',
    'насаживает':'насаживают','устраивает':'устраивают','завершает':'завершают','уродует':'уродуют',
    'рассказывает':'рассказывают','снаряжает':'снаряжают','объявляет':'объявляют','добавляет':'добавляют',
    'вмуровывает':'вмуровывают','образуется':'образуются','заменяет':'заменяют','делает':'делают',
    'проламывает':'проламывают',
}
spheres={
 'охотничий, the ветер and the небо':'с охотой, ветром и небом',
 'боевой, сила and металлы':'с войной, силой и металлами',
 'сила, возрождение and грязь':'с силой, возрождением и грязью',
 'богатство and огонь':'с богатством и огнём',
 'смерть, вода and пещеры':'со смертью, водой и пещерами',
 'уродство and пещеры':'с уродством и пещерами',
 'убийство, вода and пещеры':'с убийством, водой и пещерами',
 'кошмары and пещеры':'с кошмарами и пещерами',
 'ложь and пещеры':'с ложью и пещерами',
 'пытки, вода and пещеры':'с пытками, водой и пещерами',
 'воровство and пещеры':'с воровством и пещерами',
 'страдание and пещеры':'со страданием и пещерами',
 'хаос and пещеры':'с хаосом и пещерами',
 'ложь, вода and пещеры':'с ложью, водой и пещерами',
}
features={
 'images':'изображения','incense burning':'воскурение благовоний','candles':'свечи','banners':'знамёна',
 'storytelling':'рассказы','costumes':'костюмы','acrobats':'выступление акробатов','criers in front':'глашатаи во главе шествия',
 'an order of precedence':'шествие по старшинству','the giving of предметs':'раздача подарков',
 'the sacrifice of предметs':'жертвенное подношение',
}
def feature(x):
    if x in features:
        return features[x]
    for raw,ru in [('a performance of ','исполнение'),('a recital of ','декламация')]:
        if x.startswith(raw):
            return ru+' «'+x[len(raw):]+'»'
    match=re.fullmatch(r'a telling of the story of the ascension of the (.+?) to the position of (.+?) of (.+?) in (\d+)',x)
    assert match,x
    _,rank,group,year=match.groups()
    return r'рассказ о восшествии [^,]+ на должность «'+rank+r'» \('+group+r'\) в '+year+' году'

def check_program(t,stamp,en,ru):
    items=re.split(r', | and ',en.split('The event featured ')[-1].rstrip('.'))
    parts=[feature(x) for x in items]
    target=', '.join(parts[:-1])+(' и ' if len(parts)>1 else '')+parts[-1]+'.'
    actual=ru.partition('В программе — ')[2]
    t.expect(re.fullmatch(target,actual),'festival',stamp,target,actual)
    t.stats['programs']+=1
    t.stats['features']+=len(items)
    for x in items:
        if 'предметs' in x:
            t.stats['offerings']+=1

def segments(p):
    for (ref,typ,lid),group in itertools.groupby(p.bag,lambda p:p[5:8]):
        yield int(typ),int(lid),' '.join(s[-1] for s in group)
corrected_names={
    'Обнесённый Стеное Братство':'Обнесённое Стеной Братство',
    'С Ямочками Сумрак':'Ямчатый Сумрак',
    'С Ямочками Народ':'Ямчатый Народ',
    'Красного Дерева Масло':'Махагоновое Масло',
    'Красного Дерева Проклятие':'Махагоновое Проклятие',
    'Обутый В Сандалии Братство':'Обутое В Сандалии Братство',
}
def group(t,stamp,then,now):
    before=list(segments(then))
    if len(before)<3 or before[1][0]!=6 or before[2][0]!=-1:
        return
    if not re.fullmatch(r'В \d+ году|В незапамятные времена|[А-Яа-яЁё ]+ \d+ года',before[0][-1]):
        return
    s=corrected_names.get(before[1][-1],before[1][-1])
    head=s.split()[0]
    plural=head in plural_heads or (head not in singular_heads and head.endswith(('ые','ие')))
    n=4 if len(before)>4 and before[2][2]=='из' and before[3][0]==6 else 2
    action=before[n][2].split()
    if action[0]=='и':
        return
    first=1 if action[0]=='зверски' else 0
    v=action[first]
    if v not in verb:
        t.expect(not plural,'unclassified predicate',v,s,stamp)
        return
    after=list(segments(now))
    exp=verb[v] if plural else v
    t.expect(after[1]==(before[1][0],before[1][1],s),'subject identity',stamp,s,after[1])
    t.expect(after[n][2].split()[first]==exp,'agreement',stamp,s,exp,after[n][2])
    if ' и грабит ' in then.text:
        expected=' и грабят ' if plural else ' и грабит '
        t.expect(expected in now.text,'compound action',stamp,s)
        t.stats['compound']+=1
    t.stats['plural subjects' if plural else 'singular subjects']+=1

def live(q,n):
    t=Evidence(q)
    old,source,pagecount,paragraphs,links=CASES[n]
    baseline=dict(files(source))
    prev=dict(files(old))
    current=dict(files(q))
    t.expect(set(current)==set(prev) and len(current)==pagecount,'same pages',len(current),pagecount)
    verify(q,source)
    summary=json.loads((REP/q/'summary.json').read_text('utf8'))
    t.expect([summary.get(k) for k in ('pages','paragraphs','links')]==[pagecount,paragraphs,links],'amount',summary)
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss'):
        t.expect(summary.get(k)==0,k,summary.get(k))
    for page,p in current.items():
        prevp=prev[page]
        ref=baseline[page]
        t.expect(len(ref.paras)==len(prevp.paras)==len(p.paras),'paragraphs',page)
        for i,(before,then,now) in enumerate(zip(ref.paras,prevp.paras,p.paras)):
            stamp=page+':'+str(i)
            ru=now.text
            en=before.text
            t.expect(ru and not re.search(r'[a-zA-Z]|\s[.](?: |$)|« | »',ru),'broken text',stamp,ru)
            for left,right in ['()','[]','«»']:
                t.expect(ru.count(left)==ru.count(right),'punctuation',stamp,ru)
            digits=collections.Counter(re.findall(r'\d+',en))
            t.expect(not digits-collections.Counter(re.findall(r'\d+',ru)),'numbers',stamp,en,ru)
            t.stats['source numbers']+=sum(digits.values())
            t.expect(re.findall('[♂♀]',en)==re.findall('[♂♀]',ru),'sex symbols',stamp)
            t.stats['sex symbols']+=len(re.findall('[♂♀]',en))
            if m:=re.fullmatch(r'(\w+) (.+) \(([♂♀])\) in (.+)',en):
                count,kind,sex,where=m.groups()
                t.expect(ru==f'{kind} ({sex}): {names[count]} — {where}','count',stamp,en,ru)
                t.stats['counts']+=1
            if 'The event featured ' in en:
                check_program(t,stamp,en,ru)
            if ' associated with ' in en:
                suffix=en.split(' associated with ')[-1].rstrip('.')
                word='связывали' if ' was associated with ' in en else 'связывают'
                t.expect('Имя «' in ru and ru.endswith('» '+word+' '+spheres[suffix]+'.'),'spheres',stamp,ru)
                t.stats['associations']+=1
            if 'It was the only one of its kind.' in en:
                t.expect('Другого такого существа не было.' in ru,'reference',stamp,ru)
                t.stats['unique creatures']+=1
            group(t,stamp,then,now)
            if then.text!=ru:
                t.stats['changed']+=1
    success=t.result('chronicle')
    return success,t.stats
if __name__=='__main__':
    args=sys.argv[1:]
    total=collections.Counter()
    results=[]
    for i,tag in enumerate(args):
        ok,counts=live(tag,i)
        results.append(ok)
        total.update(counts)
    print('Total',dict(total))
    if len(args)==4:
        assert total['associations']==23 and total['programs']==495 and total['features']==2361 and total['offerings']==3
        assert total['sex symbols']==175 and total['counts']==164
        assert total['plural subjects']>=560 and total['singular subjects']>1500 and total['compound']>30
    if not all(results):
        sys.exit(1)

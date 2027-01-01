"""Whole plant/gem terms in task cancellations, including old English data."""

import re
import sys

from common import BUILD, W, dec, enc, read, rows
from test_grammar import lua_init


def examples():
    # Keep manual targets separate from the generated game dictionaries.
    jobs={
        'seed':('Farmer','Plant seeds','Фермер','Посеять семена'),
        'crop':('Farmer','Process plants','Фермер','Обработать растения'),
        'cook':('Cook','Prepare meal','Повар','Приготовить еду'),
        'gem':('Gem Cutter','Cut gems','Огранщик','Огранить самоцветы'),
        'mill':('Miller','Mill plants','Мельник','Размолоть растения'),
    }
    for job,src,dst in [
        ('seed','sweet pod seeds','Нужны семена сладкого стручка'),
        ('seed','1 sweet pod seed','Нужно 1 семя сладкого стручка'),
        ('seed','2 sweet pod seeds in a bag','Нужно 2 семени сладкого стручка в мешке'),
        ('seed','5 sweet pod seeds in a bag in linked stockpile','На связанном складе нужно 5 семян сладкого стручка в мешке'),
        ('seed','11 plump helmet spawn','Нужна грибница толстошлемника (11 ед.)'),
        ('crop','1 coconut palm','Нужна 1 кокосовая пальма'),
        ('crop','2 Longland grass','Нужно 2 долгоземные травы'),
        ('crop','3 hide root','Нужно 3 кожекорня'),
        ('crop','5 blade weed','Нужно 5 клинотравов'),
        ('crop','21 blood thorn','Нужен 21 кровошип'),
        ('crop','5 rat weed','Нужно 5 крысиных трав'),
        ('crop','15 cedar scale-leaves','Нужно 15 чешуйчатых листьев кедра'),
        ('crop','3 bayberry pollen catkins','Нужно 3 пыльцевые серёжки восковницы'),
        ('cook','2 quarry bush leaves','Нужно 2 листа карьерного куста'),
        ('cook','5 buckwheat flowers','Нужно 5 цветков гречихи'),
        ('cook','2 mangrove fruit','Нужно 2 плода мангра'),
        ('cook','5 saguaro fruit','Нужно 5 плодов сагуаро'),
        ('cook','2 mahogany fruit','Нужно 2 плода красного дерева'),
        ('cook','1 kapok fruit','Нужен 1 плод капока'),
        ('cook','5 willow fruit','Нужно 5 плодов ивы'),
        ('cook','12 plums','Нужно 12 слив'),
        ('gem','red spinel','Нужна красная шпинель'),
        ('gem','1 red spinels','Нужна 1 красная шпинель'),
        ('gem','22 red spinels','Нужно 22 красные шпинели'),
        ('gem','11 red spinels','Нужно 11 красных шпинелей'),
        ('gem','2 lace agates','Нужно 2 кружевных агата'),
        ('gem','1 tiger iron','Нужен 1 образец тигрового железа'),
        ('gem','5 turquoise','Нужно 5 образцов бирюзы'),
        ('gem','21 rock crystals','Нужен 21 кристалл горного хрусталя'),
        ('mill','2 семена сладкого стручка в мешке','Нужно 2 семени сладкого стручка в мешке'),
        ('crop','1 blueberry bush','Нужен 1 куст голубики'),
        ('crop','2 blueberry bushes','Нужно 2 куста голубики'),
        ('cook','5 blueberries','Нужно 5 ягод голубики'),
        ('cook','5 raspberries','Нужно 5 ягод малины'),
        ('cook','12 strawberries','Нужно 12 ягод клубники'),
        ('crop','2 onion plants','Нужно 2 растения репчатого лука'),
        ('cook','5 onions','Нужно 5 луковиц'),
        ('cook','5 onion leaves','Нужно 5 листьев репчатого лука'),
        ('cook','3 grapes','Нужно 3 виноградины'),
        ('cook','1 cashew','Нужен 1 орех кешью'),
        ('cook','3 cabbages','Нужно 3 кочана капусты'),
        ('seed','11 peas','Нужно 11 горошин'),
        ('seed','1 chickpea','Нужна 1 горошина нута'),
        ('seed','2 lentils','Нужно 2 зерна чечевицы'),
        ('seed','3 red beans','Нужно 3 боба фасоли адзуки'),
    ]:
        who,act,person,action=jobs[job]
        yield (f'Урист, {who} cancels {act}: Needs {src}.',
               f'{person} Урист отменяет задание «{action}». {dst}.')

def fixture(qa):
    (qa/'qa/nature.in').write_bytes(enc(''.join(src+'\n' for src,dst in examples())))

def sources(trial):
    from screens import verify_finished, verify_overlay
    root=W/'screens'/trial
    verify_finished(root)
    verify_overlay(root)
    found={}
    gems=0
    for line in read(root/'plurals.txt').splitlines():
        kind,*fields=line.split('\t')
        if kind in ('PLANT','SEEDS','PLANT_GROWTH'):
            key=kind+'/'+fields.pop(0)
        elif kind=='IS_GEM':
            key=kind+'/'+str(gems)
            gems+=1
        else:
            continue
        assert key not in found and len(fields)==2
        found[key]=tuple(fields)
    assert len(found)==917 and gems==127
    return found

def check(trials):
    from test_botany import plant_names
    from raw120_fixtures import crop_capture
    _,_,G,tr=lua_init()
    def apply(func,text):
        return dec(tr[func](enc(text)) or b'')
    def item(s):return apply(b'thing',s)
    def need(s):return apply(b'cancel_cause','Needs '+s)
    def gen(s):return dec(G[b'inflect'](enc(s),2))

    for src,want in examples():
        actual=apply(b'translate_report',src)
        assert actual==want,(src,want,actual)
    for x in ('STP','2 unfamiliar seeds','Три плода','2 плода мангра','Дубовые Врата'):
        assert item(x)==x,(x,item(x))
    assert item('ash')=='ясень' and item('2 ashes')=='2 ясеня'
    assert need('ash')=='нужна зола' and need('2 ash in a bag')=='нужна зола в мешке (2 ед.)'
    assert need('5 bows')=='нужно 5 луков' and need('5 bronze bows')=='нужно 5 бронзовых луков'
    assert need('5 onions')=='нужно 5 луковиц'
    assert need('2 sweet pod seeds в мешке')=='нужно 2 семени сладкого стручка в мешке'
    assert need('5 семян сладкого стручка в мешке')=='нужно 5 семян сладкого стручка в мешке'
    assert need('2 Longland grass')=='нужно 2 долгоземные травы'
    assert need('Longland grass')=='нужны долгоземные травы'

    data=plant_names()
    gems=read(BUILD/'data/vanilla/vanilla_materials/objects/inorganic_stone_gem.txt')
    data.update((f'IS_GEM/{i}',pair) for i,pair in enumerate(re.findall(r'\[IS_GEM:([^:\]]+):([^:\]]+)',gems)))
    assert len(data)==917
    natural=[r for r in rows('phrases',BUILD) if r[0]=='D' and r[1].startswith('natural_')]
    units={src:unit for _,kind,src,unit in natural if kind=='natural_unit'}
    gram={(a,b):k[-1] for _,k,a,b in natural if k!='natural_unit'}
    assert len(gram)==839 and set(gram)==set(data.values())
    assert len(units)==152 and len(natural)==len(gram)+len(units)
    for label in ('bambara groundnut','bambara groundnuts'):
        assert label not in units
    assert units['bambara groundnut plant']==units['bambara groundnut plants']=='растение'
    terms=dict(s.split('\t') for s in read(BUILD/'df-ru/adaptation/names-en.tsv').splitlines())
    assert 'stp' not in terms and not units.keys()-terms.keys()
    for word in units:
        assert all(item(f'{n} {word}').startswith(f'{n} ') for n in (1,2,5)),word
    agree={'m':'нужен','f':'нужна','n':'нужно'}
    for (a,b),gender in gram.items():
        if a!='лук':
            assert need(a)==agree[gender]+' '+a,(a,gender,need(a))
        if a==b:
            continue
        assert need(b)=='нужны '+b,(a,b,need(b))
        assert need('5 '+a)=='нужно 5 '+gen(b),(a,b,need('5 '+a))
        if b.startswith(('образцы ','кристаллы ')):
            continue
        assert need('1 '+b)==agree[gender]+' 1 '+a,(a,b,need('1 '+b))
    print('Manual reports',len(list(examples())),'natural pairs',len(gram),'counted unit labels',len(units))

    for trial in trials:
        if ':' not in trial:
            from test_reports import trial as check_view
            folder=W/'screens'/trial
            sent=[row.split('\t')[2] for f in sorted(folder.glob('sent[0-9]*.txt')) for row in read(f).splitlines()]
            assert sent==[source for source,want in examples()],trial
            check_view(trial)
            continue
        en,ru=trial.split(':')
        old,recorded=sources(en),sources(ru)
        assert old.keys()==recorded.keys() and recorded==crop_capture(ru,data)
        labels={}
        for key,(a,b) in old.items():
            x,y=data[key]
            if b=='STP':
                assert key.startswith('IS_GEM/')
                b=a+'s'
            for label,ru_name in ((a,x),(b,y)) if a!=b else ((a,x),):
                assert labels.setdefault(label.lower(),ru_name)==ru_name
                assert terms[label.lower()]==ru_name and item(label)==ru_name,(key,label,ru_name,item(label))
        assert len(labels)==1740
        amounts={1:(1,21,101),2:(2,3,4,22,23,24,102),5:(0,5,10,11,12,13,14,20,25,111,112,114)}
        for label in labels:
            for form,numbers in amounts.items():
                pattern=need(f'{form} {label}')
                assert not re.search('[a-zA-Z]',pattern) and pattern.count(str(form))==1,(label,form,pattern)
                for n in numbers:
                    result=need(f'{n} {label}')
                    want=pattern.replace(str(form),str(n))
                    assert result==want,(label,n,want,result)
        print(trial,'English labels',len(labels),'counted requests',len(labels)*sum(map(len,amounts.values())))

if __name__=='__main__':
    check(sys.argv[1:])

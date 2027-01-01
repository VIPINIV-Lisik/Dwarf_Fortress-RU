"""Check the two columns to the right of an adventurer's personality."""

import collections
import re
import sys

from common import BUILD, REP, rows, to_tsv, write
from evidence import Evidence

LABELS={
    'Practice skill':'Оттачивать навык',
    'Martial training':'Боевая подготовка',
    'Hear eloquence':'Слушать ораторов',
    'See great beast':'Видеть могучих зверей',
}
# The saved screens predate the change to fit a 17-cell column.
ARCHIVED_LEVELS={
    'Slight Need':'Слабая потребность',
    'Moderate Need':'Умеренная потребность',
    'Strong Need':'Сильная потребность',
    'Intense Need':'Острая потребность',
}
LEVELS={key: label.replace('потребность', 'нужда') for key, label in ARCHIVED_LEVELS.items()}


def words():
    errors=[]
    for source in ('dictionary','exe_dict'):
        table=dict((r[0],r[1]) for r in rows(source,BUILD) if len(r)>=2)
        for key,want in {**LABELS,**LEVELS}.items():
            if table.get(key)!=want:
                errors.append((source,key,table.get(key),want))
    assert all(len(k)<22 for k in LABELS.values())
    assert all(len(v)<=17 for v in LEVELS.values())
    print('Character need labels',len(LABELS),'levels',len(LEVELS),'failures',len(errors))
    assert not errors,errors[:3]
    return table


def source_label(symbol):
    if symbol=='SelfExamination':
        return 'Self-examination'
    if symbol=='PrayOrMeditate':
        return 'Pray/Meditate'
    return re.sub('([a-z])([A-Z])',r'\1 \2',symbol).capitalize()


def overview(trial,table,sample=False):
    test=Evidence(trial)
    if (test.path/'mindEnums.txt').is_file():
        symbols={int(i):s for name,i,s in test.table('mindEnums') if name=='need_type'}
        labels=[table.get(source_label(s),'') for s in symbols.values()]
        test.expect(len(set(labels))==len(symbols)==30,'need labels',labels)
        test.expect(all(0<len(s)<22 and not re.search('[a-zA-Z]',s) for s in labels),'column width',labels)
    else:
        symbols={}
    states={}
    lists=collections.defaultdict(list)
    for tag,kind,*row in test.table('mindState'):
        if kind=='A':
            test.expect(tag not in states,tag,'repeated profile')
            states[tag]=int(row[1])
        elif kind=='N':
            lists[tag].append(row)
    expected=['mind'+str(i) for i in range(641 if sample else 41)]
    if not sample:
        expected.append('mindReturn')
    test.expect(list(states)==expected,'profiles')
    names=set()
    levels=set()
    checked=set()
    intensities={1:'Slight Need',2:'Moderate Need',5:'Strong Need',10:'Intense Need'}
    for tag,count in states.items():
        test.expect(len(lists[tag])==count,tag,'needs',count)
        if sample:
            ids={r[1] for r in lists[tag]}
            if not ids-checked:
                continue
            checked.update(ids)
        w,h,page=test.snap(('need' if sample else '')+tag)
        x={160:110,170:117,192:132}[w]
        for i,(index,code,level,deity,symbol) in enumerate(lists[tag]):
            key=source_label(symbol)
            if symbols:
                test.expect(symbols.get(int(code))==symbol,tag,'type',code,symbol)
            y=i+16
            name=page[y][x:x+22].strip()
            text=page[y][x+22:].strip()
            test.expect(int(index)==i and level.isdigit(),tag,'need order',i,index,code)
            test.expect(name and name==table.get(key) and page[y][x+21]==' ',tag,'name',i,symbol,name,table.get(key))
            captions=ARCHIVED_LEVELS if trial.startswith('advUIRelease110') else LEVELS
            test.expect(int(level) in intensities and text==captions[intensities[int(level)]],tag,'strength',i,text,level)
            names.add(name)
            levels.add(level)
            test.stats['entries']+=1
        test.expect(not any(line[x:].strip() for line in page[16+count:h-14]),tag,'extra rows')
    if sample:
        test.expect(len(checked)==len(names),'missing example',len(checked),len(names))
    else:
        test.expect(lists['mind40']==lists['mindReturn'],'needs changed on return')
    test.stats.update(types=len(names),intensities=len(levels))
    write(REP/('adv-needs-shown-'+trial+'.tsv'),to_tsv([[v] for v in sorted(names)]))
    return test.result('adv-needs')


if __name__=='__main__':
    table=words()
    args=sys.argv[1:]
    sample=args[:1]==['--sample']
    if sample:
        args=args[1:]
        assert args
    assert all([overview(name,table,sample) for name in args])

import collections
import re
import sys

from common import dec, enc
from evidence import Evidence
from leg_corpus import files
from test_chronicle import segments
from test_grammar import lua_init
from test_legends import CASES

original=['tryChronicle5','tryChronicle6','tryChronicle7','tryChronicle8']
gen={'исчадие':'исчадия','чудище':'чудища','громила':'громилы','зверь':'зверя','человек':'человека',
     'ужас':'ужаса','карга':'карги','урод':'урода','огрица':'огрицы','создание':'создания','титан':'титана'}
def expected(text,action):
    prefix=''
    if text.startswith('гибнет от руки '):
        prefix='гибнет от руки '
        action=prefix.rstrip()
        text=text[len(prefix):]
    m=re.match(r'([а-яё-]+) ('+'|'.join(gen)+r')\b',text)
    if not m:
        return
    adj,noun=m.groups()
    if action=='случайно встречает' and noun=='чудище' and adj=='угрюмого':
        return 'угрюмое чудище'
    if action in ('нападает из засады на','случайно встречает') and adj.endswith('ую') and noun=='карга':
        return adj+' каргу'
    if action in ('гибнет от руки','спасается от натиска','гибнет от выстрела','рассекает правое бедро',
                  'разбивает рот','разбивает правую кисть') and adj.endswith(('ого','его','ей','ой')):
        return prefix+adj+' '+gen[noun]
    if action=='вступает в стычку с' and adj.endswith(('ым','им')):
        return adj+' '+{'чудище':'чудищем','зверь':'зверем'}[noun]
    if action in ('помогает','в дар') and adj.endswith(('ому','ему')) and noun=='чудище':
        return adj+' чудищу'

def live(tag,index):
    t=Evidence(tag)
    baseline=dict(files(original[index]))
    current=dict(files(tag))
    source=dict(files(CASES[index][1]))
    revised={
        'Столпившийся Корабли':'Столпившиеся Корабли',
        'Собранный В Складки Святыня':'Собранная В Складки Святыня',
        'Обожравшийся Рождение':'Обожравшееся Рождение',
        'Изнывающий От Жары Олово':'Изнывающее От Жары Олово',
    }
    t.expect(set(baseline)==set(current),'coverage')
    for key,p in current.items():
        prev=baseline[key]
        for j,(a,b) in enumerate(zip(prev.paras,p.paras)):
            old=list(segments(a))
            new=list(segments(b))
            raw=list(segments(source[key].paras[j]))
            for i,(typ,ident,label) in enumerate(raw):
                if typ not in (1,7) or not i or raw[i-1][0]!=-1 or not raw[i-1][2].endswith(('constructed','founded')):
                    continue
                name=label.strip('«».')
                target=revised.get(name,name)
                t.expect(new[i][:2]==(typ,ident) and new[i][2].strip('«».')==target,'nominative',key,j,name,new[i])
                t.stats['object links']+=1
                if target!=name:
                    t.stats['corrected agreement']+=1
            for i,(typ,ident,s) in enumerate(old):
                if typ==0 and i>0 and old[i-1][0]==-1:
                    action=old[i-1][-1]
                elif typ==-1 and s.startswith('гибнет от руки '):
                    action=''
                else:
                    continue
                target=expected(s,action)
                if not target:
                    continue
                t.expect(new[i][:2]==(typ,ident) and new[i][2].startswith(target),'head',key,j,s,target,new[i])
                t.stats['creatures']+=1
                if typ>=0:
                    t.stats['linked creatures']+=1
            if re.search(r'основыва(?:ет|ют) ',a.text):
                t.expect(re.search(r'основыва(?:ет|ют) поселение «[^«»]+»\.',b.text),'settlement title',key,j,b.text)
                t.stats['foundations']+=1
            if re.search(r'возвод(?:ит|ят) ',a.text) and 'жуткую скульптуру' not in a.text:
                t.expect(re.search(r'возвод(?:ит|ят) «[^«»]+»',b.text),'building title',key,j,b.text)
                t.stats['buildings']+=1
            t.expect(not re.search(r'Са? Ямочками |Стеное |Стеная |Стеные |Обутый В Сандалии Братство|Сужающийся Вождя|Столпившийс[ею] ',b.text),
                     'stale name modifier',key,j,b.text)
            for before,after in [('Сужающиеся Вождя в Отрокоукушенном','«Сужающийся Вождь» в Отрокоукушенном'),
                                 ('Столпившийсе Корабли','Столпившихся Кораблях'),
                                 ('Столпившийсю Корабли','«Столпившиеся Корабли»'),
                                 ('Обнесённый Стеное Братство','Обнесённое Стеной Братство')]:
                if before in a.text:
                    t.expect(after in b.text,'name inflection',key,j,b.text,after)
                    t.stats['name examples']+=1
    return t.result('legendcases'),t.stats

def manual():
    _,_,G,tr=lua_init()
    for context,s,want in [
        ('гибнет от руки','забытого зверь Мевена','забытого зверя Мевена'),
        ('вступает в стычку с','угрюмым чудище.','угрюмым чудищем.'),
        ('гибнет от руки','крылатого исчадие в','крылатого исчадия в'),
        ('спасается от натиска','вечерней карга','вечерней карги'),
        ('в дар','ящероподобному чудище','ящероподобному чудищу'),
        ('случайно встречает','угрюмого чудище','угрюмое чудище'),
        ('нападает из засады на','мрачную карга','мрачную каргу'),
        ('помогает','забытый зверь','забытый зверь'),
        ('враг','Вечерний Ужас','Вечерний Ужас'),
        ('гибнет от руки','вечерней карги','вечерней карги'),
        ('в дар','зелёному дракону','зелёному дракону')]:
        result=dec(tr[b'legend_creature'](enc(s),enc(context)))
        assert result==want,(context,s,result,want)
        assert dec(tr[b'legend_creature'](enc(result),enc(context)))==result
    print('Creature qualifiers and idempotence',11)
if __name__=='__main__':
    manual()
    total=collections.Counter()
    results=[]
    for n,tag in enumerate(sys.argv[1:]):
        ok,counts=live(tag,n)
        results.append(ok)
        total.update(counts)
    print('Total',dict(total))
    if len(results)==4:
        assert total['creatures']==123 and total['linked creatures']==76
        assert total['foundations']==514 and total['buildings']==200 and total['object links']==714
        assert total['corrected agreement']==7
    if not all(results):
        sys.exit(1)

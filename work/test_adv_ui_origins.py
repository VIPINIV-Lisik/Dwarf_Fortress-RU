"""Civilization cards preserve population bands, names and the original site count."""

import re
import sys

from common import BUILD, rows
from evidence import Evidence


def check(trial,numbers):
    test=Evidence(trial)
    w,h,screen=test.snap('civ0')
    tags=test.table('origins')
    test.expect(tags,'missing cards')
    for tag,y,key,record,source in tags:
        y=int(y)
        w,h,page=test.snap(tag)
        name=page[y][3:50].strip()
        test.expect('Изгой' not in name and not name.startswith('Из '),tag,'name',name)
        test.expect(not re.search('[a-zA-Z]',''.join(page)),tag,'English on card')
        if int(key)<0:
            test.expect(name=='Чужак' and not any(line[55:].strip() for line in page[h-12:h-7]),
                        tag,'outsider',name)
            test.stats['outsider']+=1
            continue
        test.expect(key==record,tag,'reference',key,record)
        origin=' '.join(source.replace('|',' ').split())
        match=re.search(r'^(.+) поселились в указанных выше местах\. Это (.+?) цивилизация населяют (.+?) местоs? with a (.+?)\.$',origin)
        test.expect(match,tag,'unrecognised source',origin)
        if not match:
            continue
        title,adj,total,population=match.groups()
        amount=int(numbers.get(total,total)) if total.isdecimal() or total in numbers else 0
        test.expect(amount>0,tag,'integer',total)
        ending=amount%10 if amount%100 not in range(11,15) else 0
        term='поселение' if ending==1 else 'поселения' if ending in (2,3,4) else 'поселений'
        desc=' '.join(line[55:120].strip() for line in page[h-7-len(source.split('|')):h-7] if line[55:120].strip())
        race=adj.removesuffix('ий')+'ая' if adj.endswith('ий') else adj
        test.expect(race.capitalize()+' цивилизация «'+title+'»' in desc,tag,'civilization',desc)
        test.expect(f'{amount} {term}.' in desc,tag,'settlements',amount,term,desc)
        tiny=population in ('небольшое население','совсем мало жителей','tiny population')
        estimate='Жителей совсем мало.' if tiny else 'Население — '+population+'.'
        test.expect(estimate in desc,tag,'population',population,desc)
        test.expect('«'+title+'»' in name and page[y][:51]==screen[y][:51],tag,'unchanged list',name)
        test.stats['civilizations']+=1
    return test.result('adv-origins')


if __name__=='__main__':
    assert len(sys.argv)>1
    numbers={r[2]:r[3] for r in rows('phrases',BUILD) if r[:2]==['D','num']}
    assert all([check(trial,numbers) for trial in sys.argv[1:]])

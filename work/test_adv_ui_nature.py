"""Check Adventure values, independent cultural defaults and personal choices."""

import re
import sys

from evidence import Evidence


def check(trial):
    test=Evidence(trial)
    w,h,rows=test.snap('detail')
    test.expect(rows[23][1:29].rstrip()=='Власть','power',rows[23])
    test.expect(rows[19][1:29].rstrip()=='Закон','law',rows[19])
    test.expect('Задайте ценности и характер.' in rows[16] and '[К] — норма культуры.' in rows[16]
                and '0 — нейтральное отношение.' in rows[16],'legend',rows[16])
    for y in range(19,52):
        test.expect(rows[y][51:54]==' 0 ' and rows[y].count('[К]')==1,'neutral and culture',y,rows[y])
        test.expect(re.findall(r'-+|\++',rows[y][29:78])==['---','--','-','+','++','+++'],'scale',y)
        test.stats['values']+=1
    for name in ['neutralInk','powerInk']:
        ink=test.raw(name)
        test.expect('{50:0/2/false}  0 ' in ink and '{68:6/0/true}[К]' in ink,name,'law')
    power=test.raw('powerInk').splitlines()[4]
    test.expect('{54:6/0/true}[К]' in power and '{71:0/2/false} +++' in power,'power',power)
    _,_,offset=test.snap('offset')
    _,_,bottom=test.snap('bottom')
    _,_,reopened=test.snap('reopened')
    for y in range(19,52):
        test.expect(rows[y][1:79]==reopened[y][1:79],'return',y)
        if y>19:
            test.expect(rows[y][1:79]==offset[y-1][1:79],'scroll',y)
    test.expect([rows[j][1:29].strip() for j in (30,39,41,42,47)]==
                ['Искусство','Ремесло','Мастерство','Трудолюбие','Торговля'],'distinct values')
    for key in ('neutral','power','detail','offset','reopened','bottom'):
        t=test.raw(key)
        test.expect(not re.search('[a-zA-Z]',t.split('\n',1)[1]),key,'untranslated')
    facets={}
    for page,first in [(rows,0),(offset,1),(bottom,104-h)]:
        for y in range(19,h-2):
            i=y+first-52
            if i<0:
                continue
            label=page[y][1:29].rstrip()
            test.expect(label and page[y][29]==' ' and not label.endswith(('—','-','...')),
                        i,'facet label',label)
            test.expect(facets.setdefault(i,label)==label,'duplicate view',i)
            test.expect(page[y][29:78].split()==['<<<','<<','<','---','>','>>','>>>'],i,'controls')
    test.expect(len(set(facets.values()))==50,'facets',len(facets))
    for i,expected in [(12,'Легко сдаётся — упорствует'),(15,'Сварливость — льстивость'),
                       (17,'Ищет советов — отвергает их'),(27,'Мягок/беспристрастен/жесток'),
                       (29,'Отчаяние/надежда/уверенность'),(40,'Медлит — действует сгоряча'),
                       (31,'Бесстыдство — застенчивость'),(36,'-> Сила привязанности'),
                       (49,'-> Тяга к искусству')]:
        test.expect(facets.get(i)==expected,'facet',i,facets.get(i))
    test.stats['facets']=len(facets)
    personal=next(s[2] for s in test.table('editedBox') if s[0]=='personal_values_text')
    test.expect('власть над другими' in personal.replace('|',' '),'biography',personal)
    again=test.raw('reopenedInk').splitlines()
    test.expect('{50:0/2/false}  0 ' in again[3] and '{71:0/2/false} +++' in again[7],'selection')
    test.expect('Принять характер' in test.raw('summary') and 'Принять снаряжение' in test.raw('equipment'),
                'continue')
    return test.result('adv-nature')


if __name__=='__main__':
    assert len(sys.argv)>1
    assert all([check(trial) for trial in sys.argv[1:]])

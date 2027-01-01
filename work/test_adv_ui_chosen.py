"""Verify the Chosen path in the temple town of the 65-year test world."""

import re
import sys

from evidence import Evidence

DEGREE={
    100:('непоколебимая','Ваша вера непоколебима.'),
    82:('крепкая','Вы верно служите своему божеству.'),
    50:('умеренная','Вы чтите своё божество.'),
    18:('слабая','Вы лишь изредка чтите это божество.'),
    1:('шаткая','Вы сомневаетесь в своей вере.'),
}
RACES={'DWARF':('Дварф','дварфа'),'GOBLIN':('Гоблин','гоблина'),'HUMAN':('Человек','человека')}


def clean(s):
    return ' '.join(s.replace('|',' ').split())


def check(trial):
    t=Evidence(trial)
    plan=t.raw('plan')
    race=re.search(r'^pickhero (\w+)$',plan,re.M)[1]
    nom,acc=RACES[race]
    status=t.raw('status')
    t.expect('verified region20832 year 65 sites ' in status and 'verified race '+race+' slot ' in status,
             'wrong test world or race',race)
    for name,mode in [('chosenFate',0),('originsInfo',4),('chosenInfo',5)]:
        fields=dict(t.table(name))
        t.expect(fields['mode']==str(mode) and fields['chosen_destiny']=='0' and fields['chosen_allowed']=='true',
                 name,'path',fields['chosen_destiny'])
    person=dict(t.table('chosenFields'))
    t.expect(person['race']==fields['chosen_race'] and person['quick_entity_id']=='113','people and civilization')
    t.expect((person['start_site_id'],person['worship_hfid'],person['worship_enid'])==('65','296','203'),
             'home, deity and temple')
    for key in ('goodsite','religious_practice_option','background_option_unit'):
        t.expect(person[key].endswith(' len=1'),key,person[key])
    w,h,menu=t.snap('race1')
    t.expect('Выбрать '+acc in menu[h-3],'race selection',menu[h-3])
    w,h,civ=t.snap('origin0')
    t.expect(nom+' — избранник' in civ[11] and 'Ритдур — «Слабые Империи»' in civ[15]
             and 'Выбрать Ритдур' in civ[h-3],'civilization and destiny',civ[11],civ[15])
    t.expect('Человеческая цивилизация «Слабые Империи»' in '\n'.join(civ),'origin card')
    log={r[0]:r[1:] for r in t.table('backgrounds')}
    jobs=t.table('occupations')
    t.expect(len(jobs)==1 and jobs[0][2]=='RECRUIT','only profession',jobs)
    pages={}
    god='Муп, '+('' if race=='HUMAN' else 'человеческий ')+'бог болезней, порчи и смерти.'
    community='Личиночное Братство'
    for tag,row in log.items():
        w,h,page=t.snap(tag)
        pages[tag]=page
        story=' '.join(k[:52].strip() for k in page[16:23] if k[:52].strip())
        t.expect(not re.search('[a-zA-Z]|\\.\\.\\.', '\n'.join(page)),tag,'English or truncated')
        t.expect(story==clean(row[9]),tag,'visible paragraph',story[-89:],clean(row[9])[-89:])
        t.expect(row[0]==race and row[3]=='65' and row[4]=='RECRUIT' and row[6:8]==['296','203'],
                 tag,'selection',row[:9])
        label,words=DEGREE[int(row[8])]
        t.expect(re.fullmatch(r'Вы недавно стали доверенным лицом правителя по имени [А-ЯЁ][^.]+\. '+
                 re.escape('Ваш дом — человеческий городок Силообиталище. Судьба зовёт! Ваше божество — '+
                           god+' Ваша община — «'+community+'». '+words),story),tag,'chosen story',story)
        if row[2]=='2':
            t.expect('Вера — '+label in page[h-7] and 'Усилить' in page[h-7] and 'Ослабить' in page[h-7],
                     tag,'faith level',page[h-7])
        t.expect('Принять биографию' in page[h-3],tag,'accept')
    for i,level in enumerate(DEGREE):
        tag='faith'+str(i)
        t.expect(int(log[tag][8])==level,tag,'wrong level',log[tag][8])
    t.expect(pages['home'][26][2:49].strip()=='Силообиталище' and
             pages['home'][27][4:49].strip()=='Человеческий городок','home title')
    t.expect(pages['roles'][26][2:49].strip()=='Доверенное лицо','profession',pages['roles'][26])
    t.expect(pages['worship'][26][2:49].strip()==community and
             pages['worship'][27][4:49].strip()=='Религия с храмом','community',pages['worship'][26:28])
    def help_text(key):
        n=len(log[key][10].split('|'))
        return ' '.join(k[55:82].strip() for k in pages[key][h-6-n:h-6] if k[55:82].strip())
    place=help_text('homeInfo')
    t.expect('Силообиталище — человеческий городок.' in place and 'жителей' in place,'home help',place)
    tip=help_text('temple')
    reference=clean(log['temple'][10])
    temple=re.search(r'(?:They worship at|Они поклоняются в) (.+?)\.$',reference)
    t.expect(temple and 'Место поклонения — '+temple[1]+'.' in tip,'temple',reference,tip)
    t.expect('«'+community+'»' in tip and 'Божество — Муп' in tip,'temple help',tip)
    t.stats.update(faith_levels=len(DEGREE),communities=1,temples=int(bool(temple)))
    return t.result('adv-chosen')


if __name__=='__main__':
    assert len(sys.argv)>1 and all([check(name) for name in sys.argv[1:]])

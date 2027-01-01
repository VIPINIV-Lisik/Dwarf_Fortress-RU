"""Follow the party roster from three sheets to two distinct starting sites."""

import sys

from evidence import Evidence


def check(trial):
    t=Evidence(trial)
    t.expect('verified region20701 year 30 sites ' in t.raw('status'),'wrong test world')
    places={'6':'Тихокирка','7':'Лупоприветствуемый','13':'Светофантомы'}
    cards={r[0]:r[1:] for r in t.table('backgrounds')}
    names=[]
    homes=[]
    for i,(race,nom) in enumerate([('DWARF','Дварф'),('HUMAN','Человек'),('GOBLIN','Гоблин')]):
        tag='member'+str(i)
        w,h,page=t.snap(tag)
        row=cards[tag]
        sheet=dict(t.table('sheet'+str(i)))
        t.expect(row[0]==race and row[3]==sheet['start_site_id'],tag,'site or race')
        t.expect(row[3] in (('7','13') if race=='HUMAN' else ('6',)),tag,'home',row[3])
        name=page[10][10:53].strip()
        names.append(name)
        t.expect(name and page[10][54:].strip()==nom+',',tag,'name or people',page[10])
        cells=t.table('class'+str(i))[0]
        glyphs=[(x+53,int(c)) for x,c in enumerate(cells[1:]) if c in ('11','12')]
        t.expect(glyphs==[(54+len(nom)+2,12-int(row[1]))],tag,'sex symbol',glyphs)
        story=' '.join(s[:52].strip() for s in page[16:23] if s[:52].strip())
        t.expect(places[row[3]] in story,tag,'home name',story)
        if race=='HUMAN':
            outsider='Вы здесь чужая.' if row[1]=='0' else 'Вы здесь чужак.'
            t.expect(outsider in story,tag,'outsider',story)
        if row[3] not in homes:
            homes.append(row[3])
        for stage in ('skill','appearance','nature','gear','pet'):
            w,h,page=t.snap(stage+str(i))
            t.expect(page[10][10:53].strip()==name and page[10][54:].strip()==nom+',',
                     tag,stage,'same member',page[10])
        t.expect('Завершить подготовку' in page[h-3] and 'Добавить героя' in page[h-3],tag,'party controls')
        state=dict(t.table('phase'+str(i)))
        t.expect(state['mode']==('1' if i<2 else '12') and state['active_sheet_index']==str(min(i+1,2))
                 and state['csheet'].endswith(' len='+str(min(i+2,3))),tag,'member count')
        t.stats['members']+=1
    t.expect(len(homes)==2 and t.table('sites')==[[str(i),key] for i,key in enumerate(homes)],'home list')
    for tag,index in [('party',0),('startfirst',0),('startsecond',1),('startthird',1),('startback',0)]:
        w,h,page=t.snap(tag)
        state=dict(t.table('group' if tag=='party' else tag+'Data'))
        t.expect(state['mode']=='12' and int(state['selected_final_start_site_index'])==index,tag,'chosen home')
        t.expect(page[1][:42].strip()=='Вас ждут приключения! Состав отряда',tag,'heading',page[1])
        t.expect([s[:42].strip() for s in page[3:6]]==names,tag,'roster')
        t.expect([s[42:].strip() for s in page[4:11:3]]==[places[k] for k in homes]+[''],tag,'destinations')
        t.expect(page[h-3].strip()=='В путь!',tag,'start')
    t.stats.update(sites=len(homes),switches=2)
    return t.result('adv-party')


if __name__=='__main__':
    assert len(sys.argv)>1 and all([check(name) for name in sys.argv[1:]])

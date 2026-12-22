from common import *
def apply(t):
    t.exe_rows("""
2399 Выкопано клеток (
Вы сами выбираете цель игры. Для начала можно примкнуть к сельской общине и заслужить уважение соседей.
В этих руководствах вы найдёте и другие идеи.
И помните, [21]проигрывать весело! Теперь это личное!#
Вы сами выбираете цель игры. Попробуйте превратить поселение в баронство, а затем основать Горную обитель.
Хотя, если пропустить первые разделы справки, ваши дварфы, скорее всего, умрут с голоду!
И помните, [21]проигрывать весело!#
""")
    t.lines("""
Information sheets|Карточки
Information and guides|Справка и руководства
Click the help button|Нажмите «Справка»
Help|Справка
Open mining mode|Откройте раскопки
Finish mining|Завершите раскопки
Offices and administrative work|Кабинеты и управление
Bins, bags, and barrels|Ящики, мешки и бочки
Meeting areas and locations|Места встреч и заведения
Handling light aquifers|Слабые водоносные слои
Craftsdwarfship|Мастерство дварфов
Fisherman|Рыбак
fisherman|рыбак
Spearman|Копейщик
spearman|копейщик
Maceman|Булавоносец
maceman|булавоносец
Crossbowman|Арбалетчик
Legendary bard|Легендарный бард
legendary bard|легендарный бард
Legendary storyteller|Легендарный рассказчик
legendary storyteller|легендарный рассказчик
Trapping|Ловчее дело
Pressing|Отжим
Fish Dissection|Вскрытие рыбы
Animal Dissection|Вскрытие животных
Skinning|Снятие шкур
Record Keeping|Ведение учёта
Very Rusty|Почти забытый
Somewhat Rusty|Подзабытый
""", 'existing')
    path='data/vanilla/vanilla_creatures/objects/creature_standard.txt'
    data=t.text(path)
    terms={
        'CRAFTSMAN':('ремесленник','ремесленники'),'FISHERMAN':('рыбак','рыбаки'),
        'HAMMERMAN':('молотобоец','молотобойцы'),'SPEARMAN':('копейщик','копейщики'),
        'CROSSBOWMAN':('арбалетчик','арбалетчики'),'AXEMAN':('топорщик','топорщики'),
        'SWORDSMAN':('мечник','мечники'),'MACEMAN':('булавоносец','булавоносцы'),
        'PIKEMAN':('пикинёр','пикинёры'),'BOWMAN':('лучник','лучники'),
        'MASTER_CROSSBOWMAN':('Элитный арбалетчик','Элитные арбалетчики'),
        'MASTER_BOWMAN':('Элитный лучник','Элитные лучники'),
    }
    originals={}
    for k,(one,many) in terms.items():
        pattern=r'\[PROFESSION_NAME:'+k+r':([^:\]]+):([^\]]+)\]'
        m=re.search(pattern,data)
        assert m
        originals[k]=m[1]
        for txt,dst in zip(m.groups(),(one,many)):
            t.term(txt,dst,'ui')
            t.term(txt[0].upper()+txt[1:],dst[0].upper()+dst[1:],'ui')
            if [txt] in t.tables['capitalize'] and [dst] not in t.tables['capitalize']:
                t.tables['capitalize'].append([dst])
                t.changes.append((t.mark,'capitalize',txt,'',dst))
        data=re.sub(pattern,'[PROFESSION_NAME:'+k+':'+one+':'+many+']',data)
    t.updatefile(path,data)
    popup={'Hauling':'Маршруты вагонеток','The world':'Мир','Work details':'Бригады','Nobles':'Знать и управленцы'}
    for row in t.tables['dictionary'][:]:
        if row[0].startswith('Popup: '):
            term=row[0][7:]
            label=popup.get(term,t.value(term))
            if label:
                t.term(row[0],'Подсказка — '+label,'existing')
    t.lines("""
to paint the burrow.|для разметки участка.
Squad Defend Burrow|Отряд обороняет участок
Squad Defend Burrow From Target|Отряд защищает участок от врага
Milling Burrow|Ожидание на участке
Libraries|Библиотеки
Guildhalls|Залы гильдий
""")
    ranks=['Dabbling','Novice','Adequate','Competent','Skilled','Proficient','Talented','Adept','Expert','Professional','Accomplished','Great','Master','High Master','Grand Master','Legendary']
    skills=['Discipline','Concentration','Observation','Leadership','Tactics','Teaching','Appraisal','Intimidation','Judging Intent','Critical Thinking','Military Tactics','Negotiation','Record Keeping','Reading','Writing','Persuasion','Swimming','Balance','Coordination','Comedy']
    for i,rank in enumerate(ranks):
        rating=t.value(rank)
        if not rating:continue
        for skill in skills:
            label=t.value(skill)
            if not label:continue
            for src in (rank+' '+skill,rating+' '+label):
                t.term(src,label+' — ур. '+str(i),'ui')
        for profid,(single,many) in terms.items():
            term=originals[profid]
            t.term(rating+' '+term,rating+' '+single.lower(),'ui')


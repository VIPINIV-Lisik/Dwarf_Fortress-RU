import re


def apply(t):
    name='data/vanilla/vanilla_reactions/objects/reaction_other.txt'
    doc=t.text(name)
    for code,(was,now) in {
        'PROCESS_PLANT_TO_BAG':('переработать растение в мешок','обработать растение и собрать продукт в мешок'),
        'MAKE_SHEET_FROM_PLANT':('изготовить лист из растения','изготовить лист бумаги из растения'),
        'MAKE_SLURRY_FROM_PLANT':('растереть растение в пульпу','приготовить бумажную массу из растения'),
        'PRESS_PLANT_PAPER':('отпрессовать пульпу в лист бумаги','спрессовать лист бумаги из бумажной массы'),
        'MAKE_PEARLASH':('изготовить поташ','получить перлаш из поташа'),
    }.items():
        prefix=r'(\[REACTION:'+re.escape(code)+r'\]\s*\[NAME:)'
        doc,n=re.subn(prefix+re.escape(was)+r'\]',r'\g<1>'+now+']',doc)
        assert n==1,(code,n)
    t.updatefile(name,doc)
    for k,v in [('Green glass','Зелёное стекло'),('Crystal glass','Хрусталь')]:
        t.term(k,v,'existing')
    t.term('Make beds and various furniture here, as well as bins, barrels, and more.',
           'Здесь делают кровати и другую мебель, а также ящики, бочки и многое другое.', 'existing')
    # P rows follow the selected item. Keep the two GRIND_POWDER uses
    # distinct, even before the conditions editor expands the captions.
    uses={
        'powder grinding receptacle':'для растирания (ступка)',
        'powder grinding':'для растирания (пестик)',
        'stand-and-work':'для работы на высоте',
        'writing container':'для записей',
    }
    # A glazable or millable item can be processed. It has not necessarily
    # been glazed or ground. Only change the padded requirement fragments.
    attributes={
        'improvable', 'butcherable', 'millable', 'possibly buriable', 'undisturbed',
        'sharpenable', 'processable', 'processable (to vial)', 'processable (to barrel)',
        'solid', 'glazable', 'edged', 'on-ground', 'written-on', 'non-absorbent',
    }
    for row in t.tables['jobitems']:
        if row[:2]==['A','non-absorbent']:
            for i,ending in enumerate(('ий','ая','ее','ие'),2):
                t.change(row,i,'не впитывающ'+ending+' жидкость','jobitems',row[1])
        if row[0]=='A' and row[1] in attributes:
            t.term(row[1]+' ',row[2]+' ','existing')
        if row[0]!='P':
            continue
        key=row[1]
        if key in uses:
            t.change(row,2,uses[key],'jobitems',key)
        if key=="that isn't a bin":
            t.term(' '+key,' '+row[2],'existing')
        if key in ('liquid cooking','liquid scoop','powder grinding receptacle','powder grinding',
                   'meat carving','meat boning','meat slicing','meat cleaving','meat-carving holder'):
            t.term(key,row[2],'existing')
    for key,label in {
        'sewn-imageless':'без вышитого изображения',
        'honey-bearing':'содержащий мёд',
        'bag-processable':'пригодный для переработки (в мешок)',
        'non-artifact':'не артефакт',
        'lye/milk-free':'без щёлока и молока',
        'unengraved':'без гравировки',
        'unimproved':'без улучшений',
    }.items():
        t.term(key+' ',label+' ','existing')
    # The standalone tool labels also appear without a preceding noun.
    # In vanilla item_tool.txt, two items share each of DISPLAY_OBJECT
    # and CONTAIN_WRITING. The latter holds text, not writing supplies.
    for key,label in {
        'display object':'витрина или постамент',
        'offering placement':'алтарь для подношений',
        'heavy object hauler':'тачка для перевозки тяжестей',
        'sheet roller':'валики для свитка',
        'folded sheet protector':'книжный переплёт',
        'writing container':'свиток или тетрадь',
        'meal container':'посуда для подачи еды',
        'food storage':'ёмкость для хранения еды',
        'nest box':'гнездовой ящик',
    }.items():
        t.term(key,label,'existing')
        if key=='food storage':
            t.term(key+' ',label+' ','existing')


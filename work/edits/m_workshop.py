from common import *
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


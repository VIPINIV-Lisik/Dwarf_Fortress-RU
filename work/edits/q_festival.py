def apply(t):
    # Some generations of world data store "item" in the singular even
    # inside a list of offerings. Without this alias the native feat*
    # parser can discard all other activities in the same ceremony.
    t.pattern('The event featured {L@feat*}.','В программе — {L}.')
    t.pattern('It started at {S} and returned there after following its route.',
              'Пройдя по всему маршруту, участники шествия возвращаются к месту сбора в {S:pre}.')
    for rule in t.tables['phrases']+t.tprep:
        if rule[0]!='T':
            continue
        new=rule[2].replace(' в войне, если те ответят тем же.', ' в войне на условиях взаимности.')
        new=new.replace('в рамках праздника «{C}» проходит шествие. Его устраивает сообщество «{A}».',
                        'на празднике «{C}» сообщество «{A}» устраивает шествие.')
        new=new.replace('на празднике «{C}» проходит обряд. Его устраивает сообщество «{A}».',
                        'на празднике «{C}» сообщество «{A}» проводит обряд.')
        if new!=rule[2]:
            t.change(rule,2,new,'T',rule[1])
    feats={r[2]:r for r in t.dprep+t.tables['phrases'] if r[:2]==['D','feat']}
    for en,ru in [('criers in front','глашатаи во главе шествия'),('acrobats','выступление акробатов')]:
        t.change(feats[en],3,ru,'D/feat',en)
    for noun in ['предмет','предметs','предметы','предметов','item','items','object','objects']:
        for lead,ru in [('sacrifice of ','жертвенное подношение'),('giving of ','раздача подарков')]:
            for article in ['the ','']:
                key=article+lead+noun
                if key in feats:
                    t.change(feats[key],3,ru,'D/feat',key)
                else:
                    t.domain('feat',key,ru)

def apply(t):
    crafts={'tanner':'дубильщик','leatherworker':'кожевник','metalsmith':'металлург',
        'strand extractor':'добытчик нитей','animal dissector':'препаратор животных',
        'fish dissector':'препаратор рыбы','stonecrafter':'камнерез','thresher':'молотильщик',
        'fishery worker':'рыбопромысловик','suturer':'зашиватель ран'}
    for k,v in crafts.items():
        for label in sorted({k,k.title(),k.capitalize()}):
            t.term(label,v if label==k else v.capitalize(),'existing')
    t.terms_tsv('roster.tsv', layer='existing')
    t.pattern('Choose a vehicle for {A}.','Выберите вагонетку для маршрута «{A}».')
    # Stray in the stock list means that the animal has no individual owner.
    # Retain old aliases for previously translated labels.
    part=['ничей','ничья','ничьё','ничьи']
    for r in t.tables['agree']:
        if r[:2]==['A','stray']:
            for i,s in enumerate(part):
                t.change(r,i+2,s,'agree/A',r[1])
    for key in part:
        if not any(r[:2]==['A',key] for r in t.tables['agree']):
            t.tables['agree'].append(['A',key]+part)
            t.changes.append((t.mark,'agree/A',key,'',' '.join(part)))

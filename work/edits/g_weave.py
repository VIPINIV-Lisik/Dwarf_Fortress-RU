from common import *
def apply(t):
    agree=t.tables['agree']
    fix={
        'собачий':('собачья','собачье','собачьи'),
        'овечий':('овечья','овечье','овечьи'),
        'козий':('козья','козье','козьи'),
        'лисий':('лисья','лисье','лисьи'),
        'волчий':('волчья','волчье','волчьи'),
        'драконий':('драконья','драконье','драконьи'),
        'пещерно-драконий':('пещерно-драконья','пещерно-драконье','пещерно-драконьи'),
        'речной синий':('речная синяя','речное синее','речные синие'),
    }
    for row in agree:
        if row[0]=='A' and row[2] in fix:
            a=fix[row[2]]
            k=row[1]
            if k in row[3:]:t.change(row,1,a[row.index(k,3)-3],'agree/input',k)
            for i,v in enumerate(a):t.change(row,i+3,v,'agree/A',k)
    for row in t.tables['phrases']:
        if row[0]=='A' and row[1] in fix:
            for i,v in enumerate(fix[row[1]]):t.change(row,i+2,v,'A',row[1])
    main={tuple(r[:2]) for r in agree}
    def add(row):
        if tuple(row[:2]) in main:return
        main.add(tuple(row[:2]))
        agree.append(row)
        t.changes.append((t.mark,'agree/'+row[0],row[1],'',' '.join(row[2:])))
    for n,g in [('свинохвост','свинохвоста'),('лён','льна'),('рами','рами'),('хлопок','хлопка'),('джут','джута'),
                ('кенаф','кенафа'),('пенька','пеньки'),('конопля','конопли'),('крапива','крапивы'),
                ('шёлк гигантского пещерного паука','шёлка гигантского пещерного паука'),
                ('шёлк пещерного паука','шёлка пещерного паука')]:
        add(['M',n,n,g,'m','','','',''])
    for side in ['лев','прав']:
        for g,noun in [('f','перчатка'),('f','рукавица'),('f','латная рукавица'),('m','наруч'),('m','кастет')]:
            key=side+'ый '+noun
            dst=side+('ая' if g=='f' else 'ый')+' '+noun
            add(['N',key,g,dst])
            if key!=dst:add(['N',dst,g])
    for a,b in [('water','На поверхности капли воды.'),('mud','На поверхности грязь.'),
                ('snow','Предмет припорошен снегом.'),('ice','На поверхности наледь.'),
                ('blood','На поверхности кровь.'),('vomit','На поверхности рвотные массы.'),
                ('sweat','На поверхности пот.'),('salt water','На поверхности капли солёной воды.'),
                ('stagnant water','На поверхности капли стоячей воды.')]:
        for u in ['It is покрытый with ','It is covered with ']:
            t.pattern(u+a+'.',b)
    for s in ['Он сделан из ','It is made from ','It is made of ']:
        for m,g in [('шёлк','шёлка'),('шерсть','шерсти'),('шёлковый','шёлка'),('шерстяной','шерсти')]:
            t.pattern(s+'{C} '+m+' ткань.','Ткань из '+g+' {C:gen}.')
        t.pattern(s+'{C} ткань.','Ткань из волокон {C:gen}.')
    t.pattern('It is покрытый with {C} blood.','На поверхности кровь {C:gen}.')
    t.pattern('It is покрытый with {C} кровь.','На поверхности кровь {C:gen}.')
    t.lines("""
fishermen|рыбаки
fishery worker|работник рыбной мастерской
fishery workers|работники рыбной мастерской
Woodworker|Мастер по дереву
woodworker|мастер по дереву
Woodworkers|Мастера по дереву
woodworkers|мастера по дереву
Judger of Intent|Знаток чужих намерений
Record Keeper|Счетовод
Record keeper|Счетовод
record keeper|счетовод
""",'existing')


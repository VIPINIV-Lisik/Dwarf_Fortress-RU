from manager import static
from music_lex import *
def apply(t):
    jobs,mat=static(t.tables['agree'])
    for k,v in jobs.items():
        if k!=v:
            t.term(k,v,'ui')
            t.term(k[0].lower()+k[1:],v[0].lower()+v[1:],'ui',replace=False)
    t.extra['df-ru/adaptation/orders.tsv']=to_tsv(sorted(jobs.items()))
    t.extra['df-ru/adaptation/parts.tsv']=to_tsv(list(forms()))
    # Both the recipe line and the work-order editor format these as fragments.
    for token,noun,acc,gender in labels():
        for en,ru in [('Make','Изготовить'),('Forge','Выковать'),('make','изготовить'),('forge','выковать')]:
            t.pattern(en+' {N} '+token,ru+' '+acc+' для «{N}»')
        t.pattern('Изготовить: '+token+' {N}','Изготовить '+acc+' для «{N}»')
        t.pattern('Изготовить: {N} '+token,'Изготовить '+acc+' для «{N}»')
        t.pattern('Ковать {N} '+token,'Выковать '+acc+' для «{N}»')
        t.pattern('{N} '+token,noun+' для «{N}»',front=False)
    for k,v in [('Assemble','Собрать'),('assemble','собрать')]:
        t.pattern(k+' {N}',v+' инструмент «{N}»',front=False)
    t.lines("""
Can use any shop|Любая мастерская
Can use any workshop|Любая мастерская
A manager is required to add work orders to the shop.|Для заказов в мастерской нужен управляющий.
A manager is required to manage work orders.|Для выполнения заказов нужен управляющий.
water слой|слой воды
Water слой|Слой воды
water layer|слой воды
Water layer|Слой воды
water покрытие|следы воды
salt water слой|слой солёной воды
mud слой|слой грязи
ice слой|слой льда
blood слой|слой крови
snow слой|слой снега
sweat слой|слой пота
magma слой|слой магмы
tears слой|следы слёз
vomit слой|следы рвоты
mucus слой|слой слизи
slime слой|слой слизи
salt water layer|слой солёной воды
mud layer|слой грязи
ice layer|слой льда
blood layer|слой крови
snow layer|слой снега
sweat layer|слой пота
magma layer|слой магмы
tears layer|следы слёз
vomit layer|следы рвоты
mucus layer|слой слизи
slime layer|слой слизи
""",layer='ui')
    t.term('Can use any shop','Любая мастерская','both')
    for base,dst in [('blood','крови'),('tears','слёз'),('vomit','рвоты'),('sweat','пота')]:
        for end in (' layer',' слой'):
            t.pattern('{C} '+base+end,'следы '+dst+' {C:gen}')


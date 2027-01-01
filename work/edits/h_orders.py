from common import to_tsv
from edits.p_products120 import order_agreement
from manager import static
from music_lex import forms, labels


def apply(t):
    jobs,_=static(order_agreement(t.tables['agree']))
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
    t.term('Can use any shop','Любая мастерская','both')
    t.lines("""
Can use any workshop|Любая мастерская
A manager is required to add work orders to the shop.|Для заказов в мастерской нужен управляющий.
A manager is required to manage work orders.|Для ведения заказов нужен управляющий.
""",layer='ui')
    t.terms_tsv('surface-layers.tsv', layer='ui')
    for base,dst in [('blood','крови'),('tears','слёз'),('vomit','рвоты'),('sweat','пота')]:
        for end in (' layer',' слой'):
            t.pattern('{C} '+base+end,'следы '+dst+' {C:gen}')


from common import *

def apply(t):
    first=len(t.tprep)
    for key,ru in [
        ('дварфийский','дварфов'),('человеческий','людей'),
        ('эльфийский','эльфов'),('кобольдский','кобольдов'),
        ('гоблинский','гоблинов'),('гномий','гномов'),
    ]:t.domain('peoples',key,ru)
    for tense in ('is','was'):
        for src,kind in [('группа из','сообщество'),('цивилизация','цивилизация')]:
            t.pattern('{A} '+tense+' a {K@peoples} '+src+' {W}.',
                      '{A} — '+kind+' {K} в мире «{W}».')
        for god,label,pro in [('бог','бога','его'),('богиня','богиню','её')]:
            t.pattern('{A} '+tense+' a {K@peoples} религия {W} сплочены поклонением {G}, a {R@peoples} '+god+' of {B@sph*}.',
                      '{A} — религиозная община {K} в мире «{W}». Здесь почитают '+label+' {R} по имени {G}. Сферы '+pro+' влияния — {B}.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]

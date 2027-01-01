from edits._glossary import office
from edits.f_legends import event


def apply(t):
    first=len(t.tprep)
    office(t,'captain')
    for tense in ('is','was'):
        for label in ('счетный двор','счётный двор'):
            t.pattern('{A} '+tense+' '+label+' in {S}.','«{A}» — счётный двор в {S:pre}.')
    for source,target in [
        ('{A} moved to study in {S} in order to be with the master.',
         '{A} переезжает учиться в {S:acc}, чтобы быть рядом с наставником.'),
        ('{A} moved to study in {S} in order to pursue scholarship.',
         '{A} переезжает в {S:acc}, чтобы заняться наукой.'),
        ('{A} moved to study in {S}.','{A} переезжает учиться в {S:acc}.'),
        ('{A} moved to {H} in {S}.','сообщество «{A}» перебирается в «{H}» в {S:pre}.'),
        ('{A} was entombed in {S} within {H}.','{A:acc} хоронят в {S:pre}. Место погребения — «{H}».'),
        ('{A} prayed inside {H} in {S}.','{A} молится в святилище «{H}» в {S:pre}.'),
        ('{A} became the primary criminal organization in {S}.','группа «{A}» становится главной преступной организацией в {S:pre}.'),
        ('{A} formed.','возникает сообщество «{A}».'),
        ('{A} preached to {B}, inveighing against {C} at {S}.',
         '{A} выступает в {S:pre} с проповедью перед общиной «{B}» и обличает сообщество «{C}».'),
        ('{A} promised {B} a position in {C} under the influence of {D}.',
         'под влиянием {D:gen} {A} обещает {B:dat} должность в сообществе «{C}».'),
        ('{A} became the {R@office} of {C}, appointed by {B} in fulfillment of a promise.',
         '{B}, исполняя обещание, назначает {A:acc} на должность «{R}» в сообществе «{C}».'),
        ('{A} was convicted of attempted kidnapping by {B}.',
         'в сообществе «{B}» {A:acc} осуждают за попытку похищения.'),
    ]:
        event(t,source,target)
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]

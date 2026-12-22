from common import *
from edits.f_legends import event

def apply(t):
    first=len(t.tprep)
    # The date in a figure's first paragraph is a year, never a toponym.
    # Parent links are kept in the nominative, including nonhuman names.
    for tense in ('is','was'):
        for article in ('a','an'):
            t.pattern('{A} '+tense+' '+article+' {B} born in {C}.',
                      '{A} — {B}. Год рождения — {C}.',promote=True)
        for he,ru,pronoun in [('He','Он','Его'),('She','Она','Её'),('It','Это','Его')]:
            t.pattern(he+' '+tense+' of unknown parentage.',pronoun+' родители неизвестны.')
            for art in ('the ',):
                t.pattern(he+' '+tense+' '+art+'{R} of {A} and {B}.',
                          pronoun+' родители — {A} и {B}. '+ru+' их {R}.')
    for phrase,translation in [
      ('{A} and {B} became lovers.','{A} и {B} влюбляются друг в друга.'),
      ('{A} and {B} became childhood friends.','{A} и {B} ещё детьми становятся друзьями.'),
      ('{A} and {B} cemented a bond of friendship amidst the horror of combat.','{A} и {B} скрепляют дружбу в пылу сражения.'),
      ('{A} and {B} become friends over a shared love of athletics.','{A} и {B} становятся друзьями благодаря общей любви к спорту.'),
      ('{A} became infatuated with {B}.','{A} влюбляется в {B:acc}.'),
      ('{A} was murdered by {B} in {C}.','{A} гибнет от руки убийцы {B:gen} в {C:pre}.'),
      ('{A} was shot and killed by {B} in {C}.','{A} гибнет от выстрела {B:gen} в {C:pre}.'),
      ('{A} murdered {B} in {S}.','{A} убивает {B:acc} в {S:pre}.'),
      ('{A} shot and killed {B} in {S}.','{A} убивает выстрелом {B:acc} в {S:pre}.'),
      ('{A} and {B} broke up.','{A} и {B} расстаются.'),
      ('{A} abducted {B} from {S}.','{A} похищает {B:acc} из {S:gen}.'),
      ('{A} сражается в {D} in {S}.','{A} участвует в сражении «{D}» в {S:pre}.'),
      ('{A} сражается в {D} в защиту {S}.','{A} участвует в сражении «{D}», защищая {S:acc}.'),
      ('{A} сражается в {D}, нападение на {S}.','{A} участвует в сражении «{D}», нападая на {S:acc}.'),
      ('{A} сражается в {D}.','{A} участвует в сражении «{D}».'),
      ('{A} recruited монахs into {B} in {S}.','{A} привлекает монахов в сообщество «{B}» в {S:pre}.'),
    ]:event(t,phrase,translation)
    for a in ('a','an'):
        for b in ('a','an'):
            event(t,'{A} changed {B} from '+a+' {X} into '+b+' {N}.',
                    '{A} превращает {B:acc} из {X:gen} в {N:acc}.')
    t.domain('ent_gen','others','других погибших')
    for obj,verbal in [('a grotesque pillar','вмуровывает тела {L} в чудовищную колонну'),
                       ('a grisly mound','складывает тела {L} в страшную груду')]:
        event(t,'the bodies of {L@ent_gen*} were added to '+obj+' by {A} in {B}.','{A} '+verbal+' в {B:pre}.')
    t.pattern('There were {N} competitors including {A}.','Число участников — {N}. Среди них — {A}.')
    t.pattern('There were {N} competitors.','Число участников — {N}.')
    for cause,result in [('a nightmare','кошмар'),('a dream','сон')]:
        event(t,'{X} was authored by {A} in {B} after '+cause+'.',
                '{A} пишет сочинение «{X}» в {B:pre}. На это автора вдохновляет '+result+'.')
    for pre in (', as ',' as '):
        tail='", formed a false friendship with {B} in order to extract information in {S}.'
        event(t,'{A}'+pre+'"the {X} the {J} of {H}'+tail,
                '{A} выдаёт себя за другого ({X}, {J} из {H:gen}) и втирается в доверие к {B:dat}, чтобы выведать тайны в {S:pre}.')
        event(t,'{A}'+pre+'"the {J} of {H}'+tail,
                '{A} заводит мнимую дружбу с {B:ins}, чтобы выведать тайны в {S:pre}. Вымышленная личность — {J} из {H:gen}.')
    for pronoun in ('he','she','it'):
        event(t,'{A} fooled {B} into believing '+pronoun+' was "the {X} the {J} of {H}".',
                '{A} вводит в заблуждение сообщество «{B}». Вымышленная личность — {J} из {H:gen}, народ — {X}.')
        event(t,'{A} fooled {B} into believing '+pronoun+' was "the {J} of {H}".',
                '{A} вводит в заблуждение сообщество «{B}». Вымышленная личность — {J} из {H:gen}.')
    # Do not let a single 'master' match the start of 'master of beasts'.
    t.domain('office','holy beginning','священное начало')
    # These rules need to run before the more general capture for authors,
    # missing names and animal transformations.
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]

from common import *
from edits.f_legends import event

def apply(t):
    first=len(t.tprep)
    # This title has its own "of". The generic office rule ends the title
    # at the first preposition and treats "the guard of" as part of the site.
    event(t,'{A} became the captain of the guard of {B}.',
          '{A} получает должность «капитан стражи» в {B:pre}.')
    for ending,route in [(' via {E}',' при посредничестве {E:gen}'),('','')]:
        event(t,'{A} began accepting bribes in exchange for leniency as the captain of the guard of {B} under the influence of {D}'+ending+'.',
              'под влиянием {D:gen}'+route+' {A} начинает за взятки смягчать наказания, занимая должность «капитан стражи» в сообществе «{B}».')
    # Keep the short rule last, or the organisation absorbs 'under the influence of ...'.
    event(t,'{A} began accepting bribes in exchange for leniency as the captain of the guard of {B}.',
          '{A} на посту капитана стражи в сообществе «{B}» начинает за взятки смягчать наказания.')
    for pronoun in ('himself','herself','itself'):
        event(t,'{A} drowned '+pronoun+' in {S}.','{A} тонет в {S:pre}.')
    for form in ('{A} was crucified by {B} in {S}.','{B} crucified {A} in {S}.'):
        event(t,form,'{B} распинает {A:acc} в {S:pre}.')
    # Treat a named building and its town as two distinct links. Inflecting
    # the whole clause as one noun can corrupt the first word of the building.
    for episode in ('{D@coll}','{D}'):
        event(t,'{I} was looted from {H} in {S} by {A} during '+episode+'.',
              '{A} вывозит «{I}» из здания «{H}» в поселении «{S}» как добычу. Событие носит имя «{D}».')
    event(t,'{I} was looted from {S} by {A} after defeating {B}.',
          '{A} побеждает {B:acc} в {S:pre} и забирает в качестве трофея «{I}».')
    for code,value in [
      ('baron consort','супруг баронессы'),('baroness consort','супруга барона'),
      ('count consort','супруг графини'),('countess consort','супруга графа'),
      ('duke consort','супруг герцогини'),('duchess consort','супруга герцога'),
      ('king consort','супруг королевы'),('queen consort','супруга короля'),
      ('first crypt','первый склеп')]:t.domain('office',code,value)
    for action,verb in [('assassinate','убить'),('abduct','похитить')]:
        for suffix,route in [(' via {D}',' через посредника по имени {D}'),('','')]:
            event(t,'{A} plotted to '+action+' {B} under the influence of {C}'+suffix+'.',
                  'под влиянием {C:gen} {A} замышляет '+verb+' {B:acc}'+route+'.')
            event(t,'{A} plotted to '+action+' {B} approached by {C} to handle the matter directly or through another party'+suffix+'.',
                  '{C}'+route+' обращается к {A:dat} с предложением '+verb+' {B:acc} лично или поручить это кому-то ещё.')
    for source,target in [
        ('{A} surprised {B}.','{A} застаёт {B:acc} врасплох.'),
        ('{A} cornered {B}.','{A} загоняет {B:acc} в угол.'),
        ('{X} was stored in {H} in {S} by {A}.','{A} оставляет {X} на хранение в здании «{H}» в {S:pre}.'),
        ('{X} was stored in {S} by {A}.','{A} оставляет {X} на хранение в {S:pre}.'),
        # Match the passive first. Otherwise {A} absorbs "was" and {B}
        # absorbs "by", reversing victim and attacker in the active rule.
        ('{A} was struck down by {B} with {I} in {S}.','{B} сражает {A:acc} в {S:pre}. Орудие убийства — «{I}».'),
        ('{A} was struck down by {B} with {I}.','{B} сражает {A:acc}. Орудие убийства — «{I}».'),
        ('{A} struck down {B} with {I} in {S}.','{A} сражает {B:acc} в {S:pre}. Орудие убийства — «{I}».'),
        ('{A} struck down {B} with {I}.','{A} сражает {B:acc}. Орудие убийства — «{I}».'),
        ('{A} purchased finely-crafted equipment.','{A} покупает искусно изготовленное снаряжение.'),
        ('{A} purchased superior quality equipment.','{A} покупает превосходное снаряжение.'),
        ('{A} visited {S} on a pilgrimage.','во время паломничества {A} посещает {S:acc}.'),
        ('{A} held a deep hatred of {B} due to religious persecution.',
         '{A} испытывает глубокую ненависть к {B:dat} из-за гонений на верующих.'),
        ('{A} held a deep hatred of {B} due to persecution.',
         '{A} испытывает глубокую ненависть к {B:dat} из-за преследований.'),
        ('{A} aroused general suspicion in {S} after appearing not to age.',
         'в {S:pre} все начинают подозревать неладное, заметив, что {A} совсем не стареет.'),
        ('{A} taught {B} тайны жизни и смерти.','{A} открывает {B:dat} тайны жизни и смерти.'),
        ('{A} withdrew from society in {S}.','{A} удаляется от общества и живёт в уединении в {S:pre}.'),
        ('{A} fought with and subdued {B}.','{A} вступает в схватку с {B:ins} и одерживает верх.'),
        ('{A} and {B} became friends due to a shared interest in engineering after a scholarly lecture in {S}.',
         'после научной лекции в {S:pre} {A} и {B} становятся друзьями благодаря общему увлечению инженерным делом.'),
        ('{A} was taken by a fey mood in {S}.','в {S:pre} на {A:acc} нисходит таинственное вдохновение.'),
        ('{A} went berserk in {S} after failing to create an artifact.',
         'после неудачной попытки создать артефакт {A} впадает в буйство в {S:pre}.'),
    ]:event(t,source,target)
    for direct,passive,verbal in [
        ('buried {B} alive','buried alive','погребает {B:acc} заживо'),
        ('drowned {B}','drowned','топит {B:acc}'),
        ('fed {B} to beasts','fed to beasts','отдаёт {B:acc} на растерзание зверям')]:
        for form in ('{B} was '+passive+' by {A} in {S}.','{A} '+direct+' in {S}.'):
            event(t,form,'{A} '+verbal+' в {S:pre}.')
    t.pattern('{A} was expelled with many others and some sacred sites were desecrated.',
              '{A:acc} и многих других изгоняют. Часть святынь подвергается осквернению.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]

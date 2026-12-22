from common import *
from edits.f_legends import event
def crimes(t):
    for kind,action in [
            ('accepting bribes in exchange for leniency','брать взятки за снисхождение'),
            ('embezzling funds','присваивать казённые деньги'),
            ('accepting bribes','брать взятки'),
            ('taking bribes','брать взятки'),
            ('acting as a spy','шпионить')]:
        for end,result in [
            (' under the influence of {C} via {V}',' по наущению {C:gen} при посредничестве {V:gen}'),
            (' under the influence of {C}',' под влиянием {C:gen}'),
            ('','')]:
            for role in ('{R@office}','{R}'):
                event(t,'{A} began '+kind+' as the '+role+' of {B}'+end+'.','{A} на посту «{R}» в {B:pre} начинает '+action+result+'.')
    for role in ('{R@office}','{R}'):
        event(t,'{A} ceased to be the '+role+' of {B}.','{A} оставляет пост «{R}» в {B:pre}.')
        event(t,'members of {B} collaborated to create the position of '+role+'.','члены организации «{B}» общими усилиями учреждают должность «{R}».')
        t.pattern('The {C} встретился the {A} and получил звание as '+role+' of {B}.','{C} встречается с {A:ins} и получает звание «{R}» в {B:pre}.')
    for k,v in [
        ('embezzlement','растрату'),('bribery','взяточничество'),('murder','убийство'),
        ('theft','кражу'),('attempted theft','попытку кражи'),('treason','измену'),('conspiracy','заговор'),
        ('espionage','шпионаж'),('kidnapping','похищение'),('corruption','коррупцию'),
        ('accepting bribes','получение взяток'),('attempted murder','покушение на убийство'),
        ('vandalism','вандализм'),('assault','нападение'),('smuggling','контрабанду')]:
        t.domain('offense',k,v)
    for k,v in [
        (' and sentenced to death',' и приговаривает к смерти'),
        (' and imprisoned for a term of {N@num} years',' и отправляет в тюрьму на срок в {N} лет'),
        (' and imprisoned for a term of one year',' и отправляет в тюрьму на год'),
        (' and imprisoned for a term of {N@num} days',' и отправляет в тюрьму на срок в {N} дней'),
        (' and imprisoned',' и отправляет в тюрьму'),
        (' and executed',' и казнит'),(' and exiled',' и отправляет в изгнание'),('','')]:
        event(t,'due to ongoing surveillance as the plot unfolded, {A} was convicted of {R@offense} by {B}'+k+'.','благодаря непрерывному наблюдению за ходом заговора суд в {B:pre} осуждает {A:acc} за {R}'+v+'.')
        event(t,'after being recognized and arrested, {A} confessed and was convicted of {R@offense} by {B}'+k+'.','после опознания и ареста {A} признаётся в содеянном. Суд в {B:pre} выносит приговор за {R}'+v+'.')
        event(t,'{A} was convicted of {R@offense} by {B}'+k+'.','суд в {B:pre} осуждает {A:acc} за {R}'+v+'.')
def more(t):
    for k,v in [
        ('{A} learned тайны жизни и смерти from {B}.','{A} постигает тайны жизни и смерти благодаря {B:dat}.'),
        ('{A} learned the secrets of life and death from {B}.','{A} постигает тайны жизни и смерти благодаря {B:dat}.'),
        ('{A} learned {Q} from {B}.','{A} получает новые знания от {B:gen} и постигает {Q:acc}.'),
        ('{A} began hunting great beasts in {S}.','{A} начинает охоту на великих зверей в {S:pre}.'),
        ('{A} was claimed by {B} from afar.','{B} издалека заявляет свои права на {A:acc}.'),
        ('{A} was looted from {S} by {B} during {D@coll}.','{B} вывозит {A:acc} из {S:gen} как добычу. Событие носит имя «{D}».'),
        ('{A} was looted from {S} by {B} during {D}.','{B} вывозит {A:acc} из {S:gen} как добычу. Событие носит имя «{D}».'),
        ('{A} toppled the government of {B} of {C} and assumed control in {S}.','{A} свергает правительство {B:gen} из {C:gen} и захватывает власть в {S:pre}.'),
        ('{A} became obsessed with {H} own mortality and sought to extend {P} life by any means due to envy of those that live on.','{A} из зависти к бессмертным не может избавиться от мыслей о смерти и ищет любой способ продлить свою жизнь.'),
        ('the bodies of {L@ent_gen*} were hung from a {R} on {X} by {A} in {B}.','в {B:pre} по приказу {A:gen} тела {L} подвешивают на дерево ({R}). Для этого используют {X:acc}.'),
        ('the body of {L} was hung from a {R} on {X} by {A} in {B}.','в {B:pre} по приказу {A:gen} тело {L:gen} подвешивают на дерево ({R}). Для этого используют {X:acc}.'),
        ('{A} held a procession in {B} as part of {C}.','в {B:pre} в рамках праздника «{C}» проходит шествие. Его устраивает сообщество «{A}».'),
    ]:event(t,k,v)
    for k,v in [
        (' that war might rage forever','ради вечной войны'),
        (' that great fortresses might be raised and tested in siege','чтобы возводились великие крепости и осады испытывали их на прочность'),
        (' after pondering the ineffable subtleties of {S}','после долгих размышлений о том, что такое {S}'),
        (' in order to further {S}','ради цели «{S}»'),
        ('','')]:
        event(t,'{A} aided {B} in becoming a permanent part of the living world'+k+'.','{A} помогает {B:dat} навсегда закрепиться в мире живых'+(' '+v if v.startswith(('ради','после')) else ', '+v if v else '')+'.')
    for k,v in [
        ('It started at {S} and ended at {E}.','Путь шествия пролегает от {S:gen} до {E:gen}.'),
        ('The support of {A@ent_gen*} was crucial to the coup.','Решающую роль в перевороте сыграла поддержка {A}.'),
        ('"I am {X}, из самых глубин Преисподней.','«Я — {X} из глубин преисподней.'),
        ('На плите начертано: "I am {X}, из самых глубин Преисподней.','На плите начертано: «Я — {X} из глубин преисподней.'),
        ('By {X}, Я связываю себя с этим местом.".','Именем {X:gen} я связываю себя с этим местом».'),
        ('Произведение связано с the settling of {A} in {B} in {Y}.','В произведении рассказано, как в {Y} году {A} поселяется в {B:pre}.'),
        ('Произведение связано с the start as a {J} of {A} in {B} in {Y}.','В произведении рассказано, как в {Y} году {A} выбирает занятие «{J}» в {B:pre}.'),
        ('Произведение связано с the start as an {J} of {A} in {B} in {Y}.','В произведении рассказано, как в {Y} году {A} выбирает занятие «{J}» в {B:pre}.'),
        ('Текст {Q} and it содержит {S}.','Повествование {Q}. В тексте встречаются {S}.'),
        ('It is инкрустирован {X}.','Материал инкрустации — {X}.'),
        ('Этот предмет угрожает шипами из {X}.','Из предмета грозно торчат шипы из {X:gen}.'),
        ('Этот предмет украшен висящими кольцами {X} рог.','С предмета свисают кольца из рога {X:gen}.'),
        ('Этот предмет украшен висящими кольцами {X}.','С предмета свисают кольца из {X:gen}.'),
        ('Текстовая часть состоит из a {N} page {X} , озаглавленный как {T}за авторством {A}.','Это {X} «{T}» объёмом в {N} стр. Автор — {A}.'),
        ('Текстовая часть состоит из a {N} page {X} , озаглавленный как {T}.','Это {X} «{T}» объёмом в {N} стр.'),
    ]:t.pattern(k,v,promote=True)
    for loc in ('таверна','рынок','библиотека','медовый зал','госпиталь','крепость','подземелье','гробница','башня','святыня','святилище','курган','убежище','зал гильдии','храм','бастион','цитадель','тюрьма','дом','дерево-дом','пещера','цех','гильдия','лагерь','логово','катакомбы','дом на дереве','шпиль преисподней','подземная крепость'):
        t.pattern('{A} was '+loc+' in {S}.','«{A}» — '+loc+' в {S:pre}.',promote=True)
    for pref,desc in [('этоn ',''),('это ',''),('это хорошего исполнения ','умело выполненное '),('это превосходного исполнения ','великолепное ')]:
        for article in ('a ','an ',''):
            t.pattern('На предмете '+pref+'изображение of '+article+'{X} in {M}.','На предмете — '+desc+'изображение из {M:gen}. На нём {X}.',promote=True)
def apply(t):
    crimes(t)
    more(t)


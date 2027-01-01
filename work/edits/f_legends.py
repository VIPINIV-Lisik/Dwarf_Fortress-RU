from edits._glossary import OCCUPATIONS, office


def event(t,src,dst):
    for a,b in [('In {T@when} of {Y}, ','{T} {Y} года '),('In {Y}, ','В {Y} году '),('In a time before time, ','В незапамятные времена ')]:
        t.pattern(a+src,b+dst,promote=True)
def credited_titles(prefix,translation):
    # The title and credit are separate fragments. Match the spaced
    # form first so the blank cannot become part of the title.
    for intro in (' , озаглавленный как ', ' под названием '):
        for gap in (' ', ''):
            yield prefix+intro+'{T}'+gap+'за авторством {A}.',translation
def offices(t):
    # Bare keys refer to the OmegaT occupation glossary. The list order also
    # determines which base titles receive productive prefixes below.
    plain="""chancellor|канцлер
chamberlain
master of beasts|повелитель зверей
keeper of the seal|хранитель печати
advisor|советник
counselor|советник
counsellor|советник
advisor to the throne|советник трона
constable|констебль
justiciar
cup-bearer|виночерпий
executioner|палач
butler|дворецкий
chef|повар
housekeeper|эконом
doctor
physician|лекарь
court physician|придворный лекарь
scout
magistrate|магистрат
marshal
field marshal|фельдмаршал
general
war leader|воевода
warlord|военачальник
judge
justice|судья
law-giver|законодатель
commissioner|уполномоченный
caretaker|смотритель
priest
high priest
priestess
royal guard
monarch|монарх
ruler|правитель
monk
philosopher
scribe
king
queen
baron
count|граф
duke
baroness
lord|лорд
lady|леди
poet
bard
ranger
hunter
monster slayer
beast hunter
mercenary
sheriff
messenger
treasurer|казначей
tax collector
mayor
chief medical dwarf
militia commander
militia captain
administrator
steward
broker
craftsdwarf|ремесленник
criminal
thief|вор
bandit|разбойник"""
    items={}
    for line in plain.splitlines():
        key,sep,fallback=line.partition('|')
        items[key]=fallback if sep else OCCUPATIONS[key]
    for k in list(items)[:27]+['treasurer','administrator','steward','scribe','tax collector','ranger','messenger','priest','philosopher','hunter']:
        for en,ru in [('royal','королевский'),('chief','главный'),('head','старший'),('high','верховный'),('grand','великий')]:
            items.setdefault(en+' '+k,ru+' '+items[k])
    items['royal chef']='королевский повар'
    items['mistress']='госпожа'
    items['fire commissioner']='начальник пожарной службы'
    items['master of beasts']='повелитель зверей'
    items['head doctor']='главный врач'
    items['high chamberlain']='обер-камергер'
    items['high advisor']='главный советник'
    items['head advisor']='старший советник'
    items['chief keeper of the seal']='главный хранитель печати'
    for k,v in items.items():
        v=office(t,k,v)
        t.term(k,v,'ui',replace=k in ('chief medical dwarf','steward'))
    # The job list, visitor petitions and the identity menu distinguish
    # MONSTER_SLAYER from BEAST_HUNTER even in the same history entry.
    for label in ('Monster slayer','Monster Slayer'):
        t.term(label,'Истребитель чудовищ','existing')
    for key,answer in (('reject','отклонять'), ('accept','принимать'), ('prompt','спрашивать')):
        t.term('Monster slayer petitions: '+key,'Прошения истребителей чудовищ: '+answer,'existing')
    t.terms_tsv('legend-roles.tsv', layer='both')
    for start in ('the','a','an'):
        event(t,'{A} became '+start+' {R@office} of {B}.','{A} получает должность «{R}» в {B:pre}.')
        event(t,'{A} became '+start+' {R@office} in {B}.','{A} получает должность «{R}» в {B:pre}.')
    for pat,rep in [
        (' as a matter of course','в обычном порядке учреждает должность'),
        (' through force of argument','силой убеждения добивается введения должности'),
        (' with threats of violence','угрозами добивается введения должности'),
        (', pushed by a wave of popular support','при широкой народной поддержке учреждает должность'),
        ('','учреждает должность')]:
        for obj in ('{R@office}','{R}'):
            event(t,'{A} of {B} created the position of '+obj+pat+'.','{A} из {B:gen} '+rep+' «{R}».')
            event(t,'{A} created the position of '+obj+pat+'.','{A} '+rep+' «{R}».')
            event(t,'{A} of {B} compelled the creation of the position of '+obj+pat+'.','{A} из {B:gen} '+(rep if pat else 'добивается учреждения должности')+' «{R}».')
    for suffix,out in [(' in {S}',' в {S:pre}'),('','')]:
        for art in ('a','an','the'):
            for art2 in ('a','an','the'):
                event(t,'{A} gave up being '+art+' {O} to become '+art2+' {N}'+suffix+'.','{A} меняет занятие «{O}» на «{N}»'+out+'.')
            event(t,'{A} stopped being '+art+' {R}'+suffix+'.','{A} оставляет должность «{R}»'+out+'.')
def collections_rules(t):
    ords='Первый Второй Третий Четвёртый Пятый Шестой Седьмой Восьмой Девятый Десятый Одиннадцатый Двенадцатый Тринадцатый Четырнадцатый Пятнадцатый Шестнадцатый Семнадцатый Восемнадцатый Девятнадцатый Двадцатый Тридцатый Сороковой Пятидесятый Шестидесятый Семидесятый Восьмидесятый Девяностый Сотый'.split()
    for i,adj in enumerate(ords):
        fem=adj[:-2]+'ая'
        if adj=='Третий':
            fem='Третья'
        t.domain('ordf',adj,fem)
    for article in ('The ','the ',''):
        for label in ('Кража','Theft'):
            t.domain('coll',article+'{O@ordf} '+label+' at {X}','{O} кража в {X:pre}')
            t.domain('coll',article+label+' at {X}','Кража в {X:pre}')
            t.domain('coll',article+'{O} '+label+' at {X}','Кража в {X:pre} ({O} случай)')
        for label in ('Мародёрство','Pillage','Looting','Sack'):
            t.domain('coll',article+'{O} '+label+' of {X}','{O} разгром {X:gen}')
            t.domain('coll',article+label+' of {X}','Разгром {X:gen}')
        for label in ('Дуэль ','Duel of '):
            t.domain('coll',article+label+'{A} and {B}','Поединок. {A} против {B:gen}')
        t.domain('coll',article+'Rampage of the {X} in {S}','Нападение {X:gen} на {S:acc}')
        t.domain('coll',article+'Rampage of {X} in {S}','Нападение {X:gen} на {S:acc}')
        t.domain('coll',article+'Буйство {X} in {S}','Нападение {X:gen} на {S:acc}')
        t.domain('coll',article+'Battle of {X}','Битва за {X:acc}')
        t.domain('coll',article+'Battle at {X}','Битва в {X:pre}')
        t.domain('coll',article+'Duel between {X} and {B}','Поединок. {X} против {B:gen}')
    for en,ru in [('началась','начинается война'),('закончилась','завершается война'),('произошло','происходит событие'),('began','начинается'),('ended','завершается'),('occurred','происходит событие')]:
        event(t,'{D} '+en+'.',ru+' «{D}».')
    for item in ('a {I}','an {I}','the {I}','{I}'):
        for place,pr in [('{B} in {S}','из {B:gen} в {S:pre}'),('{B}','из {B:gen}')]:
            for end,res in [(' and brought to {E}',' и уносит в {E:acc}'),('','')]:
                for label in ('{D@coll}','{D}'):
                    event(t,item+' was stolen from '+place+' by {C} during '+label+end+'.',
                          '{C} похищает {I:acc} '+pr+' во время события «{D}»'+res+'.')
                event(t,item+' was stolen from '+place+' by {C}'+end+'.','{C} похищает {I:acc} '+pr+res+'.')
def events(t):
    t.terms_tsv('legend-events.tsv', layer='existing')
    for k,v in [
        ('{A} was abducted from {B} by {C}.','{C} похищает {A:acc} из {B:gen}.'),
        ('{A} was abducted by {C} in {B}.','{C} похищает {A:acc} в {B:pre}.'),
        ('{A} was reunited with {B} and {C} in {S}.','{A} вновь встречает {B:acc} и {C:acc} в {S:pre}.'),
        ('{A} was reunited with {B} in {S}.','{A} вновь встречает {B:acc} в {S:pre}.'),
        ('{A} visited {S} to gather information.','{A} посещает {S:acc}, чтобы собрать сведения.'),
        ('{A} started working at {B} in {S}.','{A} начинает работать в месте под названием «{B}» в {S:pre}.'),
        ('{A} was forced to retreat from {B} despite the latter\'s wounds.','{A} отступает, хотя противник, {B}, ранен.'),
        ('the bodies of {A@ent_gen*} were added to a gruesome sculpture by {B} in {S}.','{B} вмуровывает тела {A} в жуткую скульптуру в {S:pre}.'),
        ('the bodies of {A} were added to a gruesome sculpture by {B} in {S}.','{B} возводит жуткую скульптуру в {S:pre}. В неё вмурованы тела погибших ({A}).'),
        ('the body of {A} was added to a gruesome sculpture by {B} in {S}.','{B} вмуровывает тело {A:gen} в жуткую скульптуру в {S:pre}.'),
        ('{A} tamed the {B} of {S}.','{A} приручает местных животных ({B}) в {S:pre}.'),
        ('{A} tamed {B} in {S}.','{A} приручает {B:acc} в {S:pre}.'),
        ('{A} fooled {B} into believing {p} was "{X} the {J} of {H}".','{A} вводит в заблуждение {B:acc}, выдавая себя за другого. Новое имя — {J} из {H:gen}, народ — {X}.'),
        ('{A}, as "{X} the {J} of {H}", formed a false friendship with {B} in order to extract information in {S}.','{A}, выдавая себя за другого ({X}, {J} из {H:gen}), втирается в доверие к {B:dat}, чтобы выведать тайны в {S:pre}.'),
        ('{A}, as "{X}", formed a false friendship with {B} in order to extract information in {S}.','{A} под именем «{X}» заводит мнимую дружбу с {B:ins} ради сведений в {S:pre}.'),
        ('{A} formed a false friendship with {B} in order to extract information in {S}.','{A} заводит мнимую дружбу с {B:ins} ради сведений в {S:pre}.'),
        ('{A} aided {B} in becoming a permanent part of the living world on a whim.','{A} по прихоти помогает {B:dat} навсегда закрепиться в мире живых.'),
        ('{A} aided {B} in becoming a permanent part of the living world that more might die.','{A} помогает {B:dat} навсегда закрепиться в мире живых, чтобы умножить число жертв.'),
    ]:
        event(t,k,v)
    for k,v in [
        ('The ritual took place in {S} using {X}.','Обряд проходит в {S:pre}. Для него используют {X:acc}.'),
        ('{A} was шпиль преисподней in {S}.','{A} — шпиль преисподней в {S:pre}.'),
        ('The {E} was a time when the {A} and the {B} были единственными великими силами во всём мире.','{E} — время, когда в мире оставались лишь две великие силы — {A} и {B}.'),
        ('The {E} was a time when the {A} были единственной великой силой в мире.','{E} — время, когда в мире оставалась лишь одна великая сила — {A}.'),
        ('The {E} was a time when the {A} was the only great power in the world.','{E} — время, когда в мире оставалась лишь одна великая сила — {A}.'),
        ('I am {X}, из самых глубин Преисподней.','Я — {X} из глубин преисподней.'),
        ('By {X}, Я связываю себя с этим местом.','Именем {X:gen} я связываю себя с этим местом.'),
        ('{A} the {R}, ум. {Y}','{A}, {R}, ум. {Y}'),
        ('{A} the {R}, one kill','{A}, {R}. Убийств — 1'),
        ('{A} the {R}, {N} kills','{A}, {R}. Убийств — {N}'),
        ('{A} the {R}, d. {Y}','{A}, {R}, ум. {Y}'),
    ]:
        t.pattern(k,v)
def apply(t):
    offices(t)
    collections_rules(t)
    events(t)


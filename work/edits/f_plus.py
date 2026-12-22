from common import *
from edits.f_legends import event
def officials(t):
    objects={
        'building':'строительства','road':'дорог','fire':'пожарной службы','harvest':'сбора урожая','grain':'зерновых запасов',
        'water':'водоснабжения','food':'снабжения','farm':'земледелия','mining':'горного дела',
        'river':'речного судоходства','trade':'торговли','forest':'лесов','market':'рынка',
        'tax':'налоговой службы','field':'полей','toll':'пошлин','bridge':'мостов',
        'construction':'строительства','justice':'правосудия','treasury':'казны','public works':'общественных работ',
        'royal household':'двора','wall':'укреплений','military':'военного ведомства',
        'granary':'амбаров','defense':'обороны','sanitation':'благоустройства','court':'двора',
        'law':'законности','art':'искусств','household':'хозяйства',
    }
    titles={
        'commissioner':'уполномоченный по делам','administrator':'распорядитель',
        'official':'чиновник по делам','caretaker':'смотритель','master':'мастер',
        'supervisor':'надзиратель','overseer':'смотритель','inspector':'инспектор',
        'manager':'распорядитель','steward':'управляющий по делам','keeper':'хранитель',
    }
    unique={
        'building master':'зодчий','building administrator':'распорядитель строительства',
        'road commissioner':'начальник дорожной службы','fire commissioner':'начальник пожарной службы',
        'fire official':'чиновник пожарной службы','harvest caretaker':'смотритель урожая',
        'building commissioner':'глава строительной службы','road master':'дорожный мастер',
        'harvest master':'распорядитель жатвы','tax master':'главный сборщик налогов',
        'treasury master':'казначей','fire master':'пожарный распорядитель',
        'building inspector':'строительный инспектор',
    }
    known={r[2] for r in t.dprep if r[1]=='office'}
    for k,obj in objects.items():
        for role,title in titles.items():
            name=k+' '+role
            if name in known:continue
            val=unique.get(name,title+' '+obj)
            t.domain('office',name,val)
            t.term(name,val,'ui',replace=False)
def histories(t):
    for k,v in [
        ('{A} ambushed {B} in {S}.','{A} нападает из засады на {B:acc} в {S:pre}.'),
        ('{A} ambushed {B}.','{A} нападает из засады на {B:acc}.'),
        ('{A} happened upon {B} in {S}.','{A} случайно встречает {B:acc} в {S:pre}.'),
        ('{A} happened upon {B}.','{A} случайно встречает {B:acc}.'),
        ('{A} stopped working at {R} in {S}.','{A} оставляет работу в заведении «{R}» в {S:pre}.'),
        ('{A} stopped working at {R}.','{A} оставляет работу в заведении «{R}».'),
        ('{A} was struck down by {B} with {I} in {C}.','{B} сражает {A:acc} в {C:pre}. Орудие убийства — {I}.'),
        ('{A} was struck down by {B} with {I}.','{B} сражает {A:acc}. Орудие убийства — {I}.'),
        ('{A} was brought back from the dead by {B} as a {R} in {S}.','{B} возвращает {A:acc} из мира мёртвых в {S:pre}. Новый облик — {R}.'),
        ('{A} was brought back from the dead by {B} as an {R} in {S}.','{B} возвращает {A:acc} из мира мёртвых в {S:pre}. Новый облик — {R}.'),
        ('{A} was brought back from the dead by {B} in {S}.','{B} возвращает {A:acc} из мира мёртвых в {S:pre}.'),
        ('{A} constructed {S} for {B}.','{A} возводит {S:acc} для {B:gen}.'),
        ('{A} was stored in {B} in {C} by {D}.','{D} передаёт {A:acc} на хранение в здание «{B}» в {C:pre}.'),
        ('{A} was stored in {B} by {D}.','{D} оставляет {A:acc} на хранение в {B:pre}.'),
        ('{A} was stored in {B} in {S}.','{A} хранится в здании «{B}» в {S:pre}.'),
        ('{A} was stored in {S}.','{A} хранится в {S:pre}.'),
        ('several groups, including {A@ent_nom*}, swore to support {B} in war if the latter did likewise.','несколько объединений, в том числе {A}, клянутся поддержать {B:acc} в войне на условиях взаимности.'),
        ('several groups swore to support {B} in war if the latter did likewise.','несколько объединений клянутся поддержать {B:acc} в войне на условиях взаимности.'),
        ('{A} of {B} replaced {X} in {S} with {C}.','{A} из {B:gen} заменяет в {S:pre} сооружение «{X}». На его месте теперь «{C}».'),
        ('{A} plotted to infiltrate {B} in order to prepare a coup under the influence of {C}.','под влиянием {C:gen} {A} замышляет проникнуть в ряды {B:gen}, чтобы подготовить переворот.'),
        ('{A} plotted to infiltrate {B} in order to prepare a coup.','{A} замышляет проникнуть в ряды {B:gen}, чтобы подготовить переворот.'),
        ('{A} aided {B} in becoming a permanent part of the living world to sow the seeds of chaos therein.','{A} помогает {B:dat} навсегда закрепиться в мире живых, чтобы посеять в нём хаос.'),
        ('{A} did well gambling in {S} at {B}.','{A} крупно выигрывает в заведении «{B}» в {S:pre}.'),
        ('{A} of {B} persecuted {C} in {S}.','{A} из {B:gen} устраивает гонения на {C:acc} в {S:pre}.'),
        ('{A} assumed the identity "{X}".','{A} принимает чужое имя «{X}».'),
        ('{A} held a ceremony in {B} as part of {C}.','в {B:pre} на празднике «{C}» проходит обряд. Его устраивает сообщество «{A}».'),
    ]:event(t,k,v)
    for k,v in [('dozens of','десятки'),('hundreds of','сотни'),('thousands of','тысячи'),('several','несколько')]:
        event(t,k+' {R} from {S} joined with {B} at {D}.',v+' представителей народа «{R}» из {S:gen} присоединяются к {B:dat} в {D:pre}.')
    for k,v in [
        (' after {C} fooled {D} with fabricated evidence at the behest of {E}',' По приказу {E:gen} {C} вводит в заблуждение {D:acc} подложными уликами.'),
        (' after {C} fooled {D} with fabricated evidence',' Виной тому подложные улики, которыми {C} вводит в заблуждение {D:acc}.'),
        (' and the corrupt {C}',' Суду пособничает {C}.'),
        ('','')]:
        for end,res in [
            (' and sentenced to death',' и приговаривает к смерти'),
            (' and exiled',' и отправляет в изгнание'),
            (' and imprisoned for a term of {N@num} years',' и назначает тюремный срок в {N} лет'),
            ('','')]:
            event(t,'{A} was wrongfully convicted of {R@offense} by {B}'+k+end+'.',
                'суд в {B:pre} несправедливо осуждает {A:acc} за {R}'+res+'.'+v)
    for k,v in [
        ('Several people were expelled and some sacred sites were desecrated.','Нескольких жителей изгнали, а часть святынь осквернили.'),
        ('Several people were expelled.','Нескольких жителей изгнали.'),
        ('Some sacred sites were desecrated.','Часть святынь осквернили.'),
        ('{A} is окружены the {B}.','{A:acc} окружают {B}.'),
        ('Работа относится к the appointment of {A} to the position of {R} of {B} in {Y}.','Работа посвящена тому, как в {Y} году {A} получает должность «{R}» в {B:pre}.'),
        ('Произведение связано с the acceptance of {A} as a member of {B} in {Y}.','В произведении рассказано, как в {Y} году {A} вступает в ряды {B:gen}.'),
        ('На предмете написано a {X} , озаглавленный как {T}за авторством {A}.','На предмете записан текст «{T}». Жанр — {X}. Автор — {A}.'),
        ('It is обвит полосами {M} рог.','Предмет обвит полосками из рога {M:gen}.'),
        ('It is обвит полосами {M}.','Предмет обвит полосками из {M:gen}.'),
        ('Все ремесленникство высшего качества.','Все детали выполнены с непревзойдённым мастерством.'),
        ('В целом, данное произведение можно в лучшем случае назвать любительским.','В целом работа едва дотягивает до любительского уровня.'),
        ('Произведение не имеет конкретной темы.','У произведения нет определённой темы.'),
    ]:t.pattern(k,v,promote=True)
    for kind in ['ямы','крепость','лесное убежище','стоянка','село','город','лагерь','башня','поселение','замок','храм','логово','деревня','монастырь','столица','тёмная крепость','курган']:
        t.pattern('Произведение связано с the '+kind+' {A}.','Тема произведения — '+kind+' «{A}».')
    for noun in ('предметs','предметы','items','objects'):
        t.domain('feat','the sacrifice of '+noun,'жертвоприношение вещей')
        t.domain('feat','the giving of '+noun,'обмен дарами')
    for verb,r in [
        ('Завоевание','Завоевание'),('Conquest','Завоевание'),('Siege','Осада'),('Raid','Набег'),
        ('Invasion','Вторжение'),('Capture','Взятие'),('Attack','Атака'),('Surrender','Капитуляция')]:
        for prefix in ('The ','the ',''):
            t.domain('coll',prefix+verb+' of {X}',r+' '+('{X:gen}' if verb not in ('Invasion','Raid') else 'на {X:acc}'))
def apply(t):
    officials(t)
    histories(t)


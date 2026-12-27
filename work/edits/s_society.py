from common import *
from edits.f_legends import event

def apply(t):
    first=len(t.tprep)
    for k,out in [('возвышенный camp','возвышенный лагерь'),('exalted camp','возвышенный лагерь'),
                  ('Солдат','солдат'),('Молоток Искусный','мастер боевого молота')]:
        t.domain('office',k,out)
    for orientation,purpose in [
        ('посвященный поклонению {D}','Члены ордена поклоняются божеству по имени {D}'),
        ('связано с {D}','Орден связан с общиной «{D}»')]:
        for weapons,names in [
            ('the {X} and the {R}','«{X}» и «{R}»'),('the {X}','«{X}»')]:
            for tense in ('is','was'):
                t.pattern('{A} '+tense+' a {K@peoples} наёмник порядок from {W} '+orientation+' and посвященный мастерству '+weapons+'.',
                          '{A} — орден наёмников из числа {K} в мире «{W}». '+purpose+'. В ордене совершенствуют владение оружием. Специализация — '+names+'.')
    for source,target in [
        ('{A} was possessed in {S}.','в {S:pre} в {A:acc} вселяется неведомая сила.'),
        ('{A} was taken by a fell mood in {S}.','в {S:pre} {A:acc} охватывает зловещее вдохновение.'),
        ('{A} began to skulk and brood in {S}.','в {S:pre} {A} начинает прятаться от окружающих и предаётся мрачным мыслям.'),
        ('{A} became crazed in {S} after failing to create an artifact.',
         'после неудачной попытки создать артефакт {A} теряет рассудок в {S:pre}.'),
        ('{A} was striken by melancholy in {S} after failing to create an artifact.',
         'после неудачной попытки создать артефакт {A} впадает в уныние в {S:pre}.'),
        ('{A} and {B} developed a business rivalry.','{A} и {B} становятся соперниками в делах.'),
        ('{A} formed a grudge against {B} over the latter\'s romantic relationship.',
         '{A} таит обиду на {B:acc} из-за любовной связи.'),
        ('{A} был нанят как часть {C} бороться в {D} in {S}.',
         '{A} по найму участвует в сражении «{D}» в {S:pre} в составе отряда «{C}».'),
        ('{A} dissolved after taking heavy losses in battle.',
         'отряд «{A}» распадается после тяжёлых потерь в бою.'),
        ('{A} received the title of {R} in {C} after attaining sufficient skill with a weapon or technique and serving in combat.',
         'за боевой опыт и ратное мастерство {A} получает звание «{R}» в сообществе «{C}».'),
        ('{A} received the title of {R} in {C} after attaining sufficient skill with the hammer.',
         'за умение владеть боевым молотом {A} получает звание «{R}» в сообществе «{C}».'),
        ('{C} purchased well-crafted equipment, which {A} received.',
         'сообщество «{C}» покупает добротное снаряжение. Его получает {A}.'),
        ('{A} recognized {B} as a capable and connected lieutenant with more autonomy to act on plots in the web of intrigue.',
         '{A} признаёт способности и обширные связи {B:gen}. Теперь у помощника больше свободы в ведении интриг.'),
        ('{A} lost a fortune gambling in {S} at {B} and went into debt.',
         '{A} проигрывает целое состояние в заведении «{B}» в {S:pre} и влезает в долги.'),
        ('{A} made a fortune gambling in {S} at {B}.',
         '{A} выигрывает целое состояние в заведении «{B}» в {S:pre}.'),
    ]:event(t,source,target)
    for topic,word,where in [('poetry','поэзией','a performance'),('natural history','естествознанием','a scholarly lecture'),
                             ('philosophy','философией','a scholarly lecture'),
                             ('geography','географией','a scholarly lecture'),
                             ('mathematics','математикой','a scholarly lecture'),
                             ('medicine','медициной','a scholarly lecture'),
                             ('astronomy','астрономией','a scholarly lecture'),
                             ('history','историей','a scholarly lecture')]:
        event(t,'{A} and {B} became friends due to a shared interest in '+topic+' after '+where+' in {S}.',
             'после '+('выступления' if where=='a performance' else 'научной лекции')+' в {S:pre} {A} и {B} становятся друзьями благодаря общему увлечению '+word+'.')
    for tense in ('is','was'):
        t.pattern('{A} '+tense+' a {K@peoples} наёмник компания from {W} связано с {C}.',
                  '{A} — отряд наёмников из числа {K} в мире «{W}». Отряд связан с общиной «{C}».')
        t.pattern('{A} '+tense+' a {K@peoples} религия {W} сплочены поклонением {G}, a стрекозка бог of {B@sph*}.',
                  '{A} — религиозная община {K} в мире «{W}». Здесь почитают бога по имени {G} в облике стрекозки. Сферы его влияния — {B}.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]
    # The words "in order to" also occur in reports of false friendships.
    # Let the more specific reports (and the debt variant) match first.
    event(t,'{A} formed {B} in {H} in {S}.','{A} основывает сообщество «{B}». Место основания — «{H}» в {S:pre}.')
    event(t,'{A} did poorly gambling in {S} at {B}.','{A} проигрывается в заведении «{B}» в {S:pre}.')

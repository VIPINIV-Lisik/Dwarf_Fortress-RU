from edits.f_legends import event
from edits.x_justice import MEETING, OFFICE_PRESSURE, RECRUITMENT


def apply(t):
    first=len(t.tprep)
    event(t,'{A} plotted to frame {B} for treason by fooling {C} under the influence of {D}.',
          'под влиянием {D:gen} {A} замышляет обмануть {C:acc} и ложно обвинить {B:acc} в измене.')
    event(t,'{A} plotted to frame {B} for treason by fooling {C}.',
          '{A} замышляет обмануть {C:acc} и ложно обвинить {B:acc} в измене.')
    event(t,'{A} attempted to frame {B} for treason by fooling {C} and {D} сфабрикованными доказательствами, но из этого ничего не вышло.',
          '{A} пытается ложно обвинить {B:acc} в измене. Поддельные улики не убеждают ни {C:acc}, ни {D:acc}.')
    for ending,detail in [(' at the behest of {Z}','по указанию {Z:gen} '),('','')]:
        event(t,'{A} was wrongfully convicted of treason by {B} after {C} fooled {D} with fabricated evidence'+ending+' and sentenced to death.',
              '{C} '+detail+'вводит {D:acc} в заблуждение с помощью поддельных улик. В результате в сообществе «{B}» {A:acc} приговаривают к смерти по ложному обвинению в измене.')
    event(t,'{A} was wrongfully convicted of treason by {B} and the corrupt {C} and sentenced to death.',
          'из-за продажности {C:gen} в сообществе «{B}» {A:acc} приговаривают к смерти по ложному обвинению в измене.')
    for route,reply in [(' via {E}',' при посредничестве {E:gen}'),('','')]:
        for office in ('{R@office}','{R}'):
            event(t,'{A} began accepting bribes in exchange for leniency as the '+office+' of {B} under the influence of {D}'+route+'.',
                  'под влиянием {D:gen}'+reply+' {A} начинает за взятки смягчать наказания, занимая должность «{R}» в сообществе «{B}».')
    event(t,'{A} began passing a portion of corruptly-obtained funds to {B}.',
          '{A} начинает передавать {B:dat} часть незаконно полученных денег.')
    for k,target in [
        ('бывший супруг','своего бывшего супруга'),('бывшая супруга','свою бывшую супругу'),
        ('супруг','своего супруга'),('супруга','свою супругу'),
        ('любовник','своего возлюбленного'),('любовница','свою возлюбленную'),
        ('наставник','своего наставника'),('ученик','своего ученика'),
        ('друг детства','своего друга детства'),('дружественный верующий','своего единоверца'),
        ('согильдиец','члена своей гильдии'),('дружественный спортсмен','товарища по спорту'),
        ('товарищ по оружию','своего товарища по оружию'),('мать','свою мать'),('отец','своего отца'),
        ('брат','своего брата'),('сестра','свою сестру'),('сын','своего сына'),('дочь','свою дочь'),
    ]:
        t.domain('conspirator',k,target)
    # Saved lines carry the previous exe_dict fragments. In a live game the
    # action and the purpose both come from the revised justice dictionary.
    previous = {key: t.value(key, 'exe_dict').strip() for key in RECRUITMENT}
    for words in (previous, RECRUITMENT):
        for action, verb in [(' corrupted ', 'вовлекает в заговор'),
                             (' attempted to corrupt ', 'пытается вовлечь в заговор')]:
            for role, ru in [('{K@conspirator} ', '{K} '), ('', '')]:
                for why, result in [
                    (' in order to have someone to act on plots and schemes in ', 'чтобы найти в {S:pre} исполнителей своих замыслов'),
                    (' in order to have an agent in ', 'чтобы обзавестись агентом в {S:pre}'),
                    (' in order to have law enforcement look the other way in ', 'чтобы стража в {S:pre} закрыла глаза на происходящее'),
                    (' in order to secure embezzled funds in ', 'чтобы спрятать в {S:pre} присвоенные деньги')]:
                    event(t, '{A} '+words[action]+' '+role+'{B} '+words[why]+' {S}.',
                          '{A} '+verb+' '+ru+'{B:acc}, '+result+'.')
    # "Pulled rank" invokes a position already held. The old fragment
    # "получил звание" only has this meaning in the meeting construction.
    old_meeting = {key: t.value(key, 'exe_dict') for key in MEETING}
    rank = (old_meeting['pulled rank'], MEETING['pulled rank'])
    for prefix in ['The ','']:
        for second in ['the ','']:
            who=prefix+'{A} встретился '+second+'{B}'
            for ending,out in [
                ('угрожал','прибегает к угрозам'),('предложил взятку','предлагает взятку'),
                ('предложил бессмертие','предлагает бессмертие'),('сделал лестные замечания','пускает в ход лесть')]:
                for a,b in [('and, неправильно оценив ситуацию, ','неверно оценивает обстановку и '),('and ','')]:
                    t.pattern(who+' '+a+ending+'.','При встрече с {B:ins} {A} '+b+out+'.')
            t.pattern(who+' and сыграв на симпатии апеллируя к общим верованиям {C}.',
                      'При встрече с {B:ins} {A} взывает к сочувствию, напоминая об общей вере в {C:acc}.')
            for lead in (who+' and '+rank[0], who+' and '+rank[1],
                         prefix+'{A} met with '+second+'{B} and pulled rank'):
                for office in ('{R@office}','{R}'):
                    t.pattern(lead+' as '+office+' of {C}.',
                              '{A} встречается с {B:ins} и '+OFFICE_PRESSURE+' «{C}».',promote=True)
        for word in ('привлек','привлёк'):
            subject=prefix+'{A} '+word+' {B} на встречу с {C}, где последний '
            for ending,out in [
                ('угрожал','прибегает к угрозам'),
                (', неправильно оценив ситуацию, угрожал','неверно оценивает обстановку и прибегает к угрозам'),
                *((action+' as {R@office} of {D}', OFFICE_PRESSURE+' «{D}»') for action in rank)]:
                t.pattern(subject.rstrip()+('' if ending.startswith(',') else ' ')+ending+'.',
                          '{A} приводит {B:acc} на встречу, где {C} '+out+'.')
    for why,result in [
        ('уважал закон и отказался','из уважения к закону отвечает отказом'),
        ('отверг закон и охотно согласился','пренебрегает законом и охотно соглашается'),
        ('слишком боялся, чтобы не подчиниться','из страха подчиняется'),
        ('не боялся и отказался','не поддаётся страху и отвечает отказом'),
        ('был охвачен жадностью','поддаётся жадности'),
        ('поддался тщеславию','поддаётся тщеславию'),
        ('принято в восхищении властью','под впечатлением от чужого могущества даёт согласие'),
        ('не был затронут комментариями и отказался','не поддаётся лести и отвечает отказом'),
        ('смирился с возможной смертью и отказался','смиряется с мыслью о смерти и отвечает отказом'),
        ('был слишком горд, чтобы принять смерть и согласился',
         'из гордости не желает мириться со смертью и соглашается'),
        ('был слишком амбициозен, чтобы принять смерть и согласился',
         'из-за непомерного честолюбия не желает мириться со смертью и соглашается')]:
        t.domain('response',why,result)
    # The objections after "despite" can arrive before or after exe_dict.
    for reason,out in [
        ('valuing the law','уважение к закону'),('disdaining the law','презрение к закону'),
        ('loathing the powerful','ненависть к тем, кто у власти'),
        ('being unafraid in the moment','отсутствие страха в тот момент'),('being unafraid','отсутствие страха'),
        ('being afraid','страх'),('feeling no avarice','отсутствие корысти'),
        ('being swayed by the emotional appeal','душевное волнение'),
        ('being unaffected by the comments','равнодушие к лести'),
        ('the efforts of surrounding allies to stop the plot','попытки союзников помешать заговору')]:
        t.domain('resistance',t.value(reason,'exe_dict'),out)
        t.domain('resistance',reason,out)
    # Keep both linked people in place. The person refusing is the subject,
    # and the case of the other participant depends on the verb.
    responses = [
        ('{A} доверился {B} и согласился','{A} доверяет {B:dat} и соглашается'),
        ('{A} согласился из любви к {B}','{A} соглашается из любви к {B:dat}'),
    ]
    original = [('{A} trusted {B} and agreed', '{A} доверяет {B:dat} и соглашается')]
    for action, case in [('distrusted','dat'), ('was unafraid of','gen'), ('had no respect for','acc'),
                         ('felt no loyalty to','dat'), ('hated','acc')]:
        result = '{A} '+MEETING[action]+' {B:'+case+'} '+MEETING['and refused']
        original.append(('{A} '+action+' {B} and refused', result))
        for words in (old_meeting, MEETING):
            source = '{A} '+words[action]+' {B} '+words['and refused']
            responses.append((source, result))
    for source,result in original:
        t.pattern(source+', despite {X@resistance}.', result+', несмотря на {X}.')
        t.pattern(source+'.', result+'.')
    responses.append(('{A} {K@response}','{A} {K}'))
    for source,result in responses:
        for tail,meaning in [
          (', несмотря на {X@resistance} and {Y@resistance}',', несмотря на {X} и {Y}'),
          (', несмотря на {X@resistance}',', несмотря на {X}'),('','')]:
            t.pattern(source+tail+'.',result+meaning+'.')
    t.pattern('Эффективное давление для соблюдения со стороны соучастников, окружающих {A}.',
              'Сообщники из окружения {A:gen} оказывают давление и добиваются своего.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]

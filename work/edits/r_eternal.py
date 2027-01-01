from edits.f_legends import event


def apply(t):
    first=len(t.tprep)
    for pron in ('his','her','its'):
        head='{A} became obsessed with '+pron+' own mortality and sought to extend '+pron+' life by any means '
        for reason,target in [
          ('being too proud to give in to death','из гордости не желает мириться со смертью'),
          ('being too vain to give in to death','из тщеславия не желает мириться со смертью'),
          ('due to fear of death','боится умереть'),
          ('unable to face any possible judgment and the afterlife','не в силах принять мысль о загробной жизни и возможном суде'),
          ('due to panic about what happens after death','испытывает ужас при мысли о том, что ждёт после смерти'),
          ('having ambitions for which death was only a small obstacle','считает смерть лишь мелкой помехой своим честолюбивым планам'),
          ('due to envy of those that live on','завидует тем, кто продолжает жить')]:
            event(t,head+reason+'.','{A} '+target+'. Мысль о том, как любой ценой продлить жизнь, становится навязчивой.')
    for tense in ('is','was'):
        for art in ('a','an'):
            t.pattern('{A} '+tense+' '+art+' зомби {X}, animated by unknown forces.',
                      '{A} — зомби. Неизвестные силы оживили тело {X:gen}.',promote=True)
        for sex,form in [('male ',' мужского пола'),('female ',' женского пола'),('','')]:
            t.pattern('{A} was most often depicted as a skeletal '+sex+'{X} and '+tense+' associated with {B@sph*}.',
                      '{A} обычно предстаёт на изображениях в виде скелета {X:gen}'+form+'. Этот образ '+('связывают' if tense=='is' else 'связывали')+' с {B}.',promote=True)
            t.pattern('{A} was most often depicted as a rotting '+sex+'{X} and '+tense+' associated with {B@sph*}.',
                      '{A} обычно предстаёт на изображениях в виде разлагающегося тела {X:gen}'+form+'. Этот образ '+('связывают' if tense=='is' else 'связывали')+' с {B}.',promote=True)
    for k,v in [
        ('horribly mutilated','зверски уродует тела {L}'),
        ('impaled on {R}','насаживает тела {L} на {R:acc}'),
    ]:
        event(t,'the bodies of {L@ent_gen*} were '+k+' by {A} in {B}.','{A} '+v+' в {B:pre}.')
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]

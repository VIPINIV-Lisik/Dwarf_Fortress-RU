from common import *
def apply(t):
    opts={}
    def add(key,v):
        assert key not in opts and key in t.data['dictionary'],key
        opts[key]=v
    def absence(en,gen):
        natural={
            'acceptance':'не можете с этим смириться',
            'affection':'не чувствуете привязанности',
            'aggravation':'вас это не задевает',
            'agitation':'не волнуетесь',
            'alienation':'не чувствуете отчуждения',
            'ambivalence':'у вас нет противоречивых чувств',
            'amusement':'вам не смешно',
            'apathy':'вам это небезразлично',
            'aversion':'вас это не отталкивает',
            'boredom':'вам не скучно',
            'caring':'вам это безразлично',
            'contentment':'вас это не устраивает',
            'dejection':'не падаете духом',
            'disillusionment':'по-прежнему верите в это',
            'doubt':'не сомневаетесь',
            'eagerness':'не горите желанием',
            'empathy':'не разделяете чужих чувств',
            'existential crisis':'не сомневаетесь в смысле жизни',
            'fondness':'не питаете симпатии',
            'freedom':'не чувствуете себя свободно',
            'gaiety':'вам не весело',
            'glumness':'вы не в унынии',
            'grouchiness':'вы не раздражены',
            'grumpiness':'вам не хочется ворчать',
            'happiness':'не ощущаете счастья',
            'hope':'ни на что не надеетесь',
            'hopelessness':'не теряете надежды',
            'insult':'вас это не оскорбило',
            'isolation':'не чувствуете себя в изоляции',
            'jolliness':'настроение у вас невесёлое',
            'joviality':'весёлого настроения нет',
            'nervousness':'не нервничаете',
            'nostalgia':'не скучаете по прошлому',
            'optimism':'не рассчитываете на лучшее',
            'panic':'не паникуете',
            'patience':'терпения у вас нет',
            'pessimism':'не ждёте худшего',
            'rage':'вы не в ярости',
            'rejection':'не считаете, что вас отвергли',
            'servility':'не склонны к покорности',
            'unhappiness':'вам не грустно',
            'worry':'не беспокоитесь',
            'zeal':'особого рвения у вас нет',
        }
        add('Acknowledge lack of '+en,'Признать, что '+natural.get(en,'не испытываете '+gen))
    for r in (W/'edits/dialogue_emotions.tsv').read_text('utf8').splitlines():
        if not r:continue
        en,regular,large,gen,small=r.split('\t')
        # The installed English menu contains two typos. Preserve the actual keys.
        add('State feelings of '+('embarassment' if en=='embarrassment' else en),regular)
        add('State feelings of great '+('flee' if en=='glee' else en),large)
        add('State minor feeling of '+en,small)
        absence(en,gen)
    for r in """sadness|печали|печаль|глубокую печаль|с глубокой печалью
fear|страха|страх|сильный страх|с сильным страхом
rage|ярости|ярость|неистовую ярость|с приступом ярости
grief|горя|горе|тяжёлое горе|с тяжёлым горем
horror|ужаса|ужас|леденящий ужас|с леденящим ужасом
shock|потрясения|потрясение|сильное потрясение|с сильным потрясением
alarm|тревоги|тревогу|сильную тревогу|с сильной тревогой
mortification|жгучего стыда|стыд|жгучий стыд|со жгучим стыдом
misery|страданий|страдания|глубокие страдания|со страданиями
fright|испуга|испуг|сильный испуг|с сильным испугом
distress|душевной боли|душевную боль|мучительную душевную боль|с душевной болью
dismay|смятения|смятение|глубокое смятение|со смятением
despair|отчаяния|отчаяние|полное отчаяние|с отчаянием
anguish|душевных мук|душевные муки|невыносимые душевные муки|с душевными муками
agony|мучений|боль|мучительную боль|с мучительной болью
pessimism|пессимизма|пессимизм|глубокий пессимизм|с пессимизмом
doubt|сомнений|сомнения|сильные сомнения|с сомнениями""".splitlines():
        en,g,small,large,ins=r.split('|')
        absence(en,g)
        add('Verbally struggle against '+en,'Попытаться выразить словами '+small)
        if en!='rage':add('Verbally struggle against great '+en,'Попытаться выразить словами '+large)
        if en not in ('pessimism','doubt'):add('Fail the struggle against great '+en,'Не справиться '+ins)
        if en!='doubt':add('Dismiss minor feeling of '+en,'Отогнать '+small)
    for en,ru in [('a thrill','трепета'),('being shaken','душевного потрясения'),('defeat','чувства поражения'),('existential crisis','экзистенциального кризиса'),('expectancy','предвкушения'),('rapture','восторга')]:
        absence(en,ru)
    for pair in """Dismiss minor doubts|Отбросить сомнения
Dismiss minor existential crisis|Отогнать мысли о бессмысленности бытия
Dismiss minor feeling of being shaken|Взять себя в руки
Dismiss minor feeling of defeat|Отогнать мысли о поражении
Verbally struggle, greatly shaken|Попытаться заговорить после сильного потрясения
Verbally struggle, greatly defeated|Попытаться заговорить после сокрушительного поражения
Verbally struggle, shaken|Попытаться заговорить после потрясения
Verbally struggle, defeated|Попытаться заговорить после поражения
Verbally struggle against looming existential crisis|Заговорить о надвигающемся кризисе смысла жизни
Verbally struggle against existential crisis|Заговорить о том, что жизнь теряет смысл
Fail the struggle against existential crisis|Не справиться с утратой смысла жизни
Fail the internal struggle, completely shaken|Не суметь оправиться от потрясения
State feelings, greatly expectant|Сказать, что сгораете от нетерпения
State feelings, greatly thrilled|Сказать, что от волнения захватывает дух
State feelings, greatly enraptured|Сказать, что вы в неописуемом восторге
State feelings, expectant|Сказать, что ждёте с нетерпением
State feelings, thrilled|Сказать, что вы в восторге
State feelings, enraptured|Выразить восхищение
State feelings, somewhat expectant|Сказать, что вам любопытно, что будет дальше
State feelings, somewhat thrilled|Сказать, что вы слегка взволнованы
State feelings, somewhat enraptured|Выразить сдержанное восхищение
State your incredulity|Сказать, что в это трудно поверить
Announce your night creature status|Признаться, что вы ночное создание
Say something about your profession|Рассказать о своём ремесле
Press the argument|Продолжить настаивать на своём
Express outrage over dismissal|Возмутиться пренебрежительным отношением
Reject the joke|Сказать, что шутка неудачная
Approve of the joke|Похвалить шутку
State that calming was unneeded|Сказать, что вас не нужно было успокаивать
Accept calming|Позволить себя успокоить
Reject the attempt to calm|Отвергнуть попытку вас успокоить
State your age emphatically|Подчеркнуть свой возраст
Mock the repeated failure of the interrogator|Высмеять неудачные попытки вас допросить
Refuse the interrogation|Отказаться отвечать на вопросы
Say something about your schemes|Рассказать о своих замыслах
Say something about your master(s)|Рассказать о своих хозяевах
State intention to flee conflict|Сказать, что хотите спастись бегством
Make terrified outburst regarding fleeing conflict|В ужасе закричать, что надо бежать
Respond passively|Ответить без особого интереса
Dismiss the listener's argument|Отвергнуть доводы собеседника
Agree to drop the argument|Согласиться прекратить спор
Ask about the structure you are in|Расспросить об этом здании
State that you are conflicted|Признаться, что вас терзают сомнения
State your general fear|Рассказать о своих страхах
State your general hatred|Рассказать о своей ненависти
State that you don't care|Сказать, что вам всё равно
State that you are right in all matters|Заявить, что вы всегда правы
State that preaching is your calling|Сказать, что проповедь — ваше призвание
Ask listener to join you in a rescue|Попросить помочь со спасением""".splitlines():
        add(*pair.split('|'))
    for key,v in opts.items():
        t.term(key,v,'existing')
    t.meta['emotion_options']=len(opts)


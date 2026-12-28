"""Adventure Mode. Use complete utterances in both live and recorded dialogue."""
import re
from common import to_tsv


# The IDs are from the pinned 53.18 dictionary. In particular "underground"
# and "the Underworld" refer to different places in these quest introductions.
QUESTS = {
    88: 'Здесь нельзя выступать.',
    89: 'Вам не удалось найти партнёра.',
    578: 'Вам поручено убить это существо.',
    579: 'Вам поручено изгнать эти войска.',
    704: 'Мы уже должны были добраться до места.',
    705: 'Вот мы и на месте.',
    706: 'Давненько мы не выступали.',
    707: 'Мы идём не туда.',
    708: 'Надо прибавить шагу.',
    709: 'Нам пора возвращаться.',
    3098: 'Если уйдёте, действие прервётся.',
    6981: 'Мне нечего вам сказать.',
    7930: 'До меня дошли слухи о каком-то происшествии.',
    7951: 'Бывает, что звери отбиваются от рук.',
    7952: 'Хотите прославиться? Сразите дикого зверя, о котором все говорят.',
    7953: 'В самой глуши звери набирают необычайную силу.',
    7954: 'На краю света обитают самые свирепые звери из легенд.',
    7955: 'Из-под земли выбралась тварь. Теперь она где-то затаилась.',
    7956: 'По нашим землям теперь бродит мерзкая тварь из пещер.',
    7957: 'Говорят, из подземной тьмы выбралось огромное чудовище.',
    7958: 'Из недр мира исторглось нечто поистине ужасное.',
    7959: 'В мире пробудилась злая сила.',
    7960: 'Путникам будет спокойнее, когда ночные твари перестанут рыскать во тьме.',
    7965: 'Шайка изгоев натворила в нашей общине столько бед, что на неё наконец обратили внимание.',
    7966: 'Хитрая шайка преступников уже слишком долго ускользает от погони.',
    7967: 'Разветвлённая преступная сеть держит наших людей в страхе.',
    7968: 'Несколько разбойников доставляют нам немало бед.',
    7969: 'Нам угрожает отряд мародёров.',
    7970: 'Нам немало досаждает небольшой, но сплочённый воинский орден.',
    7971: 'Нам угрожает воинский орден со строгой дисциплиной.',
    7972: 'Нам нет покоя от злодеев, что таятся в тени.',
    7973: 'Нам угрожает тварь страшнее всего, что можно вообразить.',
    7975: 'Пора отправить нашего проклятого врага обратно в Преисподнюю.',
    7976: 'Нас держит в осаде древняя сила природы.',
    7977: 'Огромный зверь грозит погубить наш народ.',
    7978: 'Как вы знаете, у нас война. Может, вам удастся ударить по врагу там, куда не дойдут наши войска.',
    7979: 'Зло затаилось среди нас.',
    7980: 'Ночная тварь проникла в наши поселения и теперь охотится на нас.',
    7981: 'Глубоко под землёй обитают жуткие чудовища.',
    7982: 'Неподалёку отсюда поселилась страшная тварь.',
    7983: 'Нельзя позволить демонам из Преисподней свободно разгуливать по земле.',
    7984: 'Если бы мы покорили силы природы, о нас заговорил бы весь мир.',
    7985: 'Если вы одолеете великого зверя от нашего имени, слава достанется всем нам.',
    7986: 'Нашим людям досаждает дикий зверь.',
    7987: 'Свирепая противоестественная тварь стала бедствием для нашего народа.',
    7988: 'Сама природа натравила на нас свирепого зверя.',
    7989: 'Лютый зверь из дикой глуши охотится на нас, когда вздумается.',
    7990: 'Нас осаждает жуткое чудовище из самых суровых диких земель.',
    7991: 'Порой из-под земли выползают всякие гады.',
    7992: 'На нас нападает подземный зверь.',
    7993: 'Мерзкое чудовище из недр земли охотится на наших людей.',
    7994: 'На нас обрушились силы тьмы.',
    7995: 'Наши люди дрожат от страха перед ночной тварью.',
    7998: 'Мало что об этом знаю.',
    8002: 'Там обитают свирепые звери.',
    8003: 'Это благословенное место.',
    8006: 'Там таится великое зло.',
    8015: 'На моём счету немало побед над грозными противниками!',
    8017: 'Прошу вас, помогите мне отсюда выбраться.',
    8021: 'Здесь совсем нечего смотреть.',
    13887: 'Что вы скажете об уничтожении артефакта?',
    24059: 'Вам не по себе.',
}

# Keep short utterances out of exe_dict. They may also occur inside a
# longer string that needs a different case, or be a keyboard binding.
SPEECH = """
Help!|Помогите!
Help me!|Помогите мне!
Save me!|Спасите меня!
Leave me alone!|Оставьте меня в покое!
Leave us alone!|Оставьте нас в покое!
Come here!|Идите сюда!
Come with me.|Пойдёмте со мной.
Come with us.|Пойдёмте с нами.
Stay with me.|Останьтесь со мной.
Wait for me!|Подождите меня!
Wait here.|Подождите здесь.
Wait!|Стойте!
Stop!|Стойте!
Run!|Бегите!
Watch out!|Осторожно!
Who are you?|Кто вы?
Who is he?|Кто он?
Who is she?|Кто она?
Who are they?|Кто они?
What is it?|Что это?
What is this?|Что это такое?
What happened?|Что случилось?
Where are we?|Где мы?
Where are you going?|Куда вы идёте?
Where are you from?|Откуда вы родом?
What is your name?|Как вас зовут?
What do you need?|Что вам нужно?
What are you doing?|Что вы делаете?
How are you?|Как вы?
Can you help me?|Вы можете мне помочь?
Can I help you?|Чем могу помочь?
Tell me about yourself.|Расскажите о себе.
Tell me more.|Расскажите подробнее.
I don't know.|Не знаю.
I do not know.|Не знаю.
I see.|Понятно.
I understand.|Понимаю.
I agree.|Я тоже так думаю.
I am sorry.|Простите.
I will help you.|Я вам помогу.
I will go with you.|Я пойду с вами.
We will go with you.|Мы пойдём с вами.
Yes.|Да.
No.|Нет.
No!|Нет!
Of course.|Конечно.
Thank you.|Спасибо.
You're welcome.|Не за что.
Farewell.|Прощайте.
Goodbye.|До свидания.
It is mine.|Это моё.
It is yours.|Это ваше.
It is his.|Это его.
It is hers.|Это её.
It is ours.|Это наше.
It is theirs.|Это их.
Give it to me!|Отдайте это мне!
Give it back!|Верните это!
Take it.|Возьмите.
Let me go!|Отпустите меня!
"""

def apply(t):
    rows = t.tables['exe_dict']
    for i, value in QUESTS.items():
        key = rows[i][0]
        assert key[0].isupper() and key[-1] in '.!?', key
        t.term(key, value, 'existing')

    def compact(s):
        return ' '.join(s.split())

    def entries(groups):
        for start, end in groups:
            for key, value in rows[start:end+1]:
                if (key[:1].isupper() and key.endswith(('.', '!', '?')) and value
                        and not re.search(r'[a-zA-Z{}\[\]*]', value)
                        and re.fullmatch(r'''[A-Za-z0-9 !"'.?(),:-]+''', key)):
                    yield compact(key), compact(value)

    path = 'df-ru/adaptation/say.tsv'
    speech = dict(row.split('\t') for row in t.extra[path].splitlines())
    before = len(speech)
    for key, value in entries([(704,709),(4266,4344),(6981,6982),(7930,8021),(13435,13539)]):
        speech.setdefault(key, value)
    for row in SPEECH.strip().splitlines():
        key, value = row.split('|')
        speech.setdefault(key, value)
    for who, obj, dat, ins in [
            ('me','меня','мне','мной'), ('us','нас','нам','нами'), ('him','его','ему','ним'),
            ('her','её','ей','ней'), ('them','их','им','ними')]:
        join = {'me':'ко мне','us':'к нам','him':'к нему','her':'к ней','them':'к ним'}[who]
        for verb, ru in [('Follow','Следуйте за '+ins), ('Join','Присоединяйтесь '+join),
                         ('Help','Помогите '+dat), ('Protect','Защитите '+obj), ('Save','Спасите '+obj),
                         ('Find','Найдите '+obj), ('Stop','Остановите '+obj), ('Let','Отпустите '+obj)]:
            for end in '.!':
                key = verb+' '+who+(' go' if verb=='Let' else '')+end
                speech.setdefault(key, ru+end)
    for key, value in speech.items():
        if key not in t.data['dictionary'] and key not in t.data['exe_dict']:
            t.term(key, value, 'ui')
    t.extra[path] = to_tsv(speech.items())
    t.meta['embedded_speech'] = len(speech)
    t.meta['travel_speech_added'] = len(speech)-before

    # Announcements carry their untranslated parent even if the native UI
    # already displays a Russian line. Populate the replay dictionary too.
    path = 'df-ru/adaptation/reports.tsv'
    reports = dict(row.split('\t') for row in t.extra[path].splitlines())
    before = len(reports)
    for key, value in entries([(88,122),(137,138),(470,500),(578,579),(704,709),(2386,2386),
                                (3098,3098),(3664,3665),(5388,5477),(6983,6984),(7919,7922),
                                (13944,13970),(23998,24073),(24769,24770)]):
        reports.setdefault(key, value)
    t.extra[path] = to_tsv(reports.items())
    t.meta['travel_reports_added'] = len(reports)-before

    # Standalone UI labels. Do not patch word fragments in native templates.
    for group, values in [
            ('he she it they we you', 'он она оно они мы вы'),
            ('me him her us them', 'меня его её нас их'),
            ('my your his its their our', 'мой ваш его его их наш'),
            ('mine yours hers ours theirs', 'моё ваше её наше их'),
            ('myself yourself yourselves himself herself itself ourselves themselves', 'себя '*8),
            ('who whom whose what which', 'кто кого чей что какой'),
            ('someone somebody everyone everybody nobody', 'кто-то кто-то все все никто'),
            ('something everything nothing anything anyone anybody', 'что-то всё ничего что-нибудь кто-нибудь кто-нибудь'),
            ('thou thee thy thine thyself ye', 'ты тебя твой твоё себя вы')]:
        for key, value in zip(group.split(), values.split(), strict=True):
            for en, ru in [(key,value),(key.capitalize(),value.capitalize())]:
                t.term(en, ru, 'ui')

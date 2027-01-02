"""Shared UI, adventure log, local terrain, directions and complete spoken lines."""
import re
from common import load_terms, to_tsv
from edits.y_botany import write_cases


# Native save loader types. Keep Nemesis distinct from Hist Figure.
SAVE_TYPES = load_terms('save-types.tsv')

# The lower-case food names follow "prefers to consume" in preferences.
# Match whole labels only. "Unknown item" is a separate inventory heading.
UNKNOWN_LABELS = load_terms('preference-labels.tsv')

# DF appends the affected path, a numeric code or the compression library's
# status. Leave that suffix untouched, including path separators and spaces.
FILE_MESSAGES = load_terms('load-errors.tsv')


# Standalone thoughts can also occur in speech. The adjoining fragments
# belong to a character description and keep the opening separator.
THOUGHTS = {
    'I feel no terror.': 'Мне совсем не страшно.',
    'Why me?': 'Почему именно я?',
}

# Complete menu strings plus prefixes followed by a native path or command.
# The unpadded macro caption is a separate lookup in dictionary.txt.
SETTINGS = {
    'At your location': 'Здесь',
    'To the southeast': 'На юго-востоке',
    'To the northwest': 'На северо-западе',
    'To the south': 'На юге',
    'To the southwest': 'На юго-западе',
    'To the northeast': 'На северо-востоке',
    'To the west': 'На западе',
    'To the north': 'На севере',
    'To the east': 'На востоке',
    'Inaccessible from your location': 'Отсюда не добраться',
    ' foot armor': ' латная обувь',
    ' hand armor': ' латные рукавицы',
    'There is writing on this item which you have not read.': 'На предмете есть текст, который вы ещё не читали.',
    **load_terms('divine-quests.tsv'),
    ' out there.': ' сегодня на славу.',
    'Seems a pleasant enough ': 'Похоже, ',
    # Relative dates in conversation. "Several" doesn't give a day limit.
    'a few days ago': 'пару дней назад',
    'several days ago': 'несколько дней назад',
    'An Ocean Wave': 'Океанская волна',
    'Blood of the living (sensed)': 'Кровь живого существа (чутьё)',
    'Structure (remembered)': 'Постройка (знакомая)',
    "skipped: identifier cannot start with 'classic'.":
        'пропущен. Идентификатор не должен начинаться с «classic».',
    "skipped: identifier cannot start with 'vanilla'.":
        'пропущен. Идентификатор не должен начинаться с «vanilla».',
    "has characters that can't be used in filename.  Loading without these characters.":
        'содержит недопустимые для имени файла символы. При загрузке они будут пропущены.',
    "has characters that can't be used in filename.":
        'содержит недопустимые для имени файла символы.',
    'this counting house': 'этот счётный двор',
    'Counting House Offices': 'Кабинеты счётного двора',
    'Counting House Storage': 'Хранилище счётного двора',
    'the counting house': 'счётный двор',
    'a counting house': 'счётный двор',
    'The counting house': 'Счётный двор',
    'Abandoned house': 'Заброшенный дом',
    'Abandoned houses': 'Заброшенные дома',
    'Counting House': 'Счётный двор',
    'Tree House': 'Дом на дереве',
    'Counting Tree': 'Счётное дерево',
    'tavern sign': 'вывеска таверны',
    'counting house': 'счётный двор',
    'Counting house': 'Счётный двор',
    'Gain possession': 'Завладеть',
    'there was a procession': 'там прошло шествие',
    'No significant structures': 'Примечательных построек нет',
    ' and returned there after following its route.': ' и вернулось туда, пройдя весь маршрут.',
    'A howling spirit.  The ceaseless noise is making sleep difficult.': 'Завывающий призрак.  Его непрерывный вой мешает спать.',
    'Attend Parley': 'Участвовать в переговорах',
    'Attend Meeting': 'Присутствовать на встрече',
    'Conduct Meeting': 'Провести встречу',
    'mythical palace': 'мифический дворец',
    'a restless haunt': 'неспокойный призрак',
    'a forlorn haunt': 'несчастный призрак',
    'A forlorn haunt, seeking out known locations or drifting around the place of death.':
        'Несчастный призрак. Ищет знакомые места или бродит там, где погиб.',
    'A restless haunt, generally troubling past acquaintances and relatives.':
        'Неспокойный призрак. Обычно досаждает родным и старым знакомым.',
    '  This spirit has not been properly memorialized or buried.':
        '  Покойного не похоронили как полагается и не увековечили его память.',
    'Double Caged Unit': 'Существо дважды отмечено как посаженное в клетку',
    'unit contained in unit': 'одно существо внутри другого',
    'Text mode is not supported for now': 'Текстовый режим пока недоступен',
    'guildhall': 'зал гильдии',
    'grand guildhall': 'большой зал гильдии',
    ' guildhall': ' зал гильдии',
    ' grand guildhall': ' большой зал гильдии',
    'legendary quarreler': 'легендарный спорщик',
    'known quarreler': 'известный спорщик',
    'rumored quarreler': 'известный по слухам спорщик',
    'infamous quarreler': 'печально известный спорщик',
    'noted quarreler': 'признанный спорщик',
    'noted flatterer': 'признанный льстец',
    " because you are carrying someone else's goods.  Purchase them or put some distance between yourself and the site.":
        ', потому что у вас чужие товары.  Купите их или отойдите подальше от этого места.',
    'Dwarf Fortress Adventure': 'Dwarf Fortress — Приключения',
    'Tracks Visible: ': 'Следы видны: ',
    'Track/Spoor: ': 'Следы: ',
    'Track/Spoor': 'Следы',
    'Quiet grinding': 'Тихий скрежет',
    'Loud grinding': 'Громкий скрежет',
    'Upward ramp (remembered)': 'Подъём (знакомый)',
    'You feel too watched to ': 'Под чужими взглядами вы не можете ',
    "You don't feel safe enough to ": 'Здесь слишком опасно, чтобы ',
    'build a fire': 'развести костёр',
    'compose': 'сочинять',
    'FPS has dropped below 50. Multithreading is not on, and may improve performance. Do you wish to enable it? (You can always turn it off or on in the options later.)':
        'Частота кадров упала ниже 50 в секунду. Включить многопоточность? Она может ускорить игру. Позже её можно включить или отключить в настройках.',
    'Macro, Break': 'Прервать макрос',
    'to record/stop recording a macro.': 'для начала или остановки записи макроса.',
    'Binding name unknown while loading macro: ': 'Неизвестная команда в макросе — ',
    'Binding missing while loading macro: ': 'В макросе не указана команда — ',
    'Quantity not numeric or Unexpected tab(s) while loading macro: ':
        'Ошибка в макросе. Вместо числа указан текст или есть лишняя табуляция — ',
    'Saving bindings to ': 'Сохранение назначений клавиш в ',
    'Loading bindings from ': 'Загрузка назначений клавиш из ',
    'Unknown binding: ': 'Неизвестное назначение клавиши — ',
}


# These are alert labels without final punctuation, not lines of dialogue.
MOUNT_LABELS = {
    'You failed to mount': 'Не удалось сесть верхом',
    'You failed to dismount': 'Не удалось спешиться',
    'You cannot mount': 'Вы не можете сесть верхом',
}

# Native terrain messages are complete sentences in the journal and the UI.
TERRAIN_REPORTS = load_terms('terrain-reports.tsv')

FIXED = {
    9462:'Одни законы справедливы, другие только и годятся, чтобы их нарушали.',
    9463:'Правила можно обходить, но бездумно нарушать их не стоит.',
    14927:'Над вами плывут редкие пушистые облака.',
    14928:'Над вами кучевые облака с плоским основанием и выпуклыми вершинами.',
    14931:'Под тонкими полосами облаков виднеются отдельные тучи.',
    14932:'Среди облачных полос теснятся кучевые облака.',
    14933:'Над вами нависла зловещая тёмная туча с вершиной в форме наковальни.',
    14934:'По небу тянутся тонкие полосы облаков.',
    14935:'Над вами серое небо.',
    14936:'Всё небо затянуто тёмно-серыми облаками.',
    14937:'Среди облачных полос поднимается высокая тёмная туча.',
    14938:'Над вами белёсое небо.',
    14939:'Над вами почти чёрное небо, рассечённое громадами облаков.',
    14941:'С белого неба спускается огромная серая туча.',
    14942:'Сквозь серую пелену неба проступают тёмные столбы облаков.',
    14961:'Растения сломаны.',
    14962:'Растительность слегка примята.',
    14964:'Здесь невозможно разобрать следы.',
    14967:'Растения пригнуты к земле.',
    14968:'Растительность сильно повреждена.',
}


def trade_sites(t):
    # L10444-71 use articles (including DF's "a armorsmith's shop").
    # The map and shop signs omit them. Keep these out of fortress jobs.
    names = {}
    for key, name in load_terms('adventure-markets.tsv').items():
        raw = key.split(' ', 1)[1]
        title = raw.removesuffix(' store').capitalize()
        old = t.value(key, 'exe_dict')
        assert old and t.value(title, 'exe_dict'), (key, title)
        names[raw] = name
        if old != name:
            names[old] = name
        t.term(key, name, 'existing')
        t.term(title, name.capitalize(), 'existing')
        sign = title.lower() + ' sign'
        if sign in t.data['exe_dict']:
            t.term(sign, 'вывеска «' + name.capitalize() + '»', 'existing')
    for raw, name in names.items():
        t.domain('trade_site', raw, name)


def apply(t):
    trade_sites(t)
    # Keep the textile genitives from g_weave. These fibre names require
    # feminine agreement even in the native layer, before any Lua redraw.
    for row in t.tables['agree']:
        if row[0]=='M' and row[1] in ('пенька','конопля','крапива'):
            t.change(row,4,'f','agree/M',row[1])
    t.term(' (invalid location)', ' (неверно указано место)')
    t.term(' (invalid order)', ' (неверный приказ)')
    for source, target in THOUGHTS.items():
        t.term(source, target, 'both')
    # The game can insert a mod's weather name between these fragments.
    # Known weather questions are translated as complete spoken lines.
    t.term('Is that ', 'Неужели это ', 'both')
    t.term(' falling outside?', ' с неба?', 'both')
    for source, target in (
        (' and really wants a drink', ' и очень хочет выпить'),
        (' and is starting to work slowly due to its scarcity', ' и без неё начинает работать медленнее'),
        (' and has gone without a drink for far, far too long', ' и уже слишком долго обходится без неё'),
    ):
        t.term(source, target, 'ui')
    for source, target in FILE_MESSAGES.items():
        t.term(source, target, 'both')
    for source, target in UNKNOWN_LABELS.items():
        t.term(source, target, 'both')
    with_id = {'Unit', 'Job', 'Building', 'Nemesis', 'Item', 'Artifact'}
    for kind, genitive in SAVE_TYPES.items():
        number = kind in with_id
        key = 'Load Game: Invalid ' + kind + ' ID Number' + (', ' if number else '')
        text = 'Ошибка загрузки игры. Неверный ID ' + genitive + (' — ' if number else '')
        t.term(key, text, 'both')
    # Standalone suffixes for tracks. A bare N, W, etc. may instead be a key.
    for heading, short in (('N', 'С'), ('NE', 'СВ'), ('E', 'В'), ('SE', 'ЮВ'),
                           ('S', 'Ю'), ('SW', 'ЮЗ'), ('W', 'З'), ('NW', 'СЗ')):
        t.term('/' + heading, '/' + short, 'both')
    # The game appends the definition ID, sometimes followed by a reset.
    for kind, genitive in {
        'instrument': 'музыкального инструмента',
        'toy': 'игрушки',
        'tool': 'инструмента',
        'weapon': 'оружия',
        'armor': 'доспеха',
        'shoes': 'обуви',
        'shield': 'щита',
        'helmet': 'шлема',
        'ammo': 'боеприпасов',
        'pants': 'штанов',
        'siege ammo': 'снаряда для осадной машины',
        'trap component': 'детали ловушки',
        'food': 'еды',
    }.items():
        t.term('Error loading '+kind+' with def id ', 'Ошибка загрузки '+genitive+' с кодом типа ')
    # Exact prompts only. Enter can be a key, a command or part of a name.
    t.term('Press Enter','Нажмите Enter','ui')
    t.term('Dwarf Fortress','Dwarf Fortress','existing')
    # Both modes share the first line of retirement. Reclaim and unretire
    # also share the final line. Keep each row as a separate native key.
    for source,target in (SETTINGS | load_terms('save-menu.tsv')).items():
        assert source in t.data['exe_dict'] or source in t.data['dictionary'],source
        t.term(source,target,'existing')
    # Combat.lua agrees these partial phrases with the speaker and target.
    t.terms_tsv('ailments.tsv', layer='existing')
    # DF adds punctuation after joining sky and daylight fragments.
    for key, label in load_terms('sky.tsv').items():
        t.term(key, label, 'existing')
        if key.endswith(' moon') and key != 'new moon':
            t.domain('sky_phase', key, label)
    for light,desc in [('sunset','солнце садится'),('night','сейчас ночь'),
                       ('day','сейчас день'),('dawn','рассветает')]:
        t.term('You cannot see the sky clearly from here, but the available sunlight indicates the '+light,
               'Отсюда плохо видно небо, но, судя по свету, '+desc,'existing')
    entries=t.tables['exe_dict']
    existing={r[1] for r in t.tables['phrases'] if r[0]=='C'}
    forms={}
    for row in """
таверна таверны таверне таверну таверной таверне
место места месту место местом месте
пруд пруда пруду пруд прудом пруде
след следа следу след следом следе
следы следов следам следы следами следах
лужа лужи луже лужу лужей луже
мелководье мелководья мелководью мелководье мелководьем мелководье
трактир трактира трактиру трактир трактиром трактире
убежище убежища убежищу убежище убежищем убежище
святилище святилища святилищу святилище святилищем святилище
окрестности окрестностей окрестностям окрестности окрестностями окрестностях
поселение поселения поселению поселение поселением поселении
гостья гостьи гостье гостью гостьей гостье
жительница жительницы жительнице жительницу жительницей жительнице
гражданка гражданки гражданке гражданку гражданкой гражданке
посетительница посетительницы посетительнице посетительницу посетительницей посетительнице
артистка артистки артистке артистку артисткой артистке
исполнительница исполнительницы исполнительнице исполнительницу исполнительницей исполнительнице
перевал перевала перевалу перевал перевалом перевале
""".strip().splitlines():
        parts=row.split()
        if parts[0] not in existing:
            forms[parts[0]]=parts
    write_cases(t,forms)
    # Keep these in the office domain. Bare flier, shore, lark and seducer
    # also occur in names and descriptions with different meanings.
    for role, name in (
        ('священный flier', 'священный летун'),
        ('священный shore', 'священный берег'),
        ('священный lark', 'священный жаворонок'),
        ('самый священный seducer', 'святейший соблазнитель'),
    ):
        t.domain('office', role, name)
    def compact(s):
        return ' '.join(s.split())
    def load(name):
        return dict(r.split('\t') for r in t.extra['df-ru/adaptation/'+name+'.tsv'].splitlines())
    def save(name,data):
        t.extra['df-ru/adaptation/'+name+'.tsv']=to_tsv(data.items())
    speech,reports=load('say'),load('reports')
    pre=(len(speech),len(reports))
    for group in (MOUNT_LABELS, TERRAIN_REPORTS):
        for label,ru in group.items():
            t.term(label,ru,'both')
        reports.update(group)
    speech.update(THOUGHTS)
    # Match compact lines while preserving the original native key padding.
    replies=t.replies
    speech.update(replies)
    for key in sorted(t.data['exe_dict'].keys() | t.data['dictionary'].keys()):
        line=compact(key)
        if line in replies:
            left=key[:len(key)-len(key.lstrip())]
            right=key[len(key.rstrip()):]
            t.term(key,left+replies[line]+right,'existing')
    for i,ru in FIXED.items():
        key=entries[i][0]
        assert key[-1] in '.!?',(i,key)
        t.term(key,ru,'existing')
    for raw,ru in [('Looks like rain outside.','Похоже, снаружи идёт дождь.'),
                   ('It is cool.','Прохладно.'),
                   ('We can no longer travel together.','Мы больше не можем путешествовать вместе.'),
                   ('Can you tell me where I can find myself?','Не подскажете, где мне найти себя?'),
                   ('It is freezing cold!','Ну и мороз!'),('It is scorching hot!','Ну и пекло!'),
                   ('Look at the fog out there!','Посмотрите, какой там туман!')]:
        speech[raw]=ru
        t.term(raw,ru,'existing')
    field=load_terms('field-messages.tsv')
    for key,ru in (load_terms('greetings.tsv') | field).items():
        if key in speech and key not in ('Greetings.', 'Greetings!'):
            ru=speech[key]
        speech[key]=ru
        t.term(key,ru,'existing')
        t.term(key,ru,'ui')
    # Native questions, travel invitations, replies, laws and weather. Keep
    # the complete sentence including the punctuation used in the log.
    for lo,hi in [(8041,8060),(8077,8101),(9299,9305),(9381,9381),(9462,9467),
                  (24375,24377),(24462,24462),(14927,14944),(14961,14982),(10880,10898)]:
        for key,val in entries[lo:hi+1]:
            key=compact(key)
            if re.fullmatch(r"[A-Z][ A-Za-z,'!?.-]+[.?!]",key) and not re.search('[a-zA-Z{}]',val):
                speech.setdefault(key,compact(val))
                if lo in (14927,14961,10880):
                    reports[key]=speech[key]
    for key in field:
        reports[key]=speech[key]
    for en,ru in [('right fist','правый кулак'),('left fist','левый кулак'),('fist','кулак'),
                  ('right foot','правая ступня'),('left foot','левая ступня'),
                  ('fresh tracks','свежие следы'),('faint tracks','едва заметные следы'),
                  ('trail of blood','кровавый след'),('pool of water','лужа воды'),
                  ('shallow water','мелководье'),('deep water','глубокая вода'),
                  ('strong breeze','свежий ветер'),('gentle breeze','лёгкий ветерок'),
                  ('heavy wind','сильный ветер'),('mighty wind','мощный ветер')]:
        for source,target in ((en,ru),(en.capitalize(),ru.capitalize())):
            t.term(source,target,'ui',replace=False)
    # L21793 also appears at narrow widths where DFHack has no room
    # to relabel the event in the Announcements tab.
    t.term('Composition failed','Не удалось завершить сочинение','both')
    save('say',speech)
    save('reports',reports)
    t.meta['wayfarer']={'speech':len(speech)-pre[0],'reports':len(reports)-pre[1]}
    t.meta['embedded_speech']=len(speech)

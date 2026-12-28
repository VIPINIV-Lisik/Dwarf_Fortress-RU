"""Shared UI, adventure log, local terrain, directions and complete spoken lines."""
import re
from common import to_tsv
from edits.y_botany import write_cases


# Native save loader types. Keep Nemesis distinct from Hist Figure.
SAVE_TYPES = {
    'Unit': 'существа',
    'Job': 'задания',
    'Building': 'постройки',
    'Nemesis': 'записи Nemesis',
    'Entity': 'организации',
    'Item': 'предмета',
    'Formation': 'построения',
    'Squad': 'отряда',
    'Hist Event Collection': 'группы исторических событий',
    'Hist Event': 'исторического события',
    'Identity': 'личности',
    'Written Content': 'письменного труда',
    'Interaction Instance': 'взаимодействия',
    'Activity': 'действия',
    'Proj': 'снаряда',
    'Artifact': 'артефакта',
    'Flow Guide': 'направления потока',
    'Machine': 'машины',
    'Hist Figure': 'исторической личности',
    'Art Image Chunk': 'блока изображений',
    'Unit Chunk': 'блока существ',
    'Schedule': 'расписания',
    'Scale': 'музыкальной гаммы',
    'Dance Form': 'танца',
    'Musical Form': 'музыкальной формы',
    'Poetic Form': 'поэтической формы',
    'Image Set': 'набора изображений',
    'Belief System': 'верования',
    'Occupation': 'занятия',
    'Rhythm': 'ритма',
    'Army': 'армии',
    'Vehicle': 'транспортного средства',
    'Crime': 'преступления',
    'Incident': 'происшествия',
    'Agreement': 'договора',
    'Cultural Identity': 'культуры',
    'Army Tracking Info': 'сведений о перемещении армии',
    'Army Controller': 'командования армией',
    'Divination Set': 'способа гадания',
}

# DF appends the affected path, a numeric code or the compression library's
# status. Leave that suffix untouched, including path separators and spaces.
# The lower-case food names follow "prefers to consume" in preferences.
# Match whole labels only. "Unknown item" is a separate inventory heading.
UNKNOWN_LABELS = {
    'When possible, ': 'По возможности ',
    ' prefers to consume ': ' предпочитает в пищу ',
    ' absolutely detests ': ' терпеть не может ',
    'unknown drink': 'неизвестный напиток',
    'unknown liquid': 'неизвестную жидкость',
    'unknown seeds': 'неизвестные семена',
    'unknown leaves': 'неизвестные листья',
    'unknown meat': 'неизвестное мясо',
    'unknown fish': 'неизвестную рыбу',
    'unknown plants': 'неизвестные растения',
    'unknown powder': 'неизвестный порошок',
    'unknown cheese': 'неизвестный сыр',
    'unknown item': 'неизвестный предмет',
    'unknown material': 'неизвестный материал',
}

FILE_MESSAGES = {
    'Outdated unit file ignored: ': 'Пропущен устаревший файл с данными о существах — ',
    'Expected unit file missing or corrupted: ': 'Файл с данными о существах отсутствует или повреждён — ',
    'Missing Interaction Definition: ': 'Нет описания взаимодействия — ',
    'Missing Reaction Definition: ': 'Нет описания реакции — ',
    'Error generating objects': 'Ошибка при создании объектов',
    'A world gen error from DF ': 'Ошибка при создании мира в DF ',
    ' while saving unit chunk file ': ' при сохранении файла с данными о существах ',
    ' while loading unit chunk file ': ' при загрузке файла с данными о существах ',
    ' has IS_NEMESIS flag, but no nemesis record found; save is corrupted.':
        ' имеет флаг IS_NEMESIS, но соответствующая запись Nemesis не найдена. Сохранение повреждено.',
    # The game adds the mod ID, unknown token or path between these fragments.
    " skipped: identifier cannot start with 'classic'.":
        ' пропущен. Идентификатор не должен начинаться с «classic».',
    " skipped: identifier cannot start with 'vanilla'.":
        ' пропущен. Идентификатор не должен начинаться с «vanilla».',
    ": NUMERIC_VERSION is an integer, i.e. it should not have a decimal point. Please report this to the mod author.":
        ': в NUMERIC_VERSION нужно указать целое число без десятичной точки. Сообщите об этом автору мода.',
    " has characters that can't be used in filename.  Loading without these characters.":
        ' содержит недопустимые для имени файла символы. При загрузке они будут пропущены.',
    "Mod identifier ":
        'Идентификатор мода ',
    ": EARLIEST_COMPATIBLE_NUMERIC_VERSION must be less than or equal to NUMERIC_VERSION! Please report this to the mod author.":
        ': значение EARLIEST_COMPATIBLE_NUMERIC_VERSION не должно превышать NUMERIC_VERSION! Сообщите об этом автору мода.',
    " has characters that can't be used in filename.":
        ' содержит недопустимые для имени файла символы.',
    "Identifier ":
        'Идентификатор ',
    "Two installed mods have the same id and numeric version: ":
        'У двух установленных модов совпадают идентификатор и номер версии — ',
    ". This is usually cuased by descriptions contains the characters [,] or :, all of which are reserved by the raw parser. Mod authors: please fix before publishing.":
        '. Обычно это происходит, если в описании есть символы «[», «]» или «:». Они зарезервированы для разбора raw-файлов. Авторам модов следует исправить описание перед публикацией.',
    ": Unrecognized mod info token: ":
        ': неизвестный параметр в описании мода — ',
    ").  Using the first encountered: ":
        '). Будет использован первый найденный мод — ',
    "Two uninstalled mods have the same id and numeric version: ":
        'У двух неустановленных модов совпадают идентификатор и номер версии — ',
    "Run in Fullscreen Mode?  You can set your preferences in data/init/init.txt.  "
    "Unless you've changed your bindings, you can press F11 to toggle this setting any time.":
        'Запустить игру на весь экран?  Настройки можно изменить в data/init/init.txt.  '
        'По умолчанию клавиша F11 переключает оконный и полноэкранный режимы.',
    'Feature layer index too high for a liquid connection; save corrupted?':
        'Номер слоя слишком велик для соединения потоков жидкости. Возможно, сохранение повреждено.',
    'Feature layer square index out of range; save corrupted?':
        'Номер клетки слоя вне допустимого диапазона. Возможно, сохранение повреждено.',
    'Set to instrument with token ': 'Выбран инструмент с кодом ',
    'bad conversion': 'ошибка преобразования',
    'Failed to create directory ': 'Не удалось создать папку ',
    'Failed to remove file ': 'Не удалось удалить файл ',
    'Failed to copy ': 'Не удалось скопировать ',
    'Could not copy file ': 'Не удалось скопировать файл ',
    ' Unknown error code ': ' Неизвестный код ошибки — ',
    'Error loading file: ': 'Не удалось загрузить файл ',
    'Error during region export: ': 'Ошибка экспорта региона — ',
    'Could not make mods folder, error: ': 'Не удалось создать папку mods. Ошибка ',
    'Steam API Init failed.': 'Не удалось запустить Steam API.',
    'Save failed: ': 'Ошибка сохранения — ',
    'Failed to create save directory; game will not continue with saving: ': 'Сохранение прервано. Не удалось создать папку ',
    'Failed to create temporary save dir; game will not continue with saving: ': 'Сохранение прервано. Не удалось создать временную папку ',
    'Failed to copy a file during saving: ': 'При сохранении игры не удалось скопировать файл ',
}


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
    '"Congratulations!  Now you must return this precious object to its proper home."': '«Поздравляю!  Теперь верните это сокровище туда, где ему надлежит быть».',
    '"This place is dangerous.  Steel yourself against ancient enemies.  Try not to let yourself be surrounded, and remain standing.  Enter and vanquish!  Or slip in unseen.  Securing the treasure is all that matters."': '«Здесь опасно.  Приготовьтесь к встрече с древними врагами.  Не дайте им окружить вас или сбить с ног.  Войдите и одолейте их!  А можете проскользнуть незаметно.  Главное — завладеть сокровищем».',
    ' and fulfill your destiny."': ' и исполните своё предназначение».',
    ', belong with my followers, ': ', ваше место среди моих последователей, ',
    'Seek out ': 'Разыщите ',
    ' as my instrument of ': ' — вам суждено стать орудием ',
    '"Greetings.  I am ': '«Приветствую вас.  Моё имя — ',
    ', and I have chosen you': '.  Мой выбор пал на вас',
    '"Congratulations, my faithful chosen!  There are other ways you can serve, if you offer your service again.  You may also live your life as you see fit now if you choose.  You have done well."': '«Поздравляю, мой верный избранник!  Если вы снова предложите мне свои услуги, я найду для вас другое дело.  Теперь вы вольны жить, как пожелаете.  Вы славно послужили мне».',
    '"My other worshippers?  As you wish, my faithful chosen!  There are other ways you can serve, if you offer your service again.  You may also live your life as you see fit now if you choose.  You have done well."': '«Другие мои последователи?  Как пожелаете, мой верный избранник!  Если вы снова предложите мне свои услуги, я найду для вас другое дело.  Теперь вы вольны жить, как пожелаете.  Вы славно послужили мне».',
    '"You may return the object to the faithful by gifting it to one of the priests, or you may simply drop it in this structure wherever you see fit."': '«Чтобы вернуть предмет верующим, подарите его одному из священников или просто оставьте в любом месте этого здания».',
    "!  See to yourself before you face what's ahead.": '!  Сперва позаботьтесь о себе, ведь впереди вас ждут испытания.',
    "Why wasn't ": 'Почему вы сперва не узнали, что скажет ',
    ', a jealous deity, consulted first?': '?  Это божество не терпит соперников!',
    ' out there.': ' сегодня на славу.',
    'Seems a pleasant enough ': 'Похоже, ',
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
    'Cloth shop': 'Лавка ткани',
    'Counting House': 'Счётный двор',
    'Woven clothing shop': 'Лавка тканой одежды',
    'Tree House': 'Дом на дереве',
    'Counting Tree': 'Счётное дерево',
    'Processed goods market': 'Рынок обработанных товаров',
    'Fruit and vegetable market': 'Рынок овощей и фруктов',
    'general imports sign': 'вывеска «Импортные товары»',
    'cloth shop sign': 'вывеска «Лавка ткани»',
    'leather shop sign': 'вывеска «Кожевенная лавка»',
    'woven clothing shop sign': 'вывеска «Лавка тканой одежды»',
    'food imports sign': 'вывеска «Импортная еда»',
    'clothing imports sign': 'вывеска «Импортная одежда»',
    'tavern sign': 'вывеска таверны',
    'leather goods shop sign': 'вывеска «Лавка кожаных изделий»',
    "carpenter's shop sign": 'вывеска «Лавка плотника»',
    'stone furniture shop sign': 'вывеска «Лавка каменной мебели»',
    'metal furniture shop sign': 'вывеска «Лавка металлической мебели»',
    "bowyer's shop sign": 'вывеска «Лавка лукодела»',
    "blacksmith's shop sign": 'вывеска «Лавка кузнеца»',
    "armorsmith's shop sign": 'вывеска «Лавка бронника»',
    'metal craft shop sign': 'вывеска «Лавка металлических изделий»',
    'leather clothing shop sign': 'вывеска «Лавка кожаной одежды»',
    "bone carver's shop sign": 'вывеска «Лавка резчика по кости»',
    "gem cutter's shop sign": 'вывеска «Лавка ювелира»',
    "weaponsmith's shop sign": 'вывеска «Лавка оружейника»',
    'counting house': 'счётный двор',
    'Counting house': 'Счётный двор',
    'Gain possession': 'Завладеть',
    'there was a procession': 'там прошло шествие',
    'The journey is long.  Be sure to travel to ': 'Путь неблизкий.  Ваша цель — ',
    ', rather than walking leisurely."': '.  Чтобы не идти пешком, выберите быстрое перемещение."',
    '.  If you do not find the location in your log, ask others for directions.  You may also follow the pull from your senses."': '.  Если не найдёте это место в журнале, спросите дорогу у местных.  Можете также довериться чутью."',
    '"Do you feel the pull?  You sense the direction of my representative.  It is possible to travel quickly to reach them, or you may journey more deliberately.  It is your decision."': '«Чувствуете, как вас тянет?  Так вы поймёте, в какой стороне мой представитель.  Можно воспользоваться быстрым перемещением или идти не спеша.  Решать вам».',
    '!  My chosen, you must speak to them and offer your service."': '!  Мой избранник, поговорите с ними и предложите свои услуги».',
    'in need of sustenance and sleep': 'нужно поесть и поспать',
    'in need of sustenance': 'нужно поесть',
    'in need of drink and sustenance': 'нужно попить и поесть',
    'in need of drink and sleep': 'нужно попить и поспать',
    '  But my chosen, you are ': '  Но, избранник мой, вам ',
    'in a state': 'сейчас нелегко',
    '"You are close.  Follow your senses to the entrance.': '"Вы близко.  Доверьтесь чутью, и оно приведёт вас ко входу.',
    '"You will have to leave this structure first before you can travel.  Try to make your way out to the settlement."': '«Чтобы отправиться в путь, сперва покиньте здание.  Попробуйте выйти на улицы поселения».',
    '"With the treasure, you are near to glory and fulfillment of your task.  Your senses can lead you on your return journey."': '«Сокровище у вас.  Слава близка, и вы уже почти выполнили задание.  Чутьё укажет вам обратный путь».',
    'in need of drink': 'нужно попить',
    'in need of sleep': 'нужно поспать',
    'No significant structures': 'Примечательных построек нет',
    ' and returned there after following its route.': ' и вернулось туда, пройдя весь маршрут.',
    'Adventure: Display Strongest Odor': 'Приключение: показать самый сильный запах',
    'Adventure: Freshest Track': 'Приключение: самый свежий след',
    'A howling spirit.  The ceaseless noise is making sleep difficult.': 'Завывающий призрак.  Его непрерывный вой мешает спать.',
    'Attend Parley': 'Участвовать в переговорах',
    'Attend Meeting': 'Присутствовать на встрече',
    'Conduct Meeting': 'Провести встречу',
    'mythical palace': 'мифический дворец',
    'a restless haunt': 'неспокойный призрак',
    'a forlorn haunt': 'несчастный призрак',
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
    ' cannot hold the terrain.': ' не может ухватиться за опору.',
    " because you are carrying someone else's goods.  Purchase them or put some distance between yourself and the site.":
        ' потому что вы несёте чужие товары.  Купите их или отойдите подальше отсюда.',
    'Dwarf Fortress Adventure': 'Dwarf Fortress — Приключения',
    # The first line is shared by both modes. Reclaim and unretire share
    # the last line too. DF displays each of these in a separate row.
    'Really retire?  The world will be saved but': 'Отойти от дел? Мир сохранится.',
    'you will need to unretire or recruit': 'Чтобы снова играть за этого героя,',
    'this character to play them again.': 'верните его в строй или возьмите в отряд.',
    'you will need to unretire the fort to play': 'Верните крепость под своё управление,',
    'Really quit?  The fort will be saved but': 'Бросить крепость? Она останется в мире.',
    'you will need to reclaim the fort to play': 'Позже её придётся занять заново,',
    'Really quit?  The character will live on': 'Завершить приключение? Этот герой',
    'through their legend but will not be': 'останется в легендах, но играть за него',
    'available to play.': 'больше не получится.',
    'Really quit without saving?': 'Выйти без сохранения?',
    'All of your progress since the last': 'Все изменения с момента последнего',
    'save will be lost.': 'сохранения будут потеряны.',
    'save?  It will never be overwritten,': 'Игра не перезапишет его. Удалить',
    'but you can delete it while loading.': 'сохранение можно в меню загрузки.',
    'Saves starting here will be grouped on the': 'В главном меню у этой группы будет',
    'title screen, with their own active save.': 'своё активное сохранение.',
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


SPEECH = """
Hello.|Здравствуйте.
Hello!|Здравствуйте!
Hello there.|Приветствую вас.
Hello there!|Приветствую вас!
Greetings.|Приветствую.
Greetings!|Приветствую!
Well met.|Рад встрече.
Good morning.|Доброе утро.
Good evening.|Добрый вечер.
Good night.|Спокойной ночи.
Thank you for your help.|Спасибо за помощь.
Thank you for your help!|Спасибо за помощь!
I need your help.|Мне нужна ваша помощь.
I need help!|Мне нужна помощь!
I am lost.|Я заблудился.
What happened here?|Что здесь произошло?
What is your profession?|Чем вы занимаетесь?
What do you do for a living?|Чем вы зарабатываете на жизнь?
What is this place?|Что это за место?
Where do you live?|Где вы живёте?
Where do you come from?|Откуда вы родом?
Where are you going?|Куда вы направляетесь?
Where can I find work?|Где здесь можно найти работу?
Do you have any work for me?|У вас есть для меня работа?
Is there any work for me here?|Здесь найдётся для меня работа?
How can I help you?|Чем я могу вам помочь?
How may I be of service?|Чем могу быть полезен?
Who rules this place?|Кто здесь правит?
Who is in charge here?|Кто здесь главный?
Have you heard any rumors?|Какие тут ходят слухи?
Have you heard any rumours?|Какие тут ходят слухи?
Have you heard any news?|Что слышно нового?
What news do you bring?|Какие вести вы принесли?
Is there any news?|Есть новости?
Any news?|Что нового?
What can you tell me about this place?|Что вы можете рассказать об этом месте?
What can you tell me about the surrounding area?|Что вы можете рассказать об окрестностях?
Tell me about this place.|Расскажите мне об этом месте.
Tell me more.|Расскажите подробнее.
Tell me about yourself.|Расскажите о себе.
Do you know anything about this place?|Вы что-нибудь знаете об этом месте?
I have no idea.|Понятия не имею.
I don't know anything about that.|Мне об этом ничего не известно.
I have nothing to say to you.|Мне нечего вам сказать.
Where can I spend the night?|Где здесь можно переночевать?
Can I stay here for the night?|Можно здесь переночевать?
May I stay here for the night?|Можно мне здесь переночевать?
I need a place to sleep.|Мне нужен ночлег.
How do I get to the nearest town?|Как добраться до ближайшего города?
How do I get there?|Как туда добраться?
Can you show me the way?|Покажете дорогу?
Can you guide me there?|Можете меня туда проводить?
Will you join me?|Присоединитесь ко мне?
Would you like to join me?|Хотите ко мне присоединиться?
Come with me.|Идёмте со мной.
Let's go.|Идёмте.
Wait here.|Подождите здесь.
Wait for me!|Подождите меня!
Stay close to me.|Держитесь рядом со мной.
I will follow you.|Я пойду за вами.
I'm coming with you.|Я иду с вами.
Let's part ways.|Пора нам расстаться.
I hope you find what you are seeking here.|Надеюсь, здесь вы найдёте то, что ищете.
I'm giving up on this hopeless venture.|Хватит с меня этой безнадёжной затеи.
I'm returning on my own.|Обратно я пойду без вас.
Be careful!|Осторожно!
Watch out!|Берегитесь!
Run away!|Бегите!
Get away from me!|Прочь от меня!
Don't hurt me!|Не трогайте меня!
I don't want to fight.|Я не хочу драться.
I yield!|Сдаюсь!
I surrender!|Я сдаюсь!
Show mercy!|Пощадите!
Spare my life!|Оставьте меня в живых!
Leave this place!|Убирайтесь отсюда!
Help me!|Помогите мне!
"""

# Canonical spoken lines. Native keys may include separator spaces or
# double spaces between sentences. Keep those key bytes as supplied.
REPLIES = """
Is that rain falling outside?|Неужели там идёт дождь?
Is that snow falling outside?|Неужели там идёт снег?
Is that hail falling outside?|Неужели там град?
Is that blood falling outside?|Неужели с неба льётся кровь?
Is that ash falling outside?|Неужели с неба сыплется пепел?
Is that soot falling outside?|Неужели с неба сыплется сажа?
Is that dust falling outside?|Неужели с неба сыплется пыль?
Is that mud falling outside?|Неужели с неба льётся грязь?
Is that slime falling outside?|Неужели с неба капает слизь?
Is that filth falling outside?|Неужели с неба сыплются нечистоты?
Is that vomit falling outside?|Неужели с неба льётся рвота?
Can you lead me to battle and a warrior's death?|Поведёте меня в бой? Я хочу пасть как воин.
I would give anything to be away from here. I can't stand the boredom!|Всё отдам, лишь бы выбраться отсюда. Скука невыносимая!
I've always dreamed of seeing far-away places.|Увидеть дальние края — моя давняя мечта.
With a band so large, what share of the glory would I have?|В таком большом отряде много ли мне достанется славы?
Give me the bustle and noise over all that quiet!|Уж лучше шум и суета, чем такая тишина!
People should be able to control themselves, but it's fine to follow impulses that aren't too harmful.|Надо уметь держать себя в руках. Но безобидным порывам можно и поддаться.
I'm at my best under pressure.|Когда приходится туго, я проявляю себя лучше всего.
I have trouble controlling my temper.|Мне трудно сдерживать гнев.
I was never one to follow advice.|Не в моих привычках следовать чужим советам.
You're so perceptive!|Как вы проницательны!
I don't always do things in the most efficient way.|Бывает, я выбираю не самый удачный способ сделать дело.
How I long for the beautiful spectacle of war!|Как же мне хочется увидеть войну во всём её великолепии!
Nature can be enjoyed and used for myriad purposes, but there must always be respect and even fear of its power.|Природой можно любоваться, а её дарам найдётся тысяча применений. Но её мощь всегда надо уважать и даже побаиваться.
I could do without all of those creatures and that tangled greenery.|Мне и без всей этой живности и непролазных зарослей хорошо.
There's something to be said for trade as a necessity, but there are better things in life to do with one's time.|Без торговли не обойтись, но в жизни есть занятия и получше.
There's nothing like a great romance!|Что может сравниться с большой любовью!
Trade is the life-blood of a thriving society.|Торговля — источник благоденствия любого общества.
All of this buying and selling isn't honest work.|Не считаю честным трудом всю эту куплю-продажу.
I feel so tired of everything.|Как же меня всё это утомляет.
A great piece of art is one that moves me.|Для меня великое искусство — то, что берёт за душу.
I had a nightmare about my deceased animal training partner.|Мне приснился кошмар о покойном звере, с которым мы вместе тренировались.
I had a nightmare about my deceased lover.|Мне приснился кошмар о любимом человеке, которого уже нет в живых.
I have attained a higher rank of nobility.|Теперь у меня дворянский титул повыше.
I concur!|Поддерживаю!
I agree completely.|Подписываюсь под каждым словом.
So true, so true.|Что верно, то верно.
I'm conflicted.|У меня смешанные чувства.
It was good.|Было хорошо.
I love the solemn lyrics of the accompaniment.|Мне по душе торжественные слова этой песни.
These lyrics are too breezy.|Слишком уж легкомысленные тут слова.
I prefer more weighty subject matter myself.|Мне больше по душе темы посерьёзнее.
Couldn't the lyrics of the accompaniment be a bit more somber?|Разве этой песне не подошли бы слова помрачнее?
These lyrics are simply unacceptable.|Такие слова просто недопустимы.
I hate this sleazy sort of poetry.|Терпеть не могу такие пошлые стихи.
I love ribald poetry.|Люблю озорные стихи с солёной шуткой.
Must the lyrics of the accompaniment be so off-putting?|Неужели для этой песни нельзя было подобрать слова поприятнее?
I love the ribald lyrics of the accompaniment.|Мне нравятся солёные шутки в словах этой песни.
I love the ribald lyrics.|Мне по душе эти озорные строки с солёными шутками.
I love the raunchy lyrics!|Обожаю эти скабрёзные слова!
I love raunchy poetry!|Обожаю скабрёзные стихи!
That was a worthy hunt.|Достойная была охота.
That was hunter's work.|Обычное дело для охотника.
That was a great hunt!|Вот это была охота!
This hunt has rid us of a nuisance.|Эта охота избавила нас от напасти.
This worthy hunt has rid us of an enemy.|Славная охота. Теперь у нас одним врагом меньше.
This magnificent hunt has saved us from a fearsome enemy!|Эта великолепная охота избавила нас от грозного врага!
These lyrics are too austere.|Уж слишком суровы эти слова.
I can't stand poetry this serious.|Терпеть не могу такие серьёзные стихи.
I love the reflective lyrics.|Мне по душе эти задумчивые строки.
I love reflective poetry.|Люблю стихи, которые наводят на размышления.
I love the reflective lyrics of the accompaniment.|Люблю задумчивые строки этой песни.
The lyrics of the accompaniment are my favorite poetry.|Слова этой песни — мои любимые стихи.
The lyrics are my favorite poetry.|Это мои любимые строки.
The accompaniment is my favorite music.|Этот аккомпанемент — моя любимая музыка.
This is my favorite music.|Это моя любимая музыка.
I love the raunchy lyrics of the accompaniment!|Обожаю скабрёзные слова этой песни!
The lyrics of the accompaniment are so funny!|До чего же смешные слова у этой песни!
The lyrics are so embarrassing!|Как неловко слушать такие слова!
This poetry is so embarrassing!|До чего же меня смущают эти стихи!
I hate riddles.|Терпеть не могу загадки.
The lyrics of the accompaniment are so embarrassing!|Как же мне неловко слушать слова этой песни!
Why is there a riddle in the lyrics of the accompaniment? I hate riddles.|Зачем в слова этой песни вплели загадку? Терпеть не могу загадки.
Why is there a riddle in the lyrics? I hate riddles.|Зачем в эти строки вплели загадку? Терпеть не могу загадки.
I love the riddle in the lyrics.|Мне нравится загадка в этих строках.
I hate self-absorbed poetry.|Терпеть не могу стихи, в которых поэт любуется собой.
I love the riddle in the lyrics of the accompaniment.|Мне нравится загадка в словах этой песни.
I hate the self-absorbed lyrics of the accompaniment.|Терпеть не могу, когда в песне только и делают, что любуются собой.
I hate the self-absorbed lyrics.|Терпеть не могу эти полные самолюбования строки.
You have my thanks.|Благодарю вас.
We are rid of a nuisance.|Мы избавились от напасти.
The defenseless are safer from outlaws.|Теперь беззащитным людям меньше грозят разбойники.
We are rid of an enemy.|Мы избавились от врага.
You will have a great accomplishment.|Вас ждёт великое свершение.
See to your responsibilities.|Исполните свои обязанности.
Today you will have a moment of weakness.|Сегодня вы на миг проявите слабость.
The burden will be lifted soon.|Скоро с ваших плеч спадёт тяжкое бремя.
Focus today.|Сегодня сосредоточьтесь на главном.
An important decision awaits your careful deliberation.|Вам предстоит принять важное решение. Хорошо всё обдумайте.
You will make your final stand.|Вам предстоит дать последний бой.
Be cautious of fatigue today.|Сегодня берегите силы.
Keep your own counsel today.|Сегодня держите свои мысли при себе.
Do not be reckless.|Не поступайте опрометчиво.
Make a change or forever remain.|Измените что-нибудь, иначе всё навсегда останется как есть.
Give up the hopeless cause.|Оставьте это безнадёжное дело.
Do not hold on for too long.|Не держитесь за это слишком долго.
Hold to hope when all else is lost.|Даже когда всё потеряно, храните надежду.
Beware those that lack passion.|Остерегайтесь равнодушных.
All is not as it seems.|Не всё так, как кажется.
Follow your desire.|Следуйте своему желанию.
Rely on willpower to see you through.|В трудную минуту вас выручит сила воли.
The partnership is one-sided.|В этом союзе нет взаимности.
Look to another for what you need.|Попросите у другого то, что вам нужно.
Do not be stopped by fear.|Не позволяйте страху остановить вас.
Focus on living in harmony.|Старайтесь жить в согласии с окружающими.
Fulfillment will be yours.|Вас ждёт исполнение желаний.
Stay the course.|Не сворачивайте с намеченного пути.
Expect a change.|Ждите перемен.
Look out for a chance encounter.|Будьте готовы к случайной встрече.
A coming disaster can be delayed, but not avoided.|Грядущую беду можно отсрочить, но избежать её нельзя.
A great sadness is coming.|Грядёт великая печаль.
A reckoning awaits.|Вас ждёт расплата.
You will awaken to a new possibility.|Перед вами откроется новая возможность.
You have been granted mercy.|К вам проявили милосердие.
Freedom is allowed even in this.|Даже в этом вы вольны выбирать.
Your happiness is still desired.|Вам по-прежнему желают счастья.
You are free to do as you choose.|Поступайте как пожелаете.
Peace is cherished.|Миром дорожат.
Think on what came before and what follows.|Подумайте о том, что было и что ещё предстоит.
It will not be fair.|Это будет несправедливо.
Beware a hidden plan.|Остерегайтесь тайного замысла.
Be sure to keep to a high standard today.|Сегодня не снижайте планку.
Do not stall.|Не медлите.
The effort will reach a culmination.|Ваши труды близятся к завершению.
You will received bad advice.|Вам дадут дурной совет.
A clever strategy will be required.|Вам понадобится хитроумный план.
There is no right choice.|Верного выбора нет.
Today, somebody will be cruel.|Сегодня кто-то проявит жестокость.
Master yourself today; discipline will be required.|Сегодня держите себя в руках. Вам понадобится выдержка.
It is time to leave it behind.|Пора оставить это позади.
Accept the loss and move on.|Смиритесь с потерей и живите дальше.
Make the decision quickly.|Решайтесь скорее.
An obstacle will present itself.|На вашем пути возникнет препятствие.
Do not avoid a necessary conflict today.|Сегодня не уклоняйтесь от конфликта, если он необходим.
Your ambition is misguided.|Ваше честолюбие ведёт вас по ложному пути.
The object of your ambition will be realized.|Вы добьётесь того, к чему стремитесь.
Follow your desire to reconcile.|Если хотите помириться, сделайте первый шаг.
Explore today.|Сегодня исследуйте окрестности.
Be mindful of others around you.|Будьте внимательны к окружающим.
Prepare for disappointment.|Приготовьтесь к разочарованию.
The enterprise will be a failure.|Предприятие закончится неудачей.
Accept a defeat.|Признайте поражение.
Do not keep everything for yourself.|Не забирайте всё себе.
The situation cannot get worse.|Хуже уже некуда.
Ask a question.|Задайте вопрос.
Do not give them too much.|Не отдавайте им слишком много.
Your dreams will come true.|Ваши мечты сбудутся.
Beware a rival.|Опасайтесь соперника.
Bring comfort to someone today.|Утешьте кого-нибудь сегодня.
Now is a time for calm.|Сейчас важно сохранять спокойствие.
Be generous today.|Будьте щедры сегодня.
If you accept the gift, one will be expected in return.|Если примете подарок, от вас будут ждать ответного дара.
Consider the consequences carefully.|Тщательно обдумайте последствия.
Act quickly today.|Сегодня действуйте быстро.
No. That's disgusting.|Нет. Какая гадость.
There is a time for artful speech, and a time for blunt speech as well.|Порой уместно красноречие, а порой лучше сказать прямо.
Who are these mealy-mouthed cowards trying to impress?|На кого пытаются произвести впечатление эти трусы, которые боятся сказать всё прямо?
There's no value in all of this scheming I see these days.|От всех этих интриг, что нынче плетут на каждом шагу, никакого проку.
It is best not to complicate your life with lies, sure, but the truth also has its problems.|Конечно, лучше не усложнять себе жизнь ложью. Но и от правды бывают неприятности.
Sometimes the blunt truth just does more damage. Think about how the situation will unfold before you speak.|Иногда правда, сказанная в лоб, только вредит. Прежде чем говорить, подумайте о последствиях.
Is there ever a time when honesty by itself overrides other considerations? Say what is right, not what is true.|Разве честность важнее всего на свете? Говорите то, что считаете нужным, даже если это неправда.
There is nothing so important that it is worth telling a lie.|Нет ничего настолько важного, чтобы ради этого стоило лгать.
Everything is so much easier when you just tell the truth.|Сказать правду — и всё становится гораздо проще.
Art? More like wasted opportunity.|Искусство? По-моему, это упущенная возможность.
Art is complicated. I know what I like, but some I can do without.|С искусством всё сложно. Я знаю, что мне по душе, а без кое-чего легко обойдусь.
Some traditions are worth keeping, but we should consider their overall value.|Некоторые традиции стоит беречь, но сперва надо понять, много ли от них пользы.
Art is life.|Искусство — это жизнь.
We need to find a better way than those of before.|Нам надо найти путь получше того, которым шли наши предки.
It's admirable when the traditions are upheld.|Как отрадно видеть, что люди чтят традиции!
What do you care how I speak or how I live?|Какое вам дело до того, как я говорю и как живу?
I can see a place for maintaining decorum, but it's exhausting to live that way.|Порой приличия надо соблюдать, но как же утомительно всё время так жить.
Life isn't fair, and sometimes you have to do what you have to do, but working toward a balance isn't a bad thing.|Жизнь несправедлива. Порой у нас просто нет выбора, но стремиться к справедливости всё же стоит.
Please maintain your dignity.|Прошу вас, держитесь с достоинством.
Always deal fairly.|Всегда поступайте по справедливости.
Don't be afraid to do anything to get ahead in this world.|Чтобы пробиться в этом мире, не бойтесь идти на всё.
We cannot choose our families, but we can choose to avoid them.|Родню не выбирают. Зато можно держаться от неё подальше.
I hold the relationships I've forged myself over family ties I had no part in creating.|Люди, с которыми я сближаюсь по своей воле, мне дороже родни, которую я не выбираю.
Family is the true bond that keeps society thriving.|Семейные узы скрепляют общество и помогают ему процветать.
You should only maintain loyalty so long as something more important is not at stake.|Храните верность, пока на кону не окажется что-то поважнее.
Consider your loyalties carefully, adhere to them while they last, and abandon them when you must.|Хорошо подумайте, кому хранить верность. Держите слово, пока можете, и отступитесь, когда придётся.
Never lose yourself in loyalty. You know what is best for yourself.|Смотрите, не потеряйте себя из-за преданности другим. Вам виднее, что для вас лучше.
Loyalty has value, but you should always keep the broader picture in mind.|Верность дорогого стоит, но важно помнить и обо всём остальном.
Don't serve anyone blindly. You'll only get into trouble.|Никому не служите вслепую. Только наживёте неприятности.
The whole idea of loyalty is pointless. Acting purely out of loyalty implies acting against one's own best interest.|Вся эта преданность бессмысленна. Кто действует из одной лишь верности, тот идёт против собственных интересов.
You must never forget true loyalty. Repay it in full.|Истинную преданность помните всегда и вознаграждайте сполна.
The struggle for power must be balanced by other considerations.|В борьбе за власть стоит считаться и с другими интересами.
Power over others is the only true measure of worth.|Только власть над другими показывает, чего вы стоите.
You can be powerful or powerless. The choice is yours, until somebody makes it for you.|Можно властвовать, а можно остаться без власти. Выбор за вами, пока кто-нибудь не сделал его за вас.
Friends are nice, but you should keep your priorities straight.|Хорошо иметь друзей, но не забывайте, что для вас важнее всего.
Friends are future enemies. I don't see the difference. People do as they must.|Друзья — это будущие враги. Я не вижу разницы. Каждый поступает так, как приходится.
Building friendships is a waste. There is no bond that can withstand distance or a change of circumstance.|Заводить друзей — пустая трата времени. Никакая дружба не выдержит долгой разлуки или перемены обстоятельств.
Be careful of your so-called friends.|Остерегайтесь тех, кого вы называете своими друзьями.
Family is complicated and those ties be both a boon and a curse. Sometimes both at once!|С роднёй всё непросто. Семейные узы бывают и благом, и проклятием. Порой и тем и другим сразу!
Hard work is bested by luck, connections and wealth every time.|Упорный труд всегда проигрывает удаче, связям и богатству.
An earnest effort at any required tasks. That's all that's needed.|За какое бы дело вы ни взялись, старайтесь от души. Вот и всё, что нужно.
It's foolish to work hard for anything.|Глупо надрываться, какой бы ни была цель.
You shouldn't whittle your life away on working.|Не тратьте всю жизнь на работу.
Hard work is the true sign of character.|Трудолюбие — верный признак твёрдого характера.
There's more to life than becoming great at just one thing, but being good at several isn't bad!|В жизни есть и другие радости, кроме мастерства в одном деле. А вот преуспеть сразу в нескольких совсем неплохо!
All of that practice is misspent effort.|Столько упражняться — только зря тратить силы.
Everyone should broaden their horizons. Any work beyond learning the basics is just a waste.|Каждому стоит расширять кругозор. Освоили основы — и хватит. Дальше только зря потратите силы.
The world isn't always safe. I can see the value in martial training, the beauty even, but it shouldn't be exalted.|Мир не всегда безопасен. Я вижу пользу в воинских упражнениях и даже красоту, но превозносить их не стоит.
We should all be so lucky as to truly master a skill.|Вот бы каждому из нас посчастливилось по-настоящему овладеть каким-нибудь мастерством!
Time spent in leisure is such a waste.|Праздность — пустая трата времени.
Anybody that sticks to something a moment longer than they have to is an idiot.|Только глупец станет возиться с делом хоть на миг дольше, чем нужно.
I only work so hard, but sometimes you have to do what you have to do.|Я не люблю надрываться, но порой ничего другого не остаётся.
Hard work is great. Finding a way to work half as hard is even better.|Усердно трудиться — хорошо. А придумать, как потратить вдвое меньше сил, — ещё лучше.
I think self-control is key. Master yourself.|По-моему, главное — самообладание. Учитесь владеть собой.
One should not complain or betray any feeling.|Не следует жаловаться или выдавать свои чувства.
Masterwork? Why should I care?|Шедевр? И что мне до этого?
I can take or leave merrymaking myself, but I don't begrudge people their enjoyment.|Могу и повеселиться, и без веселья обойтись. Пусть другие радуются в своё удовольствие.
An artisan, their materials and the tools to shape them!|Мастер, его материалы и инструменты, которыми он придаёт им форму!
Some discord is a healthy part of society, but we must also try to live together.|Разногласия полезны для общества, если знать меру. Нам ведь ещё жить вместе.
I found myself dead.|Оказалось, что меня уже нет в живых.
The dead!|Мертвецы!
I don't know anything else about them.|Больше я ничего о них не знаю.
This is the life for me.|Вот такая жизнь мне по душе.
We are in the right in all matters.|Мы во всём правы.
They must be stopped by any means at our disposal.|Мы должны остановить их всеми доступными средствами.
Thank you. I will take excellent care of this majestic creature.|Спасибо. Я буду как следует заботиться об этом величественном создании.
Soon the world will be set right.|Скоро в мире воцарится порядок.
They are outlaws.|Они вне закона.
They consider you an infamous villain among those opposing them.|В их глазах вы один из самых отъявленных злодеев в рядах оппозиции.
They do not feel challenged at all.|Они уверены, что им никто не угрожает.
Their strength has been broken.|Их могущество сломлено.
Their strength has been challenged, and their hold has loosened.|Им бросили вызов, и их власть над этими землями ослабла.
Certainly. It would be terrible to leave someone to fend for themselves after sunset.|Конечно. Негоже бросать кого-то на произвол судьбы после заката.
Here's something you might be interested in...|Вот что может вас заинтересовать...
Of course. My pleasure.|Конечно, с удовольствием.
Uh... what was that?|Э-э... Что это было?
I'm with you on this.|В этом я с вами заодно.
Let's entertain the world together!|Давайте вместе веселить весь мир!
You may enjoy these times of peace, but remain vigilant.|Наслаждайтесь мирной жизнью, но не теряйте бдительности.
You have a room here, and you can stay longer if you like.|Здесь у вас есть комната. Если хотите, можете остаться подольше.
What a dancer! It's such an honor to have you here.|Как вы танцуете! Для нас большая честь принимать вас у себя.
Tavern keeper!|Трактирщик!
This is not that kind of establishment.|У нас здесь таким не занимаются.
Uhh... nevermind.|Э-э... Неважно.
Let us stop this pointless fighting!|Давайте прекратим эту бессмысленную схватку!
It is good to be indoors.|Как хорошо под крышей!
It is invigorating to be out in the wilds!|Как бодрит дикая природа!
Indoors, outdoors. It's all the same to me as long as the weather's fine.|Под крышей или под открытым небом — мне всё равно, лишь бы погода была хорошая.
Is it raining?|Дождь идёт?
At least it doesn't rain down here.|Зато здесь, внизу, не бывает дождя.
Does this settlement engage in trade? Tell me about those places.|Торгуют ли здесь с другими поселениями? Расскажите мне о них.
Where are their forces? Are there patrols or guards?|Где их войска? Есть ли у них дозоры или стража?
Do they have a firm grip on these lands?|Крепка ли их власть над этими землями?
Did anybody flee the attack?|Кто-нибудь бежал во время нападения?
Does anybody else still have a stake in these lands?|Кто-нибудь ещё претендует на эти земли?
It has always been my dream to start a family.|Завести семью — моя давняя мечта.
I accept this honor.|Принимаю эту честь.
What have you been scheming?|Что вы замышляли?
The bond is broken! Return to the Underworld and trouble us no more!|Узы разорваны! Возвращайтесь в Подземный мир и больше нас не тревожьте!
Gladly. May this new age of harmony last a thousand year.|С радостью! Пусть новая эпоха согласия продлится тысячу лет.
Please be patient. I'll have your order ready in a moment.|Прошу, подождите немного. Ваш заказ скоро будет готов.
We don't offer any specific services here.|Никаких особых услуг мы здесь не предлагаем.
Come see me at the trade depot sometime.|Загляните ко мне как-нибудь на торговый пост.
These _are_ fine items, aren't they? Now, what do offer for them?|Хороши вещицы, правда? Что за них предложите?
It's not the original, but we can hope the writing was copied faithfully.|Это копия. Будем надеяться, что переписчик точно передал текст.
Thank you for returning my treasure.|Спасибо, что вернули моё сокровище.
Thank you for returning my family's treasure.|Спасибо, что вернули мою семейную реликвию.
Thank you for rescuing this treasure!|Спасибо, что спасли это сокровище!
A few separate groups were organized.|Собралось несколько отдельных отрядов.
There's no need for trouble here.|Не стоит здесь затевать ссору.
What stories you tell! It's such an honor to have you here.|Какие истории вы рассказываете! Какая честь принимать вас у нас!
My talented bard! It's such an honor to have you here.|Мой талантливый бард! Какая честь принимать вас у нас!
The poet! It's such an honor to have you here.|Сам поэт! Какая честь принимать вас у нас!
You ought to be rewarded for returning our treasures.|Вы заслужили награду за то, что вернули наши сокровища.
Thank you for all you do.|Спасибо за всё, что вы делаете.
Thank you for preserving our legacy of wisdom.|Спасибо, что храните мудрость наших предков.
Where?|Где?
I'll show you calm!|Сейчас я вам покажу, как успокаивать!
Get away from me!|Отойдите от меня!
Ignoring that I don't quite concur...|Закроем глаза на то, что наши взгляды немного расходятся...
Despite some minor reservations...|Хотя кое в чём я сомневаюсь...
Eh?|А?
Ha!|Ха!
This conversation is over.|Разговор окончен.
I will settle this my way.|Я решу это по-своему.
What?|Что?
Fool!|Глупец!
I am so nearly swayed by your greatness alone that we can simply assign you the victory!|Одно ваше величие чуть не убедило меня! Можно сразу присудить вам победу!
I must say that is a truly insightful observation!|Надо признать, это на редкость проницательное замечание!
I admire how brilliant you are!|Я восхищаюсь вашим блестящим умом!
I am overmastered by your presence!|В вашем присутствии я теряю дар речи!
I confess your stunning argument overwhelms me!|Признаюсь, ваш блестящий довод сразил меня наповал!
I am compelled to continue!|Мне придётся продолжить!
I'm having trouble taking you seriously.|Мне трудно воспринимать вас всерьёз.
I couldn't follow your rambling.|Мне не удалось уловить смысл вашей путаной речи.
I died.|Меня настигла смерть.
Leave it to the besotted dullard to miss the finer points of discourse. I'm leaving. Do reflect.|Чего ещё ждать от пьяного болвана! Где уж ему уловить тонкости беседы. Я ухожу. Подумайте над этим.
They still hold this area, but they do not feel certain.|Они всё ещё удерживают эти земли, но чувствуют себя неуверенно.
I must take my leave.|Мне пора идти.
I haven't heard anything like that.|Впервые слышу о таком.
I'd watch out for them.|Лучше держитесь от них подальше.
I've forgotten what to say...|Что же сказать?.. Из головы вылетело.
I've forgotten my bold pronouncement...|Как же звучало моё дерзкое заявление?.. Из головы вылетело.
It's such a pleasure to serve you.|Служить вам — одно удовольствие!
It is good to see you here.|Как приятно видеть вас здесь!
I'd just as soon you went someplace else.|Лучше бы вы пошли куда-нибудь ещё.
You'll have the room for another day. I'm glad you're enjoying your stay.|Комната за вами ещё на день. Приятно, что вам у нас нравится.
I'd like my room for another night.|Можно остаться в этой комнате ещё на ночь?
I would prefer to be indoors.|Мне бы лучше побыть в помещении.
I would prefer to be outdoors.|Мне бы лучше побыть на свежем воздухе.
I have confidence in your abilities.|Я не сомневаюсь в ваших силах.
I will accept the child into my home.|Я приму этого ребёнка в свой дом.
I am sorry, but I am otherwise disposed.|Простите, но у меня другие планы.
I agree to submit to your request.|Хорошо, я исполню вашу просьбу.
You haven't ordered anything. Would you like something?|Вы ещё ничего не заказали. Хотите чего-нибудь?
Come see me in the market sometime.|Загляните как-нибудь ко мне на рынок.
Yes, I can serve you when we're both there.|Да, я смогу вас обслужить, когда мы оба будем там.
Fantastic! Please come closer and ask again.|Замечательно! Подойдите поближе и спросите ещё раз.
Sorry, I'm otherwise occupied.|Простите, у меня сейчас другие дела.
Calm yourself!|Успокойтесь!
I don't remember what I was going to say...|О чём это я?.. Никак не вспомню.
I'm walking my patrol.|Я совершаю обход.
I was out visiting the library.|Я как раз из библиотеки.
I was out visiting the temple.|Я как раз из храма.
I was just out for some water.|Я только за водой.
I was just out at the tavern.|Я только что из таверны.
I was out visiting the shrine.|Я как раз из святилища.
I'm returning from my patrol.|Возвращаюсь с обхода.
What is this madness? Calm yourself!|Что за безумие? Успокойтесь!
Seems a pleasant enough day out there.|Похоже, на улице погожий день.
Seems a pleasant enough night out there.|Похоже, ночь выдалась славная.
Seems a pleasant enough dawn out there.|Похоже, нынче славный рассвет.
Seems a pleasant enough sunset out there.|Похоже, сегодня красивый закат.
I must obey the master!|Мне нельзя ослушаться господина!
You sound like a troublemaker.|Рассуждаете вы как смутьян.
Reveal what you have been scheming or suffer the consequences.|Говорите, что вы замышляли, иначе пожалеете.
You are bound to me!|Вы связаны со мной!
Tell me who you work for, or else.|Говорите, на кого вы работаете, а не то...
Whosoever would blight the world, preying on the helpless, fear me! I call you a child of the night and will slay you where you stand.|Все, кто сеет зло в мире и обижает беззащитных, бойтесь меня! Я объявляю вас порождением ночи и сражу на месте.
Yes, let's go.|Да, пойдёмте.
Once a beautiful tree, and now? It is a rude bauble, fit only for your kind.|Когда-то это было прекрасное дерево. А теперь? Жалкая безделушка, как раз для таких, как вы.
It is a rude bauble, fit only for your kind.|Жалкая безделушка, как раз для таких, как вы.
A hairy drunkard has come hither to once more disrespect the sanctity of life, I see.|Смотрю, вы, волосатая пьянь, опять пришли сюда глумиться над святостью жизни.
Don't think about the truth, whatever that is. Just say what needs to be said.|Не думайте об истине, какой бы она ни была. Просто скажите то, что нужно сказать.
One must always be loyal to their cause and the ones they serve.|Всегда храните верность своему делу и тем, кому служите.
The best way to get what you want out of life is to work for it.|Вернейший способ добиться желаемого в жизни — потрудиться ради этого.
In life, you should work hard. Then work harder.|В жизни нужно усердно трудиться. А потом трудиться ещё усерднее.
Nobody is free, and it is pointless to act as if you are.|Никто не свободен. Бессмысленно делать вид, будто у вас есть свобода.
See to your legacy.|Позаботьтесь о том, что оставите после себя.
Think of others today, not yourself.|Сегодня подумайте о других, а не о себе.
See to the simple comforts.|Позаботьтесь о простых житейских удобствах.
Be practical.|Будьте практичны.
Any success will be fleeting.|Любой успех будет мимолётным.
Make the sacrifice regardless of fear.|Пойдите на жертву, даже если страшно.
You will know suffering soon.|Скоро вы познаете страдания.
Take care you are not deceived.|Смотрите, чтобы вас не обманули.
Indulge heartily.|Побалуйте себя от души.
Do not fear loss.|Не бойтесь потерь.
Whatever happens, it will be for the best.|Что бы ни случилось, всё к лучшему.
I tire of this pointless skirmishing.|Как же мне надоели эти бессмысленные стычки.
This war must end with our victory.|Мы должны победить в этой войне.
In any case, peace is no longer an option.|Как бы то ни было, о мире теперь речи быть не может.
We can no longer pay them homage.|Мы не можем и дальше платить им дань.
Their tribute is not enough.|Нам мало их дани.
The alliance has outlived its usefulness.|Наш союз себя изжил.
One group organized itself.|Собрался один отряд.
I am a little confused.|Я немного в замешательстве.
There will be no rest for the enemy.|Врагу не будет покоя.
I am sort of confused.|Что-то я не пойму.
The enemy will be driven off.|Врага прогонят.
The need for my task seems to have passed.|Похоже, моё поручение уже ни к чему.
The task is accomplished.|Поручение выполнено.
It was inevitable.|Это было неизбежно.
I've forgotten what trouble it was...|Уже не помню, что за беда там стряслась...
Are you looking forward to the performance?|Ждёте выступления с нетерпением?
I've forgotten what I was going to say...|Так, о чём это я... Всё из головы вылетело.
Where should I take you?|Куда вас проводить?
Now we will have to build our own future.|Теперь нам придётся самим строить своё будущее.
You are bound to obey me.|Вы обязаны мне подчиняться.
They are terrific.|Они замечательные.
I am afraid of them.|Я их боюсь.
Ah, I'm sorry. Permission is not mine to give.|Ах, простите. Не мне давать такое разрешение.
I'd like to stay here another day if you don't mind.|Можно мне остаться здесь ещё на день?
Come, join me on my adventures!|Пойдёмте со мной навстречу приключениям!
You will best serve by finishing your quest.|Лучше всего вы поможете, если выполните своё задание.
I'm not sure.|Точно не знаю.
Probably on the move or deep underground, but I can't be sure.|Скорее всего, в пути или глубоко под землёй. Точно не знаю.
I don't know myself, and I don't even know anybody that could tell you.|Не знаю. И даже не представляю, кто мог бы вам подсказать.
I am unfit to brave danger with you.|Не смогу пойти с вами. Такие опасности мне не по силам.
I cannot, for I am on an important journey.|Не могу. Я в пути по важному делу.
Our hopes travel with you.|Мы на вас надеемся.
Enjoy the hunt!|Удачной охоты!
I wish I could tell you where to begin your search. Until then, you are free to do as you please.|Жаль, что я не могу подсказать, с чего начать поиски. Пока что поступайте как знаете.
"""

# These are alert labels without final punctuation, not lines of dialogue.
MOUNT_LABELS = {
    'You failed to mount': 'Не удалось сесть верхом',
    'You failed to dismount': 'Не удалось спешиться',
    'You cannot mount': 'Вы не можете сесть верхом',
}

# Native terrain messages are complete sentences in the journal and the UI.
TERRAIN_REPORTS = {
    'You have discovered an expansive cavern deep underground.': 'Глубоко под землёй вы обнаружили огромную пещеру.',
    'You have discovered a magma pool.': 'Вы обнаружили озеро магмы.',
    'The vomit disappears into the water.': 'Рвота исчезает в воде.',
    'The rest of the vomit falls away into the chasm.': 'Остатки рвоты падают в пропасть.',
    'The vomit burns away in the magma.': 'Рвота сгорает в магме.',
    'The rest of the vomit disappears into the water.': 'Остатки рвоты исчезают в воде.',
    'The vomit falls away into the underworld.': 'Рвота падает в подземный мир.',
    'The rest of the vomit splatters into the shallow puddle of water.': 'Остатки рвоты с плеском падают в мелкую лужу.',
    'The vomit falls away into the chasm.': 'Рвота падает в пропасть.',
    'The rest of the vomit falls away into the underworld.': 'Остатки рвоты падают в подземный мир.',
    'The vomit burns away in the lava.': 'Рвота сгорает в лаве.',
    'The rest of the vomit burns away in the magma.': 'Остатки рвоты сгорают в магме.',
    'The rest of the vomit burns away in the lava.': 'Остатки рвоты сгорают в лаве.',
    'The vomit splatters into the shallow puddle of water.': 'Рвота с плеском падает в мелкую лужу.',
}

FIELD = """
You haven't been able to act for a while.|Вы уже некоторое время не можете действовать.
It is noon.|Полдень.
Night is falling.|Наступает ночь.
Dawn is breaking.|Начинается рассвет.
The cackling fades away.|Хихиканье затихает.
You are surrounded by incessant cackling.|Со всех сторон доносится непрерывное хихиканье.
You are still surrounded by cackling.|Со всех сторон по-прежнему доносится хихиканье.
It is raining outside.|Снаружи идёт дождь.
It is raining heavily.|Идёт сильный дождь.
It starts to rain.|Начинается дождь.
It has started raining.|Пошёл дождь.
It has stopped raining.|Дождь прекратился.
The rain has stopped.|Дождь прекратился.
It is foggy outside.|Снаружи туман.
It is foggy.|Стоит туман.
The fog has lifted.|Туман рассеялся.
It is windy.|Ветрено.
There is a thin mist outside.|Снаружи лёгкая дымка.
There is no wind here.|Здесь безветренно.
The sun is rising.|Солнце восходит.
The sun is setting.|Солнце садится.
The sun has risen.|Солнце взошло.
The sun has set.|Солнце зашло.
The sun is directly above you.|Солнце в зените.
The stars are out.|На небе видны звёзды.
You are caught in the rain.|Вы попали под дождь.
You are caught in a downpour.|Вы попали под ливень.
You are soaking wet.|Вы промокли насквозь.
You are standing in water.|Вы стоите в воде.
You are standing in shallow water.|Вы стоите на мелководье.
You are standing in deep water.|Вы стоите в глубокой воде.
You are standing on ice.|Вы стоите на льду.
Your feet are wet.|У вас промокли ноги.
You see a trail of blood.|Вы видите кровавый след.
You hear distant grinding.|Вдалеке слышен скрежет.
You hear nearby grinding.|Поблизости слышен скрежет.
You hear grinding.|Вы слышите скрежет.
You hear a distant scream.|Вдалеке слышен крик.
You hear a scream nearby.|Поблизости слышен крик.
You hear footsteps nearby.|Поблизости слышны шаги.
You lose the trail.|Вы теряете след.
You find some tracks.|Вы находите следы.
You see no tracks.|Вы не видите следов.
"""

# DF adds punctuation after joining sky and daylight fragments. Retain the
# original boundaries, including the absence of a full stop.
SKY = """
The sky is alive with vortices of purple light and dark, boiling clouds|В небе клубятся тёмные тучи и кружатся вихри пурпурного света
The area gives off a sickly light|Всё вокруг излучает мертвенный свет
The stars are out|На небе видны звёзды
The sun is rising|Солнце восходит
The sun is directly above you|Солнце в зените
Fog enshrouds the area.|Всё вокруг окутано туманом.
There is a heavy blanket of fog enveloping everything.|Густой туман скрывает всё вокруг.
There is a thin mist here.|Здесь лёгкая дымка.
The temperature is as it has been and always will be.|Температура здесь никогда не меняется.
Being dead is cold and clammy.|Мёртвым холодно и сыро.
The temperature cannot be judged.|Невозможно определить температуру.
strong breeze|свежий ветер
gentle breeze|лёгкий ветерок
"""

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


def apply(t):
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
    for source,target in SETTINGS.items():
        assert source in t.data['exe_dict'] or source in t.data['dictionary'],source
        t.term(source,target,'existing')
    t.lines(SKY,'existing')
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
        if parts[0] not in existing: forms[parts[0]]=parts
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
    def lines(text):
        return dict(r.split('|') for r in text.strip().splitlines())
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
    replies=lines(REPLIES)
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
    for key,ru in {**lines(SPEECH),**lines(FIELD)}.items():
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
                if lo in (14927,14961,10880): reports[key]=speech[key]
    for key in lines(FIELD):reports[key]=speech[key]
    for en,ru in [('right fist','правый кулак'),('left fist','левый кулак'),('fist','кулак'),
                  ('right foot','правая ступня'),('left foot','левая ступня'),
                  ('fresh tracks','свежие следы'),('faint tracks','едва заметные следы'),
                  ('trail of blood','кровавый след'),('pool of water','лужа воды'),
                  ('shallow water','мелководье'),('deep water','глубокая вода'),
                  ('strong breeze','свежий ветер'),('gentle breeze','лёгкий ветерок'),
                  ('heavy wind','сильный ветер'),('mighty wind','мощный ветер')]:
        for source,target in ((en,ru),(en.capitalize(),ru.capitalize())):
            t.term(source,target,'ui',replace=False)
    save('say',speech)
    save('reports',reports)
    t.meta['wayfarer']={'speech':len(speech)-pre[0],'reports':len(reports)-pre[1]}
    t.meta['embedded_speech']=len(speech)

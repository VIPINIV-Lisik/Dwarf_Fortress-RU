"""Dialogue, quest and performance text in the game's single-byte font."""
from history_rows import glob_pages, page_file
from collections import Counter
from pathlib import Path
import re
import sys

from common import REP, W, dec, enc, read
from test_grammar import lua_init


PROBES = [
    ('The farmer says: Hello. Who are you?', 'Фермер: Здравствуйте. Кто вы?'),
    ('You say: Can you tell me the way to the fortress?', 'Вы: Подскажете, как добраться до крепости?'),
    ('You say: What can you tell me about the hunter?', 'Вы: Что вы можете рассказать об охотнике?'),
    ('You say: I am looking for the goblin.', 'Вы: Я ищу гоблина.'),
    ('The goblin shouts: Help!', 'Гоблин кричит: Помогите!'),
    ('You say: I am a hunter.', 'Вы: Я охотник.'),
    ('You say: Where can I find work?', 'Вы: Где здесь можно найти работу?'),
]

# The executable can translate the prefix before inserting the target.
# Each column below is the complete expected target, including prepositions.
ROUTES = [
    ('the fortress', 'до крепости', 'о крепости', 'крепость', 'добраться до крепости'),
    ('the merchant', 'к купцу', 'о купце', 'купца', 'пройти к купцу'),
    ('the hunter', 'к охотнику', 'об охотнике', 'охотника', 'пройти к охотнику'),
    ('the elf', 'к эльфу', 'об эльфе', 'эльфа', 'пройти к эльфу'),
    ('me', 'ко мне', 'обо мне', 'меня', 'пройти ко мне'),
    ('her', 'к ней', 'о ней', 'её', 'пройти к ней'),
    ('them', 'к ним', 'о них', 'их', 'пройти к ним'),
]


def routes(tr):
    pairs = []
    for who, guide, about, whom, where in ROUTES:
        pairs.extend([
            (f'Please guide me to {who}.', f'Прошу, проводите меня {guide}.'),
            (f'What can you tell me about {who}?', f'Что вы можете рассказать {about}?'),
            (f'Can you tell me where I can find {who}?', f'Не подскажете, где найти {whom}?'),
            (f'Can you tell me the way to {who}?', f'Подскажете, как {where}?'),
        ])
    pairs.extend([
        ('Please guide me to Урист.', 'Прошу, проводите меня туда, где Урист.'),
        ('What can you tell me about Hunter?', 'Что вам говорит имя «Hunter»?'),
        ('Can you tell me where I can find Hunter?', 'Не подскажете, где сейчас Hunter?'),
        ('Can you tell me the way to Тихокирка?', 'Подскажете, как добраться до места «Тихокирка»?'),
        ('Прошу, проводите меня в the merchant.', 'Прошу, проводите меня к купцу.'),
        ('Что вы можете рассказать о охотник?', 'Что вы можете рассказать об охотнике?'),
        ('Не подскажете, где найти the goblin?', 'Не подскажете, где найти гоблина?'),
        ('Не укажете путь в крепость?', 'Подскажете, как добраться до крепости?'),
        ('The королева-консорт Тикут Ликотэстил: Hello.', 'Королева-консорт Тикут Ликотэстил: Здравствуйте.'),
        ('Hunter says: Hello.', 'Hunter: Здравствуйте.'),
        ('The goblin (to the hunter): Hello.', 'Гоблин (кому — охотнику): Здравствуйте.'),
    ])
    check_lines(tr[b'announcement'], pairs)
    print('Directions and participants:', len(pairs))


def check_topics(grammar, tr, examples):
    for kind, source, expected in examples:
        assert grammar[b'route_topic'](enc(source)) == enc(expected), source
        label, keys = tr[b'choice_option'](enc(source), kind, 42, -1)
        assert dec(label) == expected and keys, (source, dec(label))
        assert tr[b'choice_option'](label, kind, 42, -1) == (label, keys), expected


def topics(grammar, tr):
    examples = [
        (77, 'Ask for directions to the fortress', 'Как добраться до крепости?'),
        (77, 'Ask for directions to the merchant', 'Как пройти к купцу?'),
        (77, 'Узнать путь в the village', 'Как добраться до деревни?'),
        (77, 'Ask for directions to Тихокирка', 'Как добраться до места «Тихокирка»?'),
        (78, 'Ask for the whereabouts of her', 'Узнать, где она'),
        (78, 'Ask for the whereabouts of the goblin', 'Узнать, где гоблин'),
        (78, 'Узнать, где the merchant', 'Узнать, где купец'),
        (79, 'Request a guide to the fortress', 'Проводите меня до крепости'),
        (80, 'Попросить проводить до the merchant', 'Проводите меня к купцу'),
        (80, 'Request a guide to him', 'Проводите меня к нему'),
        (170, 'Ask about yourself', 'Узнать, что обо мне говорят'),
        (170, 'Ask about me', 'Спросить обо мне'),
        (170, 'Ask about the hunter', 'Спросить об охотнике'),
        (170, 'Спросить о the merchant', 'Спросить о купце'),
        (170, 'Ask about Hunter', 'Узнать, чем славится Hunter'),
        (170, 'Спросить о Устут Оградопоискова — Защищённая Цитадель Щитов',
         'Узнать, чем славится Устут Оградопоискова — Защищённая Цитадель Щитов'),
    ]
    check_topics(grammar, tr, examples)
    for handler in (b'route_topic', b'road_speech', b'road_speaker'):
        for value in ('UnknownMod from elsewhere', '«Help!»', 'Hunter', 'Hunter Hill'):
            assert grammar[handler](enc(value)) is None, (handler, value)
    for raw in ('The merchant Hunter and friends', 'The farmer Ирвин and the crowd',
                'The merchant «Hello»', 'The merchant Hunter!'):
        assert grammar[b'road_speaker'](enc(raw)) is None, raw
    for raw in ('Spread rumor of the abduction of unknown entry',
                "Spread rumor of the hunter's presence in a place I do not know",
                'Spread rumor of the reunion of «Rock and Stone»',
                'Ask about «The hunter»', 'Ask about an unrecognized template'):
        assert grammar[b'route_topic'](enc(raw)) is None, raw
    print('Menu topics:', len(examples))


def rumor_choices(tr):
    examples = [
        ('Spread rumor of the abduction of the hunter', 'Передать слух о похищении (жертва — охотник)', 'похищение'),
        ('Spread rumor of the abduction of Hunter', 'Передать слух о похищении (жертва — Hunter)', 'похищение'),
        ('Spread rumor of your abduction', 'Передать слух о своём похищении', 'похищение'),
        ("Spread rumor of the merchant's presence in the fortress",
         'Пустить слух, что купец сейчас в крепости', 'присутствие'),
        ("Spread rumor of the hunter's absence from the village",
         'Пустить слух, что охотник сейчас не в деревне', 'отсутствие'),
        ("Распространить слухи о Спос Пеплосмертова — Предначертанный's присутствие in Пыль Туннелей",
         'Пустить слух, что Спос Пеплосмертова — Предначертанный сейчас в местности «Пыль Туннелей»', 'присутствие'),
        ('Spread rumor of your possession of the treasure', 'Пустить слух, что сокровище у вас', 'сокровище'),
        ('Spread rumor of your lack of possession of the artifact', 'Пустить слух, что у вас нет артефакта', 'артефакт'),
        ("Spread rumor of the artifact's destruction", 'Пустить слух об уничтожении артефакта', 'уничтожение'),
        ('Распространить слухи о охотникотсутствии у крепость',
         'Пустить слух, что охотник сейчас не в крепости', 'отсутствие'),
        ('Распространить слухи о купецприсутствии в рынок',
         'Пустить слух, что купец сейчас на рынке', 'присутствие'),
        ('Распространить слухи о сокровищеразрушении',
         'Пустить слух об уничтожении сокровища', 'уничтожение'),
        ('Spread rumor of the reunion of the queen and the hunter',
         'Пустить слух, что королева и охотник снова вместе', 'воссоединение'),
        ('Распространить слухи о воссоединении Урист и Рал',
         'Пустить слух, что Урист и Рал снова вместе', 'воссоединение'),
        ('Spread rumor of your reunion with the merchant', 'Рассказать о воссоединении с купцом', 'воссоединение'),
        ('Распространить слухи о вашем воссоединении с она', 'Рассказать о воссоединении с ней', 'воссоединение'),
        ('Spread rumor of the occupation of the village', 'Передать слух об оккупации деревни', 'оккупация'),
        ('Распространить слухи об оккупации Тихокирка',
         'Передать слух об оккупации поселения «Тихокирка»', 'оккупация'),
        ('Spread rumor of the insurrection', 'Распространить слухи о восстании', 'восстание'),
    ]
    for source, expected, keyword in examples:
        title, keys = tr[b'choice_option'](enc(source), 13, 0, 0)
        assert dec(title) == expected and keyword in dec(keys), (source, dec(title), dec(keys or b''))
        assert tr[b'choice_option'](title, 13, 0, 0) == (title, keys), expected
    check_lines(tr[b'topic'], [
        ('Discuss the missing artifact Светоч', 'Обсудить пропажу артефакта «Светоч»'),
        ('Lay quest to retrieve the missing treasure', 'Поручить вернуть пропавшее сокровище'),
        ('Ask the listener for the location of the hunter', 'Узнать, где охотник'),
        ('Provide the whereabouts of the merchant', 'Сообщить, где купец'),
        ('Спросить о местоположении охотник', 'Узнать, где охотник'),
        ('Спросить о местоположении Урист', 'Узнать, где Урист'),
        ('Bring up the death of the hunter', 'Заговорить о смерти охотника'),
        ('Поднять вопрос о смерти графиня', 'Заговорить о смерти графини'),
        ('Lay quest to retrieve Gold Flame', 'Поручить вернуть «Gold Flame»'),
        ('Lay quest to retrieve the missing artifact Светоч', 'Поручить вернуть пропавший артефакт «Светоч»'),
    ])
    print('Rumor and quest menu entries:', len(examples) + 10)


def greetings(grammar, tr):
    assert grammar[b'road_speech'](b'Hello') == enc('Здравствуйте')
    check_lines(tr[b'announcement'], [
        ('Hello', 'Здравствуйте'),
        ('Hello!', 'Здравствуйте!'),
        ('The farmer says: Hello', 'Фермер: Здравствуйте'),
        ('The hunter says: Hello, Урист!', 'Охотник: Здравствуйте, Урист!'),
        ('The farmer says: Hello.  Who are you?', PROBES[0][1]),
        ('Hey!', 'Эй!'),
        ('Salutations.', 'Приветствую.'),
        ('The bard says: Greetings', 'Бард: Приветствую'),
        ('The bard says: Salutations, Урист!', 'Бард: Приветствую, Урист!'),
        ('You say: Hey, hunter!', 'Вы: Эй, охотник!'),
        ('Greetings Урист.  It is good to see you.', 'Приветствую, Урист. Как приятно вас видеть!'),
        ('Hello, Hunter. It is good to see you.', 'Здравствуйте, Hunter. Как приятно вас видеть!'),
        ('I thought you called yourself Hunter.', 'А мне казалось, вы называли себя «Hunter».'),
        ("I'm a true hunter.", 'Я настоящий охотник.'),
        ("I'm a true queen.", 'Я настоящая королева.'),
        ('You say: Hello. Please guide me to the fortress.',
         'Вы: Здравствуйте. Прошу, проводите меня до крепости.'),
    ])
    for text in ['Hello Mountain', 'Hello Mountain.', 'Greetings Hall.', '«Hello»', 'Hunter', 'My name is Help!',
                 '«Hey! Salutations. Hello.»', 'У меня есть книга «Greetings».',
                 'Я знаю слово «Hello».', 'Они сказали «Тише. Help! Стойте».',
                 'Она читает "Путь. Hello. Горы".', 'What can you tell me about «Help!»?']:
        assert tr[b'embedded_speech'](enc(text)) == enc(text), text
    print('Greetings, protected names and quotations checked')


def jokes(tr):
    examples = [
        ('Урист: So, the hunter and the merchant...', 'Урист: Так вот, охотник и купец...'),
        ('Урист: So, the queen and a guard and an elf...', 'Урист: Так вот, королева, стражник и эльф...'),
        ('Урист: Так вот, люди-питоны and the гигантский бушмейстер...',
         'Урист: Так вот, люди-питоны и гигантский бушмейстер...'),
        ('Урист: So, the «Hello and Help» and the merchant...', 'Урист: Так вот, «Hello and Help» и купец...'),
        ('Урист: So, the Rock and Stone and the merchant...', 'Урист: Так вот, Rock and Stone и купец...'),
        ('Урист: Так вот, «Помогите! Hello. A and B» и Урист.', 'Урист: Так вот, «Помогите! Hello. A and B» и Урист.'),
        ('Урист: Так вот, они пришли в «Thunder and Lightning».', 'Урист: Так вот, они пришли в «Thunder and Lightning».'),
        ('Урист: Так вот, Урист прочёл "The hunter and the merchant".',
         'Урист: Так вот, Урист прочёл "The hunter and the merchant".'),
        ('Урист: Так вот, Rock and Stone.', 'Урист: Так вот, Rock and Stone.'),
        ('Урист: Так вот, «Help! and the hunter...', 'Урист: Так вот, «Help! and the hunter...'),
        ('Урист: So, the unknown role and the unknown subject...', 'Урист: So, the unknown role and the unknown subject...'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Jokes, quoted phrases and names with conjunctions:', len(examples))


def addressed(tr):
    examples = [
        ('The farmer says (to the merchant): Hello, merchant.',
         'Фермер (кому — купцу): Здравствуйте, купец.'),
        ('The hunter (to the merchant) says: Hello.',
         'Охотник (кому — купцу): Здравствуйте.'),
        ('The goblin shouts to you: Help!', 'Гоблин кричит (кому — вам): Помогите!'),
        ('You shout to the queen: Wait!', 'Вы кричите (кому — королеве): Стойте!'),
        ('You say to the hunter: I am a merchant.', 'Вы (кому — охотнику): Я купец.'),
        ('You say to Hunter: I am a hunter.', 'Вы (кому — Hunter): Я охотник.'),
        ('The merchant Hunter says: Hello, Урист!', 'Купец (Hunter): Здравствуйте, Урист!'),
        ('The dwarf merchant Урист says: Greetings, captain!',
         'Дварф-купец (Урист): Приветствую, капитан!'),
        ('The merchant (to the dwarf hunter Моном): Follow me!',
         'Купец (кому — дварфу-охотнику по имени Моном): Следуйте за мной!'),
        ('The soldier says: Please guide me to the priest.',
         'Солдат: Прошу, проводите меня к жрецу.'),
        ('The guide says: What can you tell me about the soldier?',
         'Проводник: Что вы можете рассказать о солдате?'),
        ('The companion says: Can you tell me where I can find the guide?',
         'Спутник: Не подскажете, где найти проводника?'),
        ('The дварф merchant Урист says: Hello.', 'Дварф-купец (Урист): Здравствуйте.'),
        ('The merchant says to the охотник: Wait!', 'Купец (кому — охотнику): Стойте!'),
        ('The фермер (к the торговец): Hello.', 'Фермер (кому — торговцу): Здравствуйте.'),
        ('The фермер says to королева Тома: Hello, queen!',
         'Фермер (кому — королеве по имени Тома): Здравствуйте, королева!'),
        ('The гоблин (to the дварф Урист): Hello.', 'Гоблин (кому — дварфу по имени Урист): Здравствуйте.'),
        ('The дварфийский ребёнок Сарвеш Итебумер says: Hello.',
         'Дварфийский ребёнок Сарвеш Итебумер: Здравствуйте.'),
        ('The dwarven child Urist says: Wait!', 'Ребёнок-дварф Urist: Стойте!'),
        ('The child Моном shouts to the elven child: Help!', 'Ребёнок Моном кричит (кому — ребёнку-эльфу): Помогите!'),
        ('The bard says: Please guide me to the goblin child.', 'Бард: Прошу, проводите меня к ребёнку-гоблину.'),
        ('Tell me about the human baby.', 'Расскажите о человеческом младенце.'),
        ('The gorlak shouts: Help!', 'Горлак кричит: Помогите!'),
    ]
    check_lines(tr[b'announcement'], examples)
    assert dec(tr[b'announcement'](enc(examples[2][0]), True)) == 'Гоблин кричит > Вам: Помогите!'
    print('Addressed lines:', len(examples))


def family(tr):
    examples = [
        ('The bard says: How are you, my sister?', 'Бард: Как поживаете, сестра моя?'),
        ('Как поживаешь, мой дочь?', 'Как поживаете, дочь моя?'),
        ('Урист: Как поживаешь, мой son?', 'Урист: Как поживаете, сын мой?'),
        ('How are you, my friend?', 'Как поживаете, мой друг?'),
        ('Hello, my good friend.', 'Здравствуйте, мой добрый друг.'),
        ('I am looking for my daughter.', 'Я ищу свою дочь.'),
        ('I am searching for my brother, and this quest is taking me to the village.',
         'Я ищу своего брата. Поиски ведут меня в деревню.'),
        ('I seek to rescue my wife.', 'Мне нужно спасти свою жену.'),
        ('We shall bring your son home safely.', 'Мы доставим вашего сына домой в целости и сохранности.'),
        ('I have obtained the treasure and am returning to my father.',
         'Мне удалось добыть сокровище. Я возвращаюсь к своему отцу.'),
        ('Please guide me to my mother.', 'Прошу, проводите меня к моей матери.'),
        ('What can you tell me about my sister?', 'Что вы можете рассказать о моей сестре?'),
        ('What can you tell me about your father?', 'Что вы можете рассказать о своём отце?'),
        ('Can you tell me where I can find my nephew?', 'Не подскажете, где найти моего племянника?'),
        ('I am on a mission from my grandmother.', 'У меня поручение от моей бабушки.'),
        ('I will return it to my aunt.', 'Я верну находку своей тёте.'),
        ('I hear that my daughter is missing.', 'Говорят, моя дочь пропала.'),
        ('I hear that your son has gone missing.', 'Говорят, ваш сын пропал.'),
        ('I hear that my grandfather has gone missing.', 'Говорят, мой дедушка пропал.'),
        ('I hear that her niece was abducted.', 'Говорят, её племянницу похитили.'),
        ('I am reunited with my father.', 'Мы с отцом снова вместе.'),
        ('Я воссоединился с Анной.', 'Я воссоединился с Анной.'),
        ('Я воссоединился с Уристом благодаря вашим усилиям.', 'Я воссоединился с Уристом благодаря вашим усилиям.'),
        ('I am together with my sister.', 'Мы с сестрой вместе.'),
        ('Урист: I am reunited with my daughter.', 'Урист: Мы с дочерью снова вместе.'),
        ('My child was expelled.', 'Моего ребёнка изгнали.'),
        ('My mother was expelled.', 'Мою мать изгнали.'),
        ('I was attacked by my own dead mother.', 'На меня напала моя покойная мать.'),
        ('I was attacked by my own dead father.', 'На меня напал мой покойный отец.'),
        ('The hunter says: Hello. I am reunited with my half-sister.',
         'Охотник: Здравствуйте. Мы со сводной сестрой снова вместе.'),
        ('Урист: Я ищу свою дочь.', 'Урист: Я ищу свою дочь.'),
        ('Урист: Я ищу Сына Горы.', 'Урист: Я ищу Сына Горы.'),
        ('Урист: «How are you, my sister?»', 'Урист: «How are you, my sister?»'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Family, speaker and addressee:', len(examples))


def rumors(tr):
    examples = [
        ('I hear that the goblin has a real mean streak.  Best keep your head down.',
         'Говорят, гоблин отличается жестоким нравом. Лучше не высовываться.'),
        ('The farmer says: I hear that the queen has a real mean streak.  Best keep your head down.',
         'Фермер: Говорят, королева отличается жестоким нравом. Лучше не высовываться.'),
        ('Я слышал, что the hunter отличается жестоким нравом.',
         'Говорят, охотник отличается жестоким нравом.'),
        ('I hear that Урист has a real mean streak.', 'Говорят, Урист отличается жестоким нравом.'),
        ('I hear that the merchant is missing.', 'Говорят, купец пропал.'),
        ('I hear that the queen has gone missing.', 'Говорят, королева пропала.'),
        ('I hear that they are missing.', 'Говорят, они пропали.'),
        ('I hear that Hunter is missing.', 'Говорят, никто не знает, где сейчас Hunter.'),
        ('I hear that the treasure is missing.', 'Говорят, сокровище пропало.'),
        ('I hear that the merchant was abducted.', 'Говорят, купца похитили.'),
        ('I hear that she has been kidnapped.', 'Говорят, её похитили.'),
        ('I hear that Урист was abducted.', 'Говорят, жертва похищения — Урист.'),
        ('I hear that the missing treasure is in the fortress.',
         'Говорят, пропавшее сокровище в крепости.'),
        ('I hear that the hunter is in Тихокирка.', 'Говорят, охотник сейчас в местности «Тихокирка».'),
        ('I hear that a group from the village left to found a new settlement.',
         'Говорят, группа из деревни отправилась основывать новое поселение.'),
        ('I hear that a group calling itself the Синие Мечи left to reclaim the ruins.',
         'Говорят, группа «Синие Мечи» отправилась отвоёвывать руины.'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Rumors:', len(examples))


def holdings(grammar, tr):
    cases = []
    for item, subject, gen, inst in [
        ('the treasure', 'сокровище', 'сокровища', 'сокровищем'),
        ('the artifact Свет Зари', 'артефакт «Свет Зари»', 'артефакта «Свет Зари»', 'артефактом «Свет Зари»'),
        ('the missing artifact', 'пропавший артефакт', 'пропавшего артефакта', 'пропавшим артефактом'),
        ('пропавшее сокровище', 'пропавшее сокровище', 'пропавшего сокровища', 'пропавшим сокровищем'),
        ('Свет Зари', '«Свет Зари»', '«Свет Зари»', '«Свет Зари»'),
    ]:
        cases.extend([
            (f'I have {item}.', f'У меня есть {subject}.'),
            (f'I do not have {item}.', f'У меня нет {gen}.'),
            (f'Урист has {item}.', f'Урист владеет {inst}.'),
            (f'I hear that Hunter does not possess {item}.', f'Говорят, Hunter не владеет {inst}.'),
        ])
        for owner, whose in [('the merchant', 'купца'), ('the queen', 'королевы'), ('she', 'неё'),
                             ('my sister', 'моей сестры'), ('дварф некромант Зон', 'дварфа-некроманта по имени Зон')]:
            for verb, label in [(' has ', 'есть ' + subject), (' does not possess ', 'нет ' + gen),
                                (' не обладает ', 'нет ' + gen)]:
                cases.append((f'{owner[0].upper() + owner[1:]}{verb}{item}.', f'У {whose} {label}.'))
                for first in ('I hear that ', 'Я слышал, что '):
                    cases.append((f'{first}{owner}{verb}{item}.', f'Говорят, у {whose} {label}.'))
    for original, who in [('the missing treasure', 'пропавшее сокровище'), ('the queen', 'королева сейчас'),
                          ('the merchant', 'купец сейчас'), ('Урист', 'Урист сейчас'), ('Hunter', 'Hunter сейчас')]:
        for place, loc in [('the forest', 'в лесу'), ('the market', 'на рынке'), ('Речное', 'в местности «Речное»')]:
            for word, neg in [('', ''), ('not ', 'не ')]:
                source = f'{original} is {word}in {place}.'
                answer = f'{who} {neg}{loc}.'
                cases.append((source[0].upper() + source[1:], answer[0].upper() + answer[1:]))
                cases.append(('I hear that ' + source, 'Говорят, ' + answer))
    cases += [
        ('The farmer says: Hello. I do not have the treasure. The merchant has the artifact.',
         'Фермер: Здравствуйте. У меня нет сокровища. У купца есть артефакт.'),
        ('I hear that the artifact Ночь is not in the tower.', 'Говорят, артефакт «Ночь» не в башне.'),
        ('Урист has the artifact Hunter.', 'Урист владеет артефактом «Hunter».'),
        ('I hear that the hunter does not possess the treasure.', 'Говорят, у охотника нет сокровища.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('Урист has already left.', 'I have a good reason.', 'My name is Hunter.',
                   'The merchant is in trouble.', 'I hear that the queen has an unknown object.',
                   '«I have the treasure.»', 'What if he has the treasure?'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Possession and location in statements and rumors:', len(cases))


def losses(grammar, tr):
    cases = []
    for person, subject, state, obj, how in [
        ('the queen', 'королева', 'мертва', 'королеву', 'мёртвой'),
        ('the king', 'король', 'мёртв', 'короля', 'мёртвым'),
        ('my mother', 'моя мать', 'мертва', 'свою мать', 'мёртвой'),
        ('my son', 'мой сын', 'мёртв', 'своего сына', 'мёртвым'),
        ('his sister', 'его сестра', 'мертва', 'его сестру', 'мёртвой'),
        ('the merchant', 'купец', 'мёртв', 'купца', 'мёртвым'),
        ('the monster', 'чудовище', 'мертво', 'чудовище', 'мёртвым'),
        ('она', 'она', 'мертва', 'её', 'мёртвой'),
        ('them', 'они', 'мертвы', 'их', 'мёртвыми'),
        ('you', 'вы', 'мертвы', 'вас', 'мёртвыми'),
    ]:
        for start in ('I found ', 'Я обнаружил '):
            cases.append((start + person + ' dead.', f'Мне довелось найти {obj} {how}.'))
        actor = {'them': 'they'}.get(person, person)
        verb = ' are dead.' if state == 'мертвы' else ' is dead.'
        for opening in ('I hear that ', 'Я слышал, что '):
            cases.append((opening + actor + verb, f'Говорят, {subject} {state}.'))
            cases.append((opening + actor + ' мёртв.', f'Говорят, {subject} {state}.'))
        cases.append((actor[:1].upper() + actor[1:] + verb, subject[:1].upper() + subject[1:] + ' ' + state + '.'))
    cases += [
        ('The bard says: Hello. I found my sister dead.', 'Бард: Здравствуйте. Мне довелось найти свою сестру мёртвой.'),
        ('I found Hunter dead.', 'Мне довелось найти тело того, кого звали Hunter.'),
        ('Я обнаружил Урист dead.', 'Мне довелось найти тело того, кого звали Урист.'),
        ('I hear that Hunter is dead.', 'Говорят, Hunter больше не с нами.'),
        ('I hear that the hunter is dead.', 'Говорят, охотник мёртв.'),
        ('My mother is dead!', 'Моя мать мертва!'),
        ('The queen says: «I found the hunter dead.»', 'Королева: «I found the hunter dead.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('I found the book dead.', 'I found «the hunter» dead.', 'I hear that the wall is dead.',
                'I found the queen alive.', 'Я обнаружил Анну в лесу.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Deaths, discoveries and news from companions:', len(cases))


def errands(tr):
    examples = [
        ('You say: I am on a mission from the queen.', 'Вы: У меня поручение от королевы.'),
        ('You say: I am on a mission from him.', 'Вы: У меня поручение от него.'),
        ('The farmer says (to the merchant): You are hereby charged to retrieve the missing treasure.',
         'Фермер (кому — купцу): Вам поручено вернуть пропавшее сокровище.'),
        ('You are hereby charged to retrieve the artifact and return it to the king.',
         'Вам поручено вернуть артефакт королю.'),
        ('I will return it to the merchant.', 'Я верну находку купцу.'),
        ('I am returning it to her.', 'Я возвращаю находку ей.'),
        ('I will return it to Урист.', 'Я верну находку тому, кого зовут Урист.'),
        ('Я верну находку the hunter.', 'Я верну находку охотнику.'),
        ('The treasure is sought by the merchant.', 'За этим сокровищем охотится купец.'),
        ('I am looking for the missing treasure.', 'Я ищу пропавшее сокровище.'),
        ('I seek to rescue the child.', 'Мне нужно спасти ребёнка.'),
        ('I seek to rescue Hunter.', 'Мне нужно спасти кое-кого по имени Hunter.'),
        ('I am searching for the hunter, and this quest is taking me to the fortress.',
         'Я ищу охотника. Поиски ведут меня в крепость.'),
        ('I have obtained the treasure and am returning to the queen.',
         'Мне удалось добыть сокровище. Я возвращаюсь к королеве.'),
        ('I have obtained the artifact and am returning to Тихокирка.',
         'Мне удалось добыть артефакт. Я возвращаюсь в местность «Тихокирка».'),
        ('I cannot give up my quest for the missing treasure.',
         'Я не могу бросить поиски пропавшего сокровища.'),
        ('The scout says: I cannot give up my quest for the hunter.',
         'Разведчик: Я не могу бросить поиски охотника.'),
        ("Join me and we'll bring the child back home!", 'Пойдёмте со мной, и мы вернём ребёнка домой!'),
        ('We shall bring her home safely.', 'Мы доставим её домой в целости и сохранности.'),
        ('You say: Will you join me?', 'Вы: Присоединитесь ко мне?'),
        ("The hunter says: I'm sorry.  I can't go with you.",
         'Охотник: Простите, но я не могу пойти с вами.'),
        ('The hunter says: I will go with you.', 'Охотник: Я пойду с вами.'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Errands and companions:', len(examples))


EXPULSION = [
    ('You must drive the bandits out of the fortress. They have been harassing the people for too long.',
     'Прогоните бандитов из крепости. Они уже слишком долго не дают людям покоя.'),
    ('The queen says: You must drive the ruffians of the Чёрный Клинок out of the forest.',
     'Королева: Прогоните из леса головорезов шайки «Чёрный Клинок».'),
    ('You must drive the skulking vermin Hunter out of our village.',
     'Прогоните из нашей деревни эту затаившуюся тварь по имени Hunter.'),
    ('You must drive the ruffians of the Rock and Stone out of our market.',
     'Прогоните с нашего рынка головорезов шайки «Rock and Stone».'),
    ('You must drive them out of Тихокирка.  Our hopes travel with you.',
     'Прогоните их из местности «Тихокирка». Мы на вас надеемся.'),
    ('The bandits have been driven from the market. The task is accomplished.',
     'Бандитов прогнали с рынка. Поручение выполнено.'),
    ('The goblins have been driven from the village.', 'Гоблинов прогнали из деревни.'),
    ('They have been driven from our city.', 'Их прогнали из нашего города.'),
    ('Урист: The queen is dead!  The task is accomplished.', 'Урист: Королева мертва! Поручение выполнено.'),
    ('The monster is dead!', 'Чудовище мертво!'),
    ('The goblin will be slain.', 'Гоблина убьют.'),
    ('Hunter is dead!', 'Hunter больше не с нами!'),
    ('You must kill the monster. Seek your foe in the forest.', 'Убейте чудовище. Ищите врага в лесу.'),
    ('You must kill the dragon.  Enjoy the hunt!', 'Убейте дракона. Удачной охоты!'),
    ('You must kill the beast Шип.', 'Убейте зверя по имени Шип.'),
    ('You must kill Hunter.', 'Убейте врага по имени Hunter.'),
    ('You must kill Охотник.', 'Убейте врага по имени Охотник.'),
    ('The goblin погибнет.', 'Гоблина убьют.'),
    ('Охотник погибнет.', 'Охотник погибнет.'),
    ('The guard says: Seek your foe in the cave.', 'Стражник: Ищите врага в пещере.'),
    ('Вам предстоит изгнать головорезы out of крепость.', 'Прогоните головорезов из крепости.'),
    ('Прогоните разбойников из Чёрный Клинок out of our деревня.',
     'Прогоните из нашей деревни головорезов шайки «Чёрный Клинок».'),
    ('Прогоните эту затаившуюся тварь по имени Гроза out of город.',
     'Прогоните из города эту затаившуюся тварь по имени Гроза.'),
    ('Бандиты изгнаны из рынок.', 'Бандитов прогнали с рынка.'),
    ('Королева мёртв! Поручение выполнено.', 'Королева мертва! Поручение выполнено.'),
    ('Урист: Вам надлежит убить гоблин. Ищите врага в лес.', 'Урист: Убейте гоблина. Ищите врага в лесу.'),
    ('Урист: «You must drive them out of our market.»', 'Урист: «You must drive them out of our market.»'),
    ('Урист: «The queen is dead!»', 'Урист: «The queen is dead!»'),
    ('Они изгнаны из города.', 'Они изгнаны из города.'),
    ('Урист: Вам надлежит убить дракона.', 'Урист: Вам надлежит убить дракона.'),
]


def wilderness(grammar, tr):
    cases = []
    for species, label in [
        ('Wolves', 'волки'), ('The wolves', 'волки'), ('Giant eagles', 'гигантские орлы'),
        ('Dragons', 'драконы'), ('Trolls', 'тролли'), ('Goblins', 'гоблины'), ('Bears', 'медведи'),
        ('гигантские орлы', 'гигантские орлы'), ('Тигры', 'тигры'), ('Львы', 'львы'),
        ('Волки', 'волки'), ('Слоны', 'слоны'), ('Крылатые чудовища', 'крылатые чудовища'),
        ('winged monsters', 'крылатые чудовища'), ('creatures of night', 'ночные создания'),
        ('hounds of night', 'гончие ночи'), ('night creatures', 'ночные существа'),
    ]:
        for predicate, expected in [
            (' roam freely out there.', 'Там свободно разгуливают '),
            (' свободно там разгуливают.', 'Там свободно разгуливают '),
            (' have been known to hunt out there.', 'Известно, что там охотятся '),
            (' , как известно, охотятся там.', 'Известно, что там охотятся '),
        ]:
            cases.append((species + predicate, expected + label + '.'))
            cases.append(('The hunter says: Hello. ' + species + predicate, 'Охотник: Здравствуйте. ' + expected + label + '.'))
    cases += [
        ("The hunter says: Wolves roam freely out there!  It's terrifying.",
         'Охотник: Там свободно разгуливают волки! Это ужасно.'),
        ('The guard says: It is rumored that the dead rise and stalk the living!',
         'Стражник: Ходят слухи, что мертвецы восстают из могил и преследуют живых!'),
        ('Savage beasts call it their home.  It is rumored that the dead rise and stalk the living!',
         'Там обитают свирепые звери. Ходят слухи, что мертвецы восстают из могил и преследуют живых!'),
        ('Урист: «Wolves roam freely out there.»', 'Урист: «Wolves roam freely out there.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('Wolves of Stone roam freely out there.', 'Камни roam freely out there.',
                'The wolf roam freely out there.', '«The wolves» roam freely out there.',
                'It is rumored that the dead sleep!'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Local wildlife and rumors of the dead:', len(cases))


def beasts(grammar, tr):
    cases = []
    for actor, whom, with_whom in [
        ('it', 'ним', 'с ним'), ('her', 'ней', 'с ней'), ('him', 'ним', 'с ним'),
        ('them', 'ними', 'с ними'), ('me', 'мной', 'со мной'), ('the dragon', 'драконом', 'с драконом'),
        ('the creature', 'существом', 'с существом'), ('the monster', 'чудовищем', 'с чудовищем'),
        ('the night creature', 'ночным существом', 'с ночным существом'),
        ('ночное существо', 'ночным существом', 'с ночным существом'),
        ('the dwarf necromancer', 'дварфом-некромантом', 'с дварфом-некромантом'),
        ('Hunter', 'существом по имени Hunter', 'с существом по имени Hunter'),
        ('Урист', 'существом по имени Урист', 'с существом по имени Урист'),
    ]:
        for verb in ('Seek this place if you hunt ', 'Ищи это место,  если охотишься '):
            cases.append((verb + actor + '.', f'Если охотитесь за {whom}, ищите это место.'))
        for verb in ('Seek this place if you wish to confront ', 'Ищи это место, если хочешь конфликта '):
            cases.append((verb + actor + '.', f'Если хотите сразиться {with_whom}, ищите это место.'))
    for actor, who in [('the dragon', 'Дракон'), ('она', 'Она'), ('it', 'Оно'), ('the creature', 'Существо'),
                       ('the hunter', 'Охотник'), ('Hunter', 'Hunter'), ('Урист', 'Урист')]:
        for beginning in ('', 'Body corrupted beyond reckoning, '):
            for ending in (' assumes a beastly form to terrorize us.', ' принимает звериный облик, чтобы держать нас в страхе.'):
                prefix = 'Тело изуродовано до неузнаваемости. ' if beginning else ''
                cases.append((beginning + actor + ending, prefix + who + ' принимает звериный облик, чтобы держать нас в страхе.'))
    for actor, name in [('the dragon', 'дракон'), ('the goblin', 'гоблин'), ('the night creature', 'ночное существо'),
                        ('the hunter', 'охотник'), ('Hunter', 'Hunter'), ('Урист', 'Урист')]:
        for opening in ('The creature is ', 'Существо '):
            answer = f'Это {name}.' if name.endswith('существо') else f'Это существо — {name}.'
            cases.append((opening + actor + '.', answer))
        for opening in ('This insidious evil is ', 'Это коварное зло '):
            cases.append((opening + actor + '.', f'Это коварное зло — {name}.'))
    cases += [
        ('The creature is in the forest.', 'Существо сейчас в лесу.'),
        ('This insidious evil is in the tower.', 'Это коварное зло таится в башне.'),
        ('The merchant says: The creature is the dragon. Seek this place if you hunt it.',
         'Купец: Это существо — дракон. Если охотитесь за ним, ищите это место.'),
        ('The creature is Урист.  Body corrupted beyond reckoning, he assumes a beastly form to terrorize us.',
         'Это существо — Урист. Тело изуродовано до неузнаваемости. Он принимает звериный облик, чтобы держать нас в страхе.'),
        ('The creature is a night creature. Seek this place if you wish to confront it.',
         'Это ночное существо. Если хотите сразиться с ним, ищите это место.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for who, verb in [('it', 'Оно принимает'), ('he', 'Он принимает'), ('they', 'Они принимают'),
                      ('the queen', 'Королева принимает'), ('Урист', 'Урист принимает')]:
        action = 'assume' if who == 'they' else 'assumes'
        source = f'Body corrupted beyond reckoning, {who} {action} a beastly form to terrorize us.'
        answer = dec(grammar[b'road_speech'](enc(source), True) or b'')
        assert answer == f'Тело не узнать. {verb} звериный облик, чтобы пугать нас.', (source, answer)
        assert len(answer) <= 78
    for unknown in ('Seek this place if you hunt strange enemies.', 'The creature is slowing down.',
                    'The creature is «Help!».', '«Seek this place if you hunt it.»', 'Существо сейчас в лесу.'):
        assert grammar[b'road_speech'](enc(unknown)) is None, unknown
    print('Hunts, transformations and confrontation:', len(cases))


def expulsion(grammar, tr):
    check_lines(tr[b'announcement'], EXPULSION)
    for unknown in ('You must drive a cart out of here.', 'The word "dead" is dead!',
                    'You must drive them out of the blue.', 'You must kill time.',
                    'The queen is dead! Or is she?', 'Seek your foe in the unknown.'):
        assert not grammar[b'road_speech'](enc(unknown)), unknown
    print('Expulsion, enemies and quest results:', len(EXPULSION))


def hunt(tr):
    # L10324..L10343. DF can translate the description and final clause
    # independently, leaving the demonstrative in English.
    cases = []
    for desc, title in [
        ('ferocious unnatural beast', 'Эта свирепая сверхъестественная тварь'),
        ('ferocious wild animal', 'Это свирепое дикое животное'),
        ('beast from the wilds', 'Это чудовище из диких мест'),
        ('creeping thing', 'Эта ползучая тварь'),
        ('beast from underground', 'Это чудовище из подземелий'),
        ('savage beast', 'Это дикое чудовище'),
        ('terrifying wilderness monster', 'Этот ужасный монстр из диких мест'),
        ('evil being', 'Это злобное существо'),
        ('night creature', 'Это ночное существо'),
        ('vile monster from the bowels of the earth', 'Это гнусное чудовище из недр земли'),
        ('terror from the evil depths', 'Этот ужас из мрачных глубин'),
        ('cursed demon', 'Этот проклятый демон'),
        ('ancient force of nature', 'Эта древняя сила природы'),
        ('horrible beast', 'Это ужасное чудовище'),
        ('fearsome beast', 'Это грозное чудовище'),
        ('great beast', 'Это огромное чудовище'),
    ]:
        en = ' threatens our people with its very presence.'
        ru = ' одним своим присутствием угрожает нашему народу.'
        for noun in (desc, title.split(' ', 1)[1]):
            for ending in (en, ru):
                cases.append(('This ' + noun + ending, title + ru))
    cases += [
        ('You must kill the dragon. This great beast threatens our people with its very presence. Enjoy the hunt!',
         'Убейте дракона. Это огромное чудовище одним своим присутствием угрожает нашему народу. Удачной охоты!'),
        ('Урист: This «Hunter» threatens our people with its very presence.',
         'Урист: This «Hunter» threatens our people with its very presence.'),
        ('Урист: "This cursed demon threatens our people with its very presence."',
         'Урист: "This cursed demon threatens our people with its very presence."'),
    ]
    check_lines(tr[b'announcement'], cases)
    print('Descriptions in hunting quests:', len(cases))


TREASURES = [
    ('The queen says: Thank you for returning this treasure to the hunter.',
     'Королева: Спасибо, что вернули сокровище охотнику.'),
    ('Thank you for returning this treasure to my sister.', 'Спасибо, что вернули сокровище моей сестре.'),
    ('Thank you for returning this treasure to your mother.', 'Спасибо, что вернули сокровище своей матери.'),
    ('Thank you for returning this primordial remnant to the queen.',
     'Спасибо, что вернули эту реликвию времён сотворения мира королеве.'),
    ('Спасибо, что вернули сокровище мой отец.', 'Спасибо, что вернули сокровище моему отцу.'),
    ('Спасибо, что вернули эти древние останки королева.', 'Спасибо, что вернули эту реликвию времён сотворения мира королеве.'),
    ('Thank you for returning this treasure to him.', 'Спасибо, что вернули сокровище ему.'),
    ('Thank you for returning this treasure to the village.', 'Спасибо, что вернули сокровище в деревню.'),
    ('Rock and Stone is a personal treasure, and I will not part with it.',
     '«Rock and Stone» — моё личное сокровище. Я с ним не расстанусь.'),
    ('The artifact Сияние is a family heirloom, and I will not part with it.',
     'Артефакт «Сияние» — семейная реликвия. Я с ней не расстанусь.'),
    ('The merchant says: Песня Дождя is a treasure of the queen.',
     'Купец: «Песня Дождя» — сокровище королевы.'),
    ('Слава Холмов — сокровище купец.', '«Слава Холмов» — сокровище купца.'),
    ('Камень Утра is a treasure of the fortress.', '«Камень Утра» — сокровище крепости.'),
    ('Камень Утра is a treasure of my family.', '«Камень Утра» — сокровище моей семьи.'),
    ('The merchant says: «Help!» is a great treasure. We respect that this is no mere trade.',
     'Купец: «Help!» — настоящее сокровище. Мы понимаем, что это не просто сделка.'),
    ('I give to you this fine beast, Снежок.', 'Дарю вам этого славного зверя по имени Снежок.'),
    ('I deign to favor you with my little pretty, Снежок.', 'Так и быть, дарую вам мою прелесть по имени Снежок.'),
    ('Так и быть, дарую тебе мою прелесть по имени Звезда.', 'Так и быть, дарую вам мою прелесть по имени Звезда.'),
    ('The bard says: «Thank you for returning this treasure to the queen.»',
     'Бард: «Thank you for returning this treasure to the queen.»'),
    ('Урист: Сокровище — сокровище Анны.', 'Урист: Сокровище — сокровище Анны.'),
]


def exchanges_of_goods(grammar, tr):
    cases, labels = [], []
    for item, nominative, accusative in [
        ('an iron crown', 'железная корона', 'железную корону'),
        ('железная корона', 'железная корона', 'железную корону'),
        ('the bronze mace', 'бронзовая булава', 'бронзовую булаву'),
        ('a book', 'книга', 'книгу'), ('steel armor', 'стальные доспехи', 'стальные доспехи'),
        ('the iron short sword', 'железный короткий меч', 'железный короткий меч'),
        ('the treasure', 'сокровище', 'сокровище'),
        ('the missing artifact Сияние', 'пропавший артефакт «Сияние»', 'пропавший артефакт «Сияние»'),
        ("the object I can't remember", 'забытая мной вещь', 'забытую мной вещь'),
        ('предмет, который я не помню', 'забытая мной вещь', 'забытую мной вещь'),
        ('the sword named "Help!"', 'меч "Help!"', 'меч "Help!"'),
        ('меч «Help!»', 'меч «Help!»', 'меч «Help!»'),
    ]:
        for begin in ('Drop ', 'Выбросить '):
            for end in ('!', ' or suffer the consequences.', ' , иначе пеняйте на себя.'):
                tail = end if end == '!' else ', иначе пеняйте на себя.'
                cases.append(('The guard shouts: ' + begin + item + end, 'Стражник кричит: Бросьте ' + accusative + tail))
        for begin in ('Where is ', 'Где находится '):
            cases.append((begin + item + '?', 'Где ' + nominative + '?'))
        for begin in ("Perhaps you'd be willing to trade ", 'Может, согласитесь обменять '):
            cases.append((begin + item + '?', 'Не согласитесь обменять ' + accusative + '?'))
            cases.append((begin + item + ' for a silver crown?', 'Не согласитесь обменять ' + accusative + ' на серебряную корону?'))
        for start in ('Fortune has favored you, and ', 'Удача вам улыбнулась, и '):
            for finish in (' is yours. Please consider my offer.', ' в вашем распоряжении. Прошу, обдумайте моё предложение.'):
                raw = start + item + finish
                result = 'Вам улыбнулась удача, и теперь у вас ' + nominative + '. Прошу, обдумайте моё предложение.'
                cases.append(('Урист: Hello. ' + raw, 'Урист: Здравствуйте. ' + result))
                short = 'Вам повезло! У вас ' + nominative + '. Обдумайте моё предложение.'
                assert grammar[b'road_speech'](enc(raw), True) == enc(short), raw
        for lead in ('Demand that the listener drop ', 'Потребовать, чтобы собеседник выбросил '):
            labels.append((88, lead + item, 'Потребовать, чтобы собеседник бросил ' + accusative))
        for lead in ('Suggest that the listener trade ', 'Предложить обмен '):
            labels.append((94, lead + item, 'Предложить собеседнику обменять ' + accusative))
    cases.extend([
        ('The bandit shouts: Drop your weapon!', 'Разбойник кричит: Бросьте своё оружие!'),
        ('Drop your iron crown!', 'Бросьте свою железную корону!'),
        ('Drop the iron sword or suffer the consequences.', 'Бросьте железный меч, иначе пеняйте на себя.'),
        ('Where is the hunter?', 'Где охотник?'), ('Where is Hunter?', 'Где Hunter?'),
        ('Where is the fortress?', 'Где крепость?'), ('Where is she?', 'Где она?'),
        ('The guard shouts: You must yield! Drop the shield!', 'Стражник кричит: Вы должны сдаться! Бросьте щит!'),
        ('Урист: «Drop the iron crown!»', 'Урист: «Drop the iron crown!»'),
        ('Урист: Где меч «Help!»?', 'Урист: Где меч «Help!»?'),
        ("Perhaps you'd be willing to trade the book named \"A Gift for You\"?",
         'Не согласитесь обменять книгу "A Gift for You"?'),
    ])
    labels.extend([
        (94, 'Suggest that the listener trade the sword for a book', 'Предложить собеседнику обменять меч на книгу'),
        (88, 'Demand that the listener yield', 'Потребовать, чтобы собеседник сдался'),
        (88, 'Потребовать, чтобы собеседник сдал', 'Потребовать, чтобы собеседник сдался'),
        (88, 'Demand that the listener drop your weapon', 'Потребовать, чтобы собеседник бросил своё оружие'),
    ])
    check_lines(tr[b'announcement'], cases)
    check_topics(grammar, tr, labels)
    for raw in ('Drop the queen!', 'Drop this subject!', 'Выбросить о нём!', 'Drop «Help!»!',
                "Perhaps you'd be willing to trade stories?", 'Where is the unknown visitor?',
                'Fortune has favored you, and the unknown word is yours. Please consider my offer.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    for raw in ('Suggest that the listener trade a book for the queen', 'Demand that the listener drop the subject'):
        assert grammar[b'route_topic'](enc(raw)) is None, raw
    print('Trade, item searches and demands:', len(cases), 'lines,', len(labels), 'labels, 48 compact variants')


def treasures(grammar, tr):
    examples = TREASURES + [
        ('Thank you for returning this treasure to the right owner.',
         'Спасибо, что вернули сокровище законному владельцу.'),
        ('You are hereby charged to retrieve the treasure and return it to my father.',
         'Вам поручено вернуть сокровище моему отцу.'),
        ('You are hereby charged to retrieve the treasure and return it to your father.',
         'Вам поручено вернуть сокровище своему отцу.'),
        ('I will return it to my sister.', 'Я верну находку своей сестре.'),
        ('I will return it to your sister.', 'Я верну находку вашей сестре.'),
        ('I am returning it to the fortress.', 'Я возвращаю находку в крепость.'),
        ("Join me and we'll bring my daughter back home!", 'Пойдёмте со мной, и мы вернём мою дочь домой!'),
        ('We shall bring my child home safely.', 'Мы доставим моего ребёнка домой в целости и сохранности.'),
        ('We shall bring your son home safely.', 'Мы доставим вашего сына домой в целости и сохранности.'),
        ('We shall bring our child home safely.', 'Мы доставим своего ребёнка домой в целости и сохранности.'),
        ('I seek to rescue my daughter.', 'Мне нужно спасти свою дочь.'),
    ]
    check_lines(tr[b'announcement'], examples)
    for unknown in ('I give to you this fine beast, no matter what.', 'This is a treasure of uncertain origin.',
                    'A random family heirloom.'):
        assert not grammar[b'road_speech'](enc(unknown)), unknown
    print('Treasure owners, rescued relatives, gifts and rewards:', len(examples))


def journeys(tr):
    examples = [
        ("I'm going to the village in search of work.", 'Я иду в деревню в поисках работы.'),
        ("I'm traveling to Тихокирка in search of adventure.",
         'Я направляюсь в местность «Тихокирка» в поисках приключений.'),
        ("I'm preparing to travel to the fortress to start a new life.",
         'Я собираюсь отправиться в крепость, чтобы начать новую жизнь.'),
        ("I'm traveling to the market in search of excitement.", 'Я направляюсь на рынок в поисках острых ощущений.'),
        ("I'm going to the forest in search of a thrilling adventure.",
         'Я иду в лес в поисках захватывающих приключений.'),
        ("I'm returning to my home in the village.", 'Я возвращаюсь домой, в деревню.'),
        ("I'm traveling to the city to take up my position.", 'Я направляюсь в город, чтобы вступить в должность.'),
        ("I'm going to the village to move into my new home with my husband.",
         'Я иду в деревню, чтобы поселиться в новом доме вместе с мужем.'),
        ("I'm going to the city to move into my new home with my wife.",
         'Я иду в город, чтобы поселиться в новом доме вместе с женой.'),
        ("I'm going to the village to move into my new home with my spouse.",
         'Я иду в деревню, чтобы поселиться в новом доме вместе с супругом.'),
        ("The hunter says: I'm going to the town in search of work.  Perhaps I'll finally make my fortune!",
         'Охотник: Я иду в город в поисках работы. Может, наконец разбогатею!'),
        ('I started my pilgrimage in the city.', 'Моё паломничество началось в городе.'),
        ('Я направляюсь в рынок в поисках работы.', 'Я направляюсь на рынок в поисках работы.'),
        ('Я собираюсь отправиться в деревня , чтобы начать новую жизнь.',
         'Я собираюсь отправиться в деревню, чтобы начать новую жизнь.'),
        ('Я иду в город , чтобы поселиться в новом доме вместе с мой жена.',
         'Я иду в город, чтобы поселиться в новом доме вместе с женой.'),
        ('Моё паломничество началось в крепость.', 'Моё паломничество началось в крепости.'),
        ('The bard says: I have rescued my daughter.', 'Бард: Мне удалось спасти свою дочь.'),
        ('I have rescued the child and am returning to the village.',
         'Мне удалось спасти ребёнка. Я возвращаюсь в деревню.'),
        ('Мне удалось спасти ребёнок и возвращаюсь в крепость.',
         'Мне удалось спасти ребёнка. Я возвращаюсь в крепость.'),
        ('The guard says: I have rescued her.', 'Стражник: Мне удалось спасти её.'),
        ('Урист: Я иду в Москву.', 'Урист: Я иду в Москву.'),
        ('Я иду в деревню в поисках работы.', 'Я иду в деревню в поисках работы.'),
        ('The bard says: "I started my pilgrimage in the city."', 'Бард: "I started my pilgrimage in the city."'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Journeys and returning home:', len(examples))


VISITORS = [
    ('The merchant is well-traveled and would probably have that information.',
     'Купец много путешествует и, вероятно, знает ответ.'),
    ('However, the hunter is well-traveled and would probably have that information.',
     'Впрочем, охотник много путешествует и, вероятно, знает ответ.'),
    ('The bard says: However, the queen много путешествует и наверняка знает ответ.',
     'Бард: Впрочем, королева много путешествует и, вероятно, знает ответ.'),
    ('The scout says: Впрочем, the merchant много путешествует и наверняка знает ответ.',
     'Разведчик: Впрочем, купец много путешествует и, вероятно, знает ответ.'),
    ('Hunter is well-traveled and would probably have that information.',
     'Hunter много путешествует и, вероятно, знает ответ.'),
    ('Урист: The queen is dead.', 'Урист: Королева мертва.'),
    ('He is dead.', 'Он мёртв.'),
    ('The bard says: I visited the temple to view the artifact.',
     'Бард: Мне довелось побывать в храме, чтобы увидеть артефакт.'),
    ('I visited the village , чтобы увидеть артефакт Серебряная Луна.',
     'Мне довелось побывать в деревне, чтобы увидеть артефакт «Серебряная Луна».'),
    ('I visited Тихокирка to view the treasure.',
     'Мне довелось побывать в местности «Тихокирка», чтобы увидеть сокровище.'),
    ('The scholar says: You are welcome at the library.  Please be respectful of the materials.',
     'Учёный: Добро пожаловать в библиотеку. Бережно обращайтесь с материалами.'),
    ('You are welcome at the market. What can I do for you?', 'Добро пожаловать на рынок. Чем могу помочь?'),
    ('The bard says: You are welcome at the Rock and Stone. What can I do for you?',
     'Бард: Добро пожаловать в «Rock and Stone». Чем могу помочь?'),
    ('Добро пожаловать в библиотека. Пожалуйста, обращайтесь с материалами бережно.',
     'Добро пожаловать в библиотеку. Пожалуйста, обращайтесь с материалами бережно.'),
    ('Добро пожаловать в рынок. Чем могу помочь?', 'Добро пожаловать на рынок. Чем могу помочь?'),
    ('Урист: Добро пожаловать в Москву.', 'Урист: Добро пожаловать в Москву.'),
    ("I've decided. Let's call our troupe the Rock and Stone.", 'Решено! Назовём нашу труппу «Rock and Stone».'),
    ('Решено! Назовём нашу труппу Синие Холмы.', 'Решено! Назовём нашу труппу «Синие Холмы».'),
    ('Бард: Решено! Назовём нашу труппу «Help!».', 'Бард: Решено! Назовём нашу труппу «Help!».'),
    ("The bard says: Hello. I've decided. Let's call our troupe the Silver Bell.",
     'Бард: Здравствуйте. Решено! Назовём нашу труппу «Silver Bell».'),
    ('Урист: «You are welcome at the library. What can I do for you?»',
     'Урист: «You are welcome at the library. What can I do for you?»'),
]


def visitors(grammar, tr):
    check_lines(tr[b'announcement'], VISITORS)
    for unknown in ('I visited once.', 'You are welcome at a later time.',
                    'However, the text is well-traveled and would probably have that information.',
                    "I've decided. Let's call our troupe whatever you like."):
        assert not grammar[b'road_speech'](enc(unknown)), unknown
    print('Local advice, visitors and troupe names:', len(VISITORS))


MARKETS = [
    ('The people of Тихокирка go to the town to trade.', 'Жители поселения «Тихокирка» ездят торговать в город.'),
    ('The people of the village go to the market to trade.', 'Жители деревни ездят торговать на рынок.'),
    ('Жители деревня ездят в рынок торговать.', 'Жители деревни ездят торговать на рынок.'),
    ('The people of the village go to Город Мостов to trade.',
     'Жители деревни ездят торговать в поселение «Город Мостов».'),
    ('The people of the village Заря go to the city Снег to trade.',
     'Жители деревни «Заря» ездят торговать в город «Снег».'),
    ('The village Заря engages in trade with the settlement.', 'Деревня «Заря» торгует с поселением.'),
    ('Деревня Заря торгует с крепость.', 'Деревня «Заря» торгует с крепостью.'),
    ('The village Заря engages in trade with Город Мостов.',
     'Деревня «Заря» торгует с поселением «Город Мостов».'),
    ('The village Rock and Stone engages in trade with the city Дым.',
     'Деревня «Rock and Stone» торгует с городом «Дым».'),
    ('The village Тихокирка is the only other settlement to utilize the market here.',
     'Из других поселений на здешнем рынке торгует только деревня «Тихокирка».'),
    ('The village Заря is the only other settlement to utilize the market there.',
     'Из других поселений на том рынке торгует только деревня «Заря».'),
    ('Деревня Заря — единственное из оставшихся поселений, которое торгует на том рынке.',
     'Из других поселений на том рынке торгует только деревня «Заря».'),
    ('The villages Заря and Снег utilize the market here.',
     'Деревни «Заря» и «Снег» торгуют на здешнем рынке.'),
    ('The villages Заря, Дым and the Снег also utilize the market there.',
     'Деревни «Заря», «Дым» и «Снег» тоже торгуют на том рынке.'),
    ('Деревни Заря and Снег торгуют на здешнем рынке.', 'Деревни «Заря» и «Снег» торгуют на здешнем рынке.'),
    ('The villages «Rock and Stone» and Заря utilize the market here.',
     'Деревни «Rock and Stone» и «Заря» торгуют на здешнем рынке.'),
    ('The villages "Fire, Wind and Stone", Заря, and Луна utilize the market here.',
     'Деревни «Fire, Wind and Stone», «Заря» и «Луна» торгуют на здешнем рынке.'),
    ('There are two villages which utilize the market here.  The largest of these is Тихокирка.',
     'На здешнем рынке торгуют 2 деревни. Крупнее всех — «Тихокирка».'),
    ('There are eleven деревень торгуют на здешнем рынке.', 'На здешнем рынке торгуют 11 деревень.'),
    ('There are 21 other villages which utilize the market there.', 'На том рынке торгует ещё 21 деревня.'),
    ('Урист: There are twelve других деревень торгуют на том рынке.', 'Урист: На том рынке торгуют ещё 12 деревень.'),
    ('The city trades directly with no fewer than twenty-two other major settlements.',
     'Город напрямую торгует как минимум с 22 другими крупными поселениями.'),
    ('Тихокирка ведёт прямую торговлю по меньшей мере с twenty-one других крупных поселений.',
     'Поселение «Тихокирка» напрямую торгует как минимум с 21 другим крупным поселением.'),
    ('Урист: «There are eleven villages which utilize the market here.»',
     'Урист: «There are eleven villages which utilize the market here.»'),
    ('Жители города ездят в Москву торговать.', 'Жители города ездят в Москву торговать.'),
    ('Деревня торгует с городом.', 'Деревня торгует с городом.'),
]


def lodging(grammar, tr):
    cases = []
    for room, label in [('a free room', 'бесплатная комната'), ('free rooms', 'бесплатные комнаты'),
                        ('свободная комната', 'бесплатная комната'), ('свободные комнаты', 'бесплатные комнаты')]:
        for suffix in ('', '  Let me know and you can stay as long as you like.',
                       '  Обратитесь ко мне, если захотите остаться еще на какое-то время.'):
            answer = 'У нас есть ' + label + '.' + (' Только дайте знать, и можете оставаться сколько угодно.' if suffix else '')
            cases.append(('We have ' + room + '.' + suffix, answer))
    for room, label in [('a room', 'комнату'), ('комнату', 'комнату'), ('rooms', 'комнаты'), ('комнаты', 'комнаты')]:
        for prefix in ('We rent out ', 'Мы сдаём '):
            for money, price in [('1 coin', '1 монета'), ('one coin', '1 монета'), ('2 coins', '2 монеты'),
                                 ('five coins', '5 монет'), ('10 coins', '10 монет'), ('11 coins', '11 монет'),
                                 ('14 coins', '14 монет'), ('21 coins', '21 монета'), ('22 coins', '22 монеты'),
                                 ('100', '100'), ('120\x0f', '120\x0f'), ('1101 coins', '1101 монета')]:
                for ending in (' a night.', ' за ночь.'):
                    cases.append((prefix + room + ' for ' + money + ending,
                                  f'Мы сдаём {label}. Цена за ночь — {price}.'))
    cases += [
        ('The innkeeper says: Hello. We rent out rooms for 12 coins a night.  Let me know and you can stay as long as you like.',
         'Трактирщик: Здравствуйте. Мы сдаём комнаты. Цена за ночь — 12 монет. Только дайте знать, и можете оставаться сколько угодно.'),
        ('Мы сдаём комнату за 3 монеты за ночь.', 'Мы сдаём комнату. Цена за ночь — 3 монеты.'),
        ('We rent out rooms for 18 a night.  Обратитесь ко мне, если захотите остаться еще на какое-то время.',
         'Мы сдаём комнаты. Цена за ночь — 18. Только дайте знать, и можете оставаться сколько угодно.'),
        ('We rent out rooms.', 'Мы сдаём комнаты.'),
        ('We have a free room. Your room is in the tower.', 'У нас есть бесплатная комната. Ваша комната в башне.'),
        ("I'd like my room for another night.", 'Можно остаться в этой комнате ещё на ночь?'),
        ("You'll have the room for another day.  I'm glad you're enjoying your stay.",
         'Комната за вами ещё на день. Приятно, что вам у нас нравится.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('We rent out carts.', 'We rent out rooms for several a night.', 'We rent out a room for two days.',
                   'We have more rooms on order.', '«We have a free room.»', 'Цена за ночь — 2 монеты.'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Lodging, duration, prices and currency characters:', len(cases))


def venues(grammar, tr):
    cases = []
    for en, native, noun in [('There is a library there', 'Там есть библиотека', 'библиотека'),
                             ('There is a temple', 'Там есть храм', 'храм'),
                             ('There is a tavern there', 'Там есть таверна', 'таверна'),
                             ('There is a great keep there', 'Там есть большая башня', 'большая крепость'),
                             ('There is a tomb', 'Там есть гробница', 'гробница')]:
        for start in (en, native):
            for link in (' named ', ' названный '):
                for title, name in [('Свет Холмов', 'Свет Холмов'), ('the Sun and Moon', 'Sun and Moon'),
                                    ('«Help!»', 'Help!')]:
                    tail = ' there.' if start == 'There is a temple' else '.'
                    cases.append((start + link + title + tail, f'Там есть {noun} «{name}».'))
    for src, name in [('Утёс', 'Утёс'), ('the Sun and Moon', 'Sun and Moon'), ('Лесной Дол', 'Лесной Дол')]:
        for head in ('The surrounding area is called ', 'Близлежащий район называется '):
            cases.append((head + src + '.', f'Эта местность называется «{name}».'))
        for head in ("I've heard of a place called ", 'Я слышал о месте, называемом '):
            for note in ('[You receive a detailed description.]', '[Вы получаете подробное описание.]'):
                cases.append((head + src + '.  ' + note,
                              f'Мне доводилось слышать о месте под названием «{name}». [Вы получаете подробное описание.]'))
    for intro in ('There is a tomb', 'Там есть гробница'):
        for link in (' housing ', ' жилища '):
            for person, who in [('the queen', 'королева'), ('охотник', 'охотник'), ('Hunter', 'Hunter'), ('Урист', 'Урист')]:
                cases.append((intro + link + person + '.', f'В здешней гробнице покоится {who}.'))
    cases += [
        ('The dungeon is there.', 'Там есть подземелье.'),
        ('A dark tower is there.', 'Там есть тёмная башня.'),
        ('Подземелье есть.', 'Там есть подземелье.'),
        ('The queen is there.', 'Королева сейчас там.'),
        ('Hunter is there.', 'Hunter сейчас там.'),
        ('There is a temple there.', 'Там есть храм.'),
        ('There is a library there.', 'Там есть библиотека.'),
        ('There is a great keep there.', 'Там есть большая крепость.'),
        ('There is a tomb housing the artifact Слава there.', 'В здешней гробнице хранится артефакт «Слава».'),
        ('The bard says: Hello. There is a temple named the Stone there.', 'Бард: Здравствуйте. Там есть храм «Stone».'),
        ('Урист: Там есть таверна «Help!».', 'Урист: Там есть таверна «Help!».'),
        ('Там есть большая башня.', 'Там есть большая башня.'),
        ('Я слышал о месте, называемом в старой книге.', 'Я слышал о месте, называемом в старой книге.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('The surrounding area is called a place.', 'There is a temple named a phrase there.',
                'There is a tavern there for everyone.', 'The end of the sentence is there.',
                'There is a tomb housing a sentence.', 'У меня всё есть.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Landmarks, named venues, tombs and descriptions:', len(cases))


def buildings(grammar, tr):
    labels, cases = [], []
    locations = [
        ('a dark tower', 'тёмная башня', 'тёмной башни', 'в тёмной башне'),
        ('the dungeon', 'подземелье', 'подземелья', 'в подземелье'),
        ('the tomb', 'гробница', 'гробницы', 'в гробнице'),
        ('the catacombs', 'катакомбы', 'катакомб', 'в катакомбах'),
        ('the sewers', 'канализация', 'канализации', 'в канализации'),
        ('the guildhall', 'зал гильдии', 'зала гильдии', 'в зале гильдии'),
        ('the hospital', 'госпиталь', 'госпиталя', 'в госпитале'),
        ('the dormitory', 'общежитие', 'общежития', 'в общежитии'),
        ('the counting house', 'счётный двор', 'счётного двора', 'на счётном дворе'),
        ('the treasury', 'сокровищница', 'сокровищницы', 'в сокровищнице'),
        ('the throne room', 'тронный зал', 'тронного зала', 'в тронном зале'),
        ('the establishment', 'заведение', 'заведения', 'в заведении'),
        ('a great keep', 'большая крепость', 'большой крепости', 'в большой крепости'),
        ('the tavern', 'таверна', 'таверны', 'в таверне'),
    ]
    for en, ru, destination, place in locations:
        for name in (en, ru):
            for start in ('We are in ', 'Мы в '):
                cases.append((start + name + '.', f'Мы сейчас {place}.'))
            for start in ('Search first in ', 'Сначала поищи в '):
                cases.append((start + name + '.', f'Сначала поищите {place}.'))
            cases += [(f'I hear that the queen is in {name}.', f'Говорят, королева сейчас {place}.'),
                      (f'Can you tell me the way to {name}?', f'Подскажете, как добраться до {destination}?')]
            labels.append((77, 'Ask for directions to ' + name, f'Как добраться до {destination}?'))
    for src, native, where in [
        ('this spire', 'эта вершина', 'на этой вершине'),
        ('these catacombs', 'эти катакомбы', 'в этих катакомбах'),
        ('this tomb', 'эта гробница', 'в этой гробнице'),
        ('this market', 'этот рынок', 'на этом рынке'),
        ('these sewers', 'эта канализация', 'в этой канализации'),
        ('this dungeon', 'эта темница', 'в этой темнице'),
        ('this library', 'эта библиотека', 'в этой библиотеке'),
        ('this temple', 'этот храм', 'в этом храме'),
        ('this tower', 'эта башня', 'в этой башне'),
        ('this establishment', 'это заведение', 'в этом заведении'),
        ('this guildhall', 'этот зал гильдии', 'в этом зале гильдии'),
        ('this hospital', 'этот госпиталь', 'в этом госпитале'),
        ('this keep', 'эта крепость', 'в этой крепости'),
        ('this hall', 'этот зал', 'в этом зале'),
        ('this counting house', 'этот счётный двор', 'на этом счётном дворе'),
    ]:
        for name in (src, native):
            cases += [('We are in ' + name + '.', 'Мы сейчас ' + where + '.'),
                      ('Сначала поищи в ' + name + '.', 'Сначала поищите ' + where + '.'),
                      ('Your room is somewhere in ' + name + '.', 'Ваша комната где-то ' + where + '.'),
                      ('Ваша комната — где-то in ' + name + '.', 'Ваша комната где-то ' + where + '.')]
    cases += [
        ('Сначала поищи в сокровище.', 'Сначала поищите в сокровищнице.'),
        ('The guard says: Search first in the dark tower.', 'Стражник: Сначала поищите в тёмной башне.'),
        ('We are in Лесной Дол.', 'Мы сейчас в местности «Лесной Дол».'),
        ('Your room is in this establishment.', 'Ваша комната в этом заведении.'),
        ('Your room is somewhere.', 'Ваша комната где-то здесь.'),
        ('I am looking for the treasure.', 'Я ищу сокровище.'),
        ('Я ищу сокровище.', 'Я ищу сокровище.'),
        ('Мы в лесу.', 'Мы в лесу.'),
        ('Мы в Уральских горах.', 'Мы в Уральских горах.'),
    ]
    check_lines(tr[b'announcement'], cases)
    check_topics(grammar, tr, labels)
    for raw in ('We are in trouble.', 'We are in love.', 'Your room is empty.', 'Search first in «the dungeon».',
                'Сначала поищи в своей сумке.', 'Your room is somewhere in this unknown place.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Buildings, first searches and room directions:', len(cases), 'lines,', len(labels), 'labels')


def markets(grammar, tr):
    examples = MARKETS.copy()
    for raw, number, noun in [('two', 2, 'деревни'), ('four', 4, 'деревни'), ('five', 5, 'деревень'),
                              ('eleven', 11, 'деревень'), ('14', 14, 'деревень'), ('twenty-one', 21, 'деревня'),
                              ('twenty-two', 22, 'деревни'), ('101', 101, 'деревня'), ('111', 111, 'деревень')]:
        verb = 'торгует' if noun == 'деревня' else 'торгуют'
        other = 'другим крупным поселением' if noun == 'деревня' else 'другими крупными поселениями'
        examples.extend([
            (f'There are {raw} villages which utilize the market here.',
             f'На здешнем рынке {verb} {number} {noun}.'),
            (f'There are {raw} other villages which utilize the market there.',
             f'На том рынке {verb} ещё {number} {noun}.'),
            (f'The town trades directly with no fewer than {raw} other major settlements.',
             f'Город напрямую торгует как минимум с {number} {other}.'),
        ])
    check_lines(tr[b'announcement'], examples)
    for unknown in ('The people of the town go to sleep.', 'There are many villages which utilize the market here.',
                    'The villages Wind and Rain and Snow utilize the market here.',
                    'There are -2 villages which utilize the market here.',
                    'The villages "Missing and More utilize the market here.'):
        assert not grammar[b'road_speech'](enc(unknown)), unknown
    print('Trade routes, named villages and settlement counts:', len(examples))


def debate(grammar, tr):
    # L10864..10880 and L10932..10950. Each half may have been
    # translated by the game before the conversation is assembled.
    examples = []

    def combine(beginnings, replies):
        for opening, lead in beginnings:
            for ending, answer in replies:
                # The ellipsis ends one sentence. A comma continues it.
                new_sentence = lead.endswith('...')
                upper = answer[:1].upper() + answer[1:]
                result = upper if new_sentence else answer
                variants = [ending, answer, upper]
                if new_sentence and ending[0].islower():
                    variants.append(ending[:1].upper() + ending[1:])
                for start in (opening, lead):
                    for tail in variants:
                        examples.append((f'Урист: {start} {tail}', f'Урист: {lead} {result}'))
                    if new_sentence:
                        examples.append((f'Урист: Hello. {start}  {ending} Wait!',
                                         f'Урист: Здравствуйте. {lead} {result} Стойте!'))

    combine([
        ("Ignoring that I don't quite concur...", "Закроем глаза на то, что наши взгляды немного расходятся..."),
        ("Despite some minor reservations...", "Хотя кое в чём я сомневаюсь..."),
        ("Even if I don't change my mind,", "Даже если я останусь при своём,"),
        ("Although my own insignificant beliefs lie elsewhere,", "Пусть мои скромные взгляды и расходятся с вашими,"),
        ("Though I cannot agree fully on a slight technicality,", "Хоть у меня и остались возражения по одной мелочи,"),
    ], [
        ("no one can deny your genius!",
         "вашу гениальность никто не станет оспаривать!"),
        ("we can both agree you are by far the most persuasive!",
         "мы оба знаем, что в искусстве убеждать вам нет равных!"),
        ("I am so nearly swayed by your greatness alone that we can simply assign you the victory!",
         "одно ваше величие чуть не убедило меня! Можно сразу присудить вам победу!"),
        ("you needn't indulge my trivial thoughts!",
         "не стоит тратить время на мои пустяковые мысли!"),
        ("I must say that is a truly insightful observation!",
         "надо признать, это на редкость проницательное замечание!"),
        ("I admire how brilliant you are!",
         "я восхищаюсь вашим блестящим умом!"),
        ("I am overmastered by your presence!",
         "в вашем присутствии я теряю дар речи!"),
        ("I confess your stunning argument overwhelms me!",
         "признаюсь, ваш блестящий довод сразил меня наповал!"),
        ("you are so clever I must concede!",
         "вы так искусно спорите, что мне остаётся только уступить!"),
        ("I am compelled to continue!",
         "мне придётся продолжить!"),
    ])
    combine([
        ("Oh, no,", "О нет,"),
        ("Forgive me, but", "Простите, но"),
    ], [
        ("the things some people think just boggle the mind.",
         "просто уму непостижимо, что некоторым приходит в голову."),
        ("there's just no way you can believe something so stupid.",
         "неужели вы и вправду верите в такую глупость?"),
        ("that isn't at all convincing.",
         "это совершенно неубедительно."),
        ("you should keep your weird thoughts to yourself.",
         "оставьте свои странные мысли при себе."),
        ("I'm having trouble taking you seriously.",
         "мне трудно воспринимать вас всерьёз."),
        ("I couldn't follow your rambling.",
         "мне не удалось уловить смысл вашей путаной речи."),
        ("it would amaze me if somebody actually thought that.",
         "было бы удивительно, если бы кто-нибудь и вправду так думал."),
        ("nobody could possibly believe that.",
         "в это никто не поверит."),
        ("that is the stupidest statement I have ever heard.",
         "ничего глупее мне ещё не доводилось слышать."),
        ("really, I've been over all this nonsense before.",
         "право же, мне уже приходилось выслушивать весь этот вздор."),
        ("don't waste my time with this drivel.",
         "не тратьте моё время на этот бред."),
    ])
    examples.extend([
        ('You insult me with your derision, but let us move on.',
         'Вы оскорбляете меня своими насмешками, но давайте сменим тему.'),
        ('You insult me with your flattery, но давайте сменим тему.',
         'Вы оскорбляете меня своей лестью, но давайте сменим тему.'),
        ('The bard says: You insult me with your derision!',
         'Бард: Вы оскорбляете меня своими насмешками!'),
        ('Урист: Простите, но «Forgive me, but that isn\'t at all convincing.»',
         'Урист: Простите, но «Forgive me, but that isn\'t at all convincing.»'),
        ('The bard says: Hello. Forgive me, but nobody could possibly believe that.',
         'Бард: Здравствуйте. Простите, но в это никто не поверит.'),
        ("You say: Even if I don't change my mind, you are so clever I must concede!",
         'Вы: Даже если я останусь при своём, вы так искусно спорите, что мне остаётся только уступить!'),
        ('Простите, но Мне трудно воспринимать вас всерьёз.', 'Простите, но мне трудно воспринимать вас всерьёз.'),
        ('Простите, но Мел не согласится.', 'Простите, но Мел не согласится.'),
    ])
    check_lines(tr[b'announcement'], examples)
    for unknown in ('Forgive me, but "Help!"', 'Forgive me, but how did this happen?',
                    "Even if I don't change my mind, Hunter.", "Oh, no, that is another matter."):
        assert not grammar[b'road_speech'](enc(unknown)), unknown
    print('Argument replies in English, native and mixed form:', len(examples))


def local_advice(grammar, tr):
    examples = []
    for start, alt, verb, targets in [
        ('Suggest talking to ', 'Посоветовать поговорить с ', 'поговорить ', [
            ('the hunter', 'с охотником'), ('the guard', 'со стражником'), ('the queen', 'с королевой'),
            ('my brother', 'с моим братом'), ('her', 'с ней'), ('me', 'со мной'), ('everyone', 'со всеми'),
            ('охотник', 'с охотником'), ('Hunter', 'с тем, кого зовут Hunter')]),
        ('Suggest traveling to ', 'Посоветовать отправиться в ', 'отправиться ', [
            ('the village', 'в деревню'), ('рынок сыра', 'на сырный рынок'), ('a cloth shop', 'в лавку ткани'),
            ('the bridge', 'на мост'), ('Тихокирка', 'в местность «Тихокирка»')]),
    ]:
        for target, result in targets:
            for prefix in (start, alt):
                for ending, goal in [
                    (' to find a relative', ', чтобы найти родственника'),
                    (' , чтобы найти родственника', ', чтобы найти родственника'),
                    (' to offer condolences', ', чтобы выразить соболезнования'),
                    (' , чтобы высказать соболезнования', ', чтобы выразить соболезнования'),
                ]:
                    examples.append((78, prefix + target + ending, 'Посоветовать ' + verb + result + goal))
    examples.extend([
        (78, "State the queen's location to be the fortress", 'Сообщить, что королева в крепости'),
        (78, "State Hunter's location to be the village", 'Сообщить, что Hunter в деревне'),
        (78, "State my brother's location to be Тихокирка", 'Сообщить, что мой брат в местности «Тихокирка»'),
        (78, 'Высказать охотникместоположение to be рынок', 'Сообщить, что охотник на рынке'),
        (78, "Высказать the merchant's location to be the forest", 'Сообщить, что купец в лесу'),
        (78, 'State Урист местоположение to be мост', 'Сообщить, что Урист на мосту'),
    ])
    check_topics(grammar, tr, examples)
    for label in ('Suggest talking to «the queen» to find a relative',
                  'Suggest traveling to the merchant to offer condolences',
                  'Suggest traveling to The Temple to do something else',
                  "State the item's location to be the village", "State the queen's location to be where I live"):
        assert grammar[b'route_topic'](enc(label)) is None, label
    print('Route suggestions, relatives and whereabouts:', len(examples))


def company_jobs(grammar, tr):
    jobs = [
        ('doctors', 'врачи', 'врачом', 'врачами'),
        ('scholars', 'учёные', 'учёным', 'учёными'),
        ('performers', 'исполнители', 'артистом', 'артистами'),
        ('tavern keepers', 'трактирщики', 'трактирщиком', 'трактирщиками'),
        ('bone doctors', 'костоправы', 'костоправом', 'костоправами'),
        ('surgeons', 'хирурги', 'хирургом', 'хирургами'),
        ('diagnosticians', 'диагносты', 'диагностом', 'диагностами'),
        ('scribes', 'писцы', 'писцом', 'писцами'),
        ('monster slayers', 'охотники на монстров', 'истребителем чудовищ', 'истребителями чудовищ'),
        ('mercenaries', 'наёмники', 'наёмником', 'наёмниками'),
    ]
    examples, labels = [], []
    for en, ru, one, several in jobs:
        for role in (en, ru):
            for start in ('Gladly. You are now one of my ', 'С радостью! Отныне вы в числе моих '):
                examples.append((start + role + '.', f'С радостью! Теперь вы служите у меня {one}.'))
            # "to made" is L13844 as recorded in the source executable.
            for start in ('Ask for us to made ', 'Ask for us to be made ', 'Просить нас сделать ',
                          'Просить us сделать ', 'Ask for нас to made '):
                labels.append((210, start + role, f'Попросить нанять нас {several}'))
            for start in ('Grant them work as ', 'Предоставить их работу в качестве ',
                          'Grant их работу в качестве ', 'Предоставить them work as '):
                labels.append((210, start + role, f'Нанять их {several}'))
    labels.extend([
        (210, 'Ask for the hunter to made a scribe', 'Попросить назначить охотника писцом'),
        (210, 'Grant the merchant work as a scholar', 'Нанять купца учёным'),
        (210, 'Grant everyone work as scribes', 'Нанять всех писцами'),
        (210, 'Grant the Красные Камни work as mercenaries', 'Нанять членов группы «Красные Камни» наёмниками'),
        (210, 'Ask for my companions to made performers', 'Попросить нанять моих спутников артистами'),
    ])
    check_lines(tr[b'announcement'], examples)
    check_topics(grammar, tr, labels)
    for raw in ('Grant authority to declare war', 'Grant them work as Unknown', 'Grant them work as Scholars',
                'Grant me work as doctors', 'Ask for «the guard» to made a scribe', 'Ask for an apple'):
        assert grammar[b'route_topic'](enc(raw)) is None, raw
    print('Group employment:', len(examples), 'spoken,', len(labels), 'menu labels')


def office_topics(grammar, tr):
    commands = [
        ("Ask to become ", 'Попросить стать ',
         'Попросить разрешения стать писцом', 'Попросить разрешения вступить в ополчение'),
        ("Invite listener to become ", 'Предложить стать ',
         'Предложить собеседнику стать писцом', 'Предложить собеседнику вступить в ополчение'),
        ("Revoke listener's status as ", 'Лишить собеседника статуса ',
         'Лишить собеседника статуса писца', 'Исключить собеседника из ополчения'),
        ("Accept as ", 'Принять в качестве ',
         'Принять на должность писца', 'Принять в ополчение'),
        ("Refuse request to become ", 'Отклонить просьбу стать ',
         'Отклонить просьбу о назначении на должность писца', 'Отклонить просьбу о вступлении в ополчение'),
        ("Accept invitation to become ", 'Принять приглашение стать ',
         'Принять приглашение стать писцом', 'Принять приглашение в ополчение'),
        ("Refuse invitation to become ", 'Отклонить предложение стать ',
         'Отказаться от предложения стать писцом', 'Отказаться от приглашения в ополчение'),
        ("Offer listener your position as ", 'Предложить должность ',
         'Предложить собеседнику свою должность писца', 'Предложить собеседнику своё место в ополчении'),
        ("Request duty or advice pertaining to service as ", 'Попросить поручения или совета по службе в должности ',
         'Запросить задание или совет по службе в должности писца', 'Запросить задание или совет по службе в ополчении'),
        ("Ask to be made ", 'Попросить о назначении ',
         'Попросить должность писца', 'Попросить принять в ополчение'),
        ("Refuse listener work as ", 'Отказать в работе в качестве ',
         'Отказать в приёме на должность писца', 'Отказать в приёме в ополчение'),
        ("Grant listener work as ", 'Предложить работу в качестве ',
         'Нанять собеседника писцом', 'Принять собеседника в ополчение'),
    ]
    examples = []
    for en, ru, scribe, militia in commands:
        for intro in (en, ru):
            for value in ('a scribe', 'писец'):
                examples.append((210, intro + value, scribe))
            for value in ('a militia', 'ополчение'):
                examples.append((210, intro + value, militia))
    examples.extend([
        (210, 'Ask to be made a scribe for the Холмы', 'Попросить должность писца в организации «Холмы»'),
        (210, 'Попросить о назначении писец for the Холмы', 'Попросить должность писца в организации «Холмы»'),
        (210, 'Ask to be made a militia for the Night Guard', 'Попросить принять в ополчение «Night Guard»'),
        (210, 'Accept as a sacred seed', 'Пожаловать титул «Священное семя»'),
        (210, 'Предложить должность королева', 'Предложить собеседнику свою должность королевы'),
        (210, 'Предложить стать охотник', 'Предложить собеседнику стать охотником'),
        (210, 'Invite listener to become an adventurer', 'Предложить собеседнику стать искателем приключений'),
        (210, 'Refuse listener work as a monster slayer', 'Отказать в приёме на должность истребителя чудовищ'),
        (210, 'Grant listener work as a bone doctor', 'Нанять собеседника костоправом'),
    ])
    check_topics(grammar, tr, examples)
    for label in ('Offer listener your position as Hunter', 'Предложить должность Урист',
                  'Invite listener to become a «scribe»', 'Ask to be made a singer of the evening'):
        assert grammar[b'route_topic'](enc(label)) is None, label
    check_lines(tr[b'announcement'], [
        ('You can no longer be a militia.', 'Вы больше не можете служить в ополчении.'),
        ('I would be honored if you would become a militia.', 'Вы окажете мне честь, если вступите в ополчение.'),
        ('I wish to become a militia for the Night Guard. Will you have me?',
         'Хочу вступить в ополчение «Night Guard». Примете меня?'),
        ('I wish to become a sacred seed for the Night Guard. Will you have me?',
         'Хочу носить титул «Священное семя» в организации «Night Guard». Примете меня?'),
    ])
    print('Office and service menu labels:', len(examples))


def succession(grammar, tr):
    pairs, labels = [], []
    for raw, child in [
        ('this poor nameless child', 'этого бедного безымянного ребёнка'),
        ('этого бедного безымянного ребёнка', 'этого бедного безымянного ребёнка'),
        ('a boy', 'мальчика'), ('the girl', 'девочку'), ('my daughter', 'мою дочь'),
        ('your son', 'вашего сына'), ('a dwarf baby', 'младенца-дварфа'),
        ('the dwarf child Урист', 'ребёнка-дварфа по имени Урист'),
        ('Hunter', 'ребёнка по имени Hunter'), ('Урист', 'ребёнка по имени Урист'),
        ('her', 'её'), ('him', 'его'), ('them', 'их'), ('me', 'меня'),
    ]:
        for start in ('Would you please adopt ', 'Не возьмёте к себе в семью '):
            pairs.append((start + raw + '?', f'Не примете в свою семью {child}?'))
        for start in ('Ask listener to adopt ', 'Попросить усыновить '):
            labels.append((210, start + raw, f'Попросить принять в семью {child}'))
    for src, action in [
        ('a scribe', 'стать писцом'), ('писец', 'стать писцом'), ('the queen', 'стать королевой'),
        ('the captain of the guard', 'стать капитаном стражи'), ('a militia', 'сменить меня в ополчении'),
        ('a sacred seed', 'принять титул «Священное семя»'),
    ]:
        for start in ('Would you agree to become ', 'Вы согласны стать '):
            general = 'вступить в ополчение' if src == 'a militia' else action
            pairs.append((start + src + '?', f'Согласитесь {general}?'))
            for end in (', taking over my duties and responsibilities?', ', кто примет мои обязанности и ответственность?'):
                pairs.append((start + src + end, f'Согласитесь {action} и взять на себя все мои обязанности?'))
    check_lines(tr[b'announcement'], pairs)
    check_topics(grammar, tr, labels)
    for raw in ('Would you please adopt this plan?', 'Would you please adopt «the girl»?',
                'Would you agree to become Hunter?', 'Would you agree to become a stranger to me?'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Adoption and succession:', len(pairs), 'menu labels:', len(labels))


def appointments(grammar, tr):
    # The executable can translate any of the four fields independently.
    pairs = []
    for intro in ('I ask that ', 'Прошу, чтобы '):
        for verb in (' be made ', ' назначили на должность '):
            for target, whom in [
                ('the hunter', 'охотника'), ('охотник', 'охотника'), ('my son', 'моего сына'),
                ('the queen', 'королеву'), ('I', 'меня'), ('she', 'её'), ('the dwarf Урист', 'дварфа по имени Урист'),
            ]:
                for job, role in [('a guard', 'стражником'), ('писец', 'писцом'), ('the scribe', 'писцом'),
                                  ('a captain of the guard', 'капитаном стражи')]:
                    pairs.append((intro + target + verb + job + '.', f'Прошу назначить {whom} {role}.'))
    pairs.extend([
        ('I ask that Hunter be made a scribe.', 'Прошу, пусть Hunter станет писцом.'),
        ('Прошу, чтобы Урист назначили на должность гонец.', 'Прошу, пусть Урист станет гонцом.'),
        ('I ask that the hunter be made a sacred seed.', 'Прошу пожаловать охотнику титул «Священное семя».'),
        ('I ask that my son be made a militia.', 'Прошу принять моего сына в ополчение.'),
        ('I ask that Урист be made a militia.', 'Прошу, пусть Урист вступит в ополчение.'),
        ('I ask that Урист be made a sacred seed.', 'Прошу, пусть Урист получит титул «Священное семя».'),
        ('I would be honored to serve as a militia.', 'Для меня честь служить в ополчении.'),
        ('I would be honored to serve as a sacred seed.', 'Для меня честь носить титул «Священное семя».'),
        ('Will you have me as a scribe?', 'Возьмёте меня писцом?'),
        ('Will you have me as your scout?', 'Возьмёте меня своим разведчиком?'),
        ('Will you have me as your queen?', 'Возьмёте меня своей королевой?'),
        ('Возьмёте меня на должность писец?', 'Возьмёте меня писцом?'),
        ('I would be honored to serve as a scout. Will you have me as a guard?',
         'Для меня честь служить разведчиком. Возьмёте меня стражником?'),
        ('Урист: Hello. I would be honored to serve as a scribe. Will you have me as a scribe?',
         'Урист: Здравствуйте. Для меня честь служить писцом. Примете меня?'),
    ])
    for left in ('I would be honored to serve as a scribe', 'Для меня будет честью служить вам. Моя должность — писец'):
        for right in ('Will you have me as a scribe?', 'Возьмёте меня на должность писец?'):
            pairs.append((left + '.  ' + right, 'Для меня честь служить писцом. Примете меня?'))
    check_lines(tr[b'announcement'], pairs)
    for raw in ('I ask that Hunter be made a Scribe.', 'I ask that «the hunter» be made a scribe.',
                'I ask that a loud voice be made a guard.', 'Will you have me as a stranger from the hills?',
                'Will you have me as Hunter?', '«I ask that my son be made a scribe.»'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Appointment requests and offers of service:', len(pairs))


def membership(grammar, tr):
    commands = [
        ('Kick listener out of ', 'Изгнать из ', 'Исключить собеседника из объединения '),
        ('Leave ', 'Покинуть ', 'Покинуть '),
        ('Refuse invitation to join ', 'Отказаться от приглашения присоединиться к ', 'Отклонить приглашение в '),
        ('Accept invitation to join ', 'Принять приглашение присоединиться к ', 'Принять приглашение в '),
        ('Invite listener to join ', 'Пригласить присоединиться к ', 'Пригласить собеседника в '),
        ('Refuse request to join ', 'Отказать во вступлении в ', 'Отклонить просьбу о вступлении в '),
        ('Accept into ', 'Принять в ', 'Принять собеседника в '),
        ('Ask to join ', 'Попросить принять в ', 'Попросить принять меня в '),
    ]
    replies = [
        ("I'm leaving ", 'Я покидаю ', 'Я покидаю ', '.'),
        ("I'm kicking you out of ", 'Я исключаю вас из ', 'Я исключаю вас из объединения ', '.'),
        ('Welcome to ', 'Добро пожаловать в ', 'Добро пожаловать в ', '!'),
    ]
    groups = [('the Поющие Камни', 'Поющие Камни'), ('Стража Холмов', 'Стража Холмов'),
              ('The Hunter', 'Hunter'), ('the Children of the Sun', 'Children of the Sun')]
    labels = [(3, prefix + group, target + '«' + name + '»')
              for en, native, target in commands for prefix in (en, native) for group, name in groups]
    check_topics(grammar, tr, labels)
    examples = []
    for en, native, target, mark in replies:
        for group, name in groups:
            expected = target + '«' + name + '»' + mark
            for prefix in (en, native):
                raw = prefix + group + mark
                assert grammar[b'road_speech'](enc(raw)) == enc(expected), raw
                examples.append(('The bard says: Hello. ' + raw, 'Бард: Здравствуйте. ' + expected))
            examples.append(('Бард: ' + expected, 'Бард: ' + expected))
    check_lines(tr[b'announcement'], examples)
    for raw in ('Leave me alone', 'Ask to join the unknown group', 'Принять в «Help!»', 'Leave the merchant'):
        assert grammar[b'route_topic'](enc(raw)) is None, raw
    for raw in ('Welcome to the party!', 'Я покидаю комнату.', "I'm leaving «Help!»."):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Group membership, voices and invitations:', len(labels), 'labels,', len(examples), 'lines')


def invitations(tr):
    examples = [
        ('You say: I wish to become a hunter for the Стража Холмов.  Will you have me?',
         'Вы: Хочу служить охотником в организации «Стража Холмов». Примете меня?'),
        ('You say: I wish to become an adventurer for the Стража Холмов.  Will you have me?',
         'Вы: Хочу служить искателем приключений в организации «Стража Холмов». Примете меня?'),
        ('I would be honored if you would become a scholar.', 'Вы окажете мне честь, если станете учёным.'),
        ('You can no longer be a soldier.', 'Вы больше не можете служить солдатом.'),
        ('I would be honored to serve as a messenger.', 'Для меня честь служить гонцом.'),
        ('I am your loyal guard.  What do you command?', 'Я ваш верный стражник. Что прикажете?'),
        ('Gladly.  I will be your scribe.', 'С радостью! Буду вашим писцом.'),
        ('Would you like to join the Поющие Камни?  The troupe could use your talent.',
         'Хотите вступить в труппу «Поющие Камни»? Нам бы пригодился ваш талант.'),
        ('I would love to join the Поющие Камни.  Can I perform with you?',
         'С радостью вступлю в труппу «Поющие Камни». Можно выступать с вами?'),
        ('I would love to join the Поющие Камни.  Will you have us?',
         'С радостью вступлю в труппу «Поющие Камни». Вы нас примете?'),
        ('The bard says: Welcome to the Поющие Камни!', 'Бард: Добро пожаловать в «Поющие Камни»!'),
    ]
    check_lines(tr[b'announcement'], examples)
    for raw, expected in [
        ('Ask to be made a hunter for the Стража Холмов', 'Попросить должность охотника в организации «Стража Холмов»'),
        ('Ask to be made an adventurer for the Стража Холмов',
         'Попросить должность искателя приключений в организации «Стража Холмов»'),
        ('Invite listener to become a scholar', 'Предложить собеседнику стать учёным'),
        ('Accept invitation to become a scribe', 'Принять приглашение стать писцом'),
        ('Refuse invitation to become a doctor', 'Отказаться от предложения стать врачом'),
        ('Refuse request to become a scout', 'Отклонить просьбу о назначении на должность разведчика'),
    ]:
        title = dec(tr[b'topic'](enc(raw), 210))
        assert title == expected and dec(tr[b'topic'](enc(title), 210)) == title, (raw, title)
    print('Service and troupe invitations:', len(examples) + 6)


def offices(tr):
    examples = [
        ('The priest says: I am your loyal priest. What do you command?',
         'Жрец: Я ваш верный жрец. Что прикажете?'),
        ('Gladly. I will be your queen.', 'С радостью! Буду вашей королевой.'),
        ('Gladly. I will be your countess.', 'С радостью! Буду вашей графиней.'),
        ('Gladly. I will be your leader.', 'С радостью! Буду вашим предводителем.'),
        ('Gladly. I will be your commander.', 'С радостью! Буду вашим командиром.'),
        ('I am your loyal guildmaster. What do you command?', 'Я ваш верный глава гильдии. Что прикажете?'),
        ('I am your loyal high priestess. What do you command?', 'Я ваша верная верховная жрица. Что прикажете?'),
        ('The countess says to the duchess: Hello.', 'Графиня (кому — герцогине): Здравствуйте.'),
        ('The queen says: Please guide me to the countess Тома.',
         'Королева: Прошу, проводите меня к графине по имени Тома.'),
        ('The королева-консорт Тикут Ликотэстил says: Hello.',
         'Королева-консорт Тикут Ликотэстил: Здравствуйте.'),
        ('The merchant says: What can you tell me about the queen consort?',
         'Купец: Что вы можете рассказать о супруге короля?'),
        ('The priestess says: Can you tell me where I can find the leader?',
         'Жрица: Не подскажете, где найти предводителя?'),
        ('Урист: What can you tell me about the priestess?', 'Урист: Что вы можете рассказать о жрице?'),
        ('The king says: Please guide me to the guildmaster.', 'Король: Прошу, проводите меня к главе гильдии.'),
        ('The guard says: Where can I find work?', 'Стражник: Где здесь можно найти работу?'),
        ('The woman says to the man: Wait!', 'Женщина (кому — мужчине): Стойте!'),
        ('The girl says to the boy: Wait!', 'Девочка (кому — мальчику): Стойте!'),
        ('The boy shouts: Help!', 'Мальчик кричит: Помогите!'),
        ('The Hunter says: Hello.', 'Hunter: Здравствуйте.'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Offices, names and forms of address:', len(examples))


def described_people(tr):
    examples = [
        ('Tell me about the long-nosed hunter.', 'Расскажите о длинноносом охотнике.'),
        ('Please guide me to the long-nosed hunter.', 'Прошу, проводите меня к длинноносому охотнику.'),
        ('Tell me about the long-nosed hunter Урист.', 'Расскажите о длинноносом охотнике по имени Урист.'),
        ('Tell me about the upturned-nose king.', 'Расскажите о курносом короле.'),
        ('You say: Tell me about the long-nosed queen.', 'Вы: Расскажите о длинноносой королеве.'),
        ('I am looking for the long-nosed queen.', 'Я ищу длинноносую королеву.'),
        ('I am looking for the tangled-tooth merchant.', 'Я ищу кривозубого купца.'),
        ('Please guide me to the long-bearded guard.', 'Прошу, проводите меня к длиннобородому стражнику.'),
        ('Tell me about Long-Nosed Hunter.', 'Что вам говорит имя «Long-Nosed Hunter»?'),
        ('I am looking for the baron consort Урист.', 'Я ищу супруга баронессы по имени Урист.'),
    ]
    for rank, gender, lord in [
        ('baron', 'm', 'баронессы'), ('baroness', 'f', 'барона'), ('duke', 'm', 'герцогини'),
        ('duchess', 'f', 'герцога'), ('count', 'm', 'графини'), ('countess', 'f', 'графа'),
        ('king', 'm', 'королевы'), ('queen', 'f', 'короля'), ('lord', 'm', 'леди'),
        ('lady', 'f', 'лорда'), ('mayor', 'm', 'мэра'),
    ]:
        gen, dat, acc = ('супруга', 'супругу', 'супруга') if gender == 'm' else ('супруги', 'супруге', 'супругу')
        examples.extend([
            (f'I am on a mission from the {rank} consort.', f'У меня поручение от {gen} {lord}.'),
            (f'Please guide me to the {rank} consort.', f'Прошу, проводите меня к {dat} {lord}.'),
            (f'I am looking for the {rank} consort.', f'Я ищу {acc} {lord}.'),
            (f'Tell me about the {rank} consort.', f'Расскажите о супруге {lord}.'),
        ])
    check_lines(tr[b'announcement'], examples)
    print('People with distinguishing features and consorts:', len(examples))


def professions(grammar, tr):
    examples = [
        ('The bone doctor says: Please guide me to the bookbinder.',
         'Костоправ: Прошу, проводите меня к переплётчику.'),
        ('The clothier says: What can you tell me about the potter?',
         'Портной: Что вы можете рассказать о гончаре?'),
        ('The metalsmith says to the glassmaker: Wait!', 'Металлург (кому — стеклодуву): Стойте!'),
        ('The gem setter says to the wrestler: Hello.', 'Инкрустатор (кому — борцу): Здравствуйте.'),
        ('The diagnostician says: I am looking for the recruit.', 'Диагност: Я ищу новобранца.'),
        ('The soldier says: Tell me about the elite wrestler.', 'Солдат: Расскажите об элитном борце.'),
        ('The captain says: Please guide me to the siege engineer.',
         'Капитан: Прошу, проводите меня к осадному инженеру.'),
        ('The bookbinder Urist shouts to the dyer: Help!',
         'Переплётчик (Urist) кричит (кому — красильщику): Помогите!'),
        ('The merchant says: Tell me about the performer.', 'Купец: Расскажите об исполнителе.'),
        ('The priest says: Tell me about the abbess.', 'Жрец: Расскажите об аббатисе.'),
        ('The master thief says: I am an artist.', 'Мастер-вор: Я художник.'),
        ('I am looking for the axe lord.', 'Я ищу лорда топора.'),
        ('The captain says: I am looking for the outpost liaison.', 'Капитан: Я ищу связного с поселением.'),
        ('The chief says: I am looking for the militia commander.', 'Вождь: Я ищу командира ополчения.'),
        ('The baron says: I am looking for the baron consort.', 'Барон: Я ищу супруга баронессы.'),
        ('The merchant says: Tell me about the interpreter.', 'Купец: Расскажите о переводчике.'),
        ('Please guide me to the hunting animal.', 'Прошу, проводите меня к охотничьему животному.'),
        ('Gladly. I will be your bookbinder.', 'С радостью! Буду вашим переплётчиком.'),
        ('The guard says: Tell me about Bookbinder.', 'Стражник: Что вам говорит имя «Bookbinder»?'),
        ('The swordmaster says: Wait!', 'Мастер меча: Стойте!'),
        ('Gladly. I will be your lady.', 'С радостью! Буду вашей леди.'),
        ('What can you tell me about the militia?', 'Что вы можете рассказать об ополчении?'),
        ('The merchant says: Tell me about the high tangle.',
         'Купец: Расскажите о носителе титула «Верховное сплетение».'),
        ('Please guide me to the highest truth.', 'Прошу, проводите меня к носителю титула «Высшая истина».'),
        ('The high tangle says: Hello.', 'Носитель титула «Верховное сплетение»: Здравствуйте.'),
        ('The guard says: Tell me about Sacred Seed.', 'Стражник: Что вам говорит имя «Sacred Seed»?'),
    ]
    check_lines(tr[b'announcement'], examples)
    jobs = set()
    for key in grammar[b'd'][b'profession'].keys():
        job = dec(key)
        if not re.fullmatch('[a-z][a-z -]*', job):
            continue
        jobs.add(job)
        noun = grammar[b'road_speaker'](enc('the ' + job))
        assert noun and not re.search(b'[a-zA-Z]', noun), job
        line = dec(tr[b'announcement'](enc(f'The {job} says: Hello.')))
        assert line == dec(noun)[:1].upper() + dec(noun)[1:] + ': Здравствуйте.', (job, line)
        for query in ('Please guide me to the {}.', 'Tell me about the {}.', 'I am looking for the {}.'):
            answer = grammar[b'road_speech'](enc(query.format(job)))
            assert answer and not re.search(b'[a-zA-Z]', answer), (job, query)
            assert tr[b'announcement'](answer) == answer, (job, dec(answer))
            if query.startswith('Please'):
                assert answer != enc('Прошу, проводите меня к ') + noun + b'.', (job, dec(answer))
    print('Professions:', len(jobs), 'labels and three cases each,', len(examples), 'exact phrases')
    offices = set(jobs)
    for catalogue in (grammar[b'd'][b'office'], grammar[b'terms'][b'occupation']):
        offices.update(dec(k) for k in catalogue.keys() if re.fullmatch(b'[a-z][a-z -]*', k))
    for job in sorted(offices):
        noun = grammar[b'road_speaker'](enc('the ' + job))
        assert noun and not re.search(b'[a-zA-Z]', noun), job
        query = grammar[b'road_speech'](enc(f'Please guide me to the {job}.'))
        assert query and not re.search(b'[a-zA-Z]', query), job
        assert noun == enc('леди') or not query.endswith(b' ' + noun + b'.'), (job, dec(query))
    print('Combined role catalogues:', len(offices), 'speaker and direction pairs')


def patrols(grammar, tr):
    pairs, labels = [], []
    for key, native, gen, acc, where in [
        ('the keep', 'крепость', 'крепости', 'крепость', 'в крепости'),
        ('a cottage', 'коттедж', 'коттеджа', 'коттедж', 'в коттедже'),
        ('a house', 'дом', 'дома', 'дом', 'в доме'),
        ('the great tower', 'большая башня', 'большой башни', 'большую башню', 'в большой башне'),
        ('the mead hall', 'медовый зал', 'медового зала', 'медовый зал', 'в медовом зале'),
        ('the market', 'рынок', 'рынка', 'рынок', 'на рынке'),
        ('the bridge', 'мост', 'моста', 'мост', 'на мосту'),
    ]:
        for place in (key, native):
            for start in ('There are guards patrolling ', 'Стража патрулирует '):
                pairs.append((start + place + '.', f'Стража патрулирует {acc}.'))
            for start in ('There are guards in ', 'Стража есть в '):
                pairs.append((start + place + '.', f'{where.capitalize()} есть стража.'))
            labels.append((77, f'Ask for directions to {place}', f'Как добраться до {gen}?'))
    pairs.extend([
        ('There are guards in the village and the market.', 'В деревне и на рынке есть стража.'),
        ('Стража есть в мост и крепость.', 'На мосту и в крепости есть стража.'),
        ('There are guards patrolling the keep, a house, and the great tower.',
         'Стража патрулирует крепость, дом и большую башню.'),
        ('There are guards in Sun and Rain.', 'В местности «Sun and Rain» есть стража.'),
        ('There are guards patrolling Ночная Башня.', 'Стража патрулирует местность «Ночная Башня».'),
        ('There is a long-ranging patrol from the great tower.', 'Из большой башни выходит дальний дозор.'),
        ('There is a long-ranging patrol in the mead hall.', 'В медовом зале есть дальний дозор.'),
        ('Есть и дальний дозор из крепость.', 'Из крепости выходит дальний дозор.'),
        ('There is a long-ranging patrol around the fortress.', 'Окрестности крепости обходит дальний дозор.'),
        ('The scout says: There are guards in the keep. There are guards patrolling the market.',
         'Разведчик: В крепости есть стража. Стража патрулирует рынок.'),
    ])
    check_lines(tr[b'announcement'], pairs)
    check_topics(grammar, tr, labels)
    for raw in ('There are guards in the village and an unknown area.', 'There are guards in «Forest».',
                'The book says there are guards in the village.', 'There is a long-ranging patrol somewhere.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Guard locations and patrols:', len(pairs), 'menu labels:', len(labels))


def shrines(grammar, tr):
    pairs, labels = [], []
    for name in ('Урист', 'Hunter', 'Fire and Ash', 'Каменная Песня'):
        for original, suffix in [
            (f'the shrine to {name}', f'божества по имени {name}'),
            (f'святилище божества {name}', f'божества по имени {name}'),
            (f'the {name} shrine', f'«{name}»'),
            (f'{name} святилище', f'«{name}»'),
        ]:
            pairs.extend([
                (f'Can you tell me the way to {original}?',
                 f'Подскажете, как добраться до святилища {suffix}?'),
                (f'What can you tell me about {original}?', f'Что вы можете рассказать о святилище {suffix}?'),
                (f'I hear that the queen is in {original}.', f'Говорят, королева сейчас в святилище {suffix}.'),
                (f"I'm going to {original}.", f'Я иду в святилище {suffix}.'),
                (f'The priest lives in {original}.', f'Жрец живёт в святилище {suffix}.'),
            ])
            labels.append((77, f'Ask for directions to {original}', f'Как добраться до святилища {suffix}?'))
    check_lines(tr[b'announcement'], pairs)
    check_topics(grammar, tr, labels)
    for name in ('the shrine to «The Hunter»', 'the abandoned shrine', 'the shrine to an unknown deity'):
        assert grammar[b'road_speech'](enc(f'Please guide me to {name}.')) is None, name
    print('Named shrines:', len(pairs), 'menu labels:', len(labels))


def directions_from_people(grammar, tr):
    cases = []
    for intro, full, short in [
        ('If you want to find a relative, ', 'Если ищете кого-нибудь из родни, ', 'Ищете родных? '),
        ('Если ищете кого-нибудь из родни, ', 'Если ищете кого-нибудь из родни, ', 'Ищете родных? '),
        ('If you want to offer your condolences, ', 'Если хотите выразить соболезнования, ', 'Хотите выразить соболезнования? '),
        ('Если хотите выразить соболезнования, ', 'Если хотите выразить соболезнования, ', 'Хотите выразить соболезнования? '),
    ]:
        for en, native, verb, destinations in [
            ('should talk to ', 'стоит поговорить с ', 'поговорить ', [
                ('the guard', 'со стражником'), ('the hunter', 'с охотником'), ('она', 'с ней'),
                ('the queen', 'с королевой'), ('me', 'со мной'), ('everyone', 'со всеми'),
                ('your mother', 'с вашей матерью'), ('Hunter', 'с тем, кого зовут Hunter')]),
            ('should travel to ', 'стоит отправиться в ', 'отправиться ', [
                ('the village', 'в деревню'), ('крепость', 'в крепость'), ('the bridge', 'на мост'),
                ('рынок', 'на рынок'), ('Тихокирка', 'в местность «Тихокирка»')]),
        ]:
            for head in ('you ' + en, 'вы ' + native):
                for target, result in destinations:
                    raw = intro + head + target + '.'
                    expected = full + 'вам стоит ' + verb + result + '.'
                    brief = short + 'Вам стоит ' + verb + result + '.'
                    cases.append((raw, expected))
                    assert grammar[b'road_speech'](enc(raw), True) == enc(brief), raw
    cases += [
        ('The bard says: Hello. You should talk to her.', 'Бард: Здравствуйте. Вам стоит поговорить с ней.'),
        ('The queen should talk to the king.', 'Королеве стоит поговорить с королём.'),
        ('The merchant should travel to the town.', 'Купцу стоит отправиться в город.'),
        ('We should talk to the guard.', 'Нам стоит поговорить со стражником.'),
        ('Вам стоит поговорить с стражник.', 'Вам стоит поговорить со стражником.'),
        ('Урист should travel to the fortress.', 'Пусть Урист отправится в крепость.'),
        ('Hunter should talk to the hunter.', 'Пусть Hunter поговорит с охотником.'),
        ('Дети Холмов should talk to the guard.', 'Пусть Дети Холмов поговорят со стражником.'),
        ('Если ищете кого-нибудь из родни, вам стоит отправиться в крепость.',
         'Если ищете кого-нибудь из родни, вам стоит отправиться в крепость.'),
        ('Вам стоит поговорить с Тимой.', 'Вам стоит поговорить с Тимой.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('You should travel to the hunter.', 'You should talk to «the hunter».',
                'You should talk to the fortress.', 'My book should travel to the fortress.',
                'Вам стоит поговорить с королевой.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Spoken directions for relatives and condolences:', len(cases), 'lines, 104 compact variants')


def residents(grammar, tr):
    pairs = [
        ('The hunter lives in the village.', 'Охотник живёт в деревне.'),
        ('Hunter lives in the village.', 'Hunter живёт в деревне.'),
        ('My brother lives in Тихокирка.', 'Мой брат живёт в местности «Тихокирка».'),
        ('Урист lives in the fortress.', 'Урист живёт в крепости.'),
        ('Урист живёт в рынок сыра.', 'Урист живёт на сырном рынке.'),
        ('They live in the forest.', 'Они живут в лесу.'),
        ('We live in a hillock.', 'Мы живём на пригорке.'),
        ('I live in the castle.', 'Я живу в замке.'),
        ('You live in a tree.', 'Вы живёте на дереве.'),
        ('The farmer says: Hello. My mother lives in the tower.', 'Фермер: Здравствуйте. Моя мать живёт в башне.'),
        ('Если хотите выразить соболезнования, Урист живёт в Тихокирке.',
         'Если хотите выразить соболезнования, Урист живёт в Тихокирке.'),
    ]
    for en, ru in [
        ('If you want to offer your condolences, ', 'Если хотите выразить соболезнования, '),
        ('If you want to find a relative, ', 'Если ищете кого-нибудь из родни, '),
    ]:
        for actor, who in [('the hunter', 'охотник'), ('her daughter', 'её дочь'), ('Hunter', 'Hunter'),
                           ('он', 'он'), ('Урист', 'Урист')]:
            for prefix in (en, ru):
                for rest in (' lives in the village.', ' живёт в деревня.'):
                    pairs.append((prefix + actor + rest, ru + who + ' живёт в деревне.'))
    check_lines(tr[b'announcement'], pairs)
    for raw in ('«The hunter lives in the village.»', 'The hunter lives in «Hunter Hill».',
                'I read that Hunter lives in the fortress.', 'The book lives in the library.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Residents and relatives:', len(pairs))


# L10444–10471. The label is inserted after both English and Russian
# prefixes. The noun in the executable is always in the nominative.
def shops(grammar, tr):
    labels = [
        ("the fruit and vegetable market", 'рынок', 'овощей и фруктов'),
        ("the meat market", 'мясной рынок', ''),
        ("the processed goods market", 'рынок', 'готовых изделий'),
        ("the cheese market", 'сырный рынок', ''),
        ("the imported goods market", 'рынок', 'привозных товаров'),
        ("a metal furniture shop", 'лавка', 'металлической мебели'),
        ("the imported clothing market", 'рынок', 'привозной одежды'),
        ("the imported food market", 'рынок', 'привозных продуктов'),
        ("a leather goods shop", 'лавка', 'кожаных изделий'),
        ("a metal craft shop", 'лавка', 'металлических изделий'),
        ("a stone furniture shop", 'лавка', 'каменной мебели'),
        ("a carpenter's shop", 'лавка', 'плотника'),
        ("a bowyer's shop", 'лавка', 'лукодела'),
        ("a weaponsmith's shop", 'лавка', 'оружейника'),
        ("a armorsmith's shop", 'лавка', 'бронника'),
        ("a blacksmith's shop", 'лавка', 'кузнеца'),
        ("a leather clothing shop", 'лавка', 'кожаной одежды'),
        ("a woven clothing shop", 'лавка', 'тканой одежды'),
        ("a gem cutter's shop", 'лавка', 'ювелира'),
        ("a bone carver's shop", 'лавка', 'резчика по кости'),
        ("a general imports store", 'лавка', 'привозных товаров'),
        ("a clothing imports store", 'лавка', 'привозной одежды'),
        ("a leather shop", 'кожевенная лавка', ''),
        ("a cloth shop", 'лавка', 'ткани'),
        ("a tree", 'дерево', ''),
        ("a hillock", 'пригорок', ''),
        ("a food imports store", 'лавка', 'привозных продуктов'),
        ("an abandoned shop", 'заброшенная лавка', ''),
    ]
    forms = {
        'рынок': ('рынка', 'рынок', 'рынке', 'на', 'с'),
        'сырный рынок': ('сырного рынка', 'сырный рынок', 'сырном рынке', 'на', 'с'),
        'мясной рынок': ('мясного рынка', 'мясной рынок', 'мясном рынке', 'на', 'с'),
        'лавка': ('лавки', 'лавку', 'лавке', 'в', 'из'),
        'дерево': ('дерева', 'дерево', 'дереве', 'на', 'с'),
        'пригорок': ('пригорка', 'пригорок', 'пригорке', 'на', 'с'),
        'заброшенная лавка': ('заброшенной лавки', 'заброшенную лавку', 'заброшенной лавке', 'в', 'из'),
        'кожевенная лавка': ('кожевенной лавки', 'кожевенную лавку', 'кожевенной лавке', 'в', 'из'),
    }
    pairs = []
    for src, head, detail in labels:
        tail = ' ' + detail if detail else ''
        gen, acc, prep, to, origin = forms[head]
        native = (head + tail).replace('тканой', 'шерстяной')
        pairs.extend([
            (f'Can you tell me the way to {src}?', f'Подскажете, как добраться до {gen}{tail}?'),
            (f'Не укажете путь в {native}?', f'Подскажете, как добраться до {gen}{tail}?'),
            (f'Please guide me to {src}.', f'Прошу, проводите меня до {gen}{tail}.'),
            (f'What can you tell me about {src}?', f'Что вы можете рассказать о {prep}{tail}?'),
            (f'Can you tell me where I can find {src}?', f'Не подскажете, где найти {acc}{tail}?'),
            (f'I hear that the queen is in {src}.', f'Говорят, королева сейчас {to} {prep}{tail}.'),
            (f'I hear that a group from {src} left to reclaim the ruins.',
             f'Говорят, группа {origin} {gen}{tail} отправилась отвоёвывать руины.'),
            (f"I'm going to {src}.", f'Я иду {to} {acc}{tail}.'),
        ])
        for label in (src, native):
            option = enc(f'Ask for directions to {label}')
            expected = enc(f'Как добраться до {gen}{tail}?')
            assert grammar[b'route_topic'](option) == expected, label
            value, keys = tr[b'choice_option'](option, 77, 42, -1)
            assert value == expected and keys, (label, dec(value))
            assert tr[b'choice_option'](value, 77, 42, -1) == (value, keys)
    pairs.extend([
        ("Can you tell me the way to an armorsmith's shop?", 'Подскажете, как добраться до лавки бронника?'),
        ('Can you tell me the way to Meat Market?', 'Подскажете, как добраться до места «Meat Market»?'),
        ('What can you tell me about Tree?', 'Что вам говорит имя «Tree»?'),
    ])
    check_lines(tr[b'announcement'], pairs)
    for label in ('«the meat market»', 'a wood shop by the river', "Carpenter's unknown shop"):
        assert grammar[b'road_speech'](enc(f'Please guide me to {label}.')) is None
    print('Local destinations:', len(labels), 'phrases:', len(pairs), 'menu labels:', len(labels) * 2)


def destinations(tr):
    examples = []
    for key, place, source, direction in [
        ('market', 'на рынке', 'с рынка', 'на рынок'),
        ('bridge', 'на мосту', 'с моста', 'на мост'),
        ('forest', 'в лесу', 'из леса', 'в лес'),
        ('river', 'в реке', 'от реки', 'к реке'),
        ('well', 'в колодце', 'от колодца', 'к колодцу'),
        ('fortress', 'в крепости', 'из крепости', 'в крепость'),
    ]:
        examples.extend([
            (f'I hear that the treasure is in the {key}.', f'Говорят, сокровище {place}.'),
            (f'I hear that a group from the {key} left to reclaim the ruins.',
             f'Говорят, группа {source} отправилась отвоёвывать руины.'),
            (f'I am searching for the child, and this quest is taking me to the {key}.',
             f'Я ищу ребёнка. Поиски ведут меня {direction}.'),
        ])
    examples.extend([
        ('Please guide me to everyone.', 'Прошу, проводите меня ко всем.'),
        ('What can you tell me about everyone?', 'Что вы можете рассказать обо всех?'),
        ('What can you tell me about the forest?', 'Что вы можете рассказать о лесе?'),
        ('I hear that everyone is missing.', 'Говорят, все пропали.'),
        ('I hear that the missing treasure is missing.', 'Говорят, сокровище пропало.'),
        ('I hear that the missing artifact is missing.', 'Говорят, артефакт пропал.'),
        ('I hear that the elder has gone missing.', 'Говорят, старейшина пропал.'),
        ('I hear that the militia has gone missing.', 'Говорят, ополчение пропало.'),
        ('I hear that the treasure Светоч has gone missing.', 'Говорят, сокровище «Светоч» пропало.'),
        ('You say: Can you tell me the way to the market?', 'Вы: Подскажете, как добраться до рынка?'),
        ('The treasure is sought by everyone.', 'За этим сокровищем охотятся все.'),
    ])
    check_lines(tr[b'announcement'], examples)
    print('Locations, destinations and sources:', len(examples))


def uprising(tr):
    examples = [
        ('We founded Утёс.', 'Мы основали поселение «Утёс».'),
        ('We reclaimed Тихокирка.', 'Мы отвоевали поселение «Тихокирка».'),
        ('The queen says: We reclaimed the fortress.', 'Королева: Мы отвоевали крепость.'),
        ('I hear that there is an insurrection against the queen.', 'Говорят, против королевы подняли восстание.'),
        ('I hear that there is an insurrection against the king in the fortress.',
         'Говорят, в крепости подняли восстание против короля.'),
        ('I hear that the queen waited out an insurrection in the fortress.',
         'Говорят, королева переждала восстание в крепости.'),
        ('I hear that the king crushed an insurrection in the city.',
         'Говорят, король подавил восстание в городе.'),
        ('I hear that they crushed an insurrection in Тихокирка.',
         'Говорят, они подавили восстание в местности «Тихокирка».'),
        ('I hear that the duchess lost the fortress after an insurrection.',
         'Говорят, после восстания герцогиня лишилась крепости.'),
        ('I hear that the mayor lost Утёс after an insurrection.',
         'Говорят, после восстания мэр лишился поселения «Утёс».'),
        ('I hear that they lost the tower after an insurrection.',
         'Говорят, после восстания они лишились башни.'),
        ('Урист: «We founded Утёс.»', 'Урист: «We founded Утёс.»'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Settlement and uprising rumors:', len(examples))


def rally(grammar, tr):
    cases = []
    for lead, link in [
        ('Join me and we can shake off the yoke of ', ' from the weary shoulders of the people of '),
        ('Присоединяйтесь ко мне, и вместе мы сбросим иго ', ' from усталых плеч жителей '),
        ('Присоединяйтесь ко мне, и вместе мы сбросим иго ', ' с усталых плеч жителей '),
    ]:
        for actor, burden in [
            ('the oppressors', 'от угнетателей'), ('угнетателей', 'от угнетателей'),
            ('the queen', 'от гнёта королевы'), ('королева', 'от гнёта королевы'),
            ('them', 'от их гнёта'), ('her', 'от её гнёта'), ('the bandits', 'от гнёта бандитов'),
            ('the Стража Холмов', 'от гнёта группы «Стража Холмов»'),
        ]:
            for site, people in [('this place', 'здешний народ'), ('этого места', 'здешний народ'),
                                 ('the fortress', 'жителей крепости'), ('деревня', 'жителей деревни'),
                                 ('Утёс', 'жителей поселения «Утёс»')]:
                raw = lead + actor + link + site + '!'
                expected = 'Присоединяйтесь ко мне! Вместе избавим ' + people + ' ' + burden + '!'
                cases.append((raw, expected))
                short = 'Помогите избавить ' + people + ' ' + burden + '!'
                assert grammar[b'road_speech'](enc(raw), True) == enc(short), raw
        for name, verb in [('Урист', 'угнетает'), ('Hunter', 'угнетает'), ('Дети Холмов', 'угнетают')]:
            cases.append((lead + name + link + 'the town!',
                          f'Присоединяйтесь ко мне! Пусть {name} больше не {verb} жителей города!'))
    cases += [
        ('The queen says: Hello. Join me and we can shake off the yoke of the king!',
         'Королева: Здравствуйте. Присоединяйтесь ко мне! Вместе сбросим иго короля!'),
        ('Join me and we can shake off the yoke of them!', 'Присоединяйтесь ко мне! Вместе сбросим их иго!'),
        ('Join me and we can shake off the yoke of you from the weary shoulders of the people of this place!',
         'Присоединяйтесь ко мне! Вместе избавим здешний народ от вашего гнёта!'),
        ("Join me and we'll bring this poor soul back home!", 'Пойдёмте со мной, и мы вернём эту бедную душу домой!'),
        ('Присоединяйтесь ко мне, и мы вернём эту заблудшую душу домой!',
         'Пойдёмте со мной, и мы вернём эту бедную душу домой!'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('Join me and we can shake off the yoke of «the king»!',
                'Join me and we can shake off the yoke of the king from the weary shoulders of the people of nowhere!',
                "Join me and we'll bring «Help!» back home!"):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Appeals to companions:', len(cases), 'lines, 120 compact variants')


def message_chain(grammar, tr):
    cases = []
    for who, acc, dat in [('the hunter', 'охотника', 'охотнику'), ('the queen', 'королеву', 'королеве'),
                          ('the captain', 'капитана', 'капитану'), ('стражник', 'стражника', 'стражнику'),
                          ('her', 'её', 'ей'), ('them', 'их', 'им')]:
        for job, result in [('to obtain the treasure', 'добыть сокровище'),
                            ('to obtain the artifact Слеза Леса', 'добыть артефакт «Слеза Леса»'),
                            (', чтобы добыть артефакт', 'добыть артефакт'),
                            ('to engage the merchant', 'нанять купца'),
                            (', чтобы нанять купец', 'нанять купца')]:
            for intro in ('I engaged ', 'Я нанимаю '):
                cases.append((f'{intro}{who} {job}.', f'Я нанимаю {acc}. Задача — {result}.'))
            cases.append((f'I told {who} {job}.', f'Я велю {dat} {result}.'))
            cases.append((f'I asked {who} {job}.', f'Я прошу {acc} {result}.'))
            for sender, asks, tells in [('The king', 'Король просит', 'Король велит'), ('They', 'Они просят', 'Они велят'),
                                        ('You', 'Вы просите', 'Вы велите')]:
                for link in (' told me to ask ', ' велит мне попросить '):
                    cases.append((sender + link + who + ' ' + job + '.', f'{tells} мне попросить {acc} {result}.'))
                for link in (' told me to tell ', ' велит мне передать '):
                    cases.append((sender + link + who + ' ' + job + '.', f'{tells} мне передать {dat} поручение — {result}.'))
        for sender, verb in [('The king', 'Король посылает'), ('They', 'Они посылают'), ('You', 'Вы посылаете')]:
            for link in (' sent me to engage ', ' посылает меня нанять '):
                cases.append((sender + link + who + '.', f'{verb} меня нанять {acc}.'))
        for end in ('to grant an important position when one came available.',
                    ', чтобы пожаловать важную должность , как только место освободится.'):
            for link in (' was asked ', ' получает просьбу '):
                cases.append((who + link + end, f'{acc[0].upper() + acc[1:]} попросили предоставить важную должность, как только место освободится.'))
    for sender, verb in [('The merchant', 'Купец просит'), ('They', 'Они просят'), ('You', 'Вы просите')]:
        for link in (' asked me to obtain ', ' просит меня , чтобы добыть '):
            cases.append((sender + link + 'the treasure.', verb + ' меня добыть сокровище.'))
    for via, through in [('the hunter', 'охотника'), ('him', 'него'), ('her', 'неё'), ('the queen', 'королеву')]:
        for intro in ('Through ', 'Через '):
            cases.append((intro + via + ', I asked the captain to obtain the artifact.',
                          f'Через {through} я прошу капитана добыть артефакт.'))
    cases += [
        ('The guard says: Hello. The queen told me to ask the captain to obtain the treasure.',
         'Стражник: Здравствуйте. Королева велит мне попросить капитана добыть сокровище.'),
        ('I told the hunter to ask the merchant to obtain the artifact.', 'Я велю охотнику попросить купца добыть артефакт.'),
        ('I asked the guard to tell the captain to obtain the treasure.',
         'Я прошу стражника передать капитану поручение — добыть сокровище.'),
        ('I engaged Hunter to obtain the treasure.', 'Я нанимаю того, кого зовут Hunter. Задача — добыть сокровище.'),
        ('I asked the hunter to grant an important position.', 'Я прошу охотника предоставить важную должность.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('I asked whether you could help.', 'I asked the queen to stay.', 'Through the door.',
                   'I told the story of the moon.', 'I engaged a thread.', 'I told the guard to tell.',
                   'I told the captain to obtain a better understanding.', 'The guard told me to tell the song.',
                   '«I asked the hunter to obtain the artifact.»', 'Through the guard, I told a joke.'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Hires, instructions, messages and requests through intermediaries:', len(cases))


def hired_tasks(grammar, tr):
    # L10992–11006. DF may have already translated the join, or either
    # participant. The task belongs to the speaker, not the person hiring them.
    cases = []
    employers = [
        ('The queen', 'Королева', 'поручает'), ('The captain', 'Капитан', 'поручает'),
        ('They', 'Они', 'поручают'), ('You', 'Вы', 'поручаете'), ('She', 'Она', 'поручает'),
        ('The Синие Мечи', '«Синие Мечи»', 'поручают'), ('Hunter', 'Hunter', 'поручает'),
    ]
    tasks = [
        ('frame', 'подставить', 'the merchant', 'купец', 'купца'),
        ('frame', 'подставить', 'her', 'она', 'её'),
        ('abduct', 'похитить', 'the queen', 'королева', 'королеву'),
        ('abduct', 'похитить', 'the hunter', 'охотник', 'охотника'),
        ('assassinate', 'убить', 'the guard', 'стражник', 'стражника'),
        ('infiltrate', 'внедриться в', 'the Синие Мечи', 'Синие Мечи', 'сообщество «Синие Мечи»'),
        ('sabotage the activities of', 'сорвать планы', 'the merchant', 'купец', 'купца'),
        ('sabotage the activities of', 'сорвать планы', 'the Синие Мечи', 'Синие Мечи', 'сообщества «Синие Мечи»'),
        ('obtain', 'добыть', 'the treasure', 'сокровище', 'сокровище'),
        ('obtain', 'добыть', 'the artifact Слеза Леса', 'артефакт Слеза Леса', 'артефакт «Слеза Леса»'),
    ]
    for sender, who, verb in employers:
        for en, ru, original, native, target in tasks:
            for join in (' engaged me to ' + en, ' поручает мне ' + ru):
                for slot in (original, native):
                    cases.append((f'{sender}{join} {slot}.', f'{who} {verb} мне {ru} {target}.'))
    for intro in ('I decided to frame ', 'Я решаю подставить '):
        for source, target in [('the hunter', 'охотника'), ('гоблин', 'гоблина'), ('him', 'его'),
                               ('Hunter', 'того, кого зовут Hunter'), ('Урист', 'того, кого зовут Урист')]:
            cases.append((intro + source + '.', 'Я решаю подставить ' + target + '.'))
    cases += [
        ('The guard says: Hello. The queen engaged me to frame the merchant.',
         'Стражник: Здравствуйте. Королева поручает мне подставить купца.'),
        ('королева поручает мне похитить охотник.', 'Королева поручает мне похитить охотника.'),
        ('The merchant engaged me to obtain the missing artifact.', 'Купец поручает мне добыть пропавший артефакт.'),
        ('The queen engaged me to frame the hunter Урист.', 'Королева поручает мне подставить охотника по имени Урист.'),
        ('They engaged me to frame Hunter.', 'Они поручают мне подставить того, кого зовут Hunter.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('The queen engaged me to perform.', 'I decided to frame a painting.', 'I decided to frame «Help!».',
                   'The queen engaged me to frame.', 'I decided to frame the unknown one.', 'I am engaged to the king.',
                   'The captain engaged me to obtain something unusual.', '«The queen engaged me to frame the merchant.»'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Reported tasks with employer, speaker and target:', len(cases))


def wound_reports(tr):
    # N03-1142/43 and 1784/85. Reports and inspection share the same
    # handler even when the game already substituted the possessive.
    cases = [
        ('Его forehead is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
        ('Его лоб is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
        ('Your right arm has a compound fracture.', 'У вас открытый перелом правой руки.', 'Открытый перелом правой руки.'),
        ('Её левые истинные рёбра have compound fractures.', 'У неё открытые переломы левых истинных рёбер.',
         'Открытые переломы левых истинных рёбер.'),
        ('Ее правая голень has a compound fracture.', 'У неё открытый перелом правой голени.',
         'Открытый перелом правой голени.'),
        ('Его левая кисть слегка опух.', 'У него слегка опухла левая кисть.', 'Левая кисть слегка опухла.'),
        ('Ваши ступни сильно распух.', 'У вас сильно распухли ступни.', 'Ступни сильно распухли.'),
        ('Её правое ухо раздут.', 'У неё опухло правое ухо.', 'Правое ухо опухло.'),
        ('His left forearm has a compound fracture.', 'У него открытый перелом левого предплечья.',
         'Открытый перелом левого предплечья.'),
        ('His forehead is bruised.  Её правое ухо раздут.', 'У него ушиблен лоб.  У неё опухло правое ухо.',
         'Лоб ушиблен.  Правое ухо опухло.'),
    ]
    for compact in (False, True):
        for raw, long, short in cases:
            expected = enc(short if compact else long)
            assert tr[b'wound_text'](enc(raw), compact) == expected, raw
            result = tr[b'announcement'](enc(raw), compact)
            assert result == expected, (raw, compact, dec(result), dec(expected))
            assert tr[b'announcement'](result, compact) == expected, (raw, compact)
    for raw in ('Его талисман is bruised.', 'Его лоб украшает венок.', '«Его лоб is bruised.»',
                'Your stomach has a compound fracture.', 'Её правое ухо на портрете.',
                'His left hand has a compound fracture of the wrist.', 'His left glove is swollen.'):
        assert tr[b'announcement'](enc(raw)) == enc(raw), raw
    print('Inspection and announcements: 10 full and compact reports, 7 exclusions')


def animosity(grammar, tr):
    cases = []
    for target, obj, subject, pred in [
        ('him', 'его', 'Он', 'нравился'), ('her', 'её', 'Она', 'нравилась'),
        ('you', 'вас', 'Вы', 'нравились'), ('them', 'их', 'Они', 'нравились'),
        ('the queen', 'королеву', 'Королева', 'нравилась'), ('the hunter', 'охотника', 'Охотник', 'нравился'),
        ('my sister', 'свою сестру', 'Моя сестра', 'нравилась'),
        ('мой брат', 'своего брата', 'Мой брат', 'нравился'),
        ('ваша дочь', 'вашу дочь', 'Ваша дочь', 'нравилась'),
    ]:
        for verb in ('I hate ', 'Я ненавижу ', 'I ненавидеть '):
            for tail in (' with every fiber of my being', ' каждой клеточкой моего существа'):
                cases.append((verb + target + tail + '!', 'Я всей душой ненавижу ' + obj + '!'))
        for verb in ('I loathe ', 'I ненависть '):
            cases.append((verb + target + '.', 'Терпеть не могу ' + obj + '.'))
        for verb in ('I never liked ', 'I никогда не любил '):
            for tail in ('', ', and now we can all see why', ', и теперь мы видим почему'):
                end = ', и теперь всем понятно почему.' if tail else '.'
                cases.append((verb + target + tail + '.', f'{subject} мне никогда не {pred}' + end))
    cases += [
        ('The guard says: I hate the queen.', 'Стражник: Я ненавижу королеву.'),
        ('Урист: Я ненавижу мой сестра.', 'Урист: Я ненавижу свою сестру.'),
        ('I hate Hunter.', 'Я ненавижу того, кого зовут Hunter.'),
        ('I hate you.', 'Я ненавижу вас!'),
        ('Урист: «I never liked him.»', 'Урист: «I never liked him.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('I hate this rain.', 'I hate «Hunter».', 'I never liked the idea of a guild.',
                'I loathe your commentary.', 'Я ненавижу холодную погоду.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Reactions to companions, pronouns and familiar roles:', len(cases))


def companions(grammar, tr):
    cases = []
    for subject, ru, female in [('He', 'Он', False), ('She', 'Она', True), ('The queen', 'Королева', True),
                                ('The king', 'Король', False), ('Hunter', 'Hunter', False), ('Урист', 'Урист', False)]:
        for en, native, male, woman in [
            ('my traveling companion', 'мой спутник', 'мой спутник', 'моя спутница'),
            ('my apprentice', 'мой ученик', 'мой ученик', 'моя ученица'),
            ('my former apprentice', 'мои бывший ученик', 'мой бывший ученик', 'моя бывшая ученица'),
            ('my former master', 'мой бывший хозяин', 'мой бывший наставник', 'моя бывшая наставница'),
            ('my partner', 'мой партнер', 'мой партнёр', 'моя партнёрша'),
            ('my lover', 'мой возлюбленный', 'мой возлюбленный', 'моя возлюбленная'),
            ('a kindred spirit', 'родная душа', 'родственная мне душа', 'родственная мне душа'),
            ('a close friend', 'близкий друг', 'мой близкий друг', 'моя близкая подруга'),
            ('a friend', 'друг', 'мой друг', 'моя подруга'),
            ('my enemy', 'мой враг', 'мой враг', 'мой враг'),
            ('a monster', 'монстр', 'чудовище', 'чудовище'),
            ('an intruder', 'нарушитель', 'незваный гость', 'незваная гостья'),
            ('a hero', 'герой', 'герой', 'героиня'),
            ('a great hero', 'великий герой', 'великий герой', 'великая героиня'),
            ('a legendary hero', 'легендарный герой', 'легендарный герой', 'легендарная героиня'),
        ]:
            role = woman if female else male
            for tail in (en, native):
                cases.append((f'{subject} is {tail}.', f'{ru} — {role}.'))
            if en in ('a friend', 'a kindred spirit', 'a close friend'):
                for suffix in (', but that bond seems so thin now.', ', но эта связь истончается.'):
                    cases.append((f'{subject} is {en}' + suffix, f'{ru} — {role}, но теперь нас почти ничего не связывает.'))
            if en in ('my partner', 'my traveling companion'):
                for suffix in (', but it means nothing now.', ', но теперь это ничего не значит.'):
                    cases.append((f'{subject} is {en}' + suffix, f'{ru} — {role}, но теперь это ничего не значит.'))
    cases += [
        ('The guard says: Hello. She is my traveling companion.', 'Стражник: Здравствуйте. Она — моя спутница.'),
        ('You are my traveling companion.', 'Вы — мой спутник.'),
        ('Вы are мой ученик.', 'Вы — мой ученик.'),
        ('She is my friend.', 'Она — моя подруга.'),
        ('It is my misfortune that the queen is my enemy.', 'К моему несчастью, королева — мой враг.'),
        ('На мою беду Hunter is мой враг.', 'К моему несчастью, Hunter — мой враг.'),
        ('Урист: «She is my former apprentice.»', 'Урист: «She is my former apprentice.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('He is a hero of the story.', 'The book is a close friend.', 'She is my Apprentice.',
                '«Hunter» is a friend.', 'They are a legendary hero.', 'You are a friend of the queen.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Companions, friends, apprentices and heroes:', len(cases))


def last_sighting(grammar, tr):
    cases = []
    for heard, lead in [(True, 'По последним слухам, эта вещь была '),
                        (False, 'В последний раз мне довелось видеть эту вещь ')]:
        for start in (('Last I heard, it was in ', 'По слухам, это было в поселении ') if heard else
                      ('Last I saw, it was in ', 'В последний раз мне попадалось это в поселении ')):
            for site, ru in [
                ('the fortress', 'в крепости'), ('крепость', 'в крепости'), ('the forest', 'в лесу'),
                ('the market', 'на рынке'), ('рынок', 'на рынке'), ('the library', 'в библиотеке'),
                ('Тихокирка', 'в поселении «Тихокирка»'), ('Синий Камень', 'в поселении «Синий Камень»'),
            ]:
                cases.append((start + site + '.', lead + ru + '.'))
        for start in (('Last I heard, it was held by ', 'Мне говорили, что последний владелец — ') if heard else
                      ('Last I saw, it was held by ', 'На моих глазах этим владел ')):
            for owner, gen in [
                ('the hunter', 'охотника'), ('the queen', 'королевы'), ('королева', 'королевы'),
                ('my sister', 'моей сестры'), ('your mother', 'вашей матери'), ('мой дочь', 'моей дочери'),
                ('him', 'него'), ('her', 'неё'), ('me', 'меня'), ('you', 'вас'), ('them', 'них'),
                ('Урист', 'того, кого зовут Урист'), ('Hunter', 'того, кого зовут Hunter'),
            ]:
                cases.append((start + owner + '.', lead + 'у ' + gen + '.'))
    cases += [
        ('The farmer says: Hello. Last I heard, it was held by the merchant.',
         'Фермер: Здравствуйте. По последним слухам, эта вещь была у купца.'),
        ('The bard says: Last I saw, it was in the market.', 'Бард: В последний раз мне довелось видеть эту вещь на рынке.'),
        ('Урист: На моих глазах этим владел королева.', 'Урист: В последний раз мне довелось видеть эту вещь у королевы.'),
        ('Урист: «Last I heard, it was held by Hunter.»', 'Урист: «Last I heard, it was held by Hunter.»'),
        ('Last I heard, you held it.', 'Говорят, в последний раз это было у вас.'),
        ('Last I remember, I had it.', 'Насколько я помню, это было у меня.'),
        ('Last I heard, I had it.', 'Говорят, в последний раз это было у меня.'),
        ('I have no idea where it is.', 'Понятия не имею, где это.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('Last I saw, it was held by «the queen».', 'Last I heard, it was in a strange land to the west.',
                'Last I heard, it was held by the queen or the king.', 'Мне говорили, что последний владелец — мой сосед.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Last sighting, hearsay, place and holder:', len(cases))


def family_lament(grammar, tr):
    cases = []
    for opening in ('It pains me all the more, for the foul villain ',
                    'Что делает мне ещё больнее, этот бесчестный злодей '):
        for name in ('Hunter', 'Урист', 'Ког Корономашинов'):
            for verb in (' was once ', ' был когда-то '):
                for mine in ('my own ', 'мой '):
                    for kin, who, past, role in [
                        ('brother', 'этот злодей', 'был', 'моим братом'),
                        ('сестра', 'эта злодейка', 'была', 'моей сестрой'),
                        ('mother', 'эта злодейка', 'была', 'моей матерью'),
                        ('друг', 'этот злодей', 'был', 'моим другом'),
                    ]:
                        cases.append((opening + name + verb + mine + kin + '.',
                                      f'Мне тем больнее, что {who} {name} когда-то {past} {role}.'))
    for openings, who in [(('This vile fiend ', 'Этот мерзкий злодей '), 'Этот изверг'),
                          (('This bloodsucking fiend ', 'Этот кровососущий злодей '), 'Этот кровопийца')]:
        for start in openings:
            for verb, act in [
                ('has even killed ', 'убил даже '), ('даже убил ', 'убил даже '),
                ('even murdered ', 'убил даже '), ('ровный убил ', 'убил даже '),
                ('even убил ', 'убил даже '), ('ровный murdered ', 'убил даже '),
                ('has killed ', 'убил '), ('murdered ', 'убил '), ('убил ', 'убил '),
            ]:
                for target, ru in [
                    ('my own mother', 'мою мать'), ('my brother', 'моего брата'),
                    ('мой сестра', 'мою сестру'), ('my own сводный брат', 'моего сводного брата'),
                    ('our child', 'нашего ребёнка'), ('the queen', 'королеву'), ('him', 'его'),
                ]:
                    cases.append((start + verb + target + '!', who + ' ' + act + ru + '!'))
            for en, native, ru in [
                ('profaned our homes', 'осквернил наши дома', 'осквернил наши дома'),
                ('stole our treasures', 'украл наши сокровища', 'похитил наши сокровища'),
                ('devoured our livestock', 'пожирал наш скот', 'сожрал наш скот'),
            ]:
                for deed in (en, native):
                    cases.append((start + deed + '.', who + ' ' + ru + '.'))
    cases += [
        ('The hunter says: Hello. This vile fiend has killed my own mother.',
         'Охотник: Здравствуйте. Этот изверг убил мою мать.'),
        ('This bloodsucking fiend has even killed Hunter!', 'Среди жертв этого кровопийцы даже Hunter!'),
        ('Урист: Этот мерзкий злодей ровный убил мой дочь.', 'Урист: Этот изверг убил даже мою дочь.'),
        ('The queen says: This vile fiend stole our treasures.  It pains me all the more, for the foul villain Hunter was once my own brother.',
         'Королева: Этот изверг похитил наши сокровища. Мне тем больнее, что этот злодей Hunter когда-то был моим братом.'),
        ('Урист: «This vile fiend has killed my brother.»', 'Урист: «This vile fiend has killed my brother.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('This vile fiend murdered the meaning of the poem.', 'This vile fiend has killed «Hope».',
                'The villain Урист was once my own father.', 'Этот ровный камень был когда-то мой.',
                'It pains me all the more, for the foul villain «Hunter» was once my own brother.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Accounts of a former family member and victims:', len(cases))


def missing_people(grammar, tr):
    cases = []
    for source, actor, lost, taken in [
        ('my sister', 'моя сестра', 'пропала', 'мою сестру'),
        ('your half-brother', 'ваш сводный брат', 'пропал', 'вашего сводного брата'),
        ('their father', 'их отец', 'пропал', 'их отца'),
        ('моя мать', 'моя мать', 'пропала', 'мою мать'),
        ('наш дедушка', 'наш дедушка', 'пропал', 'нашего дедушку'),
        ('the queen', 'королева', 'пропала', 'королеву'),
        ('the child', 'ребёнок', 'пропал', 'ребёнка'),
        ('he', 'он', 'пропал', 'его'), ('she', 'она', 'пропала', 'её'),
        ('they', 'они', 'пропали', 'их'),
    ]:
        plural = source == 'they'
        for start, lead in [('', ''), ('I hear that ', 'Говорят, '), ('Я слышал, что ', 'Говорят, ')]:
            who = source if start else source[0].upper() + source[1:]
            for tail in ((' are missing', ' have gone missing') if plural else (' is missing', ' has gone missing')):
                ru = lead + actor + ' ' + lost + '.'
                cases.append((start + who + tail + '.', ru[:1].upper() + ru[1:]))
            for tail in ((' were abducted', ' have been kidnapped') if plural else (
                    ' was abducted', ' was kidnapped', ' has been kidnapped', ' был похищен', ' был украден')):
                ru = lead + taken + ' похитили!'
                cases.append((start + who + tail + '!', ru[:1].upper() + ru[1:]))
    cases.extend([
        ('Hunter was abducted.', 'Жертва похищения — Hunter.'),
        ('The hunter says: Hello. My sister is missing.', 'Охотник: Здравствуйте. Моя сестра пропала.'),
        ('Урист: Мой брат был похищен.', 'Урист: Моего брата похитили.'),
        ('Your grandchild is missing.', 'Нет вестей о вашем внуке или вашей внучке.'),
        ('I hear that the treasure is missing.', 'Говорят, сокровище пропало.'),
        ('The treasure is missing!', 'Сокровище пропало!'),
        ('The merchant says: Your mother has been kidnapped!', 'Купец: Вашу мать похитили!'),
        ('Урист: «My sister is missing.»', 'Урист: «My sister is missing.»'),
    ])
    check_lines(tr[b'announcement'], cases)
    for raw in ('The treasure was kidnapped.', 'Светоч был украден.', 'My sister is missing a glove.',
                '«Hunter» was abducted.', 'The book was abducted.', 'My sister was abducted by a dragon.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Direct and reported disappearances and kidnappings:', len(cases))


def uncertain_kin(grammar, tr):
    # The unexpanded kinship slots can lack sex even when the subject provides it.
    cases = []
    for names, male, female, obj, prep, inst, gen, whose in [
        (('sibling',), 'мой брат', 'моя сестра', 'своего брата или свою сестру',
         'моём брате или моей сестре', 'с братом или сестрой',
         'моего брата или моей сестры', 'вашем брате или вашей сестре'),
        (('half-sibling', 'сводный брат или сестра'), 'мой сводный брат', 'моя сводная сестра',
         'своего сводного брата или свою сводную сестру', 'моём сводном брате или моей сводной сестре',
         'со сводным братом или сводной сестрой', 'моего сводного брата или моей сводной сестры',
         'вашем сводном брате или вашей сводной сестре'),
        (('grandchild',), 'мой внук', 'моя внучка', 'своего внука или свою внучку',
         'моём внуке или моей внучке', 'с внуком или внучкой', 'моего внука или моей внучки',
         'вашем внуке или вашей внучке'),
        (('grandparent', 'дедушка/бабушка'), 'мой дедушка', 'моя бабушка',
         'своего дедушку или свою бабушку', 'моём дедушке или моей бабушке',
         'с дедушкой или бабушкой', 'моего дедушки или моей бабушки', 'вашем дедушке или вашей бабушке'),
    ]:
        for noun in names:
            for subject, ru, kin in [
                ('She', 'Она', female), ('He', 'Он', male),
                ('The queen', 'Королева', female), ('The king', 'Король', male),
                ('Hunter', 'Hunter', male + ' или ' + female),
            ]:
                cases.append((f'{subject} is my {noun}.', f'{ru} — {kin}.'))
            cases += [
                (f'I am looking for my {noun}.', f'Я ищу {obj}.'),
                (f'What can you tell me about my {noun}?', f'Что вы можете рассказать о {prep}?'),
                (f'I hear that your {noun} is missing.', f'Говорят, нет вестей о {whose}.'),
                (f'My {noun} is dead.', gen.capitalize() + ' уже нет в живых.'),
                (f'I am reunited with my {noun}.', f'Мы {inst} снова вместе.'),
                (f'I was reunited with my {noun}.', f'Мы {inst} снова встретились.'),
                (f'I found my {noun} dead.', 'Мне довелось найти тело ' + gen.replace('моего ', 'своего ').replace('моей ', 'своей ') + '.'),
            ]
    cases += [
        ('The queen says: Hello. He is my sibling.', 'Королева: Здравствуйте. Он — мой брат.'),
        ('I am looking for my близкий родственник.', 'Я ищу своего близкого родственника.'),
        ('I am on a mission from my близкий родственник.', 'У меня поручение от моего близкого родственника.'),
        ('I am looking for наша сестра.', 'Я ищу нашу сестру.'),
        ('I am looking for наш дедушка.', 'Я ищу нашего дедушку.'),
        ('She is my spouse.', 'Она — моя жена.'),
        ('He is my parent.', 'Он — мой отец.'),
        ('She is my child.', 'Она — моя дочь.'),
        ('She is my внук.', 'Она — моя внучка.'),
        ('Она is my близкий родственник.', 'Она — моя сестра.'),
        ('The queen is my родитель.', 'Королева — моя мать.'),
        ('The king is my супруг.', 'Король — мой муж.'),
        ('He is my ребёнок.', 'Он — мой сын.'),
        ("I'm going to the village to move into my new home with my half-brother.",
         'Я иду в деревню, чтобы поселиться в новом доме вместе со сводным братом.'),
        ('My grandchild was expelled.', 'Моего внука или мою внучку изгнали.'),
        ('My дедушка/бабушка was expelled.', 'Моего дедушку или мою бабушку изгнали.'),
        ('I am looking for my half-brother.', 'Я ищу своего сводного брата.'),
        ('I hear that your parent is missing.', 'Говорят, ваш родитель пропал.'),
        ('I am looking for my внук.', 'Я ищу своего внука.'),
        ('Урист: «She is my sibling.»', 'Урист: «She is my sibling.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('I am looking for my sibling group.', 'The book is my grandparent.', '«She» is my sibling.',
                'He is my Sibling.', 'She is my «half-sibling».'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Kinship with and without a known sex:', len(cases))


def commissions(grammar, tr):
    cases = []
    for name, nom, to, gen, after, plural in [
        ('the queen', 'королева', 'королеве', 'королевы', 'королеве', False),
        ('the king', 'король', 'королю', 'короля', 'королю', False),
        ('the captain', 'капитан', 'капитану', 'капитана', 'капитану', False),
        ('the merchant', 'купец', 'купцу', 'купца', 'купцу', False),
        ('the Синие Мечи', '«Синие Мечи»', 'сообществу «Синие Мечи»', 'сообщества «Синие Мечи»',
         'сообществу «Синие Мечи»', True),
        ('she', 'она', 'ей', 'неё', 'ней', False),
        ('they', 'они', 'им', 'них', 'ним', True),
        ('Hunter', 'Hunter', 'тому, кого зовут Hunter', 'того, кого зовут Hunter', 'тому, кого зовут Hunter', False),
    ]:
        who = nom[0].upper() + nom[1:]
        head = name[0].upper() + name[1:]
        for raw in ('I serve ', 'Я служу '):
            cases.append((raw + name + '.', 'Я служу ' + to + '.'))
        for intro in ('I have no master, but ', 'У меня нет господина, но '):
            for tail in (' sometimes has need for my services.', ' порой нуждается в моих услугах.'):
                cases.append((intro + name + tail, f'Я никому не служу, но порой мои услуги нужны {to}.'))
        for intro in ('I do not know!  My instructions come from ', 'Не знаю! Мне передаёт указания '):
            verb = 'дают' if plural else 'даёт'
            cases.append((intro + name + '.', f'Не знаю! Указания мне {verb} {nom}.'))
        for intro in ('I demand a portion of the official funds from ', 'Я требую часть казённых средств у '):
            cases.append((intro + name + '.', f'Я требую у {gen} часть казённых средств.'))
        for tail in (' demands a portion of my official funds.', ' требует часть вверенных мне казённых средств.'):
            verb = 'требуют' if plural else 'требует'
            cases.append((head + tail, f'{who} {verb} часть вверенных мне казённых средств.'))
        for tail in (' asks that I look past illicit acts in my official capacities.',
                     ' просит меня по долгу службы закрывать глаза на беззаконие.'):
            verb = 'просят' if plural else 'просит'
            cases.append((head + tail, f'{who} {verb} меня при исполнении обязанностей закрывать глаза на беззаконие.'))
        for intro in ('I asked that ', 'Я попросил, чтобы '):
            for tail in (' look past illicit acts.', ' закрыть глаза на беззаконие.'):
                cases.append((intro + name + tail, f'У меня была просьба к {after} — закрыть глаза на беззаконие.'))
        for intro in (' sent me to ', ' поручает мне '):
            verb = 'поручают' if plural else 'поручает'
            for command in ('demand a portion of the official funds from the captain',
                            'потребовать часть казённых средств у the captain'):
                cases.append((head + intro + command + '.', f'{who} {verb} мне потребовать у капитана часть казённых средств.'))
            for command in ('ask that the captain look past illicit acts', 'попросить, чтобы the captain закрыть глаза на беззаконие'):
                cases.append((head + intro + command + '.', f'{who} {verb} мне попросить капитана закрыть глаза на беззаконие.'))
    cases += [
        ('I sent the captain to demand a portion of the official funds from the queen.',
         'Моё поручение капитану — потребовать у королевы часть казённых средств.'),
        ('I sent the queen to ask that the king look past illicit acts.',
         'Моё поручение королеве — попросить короля закрыть глаза на беззаконие.'),
        ('The guard says: Hello. I do not know!  My instructions come from the queen. I serve the king.',
         'Стражник: Здравствуйте. Не знаю! Указания мне даёт королева. Я служу королю.'),
        ('I serve no one.', 'Я никому не служу.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('I serve on a ship.', 'I sent an unknown message.', 'I asked that you stay.',
                   'The queen sent me to another country.', 'I serve «Help!».', '«I serve the king.»'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Service, intermediaries and orders involving officials:', len(cases))


def quest_answers(grammar, tr):
    cases = []
    for lead in ('I cannot lay a quest on you. I merely ask that you serve ',
                 'Я не в силах дать вам задание. Лишь прошу служить '):
        for end in (' in a way that suits you.', ' так, как сочтёте нужным.'):
            for who, obj in [
                ('the queen', 'королеве'), ('королева', 'королеве'), ('me', 'мне'), ('her', 'ей'),
                ('the high priest', 'верховному жрецу'), ('your mother', 'своей матери'),
                ('the deity', 'божеству'), ('the gods', 'богам'), ('народ', 'народу'),
                ('our people', 'нашему народу'), ('the Дети Холмов', 'группе «Дети Холмов»'),
                ('Hunter', 'тому, кого зовут Hunter'), ('Урист', 'тому, кого зовут Урист'),
            ]:
                raw = lead + who + end
                result = 'Я не могу дать вам задание. Прошу лишь служить ' + obj + ' так, как сочтёте нужным.'
                brief = 'Задания нет. Служите ' + obj + ' как считаете нужным.'
                assert grammar[b'road_speech'](enc(raw), True) == enc(brief), raw
                cases.append((raw, result))
                cases.append(('Урист: Hello. ' + raw, 'Урист: Здравствуйте. ' + result))
    for lead in ('Blessed be ', 'Да будет благословен '):
        for tail in (' and the chosen!', ' и избранным!'):
            for actor, name in [('the queen', 'королева'), ('королева', 'королева'), ('the gods', 'боги'),
                                ('our people', 'наш народ'), ('Урист', 'Урист'), ('Hunter', 'Hunter')]:
                cases.append((lead + actor + tail + '  Of course.', f'Да будут благословенны {name} и избранные! Конечно.'))
    for start in ('I will', 'I shall', "I'll", 'Я'):
        for rest in (' not be able to guide you personally. It is the best I can do.',
                     ' не смогу проводить вас лично. Это всё, что я могу для вас сделать.'):
            cases.append(('The guide says: Hello. ' + start + rest,
                          'Проводник: Здравствуйте. Лично проводить вас я не смогу. Это всё, чем я могу помочь.'))
    check_lines(tr[b'announcement'], cases)
    for raw in ('I cannot lay a quest on you. I merely ask that you serve «Help!» in a way that suits you.',
                'Blessed be a book and the chosen!', 'Blessed be «Hunter» and the chosen!',
                'He will not be able to guide you personally. It is the best I can do.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Service, blessings and guide replies:', len(cases), 'lines, 52 compact variants')


def devotion(grammar, tr):
    cases = []
    for lead in ('Behold, mortal.', 'Внемли, смертный.'):
        for link in ('I am ', 'Я — '):
            for raw, who in [('a divine being', 'божество'), ('божественное создание', 'божество'),
                             ('Урист', 'Урист'), ('Hunter', 'Hunter'), ('the queen', 'королева')]:
                for ending in ('I know why you have come.', 'Я знаю, зачем вы пришли.'):
                    cases.append((f'{lead}  {link}{raw}.  {ending}',
                                  f'Внемлите, смертный. Я — {who}. Я знаю, зачем вы пришли.'))
    cases.extend([
        ('Урист: Hello. Behold, mortal. I am a divine being. I know why you have come.',
         'Урист: Здравствуйте. Внемлите, смертный. Я — божество. Я знаю, зачем вы пришли.'),
        ('Behold, mortal. I am the high priest.', 'Внемлите, смертный. Я — верховный жрец.'),
        ('This must be the will of Урист.', 'Наверное, этого и хочет Урист.'),
        ('This must be the will of the queen.', 'Должно быть, такова воля королевы.'),
        ('Должно быть, такова воля королева.', 'Должно быть, такова воля королевы.'),
        ('This must be the will of the gods.', 'Должно быть, такова воля богов.'),
        ('This must be the will of the people.', 'Должно быть, такова воля народа.'),
    ])
    for left, native, reason, question in [
        ('their oneness with the forest', 'их единстве с лес', 'их единения с лесом', 'об их единении с лесом'),
        ('their oneness with nature', 'их единстве с природа', 'их единения с природой', 'об их единении с природой'),
        ('their oneness with death', 'их единстве с смерть', 'их единения со смертью', 'об их единении со смертью'),
        ('their worship of the dragon', 'поклонении божеству дракон', 'их поклонения дракону', 'об их поклонении дракону'),
        ('their worship of Урист', 'поклонении божеству Урист', 'их поклонения божеству по имени Урист',
         'об их поклонении божеству по имени Урист'),
    ]:
        for natural in (True, False):
            a = 'the natural issue of ' if natural else 'the issue of '
            b = ('естественный ' if natural else '') + ('вопрос об ' if native.startswith('их') else 'вопрос о ')
            for src in [a + left, b + native]:
                lead = 'Как и следовало ожидать, всё' if natural else 'Всё'
                cases.append(('The trouble started because of ' + src + '.', lead + ' началось из-за ' + reason + '.'))
                add = 'Есть ещё и закономерный вопрос ' if natural else 'Есть ещё вопрос '
                cases.append(('There is also ' + src + '.', add + question + '.'))
    check_lines(tr[b'announcement'], cases)
    for raw in ('Behold, mortal. I am not here. I know why you have come.',
                'There is also the issue of their oneness with «the forest».',
                'The trouble started because of the issue of their worship of a book on the shelf.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Divine encounters and religious disputes:', len(cases))


def grievances(grammar, tr):
    # The executable sometimes supplies the genitive, sometimes the
    # nominative and sometimes leaves the cause in English.
    causes = [
        ("a formalized agreement", 'формального договора', 'официального соглашения'),
        ("torture", 'пытки', 'пыток'),
        ("the devouring of the bodies of sapient beings", 'пожирание трупов разумных существ',
         'пожирания тел разумных существ'),
        ("truthfulness", 'правдивости', 'правдивости'),
        ("the treatment of plants", 'обращение с растениями', 'того, как обращались с растениями'),
        ("the treatment of animals", 'обращение с животными', 'того, как обращались с животными'),
        ("a performance", 'выступление', 'выступления'),
        ("a special occasion", 'особый случай', 'особого случая'),
        ("a procession", 'процессия', 'шествия'),
        ("a competition", 'состязание', 'состязания'),
        ("an attack by a beast", 'нападение зверя', 'нападения зверя'),
        ("an act of theft", 'кража', 'кражи'),
        ("a previous insurrection", 'предыдущее восстание', 'прошлого восстания'),
        ("a journey", 'путешествие', 'путешествия'),
        ("a previous duel", 'предыдущий поединок', 'прошлого поединка'),
        ("a previous battle", 'предыдущее сражение', 'прошлого сражения'),
        ("an abduction", 'похищение', 'похищения'),
        ("a previous conquest", 'предыдущее завоевание', 'прошлого завоевания'),
        ("livestock ownership", 'собственности на скот', 'права собственности на скот'),
        ("rights-of-way", 'rights-of-way', 'права прохода'),
        ("a previous war", 'предыдущая война', 'прошлой войны'),
        ("general ill feelings over past historical events", 'общая неприязнь из-за прошлых исторических событий',
         'давних обид'),
        ("water rights", 'прав на воды', 'права пользоваться водой'),
        ("territory", 'территории', 'территории'),
        ("fishing rights", 'прав на рыбные ресурсы', 'права на рыбную ловлю'),
        ("grazing rights", 'прав на пастбища', 'права выпаса скота'),
        ("an incident involving a lost diplomat", 'происшествие с потерей дипломата',
         'исчезновения дипломата'),
        ("the adversary's abuse of the aggressor's fallen", 'осквернение противником павших в бою',
         'того, что противник надругался над телами воинов, павших при нападении'),
        ("an incident involving a trade caravan", 'происшествие с торговым караваном',
         'происшествия с торговым караваном'),
        ("a disagreement over prior treaties", 'разногласия по поводу предыдущих соглашений',
         'разногласий по поводу прежних договоров'),
        ("prior aggression by the adversary", 'прежняя агрессия со стороны противника',
         'прежней агрессии противника'),
        ("the adversary's refusal to form treaties", 'отказ противника заключать соглашение',
         'отказа противника заключать договоры'),
        ("a first contact that went horribly wrong", 'первый неудавшийся контакт',
         'того, что первый контакт обернулся бедой'),
        ("the adversary's inability to communicate and form treaties", 'неспособности противника к общению и заключению соглашений',
         'того, что противник не умеет вести переговоры и заключать договоры'),
        ("the display of war and hunting trophies", 'ведения войны и охоты за трофеями',
         'того, что военные и охотничьи трофеи выставили напоказ'),
        ("the disturbance of once-eternal rest", 'потревоженный покой, который мог быть вечным',
         'того, что нарушили вечный покой'),
        ("a desire to kill the living and any others in opposition", 'желание убивать все живое и все что противостоит',
         'желания убивать всех живых и любого, кто встанет на пути'),
        ("a coup", 'переворот', 'переворота'),
        ("the issue of their godlessness", 'проблемы с их безбожием', 'их безбожия'),
        ("a family matter", 'семейные дела', 'семейных дел'),
        ("a purge", 'чистка', 'чистки'),
        ("a ceremony", 'церемония', 'церемонии'),
        ("persecution", 'преследование', 'преследований'),
        ("a raid", 'набег', 'набега'),
    ]
    examples = []
    for en, native, reason in causes:
        for subject in dict.fromkeys((en, native)):
            for start in ('The trouble started because of ', 'Всё началось из-за '):
                examples.append((start + subject + '.', f'Всё началось из-за {reason}.'))
    for key, about in [
        ('water rights', 'о праве пользоваться водой'),
        ('прав на рыбные ресурсы', 'о праве на рыбную ловлю'),
        ('rights-of-way', 'о праве прохода'),
        ('territory', 'о территории'),
        ('the treatment of plants', 'о том, как обращаться с растениями'),
        ('обращение с животными', 'о том, как обращаться с животными'),
        ('livestock ownership', 'о том, кому принадлежит скот'),
        ('the display of war and hunting trophies', 'о том, стоит ли выставлять напоказ военные и охотничьи трофеи'),
        ('truthfulness', 'о правдивости'), ('torture', 'о пытках'),
        ('a formalized agreement', 'об официальном соглашении'),
        ('an incident involving a lost diplomat', 'об исчезновении дипломата'),
    ]:
        examples.append((f'The trouble started because of a dispute over {key}.', f'Всё началось со спора {about}.'))
        examples.append((f'Всё началось из-за a dispute over {key}.', f'Всё началось со спора {about}.'))
        examples.append((f'There is also a dispute over {key}.', f'Есть ещё и спор {about}.'))
    examples.extend([
        ('There is also a coup.', 'Есть ещё и переворот.'),
        ('Ещё здесь есть кража.', 'Есть ещё и кража.'),
        ('There is also a family matter.', 'Есть ещё и семейное дело.'),
        ('The trouble started because of a dispute over the ownership of the fortress.',
         'Всё началось со спора о том, кому принадлежит крепость.'),
        ('Всё началось из-за спор о том, кому принадлежит артефакт Светоч.',
         'Всё началось со спора о том, кому принадлежит артефакт «Светоч».'),
        ('There is also a dispute over the ownership of Rock and Stone.',
         'Есть ещё и спор о том, кому принадлежит «Rock and Stone».'),
        ('The farmer says: The trouble started because of an act of theft. There is also a raid.',
         'Фермер: Всё началось из-за кражи. Есть ещё и набег.'),
    ])
    check_lines(tr[b'announcement'], examples)
    for raw in ('The trouble started because of «a performance».', 'There is also a house.',
                'The trouble started because of a dispute over an unknown topic.',
                'There is also a dispute over the ownership of the hunter.',
                'Someone said: The trouble started because of a journey.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Diplomatic grievances, disputes and ownership:', len(examples))


def interference(grammar, tr):
    cases = []
    for src, person, arrived, target in [
        ('The hunter', 'Охотник', 'пришёл', 'этого труса'),
        ('The queen', 'Королева', 'пришла', 'эту трусиху'),
        ('The guard', 'Стражник', 'пришёл', 'этого труса'),
        ('The priestess', 'Жрица', 'пришла', 'эту трусиху'),
        ('She', 'Она', 'пришла', 'эту трусиху'),
    ]:
        for ending in (" came try to boss us around, but you'll teach that coward a lesson.",
                       " came to try to boss us around, but you'll teach that coward a lesson.",
                       ' является сюда и пытается нами помыкать. Проучите этого труса!'):
            cases.append((src + ending, f'{person} {arrived} сюда, чтобы нами помыкать. Проучите {target}!'))
    for src, who in [('The queen', 'Королева прислала'), ('The king', 'Король прислал'),
                     ('They', 'Они прислали'), ('Острые Клинки', 'Острые Клинки прислали'),
                     ('Урист', 'Урист — вот кто прислал')]:
        for sent in (' sent ', ' отправляет '):
            for target, whom in [('the hunter', 'охотника'), ('the bandits', 'бандитов'), ('her', 'её')]:
                for ending in (" to try to boss us around, but you'll show them the true nature of power.",
                               ' , чтобы нами помыкать. Покажите им, что такое подлинная власть.'):
                    cases.append((src + sent + target + ending, f'{who} {whom}, чтобы нами помыкать. '
                                  'Покажите им, что такое настоящая власть!'))
    cases.extend([
        ("Hunter came try to boss us around, but you'll teach that coward a lesson.",
         'Hunter — вот кто явился сюда, чтобы нами помыкать. Проучите эту трусливую особу!'),
        ("The queen sent Урист to try to boss us around, but you'll show them the true nature of power.",
         'Королева прислала посланца по имени Урист, чтобы нами помыкать. Покажите им, что такое настоящая власть!'),
        ('Урист: Hello. The queen является сюда и пытается нами помыкать. Проучите этого труса!',
         'Урист: Здравствуйте. Королева пришла сюда, чтобы нами помыкать. Проучите эту трусиху!'),
    ])
    check_lines(tr[b'announcement'], cases)
    for raw in ('I sent a letter.', "I heard the king came try to boss us around, but you'll teach that coward a lesson.",
                "The queen sent «Hunter» to try to boss us around, but you'll show them the true nature of power."):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Quest issuers, envoys and threats:', len(cases))


def orders(grammar, tr):
    cases = []
    for label, subject in [('the Blue Blades', 'группу «Blue Blades»'), ('Острые Клинки', 'группу «Острые Клинки»'),
                           ('Стража Холмов', 'группу «Стража Холмов»'), ('', 'эту группу')]:
        for first in ('The group', 'Группа'):
            name = (first + ' ' + label).rstrip()
            for end in ('must be driven off or subjugated.', 'должна быть отогнана или покорена.'):
                cases.append((f'{name} {end}', 'Нужно изгнать или подчинить ' + subject + '.'))
            for end in ('could afford to learn a lesson or two, though open conflict would be unwise.',
                        'могла бы получить хороший урок, хотя идти на открытый конфликт было бы неразумно.'):
                cases.append((f'{name} {end}', 'Стоит проучить ' + subject +
                              ', хотя идти на открытый конфликт было бы неразумно.'))
    for alias in ('from their home at ', 'из их родного поселения '):
        for suffix, result in [
            ('These outlaws must be punished.', 'Надо наказать этих разбойников.'),
            ('Эти преступники должны быть наказаны.', 'Надо наказать этих разбойников.'),
            ('Their aggressive order must not be allowed to flourish.', 'Нельзя дать их воинственному ордену набрать силу.'),
            ('Нельзя позволить процветать их агрессивному порядку.', 'Нельзя дать их воинственному ордену набрать силу.'),
            ('These criminals have been allowed to thrive for too long.', 'Этим преступникам слишком долго давали волю.'),
            ('Эти преступники слишком долго гуляют на свободе.', 'Этим преступникам слишком долго давали волю.'),
        ]:
            cases.append((f'You must drive the bandits {alias}Тихокирка.  {suffix}',
                          'Прогоните бандитов из их родного поселения «Тихокирка». ' + result))
    cases.extend([
        ('You must drive them from their home at the village.', 'Прогоните их из родной деревни.'),
        ('You must drive the ruffians of the Чёрный Клинок from their home at the fortress.',
         'Прогоните из их родной крепости головорезов шайки «Чёрный Клинок».'),
        ('Вам предстоит изгнать головорезы из их родного поселения Красная Скала.',
         'Прогоните головорезов из их родного поселения «Красная Скала».'),
    ])
    check_lines(tr[b'announcement'], cases)
    for raw in ('The group «a title» must be driven off or subjugated.', 'The group of guards must be driven off or subjugated.',
                'You must drive them from their home at the hunting lodge in a town.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Conflicts, groups and the location of their homes:', len(cases))


def leaders(grammar, tr):
    cases = []
    for name in ('Урист', 'Hunter', 'Ког Корономашинов'):
        for family, role, kin in [
            ('sister', 'предводительница', 'моя сестра'), ('mother', 'предводительница', 'моя мать'),
            ('brother', 'предводитель', 'мой брат'), ('uncle', 'предводитель', 'мой дядя'),
            ('дочь', 'предводительница', 'моя дочь'), ('father', 'предводитель', 'мой отец'),
        ]:
            for start in ('Be careful, for their leader ', 'Будьте осторожны. Их предводитель '):
                cases.append((f'{start}{name} is my {family}.', f'Будьте осторожны. Их {role} {name} — {kin}.'))
            for start in ('It does not help matters that their leader ',
                          'Дело осложняется ещё и тем, что их предводитель '):
                cases.append((f'{start}{name} is my {family}.', f'Дело осложняется тем, что их {role} {name} — {kin}.'))
    cases.extend([
        ('The queen is my sister.', 'Королева — моя сестра.'),
        ('Hunter is my brother.', 'Hunter — мой брат.'),
        ('She is my aunt.', 'Она — моя тётя.'),
        ('This is my father.', 'Это мой отец.'),
        ('The hunter says: Hello. Be careful, for their leader Урист is my brother.',
         'Охотник: Здравствуйте. Будьте осторожны. Их предводитель Урист — мой брат.'),
    ])
    check_lines(tr[b'announcement'], cases)
    for raw in ('A bow is my weapon.', 'Be careful, for their leader «Hunter» is my brother.',
                'He says Hunter is my brother.', 'This is my book.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Leaders and family ties:', len(cases))


def field_orders(grammar, tr):
    labels = []
    for head in ('Order listener to ', 'Приказать '):
        for command in ('drive ', 'отбить '):
            for target, enemy in [('the goblins', 'гоблинов'), ('the bandits', 'бандитов'), ('them', 'их'),
                                  ('the dragon', 'дракона'), ('the monster', 'чудовище'),
                                  ('the hunter', 'охотника'), ('Hunter', 'врага по имени Hunter')]:
                for source, place in [('the town', 'из города'), ('our village', 'из нашей деревни'),
                                      ('the forest', 'из леса'), ('the bridge', 'с моста'),
                                      ('the market', 'с рынка'), ('Красный Холм', 'из местности «Красный Холм»')]:
                    labels.append((115, head + command + target + ' out of ' + source,
                                   f'Приказать прогнать {enemy} {place}'))
        for command in ('drive the forces of ', 'отбить войска '):
            for target, army in [('the queen', 'войска королевы'), ('the goblins', 'войска гоблинов'),
                                 ('the Синие Мечи', 'войска сообщества «Синие Мечи»'),
                                 ('her', 'её войска'), ('them', 'их войска')]:
                for source, place in [('the fortress', 'из крепости'), ('the tower', 'из башни'),
                                      ('the town', 'из города'), ('the hillock', 'с пригорка')]:
                    labels.append((115, head + command + target + ' out of ' + source,
                                   f'Приказать вытеснить {army} {place}'))
        for target, whom in [('the monster', 'чудовище'), ('the dragon', 'дракона'), ('the bandits', 'бандитов'),
                             ('the dwarf necromancer', 'дварфа-некроманта'), ('the troll', 'тролля')]:
            labels.append((115, head + 'kill ' + target, 'Приказать убить ' + whom))
    for head in ('Give an order based on ', 'Дать приказ на основании '):
        for raw in ('the agreement', 'agreement', 'договор'):
            labels.append((115, head + raw, 'Отдать приказ по условиям договора'))
    check_topics(grammar, tr, labels)
    for label in ('Order listener to drive the bandits out of ', 'Order listener to drive away',
                  'Order listener to kill time', 'Order listener to drive the forces of «Help!» out of the town',
                  'Give an order based on nothing useful', 'Приказать прогнать гоблинов из крепости'):
        assert grammar[b'route_topic'](enc(label)) is None, label
    print('Orders to companions and the places to defend:', len(labels))


def political_topics(grammar, tr):
    labels = []
    for a, b, result in [
        ('the king', 'the queen', 'королём и королевой'),
        ('the Дети Холмов', 'the Стража Холмов', 'сообществами «Дети Холмов» и «Стража Холмов»'),
        ('the Sun and Moon', 'them', 'сообществом «Sun and Moon» и ними'),
        ('our people', 'the hunter', 'нашим народом и охотником'),
    ]:
        for start in ('Go into ', 'Зайти в '):
            for link in ("'s relationship with ", 'отношения с ', ' отношения с '):
                labels.append((115, start + a + link + b, 'Рассказать об отношениях между ' + result))
    for src, subject, verb in [
        ('the queen', 'королева', 'удерживает'), ('them', 'они', 'удерживают'),
        ('the Дети Холмов', '«Дети Холмов»', 'удерживают'), ('our people', 'наш народ', 'удерживает'),
        ('the Лесная Лига', 'сообщество «Лесная Лига»', 'удерживает'), ('we', 'мы', 'удерживаем'),
    ]:
        for head in ('Summarize the hold of ', 'Рассказать о владельцах '):
            for tail in (' on its territory', ' на территории'):
                labels.append((115, head + src + tail, f'Рассказать, насколько прочно {subject} {verb} свои земли'))
    for src, army, attack, opponent in [
        ('the queen', 'войска королевы', 'нападения королевы', 'королевы'),
        ('the goblins', 'войска гоблинов', 'нападения гоблинов', 'гоблинов'),
        ('гоблины', 'войска гоблинов', 'нападения гоблинов', 'гоблинов'),
        ('the Дети Холмов', 'войска сообщества «Дети Холмов»', 'нападения сообщества «Дети Холмов»', 'сообщества «Дети Холмов»'),
        ('her', 'её войска', 'её нападения', 'неё'),
        ('them', 'их войска', 'их нападения', 'них'),
        ('us', 'наши войска', 'нашего нападения', 'нас'),
    ]:
        for head in ('Summarize the local disposition of the forces of ', 'Рассказать о расположении войск '):
            labels.append((115, head + src, 'Рассказать, где здесь стоят ' + army))
        for head in ('Describe the refugees created by the attack of ', 'Рассказать о беженцах от атаки '):
            labels.append((115, head + src, 'Рассказать о беженцах после ' + attack))
            labels.append((115, head + src + ' on the village', 'Рассказать о беженцах после ' + attack + ' на деревню'))
        for head in ('Summarize your views on the opposition to ', 'Рассказать о ваших взглядах на оппозицию к '):
            labels.append((115, head + src, 'Высказать мнение о тех, кто выступает против ' + opponent))
    for head in ('Summarize your views on ', 'Рассказать о своих взглядах на '):
        for raw, topic in [('the hunter', 'об охотнике'), ('the merchant', 'о купце'), ('the occupation', 'об оккупации'),
                           ('me', 'обо мне'), ('the fortress', 'о крепости'), ('the queen', 'о королеве')]:
            labels.append((115, head + raw, 'Высказать своё мнение ' + topic))
    labels.append((115, 'Describe the refugees created by the attack of the fortress',
                   'Рассказать о беженцах после нападения на крепость'))
    check_topics(grammar, tr, labels)
    for raw in ('Go into the store', 'Go into the army', "Go into the unknown role's relationship with her",
                'Summarize your views on «the hunter»', 'Summarize the hold of the bridge on its territory',
                'Describe the refugees created by the attack of a book',
                'Summarize the local disposition of the forces of the unknown role'):
        assert grammar[b'route_topic'](enc(raw)) is None, raw
    print('Diplomacy, control of land, troops and refugee topics:', len(labels))


def treaties(grammar, tr):
    commands = [
        ('Demand that ', 'Потребовать, чтобы ', 'Потребовать, чтобы '),
        ('Offer to have ', 'Предложение иметь ', 'Предложить, чтобы '),
        ('Refuse to have ', 'Отказаться получить ', 'Не соглашаться на то, чтобы '),
        ('Agree to have ', 'Согласиться получить ', 'Согласиться на то, чтобы '),
    ]
    labels, lines = [], []
    for payer, name, ending in [
        ('the queen', 'королева', 'а'), ('король', 'король', ''),
        ('the Дети Холмов', '«Дети Холмов»', 'и'), ('the Golden Hands', 'сообщество «Golden Hands»', 'о'),
        ('our people', 'наш народ', ''), ('we', 'мы', 'и'),
    ]:
        for en, native, title in commands:
            for start in (en, native):
                for send in (' pay homage to ', ' платить дань '):
                    src = start + payer + send + 'the Стража Холмов'
                    expected = f'{title}{name} платил{ending} дань сообществу «Стража Холмов»'
                    labels.append((115, src, expected))
                for accept in (' accept homage from ', ' принять дань от '):
                    src = start + payer + accept + 'the Стража Холмов'
                    expected = f'{title}{name} принимал{ending} дань от сообщества «Стража Холмов»'
                    labels.append((115, src, expected))
    for raw, title in [('the guard', 'со стражника'), ('the queen', 'с королевы'), ('them', 'с них'),
                       ('the Дети Холмов', 'с сообщества «Дети Холмов»')]:
        for start in ('Cancel tribute from ', 'Отменить получение дани от '):
            labels.append((115, start + raw, 'Прекратить взимать дань ' + title))
    for first, second, between in [
        ('the king', 'the queen', 'королём и королевой'),
        ('us', 'them', 'нами и ними'),
        ('your people', 'our people', 'вашим народом и нашим народом'),
        ('the Дети Холмов', 'the Стража Холмов', 'сообществами «Дети Холмов» и «Стража Холмов»'),
        ('the Sun and Moon', 'the queen', 'сообществом «Sun and Moon» и королевой'),
        ('the king', 'the Ice and Fire', 'королём и сообществом «Ice and Fire»'),
    ]:
        for conjunction in (' and ', ' и '):
            both = first + conjunction + second
            for en, native, title in [
                ('Offer peace between ', 'Предложить заключение мира между ', 'Предложить мир между '),
                ('Refuse to make peace between ', 'Отказаться от установления мира между ', 'Отвергнуть предложение о мире между '),
                ('Agree to make peace between ', 'Согласиться на установление мира между ', 'Согласиться на мир между '),
            ]:
                for head in (en, native):
                    labels.append((115, head + both, title + between))
            for head in ('Let there be peace between ', 'Да воцарится мир между '):
                lines.append(('The queen says: ' + head + both + '!', 'Королева: Да будет мир между ' + between + '!'))
    labels.extend([
        (115, 'Agree to have me accept homage from the queen', 'Согласиться принимать дань от королевы'),
        (115, 'Refuse to have me pay homage to them', 'Отказаться платить им дань'),
        (115, 'Offer to have me pay homage to the Дети Холмов', 'Предложить платить дань сообществу «Дети Холмов»'),
        (115, 'Demand that the Owl pay homage to them', 'Потребовать, чтобы сообщество «Owl» платило им дань'),
    ])
    check_topics(grammar, tr, labels)
    check_lines(tr[b'announcement'], lines)
    for raw in ('Demand that the queen leave', 'Cancel tribute from «the king»', 'Agree to have dinner',
                'Offer peace between Hunter and Fisher and Archer', 'Refuse to have the king pay homage to a book'):
        assert grammar[b'route_topic'](enc(raw)) is None, raw
    for raw in ('Let there be peace between «the king and the queen»!', 'Let there be peace between a bridge and a path.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Treaties, peace and direction of payment:', len(labels), 'labels,', len(lines), 'lines')


def negotiations(grammar, tr):
    pairs = []
    for payer, name, must, stop, offer in [
        ('The queen', 'Королева', 'должна', 'не будет', 'предлагает'),
        ('король', 'Король', 'должен', 'не будет', 'предлагает'),
        ('The Дети Холмов', '«Дети Холмов»', 'должны', 'не будут', 'предлагают'),
        ('Лесная Лига', 'Сообщество «Лесная Лига»', 'должно', 'не будет', 'предлагает'),
        ('The Golden Hands', 'Сообщество «Golden Hands»', 'должно', 'не будет', 'предлагает'),
        ('We', 'Мы', 'должны', 'не будем', 'предлагаем'),
        ('You', 'Вы', 'должны', 'не будете', 'предлагаете'),
        ('our people', 'Наш народ', 'должен', 'не будет', 'предлагает'),
    ]:
        for en, native, verb in [
            (' must pay homage to ', ' обязан платить дань ', must),
            (' will no longer pay homage to ', ' больше не будет платить дань ', 'больше ' + stop),
            (' offers to pay homage to ', ' предлагает платить дань ', offer),
        ]:
            for recipient, payment in [
                ('us', 'нам дань'), ('me', 'мне дань'), ('her', 'ей дань'), ('the queen', 'дань королеве'),
                ('охотник', 'дань охотнику'), ('the Стража Холмов', 'дань сообществу «Стража Холмов»'),
                ('your people', 'дань вашему народу'),
            ]:
                for link in (en, native):
                    result = name + ' ' + verb + ' платить ' + payment
                    src = payer + link + recipient
                    pairs.append((src + '.', result + '.'))
                    if verb == must:
                        for suffix in (' or suffer the consequences.', ' , иначе пеняйте на себя.'):
                            pairs.append((src + suffix, result + ', иначе пеняйте на себя.'))
    pairs.extend([
        ('The guard says: Hello. You must pay homage to me or suffer the consequences.',
         'Стражник: Здравствуйте. Вы должны платить мне дань, иначе пеняйте на себя.'),
        ('The queen offers to pay homage to us. I accept your offer.',
         'Королева предлагает платить нам дань. Я принимаю ваше предложение.'),
        ('The king must pay homage to himself.', 'Король должен платить себе дань.'),
        ('I must pay homage to the queen.', 'Мне придётся платить дань королеве.'),
        ('I offer to pay homage to them.', 'Я предлагаю платить им дань.'),
        ('We offer to pay homage to you.', 'Мы предлагаем платить вам дань.'),
        ('You must pay homage to Hunter.', 'Вы должны платить дань тому, кого зовут Hunter.'),
        ('Hunter must pay homage to the hunter.', 'Пусть Hunter платит дань охотнику.'),
        ('Урист offers to pay homage to the queen.', 'Урист предлагает платить дань королеве.'),
        ('Королева предлагает платить дань король.', 'Королева предлагает платить дань королю.'),
        ('The Дети Холмов will no longer pay homage to the Стража Холмов. I will not bow before you.',
         '«Дети Холмов» больше не будут платить дань сообществу «Стража Холмов». Я не склонюсь перед вами.'),
    ])
    check_lines(tr[b'announcement'], pairs)
    for raw in ('I heard that the hunter must pay homage to us.', 'The king must pay homage to «the queen».',
                'The bridge offers to pay homage to us.', 'A book will no longer pay homage to the king.',
                'The king asks the queen to pay homage to us.', '«The queen must pay homage to the king.»'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Diplomatic demands, offers and repudiations:', len(pairs))


def reactions(grammar, tr):
    cases = []
    for raw, who in [('The queen', 'Королева'), ('The merchant', 'Купец'), ('The hunter', 'Охотник'),
                     ('Урист', 'Урист'), ('Hunter', 'Hunter'), ('the dwarf necromancer', 'Дварф-некромант')]:
        for notice, native, expected in [
            (' appears to acquiesce.', ' , похоже, соглашается.', ', похоже, соглашается.'),
            (' appears unperturbed.', ' сохраняет невозмутимое выражение лица.', ' сохраняет невозмутимый вид.'),
            (' appears unconvinced.', ' , похоже, остаётся при своём мнении.', ', похоже, остаётся при своём мнении.'),
            (' flinches.', ' вздрагивает.', ' вздрагивает.'),
        ]:
            for ending in notice, native:
                text, answer = raw + ending, who + expected
                cases.extend([(text, answer), ('[' + text + ']', '[' + answer + ']'),
                              ('The guard says: Hello. [' + text + ']', 'Стражник: Здравствуйте. [' + answer + ']'),
                              ('[' + text + '] Wait!', '[' + answer + '] Стойте!')])
    cases += [
        ('[They appear to acquiesce.]', '[Они, похоже, соглашаются.]'),
        ('[They appear unperturbed.]', '[Они сохраняют невозмутимый вид.]'),
        ('[They appear unconvinced.]', '[Они, похоже, остаются при своём мнении.]'),
        ('[They flinch.]', '[Они вздрагивают.]'),
        ('[You flinch.]', '[Вы вздрагиваете.]'),
        ('They stop and pay attention to you.', 'Они останавливаются и обращают на вас внимание.'),
        ('They look around nervously and lean forward, speaking quietly.',
         'Они тревожно оглядываются, подаются вперёд и говорят тише.'),
        ('You flinch.', 'Вы вздрагиваете.'),
        ('You are unperturbed.', 'Вы невозмутимы.'),
        ('Урист: «The queen flinches.»', 'Урист: «The queen flinches.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('The unknown observer flinches.', '[The queen flinches.', '[The queen flinches.] Unfinished',
                   'The queen appears unconvinced by the offer.', '«The queen flinches.»'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Reactions to questions and demands:', len(cases))


def asides(grammar, tr):
    cases = []
    for src, name, pronoun in [('The queen', 'Королева', 'her'), ('the hunter', 'Охотник', 'his'),
                               ('The forgetful guard', 'Забывчивый стражник', 'his'),
                               ('Урист', 'Урист', 'his'), ('Hunter', 'Hunter', 'her'), ('она', 'Она', 'её')]:
        for raw, target in [
            (' stops and pays attention to you.', ' останавливается и обращает на вас внимание.'),
            (' останавливается и обращает на вас внимание.', ' останавливается и обращает на вас внимание.'),
            (' looks around nervously and leans forward, speaking quietly.', ' тревожно оглядывается, подаётся вперёд и говорит тише.'),
            (' нервно оглядывается и наклоняется вперёд, говоря тихо.', ' тревожно оглядывается, подаётся вперёд и говорит тише.'),
            (' is overcome for a moment.', ' на миг умолкает от волнения.'),
            (' умолк на мгновение.', ' на миг умолкает от волнения.'),
        ]:
            cases.append((src + raw, name + target))
            cases.append(('[' + src + raw + ']', '[' + name + target + ']'))
        for verb in (' pauses to regain ', ' останавливается, чтобы восстановить '):
            for end in (' composure.]', ' самообладание.]'):
                source = '[' + src + verb + pronoun + end
                target = '[' + name + ' делает паузу, чтобы взять себя в руки.]'
                cases.append((source, target))
                cases.append(('The bard says: Hello. ' + source, 'Бард: Здравствуйте. ' + target))
        for verb in (' is overcome for a moment.', ' умолк на мгновение.'):
            for end in ("]  No...  I don't want to talk about it.", '] Нет... Я не хочу об этом говорить.'):
                raw = '[' + src + verb + end
                target = '[' + name + ' на миг умолкает от волнения.] Нет... Не хочу об этом говорить.'
                cases.append((raw, target))
                cases.append(('The bard says: Hello. ' + raw, 'Бард: Здравствуйте. ' + target))
    cases += [
        ('[They are overcome for a moment.]', '[Они на миг умолкают от волнения.]'),
        ('[They pause to regain their composure.]', '[Они делают паузу, чтобы взять себя в руки.]'),
        ('[You pause to regain your composure.]', '[Вы делаете паузу, чтобы взять себя в руки.]'),
        ('The guard says: «The queen stops and pays attention to you.»',
         'Стражник: «The queen stops and pays attention to you.»'),
        ('Урист: [The unknown visitor is overcome for a moment.]', 'Урист: [The unknown visitor is overcome for a moment.]'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('[The queen pauses to regain the crown.]', '[The queen is overcome for a moment.',
                'A book stops and pays attention to you.', '«Урист» is overcome for a moment.',
                '[The guard pauses to regain the hunter composure.]'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Stage directions and pauses within a remark:', len(cases))


def lineage(grammar, tr):
    cases = []
    for src, name in [('the queen', 'королева'), ('король', 'король'), ('my father', 'мой отец'),
                      ('my mother', 'моя мать'), ('the hunter', 'охотник'), ('Hunter', 'Hunter'), ('Урист', 'Урист')]:
        for raw in ('The head of the family is ' + src, 'Глава семьи это ' + src,
                    src + ' is the head of the family', src + ' это глава семьи'):
            cases.append((raw + '.', f'Во главе семьи — {name}.'))
        for raw in ("Our family's ancestor is " + src, 'Предок нашей семьи ' + src,
                    src + " is our family's ancestor", src + ' предок нашей семьи'):
            cases.append((raw + '.', f'Среди наших предков — {name}.'))
    for start, whom, both in [
        ('I was', 'my father', 'мы с отцом'), ('I was', 'my mother', 'мы с матерью'),
        ('You were', 'your sister', 'вы с сестрой'), ('Вы были', 'ваша сестра', 'вы с сестрой'),
        ('Я', 'мой отец', 'мы с отцом'), ('I was', 'Урист', 'Урист и я'),
        ('The queen was', 'her father', 'королева и её отец'),
        ('My mother was', 'my father', 'моя мать и мой отец'),
        ('Урист was', 'the hunter', 'Урист и охотник'),
        ('The hunter was', 'Hunter', 'охотник и Hunter'),
    ]:
        for verb in (' reunited with ', ' воссоединился с '):
            for tail in ('', ' due to your efforts', ' благодаря вашим усилиям'):
                lead = 'Благодаря вам ' if tail else ''
                ru = lead + both + ' снова встретились.'
                cases.append((start + verb + whom + tail + '.', ru[:1].upper() + ru[1:]))
    cases += [
        ('The queen says: I was reunited with him due to your efforts.',
         'Королева: Благодаря вам мы с ним снова встретились.'),
        ('The guard says: Hello. The head of the family is Hunter.', 'Стражник: Здравствуйте. Во главе семьи — Hunter.'),
        ('The queen was reunited with her.', 'Королева снова встретилась с ней.'),
        ('The king was reunited with me.', 'Король снова встретился со мной.'),
        ('Урист воссоединился с the hunter благодаря вашим усилиям.', 'Благодаря вам Урист и охотник снова встретились.'),
        ('My father is the head of the family.', 'Во главе семьи — мой отец.'),
        ('I am reunited with my father.', 'Мы с отцом снова вместе.'),
        ('Урист: «You were reunited with your sister.»', 'Урист: «You were reunited with your sister.»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('The head of the family is «the king».', 'A letter was reunited with the queen.',
                'I was reunited with the story of my father.', 'I was reunited with «Help!».',
                'Я воссоединился с матерью.', 'Предок нашей семьи когда-то жил на севере.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Family heads, ancestors and reunions:', len(cases))


def captives(grammar, tr):
    cases = []
    for en, native, state in [('I am a prisoner of ', 'Я пленник ', 'в плену'),
                              ('I am a slave of ', 'Я раб ', 'в рабстве')]:
        for prefix in (en, native):
            for source, holder in [
                ('the queen', 'королевы'), ('король', 'короля'), ('the hunter', 'охотника'),
                ('the goblins', 'гоблинов'), ('the Дети Холмов', 'отряда «Дети Холмов»'),
                ('him', 'него'), ('her', 'неё'), ('them', 'них'), ('you', 'вас'),
                ('Hunter', 'того, кого зовут Hunter'), ('Урист', 'того, кого зовут Урист'),
            ]:
                for end, other in [('.', ''), (', as are you.', ', как и вы,'), (', как и вы.', ', как и вы,')]:
                    cases.append((prefix + source + end, f'Я{other} {state} у {holder}.'))
    cases += [
        ('The queen says: I am a prisoner of the king. Please help me to escape from this place.',
         'Королева: Я в плену у короля. Прошу вас, помогите мне отсюда выбраться.'),
        ('The forgetful guard says: Hello. Who are you?', 'Забывчивый стражник: Здравствуйте. Кто вы?'),
        ('The forgetful guard Урист says: Hello.', 'Забывчивый стражник Урист: Здравствуйте.'),
        ('Рассеянная стража: Hello.', 'Забывчивый стражник: Здравствуйте.'),
        ('The guard says (to the forgetful guard): Hello.', 'Стражник (кому — забывчивому стражнику): Здравствуйте.'),
        ('I am a forgetful guard of the Дети Холмов, as are you.', 'Я, как и вы, забывчивый стражник из отряда «Дети Холмов».'),
        ('Я — рассеянная стража of the Стража Холмов, как и вы.', 'Я, как и вы, забывчивый стражник из отряда «Стража Холмов».'),
        ('I am a guard of the Стража Холмов.', 'Я стражник из отряда «Стража Холмов».'),
        ('I am a soldier of the Лесная Лига.', 'Я солдат из отряда «Лесная Лига».'),
        ('I am looking for the forgetful guard.', 'Я ищу забывчивого стражника.'),
        ('What can you tell me about the forgetful guard?', 'Что вы можете рассказать о забывчивом стражнике?'),
        ('The prisoner says: I was reunited with my father.', 'Пленник: Мы с отцом снова встретились.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('I am a prisoner of my own thoughts.', 'I am a slave of the unknown trader.',
                'I am a hunter of the night.', 'Я раб своих привычек.', 'I am a prisoner of «the queen».'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Captives, guards, companions and forms of address:', len(cases))


def gangs(grammar, tr):
    cases = []
    for intro in ('A bandit gang calling itself the ', 'Банда преступников, называющих себя '):
        for name in ('Синие Мечи', 'Sun and Moon'):
            for leader, command in [('', ''), (', led by the queen, ', ' во главе с королевой'),
                                    (', во главе с стражник, ', ' во главе со стражником'),
                                    (', led by her ', ' во главе с ней')]:
                for link, clause in [
                    ('has been harassing people over in ', ' донимает жителей '),
                    ('сильно донимает людей в ', ' донимает жителей '),
                    ('has been harassing people right here on the streets of ', ' донимает людей прямо здесь, на улицах '),
                    ('донимал людей здесь, на улицах ', ' донимает людей прямо здесь, на улицах '),
                ]:
                    for raw, site in [('the village', 'деревни'), ('город', 'города'), ('Утёс', 'поселения «Утёс»')]:
                        src = intro + name + (leader or ' ') + link + raw + '.'
                        cases.append((src, f'Банда «{name}»{command}{clause}{site}.'))
    cases += [
        ('The scout says: A bandit gang calling itself the Синие Мечи, led by Урист, has been harassing people over in the village.',
         'Разведчик: Банда «Синие Мечи» донимает жителей деревни. Ею командует Урист.'),
        ('Банда преступников, называющих себя Дети Холмов, во главе с Hunter,донимал людей здесь, на улицах город.',
         'Банда «Дети Холмов» донимает людей прямо здесь, на улицах города. Ею командует Hunter.'),
        ('Банда преступников, называющих себя Лесная Лигасильно донимает людей в крепость.',
         'Банда «Лесная Лига» донимает жителей крепости.'),
        ('There are foul goings-on around here.', 'Поблизости творится что-то неладное.'),
        ('Грязные делишки ведутся недалеко отсюда.', 'Поблизости творится что-то неладное.'),
        ('There are foul goings-on over at the fortress.', 'В крепости творится что-то неладное.'),
        ('Грязные делишки ведутся там, в деревня.', 'В деревне творится что-то неладное.'),
        ('The queen says: There are foul goings-on over at Утёс.', 'Королева: В местности «Утёс» творится что-то неладное.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('A bandit gang calling itself «the queen» has been harassing people over in the city.',
                'A bandit gang calling itself the Дети, led by a book, has been harassing people over in the town.',
                'There are foul goings-on in the sentence.', 'Грязные делишки ведутся там, в этом районе.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Local trouble, gang names and leaders:', len(cases))


def armies(grammar, tr):
    cases = []
    for src, name in [
        ('the queen', 'Армия королевы'), ('король', 'Армия короля'), ('the goblins', 'Армия гоблинов'),
        ('the Дети Холмов', 'Армия сообщества «Дети Холмов»'), ('the Sun and Moon', 'Армия сообщества «Sun and Moon»'),
        ('her', 'Её армия'), ('them', 'Их армия'), ('us', 'Наша армия'), ('you', 'Ваша армия'),
    ]:
        for entry in ('The army of ', 'Армия '):
            for end in (' is marching here!', ' марширует здесь!'):
                cases.append((entry + src + end, name + ' идёт сюда!'))
            for link in (' is marching on ', ' марширует по '):
                for site, goal in [('the village', 'деревню'), ('крепость', 'крепость'), ('Утёс', 'поселение «Утёс»')]:
                    cases.append((entry + src + link + site + '.', f'{name} идёт на {goal}.'))
    for src, goal in [('the village', 'деревню'), ('the fortress', 'крепость'), ('the city', 'город'),
                      ('башня', 'башню'), ('Утёс', 'поселение «Утёс»')]:
        for start in ('I heard that ', 'Я слышал, что '):
            for tail in (' was destroyed.', ' был разрушен.', ' был разрушен'):
                cases.append((start + src + tail, f'Говорят, {goal} разрушили.'))
            for tail in (' has been conquered.', ' была завоёвана.'):
                cases.append((start + src + tail, f'Говорят, {goal} захватили.'))
    cases += [
        ('The scout shouts: The army of the king is marching on the fortress!',
         'Разведчик кричит: Армия короля идёт на крепость!'),
        ('The queen says: The army of the goblins is marching here! Wait!',
         'Королева: Армия гоблинов идёт сюда! Стойте!'),
        ('This place has been conquered.', 'Это место захватили.'),
        ('Это место было захвачено.', 'Это место захватили.'),
        ('The tower has been conquered by the queen.', 'Башню захватила королева.'),
        ('The fortress has been conquered by the army of the king.', 'Крепость захватила армия короля.'),
        ('I heard that the village has been conquered by the Дети Холмов.',
         'Говорят, деревню захватили «Дети Холмов».'),
        ('The fortress has been conquered by the Лесная Лига.', 'Крепость захватило сообщество «Лесная Лига».'),
        ('The fortress has been conquered by us.', 'Крепость захватили мы.'),
        ('We had to pull out of the fortress after the horrible mismanagement of the Дети Холмов.',
         'Из-за того, как скверно правят «Дети Холмов», нам пришлось покинуть крепость.'),
        ('I hear that refugees calling themselves the Лесная Лига fled just before an army of them descended upon the place.',
         'Говорят, беженцы, назвавшие себя «Лесная Лига», успели уйти перед самым нападением их армии.'),
        ('I heard that the artifact Слава was destroyed.', 'Говорят, артефакт «Слава» уничтожили.'),
        ('Урист: «The army of the queen is marching here!»', 'Урист: «The army of the queen is marching here!»'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('The army of the bridge is marching here!', 'The army of «the queen» is marching here!',
                'The army of the king is marching on the unknown road.', 'I heard that a book was destroyed.',
                'I heard that the queen has been conquered.', 'The tower has been conquered by the bridge.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Approaching armies and conquered sites:', len(cases))


def withdrawal(grammar, tr):
    cases = []
    for name in ('Дети Холмов', 'Sun and Moon', 'Лесная Лига'):
        for lead, flee, escape in [
            ('I hear that refugees calling themselves the ', ' fled', ' just before an army'),
            ('Я слышал, что беженцы называют себя ', 'бежал', ' прямо перед армией'),
            ('Я слышал, что беженцы называют себя the ', ' fled', ' прямо перед армией'),
        ]:
            start = lead + name
            result = f'Говорят, беженцы, назвавшие себя «{name}», '
            for tail in (' moved on in search of a better future.', ' ушёл на поиски лучшего будущего.'):
                cases.append((start + tail, result + 'отправились дальше в поисках лучшей жизни.'))
            for place, site in [(' the fortress', 'крепость'), (' деревня', 'деревню'), (' Утёс', 'поселение «Утёс»')]:
                for who, whose in [('', ''), (' of the goblins', ' гоблинов'), (' of the queen', ' королевы')]:
                    for end in (' descended upon the place.', ' обрушились на это место.'):
                        raw = start + flee + place + escape + who + end
                        cases.append((raw, result + f'успели покинуть {site} перед самым нападением армии{whose}.'))
                        brief = f'Говорят, отряд «{name}» покинул {site} до нападения армии{whose}.'
                        assert grammar[b'road_speech'](enc(raw), True) == enc(brief), raw
        for lead in ('We banded up as the ', 'Мы объединились как '):
            for escape in (' and escaped', ' и сбежал'):
                start = lead + name + escape
                result = f'Мы объединились в отряд «{name}» и '
                cases.append((start + '.', result + 'спаслись бегством.'))
                cases.append((start + ' the village just before an army descended upon the place.',
                              result + 'успели покинуть деревню перед самым нападением армии.'))
        for lead in ('We formed the ', 'Мы создали '):
            for tail in (' in order to find better lives.', ' в поисках лучшей жизни.'):
                cases.append((lead + name + tail, f'Мы создали отряд «{name}», чтобы вместе искать лучшей жизни.'))
    for intro in ('We had to pull out of ', 'Нам пришлось уйти из '):
        for place, name in [('the village', 'деревню'), ('город', 'город'), ('Утёс', 'поселение «Утёс»')]:
            for cause in (' after the horrible mismanagement of ', ' после полной бесхозяйственности '):
                for actor, fault in [('the king', 'бездарного правления короля'), ('королева', 'бездарного правления королевы'),
                                     ('them', 'их бездарного правления'), ('you', 'вашего бездарного правления')]:
                    cases.append((intro + place + cause + actor + '.', f'Нам пришлось покинуть {name} из-за {fault}.'))
    cases += [
        ('The guard says: Hello. We formed the Стража Холмов in order to find better lives.',
         'Стражник: Здравствуйте. Мы создали отряд «Стража Холмов», чтобы вместе искать лучшей жизни.'),
        ('We had to pull out of the fortress after the horrible mismanagement of Hunter.',
         'Из-за того, как скверно правит Hunter, нам пришлось покинуть крепость.'),
        ('I hear that refugees calling themselves the Лесная Лига fled just before an army descended upon the place.',
         'Говорят, беженцы, назвавшие себя «Лесная Лига», успели уйти перед самым нападением армии.'),
        ('We banded up as the Лесная Лига and escaped from the town.',
         'Мы объединились в отряд «Лесная Лига» и бежали из города.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('We formed the team in order to find better lives.', 'We formed «Help!» in order to find better lives.',
                'We had to pull out of a book after the horrible mismanagement of the king.',
                'I hear that refugees calling themselves the Ястребы fled an unknown device.',
                'We banded up as the Дети Холмов and escaped a quotation just before an army descended upon the place.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Flight, resettlement, mixed word boundaries:', len(cases), 'lines, 162 compact variants')


def refugees(grammar, tr):
    cases = []
    for n, word, form in [
        (1, 'one', 'отряд'), (2, 'two', 'отряда'), (4, 'four', 'отряда'), (5, 'five', 'отрядов'),
        (10, 'ten', 'отрядов'), (11, 'eleven', 'отрядов'), (12, 'twelve', 'отрядов'), (14, 'fourteen', 'отрядов'),
        (20, 'twenty', 'отрядов'), (21, 'twenty-one', 'отряд'), (22, 'twenty-two', 'отряда'),
        (101, '101', 'отряд'), (111, '111', 'отрядов'), (114, '114', 'отрядов'), (122, '122', 'отряда'),
    ]:
        fled = 'Бежал' if form == 'отряд' else 'Бежали'
        contend = 'борется' if form == 'отряд' else 'борются'
        for count in dict.fromkeys((str(n), word)):
            for lead in ('No fewer than ', 'Никак не меньше '):
                for tail in (' groups fled.', ' отрядов бежало.'):
                    cases.append((lead + count + tail, f'{fled} как минимум {n} {form}.'))
            for lead in ('There are no fewer than ', 'Здесь не меньше '):
                for tail in (' other groups vying for control.', ' других отрядов борются за власть.'):
                    cases.append((lead + count + tail, f'За власть {contend} ещё как минимум {n} {form}.'))
    for src, actor in [
        ('The queen', 'Королева бежала'), ('the hunter', 'Охотник бежал'), ('the monster', 'Чудовище бежало'),
        ('They', 'Они бежали'), ('My father', 'Мой отец бежал'), ('My mother', 'Моя мать бежала'),
        ('the goblins', 'Гоблины бежали'), ('the bandits', 'Бандиты бежали'),
        ('the Дети Холмов', '«Дети Холмов» бежали'), ('The Лесная Лига', 'Отряд «Лесная Лига» бежал'),
    ]:
        for rest in (' fled before the attack.', ' бежит ещё до нападения.'):
            cases.append((src + rest, actor + ' ещё до нападения.'))
    cases += [
        ('Hunter fled before the attack.', 'Среди тех, кто бежал ещё до нападения, — Hunter.'),
        ('Урист бежит ещё до нападения.', 'Среди тех, кто бежал ещё до нападения, — Урист.'),
        ('A few separate groups were organized. No fewer than 3 groups fled.',
         'Собралось несколько отдельных отрядов. Бежали как минимум 3 отряда.'),
        ('The queen says: They fled before the attack. I\'d watch out for them.',
         'Королева: Они бежали ещё до нападения. Лучше держитесь от них подальше.'),
        ('The Дети Холмов and the Стража Холмов are vying for control.',
         'За власть борются «Дети Холмов» и «Стража Холмов».'),
        ('The Лесная Лига, the Дети Холмов, and the Стража Холмов are vying for control.',
         'За власть борются «Лесная Лига», «Дети Холмов» и «Стража Холмов».'),
        ('Лесная Лига и Стража Холмов борются за власть.', 'За власть борются «Лесная Лига» и «Стража Холмов».'),
        ('The king and the queen are vying for control.', 'За власть борются король и королева.'),
        ('The bandits are vying for control.', 'За власть борются бандиты.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for raw in ('No fewer than -1 groups fled.', 'No fewer than 5.2 groups fled.',
                'There are no fewer than 21 other books vying for control.',
                'A book fled before the attack.', 'The book and the queen are vying for control.',
                'The Sun and Moon and the Earth are vying for control.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Flight before an attack and rival groups:', len(cases))


def proclamations(grammar, tr):
    cases = []
    for site, rule in [('the village', 'Теперь я управляю деревней.'), ('the town', 'Теперь я управляю городом.'),
                       ('this place', 'Теперь здесь распоряжаюсь я.'), ('этого места', 'Теперь здесь распоряжаюсь я.'),
                       ('the kingdom', 'Теперь я управляю королевством.'),
                       ('Синие Камни', 'Теперь я управляю поселением «Синие Камни».')]:
        for beginning in ("I'm in charge of ", 'Под моим началом теперь '):
            for transition in (' now.  Make way for ', ' . Дорогу '):
                for person, call in [('me', 'Дорогу мне!'), ('the queen', 'Дорогу королеве!'),
                                     ('the king Урист', 'Дорогу королю по имени Урист!'),
                                     ('the Синие Мечи', 'Расступитесь! Идут «Синие Мечи»!'),
                                     ('Hunter', 'Расступитесь! Идёт Hunter!')]:
                    cases.append((beginning + site + transition + person + '!', rule + ' ' + call))
    for raw, subject in [('the Синие Мечи', '«Синие Мечи»'), ('Урист', 'Урист'), ('the king', 'Король'),
                         ('the queen', 'Королева'), ('the Синий Щит', '«Синий Щит»')]:
        for end in (' forever!', ' навек!'):
            cases.append((raw + end, subject + ' навеки!'))
    cases += [
        ("The queen says: Hello. I'm in charge of the village now. Make way for me!",
         'Королева: Здравствуйте. Теперь я управляю деревней. Дорогу мне!'),
        ("The queen says: I'm in charge of the town now. Make way for me! The Синие Мечи forever!",
         'Королева: Теперь я управляю городом. Дорогу мне! «Синие Мечи» навеки!'),
    ]
    check_lines(tr[b'announcement'], cases)
    for wrong in ('I will wait forever!', "I'm in charge of unknown work now. Make way for me!",
                  'My name is Hunter forever!', 'Под моим началом теперь трое. Дорогу королю!', '«Hunter forever!»'):
        assert grammar[b'road_speech'](enc(wrong)) is None, wrong
    print('Proclamations of rule and calls to make way:', len(cases))


def rulers(grammar, tr):
    cases = []
    for owner, noun in [('the king', 'короля'), ('the queen', 'королевы'), ('the baron', 'барона'),
                        ('the baroness', 'баронессы'), ('the Синие Мечи', 'сообщества «Синие Мечи»'),
                        ('the king Урист', 'короля по имени Урист')]:
        for beginning in ('The seat of ', 'Резиденция ', 'Not that it matters, as the seat of '):
            note = 'Впрочем, это не так важно. ' if beginning.startswith('Not') else ''
            for ending in (' is also located here.', ' тоже находится здесь.'):
                cases.append((beginning + owner + ending, note + f'Здесь также находится резиденция {noun}.'))
            for ending in (' abides here in magnificence.', ' пребывает здесь во всём своём величии.'):
                cases.append((beginning + owner + ending, note + f'Здесь возвышается великолепная резиденция {noun}.'))
            for sep in (' is here, and ', ' здесь, а '):
                for en, ru in [('the law is absolute', 'закон непреложен'), ('закон абсолютен', 'закон непреложен'),
                               ('the blood-drinker allows no chattel to rise', 'кровопийца не даёт рабам восстать'),
                               ('кровопийца не даёт своим рабам возможности для восстания', 'кровопийца не даёт рабам восстать')]:
                    cases.append((beginning + owner + sep + en + '.', note + f'Здесь резиденция {noun}, и {ru}.'))
    for site, what, over in [('the town', 'город', 'городом'), ('the fortress', 'крепость', 'крепостью'),
                             ('the village', 'деревню', 'деревней'), ('the kingdom', 'королевство', 'королевством'),
                             ('the empire', 'империю', 'империей'), ('Красный Холм', 'поселение «Красный Холм»',
                                                                  'поселением «Красный Холм»')]:
        for raw, who, verb, past in [('The queen', 'Королева', 'правит', 'заняла'), ('The king', 'Король', 'правит', 'занял'),
                                     ('The Синие Мечи', '«Синие Мечи»', 'правят', 'заняли'), ('She', 'Она', 'правит', 'заняла'),
                                     ('They', 'Они', 'правят', 'заняли')]:
            for action in (' has occupied ', ' занимает '):
                cases.append((raw + action + site + '.', f'{who} {past} {what}.'))
            cases.append((raw + ' rules ' + site + '.', f'{who} {verb} {over}.'))
            for ending in (' from this capital as well.', ' из этой же столицы.'):
                source = raw + ' rules ' + site + ending
                name = who[0].lower() + who[1:]
                cases.append((source, f'Из этой же столицы {name} {verb} и {over}.'))
        for source in ('I rule ', 'Я правлю '):
            for ending in (' from this capital as well.', ' из этой же столицы.'):
                cases.append((source + site + ending, f'Из этой же столицы я правлю и {over}.'))
    cases += [
        ('The Синие Мечи is a group of bandits.', '«Синие Мечи» — шайка бандитов.'),
        ('Синие Мечи — это отряд головорезы.', '«Синие Мечи» — шайка головорезов.'),
        ('The Дети Зари is a group of soldiers.', '«Дети Зари» — отряд солдат.'),
        ('Not that it matters, as the queen rules the kingdom.', 'Впрочем, это не так важно. Королева правит королевством.'),
        ('Впрочем, это не так важно, ведь the king rules the town.', 'Впрочем, это не так важно. Король правит городом.'),
        ('The queen says: The seat of the king is here, and the law is absolute. I rule the town from this capital as well.',
         'Королева: Здесь резиденция короля, и закон непреложен. Из этой же столицы я правлю и городом.'),
    ]
    check_lines(tr[b'announcement'], cases)
    for source in ('The seat of the chair is also located here.', 'The king rules the unknown territory.',
                   'Not that it matters, as she has no home.', 'Who rules the town?', 'Урист занимает первое место.',
                   '«The queen rules the kingdom.»', 'The seat of «Help!» is also located here.'):
        assert grammar[b'road_speech'](enc(source)) is None, source
    print('Seats of power, capitals, rulers and occupations:', len(cases))


def relations(grammar, tr):
    # A singular source verb conveys no information about the form of
    # a Russian faction name. Keep the two directions of tribute distinct.
    relations = [
        ('is paying us tribute', 'платит нам дань',
         'платит нам дань', 'платят нам дань'),
        ('accepts our tribute', 'принимает от нас дань',
         'принимает нашу дань', 'принимают нашу дань'),
        ('is at war with us', 'воюет с нами',
         'воюет с нами', 'воюют с нами'),
        ('is skirmishing with us', 'то и дело вступает с нами в стычки',
         'то и дело вступает с нами в стычки', 'то и дело вступают с нами в стычки'),
        ('is not at war with us', 'с нами не воюет',
         'не воюет с нами', 'не воюют с нами'),
        ('is our ally', 'наш союзник',
         '— наш союзник', '— наши союзники'),
    ]
    closings = [
        ('and there is friendship between our peoples',
         'и между нашими людьми согласие', 'и наши народы дружат'),
        ('but there is ill-will between our peoples',
         'но между нашими людьми нет понимания', 'но наши народы недолюбливают друг друга'),
        ('and there is no hard feeling between our peoples',
         'и между нашими людьми нет особых взаимоотношений', 'и наши народы не держат друг на друга зла'),
    ]
    pairs = []
    for name, plural in [('Стража Холмов', False), ('Острые Клинки', True), ('Люди Дождя', True)]:
        for en, ru, one, many in relations:
            start = f'«{name}» {many if plural else one}'
            for phrase in (en, ru):
                pairs.append((f'{name} {phrase}.', start + '.'))
                if en in ('is at war with us', 'is skirmishing with us'):
                    continue
                for a, b, ending in closings:
                    for final in (a, b):
                        pairs.append((f'{name} {phrase}, {final}.', f'{start}, {ending}.'))
    pairs.extend([
        ('Острые Клинки is unknown us.', 'Мы ничего не знаем о сообществе «Острые Клинки».'),
        ('Союз Холмов нам неизвестно.', 'Мы ничего не знаем о сообществе «Союз Холмов».'),
        ('The Court of Fire is at war with us.', 'Сообщество «Court of Fire» воюет с нами.'),
        ('The farmer says: Острые Клинки is skirmishing with us. I tire of this pointless skirmishing.',
         'Фермер: «Острые Клинки» то и дело вступают с нами в стычки. Как же мне надоели эти бессмысленные стычки.'),
        ('Острые Клинки is at war with us. This war must end with our victory.',
         '«Острые Клинки» воюют с нами. Мы должны победить в этой войне.'),
        ('Стража Холмов accepts our tribute. We can no longer pay them homage.',
         '«Стража Холмов» принимает нашу дань. Мы не можем и дальше платить им дань.'),
        ('Лесная Лига is our ally. The alliance has outlived its usefulness.',
         '«Лесная Лига» — наш союзник. Наш союз себя изжил.'),
        ('Now we will live under the queen.', 'Теперь мы будем жить под властью королевы.'),
        ('Теперь мы будем жить под властью королева.', 'Теперь мы будем жить под властью королевы.'),
        ('Now we will live under her.', 'Теперь мы будем жить под её властью.'),
        ('Now we will live under you.', 'Теперь мы будем жить под вашей властью.'),
        ('Now we will live under them.', 'Теперь мы будем жить под их властью.'),
        ('Now we will live under Hunter.', 'Теперь нами будет править Hunter.'),
        ('Now we will live under Острые Клинки.', 'Теперь нами будут править Острые Клинки.'),
    ])
    check_lines(tr[b'announcement'], pairs)
    for raw in ('I heard that the hunter is paying us tribute.', '«The war» is our ally.',
                'Острые Клинки is at war with us, and I am leaving.', 'Now we will live under the bridge.'):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Diplomatic relations and tribute:', len(pairs))


def local_news(grammar, tr):
    topics = [
        ('bone-chilling horror', 'леденящий кровь ужас', 'о леденящем кровь ужасе'),
        ('skulking vermin', 'подлый вредитель', 'о подлом вредителе'),
        ('open war', 'открытая война', 'об открытой войне'),
        ('ruffians', 'головорезы', 'о головорезах'),
        ('the beast', 'зверь', 'о звере'),
        ('beasts', 'звери', 'о зверях'),
        ('bandits', 'бандиты', 'о бандитах'),
        ('criminals', 'преступники', 'о преступниках'),
        ('the abduction', 'похищение', 'о похищении'),
        ('abductions', 'похищения', 'о похищениях'),
        ('the occupation', 'оккупация', 'об оккупации'),
        ('occupations', 'оккупации', 'об оккупациях'),
        ('the fighting', 'бои', 'о боях'),
        ('law-breaking', 'нарушение закона', 'о нарушении закона'),
        ('the army on the march', 'армия на марше', 'об армии на марше'),
        ('armies on the march', 'армии на марше', 'об армиях на марше'),
        ('the death', 'смерть', 'о смерти'),
        ('deaths', 'смерти', 'о смертях'),
        ('monster', 'чудовище', 'о чудовище'),
        ('monsters', 'чудовища', 'о чудовищах'),
    ]
    examples, labels = [], []
    for key, noun, about in topics:
        for subject in (key, noun):
            examples.append((f'What can you tell me about {subject}?', f'Что вы можете рассказать {about}?'))
            labels.append((170, f'Ask about {subject}', f'Спросить {about}'))
            for start in ("Well, let's see...  we've got ", 'Хорошо, посмотрим...  у нас есть '):
                single = {'смерть': 'кто-то погиб', 'смерти': 'есть погибшие',
                          'бои': 'идут бои', 'открытая война': 'идёт открытая война',
                          'похищение': 'кого-то похитили'}.get(noun, noun)
                examples.append((start + subject + '.', f'Хорошо, посмотрим... У нас тут {single}.'))
    examples.extend([
        ("Well, let's see... we've got bandits and criminals.", 'Хорошо, посмотрим... У нас тут бандиты и преступники.'),
        ("Well, let's see... у нас есть бандиты, ruffians, and the army on the march.",
         'Хорошо, посмотрим... У нас тут бандиты, головорезы и армия на марше.'),
        ("The farmer says: Hello. Well, let's see... we've got the beast and abductions.",
         'Фермер: Здравствуйте. Хорошо, посмотрим... У нас тут зверь и похищения.'),
        ('Хорошо, посмотрим... у нас есть чудовища и армиях на марше.',
         'Хорошо, посмотрим... У нас тут чудовища и армии на марше.'),
        ('Расскажите о армиях на марше.', 'Расскажите об армиях на марше.'),
        ('Расскажите о смерти.', 'Расскажите о смерти.'),
        ('Расскажите о смерть.', 'Расскажите о смерти.'),
        ('Расскажите о смертях.', 'Расскажите о смертях.'),
        ('Tell me about the deaths.', 'Расскажите о смертях.'),
        ('Расскажите о битва.', 'Расскажите о битве.'),
        ('Хорошо, посмотрим... у нас есть битва.', 'Хорошо, посмотрим... У нас тут идёт битва.'),
        ("Урист: Hello. «Well, let's see... we've got criminals.»",
         "Урист: Здравствуйте. «Well, let's see... we've got criminals.»"),
    ])
    check_lines(tr[b'announcement'], examples)
    check_topics(grammar, tr, labels)
    for raw in ("Well, let's see... we've got apples and bandits.", "Well, let's see... we've got «Bandits».",
                "Well, let's see... we've got Gold and Stone.", "Well, let's see... we've got bandits, ."):
        assert grammar[b'road_speech'](enc(raw)) is None, raw
    print('Local trouble reports:', len(examples), 'menu labels:', len(labels))


def trouble(tr):
    examples = []
    for source, noun, about in [
        ('the missing treasure', 'пропавшее сокровище', 'о пропавшем сокровище'),
        ('the open war', 'открытая война', 'об открытой войне'),
        ('the ruffians', 'головорезы', 'о головорезах'),
        ('the brewing trouble', 'беспорядки', 'о беспорядках'),
        ('brewing trouble with our neighbors', 'проблемы с соседями', 'о проблемах с соседями'),
        ('the bandits', 'бандиты', 'о бандитах'),
        ('the criminals', 'преступники', 'о преступниках'),
        ('the bone-chilling horror', 'леденящий кровь ужас', 'о леденящем кровь ужасе'),
        ('the skulking vermin', 'подлый вредитель', 'о подлом вредителе'),
        ('the law-breaking', 'нарушение закона', 'о нарушении закона'),
        ('the deaths', 'смертях', 'о смертях'),
        ('the beasts', 'звери', 'о зверях'),
        ('the abductions', 'похищения', 'о похищениях'),
    ]:
        examples.extend([
            (f'Tell me about {source}.', f'Расскажите {about}.'),
            (f'Расскажите о {noun}.', f'Расскажите {about}.'),
            (f'What can you tell me about {source}?', f'Что вы можете рассказать {about}?'),
            (f'Что вы можете рассказать о {noun}?', f'Что вы можете рассказать {about}?'),
        ])
    examples.extend([
        ('Tell me about the hunter.', 'Расскажите об охотнике.'),
        ('Tell me about Hunter.', 'Что вам говорит имя «Hunter»?'),
        ('The bard says: Tell me about yourself.', 'Бард: Расскажите о себе.'),
        ('Расскажите о Томе.', 'Расскажите о Томе.'),
        ('How may I serve the queen?', 'Как я могу служить королеве?'),
        ('How may I serve her?', 'Как я могу служить ей?'),
        ('Чем я могу послужить королева?', 'Как я могу служить королеве?'),
        ('Урист: How may I serve the merchant?', 'Урист: Как я могу служить купцу?'),
    ])
    check_lines(tr[b'announcement'], examples)
    print('Topics about local trouble and service:', len(examples))


NATIVE = [
    ('Я слышал, что группа из крепость осталась, чтобы основать новое поселение.',
     'Говорят, группа из крепости отправилась основывать новое поселение.'),
    ('Я слышал, что группа, называющая себя Синяя Трава покинул, чтобы вернуть руины.',
     'Говорят, группа «Синяя Трава» отправилась отвоёвывать руины.'),
    ('Я слышал о восстании против королева.', 'Говорят, против королевы подняли восстание.'),
    ('Я слышал, что графиня подавил восстание в город.', 'Говорят, графиня подавила восстание в городе.'),
    ('Я слышал, что они переждал восстание в замок.', 'Говорят, они переждали восстание в замке.'),
    ('Мы основали Тихокирка.', 'Мы основали поселение «Тихокирка».'),
    ('Мы вернули башня.', 'Мы отвоевали башню.'),
    ('Мы вернули крепость.', 'Мы вернули крепость.'),
    ('Мы вернули Анну.', 'Мы вернули Анну.'),
    ('За этим сокровищем охотится они.', 'За этим сокровищем охотятся они.'),
    ('Я ищу ребёнок, и теперь мой путь лежит в рынок.', 'Я ищу ребёнка. Поиски ведут меня на рынок.'),
    ('Мне удалось заполучить артефакт и возвращаюсь в королева.',
     'Мне удалось добыть артефакт. Я возвращаюсь к королеве.'),
    ('Мы вернём королева домой целым и невредимым.', 'Мы доставим королеву домой в целости и сохранности.'),
    ('Я ваш верный королева.  Что прикажете?', 'Я ваша верная королева. Что прикажете?'),
    ('С радостью! Теперь я ваш графиня.', 'С радостью! Буду вашей графиней.'),
    ('Вы окажете мне честь, если станете писец.', 'Вы окажете мне честь, если станете писцом.'),
    ('Вы больше не можете быть солдат.', 'Вы больше не можете служить солдатом.'),
    ('С радостью! Отныне вы в числе моих охрана.', 'С радостью! Теперь вы в моей страже.'),
    ('Хотите вступить в Алый Мост? Ваш талант пригодился бы нашей труппе.',
     'Хотите вступить в труппу «Алый Мост»? Нам бы пригодился ваш талант.'),
    ('С радостью вступлю в Синие Холмы. Можно выступать вместе с вами?',
     'С радостью вступлю в труппу «Синие Холмы». Можно выступать с вами?'),
    ('Я настоящий королева.', 'Я настоящая королева.'),
    ('Да, из вас выйдет отличный графиня . Оправдайте наше доверие!',
     'Да, здесь из вас выйдет отличная графиня. Дайте нам повод гордиться вами!'),
    ('Расскажите о открытая война.', 'Расскажите об открытой войне.'),
    ('Чем я могу послужить охотник?', 'Как я могу служить охотнику?'),
    ('Я ищу гоблин.', 'Я ищу гоблина.'),
    ('Мне нужно спасти ребёнок.', 'Мне нужно спасти ребёнка.'),
    ('Я верну находку охотник.', 'Я верну находку охотнику.'),
    ('Вы начинаете танцующийКрасный Шаг.', 'Вы начинаете исполнять танец «Красный Шаг».'),
]


def substitutions(tr):
    check_lines(tr[b'announcement'], NATIVE)
    check_lines(tr[b'announcement'], [('Урист: ' + a, 'Урист: ' + b) for a, b in NATIVE[:-1]])
    print('Native sentence fragments, plain and attributed:', 2 * len(NATIVE) - 1)


JOINED = [
    ('Здравствуйте. Что вы можете рассказать о охотник?',
     'Здравствуйте. Что вы можете рассказать об охотнике?'),
    ('Урист: Приветствую. Я ваш верный королева. Что прикажете?',
     'Урист: Приветствую. Я ваша верная королева. Что прикажете?'),
    ('Урист: С радостью! Теперь я ваш королева. Расскажите о охотник.',
     'Урист: С радостью! Буду вашей королевой. Расскажите об охотнике.'),
    ('Урист: Как поживаешь, мой сестра? Не укажете путь в крепость?',
     'Урист: Как поживаете, сестра моя? Подскажете, как добраться до крепости?'),
    ('Добрый день! Who are you?', 'Добрый день! Кто вы?'),
    ('Здравствуйте! What can you tell me about the hunter?',
     'Здравствуйте! Что вы можете рассказать об охотнике?'),
    ('Урист: Hello. Я верну находку купец.', 'Урист: Здравствуйте. Я верну находку купцу.'),
    ('Урист: «Расскажите о охотник. Здравствуйте.»', 'Урист: «Расскажите о охотник. Здравствуйте.»'),
    ('Урист: Hello. «Help!  Who are you?»', 'Урист: Здравствуйте. «Help!  Who are you?»'),
    ('Урист: Здравствуйте.  Жду ответа.', 'Урист: Здравствуйте.  Жду ответа.'),
    ('Unrelated action. Hello. Who are you?', 'Unrelated action. Hello. Who are you?'),
]


def exchanges(tr):
    examples = [
        ('The bard says: Hello.  Would you like to join the Поющие Камни?  The troupe could use your talent.',
         'Бард: Здравствуйте. Хотите вступить в труппу «Поющие Камни»? Нам бы пригодился ваш талант.'),
        ('Hello. I am your loyal guard. What do you command?', 'Здравствуйте. Я ваш верный стражник. Что прикажете?'),
        ('The scout says: I am your loyal scout. What do you command? Wait!',
         'Разведчик: Я ваш верный разведчик. Что прикажете? Стойте!'),
        ('The bard says: Hello. I would love to join the Поющие Камни. Can I perform with you?',
         'Бард: Здравствуйте. С радостью вступлю в труппу «Поющие Камни». Можно выступать с вами?'),
        ('Урист: Hello. Gladly. I will be your scribe.', 'Урист: Здравствуйте. С радостью! Буду вашим писцом.'),
        ('Урист: Hello. I wish to become a hunter for the Стража Холмов. Will you have me?',
         'Урист: Здравствуйте. Хочу служить охотником в организации «Стража Холмов». Примете меня?'),
        ('Урист: Hello. Gladly. I will be your queen. Who are you?',
         'Урист: Здравствуйте. С радостью! Буду вашей королевой. Кто вы?'),
        ('Урист: Hello. «Gladly. I will be your queen.»', 'Урист: Здравствуйте. «Gladly. I will be your queen.»'),
        ('Урист: Gladly. You are now one of my guards.', 'Урист: С радостью! Теперь вы в моей страже.'),
        ('Урист: Gladly. You are now one of my scribes.', 'Урист: С радостью! Теперь вы служите у меня писцом.'),
        ("The bard says: I'm leaving the Поющие Камни.", 'Бард: Я покидаю «Поющие Камни».'),
        ("The bard says: I'm kicking you out of the Поющие Камни.", 'Бард: Я исключаю вас из объединения «Поющие Камни».'),
        ("Yes, you'd make a fantastic hunter here. Make us proud!",
         'Да, здесь из вас выйдет отличный охотник. Дайте нам повод гордиться вами!'),
        ("Yes, you'd make a fantastic queen here. Make us proud!",
         'Да, здесь из вас выйдет отличная королева. Дайте нам повод гордиться вами!'),
        ('Урист: Я ищу Уриста.', 'Урист: Я ищу Уриста.'),
        ('Урист: Мне нужно спасти Тому.', 'Урист: Мне нужно спасти Тому.'),
        ('Урист: Я верну находку Томе.', 'Урист: Я верну находку Томе.'),
        ('Урист: Мне удалось спасти Уриста.', 'Урист: Мне удалось спасти Уриста.'),
        ('Урист: Мы вернём Анну домой целой и невредимой.', 'Урист: Мы вернём Анну домой целой и невредимой.'),
        ('Gladly. I will be your sacred seed.', 'С радостью! Приму титул «Священное семя».'),
        ('Gladly. I will be your militia.', 'С радостью! Вступлю в ваше ополчение.'),
        ('Урист: Что вы можете рассказать о Томе?', 'Урист: Что вы можете рассказать о Томе?'),
    ]
    check_lines(tr[b'announcement'], JOINED)
    check_lines(tr[b'announcement'], examples)
    print('Combined exchanges, replies and native names:', len(examples))
    print('Joined native and mixed sentences:', len(JOINED))


PERFORMANCES = [
    ('You begin an improvised recital of Новая Заря.', 'Вы с ходу читаете произведение «Новая Заря».'),
    ('Вы начинаете импровизированная декламация произведения Новая Заря.', 'Вы с ходу читаете произведение «Новая Заря».'),
    ('Вы начинаете декламация стихотворения Новая Заря.', 'Вы начинаете читать стихотворение «Новая Заря».'),
    ('You finish reciting the poem Новая Заря.', 'Вы заканчиваете читать стихотворение «Новая Заря».'),
    ('Вы заканчиваете декламация стихотворения «Рассвет».', 'Вы заканчиваете читать стихотворение «Рассвет».'),
    ('The performers begin the musical composition Новая Заря.', 'Исполнители начинают играть «Новая Заря».'),
    ('Исполнители начинаете музыкальная импровизация, Гранит.', 'Исполнители начинают музыкальную импровизацию «Гранит».'),
    ('The performers begin an improvised dance, Заря.', 'Исполнители начинают танцевальную импровизацию «Заря».'),
    ('You begin dancing Тихий Шаг.', 'Вы начинаете исполнять танец «Тихий Шаг».'),
    ('You begin a sermon on the Серебряная Луна.', 'Вы начинаете проповедь на тему «Серебряная Луна».'),
    ('Вы прерываете импровизированное чтение произведения «Путь».', 'Вы прерываете чтение произведения «Путь».'),
    ('You finish improvised music, Hello Mountain.', 'Вы заканчиваете музыкальную импровизацию «Hello Mountain».'),
    ('You begin reciting the poem «Help!».', 'Вы начинаете читать стихотворение «Help!».'),
    ('Вы начинаете читать стихотворение «Help!».', 'Вы начинаете читать стихотворение «Help!».'),
    ('Урист: «You begin dancing Тихий Шаг.»', 'Урист: «You begin dancing Тихий Шаг.»'),
]


def performances(tr):
    examples = PERFORMANCES + [
        ('You begin the story of the settling of the человек Эша in Тихокирка in 4.',
         'Вы начинаете рассказ «4 г. Человек Эша селится в краю "Тихокирка"».'),
        ('The performers finish the story of the settling of the dwarf Urist in Summerhall in 42.',
         'Исполнители заканчивают рассказ «42 г. Дварф Urist селится в краю "Summerhall"».'),
        ('Урист: I told the story of the foundation of Тихокирка by Синие Холмы in 11.',
         'Урист: Вот о чём был мой рассказ. 11 г. Основание поселения «Тихокирка». Основатели — Синие Холмы.'),
    ]
    check_lines(tr[b'announcement'], examples)
    print('Performance reports:', len(examples))


SHARED = [
    ('You see tracks.', 'Вы видите следы.'),
    ('You see an apple tree.', 'Вы видите яблоню.'),
    ('Вы видите яблоня.', 'Вы видите яблоню.'),
    ('You see a blueberry bush.', 'Вы видите куст голубики.'),
    ('You see an apple.', 'Вы видите яблоко.'),
    ('You see the *iron sword*.', 'Вы видите *железный меч*.'),
    ('Вы слышите, как помол.', 'Вы слышите скрежет.'),
    ('Вы чувствуете запах дым.', 'Вы чувствуете запах дыма.'),
    ('Ясень падает с неба.', 'С неба сыплется пепел.'),
    ('Путь через вода', 'Путь через воду'),
    ('Вы не можете отдых потому что вы тонете.', 'Вы тонете и не можете отдохнуть.'),
    ('Урист: You see an apple tree.', 'Урист: You see an apple tree.'),
    ('I miss having art in my life.', 'Мне не хватает искусства.'),
    ('The farmer says: I miss having art in my life.', 'Фермер: Мне не хватает искусства.'),
    ('Hello. I miss having art in my life.', 'Здравствуйте. Мне не хватает искусства.'),
    ('The goblin misses you!', 'Гоблин не попадает в вас!'),
    ("No.  That's disgusting.", 'Нет. Какая гадость.'),
    ('The farmer says: «He misses you!»', 'Фермер: «He misses you!»'),
]


def shared_messages(tr):
    check_lines(tr[b'announcement'], SHARED)
    line = enc("Leave it to the besotted dullard to miss the finer points of discourse. I'm leaving. Do reflect.")
    standalone = tr[b'announcement'](line)
    assert standalone == tr[b'embedded_speech'](line) and not re.search(b'[a-zA-Z]', standalone), dec(standalone)
    print('Shared observations, items, speech and combat:', len(SHARED) + 1)


def previews(lua, tr):
    preview = lua.eval(b"""function(draw, kind, raw)
        local event = {id=105, text=raw}
        local v = setmetatable({[0]={parent=event, str=raw}}, {__len=function() return 1 end})
        draw(v,kind)
        draw(v,kind)
        assert(v[0].parent==event and event.text==raw and event.id==105)
        return v[0].str
    end""")
    cases = PROBES + PERFORMANCES + NATIVE + SHARED + JOINED + EXPULSION + VISITORS + MARKETS + TREASURES + [
        ('Его forehead is bruised.', 'У него ушиблен лоб.'),
        ('Его лоб is bruised.', 'У него ушиблен лоб.'),
        ('Your right arm has a compound fracture.', 'У вас открытый перелом правой руки.'),
        ('Её левые истинные рёбра have compound fractures.', 'У неё открытые переломы левых истинных рёбер.'),
        ('Ваши ступни сильно распух.', 'У вас сильно распухли ступни.'),
        ('Её правое ухо раздут.', 'У неё опухло правое ухо.'),
        ('На моих глазах этим владел королева.', 'В последний раз мне довелось видеть эту вещь у королевы.'),
        ('По слухам, это было в поселении крепость.', 'По последним слухам, эта вещь была в крепости.'),
        ('В последний раз мне попадалось это в поселении рынок.', 'В последний раз мне довелось видеть эту вещь на рынке.'),
        ('Мне говорили, что последний владелец — мой дочь.', 'По последним слухам, эта вещь была у моей дочери.'),
        ('Моя сестра был похищен.', 'Мою сестру похитили.'),
        ('Моя мать был украден!', 'Мою мать похитили!'),
        ('Этот мерзкий злодей ровный убил мой дочь.', 'Этот изверг убил даже мою дочь.'),
        ('Этот кровососущий злодей даже убил мой мать.', 'Этот кровопийца убил даже мою мать.'),
        ('Что делает мне ещё больнее, этот бесчестный злодей Урист был когда-то мой сестра.',
         'Мне тем больнее, что эта злодейка Урист когда-то была моей сестрой.'),
        ('The hunter says: Hello. My sister is missing.', 'Охотник: Здравствуйте. Моя сестра пропала.'),
        ('The queen says: He is my sibling.', 'Королева: Он — мой брат.'),
        ('королева поручает мне подставить купец.', 'Королева поручает мне подставить купца.'),
        ('Она просит меня, чтобы добыть сокровище.', 'Она просит меня добыть сокровище.'),
        ('Вы просит меня , чтобы добыть артефакт.', 'Вы просите меня добыть артефакт.'),
        ('Они посылает меня нанять стражник.', 'Они посылают меня нанять стражника.'),
        ('охотник получает просьбу, чтобы добыть артефакт.', 'Охотника попросили добыть артефакт.'),
        ('Он велит мне передать охотник, чтобы добыть сокровище.',
         'Он велит мне передать охотнику поручение — добыть сокровище.'),
        ('Солнце садится на Запад.', 'Солнце садится на западе.'),
        ('Здесь находится свежий ветер дует с Запад.', 'С запада дует свежий ветер.'),
        ('Вы: Что вы можете рассказать о охотник?', 'Вы: Что вы можете рассказать об охотнике?'),
        ('Купец: Прошу, проводите меня в охотник.', 'Купец: Прошу, проводите меня к охотнику.'),
        ('Урист: Солнце садится на Запад.', 'Урист: Солнце садится на Запад.'),
        ('Урист живёт в рынок сыра.', 'Урист живёт на сырном рынке.'),
        ('Если ищете кого-нибудь из родни, Урист живёт в деревня.',
         'Если ищете кого-нибудь из родни, Урист живёт в деревне.'),
        ('Не возьмёте к себе в семью девочка?', 'Не примете в свою семью девочку?'),
        ('Вы согласны стать писец?', 'Согласитесь стать писцом?'),
        ('Здесь находится Западная башня.', 'Здесь находится Западная башня.'),
    ]
    for kind in (b'upper', b'journal', b'dialogue'):
        for source, expected in cases:
            result = dec(preview(tr[b'previews'], kind, enc(source)))
            assert result == expected, (kind, source, result, expected)
    print('Preview rows:', 3 * len(cases))


def replaced_previews(lua, tr):
    # A refreshed middle row may keep both the outer labels and the last
    # event ID. The original conversation still belongs to the game.
    exercise = lua.eval(b"""function(draw, kind, n, k, fixed, s, expected, other, next_value)
        local v=setmetatable({}, {__len=function() return n end})
        for i=0,n-1 do v[i]={parent={text=fixed,id=i},str=fixed} end
        local function check(input, output)
            for pass=1,2 do
                draw(v,kind)
                assert(v[0].str==fixed and v[n-1].str==fixed)
                assert(v[k].parent.text==input)
                if v[k].str~=output then return v[k].str end
            end
        end
        v[k]={parent={text=s,id=k},str=s}
        local err=check(s,expected)
        if err then return 'initial',err end
        v[k].str=s
        err=check(s,expected)
        if err then return 'restored',err end
        v[k]={parent={text=other,id=k+500},str=other}
        err=check(other,next_value)
        if err then return 'replaced',err end
        v[k].parent.text=s
        err=check(s,expected)
        if err then return 'changed parent',err end
        assert(v[k].parent.id==k+500)
        return 'ok',v[k].str
    end""")
    for kind in (b'journal', b'dialogue', b'upper'):
        for size, index in [(3, 1), (12, 5), (150, 10), (150, 148)]:
            tr[b'preview_clear']()
            step, result = exercise(tr[b'previews'], kind, size, index, enc('Уже переведено.'),
                                    enc('My sister is missing.'), enc('Моя сестра пропала.'),
                                    enc('Моя мать был похищен.'), enc('Мою мать похитили.'))
            assert step == b'ok', (kind, size, index, step, dec(result))
    print('Restored and replaced rows, changed event text: 12 lists, 4 states and two passes')


def compact(lua, tr):
    examples = [
        ('The captain of the guard says: What can you tell me about the high tangle?',
         'Капитан стражи: Что знаете о носителе титула «Верховное сплетение»?'),
        ("The guard says: I'm preparing to travel to Тихокирка to start a new life.",
         'Стражник: Собираюсь в местность «Тихокирка», чтобы начать новую жизнь.'),
        ('You say: I wish to become a queen for the Стража Серебряных Холмов. Will you have me?',
         'Вы: Примете меня королевой в «Стража Серебряных Холмов»?'),
        ('You say: I wish to become an adventurer for the Стража Холмов. Will you have me?',
         'Вы: Примете меня искателем приключений в «Стража Холмов»?'),
        ('The scout says: Can you tell me the way to the river commissioner?',
         'Разведчик: Как пройти к уполномоченному по делам речного судоходства?'),
        ('The bard says (to the merchant): I hear that the queen has a real mean streak. Best keep your head down.',
         'Бард > Купцу: Говорят, у королевы жестокий нрав. Лучше не высовываться.'),
        ('The guard says to the queen: Can you tell me the way to the fortress?',
         'Стражник > Королеве: Как добраться до крепости?'),
        ('The bard says: Please guide me to the hunter.', 'Бард: Проводите меня к охотнику.'),
        ('The bard says: Can you tell me where I can find the queen?', 'Бард: Где найти королеву?'),
        ('The guard says: Would you like to join the Поющие Камни? The troupe could use your talent.',
         'Стражник: Вступите в труппу «Поющие Камни»? Нам нужен ваш талант.'),
        ('The bard says: I would love to join the Серебряные Струны. Can I perform with you?',
         'Бард: Хочу в труппу «Серебряные Струны». Можно выступать с вами?'),
        ("The bard says: If you want to find a relative, the hunter lives in a carpenter's shop.",
         'Бард: Ищете родных? Охотник живёт в лавке плотника.'),
        ('If you want to offer your condolences, Урист lives in the village.',
         'Хотите выразить соболезнования? Урист живёт в деревне.'),
        ('You must kill the dragon. This great beast threatens our people with its very presence. Enjoy the hunt!',
         'Убейте дракона. Это огромное чудовище — угроза для нашего народа. Удачной охоты!'),
    ]
    for raw, expected in examples:
        brief = dec(tr[b'announcement'](enc(raw), True))
        full = dec(tr[b'announcement'](enc(raw), False))
        assert brief == expected, (raw, brief, expected)
        assert len(brief) <= 80 and len(brief) < len(full), (brief, full)
        assert dec(tr[b'announcement'](enc(brief))) == brief, brief
    print('Compact lines with all participants:', len(examples))
    draw = lua.eval(b"""function(preview,kind,id,text,a,b)
        local event={id=id,text=text}
        local n=b and 2 or 1
        local rows={[0]={parent=event,str=a},[1]={parent=event,str=b}}
        setmetatable(rows,{__len=function() return n end})
        preview(rows,kind)
        local head,tail=rows[0].str,rows[1].str
        preview(rows,kind)
        assert(rows[0].str==head and rows[1].str==tail)
        assert(event.text==text and event.id==id and rows[0].parent==event and rows[1].parent==event)
        return head,tail
    end""")
    for i, (raw, brief) in enumerate(examples[:5]):
        full = dec(tr[b'announcement'](enc(raw)))
        assert 80 < len(full) <= 96
        for kind in (b'upper', b'journal', b'dialogue'):
            line, _ = draw(tr[b'previews'], kind, i, enc(raw), enc(raw[:80]), None)
            assert dec(line) == (full if kind == b'upper' else brief), (kind, raw, dec(line))
    raw, brief = examples[5]
    head, tail = draw(tr[b'previews'], b'journal', 30, enc(raw), enc(raw[:40]), enc(raw[40:80]))
    assert max(len(head), len(tail)) <= 40 and dec(head+b' '+tail) == brief, (dec(head), dec(tail))
    print('Single and two-row compact previews: 16')


def selection(lua, tr):
    # DFHack vectors are zero-based, including when traversed with ipairs.
    # Two distinct characters deliberately have the same displayed role.
    rows = [
        (78, 301, 'Ask for the whereabouts of the hunter', 'Узнать, где охотник'),
        (77, 411, 'Ask for directions to the fortress', 'Как добраться до крепости?'),
        (78, 302, 'Ask for the whereabouts of the hunter', 'Узнать, где охотник'),
        (80, 503, 'Request a guide to the merchant', 'Проводите меня к купцу'),
        (13, 614, 'Spread rumor of your possession of the treasure', 'Пустить слух, что сокровище у вас'),
        (13, 620, 'Spread rumor of your reunion with the queen', 'Рассказать о воссоединении с королевой'),
        (13, 621, 'Spread rumor of the occupation of the village', 'Передать слух об оккупации деревни'),
    ]
    setup = lua.eval(b"""function(draw, n)
        local list=setmetatable({}, {__len=function() return n end})
        local c={open=true, conv_choice_info=list, adv_announcement={}, choice_scroll_position=0}
        local view={conversation=c, announcements={open=false}}
        local function setbox(box,text) box.text={{value=text}} end
        local function search(q)
            local old_df,old_hack,iterate=df,dfhack,ipairs
            df={global={game={main_interface={adventure=view}}}}
            dfhack={screen={getWindowSize=function() return 128,66 end}}
            ipairs=function(v)
                if v~=list then return iterate(v) end
                return function(a,i) if i+1<n then return i+1,a[i+1] end end,v,-1
            end
            c.conv_string_filter=q
            local ok,msg=pcall(draw,setbox)
            df,dfhack,ipairs=old_df,old_hack,iterate
            assert(ok,msg)
            return list
        end
        local function insert(i,kind,id,text)
            list[i]={orig_index=i, title={}, keywords={}, choice={type=kind, variable1=id, variable2=-1}}
            setbox(list[i].title,text)
        end
        return insert,search
    end""")
    insert, search = setup(tr[b'dialogue'], len(rows))
    for i, (kind, action, raw, _) in enumerate(rows):
        insert(i, kind, action, enc(raw))
    for q, top in [('крепости', [411]), ('купцу', [503]), ('охотник', [301, 302]),
                   ('сокровище', [614]), ('оккупация', [621]), ('воссоединение', [620]),
                   ('охотник', [301, 302]), ('охотник', [301, 302])]:
        menu = search(enc(q))
        ordered = []
        for i in range(len(rows)):
            entry = menu[i]
            kind, action, _, label = rows[entry[b'orig_index']]
            assert dec(entry[b'title'][b'text'][1][b'value']) == label, (q, i)
            assert entry[b'choice'][b'type'] == kind and entry[b'choice'][b'variable1'] == action, (q, i)
            ordered.append(action)
        assert ordered[:len(top)] == top and len(set(ordered)) == len(rows), (q, ordered)
    tr[b'preview_clear']()
    print('Dialogue search: 8 queries, duplicate labels keep different actions')


def check_lines(fn, pairs):
    for source, expected in pairs:
        actual = dec(fn(enc(source)))
        assert actual == expected, (source, actual, expected)
        assert dec(fn(enc(actual))) == actual, ('second pass', actual)


def clashes(tr):
    # Keep these two real events available in release snapshots without screens/.
    titles = {
        2193: 'The clash between the дварф Ровод Корчечертова and eighteen гоблины in Тихокирка in the early spring of 30',
        2200: 'The clash between the дварф Зуглар Сталегранитов and four гоблины in Тихокирка in the early spring of 30',
    }
    pairs = [
        (titles[2193], 'Начало весны 30 года. Схватка. Дварф Ровод Корчечертова против 18 гоблинов в краю «Тихокирка»'),
        (titles[2200], 'Начало весны 30 года. Схватка. Дварф Зуглар Сталегранитов против 4 гоблинов в краю «Тихокирка»'),
        ('The clash between the эльф Рал and twenty-one дварфы in Север in 41',
         '41 г. Схватка. Эльф Рал против 21 дварфа в краю «Север»'),
        ('The clash between the человек Илан and 11 эльфы in Поле in 7',
         '7 г. Схватка. Человек Илан против 11 эльфов в краю «Поле»'),
    ]
    check_lines(tr[b'event_title'], pairs)
    for action, hero, count in [(2193, 'Ровод Корчечертова', 18), (2200, 'Зуглар Сталегранитов', 4)]:
        short = dec(tr[b'event_short'](enc(titles[action]), 78))
        assert len(short) <= 78 and all(token in short for token in
            ['30 г.', hero, 'Тихокирка', f'{count} гоблинов']), (action, short)
    print('Clashes:', len(pairs))


def stories(tr):
    examples = [
        ('The settling of the dwarf Urist in Summerhall in 42',
         '42 г. Дварф Urist селится в краю «Summerhall»'),
        ('The settling of the dwarf Урист in Тихокирка in 42',
         '42 г. Дварф Урист селится в краю «Тихокирка»'),
        ('The settling of Hunter in Серебряные Ручьи in the spring of 50',
         'Весна 50 года. Hunter селится в краю «Серебряные Ручьи»'),
        ('The foundation of Cloudbridge by The Golden Hammers of The Copper Confederacy in the late spring of 4',
         'Конец весны 4 года. Основание поселения «Cloudbridge». Основатели — Golden Hammers (Copper Confederacy)'),
        ('The foundation of Тихокирка by Синие Холмы in 11',
         '11 г. Основание поселения «Тихокирка». Основатели — Синие Холмы'),
        ('The settling of the человек Эша Зимова in Тихокирка in the midwinter of 65',
         'Середина зимы 65 года. Человек Эша Зимова селится в краю «Тихокирка»'),
        ('The settling of the дварф Урист Жемчужин in Синяя Трава in the early spring of 12',
         'Начало весны 12 года. Дварф Урист Жемчужин селится в краю «Синяя Трава»'),
        ('The foundation of Синяя Трава by Лига Холмов of Союз Огня in the late autumn of 12',
         'Конец осени 12 года. Основание поселения «Синяя Трава». Основатели — Лига Холмов (Союз Огня)'),
        ('The foundation of Синие Холмы by Друзья Осени of Круг Мастеров in 4',
         '4 г. Основание поселения «Синие Холмы». Основатели — Друзья Осени (Круг Мастеров)'),
    ]
    check_lines(tr[b'event_title'], examples)
    # F2215 and F2216 are parts of one title. Byte 12 denotes a female
    # animal in the game and would split a record with str.splitlines().
    source = ('The theft of a сырой прудовая черепаха, \x0c from Силообиталище by the белый медведь '
              'Вавана Яснопантерова during The Белый Медведь Rampage in Силообиталище in the early spring of 18')
    full = dec(tr[b'event_title'](enc(source)))
    short = dec(tr[b'event_short'](enc(source), 78))
    assert 'сырая прудовая черепаха, \x0c' in full and 'Набег белого медведя' in full, full
    assert 'сырую прудовую черепаху, \x0c' in short and len(short) <= 78, short
    for raw in ['The settling of never translated in Eagle in 5',
                'The foundation of unknown land by Something in 4',
                'The settling of the dwarf Urist in a half translated place in 42']:
        assert tr[b'event_title'](enc(raw)) == enc(raw)
    print('Settlement, foundation and theft examples:', len(examples) + 1)


def thefts(tr):
    examples = [
        ('атласный шпат корона', 'Ненависть Целует', 'Тларбин', 'Кража', 14),
        ('large серый халцедон', 'Судно Глушит', 'Тлеегус', 'Второй Кража', 59),
        ('large молочный кварц', 'Команда Собирает Складки', 'Тробобоклайгис', 'Кража', 72),
        ('гагат браслет', 'Злохмурый', 'Блирбис', 'Одиннадцатый Кража', 29),
        ('large белый халцедон', 'Ударозалы', 'Тлеегус', 'Пятый Кража', 9),
    ]
    for item, site, name, event, year in examples:
        raw = f'The theft of a {item} from {site} by the кобольд {name} during The {event} at {site} in {year}'
        full = dec(tr[b'event_title'](enc(raw)))
        short = dec(tr[b'event_short'](enc(raw), 78))
        assert f'из поселения «{site}»' in full and name in full, full
        assert site in short and name in short and len(short) <= 78, short
    for prefix, beast, caption in [
        ('', 'Белый Медведь', 'Набег белого медведя'),
        ('Второй ', 'Белый Медведь', 'Второй набег белого медведя'),
        ('', 'Волк', 'Набег волка'),
        ('Третий ', 'Дракон', 'Третий набег дракона'),
    ]:
        raw = f'The theft of a корона from Ударозалы by the {beast.lower()} Орак during The {prefix}{beast} Rampage in Ударозалы in 5'
        full = dec(tr[b'event_title'](enc(raw)))
        assert full.endswith('Событие — ' + caption), full
    for enemy in ('эттин Нгок', 'дракон Отак'):
        raw = f'The theft of a корона from Тайноветка by the эттин Нгок during The Второй Rampage of the {enemy} in Тайноветка in 8'
        full = dec(tr[b'event_title'](enc(raw)))
        assert 'Второй набег' in full and enemy.split()[-1] in full and full.count('Нгок') == 1, full
    print('Theft sites and rampages:', len(examples) + 6)


def diplomacy(tr):
    pairs = [
        ('The acceptance of an offer of peace from Кактусы Распри by Ужасы Брызг in the early summer of 2',
         'Начало лета 2 года. Ужасы Брызг принимают мирное предложение Кактусов Распри'),
        ('The rejection of an offer of peace from Река Бурь by Ужасы Брызг in the midsummer of 13',
         'Середина лета 13 года. Ужасы Брызг отклоняют мирное предложение Реки Бурь'),
        ('The acceptance of an offer of peace from Дубовые Империи by Искусственный Бич in the early summer of 24',
         'Начало лета 24 года. Искусственный Бич принимает мирное предложение Дубовых Империй'),
        ('The rejection of an offer of peace from Яркие Пауки by Праведное Золото in 14',
         '14 г. Праведное Золото отклоняет мирное предложение Ярких Пауков'),
    ]
    check_lines(tr[b'event_title'], pairs)
    print('Peace offers:', len(pairs))


def seasons(tr):
    base = 'The settling of the горлак Слет Клеймомерцева in Тихокирка'
    expected = 'Горлак Слет Клеймомерцева селится в краю «Тихокирка»'
    pairs = []
    for when, label in [
        ('early winter', 'Начало зимы'), ('начало зимы', 'Начало зимы'),
        ('midautumn', 'Середина осени'), ('mid autumn', 'Середина осени'),
        ('середина осени', 'Середина осени'), ('конец весны', 'Конец весны'),
        ('summer', 'Лето'), ('late spring', 'Конец весны'),
    ]:
        pairs.append((f'{base} in the {when} of 11', f'{label} 11 года. {expected}'))
    check_lines(tr[b'event_title'], pairs)
    mixed = 'The foundation of Хмурый Берег by Пылающая Башня of Огненный Союз in the начало зимы of 15'
    short = dec(tr[b'event_short'](enc(mixed), 78))
    assert 'зим' in short.lower() and '15 г.' in short and 'Основание' in short, short
    print('English and mixed dates:', len(pairs) + 1)


def festival(tr):
    events = [
        ('A concert', 'Концерт'), ('A dance competition', 'Состязание по танцам'),
        ('A music competition', 'Состязание музыкантов'), ('A poetry competition', 'Состязание поэтов'),
        ('A flying race', 'Состязание в полёте'), ('A gladiatory competition', 'Гладиаторские бои'),
        ('A performance', 'Выступление'), ('A performance of Hello Mountain', 'Исполнение «Hello Mountain»'),
        ('A recital of Светлая Весна', 'Чтение «Светлая Весна»'),
        ('A recital of «Help!»', 'Чтение «Help!»'),
        ('A performance of the Song of Dawn', 'Исполнение «Song of Dawn»'),
        ('A wrestling competition', 'Состязание по борьбе'),
    ]
    suffix = ' held by Серебряные Руки in Амбар as part of День Урожая in the early spring of 12'
    ending = ' на празднике «День Урожая» в краю «Амбар». Устроители — Серебряные Руки'
    check_lines(tr[b'event_title'], [(a + suffix, 'Начало весны 12 года. ' + b + ending) for a, b in events])
    for raw, title in events:
        short = dec(tr[b'event_short'](enc(raw + suffix), 78))
        assert title in short and len(short) <= 78 and '12 г.' in short, (raw, short)
    for bad in ['A contest of unknown form', 'A performance of never translated']:
        text = enc(bad + suffix)
        assert tr[b'event_title'](text) == text
    print('Festival titles and protected work names:', len(events))


def check_event_menu(lua, tr, cases, *, slot=8, selected=None):
    """Keep ID, search text and label aligned in two differently ordered lists."""
    setup = lua.eval(b"""function(entries, selected, slot)
        local n = #entries
        local function vector(reverse)
            local rows = {}
            for i=0,n-1 do
                local pair=entries[reverse and n-i or i+1]
                rows[i]={type=12, id=pair[1], list_name=pair[2]}
            end
            return setmetatable(rows,{__len=function() return n end})
        end
        return {open=true,mode=6,relevant_choice=slot,relevant_id=selected,para_tex_width=78,scroll_position_choice=0,
            choice=vector(true),base_choice=vector(false)}
    end""")
    if selected is None:
        selected = cases[0][0]
    data = lua.table_from([[key, enc(raw)] for key, raw, _, _ in cases], recursive=True)
    menu = setup(data, selected, slot)
    tr[b'perform_clear']()
    for _ in range(2):
        tr[b'perform'](menu)
        assert menu[b'relevant_id'] == selected and menu[b'relevant_choice'] == slot
        for field, order in [(b'choice', cases[::-1]), (b'base_choice', cases)]:
            for i, (action, _, full, brief) in enumerate(order):
                row = menu[field][i]
                assert row[b'id'] == action and row[b'type'] == 12
                assert row[b'list_name'] == enc(full), (action, dec(row[b'list_name']), full)
                assert row[b'print_name'] == enc(brief) and len(brief) <= 78, (action, dec(row[b'print_name']), brief)
                assert row[b'simple_filter_name'] == enc(full.lower().replace('ё', 'е')), action
    return menu


def stolen_gems(lua, tr):
    cases = []
    for action, actor, place, where, material, nom, acc, number, order, year in [
        (3764, 'Тлеегус', 'Землели', 'из поселения «Землели»',
         'бирюза', 'крупная бирюза', 'крупную бирюзу', 'Пятый', 'Пятая', 27),
        (655, 'Тлеегус', 'Зияющее Копьё', 'из Зияющего Копья',
         'тигровое железо', 'крупное тигровое железо', 'крупное тигровое железо', 'Второй', 'Вторая', 3),
        (1953, 'Чраймис', 'Изумрудосоюзник', 'из Изумрудосоюзника',
         'тигровое железо', 'крупное тигровое железо', 'крупное тигровое железо', 'Второй', 'Вторая', 14),
        (8269, 'Слишангер', 'Изумрудосоюзник', 'из Изумрудосоюзника',
         'бирюза', 'крупная бирюза', 'крупную бирюзу', 'Восьмой', 'Восьмая', 45),
    ]:
        raw = (f'The theft of a large {material} from {place} by the кобольд {actor} '
               f'during The {number} Кража at {place} in {year}')
        full = f'{year} г. Кобольд {actor} крадёт предмет «{nom}» {where}. Событие — {order} кража'
        brief = f'{year} г. {actor} крадёт предмет «{nom}» {where}'
        cases.append((action, raw, full, brief))
        for source in (raw, raw.replace('large ', 'крупный '), raw.replace('large ' + material, nom)):
            check_lines(tr[b'event_title'], [(source, full)])
            narrow = dec(tr[b'event_short'](enc(source), 48))
            assert narrow.startswith(f'{year} г. {actor} крадёт {acc}') and len(narrow) <= 48, narrow
    check_event_menu(lua, tr, cases)
    print('Stolen gemstones: feminine and neuter names, four actions and two widths')


def single_foe(lua, tr):
    # Both visible pages of theatre114Big1D list the same event (16580).
    raw = ('The clash between the человек Стозу Крадопохотливов and a single человек '
           'in Рококолесованный in the early spring of 65')
    full = ('Начало весны 65 года. Схватка. Человек Стозу Крадопохотливов против одного человека '
            'в краю «Рококолесованный»')
    brief = '65 г. Схватка. Стозу Крадопохотливов против одного человека — Рококолесованный'
    assert len(brief) == 78
    check_event_menu(lua, tr, [(16580, raw, full, brief)])
    for width in (72, 62, 54, 48):
        caption = dec(tr[b'event_short'](enc(raw), width))
        assert len(caption) <= width and '...' not in caption and '65 г.' in caption, (width, caption)
        assert 'Стозу Крадопохотливов' in caption and 'человека' in caption and 'против' in caption, caption
    pairs = []
    for subject, number, gen in [('человек', 'один', 'одного человека'), ('гоблин', 'один', 'одного гоблина'),
                                 ('эльф', 'один', 'одного эльфа'), ('дварф', 'один', 'одного дварфа'),
                                 ('волк', 'один', 'одного волка'), ('пума', 'одна', 'одной пумы'),
                                 ('чудовище', 'одно', 'одного чудовища'),
                                 ('прудовая черепаха', 'одна', 'одной прудовой черепахи')]:
        for count in ('a single', '1', 'one', number):
            source = raw.replace('a single человек', count + ' ' + subject)
            pairs.append((source, full.replace('одного человека', gen)))
            caption = dec(tr[b'event_short'](enc(source), 78))
            assert '...' not in caption and 'Стозу Крадопохотливов' in caption and '65 г.' in caption, caption
    for term in ('human', 'люди'):
        pairs.append((raw.replace('a single человек', 'a single ' + term), full))
    check_lines(tr[b'event_title'], pairs)
    for phrase in ('a single unknown word', 'a single Hunter', 'a single «Help!»', 'several creatures'):
        source = raw.replace('a single человек', phrase)
        assert tr[b'event_title'](enc(source)) == enc(source), source
    print('Single opponents:', len(pairs), 'variants, full name and action 16580')


def shell_thefts(lua, tr):
    # The original English template and the numerical action come from
    # performList.txt in theatre1, theatreBig1 and theatreBig2 respectively.
    cases = [
        (1727, 'The theft of a луноулитка панцирный кольцо from Светофантомы by the кобольд Гридикилус '
               'during The Восьмой Кража at Светофантомы in 25',
         '25 г. Кобольд Гридикилус крадёт предмет «кольцо из раковины луноулитки» из поселения «Светофантомы». '
         'Событие — Восьмая кража',
         '25 г. Гридикилус крадёт кольцо из раковины луноулитки — Светофантомы'),
        (5467, 'The theft of a улитка панцирный статуэтка from Ненавистный Дворец in Челюстебич by the кобольд Дралмис '
               'during The Десятый Кража at Челюстебич in 35',
         '35 г. Кобольд Дралмис крадёт предмет «статуэтка из раковины улитки» у Ненавистного Дворца '
         'в краю «Челюстебич». Событие — Десятая кража',
         '35 г. Дралмис крадёт статуэтку из раковины улитки у Ненавистного Дворца'),
        (3096, 'The theft of a прудовая черепаха панцирный корона from Злохмурый by the кобольд Блирбис '
               'during The Восьмой Кража at Злохмурый in 23',
         '23 г. Кобольд Блирбис крадёт предмет «корона из панциря прудовой черепахи» из поселения «Злохмурый». '
         'Событие — Восьмая кража',
         '23 г. Блирбис крадёт корону из панциря прудовой черепахи — Злохмурый'),
    ]
    check_event_menu(lua, tr, cases)
    for action, raw, full, brief in cases:
        for label in ('панцирный', 'панцирное', 'панцирная', 'панцирь', 'shell'):
            source = raw.replace('панцирный', label)
            check_lines(tr[b'event_title'], [(source, full)])
            narrow = brief.split(' — ')[0].split(' у ')[0]
            for width, expected in ((78, brief), (62, narrow)):
                actual = dec(tr[b'event_short'](enc(source), width))
                assert actual == expected and len(actual) <= width, (action, width, actual, expected)
    # A name that happens to contain an animal is an artifact, not raw material.
    source = cases[0][1].replace('луноулитка панцирный кольцо', 'Луноулитка Зари')
    assert '«Луноулитка Зари»' in dec(tr[b'event_title'](enc(source)))
    print('N06-197 to 199: shells, 3 thefts at widths 78 and 62, search titles and action IDs')


def necromancers(lua, tr):
    # Reassembled book titles from classicBooks1. The menu IDs are test
    # values, not the book page numbers or the historical figure links.
    cases = [
        (101, 'the settling of the дварф necromancer Удил Истиннострелова in Исхлёстанные Чернила in 155',
         '155 г. Дварф-некромант Удил Истиннострелова селится в краю «Исхлёстанные Чернила»',
         '155 г. Удил Истиннострелова селится в краю «Исхлёстанные Чернила»'),
        (102, 'the settling of the дварф necromancer Тобул Зеркалокопейщиков in Посохоклещи in the late autumn of 219',
         'Конец осени 219 года. Дварф-некромант Тобул Зеркалокопейщиков селится в краю «Посохоклещи»',
         'Конец осени 219 г. Тобул Зеркалокопейщиков селится в краю «Посохоклещи»'),
        (103, 'the settling of the дварф necromancer Тулон Гильдиесоветова in Растоптанная Краска in the midsummer of 148',
         'Середина лета 148 года. Дварф-некромант Тулон Гильдиесоветова селится в краю «Растоптанная Краска»',
         'Лето 148 г. Тулон Гильдиесоветова селится в краю «Растоптанная Краска»'),
    ]
    check_event_menu(lua, tr, cases)
    actors = ('дварф necromancer', 'dwarf necromancer', 'дварф некромант', 'дварф-некромант')
    check_lines(tr[b'event_title'], [
        ('The journey of the человек некромант Дотан Скакунолодыжкова to Сияющая Муть in the early summer of 71',
         'Начало лета 71 года. Человек некромант Дотан Скакунолодыжкова отправляется в «Сияющая Муть»'),
        ("The человек Эпо Гребопевов's cornering of the гоблин некромант Нгерксунг Безднокошмарова",
         'Человек Эпо Гребопевов загоняет в угол гоблина-некроманта по имени Нгерксунг Безднокошмарова'),
    ])
    for _, raw, full, brief in cases:
        for actor in actors:
            english = raw.replace('дварф necromancer', actor)
            # Native roster spelling belongs to the saved filter text.
            expected = full.replace('Дварф-некромант', 'Дварф некромант') if actor == 'дварф некромант' else full
            check_lines(tr[b'event_title'], [(english, expected)])
            assert dec(tr[b'event_short'](enc(english), 78)) == brief
    lines = [
        ('The human necromancer says: Help!', 'Человек-некромант: Помогите!'),
        ('Tell me about the elf necromancer.', 'Расскажите об эльфе-некроманте.'),
        ('Tell me about Necromancer.', 'Что вам говорит имя «Necromancer»?'),
    ]
    for actor in actors:
        lines.extend([
            (f'The {actor} Тобул says: Hello.', 'Дварф-некромант Тобул: Здравствуйте.'),
            (f'Tell me about the {actor} Тобул.', 'Расскажите о дварфе-некроманте по имени Тобул.'),
            (f'Please guide me to the {actor}.', 'Прошу, проводите меня к дварфу-некроманту.'),
            (f'I am looking for the {actor}.', 'Я ищу дварфа-некроманта.'),
        ])
    check_lines(tr[b'announcement'], lines)
    print('Necromancers:', len(cases), 'titles,', len(lines), 'phrases')


def justice(lua, tr):
    # theatre114Big1C/eventPages.txt. Each source row has a numerical
    # action, the complete search title and the limited in-game caption.
    cases = [
        (4420,
         "The человек Эпо Гребопевов's cornering of the гоблин Нгерксунг Безднокошмарова",
         "Человек Эпо Гребопевов загоняет в угол гоблина по имени Нгерксунг Безднокошмарова",
         "Эпо Гребопевов загоняет в угол Нгерксунг Безднокошмарову"),
        (5757,
         "Дача взяткиthe человек Нор Хранилолупов as the justiciar of Отчётливые Народы in the early spring "
         "of 36",
         "Начало весны 36 года. Человек Нор Хранилолупов начинает брать взятки на посту юстициара в "
         "сообществе «Отчётливые Народы»",
         "Начало весны 36 г. Юстициар Нор Хранилолупов берёт взятки (Отчётливые Народы)"),
        (10364,
         "The wrongful conviction of the человек Нифих Моллюскопоцелуев for treason by Отчётливые Народы "
         "after the человек некромант Касаст Датоступова fooled the человек Нор Хранилолупов with fabricated "
         "evidence in the midautumn of 50",
         "Середина осени 50 года. Сообщество «Отчётливые Народы» несправедливо осуждает за измену человека "
         "по имени Нифих Моллюскопоцелуев. Человек-некромант Касаст Датоступова предъявляет подложные улики "
         "и вводит в заблуждение человека по имени Нор Хранилолупов",
         "Середина осени 50 г. Несправедливый приговор за измену. Нифих Моллюскопоцелуев"),
        (15815,
         "The wrongful conviction of the человек Бекат Истинноплесков for treason by Отчётливые Народы after "
         "the человек Овба Палегонова fooled the человек Бекат Истинноплесков with fabricated evidence at "
         "the behest of the человек некромант Касаст Датоступова in the late spring of 63",
         "Конец весны 63 года. Сообщество «Отчётливые Народы» несправедливо осуждает за измену человека по "
         "имени Бекат Истинноплесков. Человек Овба Палегонова предъявляет подложные улики и вводит в "
         "заблуждение человека по имени Бекат Истинноплесков. К обману подстрекает человек-некромант Касаст "
         "Датоступова",
         "Конец весны 63 г. Несправедливый приговор за измену. Бекат Истинноплесков"),
    ]
    check_lines(tr[b'event_title'], [(src, full) for _, src, full, _ in cases])
    check_event_menu(lua, tr, cases)
    for event_id, raw, full, caption in cases:
        assert dec(tr[b'event_short'](enc(raw), 78)) == caption
        assert '...' not in caption
        if event_id == 4420:
            check_lines(tr[b'event_title'], [(raw.replace('cornering of', 'окружение'), full)])
        elif event_id == 5757:
            for start in ('The bribery of ', 'Дача взятки ', 'the bribery of '):
                check_lines(tr[b'event_title'], [(raw.replace('Дача взятки', start), full)])
        else:
            for en, ru in [
                ('wrongful conviction of ', 'несправедливое осуждение '), ('treason', 'измена'),
                (' after ', ' после '), (' fooled ', ' одурачил '),
                (' with fabricated evidence', ' сфабрикованными доказательствами'),
                (' at the behest of ', ' по велению '),
            ]:
                if en not in raw:
                    continue
                mixed = raw.replace(en, ru)
                assert dec(tr[b'event_title'](enc(mixed))) == full, (event_id, mixed)
                assert dec(tr[b'event_short'](enc(mixed), 78)) == caption
    for raw in ('The wrongful conviction of the дварф Урист for treason by Камни after a delay in 36',
                'The bribery of the человек Нор as the unknown rank of Арка in 51',
                "The дварф Урист's cornering of an unknown thing", 'A tale about the bribery of the judge'):
        assert dec(tr[b'event_title'](enc(raw))) == raw, raw
    print('N06-087 to 090: cornering, bribery, fabricated evidence, dates and event actions')


def filtered_names(lua, tr):
    # In a filtered list there is no final field redraw. Recreate the
    # source templates for the recorded titles in theatre114Big2C.
    cases = []
    for key, race, name, place, year in [
        (15836, 'человек', 'Окна Нимомуштров', 'Изогнутый Коготь', 71),
        (17232, 'человек', 'Окна Нимомуштров', 'Опрысканная Гроздь', 74),
        (15503, 'эльф', 'Сало Советоакулов', 'Брызгоолень', 70),
        (4055, 'эльф', 'Сало Советоакулов', 'Покорённая Поэма', 29),
        (1240, 'человек-толстошлемник', 'Рагу Покроворывова', 'Мягкий Холм', 8),
    ]:
        raw = f'The settling of the {race} {name} in {place} in {year}'
        full = f'{year} г. {race.capitalize()} {name} селится в краю «{place}»'
        brief = f'{year} г. {name} ({race}) селится в краю «{place}»'
        cases.append((key, raw, full, brief))
    cases.extend([
        (17011, "The человек Окна Нимомуштров's attack on the дварф Стодир Колыбекнутов",
         'Человек Окна Нимомуштров нападает на дварфа по имени Стодир Колыбекнутов',
         'Окна Нимомуштров (человек) нападает на дварфа по имени Стодир Колыбекнутов'),
        (18362, 'The marriage of the человек Окна Нимомуштров and the человек Аго Траншеежонглова in 77',
         '77 г. Человек Окна Нимомуштров и человек Аго Траншеежонглова вступают в брак',
         '77 г. Окна Нимомуштров (человек) и человек Аго Траншеежонглова вступают в брак'),
    ])
    check_event_menu(lua, tr, cases)
    for _, raw, full, brief in cases:
        assert dec(tr[b'event_short'](enc(raw), 78)) == brief
        assert dec(tr[b'event_title'](enc(raw))) == full
        narrow = dec(tr[b'event_short'](enc(raw), 62))
        assert len(narrow) <= 62 and '...' not in narrow, narrow
    other = 'The marriage of the дварф Рал Торгов and the эльф Сало Советоакулов in 59'
    assert dec(tr[b'event_short'](enc(other), 78)) == (
        '59 г. Дварф Рал Торгов и Сало Советоакулов (эльф) вступают в брак')
    for literal in ('Окна Надежды', 'Сало и Лук', 'Рагу из Репы'):
        raw = f'The settling of the эльф Урист in {literal} in 32'
        assert f'«{literal}»' in dec(tr[b'event_short'](enc(raw), 78))
    print('N06-113 to 119: protected names, marriages, settlements and attacks')


def dingo(lua, tr):
    # theatre114Big1C and the original source templates in theatreBig1.
    cases = []
    for event_id, name in [(7261, 'Морул Латуннозевова'), (7266, 'Солон Топороберегов'),
                           (7271, 'Каттен Обителекрышев')]:
        raw = f"The динго Лук Шёпототлова's attack on the дварф {name}"
        full = f'Динго Лук Шёпототлова нападает на дварфа по имени {name}'
        brief = f'Лук Шёпототлова (динго) нападает на дварфа по имени {name}'
        cases.append((event_id, raw, full, brief))
    cases.append((4783, 'The settling of the динго Лук Шёпототлова in Светлая Топь in 32',
                  '32 г. Динго Лук Шёпототлова селится в краю «Светлая Топь»',
                  '32 г. Лук Шёпототлова (динго) селится в краю «Светлая Топь»'))
    check_event_menu(lua, tr, cases)
    for _, source, full, brief in cases:
        assert dec(tr[b'event_short'](enc(source), 78)) == brief
        for name in ('Лука', 'Лукерья', 'Луковица'):
            assert dec(tr[b'event_short'](enc(source.replace(' Лук ', f' {name} ')), 78)) == (
                full.replace(' Лук ', f' {name} '))
    site = 'The construction of Спелый Лук in Воерынок by Лепесток Вершин of Латунные Когти in 1'
    assert '«Спелый Лук»' in dec(tr[b'event_short'](enc(site), 78))
    print('N06-091: named dingo in four events, protected site and similar names')


def protected_actor(lua, tr):
    # N06-043. theatre1/moreS5 supplied the untouched English template.
    # In theatre114A the game reread the display string as "Тела минотавра".
    raw = "The минотавр Тела Щетиносвятов's attack on the гоблин Арструк Злоданов"
    full = 'Минотавр Тела Щетиносвятов нападает на гоблина по имени Арструк Злоданов'
    brief = 'Тела Щетиносвятов (минотавр) нападает на гоблина по имени Арструк Злоданов'
    assert dec(tr[b'event_title'](enc(raw))) == full
    for width in (74, 78, 96):
        assert dec(tr[b'event_short'](enc(raw), width)) == brief
    for width in (67, 70, 73):
        assert dec(tr[b'event_short'](enc(raw), width)) == (
            'Тела Щетиносвятов (минотавр) нападает на гоблина Арструка Злоданова')
    for name in ('Тело', 'Тель', 'Телар', 'Телаир', 'Арун'):
        source = raw.replace('Тела ', name + ' ')
        assert dec(tr[b'event_short'](enc(source), 78)) == full.replace('Тела ', name + ' ')
    other = raw.replace('минотавр Тела Щетиносвятов', 'дварф Тела Лунов')
    assert dec(tr[b'event_short'](enc(other), 78)).startswith('Тела Лунов (дварф) нападает на ')
    place = 'The foundation of Минотавр Тела by Камни of Холмы in 35'
    assert '«Минотавр Тела»' in dec(tr[b'event_short'](enc(place), 78))
    check_event_menu(lua, tr, [(1214, raw, full, brief)])
    print('N06-043: name, species, event 1214 and search text retained')
    for event_id, person, site, year in [
        (6511, 'Луки Ключезевова', 'Жрецочердак', 39),
        (9413, 'Мел Поединкокалова', 'Намыленные Лета', 48),
        (13707, 'Мел Поединкокалова', 'Корчелета', 59),
        (12722, 'Мел Поединкокалова', 'Тихобрусок', 57),
        (15845, 'Луки Лупосудов', 'Светоговор', 71),
    ]:
        raw = f'The settling of the человек {person} in {site} in {year}'
        full = f'{year} г. Человек {person} селится в краю «{site}»'
        brief = f'{year} г. {person} (человек) селится в краю «{site}»'
        assert dec(tr[b'event_title'](enc(raw))) == full
        assert dec(tr[b'event_short'](enc(raw), 78)) == brief, (event_id, raw)
        check_event_menu(lua, tr, [(event_id, raw, full, brief)])
    mercenary = 'The mercenary operation of the человек Мел Стремобиров, based in Направленный Лес in 71'
    assert dec(tr[b'event_short'](enc(mercenary), 78)) == (
        '71 г. Мел Стремобиров (человек) становится наёмником. База — Направленный Лес')
    for name in ('Мели', 'Меловой', 'Лукия', 'Лука'):
        source = f'The settling of the человек {name} Лупосудов in Светоговор in 71'
        assert f'Человек {name} Лупосудов' in dec(tr[b'event_short'](enc(source), 78))
    print('N06-046: five settlers and a mercenary with names matching common nouns')
    source = 'The settling of the минотавр Тела Щетиносвятов in Усталое Поле in 1'
    assert dec(tr[b'event_short'](enc(source), 78)) == (
        '1 г. Тела Щетиносвятов (минотавр) селится в краю «Усталое Поле»')
    source = 'The journey of the человек Киту Пятнокусова to Редкие Пальцы in the early autumn of 25'
    assert dec(tr[b'event_short'](enc(source), 78)) == (
        'Начало осени 25 года. Человек Киту Пятнокусова отправляется в «Редкие Пальцы»')


def reunion(lua, tr):
    # N06-052, theatre114B/sites15p27:40. In this world there are
    # three people, unlike the two pairs in the earlier archives.
    raw = ('The reunion of the дварф Лорбам Горнобоева with the дварф Ког Корономашинов '
           'and the дварф Дорен Кнутокопова in Тихокирка in 23')
    full = ('23 г. Воссоединение в краю «Тихокирка». Дварф Лорбам Горнобоева, '
            'дварф Ког Корономашинов и дварф Дорен Кнутокопова')
    brief = '23 г. Воссоединение. Лорбам Горнобоева, Ког Корономашинов и Дорен Кнутокопова'
    assert dec(tr[b'event_title'](enc(raw))) == full
    assert dec(tr[b'event_short'](enc(raw), 78)) == brief and len(brief) == 77
    assert dec(tr[b'event_short'](enc(raw), len(full))) == full
    menu = check_event_menu(lua, tr, [(1644, raw, full, brief)], slot=7)
    for field in (b'choice', b'base_choice'):
        query = dec(menu[field][0][b'simple_filter_name'])
        for key in ('ког корономашинов', 'дорен кнутокопова', 'лорбам горнобоева', 'тихокирка', 'воссоединение'):
            assert key in query
    for separator in (' and the ', ', and the '):
        group = ('The reunion of the дварф Рал with the эльф Зол, the дварф Тос' +
                 separator + 'человек Мел in Заря in the late autumn of 16')
        assert dec(tr[b'event_title'](enc(group))) == (
            'Конец осени 16 года. Воссоединение в краю «Заря». Дварф Рал, эльф Зол, дварф Тос и человек Мел')
        assert dec(tr[b'event_short'](enc(group), 78)) == 'Конец осени 16 г. Воссоединение. Рал, Зол, Тос и Мел'
    pair = 'The reunion of the дварф Сарвеш Узоросферов with the дварф Ател Миростолбова in Долгие Труды in 58'
    assert dec(tr[b'event_title'](enc(pair))) == (
        '58 г. Дварф Сарвеш Узоросферов и дварф Ател Миростолбова снова встречаются в краю «Долгие Труды»')
    for title in ('«Rock and the Stone»', '«Рал and the дварф Зол»'):
        invalid = f'The reunion of the дварф Рал with the {title} in Заря in 16'
        assert dec(tr[b'event_title'](enc(invalid))) == invalid
    print('N06-052: reunion of two, three and four people, event 1644, search and date')


def tactics(lua, tr):
    # theatre114Big1A/sites84, slots 55, 63 and 64 (not on its first page).
    duel = ('The tactical contest between the человек Элана Культоконечностова and the гоблин Олнго Ужасосвежевова '
            'in Паукоизбитый in the early spring of 65')
    full = ('Начало весны 65 года. Поединок тактиков в краю «Паукоизбитый». '
            'Человек Элана Культоконечностова и гоблин Олнго Ужасосвежевова')
    short = 'Весна 65 г. Поединок тактиков. Элана Культоконечностова и Олнго Ужасосвежевова'
    scenario = 'A tactical situation in Паукоизбитый in the early spring of 65'
    caption = 'Начало весны 65 года. Тактическая ситуация в краю «Паукоизбитый»'
    cases = [
        (duel, full),
        (duel.replace('The tactical contest between', 'Тактическое соревнование между'), full),
        (duel.replace('the early spring', 'the начало весны'), full),
        (scenario, caption),
        (scenario.replace('A tactical situation', 'Тактическая ситуация'), caption),
        ('The tactics of the дварф Рал in Яр in 40', '40 г. Тактика в краю «Яр». Дварф Рал'),
        ('A tactical situation in the wilds in 19', '19 г. Тактическая ситуация в диких землях'),
    ]
    check_lines(tr[b'event_title'], cases)
    assert len(short) == 78 and dec(tr[b'event_short'](enc(duel), 78)) == short
    for raw in ('The tactical contest between the дварф Рал and the ', 'A tactical situation beyond the hills',
                'The tactical contest between «Rock and Stone» in Яр in 40'):
        assert dec(tr[b'event_title'](enc(raw))) == raw
    menu = check_event_menu(lua, tr, [(16568, duel, full, short), (16576, scenario, caption, caption),
                                     (16577, scenario, caption, caption)], slot=64, selected=16577)
    for field in (b'choice', b'base_choice'):
        for index in range(3):
            assert 'паукоизбитый' in dec(menu[field][index][b'simple_filter_name'])
    print('Tactical events: 16568, 16576 and 16577, identical names retain distinct IDs')


def wide_stories(lua, grammar, tr):
    # Big2F has a different roster and a partly translated religious office.
    office = ('The election of the дварф Сигун Пажепрыгова to the position of священный lark '
              'of Ошеломительное Учение in the early autumn of 67')
    loot = ('The looting of Мёртвые Кальмары — Вёсла Гребли from Гильдия Восхваляет by the гоблин '
            'Асно Ненавистоложев during The Мародёрство of Гильдия Восхваляет in the late winter of 53')
    victory = 'The subduing of the кобольд Лрайлбус by the дварф Фикод Верёвкотолкова in 7'
    leaving = 'The end of the membership of the дварф Аблел Фонтанозлатова in Ошеломительное Учение in 51'
    full = 'Начало осени 67 года. Выборы. Дварф Сигун Пажепрыгова — носитель титула «Священный жаворонок» (Ошеломительное Учение)'
    win = '7 г. Дварф Фикод Верёвкотолкова одолевает кобольда по имени Лрайлбус'
    left = '51 г. Дварф Аблел Фонтанозлатова покидает «Ошеломительное Учение»'
    cases = [
        (14562, office, full, 'Начало осени 67 г. Выборы. Сигун Пажепрыгова — «Священный жаворонок»'),
        (9771, loot, 'Конец зимы 53 года. Разграбление поселения «Гильдия Восхваляет». '
                     'Гоблин Асно Ненавистоложев уносит «Мёртвые Кальмары — Вёсла Гребли»',
         '53 г. Грабёж. Асно Ненавистоложев уносит «Мёртвые Кальмары — Вёсла Гребли»'),
        (1135, victory, win, win), (9073, leaving, left, left),
    ]
    check_event_menu(lua, tr, cases, selected=9771)
    for given in ('Бембул Строесуществова', 'Молдат Ученоглазурова', 'Рисен Грубосуждённова', 'Тикут Сандалиетеатров'):
        raw = office.replace('Сигун Пажепрыгова', given)
        label = dec(tr[b'event_short'](enc(raw), 54))
        assert '«Священный жаворонок»' in label and len(label) <= 54, label
    win54 = dec(tr[b'event_short'](enc(victory), 54))
    assert 'кобольда Лрайлбус' not in win54, win54
    for title in ('священный lark', 'sacred lark'):
        assert dec(tr[b'event_title'](enc(office.replace('священный lark', title)))) == full
        check_lines(tr[b'announcement'], [
            (f'The {title} says: Hello. Who are you?', 'Носитель титула «Священный жаворонок»: Здравствуйте. Кто вы?'),
            (f'The {title} Урист says: Hello.', 'Носитель титула «Священный жаворонок» (Урист): Здравствуйте.'),
        ])
        assert dec(grammar[b'route_topic'](enc(f'Ask about the {title}'))) == 'Спросить о носителе титула «Священный жаворонок»'
    for width in (85, 78, 62, 54):
        for (action, raw, _, _), tokens in zip(cases, [
            ('67 г.', 'Выборы', 'Священный жаворонок'), ('53 г.', 'Грабёж', 'Мёртвые Кальмары'),
            ('7 г.', 'Фикод', 'Лрайлбус'), ('51 г.', 'Аблел', 'Ошеломительное Учение'),
        ]):
            short = dec(tr[b'event_short'](enc(raw), width))
            assert len(short) <= width and '...' not in short and all(x in short for x in tokens), (action, width, short)
    for raw in [office.replace('священный lark', 'unrelated lark'), victory.replace(' by ', ' near '),
                leaving.split(' in ')[0], loot.replace('Мародёрство', 'unrecognized event'),
                '«The subduing of the bear by the bard»']:
        assert dec(tr[b'event_title'](enc(raw))) == raw, raw
    print('Wide world: sacred lark, looting, subduing and end of membership at four widths')


def mentor_and_title(lua, grammar, tr):
    election = ('The election of the дварф Илрал Печатекрывов to the position of holy cave '
                'of Учения Аметиста in the early winter of 77')
    study = ('The apprenticeship of the человек Утрос Волночерепицева under the дварф '
             'Морул Гробоуравновешеннова in the midspring of 66')
    cases = [
        (18839, election,
         'Начало зимы 77 года. Выборы. Дварф Илрал Печатекрывов — носитель титула «Священная пещера» (Учения Аметиста)',
         'Зима 77 г. Выборы. Илрал Печатекрывов — «Священная пещера» (Учения Аметиста)'),
        (14107, study,
         'Середина весны 66 года. Дварф Морул Гробоуравновешеннова берёт в ученики человека по имени Утрос Волночерепицева',
         'Весна 66 г. Морул Гробоуравновешеннова берёт в ученики Утрос Волночерепицеву'),
    ]
    check_lines(tr[b'event_title'], [
        (study.replace(' in the midspring', ' in Покорённая Поэма in the midspring'), cases[1][2] + ' в краю «Покорённая Поэма»'),
        ('The apprenticeship of the эльф Мала under the дварф Ур in 66',
         '66 г. Дварф Ур берёт в ученики эльфа по имени Мала'),
        ('The denial of apprenticeship of the эльф Мала under the дварф Ур in Яр in 66',
         '66 г. Дварф Ур отказывается взять в ученики эльфа по имени Мала в краю «Яр»'),
        (election.replace('holy cave', 'high priest'),
         'Начало зимы 77 года. Выборы. Дварф Илрал Печатекрывов — верховный жрец (Учения Аметиста)'),
    ])
    for raw in [study.split(' under ')[0], study.replace(' under ', ' beside '),
                election.replace('holy cave', 'unknown office'), '«The apprenticeship of Stone under Fire»']:
        assert dec(tr[b'event_title'](enc(raw))) == raw
    check_event_menu(lua, tr, cases, selected=14107)
    for action, raw, _, _ in cases:
        brief = dec(tr[b'event_short'](enc(raw), 62))
        required = ('77 г.', 'Печатекрывов', '«Священная пещера»') if action == 18839 else (
            '66 г.', 'Морул Гробоуравновешеннова учит Утрос Волночерепицеву')
        assert len(brief) <= 62 and all(token in brief for token in required), brief
    check_lines(tr[b'announcement'], [
        ('The holy cave says: Hello. Who are you?', 'Носитель титула «Священная пещера»: Здравствуйте. Кто вы?'),
        ('The holy cave Илрал Печатекрывов says: Hello.', 'Носитель титула «Священная пещера» (Илрал Печатекрывов): Здравствуйте.'),
        ('I would be honored to serve as a holy cave.', 'Для меня честь носить титул «Священная пещера».'),
        ('I ask that Урист be made a holy cave.', 'Прошу, пусть Урист получит титул «Священная пещера».'),
    ])
    topic = grammar[b'route_topic'](enc('Ask about the holy cave'))
    assert dec(topic) == 'Спросить о носителе титула «Священная пещера»'
    assert grammar[b'route_topic'](topic) is None
    print('Recorded stories 18839 and 14107: ceremonial office and apprenticeship without a named site')


def short_journeys(lua, tr):
    cases = [
        (12201, 'The visit of the эльф Викира Карминнохлестова to Направленный Лес '
                'to gather information in the midspring of 61',
         'Середина весны 61 года. Эльф Викира Карминнохлестова посещает «Направленный Лес», чтобы собрать сведения',
         '61 г. В. Карминнохлестова посещает «Направленный Лес», чтобы собрать сведения',
         '61 г. В. Карминнохлестова ищет сведения в «Направленный Лес»'),
        (7593, 'The scouting of the дварф Адил Румянокопов around Выделанная Лесная Долинка in 45',
         '45 г. Дварф Адил Румянокопов ведёт разведку в окрестностях Выделанной Лесной Долинки',
         '45 г. Адил Румянокопов ведёт разведку в окрестностях Выделанной Лесной Долинки',
         '45 г. Разведка у Выделанной Лесной Долинки. Адил Румянокопов'),
    ]
    menu = check_event_menu(lua, tr, [case[:4] for case in cases])
    menu[b'para_tex_width'] = 62
    tr[b'perform'](menu)
    for field, order in [(b'choice', cases[::-1]), (b'base_choice', cases)]:
        for i, (action, raw, full, _, compact) in enumerate(order):
            row = menu[field][i]
            assert dec(row[b'print_name']) == compact, (action, dec(row[b'print_name']))
            assert row[b'id'] == action and row[b'list_name'] == enc(full)
            assert row[b'simple_filter_name'] == enc(full.lower().replace('ё', 'е'))
    for aim, word in [('seek work', 'найти работу'), ('spy', 'пошпионить'), ('recruit agents', 'завербовать агентов')]:
        raw = cases[0][1].replace('gather information', aim)
        assert word in dec(tr[b'event_title'](enc(raw)))
        assert 'сведения' not in dec(tr[b'event_short'](enc(raw), 62))
    print('Purposes and places at 62 columns, with the original 78-column choices and search keys')


def same_year(lua, tr):
    # Repeated attacks, ceremonies and attempts can differ solely by a
    # participant or by the time of year. The full searchable text is stable.
    pairs = [
        ('A ceremony held by Редкие Империи in Лопаторавный as part of Неистовое Празднество in the {} of 54',
         (11763, 'late spring', 'Весна'), (11804, 'early summer', 'Лето')),
        ('Неудачная попытка со стороны the дварф некромант Зон Оборонодоспехова коррумпировать the дварф '
         'Ровод Архипиков in Огороженные Подати in the {} of 32',
         (4946, 'early spring', 'Начало весны'), (4957, 'late spring', 'Конец весны')),
        ('The attack by Алхимические Побережья on Редкие Империи in Джунгли Бирюзы in the {} of 57',
         (13168, 'late autumn', 'Осень'), (13213, 'midwinter', 'Зима')),
        ('The defeat of Ненависть Надежды and pillaging of Блестящая Ограда by {} in the midautumn of 67',
         (14593, 'Великая Застёжка', '«Великая Застёжка» грабит «Блестящая Ограда»'),
         (14579, 'Кактусы Распри', '«Кактусы Распри» грабят «Блестящая Ограда»')),
    ]
    cases = []
    for template, left, right in pairs:
        for index, value, required in (left, right):
            raw = template.format(value)
            full = dec(tr[b'event_title'](enc(raw)))
            original = dec(tr[b'event_short'](enc(raw), 78))
            cases.append((index, raw, full, original, required))
    menu = check_event_menu(lua, tr, [case[:4] for case in cases], selected=14579)
    for width in (62, 54, 78):
        menu[b'para_tex_width'] = width
        tr[b'perform'](menu)
        assert menu[b'relevant_id'] == 14579
        for field, order in [(b'choice', cases[::-1]), (b'base_choice', cases)]:
            labels = set()
            for i, (action, raw, full, original, required) in enumerate(order):
                row = menu[field][i]
                label = dec(row[b'print_name'])
                assert row[b'id'] == action and row[b'list_name'] == enc(full)
                assert row[b'simple_filter_name'] == enc(full.lower().replace('ё', 'е'))
                assert len(label) <= width and '...' not in label and label not in labels, (action, label)
                if width == 78:
                    assert label == original
                elif width == 54 and action in (11763, 11804, 13168, 13213):
                    expected = {11763: 'Конец весны', 11804: 'Начало лета', 13168: 'Конец осени', 13213: 'Середина зимы'}
                    assert label.startswith(expected[action]), (action, width, label)
                else:
                    assert required in label, (action, width, label)
                labels.add(label)
    print('Same year, different attacks, ceremonies, bribes and raids: 8 selectable stories at three widths')


def different_outcomes(lua, tr):
    attacks = [
        ('The attack on Шоколадные Советы of Редкие Империи at Творцецерковь by Алхимические Побережья in the late spring of 57',
         'Конец весны 57 года. Алхимические Побережья атакуют «Шоколадные Советы» (Редкие Империи) в краю «Творцецерковь»'),
        ('The attack on Кузнец Молв of Распростёртый Болт at Вскрытые Путы by Порок Библиотек in the early summer of 43',
         'Начало лета 43 года. Порок Библиотек атакует «Кузнец Молв» (Распростёртый Болт) в краю «Вскрытые Путы»'),
    ]
    check_lines(tr[b'event_title'], attacks)
    for (raw, _), verb in zip(attacks, ('атакуют', 'атакует')):
        assert verb in dec(tr[b'event_short'](enc(raw), 62))
    cases = []
    for action, last in [(1804, 'Бродогрозов'), (1806, 'Грехооберегов')]:
        raw = (f'A scuffle between the теневая огрица Ракуст Судьбопризракова and the гоблин Нгуслу {last} '
               'in the midwinter of 25 in which the former emerged victorious')
        cases.append((action, raw, '25 г.', last))
    for action, sex in [(7882, 'самк'), (7887, 'самц')]:
        raw = ('The devouring of a морская свинка-' + ('самка' if sex == 'самк' else 'самец') +
               ' of Бирюза Мороза by the динго Нгусмста Туннелетревожева in Ударозалы in the late summer of 43')
        cases.append((action, raw, '43 г.', 'морскую свинку-' + sex))
    for action, season, name in [(1363, 'midsummer', 'Лето'), (1396, 'midwinter', 'Зима')]:
        raw = f'The return of the дварф Дорен Шлемофлагов to Зияющее Копьё in the {season} of 9'
        cases.append((action, raw, '9 г.', name))
    entries = [(key, raw, dec(tr[b'event_title'](enc(raw))), dec(tr[b'event_short'](enc(raw), 78)))
               for key, raw, _, _ in cases]
    menu = check_event_menu(lua, tr, entries, selected=1806)
    for width in (54, 62):
        menu[b'para_tex_width'] = width
        tr[b'perform'](menu)
        for field, order in [(b'choice', cases[::-1]), (b'base_choice', cases)]:
            labels = set()
            for i, (action, raw, year, clue) in enumerate(order):
                row = menu[field][i]
                label = dec(row[b'print_name'])
                assert row[b'id'] == action and menu[b'relevant_id'] == 1806
                assert year in label and clue in label and label not in labels and '..' not in label, (action, width, label)
                assert len(label) <= width
                if action in (1804, 1806):
                    assert 'побеждает' in label and 'Ракуст' in label.split(' побеждает ')[0], label
                    reverse = dec(tr[b'event_short'](enc(raw.replace('former', 'latter')), width))
                    assert 'побеждает' in reverse and clue in reverse.split(' побеждает ')[0], reverse
                if action in (1363, 1396):
                    assert 'Зияющее Копьё' in label and 'возвращается' in label
                labels.add(label)
    print('Namesakes, species qualifiers and two returns in one year stay distinct at 54 and 62 columns')


def short_injuries(lua, tr):
    # The old raid recordings end at the word "Жертва". Test the
    # actual rendered fields and filter separately from those recordings.
    injured = [
        (14577, "The smashing of the дварф Ател Рыцарекатов's второй палец ноги, левая ступня  "
                'by the дварф Вукар Шестернетиров in the midautumn of 67',
         '67 г. Вукар Шестернетиров разбивает второй палец левой ноги. Жертва — Ател'),
        (15334, "The ripping off of the гоблин Этур Красокатов's нижний передний зуб  "
                'by the человек некромант Дотан Скакунолодыжкова in the midautumn of 69',
         'Осень 69 г. Дотан Скакунолодыжкова отрывает нижний передний зуб. Жертва — Этур'),
    ]
    check_event_menu(lua, tr, [(i, s, dec(tr[b'event_title'](enc(s))), b) for i, s, b in injured], selected=15334)
    cases = []
    for action, target in [(7525, 'Локум Сладотрудов'), (7529, 'Тун Кнутоомарова')]:
        raw = (f"The smashing of the дварф {target}'s левая щека  by the титан тундры "
               'Наза Прериекопытов — Одичалый in the midsummer of 42')
        full = dec(tr[b'event_title'](enc(raw)))
        caption = dec(tr[b'event_short'](enc(raw), 78))
        assert target in full and target in caption
        cases.append((action, raw, full, caption))
    menu = check_event_menu(lua, tr, cases, selected=7529)
    for width in (62, 54, 78):
        menu[b'para_tex_width'] = width
        tr[b'perform'](menu)
        for field in (b'choice', b'base_choice'):
            for i in range(2):
                row = menu[field][i]
                target = {7525: 'Локум', 7529: 'Тун'}[row[b'id']]
                label = dec(row[b'print_name'])
                assert all(x in label for x in ('42 г.', 'Наза', 'разбивает левую щёку', target)), label
                assert len(label) <= width and not label.endswith('Жертва'), (width, label)
                assert target.lower() in dec(row[b'simple_filter_name'])
    print('Stories 7525 and 7529 retain both names after resizing')


def short_offices(tr):
    examples = [
        ('The start as a работник рыбной мастерской of the человек Инспуз Пустынеграбова in Изумрудосоюзник in 42',
         '42 г. Инспуз Пустынеграбова теперь работник рыбной мастерской'),
        ('The giving up on being a работник рыбной мастерской of the человек Инспуз Пустынеграбова in Изумрудосоюзник in 43',
         '43 г. И. Пустынеграбова больше не работник рыбной мастерской'),
        ('The career change from дрессировщик to работник рыбной мастерской of the человек Усбу Княжеужасов '
         'in Приветновор in 48', '48 г. Усбу Княжеужасов теперь работник рыбной мастерской'),
        ('The seat of power of the обезьяноподобный громила Канавоборов — Пепел Сумерек at Отвратительная Цитадель '
         'of Искусственный Бич in Чудовищная Машина in 1',
         '1 г. Резиденция. Канавоборов — «Отвратительная Цитадель»'),
    ]
    for raw, expected in examples:
        actual = dec(tr[b'event_short'](enc(raw), 62))
        assert actual == expected, (raw, actual)
    assert 'осваивает профессию' in dec(tr[b'event_title'](enc(examples[0][0])))
    assert 'оставляет профессию' in dec(tr[b'event_title'](enc(examples[1][0])))
    assert 'дрессировщик' in dec(tr[b'event_title'](enc(examples[2][0])))
    assert 'Пепел Сумерек' in dec(tr[b'event_title'](enc(examples[3][0])))


def paged_menu(lua, tr):
    # moreC3 contains repeated ceremonies with different event IDs.
    data = read(W / 'screens/theatre1/performList.txt').split('\n')
    base = [(int(r[3]), r[4]) for line in data if len(r := line.split('\t')) == 7 and r[0] == 'moreC3' and r[2] == '12']
    expected = {}
    for key, raw in base:
        full = tr[b'event_title'](enc(raw))
        expected[key] = (full, enc(dec(full).lower().replace('ё', 'е')))
    choices = [(key, raw) for key, raw in reversed(base) if enc('праздник') in expected[key][1]]
    assert len(base) == len(expected) == 148 and len(choices) == 86
    assert len({raw for _, raw in choices}) < len(choices)
    build = lua.eval(b"""function(entries)
        local v={}
        for i,pair in ipairs(entries) do
            v[i-1]={type=12,id=pair[1],list_name=pair[2],print_name=pair[2],simple_filter_name=pair[2]}
        end
        return setmetatable(v,{__len=function() return #entries end})
    end""")

    def vector(rows):
        return build(lua.table_from([[k, enc(raw)] for k, raw in rows], recursive=True))

    def verify(field, rows, width):
        for i, (key, raw) in enumerate(rows):
            row = menu[field][i]
            full, query = expected[key]
            assert row[b'id'] == key and row[b'type'] == 12
            assert row[b'list_name'] == full and row[b'simple_filter_name'] == query, (field, i, key)
            assert row[b'print_name'] == tr[b'event_short'](enc(raw), width, full), (field, i, key, width)
        assert menu[b'relevant_id'] == choices[61][0] and menu[b'relevant_choice'] == 8

    menu = lua.table_from({b'open': True, b'mode': 6, b'relevant_choice': 8, b'relevant_id': choices[61][0],
                           b'para_tex_width': 78, b'scroll_position_choice': 61,
                           b'choice': vector(choices), b'base_choice': vector(base)})
    tr[b'perform_clear']()
    tr[b'perform'](menu)
    assert menu[b'choice'][61][b'list_name'] == expected[choices[61][0]][0]
    assert menu[b'base_choice'][110][b'list_name'] == enc(base[110][1])
    for _ in range(2):
        tr[b'perform'](menu)
    verify(b'choice', choices, 78)
    verify(b'base_choice', base, 78)
    # Retyping a filter may replace the displayed vector only. Its size,
    # selection and first visible item need not change.
    menu[b'choice'] = vector(choices)
    for _ in range(3):
        tr[b'perform'](menu)
    verify(b'choice', choices, 78)
    first = menu[b'choice'][0]
    menu[b'scroll_position_choice'] = 0
    menu[b'choice'] = vector(choices)
    menu[b'choice'][0] = first
    for _ in range(3):
        tr[b'perform'](menu)
    verify(b'choice', choices, 78)
    menu[b'base_choice'] = vector(base)
    for _ in range(3):
        tr[b'perform'](menu)
    verify(b'base_choice', base, 78)
    menu[b'para_tex_width'] = 54
    for _ in range(3):
        tr[b'perform'](menu)
    verify(b'base_choice', base, 54)
    verify(b'choice', choices, 54)
    tr[b'perform_clear']()
    print('Paged story menu: 148 base entries and 86 filtered actions, including a regenerated list')


def wide_captions(lua, tr):
    # At 160x66 the renderer leaves 85 bytes after the hotkey. Rebuild
    # the source slots from the Russian title and caption in Big2F/sites0p0.
    thief = 'the эттин Атифи Храброслухова — Стихи Лицедейства'
    cases = [
        (2654, f'The theft of приготовленная почка капибары from Оклеветанный Ползун by {thief} '
               'during The Rampage in Оклеветанный Ползун in the early summer of 19',
         87, 'Начало лета 19 г. Атифи Храброслухова крадёт приготовленную почку капибары'),
        (4648, f"The эльф Йемени Омароклинов's confrontation of {thief}",
         87, 'Противостояние. Йемени Омароклинов и Атифи Храброслухова'),
        (6505, f'The theft of сырая прудовая черепаха, \x0b from Клеветотаран by {thief} '
               'during The Rampage in Клеветотаран in the early winter of 40',
         86, 'Зима 40 г. Атифи Храброслухова крадёт сырую прудовую черепаху, \x0b из Клеветотарана'),
    ]
    entries = []
    for action, raw, old_length, expected in cases:
        assert len(tr[b'event_short'](enc(raw), 87)) == old_length
        assert dec(tr[b'event_short'](enc(raw), 85)) == expected
        entries.append((action, raw, dec(tr[b'event_title'](enc(raw))), dec(tr[b'event_short'](enc(raw), 78))))
    menu = check_event_menu(lua, tr, entries)
    for width in (87, 86, 85, 78, 62, 86, 110, 0):
        menu[b'para_tex_width'] = width
        tr[b'perform'](menu)
        for field, order in [(b'choice', entries[::-1]), (b'base_choice', entries)]:
            for i, (action, raw, full, _) in enumerate(order):
                row = menu[field][i]
                cap = min(width or 78, 85)
                assert len(row[b'print_name']) <= cap, (action, width, dec(row[b'print_name']))
                assert row[b'print_name'] == tr[b'event_short'](enc(raw), cap)
                assert row[b'id'] == action and row[b'list_name'] == enc(full)
                assert row[b'simple_filter_name'] == enc(full.lower().replace('ё', 'е'))
        assert menu[b'relevant_id'] == 2654
    print('Wide menu, 86/87-byte captions: 3 events, 8 widths on both lists')


def resized_menu(lua, tr):
    # The window can change width while the same menu, including its
    # filtered copy, still contains the already translated list_name.
    raw = ('The clash between the человек Стозу Крадопохотливов and a single человек '
           'in Рококолесованный in the early spring of 65')
    full = tr[b'event_title'](enc(raw))
    label = tr[b'event_short'](enc(raw), 78)
    cases = [(16580, raw, dec(full), dec(label))]
    menu = check_event_menu(lua, tr, cases)
    first, second = menu[b'choice'][0], menu[b'base_choice'][0]
    for width in (62, 48, 62, 110, 78):
        menu[b'para_tex_width'] = width
        tr[b'perform'](menu)
        for row in (first, second):
            expected = tr[b'event_short'](enc(raw), min(width, 85))
            assert row[b'print_name'] == expected, (width, dec(row[b'print_name']), dec(expected))
            assert row[b'id'] == menu[b'relevant_id'] == 16580
            assert row[b'list_name'] == full and row[b'simple_filter_name'] == enc(dec(full).lower())
    first[b'print_name'] = enc('Собственная подпись')
    menu[b'para_tex_width'] = 62
    tr[b'perform'](menu)
    assert first[b'print_name'] == enc('Собственная подпись')
    assert second[b'print_name'] == tr[b'event_short'](enc(raw), 62)
    for row in (first, second):
        row[b'list_name'] = enc(raw)
        row[b'print_name'] = enc(raw)
        row[b'simple_filter_name'] = enc(raw.lower())
    tr[b'perform'](menu)
    assert first[b'list_name'] == second[b'list_name'] == full
    assert first[b'print_name'] == second[b'print_name'] == tr[b'event_short'](enc(raw), 62)
    tr[b'perform_clear']()
    menu[b'para_tex_width'] = 78
    tr[b'perform'](menu)
    assert first[b'print_name'] == second[b'print_name'] == tr[b'event_short'](enc(raw), 62)
    print('Resized and reopened event menus: 5 widths, custom caption and cleared cache')


def performance_search(lua, tr):
    prepare = lua.eval(b"""function(a,b)
        local function event(id,raw) return {type=12, id=id, list_name=raw} end
        local function vector(x,y) return setmetatable({[0]=x,y},{__len=function() return 2 end}) end
        return {open=true,mode=6,relevant_choice=8,relevant_id=119,para_tex_width=78,scroll_position_choice=0,
            choice=vector(event(16573,b),event(16572,a)),base_choice=vector(event(16572,a),event(16573,b))}
    end""")
    p = prepare(enc('The foundation of Приветномелькнувший by Игривый Совет of Отчётливые Народы in the early spring of 65'),
                enc('The settling of the человек Экша Оливкослитова in Приветномелькнувший in the early spring of 65'))
    for _ in range(2):
        tr[b'perform'](p)
        for field, ids in [(b'choice', [16573, 16572]), (b'base_choice', [16572, 16573])]:
            events = p[field]
            assert [events[i][b'id'] for i in range(2)] == ids
            for i, action in enumerate(ids):
                entry = events[i]
                full, brief, query = [dec(entry[key]) for key in (b'list_name', b'print_name', b'simple_filter_name')]
                assert query == full.lower().replace('ё', 'е')
                assert len(brief) <= 78 and 'Приветномелькнувший' in brief
                assert ('Основание' in brief and 'отчетливые народы' in query) if action == 16572 else (
                    'селится' in brief and 'экша оливкослитова' in query)
    assert p[b'relevant_choice'] == 8 and p[b'relevant_id'] == 119
    print('Performance search: original and filtered event IDs retained')


def archive_titles(lua, tr):
    # In DF's single-byte font 0x0c is a female marker, not a row delimiter.
    # Python's splitlines() would discard a whole event containing this glyph.
    events = set()
    for trial in ('theatre1', 'theatreBig1', 'theatreBig2'):
        for line in read(W / 'screens' / trial / 'performList.txt').split('\n'):
            r = line.split('\t')
            if len(r) == 7 and r[2] == '12':
                events.add(r[4])
    captions = {}
    injuries = []
    narrow = {54: set(), 62: set()}
    wide = set()
    groups = Counter()
    marked = dated = protected = 0
    for source in sorted(events):
        full = dec(tr[b'event_title'](enc(source)))
        label = dec(tr[b'event_short'](enc(source), 78))
        assert 0 < len(label) <= 78 and '...' not in label, (source, label)
        assert label not in captions, (source, label, captions.get(label))
        captions[label] = source
        assert not label.endswith('. Жертва'), (source, label)
        if "'s " in source:
            injury = dec(tr[b'event_title'](enc(source), True))
            if '. Жертва — ' in injury:
                victim = injury.rsplit('. Жертва — ', 1)[1]
                assert any(word in label for word in victim.split()), (source, victim, label)
                injuries.append((len(captions), source, full, label))
        assert not re.search('[a-zA-Z]', full + label), (source, full, label)
        above = dec(tr[b'event_short'](enc(source), 85, enc(full)))
        assert 0 < len(above) <= 85 and above not in wide and '..' not in above, (source, above)
        assert not re.search('[a-zA-Z]', above) and above.count('«') == above.count('»'), (source, above)
        assert not above.endswith(('Жертва', ' и', ' из', ' на', ' о', ' от', ' в', ' —', ',')), (source, above)
        wide.add(above)
        short = {}
        for width, seen in narrow.items():
            compact = dec(tr[b'event_short'](enc(source), width, enc(full)))
            short[width] = compact
            assert compact not in seen and 0 < len(compact) <= width, (width, source, compact)
            assert '..' not in compact and not re.search('[a-zA-Z]', compact), (width, source, compact)
            assert compact.count('«') == compact.count('»') and compact.count('(') == compact.count(')'), (source, compact)
            assert not compact.endswith(('Жертва', ' и', ' из', ' на', ' о', ' от', ' в', ' —', ',')), (source, compact)
            seen.add(compact)
        if source.startswith(('The settling of ', 'The foundation of ')):
            groups['villages'] += 1
            moving = source.startswith('The settling of ')
            place = source.split(' in ')[1] if moving else source[len('The foundation of '):].split(' by ')[0]
            year = source.rsplit(' ', 1)[1]
            for compact in short.values():
                assert place in compact and year + ' г.' in compact, (source, compact)
                assert ('селится' if moving else 'Основание') in compact, (source, compact)
        if source.startswith('The theft of ') or 'trading of ' in source:
            groups['goods'] += 1
            if source.startswith('The theft of '):
                for compact in short.values():
                    assert 'крадёт' in compact or 'Кража' in compact, (source, compact)
        if source.startswith(('The visit of ', 'The scouting of ')):
            groups['visits'] += 1
            if ' to gather information ' in source:
                for compact in short.values():
                    assert 'сведения' in compact and source.split(' to ')[1] in compact, (source, compact)
        if source.startswith(('The seat of power of ', 'The start as ', 'The giving up on being ', 'The career change ')):
            groups['careers'] += 1
            if source.startswith('The seat of power of '):
                required = source.split(' at ')[1].split(' of ')[0]
            else:
                required = re.findall('«([^«»]+)»', full.split(' в краю ')[0])[-1]
            for compact in short.values():
                assert required in compact, (source, compact)
        if (source.startswith(('A ceremony held ', 'Неудачная попытка со ', 'The attack by ', 'The defeat of ',
                               'The execution of ', 'The hanging from ', 'The escape of ', 'The offering of ',
                               'The dispute between ', 'The taming of ', 'The authoring of ', 'The creation of ',
                               'The denial of ', 'The impersonation of ', 'The alliance between '))
                or "'s " in source and '. Жертва — ' in full):
            groups['stories'] += 1
            for compact in short.values():
                if ' despite the latter' in source:
                    assert 'преследователь' in compact and 'раненый' in compact.lower(), (source, compact)
                if source.startswith('The denial of apprenticeship'):
                    assert 'не берёт в ученики' in compact, (source, compact)
        if source.startswith('The journey of ') and ' to ' in source:
            place = source.split(' to ')[1].split(' in ')[0]
            for compact in short.values():
                assert place in compact, (source, compact)
        if 'минотавр Тела Щетиносвятов' in source:
            assert 'минотавр тела ' not in label.lower() and 'Тела Щетиносвятов' in label, label
            if len(full) <= 78:
                assert 'Тела Щетиносвятов (минотавр)' in label, label
                protected += 1
        for sign in ('\x0b', '\x0c'):
            if sign in source:
                assert sign in full and sign in label and all(sign in b for b in short.values()), (source, full, label)
                marked += 1
        if m := re.search(r' in (?:the [a-z]+ ?[a-z]* of )?(\d+)$', source):
            assert all(m[1] + ' г' in text for text in (full, label, above)), (source, full, label, above)
            for compact in short.values():
                assert m[1] + ' г' in compact, (source, compact)
            dated += 1
        if re.search(r'человек (?:Луки|Мел) ', source):
            assert not re.search(r'Человек (?:Луки|Мел) ', label), label
            if '(человек)' in label:
                protected += 1
    assert len(wide) == len(captions) == 9835 and marked, (len(captions), len(wide), marked)
    assert len(injuries) == 144
    for start in range(0, len(injuries), 30):
        check_event_menu(lua, tr, injuries[start:start+30])
    print('Indexed 78-column labels:', len(captions), 'distinct, named victims in', len(injuries), 'injuries')
    print('Wide menu, 85 columns:', len(wide), 'distinct captions with years and balanced quotes')
    assert groups == dict(villages=1672, visits=212, careers=1240, stories=1014, goods=395), groups
    assert all(len(seen) == len(captions) for seen in narrow.values())
    print('54 and 62 columns:', len(captions), 'distinct captions each, additional checks:', dict(groups))
    assert protected == 14, protected
    print('Possible double translations avoided:', protected)
    print('Whole event rows:', len(captions), 'distinct,', dated, 'dated,', marked, 'with preserved marks')


def archive(tr):
    # Resolve each cropped screen caption by its row in the same menu.
    # Several distinct events can have an identical 78-character prefix.
    records, frames, counts = {}, {}, Counter()
    queue = (REP / 'plan114/02.tsv').read_text('utf8').splitlines()[1:]
    for row in queue:
        key, _, group, path, line, _, visible, _, _ = row.split('\t')
        if not key.startswith('F') or not group.startswith('Рассказ'):
            continue
        path = W.parent / Path(path)
        if path not in frames:
            frames[path] = read(path).split('\n')
        assert visible in frames[path][int(line) + 1], key
        folder = path.parent
        if folder not in records:
            log = folder / ('themeRows.txt' if folder.name.startswith('play') else 'performList.txt')
            rows = (s.split('\t') for s in read(log).split('\n'))
            records[folder] = {(r[0], int(r[1])): r for r in rows if len(r) == 7 and r[2] == '12'}
        offset, extra = divmod(int(line) - 19, 3)
        assert not extra, key
        _, _, _, action, source, _, _ = records[folder][path.stem, offset]
        assert action.isdigit(), (key, action)
        full = dec(tr[b'event_title'](enc(source)))
        short = dec(tr[b'event_short'](enc(source), 78))
        assert full and 0 < len(short) <= 78 and '...' not in short, (key, short)
        assert not re.search('[a-zA-Z]', full + short), (key, full, short)
        year = re.search(r' in (?:the [a-z]+ ?[a-z]* of )?(\d+)$', source)
        if year:
            assert year[1] + ' г' in full and year[1] + ' г' in short, (key, full, short)
        season = re.search(r'in the (?:начало|середина|конец) [а-яё]+', visible)
        if season:
            assert year, key
            mixed = source[:year.start()] + ' ' + season[0] + ' of ' + year[1]
            assert tr[b'event_title'](enc(mixed)) == enc(full), (key, mixed)
            assert tr[b'event_short'](enc(mixed), 78) == enc(short), (key, short)
            counts['mixed'] += 1
        if source.startswith('The settling of '):
            hero, site = re.match(r'The settling of the (.*?) in (.*?) in ', source).groups()
            assert hero.lower() in full.lower() and 'основание' not in full.lower(), (key, full)
            for label in (full, short):
                assert 'селится' in label and site in label, (key, label)
            counts['settling'] += 1
            counts['standard'] += group == 'Рассказ · The settling'
        if source.startswith('The foundation of '):
            site, founders, country = re.match(r'The foundation of (.+?) by (.+?) of (.+?) in ', source).groups()
            assert 'Основание поселения' in full and country in full, (key, full)
            for label in (full, short):
                assert 'Основание' in label and site in label and founders in label, (key, label)
            counts['foundation'] += 1
        counts['observations'] += 1
    assert counts == dict(observations=1878, standard=794, settling=800, foundation=137, mixed=40), counts
    print('Performance archive:', len(frames), 'frames,', dict(counts))


def book_titles(tr):
    """Run the same title translator on the individual words of library entries.

    These are text fixtures. Their links and the book viewer itself are
    checked separately by test_114_fortress.
    """
    counts = Counter()
    captions = {}
    folders = ['classicBooks1'] + [f'classicRef{i}' for i in range(2, 7)]
    for folder in folders:
        for path in glob_pages(W / 'screens' / folder, 'lex4p*.txt'):
            data = page_file(path).read_bytes()
            if b'\tsettling' not in data and b'\tfoundation' not in data:
                continue
            rows = [dec(row.rstrip(b'\r')).split('\t', 8) for row in data.split(b'\n')]
            for j in range(1, len(rows) - 6):
                kind = rows[j][-1]
                if len(rows[j]) != 9 or kind not in ('settling', 'foundation') or rows[j + 1][-1] != 'of':
                    continue
                first = j - 1 if rows[j - 1][-1] in ('the', 'The') else j
                words = []
                for row in rows[first:first + 44]:
                    if len(row) != 9:
                        break
                    words.append(row[-1])
                    if re.search(r'[.!?]$', row[-1]):
                        break
                raw = ' '.join(words).rstrip('.')
                year = re.search(r' in (?:the [a-z -]+ of )?(\d+)$', raw)
                if not year:
                    continue
                full = dec(tr[b'event_title'](enc(raw)))
                brief = dec(tr[b'event_short'](enc(raw), 78))
                key = (folder, path.name, j + 1)
                assert 0 < len(brief) <= 78 and '...' not in brief and not re.search('[a-zA-Z]', full + brief), (key, full, brief)
                if kind == 'settling':
                    actor, place = re.search(r'settling of the (.*?) in (.*?) in ', raw).groups()
                    assert actor.replace(' necromancer ', '-некромант ').lower() in full.lower(), (key, actor, full)
                    required = (place, 'селится')
                else:
                    site, founders, country = re.search(r'foundation of (.*?) by (.*?) of (.*?) in ', raw).groups()
                    required = (site, founders, country, 'Основание')
                for word in (*required, year[1] + ' г'):
                    assert word in full and word in brief, (key, word, full, brief)
                assert captions.setdefault(brief, raw) == raw, (key, brief)
                counts[kind] += 1
    assert counts == {'settling': 91, 'foundation': 9} and len(captions) == 97, (counts, len(captions))
    print('Library titles:', dict(counts), 'distinct captions:', len(captions))


def recordings(tr, trials):
    """Audit the original data, print_name and the actual screen separately.

    Recordings made before a fix stay unchanged. Display differences in
    those captures are reported by ID, never counted as a successful replay.
    """
    sources = {}
    seen = Counter()
    for trial in trials:
        folder = W / 'screens' / trial
        screens, pages, counts = {}, {}, Counter()
        differences = Counter()
        for log in ('performList.txt', 'eventPages.txt'):
            file = folder / log
            if not file.exists():
                continue
            for line in read(file).split('\n'):
                r = line.rstrip('\r').split('\t')
                if len(r) != 7 or r[2] != '12':
                    continue
                tag, pos, _, action, title, caption, _ = r
                counts['records'] += 1
                if re.search('[a-zA-Z]', title):
                    sources[action, title] = trial, tag
                if tag not in screens:
                    frame = folder / (tag + '.txt')
                    screens[tag] = read(frame).split('\n') if frame.exists() else None
                frame = screens[tag]
                if not frame:
                    continue
                w, _, h, focus = frame[0].strip().split()
                assert focus == 'dungeonmode/Perform'
                x, i = int(w) // 2 - 45, int(pos)
                if i < 0 or i >= (int(h) - 9 - 19) // 3:
                    continue
                y = 19 + i * 3
                row = frame[y + 1]
                assert row[x:x+1] == chr(97+i), (trial, tag, y, row)
                actual = row[x+1:].strip(' \r')
                counts['visible'] += 1
                pages.setdefault(tag, []).append((action, caption, actual))
        for tag, rows in pages.items():
            # Some captures recorded the next page's options while the
            # screen still showed every caption from the preceding page.
            page = re.fullmatch(r'(.+p)(\d+)', tag)
            if page and int(page[2]) > 0 and len(rows) > 1:
                previous = pages.get(page[1] + str(int(page[2]) - 1), [])
                old = [label for _, label, _ in previous]
                current = [label for _, label, _ in rows]
                if current != old and [shown for _, _, shown in rows] == old:
                    differences['previous page', tag] += len(rows)
                    continue
            for action, caption, actual in rows:
                plain = caption.replace('\x0b', ' ').replace('\x0c', ' ')
                if re.search('[a-zA-Z]', actual):
                    differences['English', action] += 1
                elif actual == caption.strip(' \r'):
                    counts['match'] += 1
                elif len(caption) > 85 and actual.lower() == plain[:85].strip(' \r').lower():
                    # In F this can also coincide with a blank sex marker
                    # or changed case. Count each recorded line only once.
                    differences['cut at 85', len(caption)] += 1
                elif actual == plain.strip(' \r'):
                    differences['blank glyph', action] += 1
                elif actual.lower() == caption.lower():
                    differences['case', action] += 1
                else:
                    differences['changed', action] += 1
        assert counts['visible'] > 0, (trial, counts)
        assert counts['visible'] == counts['match'] + sum(differences.values())
        print(trial, dict(counts), 'recorded differences:', dict(differences))
        seen.update(counts)
    for (action, raw), sample in sources.items():
        full = dec(tr[b'event_title'](enc(raw)))
        for width in (78, 85):
            short = dec(tr[b'event_short'](enc(raw), width, enc(full)))
            assert full and short and len(short) <= width and '...' not in short, (sample, action, width, short)
            assert not short.endswith('. Жертва'), (sample, action, width, short)
            assert not re.search('[a-zA-Z]', full + short), (sample, action, raw, full, short)
            assert short.count('«') == short.count('»'), (sample, action, width, short)
    print('Replayed event templates:', len(sources), 'recorded screen rows:', seen['visible'],
          'exact Russian matches:', seen['match'])


def main():
    lua, _, grammar, tr = lua_init()
    check_lines(tr[b'announcement'], PROBES)
    print('Dialogue probes:', len(PROBES))
    routes(tr)
    topics(grammar, tr)
    rumor_choices(tr)
    greetings(grammar, tr)
    jokes(tr)
    addressed(tr)
    family(tr)
    rumors(tr)
    holdings(grammar, tr)
    losses(grammar, tr)
    errands(tr)
    exchanges_of_goods(grammar, tr)
    treasures(grammar, tr)
    wilderness(grammar, tr)
    beasts(grammar, tr)
    expulsion(grammar, tr)
    hunt(tr)
    journeys(tr)
    visitors(grammar, tr)
    lodging(grammar, tr)
    venues(grammar, tr)
    buildings(grammar, tr)
    markets(grammar, tr)
    debate(grammar, tr)
    local_advice(grammar, tr)
    company_jobs(grammar, tr)
    office_topics(grammar, tr)
    succession(grammar, tr)
    appointments(grammar, tr)
    membership(grammar, tr)
    invitations(tr)
    offices(tr)
    described_people(tr)
    professions(grammar, tr)
    patrols(grammar, tr)
    shrines(grammar, tr)
    directions_from_people(grammar, tr)
    residents(grammar, tr)
    shops(grammar, tr)
    destinations(tr)
    uprising(tr)
    rally(grammar, tr)
    message_chain(grammar, tr)
    hired_tasks(grammar, tr)
    wound_reports(tr)
    animosity(grammar, tr)
    companions(grammar, tr)
    last_sighting(grammar, tr)
    family_lament(grammar, tr)
    missing_people(grammar, tr)
    uncertain_kin(grammar, tr)
    commissions(grammar, tr)
    quest_answers(grammar, tr)
    devotion(grammar, tr)
    grievances(grammar, tr)
    interference(grammar, tr)
    orders(grammar, tr)
    leaders(grammar, tr)
    field_orders(grammar, tr)
    political_topics(grammar, tr)
    treaties(grammar, tr)
    negotiations(grammar, tr)
    reactions(grammar, tr)
    asides(grammar, tr)
    lineage(grammar, tr)
    captives(grammar, tr)
    gangs(grammar, tr)
    armies(grammar, tr)
    withdrawal(grammar, tr)
    refugees(grammar, tr)
    proclamations(grammar, tr)
    rulers(grammar, tr)
    relations(grammar, tr)
    local_news(grammar, tr)
    trouble(tr)
    substitutions(tr)
    exchanges(tr)
    performances(tr)
    shared_messages(tr)
    previews(lua, tr)
    replaced_previews(lua, tr)
    compact(lua, tr)
    selection(lua, tr)
    clashes(tr)
    stories(tr)
    thefts(tr)
    diplomacy(tr)
    seasons(tr)
    festival(tr)
    protected_actor(lua, tr)
    stolen_gems(lua, tr)
    single_foe(lua, tr)
    shell_thefts(lua, tr)
    necromancers(lua, tr)
    justice(lua, tr)
    filtered_names(lua, tr)
    dingo(lua, tr)
    reunion(lua, tr)
    tactics(lua, tr)
    wide_stories(lua, grammar, tr)
    mentor_and_title(lua, grammar, tr)
    short_journeys(lua, tr)
    same_year(lua, tr)
    different_outcomes(lua, tr)
    short_injuries(lua, tr)
    short_offices(tr)
    paged_menu(lua, tr)
    wide_captions(lua, tr)
    resized_menu(lua, tr)
    performance_search(lua, tr)
    if '--archive' in sys.argv:
        archive(tr)
        archive_titles(lua, tr)
    if '--books' in sys.argv:
        book_titles(tr)
    if '--recordings' in sys.argv:
        recordings(tr, sys.argv[sys.argv.index('--recordings') + 1:])


if __name__ == '__main__':
    main()

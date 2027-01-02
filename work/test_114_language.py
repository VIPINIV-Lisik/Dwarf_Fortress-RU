"""Russian agreement in Adventure reports, item descriptions and character sheets."""
import re
import sys

from common import W, dec, enc, read
from test_adventure_text import initial


def events(f, examples):
    for source, expected in examples.items():
        for key in ('inventory_report', 'announcement', 'translate_report'):
            actual = f(key, source, False)
            assert actual == expected, (key, source, expected, actual)
            # A second pass may leave the line alone or render it again.
            # It must never parse a new actor as one more inventory item.
            again = f(key, actual, False)
            assert again in (None, actual), (key, source, actual, again)
    print(len(examples), 'actions in inventory, announcements and reports')


def cards(f, examples):
    for source, expected in examples.items():
        actual = f('item_desc', source)
        assert actual == expected, (source, expected, actual)
    print(len(examples), 'item descriptions')


def shared_creature_forms(g):
    # Called after all modules have loaded. Character traits, combat,
    # Adventure and Legends share this two-argument grammar function.
    cases = (
        ('гоблины', 4, 'гоблинов'), ('волк', 4, 'волка'),
        ('прудовая черепаха', 4, 'прудовую черепаху'),
        ('прудовая черепаха', 5, 'прудовой черепахой'),
        ('огромное чудище', 2, 'огромного чудища'),
    )
    for label, case, expected in cases:
        for fn in (g[b'creature_form'], g[b'encounters'][b'species_form']):
            actual = fn(enc(label), case)
            assert actual == enc(expected), ('creature_form', label, case, expected, actual)
    print('Shared creature forms after module loading OK')


def controls(f):
    events(f, {
        'You put your copper axe and your iron pick into your leather backpack.':
            'Вы кладёте свой медный топор и свою железную кирку в кожаный рюкзак.',
        'She picks up a snowball and throws it at you.':
            'Она подбирает снежок и бросает его в вас.',
        'You take the iron flask and put it into your backpack.':
            'Вы берёте железную флягу и кладёте её в рюкзак.',
        'You talk to her and him.': 'Вы говорите с ней и с ним.',
        'You pick up a pair of sheep wool socks.': 'Вы подбираете пару носков из шерсти овцы.',
    })
    cards(f, {
        'This is a masterful iron dagger created by Urist and Domas.':
            'Это железный кинжал мастерской работы. Создатель — Urist and Domas.',
        'Это необыкновенный камень.': 'Это необыкновенный камень.',
        'Это пачка 22 прудовая черепаха, \x0b.': 'Прудовая черепаха (самец). Здесь 22 порции.',
        'Это пачка 11 прудовая черепаха, \x0c.': 'Прудовая черепаха (самка). Здесь 11 порций.',
    })


def actors(f):
    events(f, {
        'You take the iron flask and she gives it to him.':
            'Вы берёте железную флягу, и она отдаёт её ему.',
        'You take the iron flask and give it to him.':
            'Вы берёте железную флягу и отдаёте ему.',
        'He takes your iron spear, but she hands it to you.':
            'Он берёт ваше железное копьё, но она передаёт его вам.',
        'She takes her copper axe and he shows it to me.':
            'Она берёт свой медный топор, и он показывает его мне.',
        'They take their iron arrows [3] and she gives them to him.':
            'Они берут свои железные стрелы [3], и она отдаёт их ему.',
        'You take the iron flask and she drops it.':
            'Вы берёте железную флягу, и она бросает её на землю.',
        'You take your iron pick and she puts it into your backpack.':
            'Вы берёте свою железную кирку, и она кладёт её в ваш рюкзак.',
    })


def stable_reports(f):
    # N06-195. A Russian second clause may follow a partially translated
    # first clause. The second subject keeps the nominative.
    cases = {
        'Вы берёте железную флягу, и она отдаёт её ему.':
            'Вы берёте железную флягу, и она отдаёт её ему.',
        'Вы берёте железо кирка, и она кладёт её в рюкзак.':
            'Вы берёте железную кирку, и она кладёт её в рюкзак.',
        'You take the iron flask, и она отдаёт её ему.':
            'Вы берёте железную флягу, и она отдаёт её ему.',
        'Вы подбираете железную флягу, и фермер отдаёт её ему.':
            'Вы подбираете железную флягу, и фермер отдаёт её ему.',
        'Вы берёте железную флягу, и женщина отдаёт её ему.':
            'Вы берёте железную флягу, и женщина отдаёт её ему.',
        'Вы открываете железный сундук, кладёте в него свою железную кирку, и он закрывает его.':
            'Вы открываете железный сундук, кладёте в него свою железную кирку, и он закрывает его.',
        'Вы берёте 2 пялящихся глаза.': 'Вы берёте 2 пялящихся глаза.',
        'Вы берёте 22 кошачьих глаза.': 'Вы берёте 22 кошачьих глаза.',
        'Вы берёте 5 тигровых глаз.': 'Вы берёте 5 тигровых глаз.',
        'Вы берёте 11 кошачьих глаз.': 'Вы берёте 11 кошачьих глаз.',
        'Вы берёте железную флягу и свою кирку.': 'Вы берёте железную флягу и свою кирку.',
    }
    for raw, expected in cases.items():
        for key in ('inventory_report', 'announcement'):
            actual = f(key, raw, False)
            assert actual == expected, (key, raw, actual, expected)
    print(len(cases), 'repeated reports and native second clauses')


def paired_links(f):
    events(f, {
        'You pick up both a leather glove and a steel axe.':
            'Вы подбираете и кожаную перчатку, и стальной топор.',
        'You see either a snowball or a stone.': 'Вы видите либо снежок, либо камень.',
        'You take neither the iron pick nor the copper axe.':
            'Вы не берёте ни железную кирку, ни медный топор.',
        'She takes neither her iron flask nor your steel pick.':
            'Она не берёт ни свою железную флягу, ни вашу стальную кирку.',
        'You see neither a snowball nor a stone.': 'Вы не видите ни снежка, ни камня.',
        'You talk to neither him nor her.': 'Вы не говорите ни с ним, ни с ней.',
        'You speak to neither him nor her.': 'Вы не обращаетесь ни к нему, ни к ней.',
        'You speak to both him and her.': 'Вы обращаетесь и к нему, и к ней.',
        'You show neither him nor her the iron flask.':
            'Вы не показываете ни ему, ни ей железную флягу.',
        'You show your iron pick to neither him nor her.':
            'Вы не показываете ни ему, ни ей свою железную кирку.',
        'You give both a dagger and a leather boot to her.':
            'Вы отдаёте ей и кинжал, и кожаный сапог.',
        'You put a dagger in either your backpack or her bag.':
            'Вы кладёте кинжал либо в рюкзак, либо в её мешок.',
        'You take a dagger from either your backpack or her bag.':
            'Вы берёте кинжал либо из рюкзака, либо из её мешка.',
        'You look at both the iron pick and the copper axe.':
            'Вы смотрите и на железную кирку, и на медный топор.',
        'You look at neither a snowball nor a stone.': 'Вы не смотрите ни на снежок, ни на камень.',
        'You take a bag containing either a copper axe or an iron pick.':
            'Вы берёте мешок либо с медным топором, либо с железной киркой.',
        'You take a bag containing both a pair of silk gloves and 2 steel daggers.':
            'Вы берёте мешок с парой шёлковых перчаток и 2 стальными кинжалами.',
        'You take a bag containing neither a copper axe nor an iron pick.':
            'Вы берёте мешок без медного топора и железной кирки.',
        'You take the flask with water and the iron pick.':
            'Вы берёте флягу с водой и железную кирку.',
        'You take a bag with a copper axe.': 'Вы берёте мешок с медным топором.',
        'You take a bag with a pair of leather boots and two copper arrows.':
            'Вы берёте мешок с парой кожаных сапог и 2 медными стрелами.',
        'You take a dagger with your left hand.': 'Вы берёте левой рукой кинжал.',
        'You take a book named "A with B and C" and your iron pick.':
            'Вы берёте книгу "A with B and C" и свою железную кирку.',
    })
    cards(f, {
        'This is a backpack containing both a copper axe and an iron pick.':
            'Это рюкзак с медным топором и железной киркой.',
        'This is a backpack with a copper axe and an iron pick.':
            'Это рюкзак с медным топором и железной киркой.',
        'This is a bag containing neither a copper axe nor an iron pick.':
            'Это мешок без медного топора и железной кирки.',
        'This is a bag with a scroll entitled "Gold and Silver".':
            'Это мешок со свитком "Gold and Silver".',
    })


def tools_and_contents(f):
    events(f, {
        'You unlock the chest with your iron key.': 'Вы отпираете сундук железным ключом.',
        'She locks her wooden chest with your silver key.':
            'Она запирает свой деревянный сундук вашим серебряным ключом.',
        'You take the iron key and unlock the chest with it.':
            'Вы берёте железный ключ и отпираете им сундук.',
        'You take a bronze key and lock the door with it.':
            'Вы берёте бронзовый ключ и запираете им дверь.',
        'You open the door with your key.': 'Вы открываете дверь ключом.',
        'You open your wooden chest with her iron key.':
            'Вы открываете свой деревянный сундук её железным ключом.',
        'You unlock a chest with a +steel key+.':
            'Вы отпираете сундук +стальным ключом+.',
        'You put the iron flask in your pack and lock it with a steel key.':
            'Вы кладёте железную флягу в рюкзак и запираете его стальным ключом.',
        'You take a bag with an iron key and a steel ring.':
            'Вы берёте мешок с железным ключом и стальным кольцом.',
        'You close the door with your left hand.': 'Вы закрываете левой рукой дверь.',
        'You drink from either the iron flask or the leather flask.':
            'Вы пьёте либо из железной фляги, либо из кожаной фляги.',
        'She drinks from neither your iron flask nor his leather flask.':
            'Она не пьёт ни из вашей железной фляги, ни из его кожаной фляги.',
        'You drink from both the iron flask and the leather flask.':
            'Вы пьёте и из железной фляги, и из кожаной фляги.',
        'You take a flask and drink from it.': 'Вы берёте флягу и пьёте из неё.',
        'You put a dagger in neither your backpack nor her bag.':
            'Вы не кладёте кинжал ни в рюкзак, ни в её мешок.',
        'You take your dagger from neither him nor her.':
            'Вы не берёте свой кинжал ни у него, ни у неё.',
        'You give neither the torch nor the dagger to her.':
            'Вы не отдаёте ей ни факел, ни кинжал.',
        'You lock their chest with his copper key.': 'Вы запираете их сундук его медным ключом.',
        'You lock his door with your iron key.': 'Вы запираете его дверь железным ключом.',
    })


def recipients(f):
    events(f, {
        'You speak to me and everyone.': 'Вы обращаетесь ко мне и ко всем.',
        'She joins everyone.': 'Она присоединяется ко всем.',
        'You approach him and her.': 'Вы подходите к нему и к ней.',
        'You talk to her, him and me.': 'Вы говорите с ней, с ним и со мной.',
        'They trade with everyone.': 'Они торгуют со всеми.',
        'He follows her and them.': 'Он следует за ней и за ними.',
        'You help her and me.': 'Вы помогаете ей и мне.',
        'She takes my iron pick from my leather backpack.':
            'Она берёт мою железную кирку из моего кожаного рюкзака.',
    })


def references(f):
    events(f, {
        'You take the iron flask and look at it.':
            'Вы берёте железную флягу и смотрите на неё.',
        'She takes her iron pick and he looks at it.':
            'Она берёт свою железную кирку, и он смотрит на неё.',
        'You see your iron flask and take it.':
            'Вы видите свою железную флягу и берёте её.',
        'You catch the copper axe and throw it at her.':
            'Вы ловите медный топор и бросаете его в неё.',
        'He sees her iron spear and she takes it.':
            'Он видит её железное копьё, и она берёт его.',
        'You take a stack of 5 iron arrows and look at it.':
            'Вы берёте железные стрелы [5] и смотрите на них.',
        'You take the iron flask and hold it with your left hand.':
            'Вы берёте железную флягу и держите её левой рукой.',
        'You look at him.': 'Вы смотрите на него.',
        'You see her and him.': 'Вы видите её и его.',
    })


def sequences(f):
    events(f, {
        'You take the iron flask, fill it with water and put it into your backpack.':
            'Вы берёте железную флягу, наполняете её водой и кладёте её в рюкзак.',
        'You take the iron flask and she takes the copper axe and gives it to him.':
            'Вы берёте железную флягу, и она берёт медный топор и отдаёт ему.',
        'You take the iron flask and he gives it to you and you put it in your backpack.':
            'Вы берёте железную флягу, и он отдаёт её вам, и вы кладёте её в рюкзак.',
        'She takes the iron pick, then he picks up a snowball and throws it at you!':
            'Она берёт железную кирку, затем он подбирает снежок и бросает его в вас!',
        'You pick up the iron flask and the farmer gives it to him.':
            'Вы подбираете железную флягу, и фермер отдаёт её ему.',
        'You take a snowball, throw it at him and dodge.':
            'Вы берёте снежок, бросаете в него и уклоняетесь.',
        'You take the iron flask, talk to her and put it into your backpack.':
            'Вы берёте железную флягу, говорите с ней и кладёте её в рюкзак.',
        'You pick up an iron pick and dodge and drop it.':
            'Вы подбираете железную кирку, уклоняетесь и бросаете её на землю.',
        'You take her iron pick and put it into her backpack.':
            'Вы берёте её железную кирку и кладёте в её рюкзак.',
        'She takes his copper axe and puts it into his backpack.':
            'Она берёт его медный топор и кладёт в его рюкзак.',
        'You take the iron pick and the copper axe, put them in her backpack and run north.':
            'Вы берёте железную кирку и медный топор, кладёте их в её рюкзак и бежите на север.',
        'You drop the iron helm, but she picks up the iron sword.':
            'Вы бросаете на землю железный шлем, но она подбирает железный меч.',
    })
    for raw in ('You take the iron flask, fill it with water and call UnknownMod.',
                'You take the iron pick and greet the Forgotten and the Lost.',
                'You pick up "Snow and Ice" and run away.'):
        assert not f('inventory_report', raw, False), raw


def appearance(f):
    examples = {
        'Her somewhat узкие кобальтовые глаза are bulging.':
            'Довольно узкие кобальтовые глаза навыкате.',
        'Her somewhat высокая голова is somewhat narrow.': 'Голова довольно высокая и узкая.',
        'His slightly округлые небесно-голубые глаза are protruding.':
            'Слегка округлые небесно-голубые глаза выпуклые.',
        'Her very короткие уши are extremely narrow.': 'Очень короткие уши чрезвычайно узкие.',
        'His somewhat узкий нос is short.': 'Довольно узкий нос короткий.',
        'Her somewhat высокие уши are somewhat broad.': 'Уши довольно высокие и широкие.',
        'Her глаза are somewhat узкие.': 'Глаза довольно узкие.',
        'His латунные глаза are slightly close-set.': 'Глаза цвета латуни посажены чуть ближе обычного.',
        'Her волосы is коричная.': 'Волосы цвета корицы.',
        'Глаза цвета латуни.': 'Глаза цвета латуни.',
    }
    for raw, expected in examples.items():
        actual = f('appearance_text', raw, int(raw.startswith('His ')))
        assert actual == expected, (raw, expected, actual)
    print(len(examples), 'mixed appearance descriptions')


def portrait_owners(f):
    examples = {
        'Волосы чрезвычайно густые. Очень длинная борода аккуратно причёсана. '
        'Волосы средней длины заплетены в косу.':
            'Волосы чрезвычайно густые. Очень длинная борода аккуратно причёсана. '
            'Волосы средней длины заплетены в косу.',
        'She has high cheekbones, and she has a very broad chin.':
            'У неё высокие скулы и очень широкий подбородок.',
        'She has high cheekbones, and he has a very broad chin.':
            'У неё высокие скулы, а у него очень широкий подбородок.',
        'He has a clear voice, and she has a low voice.':
            'У него чистый голос, а у неё — низкий.',
        'He has very high cheekbones, and she has low cheekbones.':
            'У него очень высокие скулы, а у неё — низкие.',
        'He has a clear voice, and Urist has a low voice.':
            'He has a clear voice, and Urist has a low voice.',
        'His волосы is very long. Her волосы is very short.':
            'Его волосы очень длинные. Её волосы очень короткие.',
        'His глаза are коричневый. Her уши are short.':
            'Его глаза карие. Её уши короткие.',
        'Her уши have nearly fused lobes. His волосы is very long.':
            'У неё уши с почти приросшими мочками. Его волосы очень длинные.',
        'His волосы is very long. Её волосы рыжие.':
            'Его волосы очень длинные. Её волосы рыжие.',
        'Его глаза карие. Her глаза are латунный.':
            'Его глаза карие. Её глаза цвета латуни.',
        'Его волосы чёрные. Её волосы рыжие.':
            'Его волосы чёрные. Её волосы рыжие.',
        'His глаза are коричневый. His уши are short.':
            'Глаза карие, уши короткие.',
    }
    for raw, expected in examples.items():
        for sex in (-1, 0, 1):
            actual = f('appearance_text', raw, sex)
            assert actual == expected, (raw, expected, actual)
            assert f('appearance_text', actual, sex) == actual, actual
    print(len(examples), 'portraits with separate owners, repeated for all three default genders')


def portrait_palette(g, f):
    examples = {
        'His глаза are brown.': 'Глаза карие.',
        'His eyes are коричневый.': 'Глаза карие.',
        'Her brown eyes are round.': 'Карие глаза круглые.',
        'His hair is brown.': 'Волосы каштановые.',
        'Her narrow light blue eyes are wide-set.': 'Узкие голубые глаза широко посажены.',
        'Her cobalt глаза are round.': 'Кобальтовые глаза круглые.',
        'His волосы is black.': 'Волосы чёрные.',
        'Her hair is burnt umber.': 'Волосы цвета жжёной умбры.',
        'His skin is ivory.': 'Кожа цвета слоновой кости.',
        'Her eyes are brass.': 'Глаза цвета латуни.',
        'His ash gray beard is short.': 'Пепельно-серая борода короткая.',
        'His sideburns are long.': 'Бакенбарды длинные.',
        'His mustache is very long.': 'Усы очень длинные.',
        'His moustache is very long.': 'Усы очень длинные.',
        'Her eyebrows are slightly sparse.': 'Брови негустые.',
        'His eyelashes are long.': 'Ресницы длинные.',
        'Her somewhat splayed out short ears are extremely narrow.':
            'У неё короткие, чрезвычайно узкие и заметно оттопыренные уши.',
        'His teeth are widely-spaced.': 'Зубы редко посажены.',
        'Her lips are very thick.': 'Губы очень пухлые.',
        'Her nose is very narrow.': 'Нос очень узкий.',
        'Her head is round.': 'Голова круглая.',
        'Her fur is white.': 'Шерсть белая.',
        'His scales are red.': 'Чешуя красная.',
        'His left eye is blue.': 'Левый глаз синий.',
        'His right eye is green.': 'Правый глаз зелёный.',
        'Her tail is short.': 'Хвост короткий.',
        'Her nose bridge is convex.': 'Переносица выступает.',
        'Her face is round.': 'Лицо круглое.',
        'His cheekbones are very high.': 'Скулы очень высокие.',
        'Her chin is round.': 'Подбородок круглый.',
        'Her blue eyes are round. His hair is brown.':
            'Её синие глаза круглые. Его волосы каштановые.',
        'Her book is brown.': 'Her book is brown.',
        'Her Red River is blue.': 'Her Red River is blue.',
    }
    for raw, expected in examples.items():
        actual = f('appearance_text', raw, -1)
        assert actual == expected, (raw, expected, actual)
        assert f('appearance_text', actual, -1) == actual
    checks = 0
    for en, ru in g[b'd'][b'item_tint'].items():
        en, ru = dec(en), dec(ru)
        for style in ('Her {} are #.', 'Her narrow # {} are wide-set.',
                      'His {} is #.', 'His # {} is short.'):
            english, native = ('eyes', 'глаза') if style.startswith('Her') else (
                ('skin', 'кожа') if style.startswith('His {}') else ('beard', 'борода'))
            expected = f('appearance_text', style.format(native).replace('#', ru), -1)
            assert expected and not re.search('[a-zA-Z{}]', expected), (style, ru, expected)
            for body, colour in ((english, en), (native, en), (english, ru)):
                raw = style.format(body).replace('#', colour)
                actual = f('appearance_text', raw, -1)
                assert actual == expected, (raw, expected, actual)
                checks += 1
    assert checks == 1632
    print(len(examples), 'appearance cases and', checks, 'combinations of colours and features')


def degree_words(f):
    examples = {
        'Her close-set красный глаза are deeply запавший.':
            'Красные глаза посажены очень глубоко и близко.',
        'Her extraordinarily broad short уши are very раздутый.':
            'У неё короткие, необычайно широкие и сильно оттопыренные уши.',
        'Her extremely long нос is incredibly вздёрнутый.':
            'Чрезвычайно длинный нос невероятно вздёрнутый.',
        'Her free-lobed narrow уши are very приплюснутый.':
            'Узкие уши со свободными мочками плотно прижаты к голове.',
        'Her slightly protruding кобальтовый глаза have very тонкий irises.':
            'У неё слегка выпуклые кобальтовые глаза с очень узкой радужкой.',
        'Her quite sparse брови are slightly низкий.':
            'Весьма редкие брови расположены чуть ниже обычного.',
        'Her волосы is incredibly прямой.': 'Волосы совершенно прямые.',
        'Her quite sparse волосы is somewhat жирный.': 'Весьма редкие волосы довольно жирные.',
        'Her short нос is sharply крючковатый.': 'Короткий нос сильно загнут крючком.',
        'Her переносица is slightly выпуклый.': 'Переносица слегка выпуклая.',
        'His slightly крючковатый нос is narrow.': 'Слегка крючковатый нос узкий.',
        'Her extremely кудрявые волосы is very long.': 'Чрезвычайно кудрявые волосы очень длинные.',
        'Her волосы is extremely кудрявые.': 'Волосы чрезвычайно кудрявые.',
        'His глаза are slightly выпуклые.': 'Глаза слегка выпуклые.',
        'Her somewhat близко посаженные глаза are round.': 'Довольно близко посаженные глаза круглые.',
        'Her шерсть is somewhat спутанная.': 'Шерсть довольно спутанная.',
        'His волосы is very волнистые.': 'Волосы очень волнистые.',
        'Her ears are слегка splayed out.': 'Уши слегка оттопырены.',
        'His широко посаженные eyes are slightly sunken.':
            'Широко посаженные глаза слегка запавшие.',
        'Her eyes have очень thin irises.': 'У неё глаза с очень узкой радужкой.',
        'Her hair is весьма long.': 'Волосы весьма длинные.',
        'Her очень толстые lips are round.': 'Очень пухлые губы круглые.',
        'His nose is sharply hooked.': 'Нос сильно загнут крючком.',
        'Her eyebrows are slightly low.': 'Брови расположены чуть ниже обычного.',
    }
    for raw, expected in examples.items():
        actual = f('appearance_text', raw, -1)
        assert actual == expected, (raw, expected, actual)
    print(len(examples), 'modifiers for eyes, ears, hair and facial features')


def traits(f):
    examples = {
        'She is немного сварливый, and she is troubled by her nature since she values harmony.':
            'Она бывает сварлива, и эта черта её беспокоит, ведь она ценит согласие.',
        'He порой ворчит, and he is bothered by this since he values friendship.':
            'Он бывает сварлив, и его это беспокоит, ведь он ценит дружбу.',
        'She имеет чувство долга, though she is conflicted by this for more than one reason.':
            'Она обладает чувством долга, хотя по разным причинам это вызывает у неё противоречивые чувства.',
        'He часто действует с состраданием.': 'Он часто проявляет сострадание.',
        'She из тех, кому заметно не хватает упорства.': 'Она явно недостаточно упорна.',
        'It is немного сварливый.': 'Оно бывает сварливо.',
        'She не ищет острых ощущений.': 'Она не ищет острых ощущений.',
    }
    for raw, expected in examples.items():
        actual = f('personality_text', raw, -1)
        assert actual == expected, (raw, expected, actual)
    print(len(examples), 'mixed traits and conflicts')


def values(f):
    examples = {
        'Like others in her culture, she считает, что обычно война лучше мира, values семья and values knowledge.':
            'Как и большинство соотечественников, она обычно предпочитает войну миру. Ценит семью и знания.',
        'She personally считает тех, кто подавляет свои порывы, немного надменными and values family.':
            'Лично она находит тех, кто сдерживает свои порывы, суховатыми. Ценит семью.',
        'Like others in his culture, he уважает честные поступки и игру по правилам, '
        'values сотрудничество and values боевая доблесть.':
            'Как и большинство соотечественников, он ценит честную игру и порядочность в делах, '
            'совместный труд и воинскую доблесть.',
        'She personally values a harmonious существование and dislikes сотрудничество.':
            'Лично она ценит согласие и не любит работать сообща.',
        'She personally высоко ценит преданность and высоко ценит семью.':
            'Лично она очень дорожит верностью и семьёй.',
        'He personally values family and values knowledge.': 'Лично он ценит семью и знания.',
    }
    for raw, expected in examples.items():
        sex = int(raw.startswith(('He ', 'Like others in his ')))
        key = 'civ_values_text' if raw.startswith('Like ') else 'personal_values_text'
        actual = f(key, raw, sex)
        assert actual == expected, (raw, expected, actual)
    print(len(examples), 'mixed cultural and personal values')


def mixed_predicates(f):
    examples = {
        'Лично она values family and values knowledge.': 'Лично она ценит семью и знания.',
        'Лично он ценит семью and values knowledge.': 'Лично он ценит семью и знания.',
        'She personally ценит семью и values knowledge.': 'Лично она ценит семью и знания.',
        'He personally values family и ценит знания.': 'Лично он ценит семью и знания.',
        'Она personally values family and values martial prowess.':
            'Лично она ценит семью и воинскую доблесть.',
        'Лично он ценит семью, values cooperation, и ценит знания.':
            'Лично он ценит семью, совместный труд и знания.',
        'She personally values family, ценит знания и values martial prowess.':
            'Лично она ценит семью, знания и воинскую доблесть.',
        'Лично она ценит честную игру и порядочность в делах and values knowledge.':
            'Лично она ценит честную игру и порядочность в делах, а также знания.',
        'Как и большинство соотечественников, она values family and values knowledge.':
            'Как и большинство соотечественников, она ценит семью и знания.',
        'Как и большинство соотечественников, он ценит семью и values knowledge.':
            'Как и большинство соотечественников, он ценит семью и знания.',
        'Like others in her culture, она values cooperation and values martial prowess.':
            'Как и большинство соотечественников, она ценит совместный труд и воинскую доблесть.',
        'Like others in its culture, it ценит семью и values knowledge.':
            'Как и большинство соотечественников, оно ценит семью и знания.',
        'Она легко смущается, though she is bothered by this since she values friendship.':
            'Она легко смущается, хотя её это беспокоит, ведь она ценит дружбу.',
        'She is bashful, хотя её это беспокоит, ведь она ценит дружбу.':
            'Она легко смущается, хотя её это беспокоит, ведь она ценит дружбу.',
        'Он has a sense of duty, и его это беспокоит, ведь он ценит дружбу.':
            'Он обладает чувством долга, и его это беспокоит, ведь он ценит дружбу.',
        'She мечтает обзавестись семьёй и вырастить детей, and this dream was realized.':
            'Она мечтала обзавестись семьёй и вырастить детей, и её мечта сбылась.',
        'Он dreams of making a great discovery, and this dream was realized.':
            'Он мечтал совершить великое открытие, и его мечта сбылась.',
        'It dreams of ruling the world, и его мечта сбылась.':
            'Оно мечтало править миром, и его мечта сбылась.',
        'Она dreams of ruling the world. Он dreams of making a great discovery.':
            'Она мечтает править миром. Он мечтает совершить великое открытие.',
        'She personally values family and Queen Friendship.':
            'She personally values family and Queen Friendship.',
        'Лично он ценит семью и Queen Friendship.': 'Лично он ценит семью и Queen Friendship.',
        'Она легко смущается, though Queen Friendship reads a book.':
            'Она легко смущается, though Queen Friendship reads a book.',
        'Лично она ценит семью и знания.': 'Лично она ценит семью и знания.',
        'She personally values family and values knowledge.': 'Лично она ценит семью и знания.',
    }
    for raw, expected in examples.items():
        for sex in (-1, 0, 1):
            actual = f('personality_text', raw, sex)
            assert actual == expected, (raw, expected, actual)
            assert f('personality_text', actual, sex) == actual, actual
    print(len(examples), 'mixed statements, clauses, names and dreams')


def speakers(f):
    examples = {
        'Like others in her culture, she values family and values knowledge.':
            'Как и большинство соотечественников, она ценит семью и знания.',
        'Like others in his culture, he values family. She personally values knowledge.':
            'Как и большинство соотечественников, он ценит семью. Лично она ценит знания.',
        'She is bashful. He is somewhat quarrelsome. She is bashful.':
            'Она легко смущается. Он бывает сварлив. Она легко смущается.',
        'She personally values good craftsmanship.': 'Лично она ценит добротную работу.',
        'She personally values good ремеслодварфship.': 'Лично она ценит добротную работу.',
        'She personally values good ремесленникship.': 'Лично она ценит добротную работу.',
        'She personally respects Queen Friendship.': 'She personally respects Queen Friendship.',
        'He personally values good penmanship.': 'He personally values good penmanship.',
        'Urist is bashful.': 'Urist is bashful.',
    }
    for raw, expected in examples.items():
        actual = f('personality_text', raw, -1)
        assert actual == expected, (raw, expected, actual)
    print(len(examples), 'speakers and unknown names')


def other_modes(f):
    assert f('announcement', 'The farmer stabs you in the right hand with his iron dagger!', False) == (
        'Фермер колет вас железным кинжалом в правую кисть!')
    assert f('translate_report', 'The dwarf cancels Store squad equipment: Needs 1 pair of iron gauntlets.') == (
        'Дварф отменяет задание «Убрать снаряжение отряда». Нужна 1 пара железных латных рукавиц.')
    assert f('translate_report', 'The dwarves suspended the construction of iron door.') == (
        'Дварфы приостанавливают установку железной двери.')
    print('Combat, fortress jobs and construction OK')


def jewels(f):
    events(f, {
        'You take your rose cut ruby and put it into your backpack.':
            'Вы берёте свой рубин огранки «роза» и кладёте его в рюкзак.',
        'She takes her rose cut turquoise and puts it into your backpack.':
            'Она берёт свою бирюзу огранки «роза» и кладёт её в ваш рюкзак.',
        'They pick up your rose cut rubies [5].':
            'Они подбирают ваши рубины огранки «роза» [5].',
        'You take the large огранки «радиант» оникс.': 'Вы берёте крупный оникс огранки «радиант».',
        'You take your green glass кубок and her clear glass кольца.':
            'Вы берёте свой кубок из зелёного стекла и её кольца из прозрачного стекла.',
    })


def counted_components(f):
    cards(f, {
        'These are 2 iron бал strings.': 'Это 2 железные струны для «бал».',
        'These are iron бал bodies.': 'Это железные корпуса для «бал».',
        'These are 3 iron бал cases.': 'Это 3 железных кожуха для «бал».',
        'These are 5 iron бал keyboards.': 'Это 5 железных клавиатур для «бал».',
        'These are 22 copper бал wind chests.': 'Это 22 медные воздушные камеры для «бал».',
        'These are 11 iron бал bags.': 'Это 11 железных воздушных мешков для «бал».',
        'This is a stack of 5 iron бал strings.': 'Железные струны для «бал». В стопке 5 шт.',
        'This is a stack of 1 iron бал strings.': 'Железная струна для «бал». В стопке 1 шт.',
        'This is a stack of 2 +iron бал necks+.': '+Железные грифы для «бал»+. В стопке 2 шт.',
        'These are iron бал melody pipes.': 'Это железные мелодические трубки для «бал».',
        'These are 3 кожа вомбата бал heads.': 'Это 3 мембраны из кожи вомбата для «бал».',
    })
    events(f, {
        'You take 2 iron бал strings.': 'Вы берёте 2 железные струны для «бал».',
        'You take 5 кожа вомбата бал bellows.':
            'Вы берёте 5 комплектов мехов из кожи вомбата для «бал».',
        'You take your iron бал bodies.': 'Вы берёте свои железные корпуса для «бал».',
        'You take a bag containing iron бал plectrums.':
            'Вы берёте мешок с железными медиаторами для «бал».',
        'You take a bag containing iron бал wind chests.':
            'Вы берёте мешок с железными воздушными камерами для «бал».',
        'You take a bag containing 3 iron бал mallets and 5 iron бал necks.':
            'Вы берёте мешок с 3 железными колотушками для «бал» и 5 железными грифами для «бал».',
        'You take your кожа вомбата бал струны.': 'Вы берёте свои струны из кожи вомбата для «бал».',
        'You take 2 струны из кожи вомбата для «бал».': 'Вы берёте 2 струны из кожи вомбата для «бал».',
        'You take 5 медные струны для «бал».': 'Вы берёте 5 медных струн для «бал».',
        'You take 21 leather бал heads.': 'Вы берёте 21 кожаную мембрану для «бал».',
        'They take 2 +iron бал necks+ and put them into her backpack.':
            'Они берут 2 +железных грифа для «бал»+ и кладут их в её рюкзак.',
        'She takes her iron бал neck.': 'Она берёт свой железный гриф для «бал».',
        'You take two iron givel strings.': 'Вы берёте 2 железные струны для «гивел».',
    })


def ordinary_parts(g, f):
    cards(f, {
        'This is a кожа вомбата кольцо.': 'Это кольцо из кожи вомбата.',
        'This is a кожа вомбата ящик.': 'Это ящик из кожи вомбата.',
        'This is a кожа вомбата струна.': 'Это струна из кожи вомбата.',
        'This is a кожа снежной козы сумка.': 'Это сумка из кожи снежной козы.',
        'This is a golden wedding ring.': 'Это золотое обручальное кольцо.',
        'These are 2 copper Зулаш plectra.': 'Это 2 медных медиатора для «зулаш».',
        'These are 3 ремрит bellows.': 'Это 3 комплекта мехов для «ремрит».',
    })
    events(f, {
        'You take your чёрный деревянный ящик.': 'Вы берёте свой чёрный деревянный ящик.',
        'You take a bag containing a чёрный деревянный ящик.':
            'Вы берёте мешок с чёрным деревянным ящиком.',
        'You take a bag containing a золотое обручальное кольцо.':
            'Вы берёте мешок с золотым обручальным кольцом.',
        'You take your steel wedding ring.': 'Вы берёте своё стальное обручальное кольцо.',
        'You take your кожа вомбата сумка.': 'Вы берёте свою сумку из кожи вомбата.',
        'You take your кожа вомбата бал string.': 'Вы берёте свою струну из кожи вомбата для «бал».',
        'You take 2 Зулаш pumps.': 'Вы берёте 2 насоса для «зулаш».',
        'You take a bag containing a Ремрит bellows.': 'Вы берёте мешок с мехами для «ремрит».',
        'You take your кожа снежной козы бал bellows.': 'Вы берёте свои мехи из кожи снежной козы для «бал».',
    })
    for unknown in ('iron UnlistedMod rings', 'wooden jewelry chest', 'black wooden chest',
                    'кожа вомбата кольцо', 'золотое обручальное кольцо', 'чёрный деревянный ящик'):
        assert not g[b'item_component'](enc(unknown)), unknown


def components(f):
    events(f, {
        'You pick up your кожа вомбата бал bellows.':
            'Вы подбираете свои мехи из кожи вомбата для «бал».',
        'They take your кожа снежной козы бал bellows and put them into their backpack.':
            'Они берут ваши мехи из кожи снежной козы для «бал» и кладут их в рюкзак.',
        'You take her leather бал head and put it into your backpack.':
            'Вы берёте её кожаную мембрану для «бал» и кладёте её в рюкзак.',
        'She takes her iron бал neck.': 'Она берёт свой железный гриф для «бал».',
        'You take your iron бал blowpipe.': 'Вы берёте свою железную вдувную трубку для «бал».',
        'You take your кожа вомбата бал string.': 'Вы берёте свою струну из кожи вомбата для «бал».',
    })
    cards(f, {
        'This is a кожа вомбата бал string.': 'Это струна из кожи вомбата для «бал».',
        'These are кожа снежной козы бал bellows.': 'Это мехи из кожи снежной козы для «бал».',
    })


def gear_rows(g, f):
    examples = {
        'орёл egg': 'яйцо орла',
        'болтун egg': 'яйцо болтуна',
        'кожа вомбата бал bellows': 'мехи из кожи вомбата для «бал»',
        'кожа снежной козы бал bellows': 'мехи из кожи снежной козы для «бал»',
        'green glass кубок': 'кубок из зелёного стекла',
        'clear glass кольца': 'кольца из прозрачного стекла',
        'large огранки «радиант» оникс': 'крупный оникс огранки «радиант»',
    }
    for raw, expected in examples.items():
        actual = dec(g[b'supply_text'](enc(raw)) or b'')
        assert actual == expected, (raw, expected, actual)
    # The archived shop shows only the beginning of the name. Exercise
    # each catalog subtype with the same prefix rather than guessing one.
    wrapped = 0
    for material, animal, nouns in [
            ('виргинский филин кожа', 'виргинского филина', ('сапог', 'башмак')),
            ('морской угорь кожаный', 'морского угря', ('сапог', 'ботинок', 'башмак')),
            ('гигантская акула кожа', 'гигантской акулы', ('шлем', 'шапка', 'капюшон'))]:
        for noun in nouns:
            raw = f'small {material} {noun}'
            label = f('pack_label', raw)
            size = 'малая' if noun == 'шапка' else 'малый'
            assert label == f'{size} {noun} из кожи {animal}', (raw, label)
            lines = g[b'fit_pack_name'](enc(label), 30)
            assert len(lines) == 2 and max(map(len, lines)) <= 30
            assert ' '.join(map(dec, lines)) == label
            wrapped += 1
    print(len(examples), 'archived labels,', wrapped, 'full equipment names wrapped in two rows')


def quality_marks(g, f):
    examples = {}
    for mark in ('-', '+', '*', '=', dec(b'\xf0'), dec(b'\x0f'), 'x+', '«*'):
        close = mark[::-1].replace('«', '»')
        wrapped = f'{mark}iron pick{close}'
        expected = f'{mark}железная кирка{close}'
        assert dec(g[b'supply_text'](enc(wrapped)) or b'') == expected, wrapped
        assert f('inventory_acc', expected) == f'{mark}железную кирку{close}'
        examples[f'You take your {wrapped} and put it into his backpack.'] = (
            f'Вы берёте свою {mark}железную кирку{close} и кладёте её в его рюкзак.')
    events(f, examples)
    cards(f, {
        'This is a +iron box+.': 'Это +железный сундук+.',
        'These are *steel arrows* [5].': 'Это *стальные стрелы* [5].',
        'This is a stack of 5 +iron arrows+.': '+Железные стрелы+. В стопке 5 шт.',
        'This is a leather backpack containing +iron pick+ and *iron arrows* [5].':
            'Это кожаный рюкзак с +железной киркой+ и *железными стрелами* [5].',
    })
    for raw in ('+iron flask*', '+UnknownMod+', 'Unknown and Mod_42'):
        assert not g[b'supply_text'](enc(raw)), raw


def pairs(f):
    events(f, {
        'You take a pair of +wool socks+.': 'Вы берёте пару +шерстяных носков+.',
        'She takes her pair of *sheep wool socks*.': 'Она берёт свою пару *носков из шерсти овцы*.',
        'You put your 2 pairs of leather gloves into her backpack.':
            'Вы кладёте свои 2 пары кожаных перчаток в её рюкзак.',
        'He takes your 1 pair of silk socks.': 'Он берёт вашу 1 пару шёлковых носков.',
        'You pick up two pairs of *iron gauntlets*.': 'Вы подбираете 2 пары *железных латных рукавиц*.',
        'You pick up 11 pairs of steel gauntlets.': 'Вы подбираете 11 пар стальных латных рукавиц.',
        'You pick up 21 pairs of leather boots.': 'Вы подбираете 21 пару кожаных сапог.',
        'You take a stack of 5 +iron arrows+ and put it into your quiver.':
            'Вы берёте +железные стрелы+ [5] и кладёте их в колчан.',
    })
    cards(f, {
        'This is a pair of *wool socks*.': 'Это пара *шерстяных носков*.',
        'These are 22 pairs of wool socks.': 'Это 22 пары шерстяных носков.',
        'These are 111 pairs of leather gloves.': 'Это 111 пар кожаных перчаток.',
        'This is a leather backpack containing 3 pairs of wool socks.':
            'Это кожаный рюкзак с 3 парами шерстяных носков.',
    })


def pair_counts(g, f):
    events(f, {
        'You take one hundred one pairs of wool socks.':
            'Вы берёте 101 пару шерстяных носков.',
        'You pick up one hundred twenty-two pairs of leather gloves.':
            'Вы подбираете 122 пары кожаных перчаток.',
        'You put your two hundred five pairs of +wool socks+ into your bag.':
            'Вы кладёте свои 205 пар +шерстяных носков+ в мешок.',
        'You take your one hundred two pairs of wool socks and put them into her pack.':
            'Вы берёте свои 102 пары шерстяных носков и кладёте их в её рюкзак.',
        'They take Three Hundred Twelve pairs of iron gauntlets.':
            'Они берут 312 пар железных латных рукавиц.',
        'He takes six hundred pairs of his boots.': 'Он берёт 600 пар своих сапог.',
        'You take Двадцать-Two pairs of leather boots.': 'Вы берёте 22 пары кожаных сапог.',
    })
    cards(f, {
        'This is a backpack containing two hundred five pairs of steel gauntlets.':
            'Это рюкзак с 205 парами стальных латных рукавиц.',
        'These are Five Hundred Twenty-Two pairs of wool socks.': 'Это 522 пары шерстяных носков.',
        'These are one hundred one pairs of leather gloves.': 'Это 101 пара кожаных перчаток.',
        'This is a bag containing 11 pairs of gloves.': 'Это мешок с 11 парами перчаток.',
    })
    checked = 0
    for words, digits in g[b'd'][b'num'].items():
        if not digits.isdigit():
            continue
        n = int(digits)
        end = 0 if 11 <= n % 100 <= 14 else n % 10
        unit = 'пару' if end == 1 else 'пары' if 2 <= end <= 4 else 'пар'
        expected = digits + enc(f' {unit} кожаных сапог')
        actual = g[b'gear_phrase'](words + b' pairs of leather boots', 4)
        assert actual == (expected, 2 if end == 1 else 4), (dec(words), dec(expected), actual)
        checked += 1
    assert checked >= 3000
    print(checked, 'dictionary counts on paired boots')


def contents(f):
    events(f, {
        'You take your leather backpack containing your copper axe and her iron pick.':
            'Вы берёте свой кожаный рюкзак со своим медным топором и её железной киркой.',
        'She takes your leather backpack containing her +iron pick+ and your *steel bolts* [5].':
            'Она берёт ваш кожаный рюкзак со своей +железной киркой+ и вашими *стальными болтами* [5].',
        'You take a pair of her wool socks.': 'Вы берёте пару её шерстяных носков.',
        'He takes 2 pairs of his boots.': 'Он берёт 2 пары своих сапог.',
        'You take the iron flask from her backpack containing a pair of socks.':
            'Вы берёте железную флягу из её рюкзака с парой носков.',
    })
    cards(f, {
        'This is a leather backpack containing your copper axe and her iron pick.':
            'Это кожаный рюкзак с вашим медным топором и её железной киркой.',
        'This is a leather backpack containing a *steel axe* and an iron pick.':
            'Это кожаный рюкзак со *стальным топором* и железной киркой.',
        'This is a leather backpack containing a pair of +wool socks+ and a stack of 5 *iron arrows*.':
            'Это кожаный рюкзак с парой +шерстяных носков+ и *железными стрелами* [5].',
    })
    assert not f('item_desc', 'This is a leather backpack containing a copper axe and UnknownMod.')


def craftsmanship(f):
    cards(f, {
        'This is a masterful stack of 5 iron bolts created by Urist and Domas.':
            'Железные болты мастерской работы. В стопке 5 шт. Создатель — Urist and Domas.',
        'This is an exceptional stack of 6 +iron arrows+.':
            '+Железные стрелы+ исключительного качества. В стопке 6 шт.',
        'These are masterful steel gauntlets created by Urist and Domas.':
            'Это стальные латные рукавицы мастерской работы. Создатель — Urist and Domas.',
        'These are finely-crafted iron arrows.': 'Это железные стрелы тонкой работы.',
        'This is an exceptional iron pick and a copper axe.':
            'Это железная кирка исключительного качества и медный топор.',
        'This is an exceptional iron pick and a masterful copper axe created by Urist.':
            'Это железная кирка исключительного качества и медный топор мастерской работы. Создатель — Urist.',
        'This is a masterful iron dagger created by Urist and Domas. It is covered with water.':
            'Это железный кинжал мастерской работы. Создатель — Urist and Domas. На поверхности капли воды.',
    })


def named_works(f):
    cards(f, {
        'This is a masterful книга «Snow and Ice» created by Urist and Domas.':
            'Это книга «Snow and Ice» мастерской работы. Создатель — Urist and Domas.',
        'This is a masterful книга «Сказание. Часть 1» создан Мафол.':
            'Это книга «Сказание. Часть 1» мастерской работы. Создатель — Мафол.',
        'This is a masterful book "How it was created by Urist" created by Domas and Bim.':
            'Это книга "How it was created by Urist" мастерской работы. Создатель — Domas and Bim.',
        'This is a book entitled "Snow!?  And ice". It is covered with water.':
            'Это книга "Snow!?  And ice". На поверхности капли воды.',
        'This is a fine silver spear named "Lance".': 'Это серебряное копьё "Lance" тонкой работы.',
        'This is a masterful книга «Путеводитель создан мастером Д.» создан Урист.':
            'Это книга «Путеводитель создан мастером Д.» мастерской работы. Создатель — Урист.',
        'This is a книга «Необыкновенный меч».': 'Это книга «Необыкновенный меч».',
    })
    for raw in ('This is a masterful UnknownMod "Dwarf and King" created by Domas.',
                'This is a masterful book "A Tale created by Domas.'):
        assert not f('item_desc', raw), raw


def explicit_stacks(f):
    cards(f, {
        'This is a stack of 1 iron arrows.': 'Железная стрела. В стопке 1 шт.',
        'This is a stack of 5 iron arrow.': 'Железные стрелы. В стопке 5 шт.',
        'This is a stack of five *iron bolt*.': '*Железные болты*. В стопке 5 шт.',
        'Это пачка 22 стрела.': 'Стрелы. В стопке 22 шт.',
        'This is a stack of 21 steel bolts.': 'Стальные болты. В стопке 21 шт.',
        'This is a stack of 2 copper battle axe.': 'Медные боевые топоры. В стопке 2 шт.',
    })
    events(f, {
        'You take a stack of 1 iron arrows and put it into your quiver.':
            'Вы берёте железную стрелу [1] и кладёте её в колчан.',
        'She takes her stack of five +iron arrow+ and puts it into your quiver.':
            'Она берёт свои +железные стрелы+ [5] и кладёт их в ваш колчан.',
        'You take your +snow-covered iron arrow+ [4].':
            'Вы берёте свою +заснеженную железную стрелу+ [4].',
    })


def bundles(f):
    cards(f, {
        'Это пачка 3 пучки шёлк.': 'Мотки шёлка. В стопке 3 шт.',
        'Это пучок шёлк.': 'Это моток шёлка.',
        'Это пучок овца шерсть.': 'Это пучок шерсти овцы.',
        'Это пачка 22 пучки гигантский пещерный паук шёлк.':
            'Мотки шёлка гигантского пещерного паука. В стопке 22 шт.',
        'This is a stack of 3 bundles of sticks.': 'Вязанки палок. В стопке 3 шт.',
        'This is a stack of 2 bundles of firewood.': 'Вязанки дров. В стопке 2 шт.',
        'This is a stack of 1 bundles of iron arrows.': 'Связка железных стрел. В стопке 1 шт.',
        'This is a stack of 5 bundles of silk thread.': 'Мотки шёлковой нити. В стопке 5 шт.',
        'This is a stack of twenty-two bundles of pig tail cloth.':
            'Отрезы ткани из волокон свинохвоста. В стопке 22 шт.',
        'This is a bundle of wool yarn.': 'Это моток шерстяной пряжи.',
        'This is a bundle of silk cloth.': 'Это отрез шёлковой ткани.',
        'This is a bundle of sheep wool yarn.': 'Это моток пряжи из шерсти овцы.',
        'This is a bundle of straw.': 'Это пучок соломы.',
        'This is a bundle of sticks.': 'Это вязанка палок.',
        'This is a bundle of bolts.': 'Это связка болтов.',
        'This is a stack of 3 +bundles of silver bolts+.':
            '+Связки серебряных болтов+. В стопке 3 шт.',
        'This is a masterful bundle of wool cloth created by Urist and Domas.':
            'Это отрез шерстяной ткани мастерской работы. Создатель — Urist and Domas.',
    })
    events(f, {
        'You take your wool yarn.': 'Вы берёте свою шерстяную пряжу.',
        'You take your sheep yarn and put it in your backpack.':
            'Вы берёте свою пряжу из шерсти овцы и кладёте её в рюкзак.',
        'You take a bag containing 3 bundles of wool yarn.':
            'Вы берёте мешок с 3 мотками шерстяной пряжи.',
        'You take a stack of 2 bundles of firewood and put it in your pack.':
            'Вы берёте вязанки дров [2] и кладёте их в рюкзак.',
        'You take 2 bundles of sticks and put them in your backpack.':
            'Вы берёте 2 вязанки палок и кладёте их в рюкзак.',
        'You take 5 bundles of branches.': 'Вы берёте 5 вязанок веток.',
        'You take a bag containing a bundle of sticks and a bundle of arrows.':
            'Вы берёте мешок с вязанкой палок и связкой стрел.',
        'She takes her bundle of cotton thread and puts it into your pack.':
            'Она берёт свой моток нити из волокон хлопка и кладёт его в ваш рюкзак.',
        'You take your bundle of firewood.': 'Вы берёте свою вязанку дров.',
        'You take her bundle of arrows.': 'Вы берёте её связку стрел.',
        'You take twenty-one bundles of silk cloth.': 'Вы берёте 21 отрез шёлковой ткани.',
        'You take a bag containing a bundle of cloth and 11 bundles of thread.':
            'Вы берёте мешок с отрезом ткани и 11 мотками нити.',
        'You take a bundle of straw and a bundle of wool.':
            'Вы берёте пучок соломы и пучок шерсти.',
    })


def marked_bundles(f):
    cards(f, {
        'This is a stack of 3 bundles of +iron arrows+.':
            'Связки +железных стрел+. В стопке 3 шт.',
        'This is a stack of 2 bundles of +silk thread+.':
            'Мотки +шёлковой нити+. В стопке 2 шт.',
        'This is a bundle of well-crafted +silk cloth+.':
            'Это отрез +шёлковой ткани+ хорошей работы.',
        'This is a stack of 5 bundles of well-crafted silk thread.':
            'Мотки шёлковой нити хорошей работы. В стопке 5 шт.',
        'This is a bundle of oak branches.': 'Это вязанка веток дуба.',
        'This is a stack of 3 bundles of oak branches.':
            'Вязанки веток дуба. В стопке 3 шт.',
        'This is a bundle of giant cave spider silk.':
            'Это моток шёлка гигантского пещерного паука.',
    })
    events(f, {
        'You take a bundle of +wool yarn+.': 'Вы берёте моток +шерстяной пряжи+.',
        'You take a bundle of +silk cloth+ and put it in your backpack.':
            'Вы берёте отрез +шёлковой ткани+ и кладёте его в рюкзак.',
        'You take a bundle of cotton yarn.': 'Вы берёте моток пряжи из волокон хлопка.',
        'You take a bundle of flax yarn.': 'Вы берёте моток пряжи из волокон льна.',
        'You take a bundle of silk yarn.': 'Вы берёте моток шёлковой пряжи.',
        'You take a bundle of +iron arrows+.': 'Вы берёте связку +железных стрел+.',
    })
    for raw in ('This is a bundle of UnknownMod.', 'This is a bundle of bundles of thread.'):
        assert f('item_desc', raw) in (None, raw)


def woven_labels(f):
    cards(f, {
        'This is a finely-crafted silk cloth woven by Urist and Domas.':
            'Это шёлковая ткань тонкой работы. Создатель — Urist and Domas.',
        'This is a well-crafted bundle of silk cloth woven by Urist and Domas.':
            'Это отрез шёлковой ткани хорошей работы. Создатель — Urist and Domas.',
        'This is a stack of 5 bundles of cotton cloth woven by Urist.':
            'Отрезы ткани из волокон хлопка. В стопке 5 шт. Создатель — Urist.',
        'This is a silk cloth соткана Ликот.': 'Это шёлковая ткань. Создатель — Ликот.',
        'Это пучок шёлк ткань соткана Урист.':
            'Это отрез шёлковой ткани. Создатель — Урист.',
        'This is a bundle of +silk cloth+ named "Camellia" woven by Domas.':
            'Это отрез +шёлковой ткани+ "Camellia". Создатель — Domas.',
        'This is a bundle of well-crafted +silk cloth+ woven by Urist and Domas.':
            'Это отрез +шёлковой ткани+ хорошей работы. Создатель — Urist and Domas.',
        'This is a silk cloth woven by Domas and a wool cloth woven by Urist.':
            'Это шёлковая ткань (создатель — Domas) и шерстяная ткань (создатель — Urist).',
        'These are exceptional iron bolts created by an unknown artist.':
            'Это железные болты исключительного качества. Создатель — неизвестный художник.',
        'This is a silver ring неизвестным художником.':
            'Это серебряное кольцо. Создатель — неизвестный художник.',
        'This is a masterful silk cloth woven by an unknown artist.':
            'Это шёлковая ткань мастерской работы. Создатель — неизвестный художник.',
        'This is a cloth. It was woven by Urist.': 'Это ткань. Создатель — Urist.',
        'This is a bag. It was created by an unknown artist.':
            'Это мешок. Создатель — неизвестный художник.',
        'This is a silk cloth. It was woven by an unknown artisan.':
            'Это шёлковая ткань. Создатель — неизвестный мастер.',
        'This is a silver ring создано Дома.': 'Это серебряное кольцо. Создатель — Дома.',
        'This is a steel pick создана Дома.': 'Это стальная кирка. Создатель — Дома.',
        'This is a шедеврального исполнения железо кирка.':
            'Это железная кирка мастерской работы.',
        'This is a необыкновенной работы серебро кольцо.':
            'Это серебряное кольцо исключительного качества.',
        'This is a masterfully worked iron pick.': 'Это железная кирка мастерской работы.',
        'This is an exceptionally worked silver ring.': 'Это серебряное кольцо исключительного качества.',
        'This is a book entitled "Woven by Silk" by an unknown artist.':
            'Это книга "Woven by Silk". Создатель — неизвестный художник.',
        'This is a book called "Loom woven by Stars" created by Urist and Domas.':
            'Это книга "Loom woven by Stars". Создатель — Urist and Domas.',
        'Это серебряное кольцо создано Уристом.': 'Это серебряное кольцо создано Уристом.',
        'This is a silk cloth created by Ликот.': 'Это шёлковая ткань. Создатель — Ликот.',
    })


def plain_colours(g, f):
    cards(f, {
        'This is a cloth. The thread is gray.': 'Это ткань. Цвет нити — серый.',
        'This is a cloth. Нить серый.': 'Это ткань. Цвет нити — серый.',
        'This is a cloak. The thread is red.': 'Это плащ. Цвет нити — красный.',
        'This is a silk cloth. The thread is aqua.': 'Это шёлковая ткань. Нить цвета морской волны.',
        'This is a ring. The material is green.': 'Это кольцо. Цвет материала — зелёный.',
        'This is a quiver. The object is dark blue.': 'Это колчан. Цвет — тёмно-синий.',
        'This is a bucket. Этот материал - цвета слоновой кости.':
            'Это ведро. Материал цвета слоновой кости.',
        'This is a cloak. Этот предмет - малиново-розовый.': 'Это плащ. Цвет — малиново-розовый.',
        'This is a book entitled "The material is green.".': 'Это книга "The material is green.".',
        'This is a slab. Этот материал - серый.': 'Это плита. Цвет материала — серый.',
    })
    palette = g[b'd'][b'item_tint']
    checks = 0
    for en, ru in palette.items():
        en, ru = dec(en), dec(ru)
        for heading, native, short, full in (
            ('The thread is ', 'Нить ', 'Нить ', 'Цвет нити — '),
            ('The material is ', 'Этот материал - ', 'Материал ', 'Цвет материала — '),
            ('The object is ', 'Этот предмет - ', 'Предмет ', 'Цвет — '),
        ):
            expected = (short if ru.startswith('цвета ') else full) + ru + '.'
            for raw in (heading + en + '.', native + ru + '.'):
                actual = f('item_desc', raw)
                assert actual == expected, (raw, actual, expected)
                checks += 1
    assert checks >= 816
    for raw in ('The object is red with a blue star.', 'The material is UnknownMod.',
                'The thread is entwined with a ring.', 'Нить служит ловушкой.'):
        assert not f('item_desc', raw), raw
    print(checks, 'plain thread, material and object colours, original and mixed')


def copies_and_notes(f):
    cards(f, {
        'This is a book. You have not read this book.': 'Это книга. Вы ещё не читали эту книгу.',
        'This is a book. There is writing in the book, but you cannot read.':
            'Это книга. В книге что-то написано, но вы не умеете читать.',
        'This is a stone slab. There is writing on this item which you have not read.':
            'Это каменная плита. На предмете есть текст, который вы ещё не читали.',
        'This is a steel dagger. There is writing on this item, but you cannot read.':
            'Это стальной кинжал. На предмете есть текст, но вы не умеете читать.',
        'This is a stone slab. На предмете есть текст, который вы еще не читали.':
            'Это каменная плита. На предмете есть текст, который вы ещё не читали.',
        'This is a book (copy).': 'Это книга (копия).',
        'This is a book entitled "Urist and Domas" (copy).': 'Это книга "Urist and Domas" (копия).',
        'This is a book entitled "Urist and Domas" (копия).': 'Это книга "Urist and Domas" (копия).',
        'This is a book called "Notebook (copy)".': 'Это книга "Notebook (copy)".',
        'Это книга «Рассказы» (копия).': 'Это книга «Рассказы» (копия).',
        'This is a scroll called "The River. Vol. 2" (copy) created by Urist and Domas.':
            'Это свиток "The River. Vol. 2" (копия). Создатель — Urist and Domas.',
        'This is a codex (copy). You have not read this book.':
            'Это кодекс (копия). Вы ещё не читали эту книгу.',
        'This is a book entitled "You have not read this book." (copy). You have not read this book.':
            'Это книга "You have not read this book." (копия). Вы ещё не читали эту книгу.',
        'This is a finely-crafted +book+ entitled "A and B" (copy).':
            'Это +книга+ "A and B" (копия) тонкой работы.',
    })
    events(f, {
        'You take your book titled "Songs" (copy) and read it.':
            'Вы берёте свою книгу "Songs" (копия) и читаете её.',
        'She takes her scroll "Domas" (copy) and puts it into your pack.':
            'Она берёт свой свиток "Domas" (копия) и кладёт его в ваш рюкзак.',
        'You take a bag containing a book called "A and B" (copy) and a scroll.':
            'Вы берёте мешок с книгой "A and B" (копия) и свитком.',
        'You take your codex (копия) and read it.': 'Вы берёте свой кодекс (копия) и читаете его.',
        'You take your book titled "Songs" and read it.': 'Вы берёте свою книгу "Songs" и читаете её.',
    })
    for raw in ('This is a bucket (copy).', 'This is a MysteryMod (copy).'):
        assert not f('item_desc', raw), raw


def quantities(f):
    events(f, {
        'You take 2 iron arrows and 5 steel bolts.':
            'Вы берёте 2 железные стрелы и 5 стальных болтов.',
        'You take your 6 iron arrows and put them into her quiver.':
            'Вы берёте свои 6 железных стрел и кладёте их в её колчан.',
        'She takes her 1 iron arrow and gives it to him.':
            'Она берёт свою 1 железную стрелу и отдаёт ему.',
        'She takes your two short swords and his three copper battle axes.':
            'Она берёт ваши 2 коротких меча и его 3 медных боевых топора.',
        'You take 3 steel spears, 4 iron bolts and 11 *iron arrows*.':
            'Вы берёте 3 стальных копья, 4 железных болта и 11 *железных стрел*.',
        'You take 21 leather gloves and 22 leather boots.':
            'Вы берёте 21 кожаную перчатку и 22 кожаных сапога.',
        'You take 12 wool socks and a pair of well-crafted wool socks.':
            'Вы берёте 12 шерстяных носков и пару шерстяных носков хорошей работы.',
        'You take two hundred five +iron arrows+.': 'Вы берёте 205 +железных стрел+.',
        'You take 4 bandages from your backpack.': 'Вы берёте 4 бинта из рюкзака.',
    })
    cards(f, {
        'These are 2 silver spears.': 'Это 2 серебряных копья.',
        'These are 24 steel gauntlets.': 'Это 24 стальные латные рукавицы.',
        'These are 14 silver spears.': 'Это 14 серебряных копий.',
        'This is a backpack containing 3 iron arrows and 2 steel bolts.':
            'Это рюкзак с 3 железными стрелами и 2 стальными болтами.',
        'This is a backpack containing 1 copper axe and 21 iron arrows.':
            'Это рюкзак с 1 медным топором и 21 железной стрелой.',
    })
    for raw in ('You take 3 UnknownMod.', 'You take 5 iron arrows and UnknownMod.',
                'You take several +iron arrows+.'):
        assert not f('inventory_report', raw), raw


def compound_counts(f):
    events(f, {
        'You take two nest boxes.': 'Вы берёте 2 гнездовых ящика.',
        'You take two iron two-handed swords.': 'Вы берёте 2 железных двуручных меча.',
        'You take two armor stands.': 'Вы берёте 2 доспешные стойки.',
        'You take two blowguns.': 'Вы берёте 2 духовые трубки.',
        'You take two iron dice.': 'Вы берёте 2 железные игральные кости.',
        'You take two wooden toy boats.': 'Вы берёте 2 деревянные игрушечные лодки.',
        'You take four toy hammers.': 'Вы берёте 4 игрушечных молотка.',
        'You take two toy axes.': 'Вы берёте 2 игрушечных топора.',
        'You take four bookcases.': 'Вы берёте 4 книжных шкафа.',
        'You take two loincloths.': 'Вы берёте 2 набедренные повязки.',
        'You take four boning knives.': 'Вы берёте 4 обвалочных ножа.',
        'You take three weapon racks.': 'Вы берёте 3 оружейные стойки.',
        'You take two carving forks.': 'Вы берёте 2 разделочные вилки.',
        'You take two carving knives.': 'Вы берёте 2 разделочных ножа.',
        'You take three training spears.': 'Вы берёте 3 учебных копья.',
        'You take three training swords.': 'Вы берёте 3 учебных меча.',
        'You take two training axes.': 'Вы берёте 2 учебных топора.',
        'She takes her 23 bronze two-handed swords and gives them to you.':
            'Она берёт свои 23 бронзовых двуручных меча и отдаёт их вам.',
        'You take 2 catapult parts and 2 sheets.': 'Вы берёте 2 детали катапульты и 2 листа бумаги.',
        'You take two short swords.': 'Вы берёте 2 коротких меча.',
    })
    cards(f, {
        'These are 22 oak toy boats.': 'Это 22 игрушечные лодки из дуба.',
        'These are two iron two-handed swords.': 'Это 2 железных двуручных меча.',
        'These are 12 toy axes.': 'Это 12 игрушечных топоров.',
        'This is a backpack containing two iron two-handed swords.':
            'Это рюкзак с 2 железными двуручными мечами.',
    })


def pieces(f):
    events(f, {
        'You take 2 pieces of leather and 5 pieces of cloth.':
            'Вы берёте 2 куска кожи и 5 лоскутов ткани.',
        'You take your two pieces of cloth and give them to her.':
            'Вы берёте свои 2 лоскута ткани и отдаёте их ей.',
        'You take five pieces of leather from the pack.':
            'Вы берёте 5 кусков кожи из рюкзака.',
        'You take 1 +piece of cloth+ and 2 +pieces of wood+.':
            'Вы берёте 1 +лоскут ткани+ и 2 +куска дерева+.',
        'You take 2 pieces of wood and put them into your backpack.':
            'Вы берёте 2 куска дерева и кладёте их в рюкзак.',
        'You take a piece of cloth and put it into your bag.':
            'Вы берёте лоскут ткани и кладёте его в мешок.',
    })
    cards(f, {
        'This is a backpack containing 2 pieces of cloth and 3 pieces of wood.':
            'Это рюкзак с 2 лоскутами ткани и 3 кусками дерева.',
        'These are 24 pieces of leather.': 'Это 24 куска кожи.',
        'These are 21 pieces of wood.': 'Это 21 кусок дерева.',
        'This is a stack of 1 pieces of wood.': 'Кусок дерева. В стопке 1 шт.',
        'This is a stack of 12 pieces of leather.': 'Куски кожи. В стопке 12 шт.',
        'This is a piece of wood.': 'Это кусок дерева.',
    })
    assert f('inventory_report', 'You take 2 pieces of UnknownMod.', False) is None


def plant_parts(f):
    events(f, {
        'You take 2 apple branches.': 'Вы берёте 2 ветки яблони.',
        'You take two branches of the oak.': 'Вы берёте 2 ветки дуба.',
        'You take two ash branches.': 'Вы берёте 2 ветки ясеня.',
        'You take your 2 apple seeds and put them into your bag.':
            'Вы берёте свои 2 семени яблока и кладёте их в мешок.',
        'You take 2 oak leaves and 3 apple leaves.':
            'Вы берёте 2 листа дуба и 3 листа яблони.',
        'You take 21 apple seeds.': 'Вы берёте 21 семя яблока.',
        'You take 11 apple seeds.': 'Вы берёте 11 семян яблока.',
        'You take your apple wood.': 'Вы берёте свою древесину яблони.',
    })
    cards(f, {
        'This is an apple tree.': 'Это яблоня.',
        'This is a pomegranate tree.': 'Это гранатовое дерево.',
        'This is a bayberry tree.': 'Это восковница.',
        'This is a branch of the apple tree.': 'Это ветка яблони.',
        'This is an apple branch.': 'Это ветка яблони.',
        'These are three branches of apple.': 'Это 3 ветки яблони.',
        'These are 22 sweet pod seeds.': 'Это 22 семени сладкого стручка.',
        'This is a stack of 1 apple seeds.': 'Семя яблока. В стопке 1 шт.',
        'This is a backpack containing 3 apple leaves.': 'Это рюкзак с 3 листьями яблони.',
        'This is an apple.': 'Это яблоко.',
    })


def crop_counts(f):
    events(f, {
        'You take two apples and give them to her.': 'Вы берёте 2 яблока и отдаёте их ей.',
        'You take 21 apples and put them into your bag.':
            'Вы берёте 21 яблоко и кладёте их в мешок.',
        'You take 1 cherry and 5 bananas.': 'Вы берёте 1 вишню и 5 бананов.',
        'She takes her three pears and your two sweet pods.':
            'Она берёт свои 3 груши и ваши 2 сладких стручка.',
        'You take one strawberry and put it into your pack.':
            'Вы берёте 1 ягоду клубники и кладёте её в рюкзак.',
        'You take two strawberries and put them into your pack.':
            'Вы берёте 2 ягоды клубники и кладёте их в рюкзак.',
        'You take five blueberries and 12 grapes.': 'Вы берёте 5 ягод голубики и 12 виноградин.',
        'You take two onions.': 'Вы берёте 2 луковицы.',
        'You take one soybean and two peas.': 'Вы берёте 1 боб сои и 2 горошины.',
        'You take 2 chickpeas and 3 cabbages.': 'Вы берёте 2 горошины нута и 3 кочана капусты.',
        'You take 4 +apples+ and put them into your pack.':
            'Вы берёте 4 +яблока+ и кладёте их в рюкзак.',
        'You take 1 onion and give it to her.': 'Вы берёте 1 луковицу и отдаёте ей.',
        'You take 2 oranges and 3 orange trees.': 'Вы берёте 2 апельсина и 3 апельсиновых дерева.',
        'You take 2 +plump helmets+.': 'Вы берёте 2 +толстошлемника+.',
        'You take 2 bags containing 3 apples.': 'Вы берёте 2 мешка с 3 яблоками.',
        'You take three avocados.': 'Вы берёте 3 авокадо.',
        'You take the apple and put it into your bag.': 'Вы берёте яблоко и кладёте его в мешок.',
    })
    cards(f, {
        'These are 2 apples.': 'Это 2 яблока.',
        'These are 22 sweet pods.': 'Это 22 сладких стручка.',
        'This is a backpack containing two apples and a pear.': 'Это рюкзак с 2 яблоками и грушей.',
        'This is a bag containing 3 apples.': 'Это мешок с 3 яблоками.',
        'This is a backpack containing two strawberries and three grapes.':
            'Это рюкзак с 2 ягодами клубники и 3 виноградинами.',
        'This is a stack of 1 apples.': 'Яблоко. В стопке 1 шт.',
        'This is a stack of 3 strawberries.': 'Ягоды клубники. В стопке 3 шт.',
        'This is a stack of 3 apples.': 'Яблоки. В стопке 3 шт.',
    })
    for unknown in ('two UnknownMod', 'two ashless', 'three unknown leaves'):
        assert not f('inventory_report', 'You take ' + unknown + '.', False), unknown


def crop_names(f):
    events(f, {
        'You take the cotton plant.': 'Вы берёте хлопчатник.',
        'You take the flax plant and put it into your bag.':
            'Вы берёте лён и кладёте его в мешок.',
        'You take a hemp plant.': 'Вы берёте коноплю.',
        'You take a jute plant.': 'Вы берёте джут.',
        'You take hide root and put it into your bag.':
            'Вы берёте кожекорень и кладёте его в мешок.',
        'You take five hide roots.': 'Вы берёте 5 кожекорней.',
        'You take two kobold bulbs.': 'Вы берёте 2 кобольдовы луковицы.',
        'You take two staring eyeballs.': 'Вы берёте 2 пялящихся глаза.',
        'You take a pair of silk socks and two flax plants.':
            'Вы берёте пару шёлковых носков и 2 растения льна.',
        'You take one persimmon tree and five persimmons.':
            'Вы берёте 1 дерево хурмы и 5 плодов хурмы.',
        'You take 2 cotton plants.': 'Вы берёте 2 хлопчатника.',
        'You take 4 +cotton plants+.': 'Вы берёте 4 +хлопчатника+.',
        'You take 2 avocado tree.': 'Вы берёте 2 дерева авокадо.',
        'You take a dimple cup and a feather tree egg.':
            'Вы берёте ямчатый кубок и яйцо пернатого дерева.',
        'You take long yam flowers.': 'Вы берёте цветки длинного ямса.',
        'You take two almond trees and two almonds.':
            'Вы берёте 2 дерева миндаля и 2 ореха миндаля.',
        'You take 2 avocados and 2 avocado trees.':
            'Вы берёте 2 авокадо и 2 дерева авокадо.',
    })
    cards(f, {
        'This is a hide root.': 'Это кожекорень.',
        'This is a hemp plant.': 'Это конопля.',
        'These are five flax plants.': 'Это 5 растений льна.',
        'These are 2 staring eyeballs.': 'Это 2 пялящихся глаза.',
        'This is a box containing a hemp plant and hemp cloth.':
            'Это сундук с коноплёй и тканью из волокон конопли.',
        'This is a long yam plant.': 'Это длинный ямс.',
        'This is a backpack containing two almond trees and three almonds.':
            'Это рюкзак с 2 деревьями миндаля и 3 орехами миндаля.',
    })


def small_gear(g, f):
    events(f, {
        'You take your iron fork and her copper spoon.':
            'Вы берёте свою железную вилку и её медную ложку.',
        'You take a wooden rolling pin and a plate.': 'Вы берёте деревянную скалку и тарелку.',
        'You take a parchment page and a quill.': 'Вы берёте страницу из пергамента и перо.',
        'She takes her iron morningstar.': 'Она берёт свой железный моргенштерн.',
        'You take a wooden ladle and a steel ladle.':
            'Вы берёте деревянный половник и стальной половник.',
        'You take 2 forks and 5 plates.': 'Вы берёте 2 вилки и 5 тарелок.',
        'You take 2 bedrolls and 5 morningstars.': 'Вы берёте 2 спальных мешка и 5 моргенштернов.',
        'You take 5 iron ladles and 5 wooden rolling pins.':
            'Вы берёте 5 железных половников и 5 деревянных скалок.',
    })
    cards(f, {
        'This is a backpack containing 5 scarves and a bedroll.':
            'Это рюкзак с 5 шарфами и спальным мешком.',
        'This is a backpack containing 2 ladders and a rolling pin.':
            'Это рюкзак с 2 лестницами и скалкой.',
        'This is a backpack containing your wool scarf and 2 pages.':
            'Это рюкзак с вашим шерстяным шарфом и 2 страницами.',
    })
    assert dec(g[b'inflect'](enc('гриф'), 4)) == 'грифа'


def picking_up(g, f):
    # DF joins 24873-24877 to a direct object, then 24883/24884 to a container.
    events(f, {
        'You pull off your leather glove and put it in your pack.':
            'Вы снимаете свою кожаную перчатку и кладёте её в рюкзак.',
        'She pulls off her +iron gauntlets+ and puts it in her pack.':
            'Она снимает свои +железные латные рукавицы+ и кладёт их в рюкзак.',
        'You pull your gloves off.': 'Вы снимаете свои перчатки.',
        'He pulls off your wool socks and puts them in his leather pack.':
            'Он снимает ваши шерстяные носки и кладёт их в кожаный рюкзак.',
        'They pull off their boots and put them in their packs.':
            'Они снимают свои сапоги и кладут их в рюкзаки.',
        'You pick up the iron arrow and put it in your quiver.':
            'Вы подбираете железную стрелу и кладёте в колчан.',
        'He picks up the iron arrow and puts it in his quiver.':
            'Он подбирает железную стрелу и кладёт в колчан.',
    })
    assert dec(g[b'gear_command'](enc('Pull off your iron gauntlet')) or b'') == 'Снять железную латную рукавицу'
    assert not f('inventory_report', 'You pull off a trick.')
    assert not f('inventory_report', 'You pull off UnknownMod.')
    for key in ('announcement', 'translate_report'):
        for ending, ru in [
                ('pack is full', 'рюкзак полон'),
                ('quivers are full', 'колчаны полны'),
                ('quiver is full', 'колчан полон'),
                ('quivers and pack are full', 'колчаны и рюкзак полны'),
                ('quiver and pack are full', 'колчан и рюкзак полны'),
                ('quiver and packs are full', 'колчан и рюкзаки полны')]:
            message = 'You do not have a free grasp and your ' + ending + '.'
            assert f(key, message, False) == 'Руки заняты, а ' + ru + '.', (key, message)


def containers(f):
    examples = {
        'Your +iron flask+ is already full.': 'Ваша +железная фляга+ уже полна.',
        'Your wooden bucket is empty.': 'Ваше деревянное ведро пусто.',
        'Your quivers are empty.': 'Ваши колчаны пусты.',
        'His pack is full.': 'Его рюкзак полон.',
        'Her iron flask is already empty.': 'Её железная фляга уже пуста.',
        'Your quiver and your leather backpack are full.': 'Ваш колчан и ваш кожаный рюкзак полны.',
        "It won't fit in your quiver.": 'Это не поместится в колчан.',
    }
    for raw, expected in examples.items():
        for key in ('inventory_report', 'announcement'):
            actual = f(key, raw, False)
            assert actual == expected, (key, raw, expected, actual)
    events(f, {
        'You fill your iron flask with stagnant water.': 'Вы наполняете свою железную флягу стоячей водой.',
        'You fill your wooden bucket with salt вода.': 'Вы наполняете своё деревянное ведро солёной водой.',
        'He fills his waterskin with stagnant salt water.':
            'Он наполняет свой бурдюк стоячей солёной водой.',
        'She pours dirty water into your bucket.': 'Она переливает грязную воду в ваше ведро.',
        'You fill your flask with water.': 'Вы наполняете свою флягу водой.',
    })
    cards(f, {
        'This is an iron flask. It is filled with stagnant water.':
            'Это железная фляга. Она наполнена стоячей водой.',
        'This is a wooden bucket. It is filled with salt water.':
            'Это деревянное ведро. Оно наполнено солёной водой.',
        'This is a leather backpack. It contains a pair of wool socks and a silver spoon.':
            'Это кожаный рюкзак. Внутри — пара шерстяных носков и серебряная ложка.',
        'This is a flask filled with dirty water.': 'Это фляга с грязной водой.',
        'This is a flask filled with stagnant water.': 'Это фляга со стоячей водой.',
        'This is a backpack. It is empty.': 'Это рюкзак. Он пуст.',
        'This is an iron flask. It is already full.': 'Это железная фляга. Она уже полна.',
        'This is a flask. It contains water.': 'Это фляга. Внутри — вода.',
        'This is a stack of 5 stagnant water.': 'Здесь 5 порций стоячей воды.',
    })


def worn_items(g, f):
    events(f, {
        'You take your x+iron sword+x and your copper axe.':
            'Вы берёте свой x+железный меч+x и свой медный топор.',
        'You take x+iron sword+x and x+iron shield+x.':
            'Вы берёте x+железный меч+x и x+железный щит+x.',
        'You pick up your x+iron arrow+x [5] and your iron pick.':
            'Вы подбираете свою x+железную стрелу+x [5] и свою железную кирку.',
        'You take a pair of x+wool socks+x and put it into your pack.':
            'Вы берёте пару x+шерстяных носков+x и кладёте её в рюкзак.',
        'You take a stack of 3 X+iron arrows+X.': 'Вы берёте X+железные стрелы+X [3].',
        'You take a backpack containing x+iron pick+x and a steel axe.':
            'Вы берёте рюкзак с x+железной киркой+x и стальным топором.',
        'You take the {iron spear}.': 'Вы берёте {железное копьё}.',
        'You take 2 *iron axes* and 5 x+iron arrows+x.':
            'Вы берёте 2 *железных топора* и 5 x+железных стрел+x.',
    })
    cards(f, {
        'This is a backpack containing x+iron pick+x and a steel axe.':
            'Это рюкзак с x+железной киркой+x и стальным топором.',
        'This is a pair of X*sheep wool socks*X.': 'Это пара X*носков из шерсти овцы*X.',
    })
    for raw in ('x+iron sword+X', 'x+UnknownMod+x', 'x+iron sword+x and Unrecognized',
                'xXx', 'x+iron dagger*x', 'x+iron pick+x and x+UnknownMod+x'):
        assert not g[b'supply_text'](enc(raw)), raw
        assert not f('inventory_report', 'You take ' + raw + '.'), raw


def sized_clothing(g, f):
    cards(f, {
        'This is a leather glove. It is sized for a dwarf.':
            'Это кожаная перчатка. Размер рассчитан на дварфа.',
        'These are leather gloves. They are sized for elves.':
            'Это кожаные перчатки. Размер рассчитан на эльфов.',
        'This is a small leather boot. It is sized for goblins.':
            'Это малый кожаный сапог. Размер рассчитан на гоблинов.',
        'This is a leather boot. Размер рассчитан на гоблины.':
            'Это кожаный сапог. Размер рассчитан на гоблинов.',
        'This is a leather boot. It is sized for a dwarf. It was created by Urist and Domas.':
            'Это кожаный сапог. Размер рассчитан на дварфа. Создатель — Urist and Domas.',
        'This is a leather boot. It is sized for humans. It is studded with copper.':
            'Это кожаный сапог. Размер рассчитан на людей. Предмет украшен медью.',
        'This is a pair of silk gloves. It is sized for an elf.':
            'Это пара шёлковых перчаток. Размер рассчитан на эльфа.',
        'These are 3 iron gauntlets. They are sized for dwarves.':
            'Это 3 железные латные рукавицы. Размер рассчитан на дварфов.',
        'This is a large leather boot. It is sized for an elephant.':
            'Это большой кожаный сапог. Размер рассчитан на слона.',
        'This is a pair of +leather boots+ named "Snow". It is sized for a giant eagle.':
            'Это пара +кожаных сапог+ "Snow". Размер рассчитан на гигантского орла.',
        'This is a leather cap. It is sized for a dwarven child.':
            'Это кожаная шапка. Размер рассчитан на дварфийского ребёнка.',
        'These are leather gloves. They are sized for humans. They were created by Domas.':
            'Это кожаные перчатки. Размер рассчитан на людей. Создатель — Domas.',
        'These are 2 pairs of leather boots. They are sized for goblins. They were created by Urist.':
            'Это 2 пары кожаных сапог. Размер рассчитан на гоблинов. Создатель — Urist.',
        # tryWorldBook1/lex3p1, full unlinked paragraph from the item card.
        'This is a small висмутовая бронза сапог. Размер рассчитан на гоблины. '
        'It is инкрустирован ил. Этот предмет угрожает шипами из цитрин.':
            'Это малый сапог из висмутовой бронзы. Размер рассчитан на гоблинов. '
            'Инкрустация — ил. Выступающие шипы из цитрина.',
        'This is a leather shirt. Размер рассчитан на человека.':
            'Это кожаная рубаха. Размер рассчитан на человека.',
        'This is a book called "It is sized for a dwarf.".':
            'Это книга "It is sized for a dwarf.".',
        'This is a leather glove. It is sized for UnknownMod.':
            'Это кожаная перчатка. It is sized for UnknownMod.',
        'This is a leather cap. Размер рассчитан на дварфийский младенец.':
            'Это кожаная шапка. Размер рассчитан на дварфийского младенца.',
        'This is a leather cap. Размер рассчитан на чернопёрая рифовая акула.':
            'Это кожаная шапка. Размер рассчитан на чернопёрую рифовую акулу.',
        'This is a leather cap. It is sized for an elk.': 'Это кожаная шапка. Размер рассчитан на вапити.',
        'This is a leather cap. It is sized for a moose.': 'Это кожаная шапка. Размер рассчитан на лося.',
    })
    checked = 0
    for word in g[b'd'][b'stain_species'].keys():
        # The item dictionary distinguishes elk (вапити) from moose (лось).
        name = dec(g[b'gear_species'](word))
        source = f'It is sized for {dec(word)}.'
        native = f'Размер рассчитан на {name}.'
        result = f('item_desc', source)
        assert result and not re.search('[a-zA-Z]', result), (source, result)
        assert f('item_desc', native) == result, (native, result)
        assert (f('item_desc', result) or result) == result, result
        checked += 1
    assert checked == 1762
    print(checked, 'English and Russian wearer names, repeated application')


def relic_tissues(g, f):
    # tryWorldBook4. A conjunction can separate two materials or two
    # improvements. Never move a tissue over the preceding gemstone.
    cases = {
        'This is a висмутовая бронза булава. Все ремесленникство высшего качества. '
        'It is обвит полосами подушковидный гранит кабошоны and буйвол копыто. '
        'Этот предмет угрожает шипами из варисцит and гигантская черепаха панцирь.':
            'Это булава из висмутовой бронзы. Работа безупречна. '
            'По краю идут полосы из подушковидных кабошонов из гранита и копыта буйвола. '
            'Выступающие шипы из варисцита и панциря гигантской черепахи.',
        'This is a бронза боевой топор. Все ремесленникство высшего качества. '
        'It is обвит полосами пещерный паук шёлк.':
            'Это бронзовый боевой топор. Работа безупречна. По краю идут полосы из шёлка пещерного паука.',
        'This is a курица костяной баклер. Все ремесленникство высшего качества. '
        'Этот предмет угрожает шипами из як копыто.':
            'Это баклер из кости курицы. Работа безупречна. Выступающие шипы из копыта яка.',
        'This is a висмутовая бронза боевой молот. Все ремесленникство высшего качества. '
        'It is украшен буйвол копыто.':
            'Это боевой молот из висмутовой бронзы. Работа безупречна. Украшения из копыта буйвола.',
        'This is a железо кираса. Все ремесленникство высшего качества. It is обвит полосами лось копыто. '
        'Этот предмет украшен висящими кольцами гигантский пещерный паук шёлк and угрожает шипами из шлемозмей кость.':
            'Это железная кираса. Работа безупречна. По краю идут полосы из копыта лося. '
            'Подвесные кольца из шёлка гигантского пещерного паука. Выступающие шипы из кости шлемозмея.',
        'This is a steel shield. It is обвит полосами буйвол копыто and круглый изумруд кабошоны.':
            'Это стальной щит. По краю идут полосы из копыта буйвола и круглых кабошонов из изумруда.',
        'This is a steel dagger. It is украшен як копыто and лось копыто.':
            'Это стальной кинжал. Украшения из копыта яка и копыта лося.',
        'This is an iron helm. It is украшен висящими кольцами пещерный паук шёлк.':
            'Это железный шлем. Подвесные кольца из шёлка пещерного паука.',
        'This is a steel dagger. It is украшен буйвол копыто and угрожает шипами из улитка панцирь.':
            'Это стальной кинжал. Украшения из копыта буйвола. Выступающие шипы из раковины улитки.',
    }
    cards(f, cases)
    for src, expected in cases.items():
        assert g[b'item_inlay'](enc(src)) == enc(expected), src
        assert (f('item_desc', expected) or expected) == expected
        for extra in (' Created by Domas.', ' On it is an image of Urist.', ' ...'):
            assert not g[b'item_inlay'](enc(src + extra)), src
    assert not g[b'item_inlay'](enc('This is a book called "It is украшен буйвол копыто.".'))
    assert not g[b'item_inlay'](enc('This is a steel spear. It is украшен як копыто and UnknownMod.'))


def inlaid_cards(g, f):
    examples = {
        # tryWorldBook4/lex3p10, lex3p3 and lex3p8, second paragraphs.
        'This is a сталь копьё. It is инкрустирован хорошего качества овальный зелёный нефрит кабошоны '
        'and обвит полосами овальный микроклин кабошоны.':
            'Это стальное копьё. Инкрустация — овальные кабошоны хорошего качества из зелёного нефрита. '
            'По краю — овальные кабошоны из микроклина.',
        'This is a сталь щит. It is обвит полосами овальный полосатый опал кабошоны.':
            'Это стальной щит. По краю — овальные кабошоны из полосатого опала.',
        'This is a железо копьё. Все ремесленникство высшего качества. '
        'It is инкрустирован огранки «триллион» розовые гранаты and обвит полосами круглый изумруд кабошоны. '
        'Этот предмет угрожает шипами из green glass.':
            'Это железное копьё. Работа безупречна. Инкрустация — розовые гранаты огранки «триллион». '
            'По краю — круглые кабошоны из изумруда. Предмет усажен шипами из зелёного стекла.',
        'This is a steel shield. It is обвит полосами прямоугольный гранит кабошоны.':
            'Это стальной щит. По краю — прямоугольные кабошоны из гранита.',
        'This is an iron crown. It is инкрустирован превосходного качества круглый рубин кабошоны '
        'and обвит полосами подушковидный микроклин кабошоны. Этот предмет угрожает шипами из clear glass.':
            'Это железная корона. Инкрустация — круглые кабошоны превосходного качества из рубина. '
            'По краю — подушковидные кабошоны из микроклина. Предмет усажен шипами из прозрачного стекла.',
        'This is a steel dagger. It is инкрустирован овальный изумруд кабошоны.':
            'Это стальной кинжал. Инкрустация — овальные кабошоны из изумруда.',
    }
    cards(f, examples)
    for src, expected in examples.items():
        assert g[b'item_inlay'](enc(src)) == enc(expected), src
    for incomplete in ('This is a steel dagger. It is инкрустирован UnknownMod.',
                       'This is a steel spear. It is обвит полосами овальный микроклин кабошоны. Created by Urist.',
                       'This is a book called "It is обвит полосами овальный гранит кабошоны.".'):
        assert not g[b'item_inlay'](enc(incomplete)), incomplete
    cards(f, {
        'This is a steel shield. It is made of green glass.':
            'Это стальной щит. Сделано из зелёного стекла.',
        'This is a ring. It is made of copper and clear glass.':
            'Это кольцо. Сделано из меди и прозрачного стекла.',
        'This is a ring. It is made of glass.': 'Это кольцо. Сделано из стекла.',
        'This is a ring. It is decorated with crystal glass.': 'Это кольцо. Предмет украшен хрусталём.',
        'This is a ring. It is decorated with зелёное стекло and gold.':
            'Это кольцо. Предмет украшен зелёным стеклом и золотом.',
        'This is a ring. It is made of gold.': 'Это кольцо. Сделано из золота.',
    })


def shell_materials(g, f):
    cards(f, {
        'This is a луноулитка панцирный кольцо.': 'Это кольцо из раковины луноулитки.',
        'This is a улитка панцирный статуэтка.': 'Это статуэтка из раковины улитки.',
        'This is a прудовая черепаха панцирный корона.': 'Это корона из панциря прудовой черепахи.',
        'This is a луноулитка панцирное кольцо.': 'Это кольцо из раковины луноулитки.',
        'This is a улитка панцирная статуэтка.': 'Это статуэтка из раковины улитки.',
        'These are прудовая черепаха панцирные короны.': 'Это короны из панциря прудовой черепахи.',
        'This is a moon snail shell ring.': 'Это кольцо из раковины луноулитки.',
        'This is a giant snail shell ring.': 'Это кольцо из раковины гигантской улитки.',
        'This is a mussel shell figurine.': 'Это статуэтка из раковины мидии.',
        'This is a nautilus shell figurine.': 'Это статуэтка из раковины наутилуса.',
        'This is a pond turtle shell crown.': 'Это корона из панциря прудовой черепахи.',
        'This is a crab shell ring.': 'Это кольцо из панциря краба.',
        'This is a ring. It is made of oyster shell.': 'Это кольцо. Сделано из раковины устрицы.',
        'This is a book entitled "Луноулитка Зари".': 'Это книга "Луноулитка Зари".',
    })
    events(f, {
        'You take your луноулитка панцирный кольцо and put it in your bag.':
            'Вы берёте своё кольцо из раковины луноулитки и кладёте его в мешок.',
        'She takes her улитка панцирный статуэтка.': 'Она берёт свою статуэтку из раковины улитки.',
        'You take a bag containing a прудовая черепаха панцирный корона.':
            'Вы берёте мешок с короной из панциря прудовой черепахи.',
        'You take your snail shell and put it in your pack.':
            'Вы берёте свою раковину улитки и кладёте её в рюкзак.',
        'You take your pond turtle shell.': 'Вы берёте свой панцирь прудовой черепахи.',
        'You take 5 moon snail shell rings.': 'Вы берёте 5 колец из раковины луноулитки.',
    })
    for raw, label, gender in (
        ('луноулитка панцирный кольцо', 'кольцо из раковины луноулитки', 3),
        ('улитка панцирный статуэтка', 'статуэтка из раковины улитки', 2),
        ('прудовая черепаха панцирный корона', 'корона из панциря прудовой черепахи', 2),
    ):
        for token in ('панцирный', 'shell'):
            source = raw.replace('панцирный', token)
            assert g[b'item_name'](enc(source)) == (enc(label), gender), source
    for raw in ('Луноулитка Зари', 'UnknownMod панцирный кольцо'):
        assert not g[b'item_name'](enc(raw)), raw


def material_sources(f):
    events(f, {
        'You take your овца кость and put it into your pack.':
            'Вы берёте свою кость овцы и кладёте её в рюкзак.',
        'She takes her варан кость and your коза рог.':
            'Она берёт свою кость варана и ваш рог козы.',
        'You take a bag containing овца кость and коза рог.':
            'Вы берёте мешок с костью овцы и рогом козы.',
        'You take your sheep leather.': 'Вы берёте свою кожу овцы.',
    })
    cards(f, {
        'This is a leather backpack. It is made from sheep leather.':
            'Это кожаный рюкзак. Сделано из кожи овцы.',
        'This is a leather backpack. It is made from sheep leather and iron.':
            'Это кожаный рюкзак. Сделано из кожи овцы и железа.',
        'This is a sword. It is made from elk bone.': 'Это меч. Сделано из кости вапити.',
        'This is a pair of silk gloves. They are made from giant cave spider silk.':
            'Это пара шёлковых перчаток. Сделано из шёлка гигантского пещерного паука.',
        'This is a steel dagger. The handle is made from oak.':
            'Это стальной кинжал. Рукоять сделана из дуба.',
        'This is a steel sword. The handle is made from emerald and silver.':
            'Это стальной меч. Рукоять сделана из изумруда и серебра.',
        'This is a bucket. The handle is made from copper.':
            'Это ведро. Ручка сделана из меди.',
        'This is a bucket. Ручка сделана из коза рог.':
            'Это ведро. Ручка сделана из рога козы.',
        'This is a scroll. The rollers are made from silver.':
            'Это свиток. Стержни сделаны из серебра.',
        'This is a scroll. Валки сделаны из овца кость.':
            'Это свиток. Стержни сделаны из кости овцы.',
        'This is a dagger. It is decorated with sheep bone and gold.':
            'Это кинжал. Предмет украшен костью овцы и золотом.',
        'This is a ring. It is decorated with овца кость and медь.':
            'Это кольцо. Предмет украшен костью овцы и медью.',
        'This is a boot. It is made from silk.': 'Это сапог. Сделано из шёлка.',
        'This is a steel dagger. It is made of iron, copper, and steel.':
            'Это стальной кинжал. Сделано из железа, меди и стали.',
        'This is a bucket named "меч". The handle is made from gold.':
            'Это ведро "меч". Ручка сделана из золота.',
        'This is a steel dagger. The handle is made from gabbro.':
            'Это стальной кинжал. Рукоять сделана из габбро.',
        'This is a stone cup. It is made from габбро.':
            'Это каменная чашка. Сделано из габбро.',
        'This is a steel war hammer. The handle is made from wood.':
            'Это стальной боевой молот. Рукоять сделана из древесины.',
    })


def ornaments(f):
    cards(f, {
        'This is a stone cup. It is glazed with ash glaze.':
            'Это каменная чашка. Предмет покрыт зольной глазурью.',
        'This is a ring. It is глазурован tin glaze.':
            'Это кольцо. Предмет покрыт оловянной глазурью.',
        'This is a stone cup. Это глазурован оловянная глазурь.':
            'Это каменная чашка. Предмет покрыт оловянной глазурью.',
        'This is a steel shield. It is encircled with bands of gold and silver.':
            'Это стальной щит. По краю идут полосы из золота и серебра.',
        'This is a steel dagger. This object menaces with spikes of clear glass.':
            'Это стальной кинжал. Выступающие шипы из прозрачного стекла.',
        'This is a steel dagger. Этот предмет угрожает шипами из green glass.':
            'Это стальной кинжал. Выступающие шипы из зелёного стекла.',
        'This is an iron crown. This object is adorned with hanging rings of gold.':
            'Это железная корона. Подвесные кольца из золота.',
        'This is a silver ring. Этот предмет украшен висящими кольцами gold.':
            'Это серебряное кольцо. Подвесные кольца из золота.',
        'This is an iron sword. It is инкрустирован ruby.':
            'Это железный меч. Инкрустация — рубин.',
        'This is an iron sword. It is усеян медь.':
            'Это железный меч. Заклёпки из меди.',
        'This is an iron sword. It is украшен gold.':
            'Это железный меч. Украшения из золота.',
        'This is a steel dagger. It is обвит полосами варан кость.':
            'Это стальной кинжал. По краю идут полосы из кости варана.',
        'This is an iron crown. It is инкрустирован ruby and emerald and обвит полосами silver.':
            'Это железная корона. Инкрустация — рубин и изумруд. По краю идут полосы из серебра.',
        'This is a steel ring. It is decorated with red zircons and rubies.':
            'Это стальное кольцо. Предмет украшен красными цирконами и рубинами.',
        'This is a silver ring. Этот предмет украшен висящими кольцами зелёное стекло.':
            'Это серебряное кольцо. Подвесные кольца из зелёного стекла.',
        'This is a silver ring. Этот предмет украшен золотом.':
            'Это серебряное кольцо. Этот предмет украшен золотом.',
        'This is a steel dagger. It is инкрустирован UnknownMod.':
            'Это стальной кинжал. It is инкрустирован UnknownMod.',
        'This is a book called "It is glazed with ash glaze.".':
            'Это книга "It is glazed with ash glaze.".',
    })


def nested_items(g, f):
    cards(f, {
        'This is a backpack filled with a quiver containing 5 iron arrows.':
            'Это рюкзак с колчаном (5 железных стрел).',
        'This is a leather backpack filled with a pair of wool socks and a quiver containing 5 steel bolts.':
            'Это кожаный рюкзак с парой шерстяных носков и колчаном (5 стальных болтов).',
        'This is a backpack containing a *leather flask* filled with water and a +steel knife+.':
            'Это рюкзак с *кожаной флягой* воды и +стальным ножом+.',
        'This is a leather backpack containing a pair of wool socks. It is already full.':
            'Это кожаный рюкзак с парой шерстяных носков. Он уже полон.',
        'This is a backpack containing a pair of wool socks and a flask filled with water.':
            'Это рюкзак с парой шерстяных носков и флягой воды.',
        'This is a backpack containing a flask filled with water and a pair of wool socks.':
            'Это рюкзак с флягой воды и парой шерстяных носков.',
        'This is a backpack containing a leather flask filled with salt water, a steel pick and a copper axe.':
            'Это рюкзак с кожаной флягой солёной воды, стальной киркой и медным топором.',
        'This is a backpack containing your iron sword and her bucket filled with water.':
            'Это рюкзак с вашим железным мечом и её ведром воды.',
        'This is a backpack containing a pair of boots and a quiver containing 5 iron arrows.':
            'Это рюкзак с парой сапог и колчаном (5 железных стрел).',
        'This is a leather backpack filled with a copper axe and an iron pick.':
            'Это кожаный рюкзак с медным топором и железной киркой.',
        'This is a flask filled with water.': 'Это фляга с водой.',
    })
    events(f, {
        'You take a knife and a leather backpack containing an axe and a pick.':
            'Вы берёте нож и кожаный рюкзак с топором и киркой.',
        'You take your *leather flask* filled with water and put it into your pack.':
            'Вы берёте свою *кожаную флягу* с водой и кладёте её в рюкзак.',
        'You take a copper axe and a flask filled with water.':
            'Вы берёте медный топор и флягу с водой.',
        'You take a flask filled with water and a copper axe.':
            'Вы берёте флягу с водой и медный топор.',
        'You take a backpack containing a leather flask filled with water.':
            'Вы берёте рюкзак с кожаной флягой воды.',
    })
    assert not f('item_desc', 'This is an iron sword containing an iron flask.')
    assert not f('item_desc', 'This is a backpack containing a pair of wool socks and UnknownMod.')
    assert not g[b'supply_text'](enc('backpack containing ' * 8 + 'an iron flask'))


def liquid_lists(f):
    events(f, {
        'You take a leather flask filled with +water+ and your iron pick.':
            'Вы берёте кожаную флягу с +водой+ и свою железную кирку.',
        'You take a leather flask filled with xwaterx and a steel dagger.':
            'Вы берёте кожаную флягу с xводойx и стальной кинжал.',
        'She takes your +flask+ filled with *salt water* and her copper axe.':
            'Она берёт вашу +флягу+ с *солёной водой* и свой медный топор.',
        'He takes his flask containing +fresh water+ and a torch and puts them into his pack.':
            'Он берёт свою флягу с +пресной водой+ и факел и кладёт их в рюкзак.',
        'You take your flask of water and my copper axe.':
            'Вы берёте свою флягу с водой и мой медный топор.',
        'She takes her +flask+ of +water+ and his steel dagger.':
            'Она берёт свою +флягу+ с +водой+ и его стальной кинжал.',
    })
    cards(f, {
        'This is a backpack containing a +leather flask+ filled with +water+.':
            'Это рюкзак с +кожаной флягой+ +воды+.',
        'This is a backpack containing a leather flask of water and a dagger.':
            'Это рюкзак с кожаной флягой воды и кинжалом.',
        'This is a backpack containing a leather flask containing salt water.':
            'Это рюкзак с кожаной флягой солёной воды.',
        'This is a bag containing your bucket of water and a dagger.':
            'Это мешок с вашим ведром воды и кинжалом.',
        'This is a bag containing a +bottle+ of +water+.': 'Это мешок с +бутылкой+ +воды+.',
        'This is a +backpack+ containing a +leather flask+ filled with water and an iron pick.':
            'Это +рюкзак+ с +кожаной флягой+ воды и железной киркой.',
        'This is a +bag+ filled with +water+.': 'Это +мешок+ с +водой+.',
    })


def counted_vessels(g, f):
    events(f, {
        'You take two buckets of water.': 'Вы берёте 2 ведра с водой.',
        'You take two leather backpacks containing iron bolts.':
            'Вы берёте 2 кожаных рюкзака с железными болтами.',
        'You take two bags containing three iron arrows.':
            'Вы берёте 2 мешка с 3 железными стрелами.',
        'You take five leather flasks filled with water.':
            'Вы берёте 5 кожаных фляг с водой.',
        'You take two water skins filled with water and put them into your backpack.':
            'Вы берёте 2 бурдюка с водой и кладёте их в рюкзак.',
        'You take your 3 +buckets+ of salt water and put them on the table.':
            'Вы берёте свои 3 +ведра+ с солёной водой и кладёте их на стол.',
        'You take a bag containing two flasks of water.':
            'Вы берёте мешок с 2 флягами воды.',
        'You take two backpacks containing three flasks of water.':
            'Вы берёте 2 рюкзака с 3 флягами воды.',
        'You take your two leather flasks filled with water and put them into your pack.':
            'Вы берёте свои 2 кожаные фляги с водой и кладёте их в рюкзак.',
        'You take two flasks of water.': 'Вы берёте 2 фляги с водой.',
    })
    cards(f, {
        'These are 2 buckets of water.': 'Это 2 ведра с водой.',
        'This is a backpack containing two leather flasks filled with water.':
            'Это рюкзак с 2 кожаными флягами воды.',
        'This is a backpack containing two flasks of water and five iron arrows.':
            'Это рюкзак с 2 флягами воды и 5 железными стрелами.',
        'This is a backpack containing one bag containing 5 iron arrows.':
            'Это рюкзак с 1 мешком (5 железных стрел).',
        'This is a bag containing 3 +iron flasks+ of water.':
            'Это мешок с 3 +железными флягами+ воды.',
    })
    for source in ('two iron picks of water', '2 unknown bottles of water', '3 buckets of UnknownMod'):
        assert not g[b'gear_phrase'](enc(source), 4), source


def titled_vessels(f):
    events(f, {
        'You take the flask named "Snow" filled with water.':
            'Вы берёте флягу "Snow" с водой.',
        'You take your iron flask called "Water" filled with salt water and put it into your pack.':
            'Вы берёте свою железную флягу "Water" с солёной водой и кладёте её в рюкзак.',
        'You take the bag named "Dry" containing a knife and a glove.':
            'Вы берёте мешок "Dry" с ножом и перчаткой.',
        'You take a +flask+ named "Winter" filled with +water+.':
            'Вы берёте +флягу+ "Winter" с +водой+.',
        'You take a backpack containing a flask named "Winter" filled with water.':
            'Вы берёте рюкзак с флягой "Winter" (вода).',
        'You take two +flasks+ named "Twins" filled with salt water.':
            'Вы берёте 2 +фляги+ "Twins" с солёной водой.',
        'You take her masterful +flask+ named "Ice and Snow" filled with water and give it to him.':
            'Вы берёте её +флягу+ "Ice and Snow" мастерской работы с водой и отдаёте ему.',
        'You take your +backpack+ called "Bird" containing a flask of water and put it on your back.':
            'Вы берёте свой +рюкзак+ "Bird" с флягой воды и закидываете его за спину.',
        'You take the flask named "Cloud" and put it into your pack.':
            'Вы берёте флягу "Cloud" и кладёте её в рюкзак.',
    })
    cards(f, {
        'This is a flask called "Rain" filled with water.': 'Это фляга "Rain" с водой.',
        'This is a masterful flask called "Rain" filled with water created by Urist and Domas.':
            'Это фляга "Rain" мастерской работы с водой. Создатель — Urist and Domas.',
        'This is a box containing a masterful flask named "Blue" filled with salt water.':
            'Это сундук с флягой "Blue" мастерской работы (солёная вода).',
        'This is a +flask+ named "Winter" filled with +water+.': 'Это +фляга+ "Winter" с +водой+.',
        'This is a bag containing two flasks named "Twins" of fresh water.':
            'Это мешок с 2 флягами "Twins" (пресная вода).',
        'This is a backpack containing a flask called "Rain".': 'Это рюкзак с флягой "Rain".',
        'This is a bag containing a well-crafted +leather flask+ of water.':
            'Это мешок с +кожаной флягой+ хорошей работы (вода).',
        'This is a box containing a masterful leather flask of water and my copper axe.':
            'Это сундук с кожаной флягой мастерской работы (вода) и моим медным топором.',
        'This is a bag containing a leather flask called "Blue" filled with +water+ and a dagger.':
            'Это мешок с кожаной флягой "Blue" (+вода+) и кинжалом.',
    })
    assert not f('inventory_report', 'You take an iron sword called "Bucket" filled with water.', False)


def native_carrying(f):
    events(f, {
        'You pull off the apple and put it in your pack.':
            'Вы срываете яблоко и кладёте его в рюкзак.',
        'You pull off the strawberries and put them in your pack.':
            'Вы срываете клубнику и кладёте её в рюкзак.',
        'You pull off the wool sock and put it in your pack.':
            'Вы снимаете шерстяной носок и кладёте его в рюкзак.',
        'You срываете the apple и кладёте в your pack.':
            'Вы срываете яблоко и кладёте в рюкзак.',
        'He picks up the iron flask и кладёт в his pack.':
            'Он подбирает железную флягу и кладёт в рюкзак.',
        'She срывает the pear и кладёт в her backpack.':
            'Она срывает грушу и кладёт в рюкзак.',
        'You pull out the iron arrow from your quiver.': 'Вы вынимаете железную стрелу из колчана.',
        'You pull out your iron dagger with your right hand.':
            'Вы вынимаете правой рукой свой железный кинжал.',
    })
    for raw, expected in {
        'Вы срываете ананас и кладёте в кожаный рюкзак.':
            'Вы срываете ананас и кладёте в кожаный рюкзак.',
        'Вы наполняете железная фляга with застоявшаяся соль вода.':
            'Вы наполняете железную флягу стоячей солёной водой.',
        'Вы достаёте оружие iron sword with your right hand.':
            'Вы извлекаете правой рукой железный меч.',
        'Вы вынимаете the iron bolt from your quiver.': 'Вы вынимаете железный болт из колчана.',
        'Your iron flask уже заполнено.': 'Ваша железная фляга уже полна.',
        'Ваша фляга уже заполнено.': 'Ваша фляга уже полна.',
        'Your leather flask пусто.': 'Ваша кожаная фляга пуста.',
        'Ваше ведро пусто.': 'Ваше ведро пусто.',
    }.items():
        actual = f('inventory_report', raw, False)
        assert actual == expected, (raw, expected, actual)


def picking_crops(f):
    events(f, {
        'You pull off two apples and put them into your bag.':
            'Вы срываете 2 яблока и кладёте их в мешок.',
        'You pull off your two strawberries.': 'Вы срываете свои 2 ягоды клубники.',
        'You pull off your apple and her pear.': 'Вы срываете своё яблоко и её грушу.',
        'You pull off an apple and a pear and put them into your backpack.':
            'Вы срываете яблоко и грушу и кладёте их в рюкзак.',
        'You pull off a +pear+ and put it into your pack.':
            'Вы срываете +грушу+ и кладёте её в рюкзак.',
        'You pull off four +apple leaves+ and put them into your pack.':
            'Вы срываете 4 +листа яблони+ и кладёте их в рюкзак.',
        'You pull off the apple leaves and the oak leaves.':
            'Вы срываете листья яблони и листья дуба.',
        'She pulls off three oranges.': 'Она срывает 3 апельсина.',
        'You pull off the ruby.': 'Вы снимаете рубин.',
        'You pull off the emerald and give it to her.': 'Вы снимаете изумруд и отдаёте ей.',
        'You pull off two apples from the apple tree.': 'Вы срываете 2 яблока с яблони.',
        'You pull off three apples from the tree.': 'Вы срываете 3 яблока с дерева.',
        'You pull off the apple from her apple tree.': 'Вы срываете яблоко с её яблони.',
        'You pull off the blackberries from the blackberry bush.':
            'Вы срываете ежевику с куста.',
        'You pull off an apple from the branch of the apple tree.':
            'Вы срываете яблоко с ветки яблони.',
        'You pull off two rubies.': 'Вы снимаете 2 рубина.',
        'You pull off a leather glove.': 'Вы снимаете кожаную перчатку.',
        'You pull off the +wool socks+ and put them into your bag.':
            'Вы снимаете +шерстяные носки+ и кладёте их в мешок.',
        'You take two apples from your bag.': 'Вы берёте 2 яблока из мешка.',
    })


def heating(g, f):
    events(f, {
        'You heat the iron flask to no effect.': 'Вы греете железную флягу без всякого результата.',
        'You heat the water.': 'Вы греете воду.',
        'You heat the wooden bucket near campfire.': 'Вы греете деревянное ведро возле костра.',
        'She heats her *iron dagger* near fire.': 'Она греет свой *железный кинжал* возле огня.',
    })
    for raw, expected in {
        'Вы греете iron flask без всякого результата.': 'Вы греете железную флягу без всякого результата.',
        'Your iron flask уже достаточно горячо.': 'Ваша железная фляга уже достаточно горяча.',
        'Your steel dagger is hot enough already.': 'Ваш стальной кинжал уже достаточно горяч.',
        'Your leather gloves are hot enough already.': 'Ваши кожаные перчатки уже достаточно горячи.',
        'Your wooden bucket is hot enough already.': 'Ваше деревянное ведро уже достаточно горячо.',
    }.items():
        actual = f('inventory_report', raw, False)
        assert actual == expected, (raw, expected, actual)
    for source, target in {
        'near magma': 'рядом с магмой', 'near lava': 'рядом с лавой',
        'near burning trunk': 'рядом с горящим стволом',
        'near campfire': 'возле костра', 'near fire': 'возле огня',
        'near burning cap': 'рядом с горящей шляпкой гриба',
        'near burning branches': 'рядом с горящими ветвями',
        'near burning twigs': 'рядом с горящими веточками',
        'рядом горящий ствол': 'рядом с горящим стволом',
    }.items():
        expected = 'Нагреть +железную флягу+ ' + target
        for verb in ('Heat', 'Нагреть'):
            raw = f'{verb} +iron flask+ {source}'
            assert dec(g[b'gear_command'](enc(raw)) or b'') == expected, raw
            assert f('inventory_action', raw, '+железная фляга+') == expected, raw
    assert not g[b'gear_command'](enc('Heat UnknownMod near fire'))
    assert not f('inventory_action', 'Heat the iron flask near UnknownMod', 'железная фляга')


def titles_in_reports(g, f):
    cards(f, {
        'This is a book entitled "A «Rare» Story and Ice".': 'Это книга "A «Rare» Story and Ice".',
        'This is a masterful book "Stone «and» Ice" created by Urist and Domas.':
            'Это книга "Stone «and» Ice" мастерской работы. Создатель — Urist and Domas.',
        'This is a book «A "Rare" Story!».': 'Это книга «A "Rare" Story!».',
        'This is a book "Water and Ice". Note: \x031\x03.': 'Это книга "Water and Ice". Note: \x031\x03.',
        'This is a leather backpack. It contains a book "Water and Ice".':
            'Это кожаный рюкзак. Внутри — книга "Water and Ice".',
    })
    events(f, {
        'You read the book «Snow and Ice».': 'Вы читаете книгу «Snow and Ice».',
        'You read the book "Snow and Ice" and she takes it.':
            'Вы читаете книгу "Snow and Ice", и она берёт её.',
        'You take the iron flask named "Snow and Ice" and put it in your pack.':
            'Вы берёте железную флягу "Snow and Ice" и кладёте её в рюкзак.',
        'You read the codex called "Snow and Water".': 'Вы читаете кодекс "Snow and Water".',
        'You read "The Iron and Fire".': 'Вы читаете "The Iron and Fire".',
        'You read the book "A king takes off his crown. A legend".':
            'Вы читаете книгу "A king takes off his crown. A legend".',
        'You take a leather backpack containing a book called "Snow".':
            'Вы берёте кожаный рюкзак с книгой "Snow".',
        'You take the book "You take an iron flask and give it to him".':
            'Вы берёте книгу "You take an iron flask and give it to him".',
    })
    raw = 'Read the book "The Crown and the Throne"'
    assert dec(g[b'gear_command'](enc(raw)) or b'') == 'Прочитать книгу "The Crown and the Throne"'
    assert not f('inventory_report', 'You take UnknownMod called "the iron sword".')


def native_consumables(f):
    examples = {
        'The water is too cold.': 'Вода слишком холодна.',
        'The wooden bucket is too hot.': 'Деревянное ведро слишком горячо.',
        'Your wool socks are too hot.': 'Ваши шерстяные носки слишком горячи.',
        'Your water is too salty.': 'Ваша вода слишком солёная.',
        'Вода слишком солёное.': 'Вода слишком солёная.',
        'The water слишком холодно.': 'Вода слишком холодна.',
        'Ваша фляга слишком холодно.': 'Ваша фляга слишком холодна.',
        'Солёная вода слишком горячо.': 'Солёная вода слишком горяча.',
        'Вы пьёте stagnant water.': 'Вы пьёте стоячую воду.',
        'Вы едите the pear.': 'Вы едите грушу.',
        'Вы выбрасываете железная кирка.': 'Вы выбрасываете железную кирку.',
        'Вы убираете iron flask into the leather backpack.':
            'Вы убираете железную флягу в кожаный рюкзак.',
        'Вы пьёте воду.': 'Вы пьёте воду.',
    }
    for raw, expected in examples.items():
        actual = f('inventory_report', raw, False)
        assert actual == expected, (raw, expected, actual)
    events(f, {
        'You drink the water.': 'Вы выпиваете воду.',
        'You take apples and drinks from your leather backpack.':
            'Вы берёте яблоки и напитки из кожаного рюкзака.',
        'You drink from your leather flask.': 'Вы пьёте из кожаной фляги.',
        'She takes her iron flask and drinks from it.':
            'Она берёт свою железную флягу и пьёт из неё.',
        'He takes his waterskin, drinks from it and puts it in his backpack.':
            'Он берёт свой бурдюк, пьёт из него и кладёт его в рюкзак.',
        'You pour water from your iron flask into his wooden bucket.':
            'Вы переливаете воду из железной фляги в его деревянное ведро.',
        'You put away your iron flask.': 'Вы убираете свою железную флягу.',
        'You take the iron flask and put it away.': 'Вы берёте железную флягу и убираете её.',
        'You pack the iron flask into the leather backpack.':
            'Вы убираете железную флягу в кожаный рюкзак.',
        'He packs the iron flask in his pack.': 'Он убирает железную флягу в рюкзак.',
        'You put the iron flask on the wooden table.':
            'Вы кладёте железную флягу на деревянный стол.',
    })
    assert not f('inventory_report', 'You are too cold.')
    assert not f('inventory_report', 'UnknownMod is too salty.')


def additional_profiles(f):
    examples = {
        'She personally values martial умения, dislikes сотрудничество and values независимость.':
            'She personally values martial prowess, dislikes cooperation and values independence.',
        'She personally ценит романтику and sees working hard as a foolish waste of время.':
            'She personally values romance and sees working hard as a foolish waste of time.',
        'He personally рассматривает стойкость перед лицом невзгод как тупое упрямство и ограниченность.':
            'He personally sees perseverance in the face of adversity as bull-headed and foolish.',
        'She generally finds себя quite hopeful about future.':
            'She generally finds себя quite hopeful about the future.',
        'She finds obligations confining, and she is conflicted by this since she believes in importance of the rule of the law.':
            'She finds obligations confining, and she is conflicted by this since she believes in the importance of the rule of the law.',
        'She is very friendly and always tries to say nice things to others, and she is burdened by this tendency because she dislikes idea of friendship.':
            'She is very friendly and always tries to say nice things to others, and she is burdened by this tendency because she dislikes the idea of friendship.',
    }
    for mixed, source in examples.items():
        expected = f('personality_text', source, -1)
        actual = f('personality_text', mixed, -1)
        assert actual == expected and not re.search('[a-zA-Z]', actual), (mixed, expected, actual)
    print(len(examples), 'additional mixed beliefs and traits')


def eye_materials(g, f):
    # The same words name a real body part in combat. A generic noun
    # match would consume the possessor before the injury parser sees it.
    assert f('combat_text', "The cat's eye is bleeding!") == 'У кошки кровоточит глаз!'
    assert f('combat_text', "You grab the cat's eye with your left hand!") == 'Вы левой рукой хватаете кошку за глаз!'
    cards(f, {
        'This is a тигровый глаз.': 'Это тигровый глаз.',
        'This is a кошачий глаз.': 'Это кошачий глаз.',
        'This is a амулет из тигрового глаза.': 'Это амулет из тигрового глаза.',
        'These are амулеты из тигрового глаза.': 'Это амулеты из тигрового глаза.',
        'This is a stack of 3 тигровый глаз.': 'Здесь 3 тигровых глаза.',
        'This is a stack of 3 амулеты из тигрового глаза.': 'Амулеты из тигрового глаза. В стопке 3 шт.',
    })
    events(f, {
        'You take your амулет из тигрового глаза and put it into your pack.':
            'Вы берёте свой амулет из тигрового глаза и кладёте его в рюкзак.',
        'You take a тигровый глаз and a кошачий глаз.':
            'Вы берёте тигровый глаз и кошачий глаз.',
        'You take your корона из кошачьего глаза.': 'Вы берёте свою корону из кошачьего глаза.',
        'You take your кольца из тигрового глаза.': 'Вы берёте свои кольца из тигрового глаза.',
        'You take a cat eye.': 'Вы берёте глаз кошки.',
        "You take a cat's eye.": 'Вы берёте кошачий глаз.',
        'You take a giant eagle eye.': 'Вы берёте глаз гигантского орла.',
    })
    for head in ('амулеты', 'браслеты', 'серьги', 'скипетры', 'короны', 'статуэтки', 'кольца', 'кружки'):
        for material in ('тигрового глаза', 'кошачьего глаза'):
            name = head + ' из ' + material
            assert dec(g[b'supply_text'](enc(name)) or b'') == name, name
            assert f('inventory_report', 'You take your ' + name + '.') == 'Вы берёте свои ' + name + '.'


def russian_labels(g, f):
    events(f, {
        'You take your самородная медь and put it into your pack.':
            'Вы берёте свою самородную медь и кладёте её в рюкзак.',
        'She takes your гранит and gives it to you.': 'Она берёт ваш гранит и отдаёт вам.',
        'He takes his самородное золото and puts it into his pack.':
            'Он берёт своё самородное золото и кладёт его в рюкзак.',
        'You take your брёвна вишни and put them on the ground.':
            'Вы берёте свои брёвна вишни и кладёте их на землю.',
        'You take your яйца ехидны and put them in the bag.':
            'Вы берёте свои яйца ехидны и кладёте их в мешок.',
        'You take your яд шмеля and your ячменная мука.':
            'Вы берёте свой яд шмеля и свою ячменную муку.',
        'You take your поджелудочные железы динго and her рубцы койота.':
            'Вы берёте свои поджелудочные железы динго и её рубцы койота.',
        'You take your инструмент «утра» из олова.': 'Вы берёте свой инструмент «утра» из олова.',
        'They take their струны из чистого пьютера для «коби».':
            'Они берут свои струны из чистого пьютера для «коби».',
        'You take your вдувные трубки из древесины миндаля для «тавки».':
            'Вы берёте свои вдувные трубки из древесины миндаля для «тавки».',
        'You take the bag containing вдувные трубки из древесины миндаля для «тавки».':
            'Вы берёте мешок с вдувными трубками из древесины миндаля для «тавки».',
        'You take the bag containing поташ and щёлок.':
            'Вы берёте мешок с поташом и щёлоком.',
        'You take your ежевичный краситель and your краситель из скорлупы миндаля.':
            'Вы берёте свой ежевичный краситель и свой краситель из скорлупы миндаля.',
        'He takes your уголь and her песок.': 'Он берёт ваш уголь и её песок.',
    })
    # A name without a known head noun must not acquire an arbitrary gender.
    assert g[b'gear_phrase'](enc('Цабырма'), 4)[1] is None


def catches(g, f):
    events(f, {
        'You take your perch and my squid.': 'Вы берёте своего окуня и моего кальмара.',
        'She takes your prepared perch.': 'Она берёт вашего разделанного окуня.',
        'They take their окуни.': 'Они берут своих окуней.',
        'You take your прудовая черепаха, \x0b and put it into your pack.':
            'Вы берёте свою прудовую черепаху (самец) и кладёте её в рюкзак.',
        'You take your pond turtle, \x0c and my iron pick.':
            'Вы берёте свою прудовую черепаху (самка) и мою железную кирку.',
        'You take your кальмар, \x0c and her прудовая черепаха, \x0b.':
            'Вы берёте своего кальмара (самка) и её прудовую черепаху (самец).',
        'You take your +прудовая черепаха, \x0b+ [3].':
            'Вы берёте свою +прудовую черепаху (самец)+ [3].',
        'You take the bag containing a pond turtle, \x0b and a perch, \x0c.':
            'Вы берёте мешок с прудовой черепахой (самец) и окунем (самка).',
        'You take your leather glove and your iron pick.':
            'Вы берёте свою кожаную перчатку и свою железную кирку.',
    })
    cards(f, {
        'This is a pond turtle, \x0c.': 'Это прудовая черепаха (самка).',
        'This is a stack of 23 squid, \x0b.': 'Кальмар (самец). Здесь 23 порции.',
        'Это прудовая черепаха, \x0b.': 'Это прудовая черепаха (самец).',
        'Это прудовая черепаха (самка).': 'Это прудовая черепаха (самка).',
        'Это пачка 5 карп, \x0b.': 'Карп (самец). Здесь 5 порций.',
    })
    fish = list(g[b'd'][b'gear_fish'].items())
    assert len(fish) == 42
    for key, label in fish:
        for symbol, sex in (('\x0b', 'самец'), ('\x0c', 'самка')):
            for name in (dec(key), dec(label)):
                source = name + ', ' + symbol
                title = dec(label) + ' (' + sex + ')'
                assert f('item_desc', 'This is a ' + source + '.') == 'Это ' + title + '.', name
                target = g[b'gear_phrase'](enc('your ' + source), 4, b'your', True)
                assert target and target[1] and dec(target[0]).startswith('сво'), (name, target)
    print(len(fish), 'species with male and female glyphs, English and Russian')


def unworked_glass(g, f):
    events(f, {
        'You take the bag containing rough green glass and rough crystal glass.':
            'Вы берёте мешок с необработанным зелёным стеклом и необработанным хрусталём.',
        'You take the bag containing грубое прозрачное стекло.':
            'Вы берёте мешок с необработанным прозрачным стеклом.',
        'They take their грубый хрусталь and put it into their pack.':
            'Они берут свой необработанный хрусталь и кладут его в рюкзак.',
        'You take the bag containing a rough ruby.': 'Вы берёте мешок с неогранённым рубином.',
    })
    for raw, expected in (('rough clear glass', 'необработанного прозрачного стекла'),
                          ('грубый хрусталь', 'необработанного хрусталя')):
        assert dec(g[b'gear_phrase'](enc(raw), 2)[0]) == expected, raw


def inventory_help(lua, handlers, frame=None):
    # popup114AW/tipINV_LOOK:26. The popup covers the Done button.
    # All help text, graphics and inventory hotkeys lie outside the repaint.
    if frame:
        w, h, lines = frame
        page = [bytearray(enc(s)) for s in lines]
    else:
        w, h = 192, 67
        page = [bytearray(b' ' * w) for _ in range(h)]
        for x, y, label in ((103, 11, 'Перед вами инвентарь.'), (129, 31, 'Хорошо'),
                            (52, 26, 'Ваш инвентарь'), (76, 26, 'Груз: 78т/100т'),
                            (121, 26, 'Не показывать'), (58, 29, 'a кожаный рюкзак')):
            page[y][x:x + len(label)] = enc(label)
    assert (w, h) in ((192, 67), (160, 66))
    base = w // 2 - 44
    header = next(i for i, row in enumerate(page) if enc('Ваш инвентарь') in row)
    match = re.search(r'Груз: (\d+)т/(\d+)т', dec(bytes(page[header])))
    assert match
    col = match.start()
    original = [row[:] for row in page]
    def text(x, y, n):
        assert 0 <= x <= x + n <= w and 0 <= y < h, (x, y, n)
        return bytes(page[y][x:x + n])
    def paint(x, y, old, new):
        assert (x, y) == (col, header) and old == text(x, y, len(old)), (x, y, old)
        page[y][x:x + len(new)] = new
    mi = lua.eval('{adventure={inventory={open=true,context=0,scroll_position=0,option_current={}}},'
                  'view_sheets={open=false},help={open=true}}')
    expected = [row[:] for row in page]
    fixed = enc(f'Груз: {match[1]} из {match[2]}')
    expected[header][col:col + len(fixed)] = fixed
    for _ in range(2):
        handlers[b'inventory_draw'](mi, None, w, h, text, paint)
        assert page == expected, dec(text(base, header, 81))
    # An unrecognised header or a clipped value cannot be safely repaired.
    for value in ('Другой заголовок', 'Ваш инвентарь           Груз: 78т/10...'):
        page[header] = original[header][:]
        page[header][base:base + len(value)] = enc(value)
        before = page[header][:]
        handlers[b'inventory_draw'](mi, None, w, h, text, paint)
        assert page[header] == before
    print(w, 'inventory burden under help, redraw and clipping OK')


def archived_story_glyphs(f):
    """A plain text snapshot turns glyph 12 into a space, including at the end of a row."""
    root = W / 'screens/story114A2'
    # Never use splitlines()/strip() on the body: both treat glyphs 11 and 12 as whitespace.
    pages = {}
    for line in read(root / 'eventPages.txt').split('\n'):
        if line:
            page, option, _, event, full, short, search = line.split('\t', 6)
            pages[page, option, event] = full, short, search
    expected = {'2412': ('sites65p0', 96, 25), '2444': ('sites40p5', 111, 40)}
    checked = set()
    for line in read(root / 'eventGlyphs.txt').split('\n'):
        if not line:
            continue
        page, option, event, left, top, cells = line.split('\t')
        if event not in expected:
            continue
        raw = bytes.fromhex(cells)
        assert raw.count(b'\x0c') == 1
        assert (page, int(left) + raw.index(12), int(top)) == expected[event]
        full, short, _ = pages[page, option, event]
        shown = dec(raw).replace('\0', ' ').rstrip(' ')
        assert shown[2:] == short and 'сырую прудовую черепаху, \x0c' in short, repr(shown)
        name = re.search('«(сырая прудовая черепаха, \x0c)»', full)[1]
        assert f('inventory_report', 'You take your ' + name + '.', False) == (
            'Вы берёте свою сырую прудовую черепаху (самка).')
        checked.add(event)
    assert checked == expected.keys(), checked
    print('story114A2: two turtle glyphs matched by event, row and column')


def archived_card_edge(lua, g, f):
    """F0140 / N06-270. Reuse the saved pixels and the matching undyed dress description."""
    raw = next(line.split('\t')[2] for line in read(W / 'screens/rerun1/shirtD.txt').splitlines()
               if line.startswith('3\t'))
    result = f('item_desc', raw)
    assert result == 'Это платье из шёлка гигантского пещерного паука. На поверхности капли воды.'
    native = list(g[b'wrap'](enc(raw), 53).values())
    translated = list(g[b'wrap'](enc(result), 53).values())
    assert native[1].endswith(b' It') and len(translated) == 2
    panel, restore = lua.execute(b"""
        local old=ipairs
        local mt={__len=function(t) return t.n end}
        function ipairs(t)
            if getmetatable(t)~=mt then return old(t) end
            return function(a,i) i=i+1 if i<a.n then return i,a[i] end end,t,-1
        end
        return function(id,s,...)
            local rows=setmetatable({n=select('#',...)},mt)
            for i=0,rows.n-1 do rows[i]={value=select(i+1,...)} end
            return {open=true,description_width=54,raw_description=s,scroll_position_description=0,
                    viewing_itid=setmetatable({n=1,[0]=id},mt),description={text=rows}}
        end, function() ipairs=old end
    """)

    def redraw(state, page, expected):
        screen = list(page)

        def text(col, row, size):
            return screen[row][col:col+size]

        def paint(col, row, before, after, *_):
            assert text(col, row, len(before)) == before, (col, row, before)
            after = after.ljust(len(before))
            screen[row] = screen[row][:col] + after + screen[row][col+len(after):]

        for _ in range(2):
            g[b'item_refresh'](state, len(page[0]), len(page), text, paint)
            assert screen == expected, [(y, dec(a[90:164]), dec(b[90:164]))
                                        for y, (a, b) in enumerate(zip(screen, expected)) if a != b]

    count = hits = 0
    try:
        for trial in ('ItemsA114R', 'fortItemsWidePre107A', 'fortItemsWide107B',
                      'fortItemsPre107A', 'fortItems107B'):
            folder = W / 'screens' / trial
            for line in read(folder / 'itemPeople.txt').splitlines():
                fields = line.split('\t')
                tag = fields[0]
                if not tag.startswith('cardd'):
                    continue
                assert (fields[1], fields[2], fields[6]) == ('58', '831', '831')
                header, *rows = read(folder / (tag + '.txt')).split('\n')
                w, h = map(int, header.split()[:3:2])
                x = w - 96
                page = [enc(row).ljust(w) for row in rows[:h]]
                assert [row[x:x+56].rstrip() for row in page[10:12]] == translated
                assert page[11][x+56:x+62] in (b'  It  ', b'      ')
                target = list(page)
                target[11] = page[11][:x+58] + b'  ' + page[11][x+60:]
                hits += int(page != target)
                for lines in (native, translated):
                    redraw(panel(58, enc(raw), *lines), page, target)
                count += 1
        assert (count, hits) == (60, 11), (count, hits)
        # s26 recorded the *actual* raw field, native rows with trailing
        # spaces and the cells after drawing. Preserve their spacing.
        trace = read(W / 'screens/items114CW/itemTail.txt')
        passes = traces = 0
        for line in trace.split('\n'):
            if not line:
                continue
            tag, item, width, desc_width, scroll, n, original, *data = line.split('\t')
            lines = [enc(row) for row in data[:-3]]
            assert len(lines) == int(n) == 3 and scroll == '0' and item == '58'
            width = int(width)
            x = width - 96
            page = [b' ' * width] * 67
            for i, block in enumerate(data[-3:]):
                row = bytes.fromhex(block).replace(b'\0', b' ')
                page[10+i] = (b' ' * (x-2) + row).ljust(width)
            state = panel(58, enc(original), *lines)
            state[b'description_width'] = int(desc_width)
            target = list(page)
            target[11] = page[11][:x+58] + b'  ' + page[11][x+60:]
            redraw(state, page, target)
            traces += 1
            passes += int(page != target)
            if lines[0].startswith(b'This'):
                # The trace samples after rendering. Also simulate the native
                # material row aligned to the recorded end position of "It".
                assert lines[1].endswith(b'.  It '), (tag, lines[1])
                for i, row in enumerate(lines):
                    start = x + 58 - row.index(b'It ') if i == 1 else x
                    page[10+i] = (b' ' * start + row).ljust(width)
                redraw(state, page, target)
        assert (traces, passes) == (105, 11), (traces, passes)
        # A rebuilt native box can be drawn two cells to the left.
        for width, height in ((160, 66), (192, 67)):
            x = width - 96
            for offset in (0, 2):
                page = [b' ' * width] * height
                target = list(page)
                for i, row in enumerate(translated):
                    target[10+i] = (b' ' * x + row).ljust(width)
                for i, row in enumerate(native):
                    if i == 1:
                        row = row[:-2].ljust(58+offset) + b'It'
                    page[10+i] = (b' ' * (x - (offset if i == 1 else 0)) + row).ljust(width)
                redraw(panel(58, enc(raw), *native), page, target)
            for edge in (b'  Item', b'  It?!', b'  it  ', b' *It  ', b' It   ', b'  Id  ', b'  It X'):
                other = list(target)
                other[11] = target[11][:x+56] + edge + target[11][x+62:]
                redraw(panel(58, enc(raw), *translated), other, other)
            for key, value in ((b'open', False), (b'description_width', 53),
                               (b'scroll_position_description', 1), (b'raw_description', b'This is a book.')):
                state = panel(58, enc(raw), *translated)
                state[key] = value
                other = list(target)
                other[11] = target[11][:x+58] + b'It' + target[11][x+60:]
                redraw(state, other, other)
            for y in (10, 11, 12):
                other = list(target)
                other[y] = target[y][:x+58] + b'It' + target[y][x+60:]
                if y == 11:
                    other[10] = b' ' * x + b'Other'.ljust(width-x)
                redraw(panel(58, enc(raw), *translated), other, other)
    finally:
        restore()
    print(count, 'dress frames and', traces, 'memory traces,', hits + passes,
          'isolated It fragments, native and translated boxes at two widths')


def archived_pickups(lua, handlers, trial='Cards1114R'):
    """N06-196. Exercise context 0 with the captured item and menu rows."""
    root = W / 'screens' / trial
    fields = dict(line.split('\t', 1) for line in read(root / 'cardFields2.txt').splitlines() if '\t' in line)
    name = fields['raw_description'].strip().removeprefix('This is a ').removesuffix('.')
    assert name == 'large квадратной бриллиантовой огранки оникс', name
    expected = 'Подобрать крупный оникс кв. бриллиантовой огранки'
    setup = lua.eval(b"""function(raw)
        local prev,api=df,dfhack
        df={item_type={[1]='GEM'},adventure_environment_pick_up_ground_itemst={
            is_instance=function(_,opt) return opt.item~=nil end}}
        dfhack={gui={matchFocusString=function(key,focus) return key==focus end},
                items={getDescription=function(item) return item.label end}}
        local option={open=true,context=0,scroll_position=0,doing_pickup_amount=false,
                      option={[0]={depth=0,item={label=raw,getType=function() return 1 end}}}}
        local state={adventure={option_list=option},view_sheets={open=false},help={open=false}}
        return state,function() df,dfhack=prev,api end
    end""")
    state, restore = setup(enc(name))
    try:
        for stem, menu, y in (('retakeStone', 'gatherStoneChoices', 49), ('gatherGoldChoices', 'gatherGoldChoices', 46)):
            config = dict(line.split('\t', 1) for line in read(root / (menu + 'Menu.txt')).splitlines() if '\t' in line)
            assert config['context'] == '0' and config['scroll_position'] == '0'
            lines = read(root / (stem + '.txt')).split('\n')
            assert lines[0].strip() == '160 x 66  dungeonmode/OptionList'
            old = [enc(row).ljust(160) for row in lines[1:67]]
            target = list(old)
            x = 54
            assert dec(old[y][x-2:x]) == 'a '
            assert dec(old[y][x:x+54]).rstrip() in ('Get ' + name, expected)
            target[y] = old[y][:x] + enc(expected).ljust(54) + old[y][x+54:]
            grid = list(old)
            options = state[b'adventure'][b'option_list'][b'option']
            for idx in range(1, len(read(root / (menu + 'Items.txt')).splitlines())):
                options[idx] = lua.table_from({b'depth': 0})

            def text(col, row, size):
                return grid[row][col:col+size]

            def paint(col, row, before, after):
                assert text(col, row, len(before)) == before
                assert len(after) <= 54
                value = after.ljust(len(before))
                grid[row] = grid[row][:col] + value + grid[row][col+len(value):]

            draw = handlers[b'inventory_ground']
            draw(state, b'dungeonmode/Inventory', 160, 66, text, paint)
            assert grid == old
            for _ in range(2):
                draw(state, b'dungeonmode/OptionList', 160, 66, text, paint)
                assert grid == target, (stem, dec(grid[y][x:x+54]))
    finally:
        restore()
    print(trial, 'two context 0 pickup menus, gem label, hotkey and adjacent tiles')


def archived_inventory(lua, handlers):
    from evidence import Evidence
    for trial in ('tryPopup3', 'tryPopup4', 'popup114AW'):
        t = Evidence(trial)
        for tag in ('tipINV_LOOK', 'repeatINV_LOOK'):
            inventory_help(lua, handlers, t.snap(tag))


def archived_natural_names(g):
    """Compare inventory labels to the workshop dictionary before inflection."""
    raw = read(W / 'build/df-ru/adaptation/names-en.tsv')
    names = {row.split('\t', 1)[0] for row in raw.splitlines() if '\t' in row}
    supply = g[b'gear_phrase']
    natural = g[b'natural_item']
    plain = counted = 0
    for key in sorted(names):
        body = enc(key)
        expected = natural(body)
        if not expected:
            continue
        plain += 1
        actual = supply(body, 1)
        if key in ('ash', 'ashes'):
            assert actual == (enc('зола'), 2)
            assert expected == ((enc('ясень'), 1) if key == 'ash' else (enc('ясени'), 4))
            if key == 'ash':
                continue
        elif key.endswith(' trees') and g[b'd'][b'natural_unit'][body] == enc('дерево'):
            # Explicit plural trees have a different label from the fruit.
            assert actual == g[b'field_plant'](body, False) and actual[1] == 4, (key, actual)
        else:
            assert actual == expected, (key, actual, expected)
        # A mass noun without an explicit unit gets a parenthetical
        # total only in workshop orders. It is not a counted article.
        pair = natural(body, b'2')
        if not pair or not pair[0].startswith(b'2 '):
            continue
        for n in (1, 2, 5, 11, 21, 22):
            digits = enc(str(n))
            label, gender = natural(body, digits)
            actual = supply(digits + b' ' + body, 1)
            wanted = (label, gender if n in (1, 21) else 4)
            assert actual == wanted, (key, n, actual, wanted)
            counted += 1
    assert plain >= 1740 and counted >= 10000
    print(plain, 'natural names,', counted, 'counted labels compared with workshop forms')


def archived_shells(g):
    """Take the base species directly from the game's SHELL declarations."""
    from common import BUILD
    molluscs = {'MOON_SNAIL', 'SNAIL', 'NAUTILUS', 'MUSSEL', 'OYSTER', 'CRETACEOUS_AMMONITE'}
    shells = {}
    for path in (BUILD / 'data/vanilla').glob('vanilla_creatures*/objects/creature*.txt'):
        for raw in read(path).split('[CREATURE:')[1:]:
            if not re.search(r'\[(?:USE_MATERIAL_TEMPLATE|USE_TISSUE_TEMPLATE|TISSUE|MATERIAL|SELECT_MATERIAL):SHELL[\]:]', raw):
                continue
            species = re.search(r'\[NAME:([^:\]]+)', raw)
            if species:
                shells[raw.partition(']')[0]] = species[1]
    assert molluscs <= set(shells) and len(shells) >= 14
    checks = 0
    for code, species in shells.items():
        head = 'раковины' if code in molluscs else 'панциря'
        material = ' из ' + head + ' ' + dec(g[b'gear_case'](enc(species), 2))
        for tag in ('shell', 'панцирный', 'панцирное', 'панцирная', 'панцирные', 'панцирь'):
            for noun, ru, gender in (('кольцо', 'кольцо', 3), ('статуэтка', 'статуэтка', 2),
                                     ('корона', 'корона', 2), ('rings', 'кольца', 4)):
                source = f'{species} {tag} {noun}'
                actual = g[b'item_name'](enc(source))
                assert actual == (enc(ru + material), gender), (code, source, actual)
                checks += 1
    print(checks, 'shell item names from', len(shells), 'species')


def instrument_forms(g):
    """Use the declared part names, including nonstandard English plurals."""
    from common import BUILD
    phrase = g[b'gear_phrase']
    rows = read(BUILD / 'df-ru/adaptation/parts.tsv').splitlines()
    checked = 0
    for row in rows:
        key, one, gen, acc, ins, pre, gender, many, several = row.split('\t')
        plural = {'body': 'bodies', 'bellows': 'bellows', 'plectrum': 'plectra'}.get(key, key + 's')
        for material in ('кожа вомбата', 'iron'):
            tail = (' из кожи вомбата' if material != 'iron' else '') + ' для «бал»'
            for count, group in ((1, 1), (2, 2), (5, 5), (11, 5), (21, 1), (22, 2)):
                if group == 1:
                    metal = ('железный ', 'железную ', 'железное ', 'железные ')[int(gender) - 1]
                    name = acc
                elif group == 2:
                    metal = 'железные ' if gender == '2' else 'железных '
                    name = gen
                    if many.partition(' ')[0].endswith(('ые', 'ие')):
                        mod = (many if gender == '2' else several).partition(' ')[0]
                        name = mod + ' ' + gen.partition(' ')[2]
                else:
                    metal, name = 'железных ', several
                unit = ''
                if gender == '4':
                    unit = {1: 'комплект ', 2: 'комплекта ', 5: 'комплектов '}[group]
                    metal, name = 'железных ', several
                expected = str(count) + ' ' + unit + (metal if material == 'iron' else '') + name + tail
                for alias in (key, plural, one, many):
                    source = f'{count} {material} бал {alias}'
                    result = phrase(enc(source), 4)
                    assert result and dec(result[0]) == expected, (source, expected, result)
                    checked += 1
    assert checked >= 1632
    print(checked, 'counted instrument components from', len(rows), 'definitions')


def archived_items(g, f):
    """Reconstruct visible names and separate glyph tiles, not material IDs."""
    from evidence import Evidence
    from test_adv_ui_gear import data, fish_symbols, read_pages
    labels = None
    for trial in ('playGearFull110S', 'playGearFull110OW'):
        t = Evidence(trial)
        offers = data(t)
        shown = read_pages(t, offers)
        fish_symbols(t, offers, shown)
        assert not t.errors, t.errors[:3]
        current = {key: title for key, (title, _) in shown.items()}
        for tag, k, j, race, sex, coord in t.table('gearMarks'):
            if coord:
                current[int(k), int(j)] += ' ' + chr(int(coord.split(':')[1]))
        if labels is None:
            labels = current
        assert len(current) == 10359 and labels == current
        print(trial, t.stats['screens'], 'catalogue pages,', t.stats['fish_symbols'], 'glyphs')
    phrase = g[b'gear_phrase']
    parts = 0
    for idx, raw in labels.items():
        base = enc(raw)
        nom, gender = phrase(base, 1)
        assert gender in (1, 2, 3, 4), (idx, raw, gender)
        acc, g4 = phrase(base, 4)
        gen, g2 = phrase(base, 2)
        ins, g5 = phrase(base, 5)
        assert gender == g4 == g2 == g5, (idx, raw)
        assert (' для «' in raw) == (' для «' in dec(nom)), (idx, raw, dec(nom))
        if ' для «' in raw:
            assert gender == 4, (idx, raw)
            for case, expected in ((1, gen), (5, ins)):
                result, number = phrase(enc('5 ' + raw), case)
                assert number == 4 and result == b'5 ' + expected, (idx, raw, dec(result), dec(expected))
            parts += 1
        if dec(nom).split(' ')[0] not in ('гуппи', 'таро', 'томатильо', 'габбро'):
            assert nom != ins and nom != gen, (idx, raw, dec(ins), dec(gen))
        own = ('свой', 'свою', 'своё', 'свои')[gender - 1]
        if gender in (1, 4) and acc != nom and acc == gen:
            own = 'своего' if gender == 1 else 'своих'
        pro = ('его', 'её', 'его', 'их')[gender - 1]
        pronoun = 'them' if gender == 4 else 'it'
        source = f'You take your {raw} and put {pronoun} into your pack.'
        expected = f'Вы берёте {own} {dec(acc)} и кладёте {pro} в рюкзак.'
        actual = f('inventory_report', source)
        assert actual == expected, (idx, raw, expected, actual)
    assert parts == 131
    print(len(labels), 'catalogue labels in two-action reports with an owner and', parts, 'instrument components')


def archived_descriptions(g, f):
    """Compare old raw item data, the saved cards and today's rendering."""
    from test_items import clothcorpus
    labels = set()
    for trial in ('rerun1', 'rerunItems2'):
        samples = clothcorpus(trial)
        assert len(samples) == 58
        for stem, index, source, _, _ in samples:
            text = f('item_desc', source)
            assert text and not re.search('[a-zA-Z?]', text), (trial, stem, index, text)
            labels.add(source)
    screens = coins = matched = 0
    for trial in ('tryCards1', 'tryCards2'):
        folder = W / 'screens' / trial
        for i in range(23):
            fields = read(folder / f'cardFields{i}.txt')
            source = next(line.split('\t', 1)[1] for line in fields.split('\n') if line.startswith('raw_description\t'))
            labels.add(source)
            text = f('item_desc', source)
            assert text and not re.search('[a-zA-Z?]', text), (trial, i, source, text)
            width = 53
            lines = [dec(line) for line in g[b'wrap'](enc(text), width).values()]
            assert lines and all(len(enc(line)) <= width for line in lines), (trial, i, lines)
            frame = read(folder / f'cardInv{i}.txt').split('\n')
            assert '/ViewSheets/ITEM' in frame[0]
            screens += 1
            if ' валюта ' in source:
                # The mint module now has a different line layout.
                assert 'Кирарлимул' in text and '30' in text and 'Кирарлимул' in ''.join(frame), (trial, i)
                coins += 1
                continue
            for row, line in enumerate(lines[:6], 11):
                assert line.strip() in frame[row], (trial, i, line, frame[row])
                matched += 1
    assert (len(labels), screens, coins, matched) == (67, 46, 6, 52)
    print(len(labels), 'unique descriptions in 162 records,', matched, 'visible lines and', coins, 'coin cards')


def ranks(f):
    events(f, {
        'The goblin attacks the soldier!': 'Гоблин атакует солдата!',
        'You speak to the soldier.': 'Вы обращаетесь к солдату.',
        'She talks to the wrestler.': 'Она говорит с борцом.',
        'You give the iron spear to the recruit.': 'Вы отдаёте новобранцу железное копьё.',
    })


def container_references(f):
    events(f, {
        'You take the quiver and put your arrows into it.':
            'Вы берёте колчан и кладёте в него свои стрелы.',
        'You open your iron box and she puts her iron pick into it.':
            'Вы открываете свой железный сундук, и она кладёт в него свою железную кирку.',
        'You open the iron chest and take your iron flask out of it.':
            'Вы открываете железный сундук и берёте из него свою железную флягу.',
        'You open your bag and take your iron spear from it.':
            'Вы открываете свой мешок и берёте из него своё железное копьё.',
        'You open your iron boxes and take your arrows from them.':
            'Вы открываете свои железные сундуки и берёте из них свои стрелы.',
        'You take the iron flask, fill it with water and pour water from it into the bucket.':
            'Вы берёте железную флягу, наполняете её водой и переливаете из неё воду в ведро.',
        'You take your iron flask and pour water into it.':
            'Вы берёте свою железную флягу и переливаете воду в неё.',
        'She takes her leather bag and puts your iron spear into it.':
            'Она берёт свой кожаный мешок и кладёт в него ваше железное копьё.',
        'You take your bag and put the iron flask in it.':
            'Вы берёте свой мешок и кладёте в него железную флягу.',
        'You take the table and put an iron pick on it.':
            'Вы берёте стол и кладёте железную кирку на него.',
        'He takes his leather satchel and she puts the key into it.':
            'Он берёт свою кожаную сумку, и она кладёт в неё ключ.',
        'You put the iron flask into it.': 'Вы кладёте туда железную флягу.',
        'You take the iron flask from it.': 'Вы берёте оттуда железную флягу.',
        'You receive the iron flask from them.': 'Вы получаете железную флягу от них.',
        'You take the iron flask from him and give it to her.':
            'Вы берёте железную флягу у него и отдаёте ей.',
    })


def several_people(f):
    events(f, {
        'You take the iron flask and show it to her and him.':
            'Вы берёте железную флягу и показываете ей и ему.',
        'You show her and him the iron flask.':
            'Вы показываете ей и ему железную флягу.',
        'You show your copper axe to the soldier, the wrestler and me.':
            'Вы показываете солдату, борцу и мне свой медный топор.',
        'You give an iron pick and a copper axe to him and her.':
            'Вы отдаёте ему и ей железную кирку и медный топор.',
        'You show an iron flask to him and to me.':
            'Вы показываете ему и мне железную флягу.',
        'You hand the recruit an iron pick.': 'Вы передаёте новобранцу железную кирку.',
        'She shows the wrestler her copper axe.': 'Она показывает борцу свой медный топор.',
        'You give the soldier your iron spear.': 'Вы отдаёте солдату своё железное копьё.',
        'You take the iron flask from him and her.':
            'Вы берёте железную флягу у него и у неё.',
        'You receive the iron axe and the iron pick from him and her.':
            'Вы получаете железный топор и железную кирку от него и от неё.',
        'You take a snowball and throw it at everyone.':
            'Вы берёте снежок и бросаете его во всех.',
        'You throw a snowball at him and her.': 'Вы бросаете снежок в него и в неё.',
        'She throws the snowball at me and at everyone.': 'Она бросает снежок в меня и во всех.',
        'You give her the iron pick and the copper axe.':
            'Вы отдаёте ей железную кирку и медный топор.',
        'You take a copper axe from them.': 'Вы берёте медный топор у них.',
    })


def closing_containers(f):
    events(f, {
        'You open the iron chest, put your iron pick into it and close it.':
            'Вы открываете железный сундук, кладёте в него свою железную кирку и закрываете его.',
        'You open the iron chest and take an iron pick out of it and close it.':
            'Вы открываете железный сундук, берёте из него железную кирку и закрываете его.',
        'You put your iron pick into your backpack and close it.':
            'Вы кладёте свою железную кирку в рюкзак и закрываете его.',
        'She puts the iron spear into her satchel and closes it.':
            'Она кладёт железное копьё в сумку и закрывает её.',
        'They open the wooden box and put the iron flask in it and lock it.':
            'Они открывают деревянный сундук, кладут в него железную флягу и запирают его.',
        'You open the iron chest, put your iron pick in it and he closes it.':
            'Вы открываете железный сундук, кладёте в него свою железную кирку, и он закрывает его.',
        'You open your iron chests and put the iron pick into them and close them.':
            'Вы открываете свои железные сундуки, кладёте в них железную кирку и закрываете их.',
        'You put the iron pick into your pack and take it out.':
            'Вы кладёте железную кирку в рюкзак и достаёте её.',
        'You take your iron flask from your pack and give it to the soldier.':
            'Вы берёте свою железную флягу из рюкзака и отдаёте солдату.',
        'You put your book on the table and close it.':
            'Вы кладёте свою книгу на стол и закрываете её.',
    })


def partitive_items(f):
    events(f, {
        'You take one of your arrows and put it into your quiver.':
            'Вы берёте одну из своих стрел и кладёте её в колчан.',
        'You take one of her iron picks.': 'Вы берёте одну из её железных кирок.',
        'She takes one of your iron spears and hands it to him.':
            'Она берёт одно из ваших железных копий и передаёт ему.',
        'You take two of his iron picks and give them to her.':
            'Вы берёте две из его железных кирок и отдаёте их ей.',
        'You take 2 of your leather boots.': 'Вы берёте 2 из своих кожаных сапог.',
        'You take one of your pairs of leather boots.':
            'Вы берёте одну из своих пар кожаных сапог.',
        'You take both of your leather gloves and put them on.':
            'Вы берёте обе свои кожаные перчатки и надеваете их.',
        'You take one of your leather gloves and put it on your hand.':
            'Вы берёте одну из своих кожаных перчаток и надеваете её на руку.',
        'You take both your leather gloves and put them on.':
            'Вы берёте обе свои кожаные перчатки и надеваете их.',
        'You take all of your arrows and put them into your quiver.':
            'Вы берёте все свои стрелы и кладёте их в колчан.',
        'You take all your arrows.': 'Вы берёте все свои стрелы.',
        'You take all of her silver coins.': 'Вы берёте все её серебряные монеты.',
        'You take one of your daggers from his chest and give it to her.':
            'Вы берёте из его сундука один из своих кинжалов и отдаёте ей.',
        'You take the iron flask from one of the chests.':
            'Вы берёте железную флягу из одного из сундуков.',
        'You give one of the leather gloves to her.':
            'Вы отдаёте ей одну из кожаных перчаток.',
        'You take one of the iron picks and put it into her bag.':
            'Вы берёте одну из железных кирок и кладёте в её мешок.',
        'You take one of her +iron picks+ and he gives it to you.':
            'Вы берёте одну из её +железных кирок+, и он отдаёт её вам.',
        'She takes both of your iron spears and hands them to you.':
            'Она берёт оба ваших железных копья и передаёт их вам.',
        'You take both of his oak shields.': 'Вы берёте оба его щита из дуба.',
        'You take both of your pairs of silk gloves.':
            'Вы берёте обе свои пары шёлковых перчаток.',
        'You take one of her iron flasks and one of his iron keys.':
            'Вы берёте одну из её железных фляг и один из его железных ключей.',
        'You open your iron chests with one of her copper keys.':
            'Вы открываете свои железные сундуки одним из её медных ключей.',
        'You open both of your iron chests with both of her copper keys.':
            'Вы открываете оба своих железных сундука обоими её медными ключами.',
        'You take a bag containing two of her iron picks.':
            'Вы берёте мешок с двумя из её железных кирок.',
        'You take a bag containing all of her iron picks.':
            'Вы берёте мешок со всеми её железными кирками.',
        'You take a bag containing both of her iron picks.':
            'Вы берёте мешок с обеими её железными кирками.',
        'You take the leather gloves from both of your chests.':
            'Вы берёте кожаные перчатки из обоих своих сундуков.',
        'You put a key into one of his bags.': 'Вы кладёте ключ в один из его мешков.',
        'You take one of their steel swords.': 'Вы берёте один из их стальных мечей.',
        'You take three of my steel bolts.': 'Вы берёте три из моих стальных болтов.',
        'You take four of his iron crossbows.': 'Вы берёте четыре из его железных арбалетов.',
        'You take 12 of her arrows and put them into your quiver.':
            'Вы берёте 12 из её стрел и кладёте их в колчан.',
        'You take your iron picks and your iron spears.':
            'Вы берёте свои железные кирки и свои железные копья.',
        'You take her 2 arrows and put them into your quiver.':
            'Вы берёте её 2 стрелы и кладёте их в колчан.',
        'You take her silver coins.': 'Вы берёте её серебряные монеты.',
        'You take all the silver coins.': 'Вы берёте все серебряные монеты.',
        'You take both of your silver coins.': 'Вы берёте обе свои серебряные монеты.',
        'You take your 2 gold coins.': 'Вы берёте свои 2 золотые монеты.',
        'You take both steel swords.': 'Вы берёте оба стальных меча.',
        'You take both of your own iron daggers.': 'Вы берёте оба собственных железных кинжала.',
        'You take both of his own iron daggers.': 'Вы берёте оба его собственных железных кинжала.',
        'You take Кирарлимул 30 серебро монеты.':
            'Вы берёте серебряные монеты (Кирарлимул, 30).',
        'You take Кирарлимул серебряные монеты.':
            'Вы берёте серебряные монеты (Кирарлимул).',
        'You take all of the Кирарлимул 30 серебро монеты.':
            'Вы берёте все серебряные монеты (Кирарлимул, 30).',
    })
    for raw in ('one of the unknowns', 'one of the iron pick', 'one of his water',
                'both of his water', 'one of them', 'all of them', 'one of his'):
        source = 'You take ' + raw + '.'
        assert f('inventory_report', source, False) is None, source


def chosen_members(f):
    events(f, {
        'You take one of your 2 arrows.': 'Вы берёте одну из своих 2 стрел.',
        'You take one of the 21 iron picks and put it into your bag.':
            'Вы берёте одну из 21 железной кирки и кладёте её в мешок.',
        'You take one of her pairs of silk gloves and put them on.':
            'Вы берёте одну из её пар шёлковых перчаток и надеваете их.',
        'You take one of the 2 pairs of leather boots.':
            'Вы берёте одну из 2 пар кожаных сапог.',
        'You take one of her 3 silver coins and give it to him.':
            'Вы берёте одну из её 3 серебряных монет и отдаёте ему.',
        'You take one of the Кирарлимул 30 серебро монеты and show it to him.':
            'Вы берёте одну из серебряных монет (Кирарлимул, 30) и показываете ему.',
        'You take both of the Кирарлимул 30 серебро монеты and show them to him.':
            'Вы берёте обе серебряные монеты (Кирарлимул, 30) и показываете их ему.',
        'You take two of his 5 arrows and give them to her.':
            'Вы берёте две из его 5 стрел и отдаёте их ей.',
        'You take one of the iron picks [5].': 'Вы берёте одну из железных кирок [5].',
        'You take a pair of iron gauntlets and put one of them on.':
            'Вы берёте пару железных латных рукавиц и надеваете одну из них.',
        'You take two iron flasks and fill one of them with water.':
            'Вы берёте 2 железные фляги и наполняете одну из них водой.',
        'You take your iron picks and hand one to her.':
            'Вы берёте свои железные кирки и передаёте ей одну.',
        'You take three of my iron daggers and give one to him.':
            'Вы берёте три из моих железных кинжалов и отдаёте ему один.',
        'You take a pair of leather boots and put one on your left foot.':
            'Вы берёте пару кожаных сапог и надеваете один на левую ногу.',
        'You take two iron rings and put one of them into your bag.':
            'Вы берёте 2 железных кольца и кладёте одно из них в мешок.',
        'You take two iron flasks, fill one with water and put it into your bag.':
            'Вы берёте 2 железные фляги, наполняете одну водой и кладёте её в мешок.',
        'You take a stack of 3 iron arrows and hand one to him.':
            'Вы берёте железные стрелы [3] и передаёте ему одну.',
        'You take 21 iron picks and give one of them to her.':
            'Вы берёте 21 железную кирку и отдаёте ей одну из них.',
        'You take 2 pairs of leather boots and give one of them to her.':
            'Вы берёте 2 пары кожаных сапог и отдаёте ей одну из них.',
        'You take a pair of silk gloves and put both of them on.':
            'Вы берёте пару шёлковых перчаток и надеваете обе.',
        'You take your arrows and put all of them into your quiver.':
            'Вы берёте свои стрелы и кладёте их все в колчан.',
        'You take three iron daggers and give two of them to him.':
            'Вы берёте 3 железных кинжала и отдаёте ему два из них.',
        'You take all of her +iron picks+ and give one of them to him.':
            'Вы берёте все её +железные кирки+ и отдаёте ему одну из них.',
        'You take one of his iron picks and he takes the other one.':
            'Вы берёте одну из его железных кирок, а он берёт другую.',
        'You take a pair of leather gloves, put one on your left hand and put the other on your right hand.':
            'Вы берёте пару кожаных перчаток, надеваете одну на левую руку и надеваете другую на правую руку.',
        'You take two iron spears and she hands one of them to you.':
            'Вы берёте 2 железных копья, и она передаёт вам одно из них.',
        'You take her iron pick and she takes another one.':
            'Вы берёте её железную кирку, а она берёт другую.',
        'You take an iron flask, take another one and fill it with water.':
            'Вы берёте железную флягу, берёте ещё одну и наполняете её водой.',
        'You take your own iron dagger and she takes one of hers.':
            'Вы берёте собственный железный кинжал, а она берёт один из своих.',
        'You take your iron ring and he takes one of yours.':
            'Вы берёте своё железное кольцо, а он берёт одно из ваших.',
        'You take your iron pick and he takes one of hers.':
            'Вы берёте свою железную кирку, а он берёт одну из её кирок.',
        'You take a pair of silk gloves and put them on.':
            'Вы берёте пару шёлковых перчаток и надеваете их.',
        'You take a stack of 3 iron arrows and put them into your quiver.':
            'Вы берёте железные стрелы [3] и кладёте их в колчан.',
        'You take a +leather glove+ and put it on your left hand.':
            'Вы берёте +кожаную перчатку+ и надеваете её на левую руку.',
        'You take 2 gold rings.': 'Вы берёте 2 золотых кольца.',
        'You take 3 silver rings.': 'Вы берёте 3 серебряных кольца.',
        'You take 4 steel rings.': 'Вы берёте 4 стальных кольца.',
        'You take 22 copper rings.': 'Вы берёте 22 медных кольца.',
    })
    for src in ('You take one.', 'You take one of them.', 'You take the other.',
                'You take two of the 1 iron pick.', 'You take one of the 1 iron pick.',
                'You take a ring and put one of them into your bag.',
                'You take a dagger and a spear and hand one of them to him.',
                'You take water and hand one to her.',
                'You take a flask and give two of them to him.'):
        assert f('inventory_report', src, False) is None, src


def pewter_and_rings(f):
    cards(f, {
        'This is a fine pewter ring.': 'Это кольцо из пьютера высшего сорта.',
        'This is a fine pewter ring created by Urist.':
            'Это кольцо из пьютера высшего сорта. Создатель — Urist.',
        'This is a fine pewter ring named "Mary".': 'Это кольцо из пьютера высшего сорта "Mary".',
        'This is a fine pewter coin.': 'Это монета из пьютера высшего сорта.',
        'This is a fine pewter bar.': 'Это слиток из пьютера высшего сорта.',
        'This is a fine pewter spear.': 'Это копьё из пьютера высшего сорта.',
        'This is a fine pewter flask.': 'Это фляга из пьютера высшего сорта.',
        'This is a fine pewter wedding ring.': 'Это обручальное кольцо из пьютера высшего сорта.',
        'This is a fine pewter.': 'Это пьютер высшего сорта.',
        'This is a finely-crafted fine pewter ring.': 'Это кольцо из пьютера высшего сорта тонкой работы.',
        'This is a fine silver ring named "Fine Pewter".': 'Это серебряное кольцо "Fine Pewter" тонкой работы.',
        'This is a stack of 3 fine pewter rings.': 'Кольца из пьютера высшего сорта. В стопке 3 шт.',
        'These are fine pewter rings.': 'Это кольца из пьютера высшего сорта.',
        'This is a lay pewter ring.': 'Это кольцо из пьютера низшего сорта.',
        'This is a trifle pewter ring.': 'Это кольцо из пьютера среднего сорта.',
    })
    events(f, {
        'You take one of her fine pewter rings.': 'Вы берёте одно из её колец из пьютера высшего сорта.',
        'You take both fine pewter rings.': 'Вы берёте оба кольца из пьютера высшего сорта.',
        'You take 2 fine pewter rings.': 'Вы берёте 2 кольца из пьютера высшего сорта.',
        'You take 5 fine pewter flasks and fill one with water.':
            'Вы берёте 5 фляг из пьютера высшего сорта и наполняете одну водой.',
        'You take 12 +fine pewter bolts+.': 'Вы берёте 12 +болтов из пьютера высшего сорта+.',
        'You take 2 wedding rings.': 'Вы берёте 2 обручальных кольца.',
        'You take 3 wedding rings.': 'Вы берёте 3 обручальных кольца.',
        'You take 22 wedding rings.': 'Вы берёте 22 обручальных кольца.',
        'You take one of her wedding rings and show it to him.':
            'Вы берёте одно из её обручальных колец и показываете ему.',
        'You take 2 gold wedding rings.': 'Вы берёте 2 золотых обручальных кольца.',
        'You take a fine silver ring.': 'Вы берёте серебряное кольцо тонкой работы.',
        'You take a fine pewter flask and fill it with water.':
            'Вы берёте флягу из пьютера высшего сорта и наполняете её водой.',
    })


def storage_names(f):
    events(f, {
        'You take your бочка для жмыха and put it into your wagon.':
            'Вы берёте свою бочку для жмыха и кладёте её в повозку.',
        'You take your бочка для готовой еды and put it on the ground.':
            'Вы берёте свою бочку для готовой еды и кладёте её на землю.',
        'You take one of your бочки для жмыха.': 'Вы берёте одну из своих бочек для жмыха.',
        'You take one of your ящики для ткани.': 'Вы берёте один из своих ящиков для ткани.',
        'You take one of her ящики для изделий.': 'Вы берёте один из её ящиков для изделий.',
        'You take one of his ящики для самоцветов.': 'Вы берёте один из его ящиков для самоцветов.',
        'You take one of her бочки для готовой еды.': 'Вы берёте одну из её бочек для готовой еды.',
        'You take one of her бурдонные трубки.': 'Вы берёте одну из её бурдонных трубок.',
        'You take your бурдонная трубка and put it into your bag.':
            'Вы берёте свою бурдонную трубку и кладёте её в мешок.',
        'You take his ящик для изделий and put it on the ground.':
            'Вы берёте его ящик для изделий и кладёте его на землю.',
        'You take an iron key from your ящик для самоцветов and put it into her ящик для ткани.':
            'Вы берёте железный ключ из ящика для самоцветов и кладёте его в её ящик для ткани.',
        'You take a silver ring from her ящик для изделий.':
            'Вы берёте серебряное кольцо из её ящика для изделий.',
        'You take a gem bin containing a silver ring and put it on the ground.':
            'Вы берёте ящик для самоцветов с серебряным кольцом и кладёте его на землю.',
        'You take a wooden prepared food barrel containing three iron flasks.':
            'Вы берёте деревянную бочку для готовой еды с 3 железными флягами.',
        'You take a wooden bin containing 2 apples.': 'Вы берёте деревянный ящик с 2 яблоками.',
        'You take a bin containing a pair of silk gloves.': 'Вы берёте ящик с парой шёлковых перчаток.',
        'You take your cloth bin containing her leather boots and his silk gloves.':
            'Вы берёте свой ящик для ткани с её кожаными сапогами и его шёлковыми перчатками.',
        'She takes your bin containing an iron pick and puts it into her wagon.':
            'Она берёт ваш ящик с железной киркой и кладёт его в повозку.',
        'You take a bin containing a bag containing two iron rings.':
            'Вы берёте ящик с мешком (2 железных кольца).',
        'You take a bin containing an iron axe and a pair of leather boots.':
            'Вы берёте ящик с железным топором и парой кожаных сапог.',
        'You take two of his gem bins.': 'Вы берёте два из его ящиков для самоцветов.',
        'You take your steel gem bin and put it on the ground.':
            'Вы берёте свой стальной ящик для самоцветов и кладёте его на землю.',
        'You take your drone pipe and put it into your bag.':
            'Вы берёте свою бурдонную трубку и кладёте её в мешок.',
        'You take two steel finished goods bins.': 'Вы берёте 2 стальных ящика для изделий.',
        'You open one of your wooden gem bins.': 'Вы открываете один из своих деревянных ящиков для самоцветов.',
        'You take a wooden barrel containing 2 apples.': 'Вы берёте деревянную бочку с 2 яблоками.',
    })
    for name in ('a drone pipe', 'a key', 'a steel dagger', 'UnknownMod'):
        source = 'You take ' + name + ' containing a silver ring.'
        assert f('inventory_report', source, False) is None, source


def shared_parts(g, f):
    # N01-391 / N01-1202. Check the shared entry points directly. Combat
    # already has shims for both raw forms, which can hide a regression.
    traps = (
        ('гигантский', 'лезвие топора', 'гигантским', 'лезвием топора', 'железным'),
        ('гигантский', 'лезвия топора', 'гигантскими', 'лезвиями топора', 'железными'),
        ('огромный', 'штопор', 'огромным', 'штопором', 'железным'),
        ('огромный', 'штопоры', 'огромными', 'штопорами', 'железными'),
        ('шипастый', 'шар', 'шипастым', 'шаром', 'железным'),
        ('шипастый', 'шары', 'шипастыми', 'шарами', 'железными'),
        ('большой зубчатый', 'диск', 'большим зубчатым', 'диском', 'железным'),
        ('большой зубчатый', 'диски', 'большими зубчатыми', 'дисками', 'железными'),
        ('грозный', 'шип', 'грозным', 'шипом', 'железным'),
        ('грозный', 'шипы', 'грозными', 'шипами', 'железными'),
    )
    for style, name, adj, noun, metal in traps:
        for raw, expected in ((f'железо {style} {name}', f'{metal} {adj} {noun}'),
                              (f'{style} железо {name}', f'{adj} {metal} {noun}')):
            for mark in ('', '+'):
                src = mark + raw + mark
                label = dec(g[b'gear_phrase'](enc(src), 5)[0])
                assert label == mark + expected + mark, (src, label, expected)
                for case in range(1, 7):
                    gear = g[b'gear_phrase'](enc(src), case)
                    assert gear == g[b'combat_gear'](enc(src), case), (src, case)
    labels = [('ступни', w) for w in ('', 'передние', 'задние', 'первые', 'вторые', 'третьи', 'четвёртые', 'пятые')]
    labels.extend([('копыта', ''), ('копыта', 'передние'), ('копыта', 'задние'), ('клыки', '')])
    for side in ('левые', 'правые'):
        for part, where in labels:
            words = [side] + ([where] if where else []) + [part]
            label = ' '.join(words)
            for case in range(1, 7):
                expected = ' '.join(dec(g[b'inflect'](enc(w), case)) for w in words)
                for key in (b'inflect', b'gear_case'):
                    actual = dec(g[key](enc(label), case))
                    assert actual == expected, (key, label, case, actual, expected)
    assert dec(g[b'inflect'](enc('правые передние ступни'), 5)) == 'правыми передними ступнями'
    assert dec(g[b'inflect'](enc('левые ступни'), 2)) == 'левых ступней'
    assert dec(g[b'inflect'](enc('левые ступни'), 4)) == 'левые ступни'
    assert dec(g[b'inflect'](enc('левые передние копыта'), 5)) == 'левыми передними копытами'
    assert dec(g[b'inflect'](enc('правые задние копыта'), 2)) == 'правых задних копыт'
    assert dec(g[b'inflect'](enc('правые клыки'), 5)) == 'правыми клыками'
    assert dec(g[b'inflect'](enc('левые клыки'), 4)) == 'левые клыки'
    events(f, {
        'You take your железо большой зубчатый диск and put it into your bag.':
            'Вы берёте свой железный большой зубчатый диск и кладёте его в мешок.',
        'She takes your +гигантский железо лезвие топора+ and hands it to him.':
            'Она берёт ваше +гигантское железное лезвие топора+ и передаёт ему.',
        'You take her железо шипастый шары and put them into your bag.':
            'Вы берёте её железные шипастые шары и кладёте их в мешок.',
        'You take a bag containing a медь грозный шип.':
            'Вы берёте мешок с медным грозным шипом.',
    })
    print('20 native trap labels with and without marks and 24 feet, hoof and fang labels in six cases')


def group_agreement(g, f):
    # Probe the same item before and after the journal reads its own
    # output. Some noun pairs in the grammar are places rather than gear.
    covered = 0
    for singular, plural in g[b'item_plurals'].items():
        if not plural:
            continue
        for material in ('', 'железные '):
            noun = material + dec(plural)
            unit = g[b'stack_item'](enc(noun), b'1')
            if not unit:
                continue
            assert isinstance(unit, tuple) and unit[1] in (1, 2, 3), (singular, unit)
            form, gender = g[b'gear_phrase'](enc(noun), 1)
            assert gender == 4, (noun, form, gender)
            genitive = dec(g[b'gear_phrase'](enc(noun), 2)[0])
            first = ('один', 'одну', 'одно')[unit[1] - 1]
            pronoun = 'её' if unit[1] == 2 else 'его'
            source = f'You take one of your {noun} and put it into your bag.'
            expected = f'Вы берёте {first} из своих {genitive} и кладёте {pronoun} в мешок.'
            actual = f('inventory_report', source, False)
            assert actual == expected, (source, expected, actual)
            for raw in ('one of your', 'both of your', 'all of your', '2', '3', '21', '22'):
                source = f'You take {raw} {noun}.'
                report = f('inventory_report', source, False)
                assert report and not re.search('[a-zA-Z]', report), (source, report)
                again = f('inventory_report', report, False)
                assert not again or again == report, (source, report, again)
            covered += 1
    assert covered >= 501, covered
    materials = {dec(k) for k in g[b'd'][b'gear_solid'].keys()}
    materials.update(('wedding', 'gold wedding', 'crystal glass', 'clear glass', 'green glass'))
    for material in sorted(materials):
        source = f'You take 2 {material} rings.'
        report = f('inventory_report', source, False)
        assert report and '2 ' in report and 'кольца' in report and 'для «' not in report, (source, report)
        again = f('inventory_report', report, False)
        assert not again or again == report, (source, report, again)
    print(covered, 'plural labels, seven quantities and a transfer,', len(materials), 'ring labels')


def intervening_actions(f):
    events(f, {
        'You take an iron flask from a chest and close it.':
            'Вы берёте железную флягу из сундука и закрываете его.',
        'You take the iron flask out of the iron box and she locks it with her key.':
            'Вы берёте железную флягу из железного сундука, и она запирает его ключом.',
        'She takes her iron pick from a wooden box and he closes it.':
            'Она берёт свою железную кирку из деревянного сундука, и он закрывает его.',
        'You take your keys from the bag and close it.':
            'Вы берёте свои ключи из мешка и закрываете его.',
        'You take a book from the iron boxes and close it.':
            'Вы берёте книгу из железных сундуков и закрываете её.',
        'You take a book from the iron boxes and close them.':
            'Вы берёте книгу из железных сундуков и закрываете их.',
        'You put an iron pick into your chest and dodge and close it.':
            'Вы кладёте железную кирку в сундук, уклоняетесь и закрываете его.',
        'You take an iron flask from her backpack, talk to her and close it.':
            'Вы берёте железную флягу из её рюкзака, говорите с ней и закрываете его.',
        'You put your iron pick in your backpack and she talks to him and closes it.':
            'Вы кладёте свою железную кирку в рюкзак, и она говорит с ним и закрывает его.',
        'You put an iron flask into your chest and look at him and close it.':
            'Вы кладёте железную флягу в сундук, смотрите на него и закрываете его.',
        'You put the iron flask in your bag, take it out and close it.':
            'Вы кладёте железную флягу в мешок, достаёте её и закрываете его.',
        'You take your iron flask from the chest, close it and drink from it.':
            'Вы берёте свою железную флягу из сундука, закрываете его и пьёте из неё.',
        'You open the chest, take an iron flask from it, close it and drink from it.':
            'Вы открываете сундук, берёте из него железную флягу, закрываете его и пьёте из неё.',
        'You put the iron flask into the bag and take it from it and close it.':
            'Вы кладёте железную флягу в мешок, берёте её оттуда и закрываете его.',
        'You put your iron pick into your satchel and take it out of it.':
            'Вы кладёте свою железную кирку в сумку и достаёте её оттуда.',
        'You put your arrows into your quiver and take them from it.':
            'Вы кладёте свои стрелы в колчан и берёте их оттуда.',
        'You put your iron flask in your pack and she takes it out of it.':
            'Вы кладёте свою железную флягу в рюкзак, и она достаёт её оттуда.',
        'You put an iron flask in your pack and he takes it from it and shows it to her.':
            'Вы кладёте железную флягу в рюкзак, и он берёт её оттуда и показывает ей.',
        'You take the gloves from your satchel and close it, then she puts them on.':
            'Вы берёте перчатки из сумки и закрываете её, затем она надевает их.',
        'You take an iron flask, talk to him and give it to her.':
            'Вы берёте железную флягу, говорите с ним и отдаёте ей флягу.',
        'You take your iron flask, run north and hand it to him.':
            'Вы берёте свою железную флягу, бежите на север и передаёте её ему.',
        'You take your iron flask, approach the farmer and show it to her.':
            'Вы берёте свою железную флягу, подходите к фермеру и показываете ей флягу.',
        'You take the iron flask and she looks at it and hands it to him.':
            'Вы берёте железную флягу, и она смотрит на неё и передаёт её ему.',
        'You take an iron flask from the chest and give it to him.':
            'Вы берёте железную флягу из сундука и отдаёте ему.',
        'You put the iron flask into your bag, take a book and close it.':
            'Вы кладёте железную флягу в мешок, берёте книгу и закрываете её.',
    })


def repeated_targets(f):
    events(f, {
        'You take an iron flask, talk to them and take a key from them.':
            'Вы берёте железную флягу, говорите с ними и берёте ключ у них.',
        'You take your iron pick and take a copper axe from them.':
            'Вы берёте свою железную кирку и берёте медный топор у них.',
        'You open your backpack, take the iron flask from it and take the key from it.':
            'Вы открываете свой рюкзак, берёте из него железную флягу и берёте из него ключ.',
        'You open your backpack, put your iron flask into it and put the key into it.':
            'Вы открываете свой рюкзак, кладёте в него свою железную флягу и кладёте в него ключ.',
        'You open your satchel and put a key into it, then she puts a book into it.':
            'Вы открываете свою сумку и кладёте в неё ключ, затем она кладёт в неё книгу.',
        'You open your iron chests and put the iron pick into them and take a key from them.':
            'Вы открываете свои железные сундуки, кладёте в них железную кирку и берёте из них ключ.',
        'You take the pair of boots from the chest and put them on, then close it.':
            'Вы берёте пару сапог из сундука и надеваете их, затем закрываете его.',
        'You take your iron helm from the satchel and put it on, then close it.':
            'Вы берёте свой железный шлем из сумки и надеваете его, затем закрываете её.',
        'You show your copper axe to the farmer, talk to him and hand it to him.':
            'Вы показываете фермеру свой медный топор, говорите с ним и передаёте ему топор.',
        'You take the gloves and they give them to them.':
            'Вы берёте перчатки, и они отдают им перчатки.',
        'You take a key and she shows it to him, then gives it to you.':
            'Вы берёте ключ, и она показывает ему ключ, затем отдаёт вам.',
        'You take your +iron flask+ and he gives it to her.':
            'Вы берёте свою +железную флягу+, и он отдаёт ей флягу.',
        'You take the iron flask and she gives it to him.':
            'Вы берёте железную флягу, и она отдаёт её ему.',
        'You take a key and she shows it to her.':
            'Вы берёте ключ, и она показывает его ей.',
    })


def distributed_items(f):
    events(f, {
        'You give an iron flask to him and a copper axe to her.':
            'Вы отдаёте ему железную флягу, а ей — медный топор.',
        'You give him a key and her an iron flask.':
            'Вы отдаёте ему ключ, а ей — железную флягу.',
        'She gives the key to him and the iron flask to you.':
            'Она отдаёт ему ключ, а вам — железную флягу.',
        'You show him the iron pick and her the copper axe.':
            'Вы показываете ему железную кирку, а ей — медный топор.',
        'You show your copper axe to the soldier and a +steel key+ to her.':
            'Вы показываете солдату свой медный топор, а ей — +стальной ключ+.',
        'You give your iron pick and the copper axe to him and the key to her.':
            'Вы отдаёте ему свою железную кирку и медный топор, а ей — ключ.',
        'You give the key to her and him and the iron pick to the soldier.':
            'Вы отдаёте ей и ему ключ, а солдату — железную кирку.',
        'You give a key to him, an iron pick to her and a copper axe to me.':
            'Вы отдаёте ему ключ, ей — железную кирку, а мне — медный топор.',
        'They give a pair of boots to me and 3 arrows to him.':
            'Они отдают мне пару сапог, а ему — 3 стрелы.',
        'You show the book "Sun and Moon" to him and the key to her.':
            'Вы показываете ему книгу "Sun and Moon", а ей — ключ.',
        'You take the iron flask from him and the key from her.':
            'Вы берёте у него железную флягу, а у неё — ключ.',
        'You take a key from the farmer and a leather bag from the soldier.':
            'Вы берёте у фермера ключ, а у солдата — кожаный мешок.',
        'You receive a key from her and a dagger from him.':
            'Вы получаете от неё ключ, а от него — кинжал.',
        'You take an iron flask from her bag and the key from his chest.':
            'Вы берёте из её мешка железную флягу, а из его сундука — ключ.',
        'You take the key from her and the dagger from him and put them into the backpack.':
            'Вы берёте у неё ключ, а у него — кинжал и кладёте их в рюкзак.',
        'You put the iron flask into the backpack and the arrows into the quiver.':
            'Вы кладёте железную флягу в рюкзак, а стрелы — в колчан.',
        'You put the iron flask and the copper axe into the backpack and the key into the chest.':
            'Вы кладёте железную флягу и медный топор в рюкзак, а ключ — в сундук.',
        'She puts her iron pick in her bag and your key in your backpack.':
            'Она кладёт свою железную кирку в мешок, а ваш ключ — в ваш рюкзак.',
        'You put your coat on the chair and your iron pick on the table.':
            'Вы кладёте свой кафтан на кресло, а свою железную кирку — на стол.',
        'You give him the key and her iron flask.':
            'Вы отдаёте ему ключ и её железную флягу.',
        'You show the key to him and hand her the dagger.':
            'Вы показываете ему ключ и передаёте ей кинжал.',
        'You take his iron flask and her copper axe.':
            'Вы берёте его железную флягу и её медный топор.',
    })
    for source in ('You show the iron flask to the soldier and an unknown relic to the farmer.',
                   'You give a key to him and the iron flask to UnknownMod.',
                   'You take a key from her and the book from House Night and Day.'):
        assert not f('inventory_report', source, False), source


def emphatic_owners(f):
    events(f, {
        'You take your own iron flask.': 'Вы берёте собственную железную флягу.',
        'You take a key of your own.': 'Вы берёте собственный ключ.',
        'She takes her own iron flask and he gives it to you.':
            'Она берёт собственную железную флягу, и он отдаёт её вам.',
        'He opens his own chest and puts his iron flask into it.':
            'Он открывает собственный сундук и кладёт в него свою железную флягу.',
        'You show her your own iron dagger.': 'Вы показываете ей собственный железный кинжал.',
        'You give him his own iron pick.': 'Вы отдаёте ему его собственную железную кирку.',
        'You give her her own iron flask.': 'Вы отдаёте ей её собственную железную флягу.',
        'They take their own arrows and put them into their quiver.':
            'Они берут собственные стрелы и кладут их в колчан.',
        'You take your own +iron spear+.': 'Вы берёте собственное +железное копьё+.',
        'I take my own copper axe.': 'Я беру собственный медный топор.',
        'We take our own leather gloves.': 'Мы берём собственные кожаные перчатки.',
        'You take your own perch.': 'Вы берёте собственного окуня.',
        'You take the iron flask from your own pack.':
            'Вы берёте железную флягу из собственного рюкзака.',
        'You take your iron pick from her own satchel.':
            'Вы берёте свою железную кирку из её собственной сумки.',
        'You unlock the door with your own iron key.':
            'Вы отпираете дверь собственным железным ключом.',
        'She locks her own iron chest with your own copper key.':
            'Она запирает собственный железный сундук вашим собственным медным ключом.',
        'You take your own book named "A World of My Own".':
            'Вы берёте собственную книгу "A World of My Own".',
        'You take the book "A room of your own".': 'Вы берёте книгу "A room of your own".',
        'You take your iron pick.': 'Вы берёте свою железную кирку.',
    })


def independent_owners(f):
    events(f, {
        'You take her iron pick and hand yours to him.':
            'Вы берёте её железную кирку и передаёте ему свою.',
        'You show the soldier your dagger and he shows you his.':
            'Вы показываете солдату свой кинжал, а он показывает вам свой.',
        'You take her backpack and she takes yours.': 'Вы берёте её рюкзак, а она берёт ваш.',
        'You take her pair of gloves and she takes yours.':
            'Вы берёте её пару перчаток, а она берёт вашу.',
        'You take her boots and she takes yours.': 'Вы берёте её сапоги, а она берёт ваши.',
        'You take your spear and she takes hers.': 'Вы берёте своё копьё, а она берёт своё.',
        'You take your arrows, but he takes his.': 'Вы берёте свои стрелы, но он берёт свои.',
        'You take his iron flask and she takes her own.':
            'Вы берёте его железную флягу, а она берёт свою.',
        'You take my iron flask and I take yours.': 'Вы берёте мою железную флягу, а я беру вашу.',
        'You take his iron flask and he puts yours into his pack.':
            'Вы берёте его железную флягу, а он кладёт вашу в рюкзак.',
        'You open her backpack and she opens yours.':
            'Вы открываете её рюкзак, а она открывает ваш.',
        'You give him the key and she gives you hers.':
            'Вы отдаёте ему ключ, а она отдаёт вам свой.',
        'She takes the iron pick from her brother and gives him her own.':
            'Она берёт железную кирку у своего брата и отдаёт ему свою.',
        'You take his perch and he takes yours.': 'Вы берёте его окуня, а он берёт вашего.',
        'We take their shields and they take ours.': 'Мы берём их щиты, а они берут наши.',
        'I take your key and you take mine.': 'Я беру ваш ключ, а вы берёте мой.',
        'You take her leather glove and she takes yours and puts it on her hand.':
            'Вы берёте её кожаную перчатку, а она берёт вашу и надевает её на руку.',
        'You take the iron flask from him and give him yours.':
            'Вы берёте железную флягу у него и отдаёте ему свою.',
    })
    for raw in ('You take yours.', 'She gives you hers.', 'You show him his own.',
                'You take her UnknownMod and she takes yours.'):
        assert not f('inventory_report', raw, False), raw


def swapped_items(f):
    actors = (
        ('I', 'take', 'mine', 'Я беру', ('мой', 'мою', 'моё', 'мои', 'моего', 'моих')),
        ('You', 'take', 'yours', 'Вы берёте', ('ваш', 'вашу', 'ваше', 'ваши', 'вашего', 'ваших')),
        ('We', 'take', 'ours', 'Мы берём', ('наш', 'нашу', 'наше', 'наши', 'нашего', 'наших')),
        ('He', 'takes', 'his', 'Он берёт', ('его',) * 6),
        ('She', 'takes', 'hers', 'Она берёт', ('её',) * 6),
        ('They', 'take', 'theirs', 'Они берут', ('их',) * 6),
    )
    possessive = {'I': 'my', 'You': 'your', 'We': 'our', 'He': 'his', 'She': 'her', 'They': 'their'}
    items = (('iron dagger', 'железный кинжал'), ('iron flask', 'железную флягу'),
             ('iron spear', 'железное копьё'), ('iron arrows', 'железные стрелы'),
             ('squid', 'кальмара'), ('squids', 'кальмаров'))
    examples = {}
    for i, (en, ru) in enumerate(items):
        for a, verb, own, first, forms in actors:
            for b, second_verb, _, second, other in actors:
                if a == b:
                    continue
                actor = b if b == 'I' else b.lower()
                raw = f'{a} {verb} {possessive[b]} {en} and {actor} {second_verb} {own}.'
                examples[raw] = f'{first} {other[i]} {ru}, а {second.lower()} {forms[i]}.'
    assert len(examples) == 180
    events(f, examples)


def occupations(g, f):
    events(f, {
        'You speak to the potter and the bookbinder.':
            'Вы обращаетесь к гончару и к переплётчику.',
        'You talk to the master thief.': 'Вы говорите с мастером-вором.',
        'You give the key to the bone doctor.': 'Вы отдаёте костоправу ключ.',
        'You show the book to the strand extractor.': 'Вы показываете добытчику нитей книгу.',
        'She talks to the dyer and the glazer.':
            'Она говорит с красильщиком и с глазуровщиком.',
        'You help the furnace operator.': 'Вы помогаете плавильщику.',
        'You speak to the осадный расчётчик.': 'Вы обращаетесь к осадному расчётчику.',
        'You talk to the зашиватель ран.': 'Вы говорите с зашивателем ран.',
        'They follow the warrior.': 'Они следуют за воином.',
        'You talk to the goblin warrior.': 'Вы говорите с гоблином-воином.',
        'You speak to the soldier 2.': 'Вы обращаетесь к солдату 2.',
        'You talk to the lion and the soldier.': 'Вы говорите со львом и с солдатом.',
        'You approach the lion.': 'Вы подходите ко льву.',
    })
    roles = list(g[b'd'][b'profession'].items())
    assert len(roles) >= 135
    for pair in roles:
        for key in pair:
            title = dec(key)
            for action, case in (('talk to', 5), ('speak to', 3), ('run away from', 2)):
                source = f'You {action} the {title}.'
                result = f('inventory_report', source)
                actor = g[b'combat_actor'](b'the ' + key, case, True, True)
                plain = g[b'combat_actor'](b'the ' + key, 1, False, True)
                assert result and actor and actor != plain, (source, result, dec(plain or b''))
                assert result.endswith(' ' + dec(actor) + '.'), (source, result, dec(actor))
    print(len(roles), 'occupations in English and Russian, three oblique cases')


def office_names(g, f):
    events(f, {
        'You give the key to the expedition leader.': 'Вы отдаёте главе экспедиции ключ.',
        'You talk to the priest and the priestess.':
            'Вы говорите со жрецом и со жрицей.',
        'You show the book to the countess.': 'Вы показываете графине книгу.',
        'She talks to the baron consort.': 'Она говорит с супругом баронессы.',
        'You speak to the baroness consort.': 'Вы обращаетесь к супруге барона.',
        'You take the iron flask from the archdruid.': 'Вы берёте железную флягу у архидруида.',
        'You speak to the outpost liaison.': 'Вы обращаетесь к связному с поселением.',
        'You help the apprentice.': 'Вы помогаете подмастерью.',
        'You follow the boss.': 'Вы следуете за главарём.',
        'You talk to the sacred seed.': 'Вы говорите с носителем титула «Священное семя».',
        'You speak to the highest truth.': 'Вы обращаетесь к носителю титула «Высшая истина».',
        'You talk to the goblin wrestler Урист Молот.':
            'Вы говорите с гоблином-борцом (Урист Молот).',
        'You talk to the lady.': 'Вы говорите с леди.',
    })
    for name in ('Bookbinder', 'Sacred Seed', 'Hunter'):
        source = 'You talk to ' + name + '.'
        assert f('inventory_report', source) == 'Вы говорите с ' + name + '.', source
    for title, expected in {
        'священный flier': 'со священным летуном',
        'самый священный seducer': 'со святейшим соблазнителем',
        'священный shore': 'с носителем титула «Священный берег»',
        'возвышенный camp': 'с носителем титула «Возвышенный лагерь»',
    }.items():
        if g[b'd'][b'office'][enc(title)]:
            assert f('inventory_report', 'You talk to the ' + title + '.') == 'Вы говорите ' + expected + '.'
    titles = list(g[b'd'][b'office'].keys())
    for title in titles:
        raw = 'the ' + dec(title)
        name = dec(g[b'combat_actor'](enc(raw), 1, False, True))
        for action in ('talk to', 'speak to', 'run away from'):
            source = f'You {action} {raw}.'
            result = f('inventory_report', source)
            assert result and (name == 'леди' or not result.endswith(' ' + name + '.')), (source, result)
    print(len(titles), 'titles in three oblique cases, proper names preserved')


def body_slots(g, f):
    examples = {
        'Strapped to Back': 'Крепление на спине',
        'Strapped to Left Shoulder': 'Крепление на левом плече',
        'Strapped to Neck': 'Крепление на шее',
        'Strapped to Right Wrist': 'Крепление на правом запястье',
        'Strapped to Lower Body': 'Крепление на поясе',
        'Пристёгнута к Верх тела': 'Крепление на туловище',
        'Пристёгнут к Левая кисть': 'Крепление на левой руке',
        'In mouth': 'Во рту',
        'In nose': 'В носу',
        'In left eye': 'В левом глазу',
        'In left mandibles': 'В левых жвалах',
        'In right mandibles': 'В правых жвалах',
        'In heart': 'В сердце',
        'Stuck in right hand': 'Застряла в правой кисти',
        'Stuck in mouth': 'Застряла во рту',
        'Stuck in heart': 'Застряла в сердце',
        'Застряла в левая кисть': 'Застряла в левой кисти',
    }
    for source, expected in examples.items():
        actual = f('inventory_slot', source, '+iron arrow+')
        assert actual == expected, (source, expected, actual)
    for raw, verb in (('xiron pickx', 'Застряла'), ('*iron bolt*', 'Застрял'),
                      ('-iron spear-', 'Застряло'), ('+iron arrows+ [2]', 'Застряли')):
        assert f('inventory_slot', 'Stuck in left arm', raw) == verb + ' в левой руке', raw
    assert not f('inventory_slot', 'Strapped to Somewhere Unknown')
    limbs = list(g[b'd'][b'gear_limb'])
    for key in limbs:
        for prefix in ('In ', 'Stuck in ', 'Strapped to '):
            source = prefix + dec(key)
            label = f('inventory_slot', source, '+iron arrow+')
            assert label and len(label) <= 38 and not re.search('[a-zA-Z]', label), (source, label)
            if prefix == 'Stuck in ':
                assert label.startswith('Застряла '), (source, label)
            if prefix == 'Strapped to ':
                assert label.startswith(('Крепление ', 'Крепл. ')), (source, label)
    print(len(limbs), 'body parts, attachment and location captions within 38 cells')


def fastenings(f):
    events(f, {
        'You strap your iron pick.': 'Вы закрепляете свою железную кирку.',
        'She straps her iron shield.': 'Она закрепляет свой железный щит.',
        'You strap the iron quiver to your left shoulder.':
            'Вы закрепляете железный колчан на левом плече.',
        'You strap the leather bag to your waist.': 'Вы закрепляете кожаный мешок на поясе.',
        'You strap the iron flask to her belt.': 'Вы закрепляете железную флягу на её поясе.',
        'You take the iron shield and strap it to your back.':
            'Вы берёте железный щит и закрепляете его на спине.',
        'She straps the copper axe to your belt.': 'Она закрепляет медный топор на вашем поясе.',
        'He straps the quiver to your right shoulder.':
            'Он закрепляет колчан на вашем правом плече.',
        'They strap their leather pouch to your left hip.':
            'Они закрепляют свой кожаный мешочек на вашем левом бедре.',
        'You strap her iron shield to his back.': 'Вы закрепляете её железный щит на его спине.',
        'You strap the leather pouch to my right wrist.':
            'Вы закрепляете кожаный мешочек на моём правом запястье.',
        'You strap the iron pick to your lower body.': 'Вы закрепляете железную кирку на поясе.',
    })
    for source, expected in {
        'Вы закрепляете медная кирка.': 'Вы закрепляете медную кирку.',
        'Вы закрепляете iron pick to your Upper Body.': 'Вы закрепляете железную кирку на туловище.',
        'Она закрепляет железная фляга to her belt.': 'Она закрепляет железную флягу на поясе.',
        'Вы закрепляете железную кирку на поясе.': 'Вы закрепляете железную кирку на поясе.',
    }.items():
        for key in ('inventory_report', 'announcement'):
            assert f(key, source, False) == expected, (key, source, f(key, source, False))


def wear_locations(f):
    events(f, {
        'You put the leather glove on your left hand.':
            'Вы надеваете кожаную перчатку на левую руку.',
        'You put your sock on your right foot.': 'Вы надеваете свой носок на правую ногу.',
        'You put your iron helm on your head.': 'Вы надеваете свой железный шлем на голову.',
        'You put your iron bracelet on your right wrist.':
            'Вы надеваете свой железный браслет на правое запястье.',
        'You put your right iron boot on your right foot.':
            'Вы надеваете свой железный правый сапог на правую ногу.',
        'You put your iron shield on your back.': 'Вы убираете свой железный щит за спину.',
        'You put the leather backpack on your back.': 'Вы закидываете кожаный рюкзак за спину.',
        'You put the iron flask on your head.': 'Вы кладёте железную флягу на голову.',
        'She puts the hat on your head.': 'Она надевает шляпу на вашу голову.',
        'You take the iron helm and put it on your head.':
            'Вы берёте железный шлем и надеваете его на голову.',
        'You remove your left leather glove from your left hand.':
            'Вы снимаете свою кожаную левую перчатку с левой руки.',
        'You take the leather glove off your left hand.':
            'Вы снимаете кожаную перчатку с левой руки.',
        'You pull the iron glove off your right hand.':
            'Вы снимаете железную перчатку с правой руки.',
        'You take the leather glove from her hand.': 'Вы берёте кожаную перчатку из её руки.',
        'You remove the quiver from your back.': 'Вы снимаете колчан со спины.',
        'You take off the hood and put it into your pack.':
            'Вы снимаете капюшон и кладёте его в рюкзак.',
        'You put your book on the chest.': 'Вы кладёте свою книгу на сундук.',
        'You take the iron pick off the ground.': 'Вы берёте железную кирку с земли.',
    })


def family_recipients(f):
    events(f, {
        'You give the key to your friend.': 'Вы отдаёте своему другу ключ.',
        'You show the book to your mother and my father.':
            'Вы показываете своей матери и моему отцу книгу.',
        'She gives her mother your iron pick.': 'Она отдаёт своей матери вашу железную кирку.',
        'You speak to your father and your mother.':
            'Вы обращаетесь к своему отцу и к своей матери.',
        'He talks to his daughter.': 'Он говорит со своей дочерью.',
        'You talk to my friend and his father.': 'Вы говорите с моим другом и с его отцом.',
        'You look at your son and your daughter.':
            'Вы смотрите на своего сына и на свою дочь.',
        'He shows your wife his iron spear.': 'Он показывает вашей жене своё железное копьё.',
        'You take the iron flask from your friend.': 'Вы берёте железную флягу у своего друга.',
        'She receives the copper ring from her husband.':
            'Она получает медное кольцо от своего мужа.',
        'You speak to your granddaughter.': 'Вы обращаетесь к своей внучке.',
        'They follow their mother and their grandmother.':
            'Они следуют за своей матерью и за своей бабушкой.',
        'You approach the grandfather.': 'Вы подходите к дедушке.',
        'You greet my nephew.': 'Вы приветствуете моего племянника.',
        'You show your half-brother the iron spear.':
            'Вы показываете своему сводному брату железное копьё.',
        'He speaks to her half-sister.': 'Он обращается к её сводной сестре.',
        'You show her your iron spear.': 'Вы показываете ей своё железное копьё.',
        'She takes your key from her bag.': 'Она берёт ваш ключ из мешка.',
    })


def family_groups(f):
    events(f, {
        'You talk to your friends.': 'Вы говорите со своими друзьями.',
        'You greet your brothers and your sisters.':
            'Вы приветствуете своих братьев и своих сестёр.',
        'You speak to your parents.': 'Вы обращаетесь к своим родителям.',
        'She gives her children your iron pick.': 'Она отдаёт своим детям вашу железную кирку.',
        'She gives her iron pick to your children.': 'Она отдаёт вашим детям свою железную кирку.',
        'They talk to their friends.': 'Они говорят со своими друзьями.',
        'You give your iron pick to your companions.':
            'Вы отдаёте своим спутникам свою железную кирку.',
        'You speak to your companion.': 'Вы обращаетесь к своему спутнику.',
        'You take a key from your friends.': 'Вы берёте ключ у своих друзей.',
        'You follow your wife and your children.':
            'Вы следуете за своей женой и за своими детьми.',
        'She waves to you and your friends.': 'Она машет вам и вашим друзьям.',
        'You talk to her parents.': 'Вы говорите с её родителями.',
        'They help their sons and daughters.': 'Они помогают своим сыновьям и дочерям.',
        'He shows his half-sisters the book.': 'Он показывает своим сводным сёстрам книгу.',
        'You see our wives.': 'Вы видите наших жён.',
        'You thank their aunts.': 'Вы благодарите их тётей.',
        'You talk to ваши друзья.': 'Вы говорите со своими друзьями.',
        'You talk to the companions.': 'Вы говорите со спутниками.',
        'You see my friend.': 'Вы видите моего друга.',
    })
    for source, expected in {
        'The companions pick up the iron flask.': 'Спутники подбирают железную флягу.',
        'The children take the key and show it to their mother.':
            'Дети берут ключ и показывают своей матери.',
        'The brothers give their father the copper ring.':
            'Братья отдают своему отцу медное кольцо.',
        'You take the iron flask and the children give it to their mother.':
            'Вы берёте железную флягу, и дети отдают её своей матери.',
    }.items():
        for key in ('inventory_report', 'announcement'):
            actual = f(key, source)
            assert actual == expected, (key, source, expected, actual)


def family_grid(f):
    # Genitive, dative, accusative and instrumental. Do not derive expected
    # forms from the Lua noun table being tested.
    cases = (
        'm father fathers отца отцу отца отцом отцов отцам отцами',
        'f mother mothers матери матери мать матерью матерей матерям матерями',
        'm brother brothers брата брату брата братом братьев братьям братьями',
        'f sister sisters сестры сестре сестру сестрой сестёр сёстрам сёстрами',
        'm son sons сына сыну сына сыном сыновей сыновьям сыновьями',
        'f daughter daughters дочери дочери дочь дочерью дочерей дочерям дочерьми',
        'm parent parents родителя родителю родителя родителем родителей родителям родителями',
        'm child children ребёнка ребёнку ребёнка ребёнком детей детям детьми',
        'm husband husbands мужа мужу мужа мужем мужей мужьям мужьями',
        'f wife wives жены жене жену женой жён жёнам жёнами',
        'm spouse spouses супруга супругу супруга супругом супругов супругам супругами',
        'm uncle uncles дяди дяде дядю дядей дядей дядям дядями',
        'f aunt aunts тёти тёте тётю тётей тётей тётям тётями',
        'm grandfather grandfathers дедушки дедушке дедушку дедушкой дедушек дедушкам дедушками',
        'f grandmother grandmothers бабушки бабушке бабушку бабушкой бабушек бабушкам бабушками',
        'm nephew nephews племянника племяннику племянника племянником племянников племянникам племянниками',
        'f niece nieces племянницы племяннице племянницу племянницей племянниц племянницам племянницами',
        'm cousin cousins кузена кузену кузена кузеном кузенов кузенам кузенами',
        'm grandson grandsons внука внуку внука внуком внуков внукам внуками',
        'f granddaughter granddaughters внучки внучке внучку внучкой внучек внучкам внучками',
        'm half-brother half-brothers сводного_брата сводному_брату сводного_брата сводным_братом '
        'сводных_братьев сводным_братьям сводными_братьями',
        'f half-sister half-sisters сводной_сестры сводной_сестре сводную_сестру сводной_сестрой '
        'сводных_сестёр сводным_сёстрам сводными_сёстрами',
        'm friend friends друга другу друга другом друзей друзьям друзьями',
        'm companion companions спутника спутнику спутника спутником спутников спутникам спутниками',
    )
    actors = {'You': 'your', 'He': 'his', 'She': 'her', 'They': 'their'}
    pronouns = {'his': 'его', 'her': 'её', 'their': 'их'}
    stems = {'my': 'мо', 'your': 'ваш', 'our': 'наш', 'self': 'сво'}
    endings = {'m': ('его', 'ему', 'его', 'им'), 'f': ('ей', 'ей', 'ю', 'ей'),
               'p': ('их', 'им', 'их', 'ими')}
    count = 0
    for row in cases:
        gender, single, group, *forms = row.split()
        plural = (forms[4], forms[5], forms[4], forms[6])
        for g, noun, expected in ((gender, single, forms[:4]), ('p', group, plural)):
            for actor, own in actors.items():
                for owner in ('your', 'my', 'his', 'her', 'our', 'their'):
                    key = 'self' if owner == own else owner
                    for j, action in enumerate(('run away from', 'help', 'look at', 'talk to')):
                        if actor in ('He', 'She'):
                            head, space, tail = action.partition(' ')
                            action = head + 's' + space + tail
                        source = f'{actor} {action} {owner} {noun}.'
                        suffix = 'у' if j == 2 and g == 'f' and key in ('your', 'our') else endings[g][j]
                        pronoun = pronouns.get(key) or stems[key] + suffix
                        last = ' ' + pronoun + ' ' + expected[j].replace('_', ' ') + '.'
                        if noun == 'cousin':
                            other = 'у' if j == 2 and key in ('your', 'our') else endings['f'][j]
                            female = pronouns.get(key) or stems[key] + other
                            brother = ('двоюродного брата', 'двоюродному брату', 'двоюродного брата', 'двоюродным братом')
                            sister = ('двоюродной сестры', 'двоюродной сестре', 'двоюродную сестру', 'двоюродной сестрой')
                            last = f' {pronoun} {brother[j]} или {female} {sister[j]}.'
                        result = f('inventory_report', source)
                        assert result and result.endswith(last), (source, last, result)
                        count += 1
    print(count, 'relatives and companions, possessors and cases')


def marked_containers(g, f):
    cards(f, {
        'This is a +backpack+ containing a +steel knife+.':
            'Это +рюкзак+ со +стальным ножом+.',
        'This is a *flask* filled with *water*.': 'Это *фляга* с *водой*.',
        'This is a +iron box+ containing a +flask+.': 'Это +железный сундук+ с +флягой+.',
        'This is a +quiver+ containing a stack of 5 +iron arrows+.':
            'Это +колчан+ с +железными стрелами+ [5].',
        'This is a x+backpack+x containing a x+steel knife+x.':
            'Это x+рюкзак+x со x+стальным ножом+x.',
        'This is a +backpack containing a steel knife+.':
            'Это +рюкзак со стальным ножом+.',
        'This is a +backpack containing a +steel knife++.':
            'Это +рюкзак со +стальным ножом++.',
        'This is a +backpack+ containing a *steel knife*.':
            'Это +рюкзак+ со *стальным ножом*.',
    })
    events(f, {
        'You take the +flask+ filled with +water+ and put it into the leather backpack.':
            'Вы берёте +флягу+ с +водой+ и кладёте её в кожаный рюкзак.',
        'You take your +backpack+ containing your +steel knife+.':
            'Вы берёте свой +рюкзак+ со своим +стальным ножом+.',
        'You take a +flask+ and a +bag+ containing a +pick+.':
            'Вы берёте +флягу+ и +мешок+ с +киркой+.',
        'You take the xbackpackx containing the xiron boxx.':
            'Вы берёте xрюкзакx с xжелезным сундукомx.',
        'You take the +quiver+ containing +iron arrows+ [4].':
            'Вы берёте +колчан+ с +железными стрелами+ [4].',
        'You take your +flask+ and your +pick+.': 'Вы берёте свою +флягу+ и свою +кирку+.',
    })
    marks = ('', '-', '=', '+', '*', dec(b'\xf0'), dec(b'\x0f'), 'x', 'X', 'x+', '«*', '{+')
    for outside in marks:
        for inside in marks:
            end = outside[::-1].replace('«', '»').replace('{', '}')
            close = inside[::-1].replace('«', '»').replace('{', '}')
            source = f'{outside}flask{end} filled with {inside}water{close}'
            label = f'{outside}фляга{end} с {inside}водой{close}'
            assert dec(g[b'supply_text'](enc(source)) or b'') == label, source
            actual = f('inventory_report', 'You take the ' + source + '.')
            assert actual == 'Вы берёте ' + label.replace('фляга', 'флягу') + '.', (source, actual)
    print(len(marks)**2, 'independent quality and wear marks on container and contents')


def artisans(f):
    cards(f, {
        'This is a masterful iron dagger created by an unknown artisan.':
            'Это железный кинжал мастерской работы. Создатель — неизвестный мастер.',
        'This is a шедевральный железо кирка создан неизвестным мастером.':
            'Это железная кирка мастерской работы. Создатель — неизвестный мастер.',
        'This is a masterful stack of 11 iron bolts created by an unknown artisan.':
            'Железные болты мастерской работы. В стопке 11 шт. Создатель — неизвестный мастер.',
        'This is an exceptional iron pick created by Urist and Domas.':
            'Это железная кирка исключительного качества. Создатель — Urist and Domas.',
        'These are iron picks created by Urist.': 'Это железные кирки. Создатель — Urist.',
        'This is a +iron flask+ created by Urist.': 'Это +железная фляга+. Создатель — Urist.',
        'This is a +backpack+ containing a +steel knife+ created by Urist.':
            'Это +рюкзак+ со +стальным ножом+. Создатель — Urist.',
        'This is a +backpack+ containing a +steel knife+, created by Urist.':
            'Это +рюкзак+ со +стальным ножом+. Создатель — Urist.',
        'This is a +backpack+ containing a +steel knife+. It was created by Urist.':
            'Это +рюкзак+ со +стальным ножом+. Создатель — Urist.',
        'This is a masterful leather backpack containing a steel dagger created by Urist.':
            'Это кожаный рюкзак мастерской работы со стальным кинжалом. Создатель — Urist.',
        'This is a leather backpack containing a masterful steel dagger created by Urist.':
            'Это кожаный рюкзак со стальным кинжалом мастерской работы. Создатель — Urist.',
        'This is a masterful +iron flask+ filled with water created by Domas. It is full.':
            'Это +железная фляга+ мастерской работы с водой. Создатель — Domas. Она полна.',
        'This is a book entitled "Something created by Urist" created by Domas and Bim.':
            'Это книга "Something created by Urist". Создатель — Domas and Bim.',
        'This is a masterful book "Stone and Ice" created by Urist and Domas.':
            'Это книга "Stone and Ice" мастерской работы. Создатель — Urist and Domas.',
        'This is a masterful iron dagger created by Urist. All craftsmanship is of the highest quality.':
            'Это железный кинжал мастерской работы. Создатель — Urist. Работа безупречна.',
        'This is a masterful iron dagger. It was created by an unknown artisan.':
            'Это железный кинжал мастерской работы. Создатель — неизвестный мастер.',
        'This is a fine iron knife created by Urist.': 'Это железный нож тонкой работы. Создатель — Urist.',
        'This is a copper axe and an iron pick created by Urist and Domas.':
            'Это медный топор и железная кирка. Создатель — Urist and Domas.',
        'Это необыкновенный камень.': 'Это необыкновенный камень.',
    })
    for source in ('This is a NameOfAMod created by Urist.', 'It was created by Urist.',
                   'This is a book "Cave created by Urist.'):
        assert not f('item_desc', source), source


def combined_work(f):
    cards(f, {
        'This is a masterful iron pick created by an unknown artisan. Все ремесленникство высшего качества.':
            'Это железная кирка мастерской работы. Создатель — неизвестный мастер. Работа безупречна.',
        'This is a шедевральный железо кирка создан Урист. Все ремесленникство высшего качества.':
            'Это железная кирка мастерской работы. Создатель — Урист. Работа безупречна.',
        'Это шедевральный железная кирка создан неизвестным мастером.':
            'Это железная кирка мастерской работы. Создатель — неизвестный мастер.',
        'This is a masterful +iron pick+ created by Urist. All craftsdwarfship is of the highest quality.':
            'Это +железная кирка+ мастерской работы. Создатель — Urist. Работа безупречна.',
        'This is an iron pick created by Urist and a steel knife created by Domas.':
            'Это железная кирка (создатель — Urist) и стальной нож (создатель — Domas).',
        'This is a masterful iron pick created by Urist and a masterful steel knife created by Domas.':
            'Это железная кирка мастерской работы (создатель — Urist) и стальной нож мастерской работы '
            '(создатель — Domas).',
        'This is a book "Stone and Ice" created by Urist and Domas and a book "A Tale. Part II" created by Bim.':
            'Это книга "Stone and Ice" (создатель — Urist and Domas) и книга "A Tale. Part II" (создатель — Bim).',
        'This is a masterful book "Stone and Ice" and a masterful book "Cloud and Sun" created by Domas.':
            'Это книга "Stone and Ice" мастерской работы и книга "Cloud and Sun" мастерской работы. '
            'Создатель — Domas.',
        'This is a book named "A Blade created by Domas" and an iron knife.':
            'Это книга "A Blade created by Domas" и железный нож.',
        'This is a book «Сказание. Том I» and a book «Сказание. Том II».':
            'Это книга «Сказание. Том I» и книга «Сказание. Том II».',
        'This is a book "Created by fire and ice" created by Domas and Urist.':
            'Это книга "Created by fire and ice". Создатель — Domas and Urist.',
        'This is a masterful iron pick and a masterful steel knife created by Urist and Domas.':
            'Это железная кирка мастерской работы и стальной нож мастерской работы. Создатель — Urist and Domas.',
        'This is an iron pick created by Urist and a Thousand Stars.':
            'Это железная кирка. Создатель — Urist and a Thousand Stars.',
        'This is a copper ring created by Domas and a dagger created by an unknown artisan.':
            'Это медное кольцо (создатель — Domas) и кинжал (создатель — неизвестный мастер).',
    })


def marked_prepositions(f):
    events(f, {
        'You pour water into a flask.': 'Вы переливаете воду во флягу.',
        'You pour water into a +flask+.': 'Вы переливаете воду во +флягу+.',
        'You pour the water into a x+flask+x.': 'Вы переливаете воду во x+флягу+x.',
        'You pour water into your flask.': 'Вы переливаете воду во флягу.',
        'You pour water into her flask.': 'Вы переливаете воду в её флягу.',
        'You pour water into the iron flask.': 'Вы переливаете воду в железную флягу.',
        'You pour water into the bucket.': 'Вы переливаете воду в ведро.',
        'You put a key into the +flask+ and close it.':
            'Вы кладёте ключ во +флягу+ и закрываете её.',
        'You take the bag containing a helmet.': 'Вы берёте мешок со шлемом.',
        'You take the bag containing a +helm+.': 'Вы берёте мешок со +шлемом+.',
        'You take a bag containing trousers.': 'Вы берёте мешок со штанами.',
        'You take a bag containing a woolen cap.': 'Вы берёте мешок с шерстяной шапкой.',
        'You take a bag containing a bronze helmet.': 'Вы берёте мешок с бронзовым шлемом.',
        'You take a bag containing your +helmet+.': 'Вы берёте мешок со своим +шлемом+.',
        'You take a bucket containing ice.': 'Вы берёте ведро со льдом.',
        'You take a bag containing a shield and a helmet.': 'Вы берёте мешок со щитом и шлемом.',
    })
    for source, expected in {
        "It won't fit in your flask.": 'Это не поместится во флягу.',
        "It won't fit in your +flask+.": 'Это не поместится во +флягу+.',
        "It won't fit in your iron flask.": 'Это не поместится в железную флягу.',
        'Это не поместится в фляга.': 'Это не поместится во флягу.',
    }.items():
        actual = f('inventory_report', source)
        assert actual == expected, (source, actual)


def carrying_places(f):
    events(f, {
        'You remove the key from your bag.': 'Вы достаёте ключ из мешка.',
        'She removes the apple from her backpack.': 'Она достаёт яблоко из рюкзака.',
        'You open the chest and remove the iron pick from it.':
            'Вы открываете сундук и достаёте из него железную кирку.',
        'You remove the iron helm from your head.': 'Вы снимаете железный шлем с головы.',
        'You remove the leather glove from your left hand.':
            'Вы снимаете кожаную перчатку с левой руки.',
        'You take the key from her left hand.': 'Вы берёте ключ из её левой руки.',
        'You put a coin in your pocket.': 'Вы кладёте монету в карман.',
        'He puts the key into his right pocket.': 'Он кладёт ключ в правый карман.',
        'You take your key from her pocket.': 'Вы берёте свой ключ из её кармана.',
        'You take a key and put it into your left hand.': 'Вы берёте ключ и кладёте его в левую руку.',
        'She puts the copper ring into your hand.': 'Она кладёт медное кольцо в вашу руку.',
        'You put an apple in your mouth.': 'Вы кладёте яблоко в рот.',
        'You take the apple from your mouth.': 'Вы достаёте яблоко изо рта.',
        'You take out the key from your mouth.': 'Вы достаёте ключ изо рта.',
        'You pull the key out of your mouth.': 'Вы вынимаете ключ изо рта.',
        'You pull out the key from her hand.': 'Вы вынимаете ключ из её руки.',
        'You pull the arrow out of the quiver.': 'Вы вынимаете стрелу из колчана.',
        'You put water in the flask.': 'Вы наливаете воду во флягу.',
        'You put salt water into the flask.': 'Вы наливаете солёную воду во флягу.',
        'They put the water into your bucket.': 'Они наливают воду в ваше ведро.',
        'You put the iron coin into the flask.': 'Вы кладёте железную монету во флягу.',
    })


def pronoun_actions(f):
    events(f, {
        'You take the iron flask and put it on your head.':
            'Вы берёте железную флягу и кладёте её на голову.',
        'You take a key and put it on your hand.': 'Вы берёте ключ и кладёте его на руку.',
        'You take the iron pick and put it on your shoulder.':
            'Вы берёте железную кирку и кладёте её на плечо.',
        'You take the iron helm and put it on your head.':
            'Вы берёте железный шлем и надеваете его на голову.',
        'You take a leather backpack and put it on your back.':
            'Вы берёте кожаный рюкзак и закидываете его за спину.',
        'You take the backpack, talk to her and put it on your back.':
            'Вы берёте рюкзак, говорите с ней и закидываете его за спину.',
        'You take the bag containing a +helm+ and put it on your back.':
            'Вы берёте мешок со +шлемом+ и закидываете его за спину.',
        'You take the flask and she puts it on her head.':
            'Вы берёте флягу, и она кладёт её на голову.',
        'You take your left leather glove and he puts it on his left hand.':
            'Вы берёте свою кожаную левую перчатку, и он надевает её на левую руку.',
        'You take a key, hand it to her and she puts it on her head.':
            'Вы берёте ключ, передаёте ей, и она кладёт его на голову.',
        'You take the gloves and put them on your hands.':
            'Вы берёте перчатки и надеваете их на руки.',
        'You put your boots on your feet.': 'Вы надеваете свои сапоги на ноги.',
        'You put your socks on your feet.': 'Вы надеваете свои носки на ноги.',
        'You take a pair of leather boots and put them on.':
            'Вы берёте пару кожаных сапог и надеваете их.',
        'You put on a pair of leather boots and remove them.':
            'Вы надеваете пару кожаных сапог и снимаете их.',
        'You take a pair of +leather gloves+ and put them on your hands.':
            'Вы берёте пару +кожаных перчаток+ и надеваете их на руки.',
        'You take a pair of leather gloves and put it in your pack.':
            'Вы берёте пару кожаных перчаток и кладёте её в рюкзак.',
        'You take a shirt and put it on your chest.': 'Вы берёте рубаху и надеваете её на грудь.',
        'You take water and put it into a flask.': 'Вы берёте воду и наливаете её во флягу.',
        'You take the iron flask and put it into your pack and close it.':
            'Вы берёте железную флягу, кладёте её в рюкзак и закрываете его.',
        'You take an apple and a pair of wool socks and put them on the table.':
            'Вы берёте яблоко и пару шерстяных носков и кладёте их на стол.',
    })


def member_references(f):
    events(f, {
        'You take 21 torches and put them into your bag.':
            'Вы берёте 21 факел и кладёте их в мешок.',
        'You take 21 shirts and put them into your bag.':
            'Вы берёте 21 рубаху и кладёте их в мешок.',
        'She takes his 31 pieces of wood and puts them into her backpack.':
            'Она берёт его 31 кусок дерева и кладёт их в рюкзак.',
        'You take 21 apple seeds and put them into your bag.':
            'Вы берёте 21 семя яблока и кладёте их в мешок.',
        'You take 21 pairs of leather boots and put them on.':
            'Вы берёте 21 пару кожаных сапог и надеваете их.',
        'You take your one hundred one iron arrows and put them into your quiver.':
            'Вы берёте свою 101 железную стрелу и кладёте их в колчан.',
        'You take your +21 iron arrows+ and put them into your quiver.':
            'Вы берёте свою +21 железную стрелу+ и кладёте их в колчан.',
        'You take 21 +iron arrows+ and give them to her.':
            'Вы берёте 21 +железную стрелу+ и отдаёте их ей.',
        'You take 21 iron arrows and she gives them to him.':
            'Вы берёте 21 железную стрелу, и она отдаёт их ему.',
        'You take twenty-one leather gloves and put them on your hands.':
            'Вы берёте 21 кожаную перчатку и надеваете их на руки.',
        'You take one hundred one pairs of wool socks and put them into your pack.':
            'Вы берёте 101 пару шерстяных носков и кладёте их в рюкзак.',
        'You take the strawberries and look at them.':
            'Вы берёте клубнику и смотрите на неё.',
        'She takes her grapes and looks at them.': 'Она берёт свой виноград и смотрит на него.',
        'You take your 21 iron arrows and look at them and put them into your quiver.':
            'Вы берёте свою 21 железную стрелу, смотрите на них и кладёте их в колчан.',
        'You take 1 pair of leather boots and put them on.':
            'Вы берёте 1 пару кожаных сапог и надеваете их.',
        'You take the strawberries and put them into your bag.':
            'Вы берёте клубнику и кладёте её в мешок.',
        'You take one iron arrow and put it into your quiver.':
            'Вы берёте 1 железную стрелу и кладёте её в колчан.',
        'You take a stack of 21 iron arrows and put it into your quiver.':
            'Вы берёте железные стрелы [21] и кладёте их в колчан.',
    })


def named_garments(f):
    events(f, {
        'You take your +iron helm+ called "Ice and Snow" and put it on your head.':
            'Вы берёте свой +железный шлем+ "Ice and Snow" и надеваете его на голову.',
        'She takes your +leather glove+ and puts it on her left hand.':
            'Она берёт вашу +кожаную перчатку+ и надевает её на левую руку.',
        'They put their leather boots called "Morning" on their feet.':
            'Они надевают свои кожаные сапоги "Morning" на ноги.',
        'You put your +backpack named "Wind"+ on your back.':
            'Вы закидываете свой +рюкзак "Wind"+ за спину.',
        'You put a pair of steel gauntlets on your hands.':
            'Вы надеваете пару стальных латных рукавиц на руки.',
        'You put two steel gauntlets on your hands.':
            'Вы надеваете 2 стальные латные рукавицы на руки.',
        'You put your bronze mail shirt on your body.':
            'Вы надеваете свою бронзовую кольчугу на тело.',
        'You put two copper bracelets on your arms.':
            'Вы надеваете 2 медных браслета на руки.',
        'You put your masterful +iron helm+ named "Fire and Ice" on your head.':
            'Вы надеваете свой +железный шлем+ "Fire and Ice" мастерской работы на голову.',
        'You put your +iron helm [2]+ on your head.':
            'Вы надеваете свой +железный шлем [2]+ на голову.',
        'You put your book called "Iron helm" on your head.':
            'Вы кладёте свою книгу "Iron helm" на голову.',
        'You put your key named "Boot" on your head.':
            'Вы кладёте свой ключ "Boot" на голову.',
        'You put your backpack containing a book called "Earth" on your back.':
            'Вы закидываете свой рюкзак с книгой "Earth" за спину.',
        'You put your +iron helm+ on your head.': 'Вы надеваете свой +железный шлем+ на голову.',
    })


def clipped_heads(g, f):
    phrases = ('железо коро', 'железо короткий ме', 'железо боев', 'железо боевой топо',
               'железная кирк', 'медный то', 'железный ко', 'железное копь', '+железная кирк+')
    for raw in phrases:
        assert not g[b'gear_phrase'](enc(raw), 5), raw
        assert not f('inventory_report', 'You take your ' + raw + '.'), raw
        assert not f('item_desc', 'This is a ' + raw + '.'), raw
    for raw, expected in {
        'железо короткий меч': 'железным коротким мечом',
        'железо боевой топор': 'железным боевым топором',
        'железная кирка': 'железной киркой',
        'медный топор': 'медным топором',
        'железное копьё': 'железным копьём',
        'кожа вомбата': 'кожей вомбата',
        'железо в слитках': 'железом в слитках',
        'Цабырма': 'Цабырма',
    }.items():
        result = g[b'gear_phrase'](enc(raw), 5)
        assert result and dec(result[0]) == expected, (raw, expected, result)
    print(len(phrases), 'clipped item heads left for the caller with the full label')


def raw_materials(g, f):
    events(f, {
        'You take your iron and her steel.': 'Вы берёте своё железо и её сталь.',
        'He takes his copper and your silver.': 'Он берёт свою медь и ваше серебро.',
        'You take your wood.': 'Вы берёте свою древесину.',
        'You take your oak wood and my pine wood.':
            'Вы берёте свою древесину дуба и мою древесину сосны.',
        'You take the apple and your apple wood.': 'Вы берёте яблоко и свою древесину яблони.',
        'You take your coconut and her coconut palm wood.':
            'Вы берёте свой кокос и её древесину кокосовой пальмы.',
        'You take your древесина кокосовой пальмы.': 'Вы берёте свою древесину кокосовой пальмы.',
        'You take your древесина дуба.': 'Вы берёте свою древесину дуба.',
        'She takes her petrified wood.': 'Она берёт своё окаменелое дерево.',
        'You take a log of oak wood.': 'Вы берёте бревно из дуба.',
        'You take the logs of pine.': 'Вы берёте брёвна из сосны.',
        'You take a bar of iron.': 'Вы берёте железный слиток.',
        'You take your iron in bars.': 'Вы берёте своё железо в слитках.',
        'You take her marble in blocks.': 'Вы берёте её мрамор в блоках.',
        'She takes your серебро в слитках.': 'Она берёт ваше серебро в слитках.',
        'You take a box containing iron and gold.': 'Вы берёте сундук с железом и золотом.',
        'You put your copper in his chest.': 'Вы кладёте свою медь в его сундук.',
        'You take your rock salt.': 'Вы берёте свою каменную соль.',
    })
    cards(f, {
        'This is iron.': 'Это железо.',
        'This is oak wood.': 'Это древесина дуба.',
        'This is palm wood from UnknownMod.': None,
        'This is a piece of UnknownMod.': None,
        'This is a branch of oak.': 'Это ветка дуба.',
    })
    counts = []
    for domain in (b'gear_solid', b'gear_wood'):
        checked = 0
        for raw, value in g[b'd'][domain].items():
            english, label = dec(raw), dec(value)
            if domain == b'gear_wood':
                if not english.endswith(' wood'):
                    continue
                if not label.startswith('древесина '):
                    label = 'древесина ' + dec(g[b'item_genitive'](value))
            for case in (1, 2, 4, 5):
                original = g[b'gear_phrase'](raw, case)
                native = g[b'gear_phrase'](enc(label), case)
                assert original and original[1] and native == original, (english, label, case, original, native)
            checked += 1
        counts.append(checked)
    assert counts == [273, 73], counts
    print(*counts, 'solid materials and kinds of wood, English and Russian in four cases')


def fibre_gender(f):
    events(f, {
        'You take your пенька.': 'Вы берёте свою пеньку.',
        'You take your конопля.': 'Вы берёте свою коноплю.',
        'You take your крапива.': 'Вы берёте свою крапиву.',
        'You take your hemp and put it into your pack.':
            'Вы берёте свою коноплю и кладёте её в рюкзак.',
        'She takes her крапива and gives it to you.': 'Она берёт свою крапиву и отдаёт вам.',
        'You take your лён and my хлопок.': 'Вы берёте свой лён и мой хлопок.',
        'You take your кенаф and your шёлк пещерного паука.':
            'Вы берёте свой кенаф и свой шёлк пещерного паука.',
        'You take your tunnel tube wood.': 'Вы берёте свою древесину туннельной трубки.',
        'You take your древесина туннельной трубки.': 'Вы берёте свою древесину туннельной трубки.',
    })


def prepared_catch(g, f):
    events(f, {
        'You take your сырая прудовая черепаха, \x0c.':
            'Вы берёте свою сырую прудовую черепаху (самка).',
        'You take your сырой прудовая черепаха, \x0b and put it into your pack.':
            'Вы берёте свою сырую прудовую черепаху (самец) и кладёте её в рюкзак.',
        'You take your raw прудовая черепаха, \x0c.':
            'Вы берёте свою неразделанную прудовую черепаху (самка).',
        'You take your сырой кальмар, \x0c.':
            'Вы берёте своего сырого кальмара (самка).',
        'You take your сушеный кальмар, \x0b.':
            'Вы берёте своего сушёного кальмара (самец).',
        'You take the bag containing a сырая прудовая черепаха, \x0c and a сушёный окунь, \x0b.':
            'Вы берёте мешок с сырой прудовой черепахой (самка) и сушёным окунем (самец).',
        'She takes her разделанная pond turtle, \x0c and gives it to me.':
            'Она берёт свою разделанную прудовую черепаху (самка) и отдаёт мне.',
        'You take your сырые прудовые черепахи.':
            'Вы берёте своих сырых прудовых черепах.',
        'You take your +сырой кальмар, \x0b+ [3].':
            'Вы берёте своего +сырого кальмара (самец)+ [3].',
        'You take your raw pond turtle, \x0c.':
            'Вы берёте свою неразделанную прудовую черепаху (самка).',
    })
    cards(f, {
        'Это пачка 22 сырая прудовая черепаха, \x0c.':
            'Сырая прудовая черепаха (самка). Здесь 22 порции.',
        'Это пачка 11 сушёный кальмар, \x0b.': 'Сушёный кальмар (самец). Здесь 11 порций.',
        'This is a stack of 21 prepared прудовая черепаха, \x0c.':
            'Разделанная прудовая черепаха (самка). Здесь 21 порция.',
        'This is a raw pond turtle, \x0c.': 'Это неразделанная прудовая черепаха (самка).',
    })
    count = 0
    for en, ru in g[b'd'][b'gear_fish'].items():
        en, ru = dec(en), dec(ru)
        for state, native in (('raw', 'неразделанный'), ('uncooked', 'сырой'),
                              ('dried', 'сушёный'), ('prepared', 'разделанный')):
            for mark in ('\x0b', '\x0c'):
                for case in (1, 2, 4, 5):
                    source = state + ' ' + en + ', ' + mark
                    expected = g[b'gear_phrase'](enc(source), case)
                    assert expected and (b'\x0b' not in expected[0] and b'\x0c' not in expected[0])
                    for label in (state + ' ' + ru, native + ' ' + ru, native + ' ' + en):
                        actual = g[b'gear_phrase'](enc(label + ', ' + mark), case)
                        assert actual == expected, (label, case, dec(expected[0]), actual)
                        count += 1
    assert count == 4032, count
    print(count, 'mixed preparations, four cases and both catch markers')


def glass_and_minerals(g, f):
    events(f, {
        'You take your glass and put it into your pack.':
            'Вы берёте своё стекло и кладёте его в рюкзак.',
        'She takes her green glass and my clear glass.':
            'Она берёт своё зелёное стекло и моё прозрачное стекло.',
        'You take your crystal glass.': 'Вы берёте свой хрусталь.',
        'You take your хрусталь and your стекло.': 'Вы берёте свой хрусталь и своё стекло.',
        'You take the bag containing green glass and crystal glass.':
            'Вы берёте мешок с зелёным стеклом и хрусталём.',
        'You take your raw crystal glass.': 'Вы берёте свой необработанный хрусталь.',
        'You take your raw green glass and raw clear glass.':
            'Вы берёте своё необработанное зелёное стекло и необработанное прозрачное стекло.',
        'You take your cut green glass and put it into your bag.':
            'Вы берёте своё огранённое зелёное стекло и кладёте его в мешок.',
        'You take a box containing amber, quartz and opal.':
            'Вы берёте сундук с янтарём, кварцем и опалом.',
        'You take your diamond and her pearl.': 'Вы берёте свой алмаз и её жемчуг.',
        'You take your jade, your garnet and your rock crystal.':
            'Вы берёте свой нефрит, свой гранат и свой горный хрусталь.',
        'You take a bag containing potash and lye.': 'Вы берёте мешок с поташом и щёлоком.',
        'You take your coal and your coke.': 'Вы берёте свой уголь и свой кокс.',
        'You take a bag containing charcoal and ash wood.':
            'Вы берёте мешок с древесным углём и древесиной ясеня.',
        'You take your ash log.': 'Вы берёте своё бревно из ясеня.',
        'He takes his flask filled with plant oil.': 'Он берёт свою флягу с растительным маслом.',
        'You take the bucket containing soapstone and dust.':
            'Вы берёте ведро с талькохлоритом и пылью.',
        'You take your raw adamantine.': 'Вы берёте свой необработанный адамантин.',
        'You take your metal and my silver.': 'Вы берёте свой металл и моё серебро.',
    })
    cards(f, {
        'This is clear glass.': 'Это прозрачное стекло.',
        'This is a clear glass ring.': 'Это кольцо из прозрачного стекла.',
        'This is a +green glass+ and a +crystal glass+.': 'Это +зелёное стекло+ и +хрусталь+.',
        'This is a bucket containing burning metal.': 'Это ведро с горящим металлом.',
    })
    checked = 0
    for raw, value in g[b'terms'][b'material'].items():
        # Trees and the stock catalogue have their own readings.
        if raw in (b'ash', b'nickel silver'):
            continue
        english, label = dec(raw), dec(value)
        for case in (1, 2, 4, 5):
            result = g[b'gear_phrase'](raw, case)
            assert result and result[1] and result == g[b'gear_phrase'](value, case), (english, label, case, result)
            if case == 5 and label != 'габбро':
                assert result[0] != value, (english, label)
        checked += 1
    print(checked, 'shared material names in four cases')


def ash_and_alloys(g, f):
    events(f, {
        'You take your ash and put it into your bag.': 'Вы берёте свою золу и кладёте её в мешок.',
        'You take a bag of ash.': 'Вы берёте мешок с золой.',
        'You take a bucket filled with ash.': 'Вы берёте ведро с золой.',
        'You take your wood ash.': 'Вы берёте свою древесную золу.',
        'You take your pearlash and your potash.': 'Вы берёте свой очищенный поташ и свой поташ.',
        'He takes his pressed potash.': 'Он берёт свой прессованный поташ.',
        'She takes her refined coal.': 'Она берёт свой очищенный уголь.',
        'You take a bar of ash.': 'Вы берёте брусок золы.',
        'You take the bag containing ash bars.': 'Вы берёте мешок с брусками золы.',
        'You take your ash logs.': 'Вы берёте свои брёвна из ясеня.',
        'You take a branch of ash.': 'Вы берёте ветку ясеня.',
        'You take your nickel silver.': 'Вы берёте свой нейзильбер.',
        'You take the nickel silver ring and nickel silver coin.':
            'Вы берёте нейзильберовое кольцо и нейзильберовую монету.',
        'You take a bar of nickel silver.': 'Вы берёте нейзильберовый слиток.',
        'You take your нейзильбер.': 'Вы берёте свой нейзильбер.',
    })
    cards(f, {
        'This is ash.': 'Это зола.',
        'This is an ash tree.': 'Это ясень.',
        'This is ash wood.': 'Это древесина ясеня.',
        'This is a nickel silver ring.': 'Это нейзильберовое кольцо.',
        'This is a bag containing ash and potash.': 'Это мешок с золой и поташом.',
    })
    assert dec(g[b'natural_item'](b'ash')[0]) == 'ясень'
    assert f('combat_text', 'They are caught in a cloud of ash!') == 'Они попадают в облако пепла!'


def ashes_and_trees(f):
    events(f, {
        'You take the ashes.': 'Вы берёте золу.',
        'You take a bag of ashes.': 'Вы берёте мешок с золой.',
        'You take a bag of wood ashes.': 'Вы берёте мешок с древесной золой.',
        'You take your wood ashes.': 'Вы берёте свою древесную золу.',
        'You take two ashes.': 'Вы берёте 2 ясеня.',
        'You take two ash trees.': 'Вы берёте 2 ясеня.',
        'You take your 2 oak trees.': 'Вы берёте свои 2 дуба.',
        'You take the ash.': 'Вы берёте золу.',
    })
    cards(f, {
        'These are ashes.': 'Это зола.',
        'This is a bag containing ashes.': 'Это мешок с золой.',
        'These are 22 birch trees.': 'Это 22 берёзы.',
        'These are 5 pine trees.': 'Это 5 сосен.',
        'These are 2 apple trees.': 'Это 2 яблони.',
        'These are almond trees.': 'Это миндальные деревья.',
        'These are mango trees.': 'Это деревья манго.',
    })


def marked_titles(g, f):
    events(f, {
        'You take a +iron sword+ named "Fire and Ice".':
            'Вы берёте +железный меч+ "Fire and Ice".',
        'You take the *iron sword* called "Cloud and Sun".':
            'Вы берёте *железный меч* "Cloud and Sun".',
        'You take your +iron pick+ named "Ice and Snow" and she gives it to him.':
            'Вы берёте свою +железную кирку+ "Ice and Snow", и она отдаёт её ему.',
        'You take a masterful iron sword named "Fire and Ice".':
            'Вы берёте железный меч "Fire and Ice" мастерской работы.',
        'You take an exceptional book "Worlds and Wonders".':
            'Вы берёте книгу "Worlds and Wonders" исключительного качества.',
        'You take two books titled "Fire and Ice".': 'Вы берёте 2 книги "Fire and Ice".',
        'You take a bag containing a +book+ named "Fire and Ice".':
            'Вы берёте мешок с +книгой+ "Fire and Ice".',
        'You take your iron sword called "Cut and Thrust".':
            'Вы берёте свой железный меч "Cut and Thrust".',
        'You take his artifact "The Crown and the Shield".':
            'Вы берёте его артефакт "The Crown and the Shield".',
        'She takes her weapon named "Dawn" and gives it to you.':
            'Она берёт своё оружие "Dawn" и отдаёт вам.',
        'You take your book "Fire and Ice" and her book "Storm and Sea".':
            'Вы берёте свою книгу "Fire and Ice" и её книгу "Storm and Sea".',
        'You take your +book+ "Ice and Snow" and open it.':
            'Вы берёте свою +книгу+ "Ice and Snow" и открываете её.',
    })
    cards(f, {
        'This is a +iron sword+ named "Fire and Ice".': 'Это +железный меч+ "Fire and Ice".',
        'This is a masterful +iron pick+ named "Ice and Snow" created by Urist and Domas.':
            'Это +железная кирка+ "Ice and Snow" мастерской работы. Создатель — Urist and Domas.',
        'This is a masterful book called "Earth. Part 1" and a masterful +book+ named "Wind".':
            'Это книга "Earth. Part 1" мастерской работы и +книга+ "Wind" мастерской работы.',
        'This is a masterful +book named "Fire and Ice"+ created by Domas and Bim.':
            'Это +книга "Fire and Ice"+ мастерской работы. Создатель — Domas and Bim.',
        'This is a +book+ "Ice and Snow".': 'Это +книга+ "Ice and Snow".',
        'This is an iron weapon named "Dawn".': 'Это железное оружие "Dawn".',
        'This is a book entitled «Сказание и грозы».': 'Это книга «Сказание и грозы».',
    })
    for bad in ('You take +UnknownMod+ named "Ice and Snow".', 'You take +book* named "Ice and Snow".',
                'You take a book named "Broken title.', 'You take "Caves and Gardens".'):
        assert not f('inventory_report', bad), bad
    print('Unknown objects and incomplete titles left intact')


def early_journal(lua, g):
    """Replay new parent messages over two saved empty-preview layouts."""
    examples = {
        'He takes his iron flask and she gives it to you.':
            'Он берёт свою железную флягу, и она отдаёт её вам.',
        'She takes your +book+ named "Ice and Snow".': 'Она берёт вашу +книгу+ "Ice and Snow".',
        'I take my iron flask and put it in my pack.': 'Я беру свою железную флягу и кладу её в рюкзак.',
        'The goblin pulls off the leather glove and puts it in the backpack.':
            'Гоблин снимает кожаную перчатку и кладёт её в рюкзак.',
        'They take their torches and put them into their backpacks.':
            'Они берут свои факелы и кладут их в рюкзаки.',
        'We take our boots and put them on.': 'Мы берём свои сапоги и надеваем их.',
        'You take a +iron sword+ named "Fire and Ice".': 'Вы берёте +железный меч+ "Fire and Ice".',
        'You take your iron pick.': 'Вы берёте свою железную кирку.',
        'She takes a +UnknownMod+.': 'She takes a +UnknownMod+.',
        'The goblin does something else.': 'The goblin does something else.',
    }
    vector = lua.execute(b"""
        return function(...)
            local rows={n=select('#',...)}
            for i=1,rows.n do rows[i-1]={parent={text=select(i,...)},str=''} end
            return setmetatable(rows,{__len=function(t) return t.n end})
        end
    """)
    for trial in ('playBagL1', 'playBagWideL1'):
        head, *page = read(W / 'screens' / trial / 'logEarly.txt').split('\n')
        w, h = map(int, head.split()[:3:2])
        x = w // 2 - 49
        sources = list(examples)
        for start in range(0, len(sources), 2):
            events = sources[start:start + 2]
            for swap in (False, True):
                parents = events[::-1] if swap else events
                rows = vector(*map(enc, parents))
                screen = [enc(row.ljust(w)) for row in page[:h]]
                expected = screen.copy()
                for i, source in enumerate(events):
                    shown = enc(source)
                    result = shown if swap else enc(examples[source])
                    for y in (7 + i, h - 8 + i):
                        def replace(base, msg):
                            off = (w - len(msg) - 1) // 2 - x if y < 9 else 0
                            return base[:x] + (b' ' * off + msg).ljust(98) + base[x+98:]
                        expected[y] = replace(screen[y], result)
                        screen[y] = replace(screen[y], shown)

                def text(col, y, length):
                    return screen[y][col:col+length]

                def paint(col, y, old, new, *sampling):
                    assert text(col, y, len(old)) == old and y in (7, 8, h-8, h-7)
                    new = new.ljust(len(old))
                    screen[y] = screen[y][:col] + new + screen[y][col+len(new):]

                for _ in range(2):
                    g[b'inventory_feedback'](rows, rows, w, h, text, paint)
                    diff = [(i, dec(a).strip(), dec(b).strip()) for i, (a, b) in enumerate(zip(screen, expected)) if a != b]
                    assert not diff, (trial, swap, diff[:1])
                    assert all(rows[i][b'parent'][b'text'] == enc(s) and rows[i][b'str'] == b''
                               for i, s in enumerate(parents))
        print(trial, len(examples), 'injected actions, centered HUD and journal, wrong parents and redraw')


def beliefs(f):
    warning = ' (вопреки вашим убеждениям)'
    labels = set()
    for value in range(33):
        for stance, level, title in (
            ('value', 11, 'значение'), ('nuances', 0, 'нюансы'), ('worthlessness', -11, 'бесполезность'),
        ):
            plain = f('belief_statement', 'State', value, level)
            assert plain and plain not in labels, (value, level, plain)
            labels.add(plain)
            for raw in ('State the ' + stance + ' of law (not your values)',
                        'Высказать ' + title + ' of law (не ваши ценности)'):
                actual = f('belief_statement', raw, value, -level)
                assert actual == plain + warning and len(actual) <= 80, (raw, actual)
            assert f('belief_statement', plain + warning, value, level) == plain + warning
        for level in (-10, 10):
            assert f('belief_statement', 'State', value, level) == f('belief_statement', 'State', value, 0)
    print(len(labels), 'unique belief choices and independent warnings')


def belief_replays(g, tr):
    """A specific statement overrides a numeric hint, including on the next pass."""
    examples = {
        'State the worthlessness of law (not your values)':
            'Заявить, что законы бесполезны (вопреки вашим убеждениям)',
        'Высказать значение of law (не ваши ценности)':
            'Сказать, что закон надо чтить (вопреки вашим убеждениям)',
        'State the nuances of law': 'Обсудить, всегда ли нужно следовать закону',
    }
    choice = tr[b'choice_option']
    for (raw, expected), hint in zip(examples.items(), (11, -11, 30)):
        first = choice(enc(raw), 198, 0, hint)
        again = choice(first[0], 198, 0, hint)
        assert first[0] == enc(expected) and again == first, (raw, dec(first[0]), dec(again[0]))
    checked = 0
    for value in range(33):
        for level in (-11, 0, 11):
            for tail in ('', ' (not your values)', ' (не ваши ценности)', ' (вопреки вашим убеждениям)'):
                initial = g[b'belief'](enc('State' + tail), value, level)
                plain = dec(initial[0]).split(' (вопреки вашим убеждениям)')[0]
                for hint in (-30, -10, 0, 10, 30):
                    raw = enc(plain + tail)
                    assert g[b'belief'](raw, value, hint) == initial, (plain, value, hint)
                    assert choice(raw, 198, value, hint) == initial, (plain, value, hint)
                    checked += 1
    assert checked == 1980
    print(checked, 'repeated belief statements, warnings and search terms')


def archived_choices(g):
    checked = longest = 0
    for source in (W / 'screens').glob('*/choiceDataMeta.txt'):
        for line in read(source).splitlines():
            fields = line.split('\t')
            if len(fields) < 9 or fields[3] != '198':
                continue
            value, level = map(int, fields[4:6])
            raw = fields[8].replace('|', ' ').strip()
            label, action, words = map(dec, g[b'belief'](enc(raw), value, level))
            assert len(label) <= 80 and not re.search('[a-zA-Z]', label + action + words), (source, raw)
            assert g[b'belief'](enc(label), value, level) == (enc(label), enc(action), enc(words))
            contrary = any(s in raw for s in ('(не ваши ценности)', '(not your values)', '(вопреки вашим убеждениям)'))
            assert label.endswith(' (вопреки вашим убеждениям)') == contrary, raw
            checked += 1
            longest = max(longest, len(label))
    assert checked >= 99
    print(checked, 'saved dialogue choices, longest', longest)


def archived_modifiers(g, f):
    """Translate either half of a known modifier in actual DF sentences."""
    app = {dec(k): v for k, v in g[b'd'][b'app'].items()}
    degrees = {k.split(' ', 1)[0] for k in app if k.endswith(' narrow')}
    shapes = sorted((k for k in app if ' ' not in k or k == 'splayed out'), key=len, reverse=True)
    pattern = re.compile(r'(?<![a-z-])(' + '|'.join(sorted(degrees)) + ') (' +
                         '|'.join(map(re.escape, shapes)) + r')(?![a-z-])')
    examples = set()
    for folder in (W / 'screens').glob('advUI*Raw*'):
        source = folder / ('lookSource.txt' if 'Look' in folder.name else 'stories.txt')
        if not source.exists():
            continue
        for line in read(source).splitlines():
            key, sex, field = line.split('\t', 2)
            if key != 'appearance_text':
                continue
            for sentence in ' '.join(field.replace('|', ' ').split()).split('. '):
                if sentence.startswith(('Her ', 'His ', 'Its ')):
                    examples.add((sentence.rstrip('.') + '.', int(sex)))
    checks = 0
    for source, sex in sorted(examples):
        expected = f('appearance_text', source, sex)
        for match in pattern.finditer(source):
            adverb, shape = match.groups()
            local = dec(g[b'render'](app[adverb + ' narrow'], 1, 1)).split(' ')[0]
            variants = {local + ' ' + shape}
            for gender in range(1, 5):
                word = dec(g[b'render'](app[shape], gender, gender))
                variants.update((local + ' ' + word, adverb + ' ' + word))
            for part in sorted(variants):
                mixed = source[:match.start()] + part + source[match.end():]
                actual = f('appearance_text', mixed, sex)
                assert actual == expected and not re.search('[a-zA-Z{}]', actual), (
                    source, mixed, expected, actual)
                checks += 1
    assert checks >= 10000, checks
    print(checks, 'mixed modifiers in archived portraits, with original word order')


def clause_combinations(g, f):
    """Compare partial translations with DF's full source, including internal conjunctions."""
    checks = 0
    for gender, (sex, subj, pos, obj, pron) in enumerate((
        (1, 'he', 'his', 'him', 'он'), (0, 'she', 'her', 'her', 'она'), (-1, 'it', 'its', 'it', 'оно')
    ), 1):
        tags = {'p': subj, 'pos': pos, 'obj': obj, 'refl': obj + 'self', 'X': 'craft'}

        def predicates(key):
            return {re.sub(r'\{(\w+)\}', lambda m: tags[m[1]], dec(raw)): dec(g[b'render'](ru, gender))
                    for raw, ru in g[b'd'][enc(key)].items()}

        def verify(key, source, *variants):
            nonlocal checks
            expected = f(key, source + '.', sex)
            assert expected and not re.search('[a-zA-Z{}]', expected), (source, expected)
            for mixed in variants:
                actual = f(key, mixed + '.', -1)
                assert actual == expected, (source, mixed, expected, actual)
                checks += 1

        values = predicates('value')
        head, native = subj.capitalize() + ' ', pron.capitalize() + ' '
        for part, ru in values.items():
            other = 'values knowledge' if 'family' in part else 'values family'
            for key, en, prefix in (
                ('personal_values_text', head + 'personally ', 'Лично ' + pron + ' '),
                ('civ_values_text', 'Like others in ' + pos + ' culture, ' + subj + ' ',
                 'Как и большинство соотечественников, ' + pron + ' '),
            ):
                verify(key, en + part + ' and ' + other,
                       prefix + part + ' and ' + other, en + ru + ' и ' + other,
                       prefix + ru + ' and ' + other, en + part + ' и ' + values[other],
                       en + ru + ' and ' + other, en + part + ' and ' + values[other])
        conflict = subj + ' is bothered by this since ' + subj + ' values friendship'
        translated = predicates('conflict')[conflict]
        for part, ru in predicates('facet').items():
            verify('personality_text', head + part + ', though ' + conflict,
                   head + ru + ', though ' + conflict, head + part + ', хотя ' + translated,
                   native + ru + ', though ' + conflict, native + part + ', хотя ' + translated)
        end = ', and this dream was realized'
        for part, ru in predicates('dream').items():
            verify('personality_text', head + part + end, head + ru + end, native + part + end)
    assert checks >= 12192, checks
    print(checks, 'mixed predicates matched their full sources')


def recent_profiles(f):
    """Re-read complete Russian text and compare each visible row with its own DF box."""
    from test_adv_ui_mind import valid

    trials = ('mind114DwarfA', 'MindElf1114R', 'MindHuman2114R', 'MindHuman2114RB',
              'MindGoblin2114R', 'MindGoblin2114RB', 'MindRealm1114R', 'MindRealm1114RB',
              'look114DwarfA', 'LookElf2114R', 'LookGoblin2114R', 'LookHuman2114R')
    fields = visible = frames = 0
    for trial in trials:
        p = W / 'screens' / trial
        look = trial.lower().startswith('look')
        profiles = []
        for line in read(p / ('lookSource.txt' if look else 'stories.txt')).splitlines():
            key, sex, field = line.split('\t', 2)
            if key == 'appearance_text':
                profiles.append({})
            blocks = field.split('|')
            assert key not in profiles[-1], (trial, len(profiles), key)
            profiles[-1][key] = blocks
            source = ' '.join(' '.join(blocks).split())
            result = f(key, source, int(sex))
            # The species description may occupy a separate paragraph.
            assert valid(result) and ' '.join(result.split()) == source, (
                trial, len(profiles) - 1, key, source, result)
            fields += 1
        assert len(profiles) == 161
        prefix = 'look' if look else 'mind'
        samples = [(prefix + str(i), i) for i in range(0, 161, 40)]
        if not look:
            samples.append(('appearance', 0))
        for tag, idx in samples:
            header, *page = read(p / (tag + '.txt')).split('\n')
            assert header.startswith('160 x 66 '), (trial, tag, header)
            if look or tag == 'appearance':
                keys, x, width = ('appearance_text',), 41, 80
            else:
                keys = ('personal_values_text', 'personality_text', 'civ_values_text')
                x, width = 16, 75
            lines = [row.strip() for key in keys for row in profiles[idx].get(key, [])]
            # Rows after the 31st require scrolling. They are checked as text above.
            actual = [row[x:x + width].strip() for row in page[17:48]]
            assert actual == (lines + [''] * 31)[:31], (trial, tag, idx, actual, lines)
            frames += 1
            visible += sum(bool(row) for row in actual)
    assert (fields, frames, visible) == (7386, 68, 912), (fields, frames, visible)
    print(fields, 'fields in 1932 profiles,', visible, 'visible lines on', frames, 'saved screens')


def archive(f):
    """Compare saved DF text boxes with partially translated rows on the old screens."""
    def clean(raw):
        return ' '.join(raw.split())

    mind = ('Dwarf1', 'Elf1', 'Goblin1', 'Goblin2', 'Human1', 'Human2', 'Realm1')
    looks = ('Dwarf2', 'Elf2', 'Elf80A', 'Goblin2', 'Human2')
    count = mixed = 0
    for mode, races in [('Mind', mind), ('Look', looks)]:
        for race in races:
            p = W / 'screens' / ('advUI' + mode + 'Raw' + race)
            rows = read(p / ('stories.txt' if mode == 'Mind' else 'lookSource.txt'))
            profiles = []
            for line in rows.splitlines():
                key, sex, raw = line.split('\t')
                if key == 'appearance_text':
                    profiles.append({})
                blocks = raw.split('|')
                source = clean(' '.join(blocks))
                result = f(key, source, int(sex))
                assert result and not re.search(r'[a-zA-Z{}]', result), (p.name, key, result)
                profiles[-1][key] = int(sex), blocks, source, result
            assert len(profiles) == 161
            count += len(profiles)
            samples = [(mode.lower() + str(i), i) for i in range(0, 161, 40)]
            if mode == 'Mind':
                samples.append(('appearance', 0))
                if race == 'Goblin2':
                    samples.append(('locatorTop', 8))
            for frame, index in samples:
                page = read(p / (frame + '.txt')).split('\n')[1:]
                look = frame.startswith(('look', 'appearance'))
                fields = ('appearance_text',) if look else (
                    'personal_values_text', 'personality_text', 'civ_values_text')
                y = 17
                for key in fields:
                    if key not in profiles[index]:
                        continue
                    sex, blocks, source, expected = profiles[index][key]
                    # The right column is a list of needs. Below row 47
                    # keep the original continuation of a clipped sentence.
                    visible = blocks.copy()
                    for j, row in enumerate(page[y:48]):
                        if j >= len(blocks):
                            break
                        body = row if look else row[:110]
                        text = re.split(r' {4,}', body.strip(), maxsplit=1)[0]
                        if text:
                            visible[j] = text
                    y += len(blocks)
                    partial = clean(' '.join(visible))
                    if partial != source:
                        actual = f(key, partial, sex)
                        assert actual == expected, (p.name, frame, key, partial, expected, actual)
                        mixed += 1
    assert mixed == 66, mixed
    print(count, 'archived profiles,', mixed, 'mixed fields match their source translations')


if __name__ == '__main__':
    lua, grammar, handlers, translate = initial()
    shared_creature_forms(grammar)
    controls(translate)
    actors(translate)
    stable_reports(translate)
    paired_links(translate)
    tools_and_contents(translate)
    recipients(translate)
    references(translate)
    sequences(translate)
    appearance(translate)
    portrait_owners(translate)
    portrait_palette(grammar, translate)
    degree_words(translate)
    traits(translate)
    values(translate)
    mixed_predicates(translate)
    speakers(translate)
    other_modes(translate)
    jewels(translate)
    components(translate)
    counted_components(translate)
    ordinary_parts(grammar, translate)
    gear_rows(grammar, translate)
    quality_marks(grammar, translate)
    pairs(translate)
    pair_counts(grammar, translate)
    contents(translate)
    craftsmanship(translate)
    named_works(translate)
    explicit_stacks(translate)
    bundles(translate)
    marked_bundles(translate)
    woven_labels(translate)
    plain_colours(grammar, translate)
    copies_and_notes(translate)
    quantities(translate)
    compound_counts(translate)
    pieces(translate)
    plant_parts(translate)
    crop_counts(translate)
    crop_names(translate)
    small_gear(grammar, translate)
    picking_up(grammar, translate)
    containers(translate)
    worn_items(grammar, translate)
    sized_clothing(grammar, translate)
    inlaid_cards(grammar, translate)
    relic_tissues(grammar, translate)
    material_sources(translate)
    shell_materials(grammar, translate)
    ornaments(translate)
    nested_items(grammar, translate)
    liquid_lists(translate)
    counted_vessels(grammar, translate)
    titled_vessels(translate)
    native_carrying(translate)
    picking_crops(translate)
    heating(grammar, translate)
    titles_in_reports(grammar, translate)
    native_consumables(translate)
    additional_profiles(translate)
    eye_materials(grammar, translate)
    russian_labels(grammar, translate)
    catches(grammar, translate)
    unworked_glass(grammar, translate)
    inventory_help(lua, handlers)
    ranks(translate)
    container_references(translate)
    several_people(translate)
    closing_containers(translate)
    partitive_items(translate)
    chosen_members(translate)
    pewter_and_rings(translate)
    storage_names(translate)
    shared_parts(grammar, translate)
    intervening_actions(translate)
    repeated_targets(translate)
    distributed_items(translate)
    emphatic_owners(translate)
    independent_owners(translate)
    swapped_items(translate)
    occupations(grammar, translate)
    office_names(grammar, translate)
    body_slots(grammar, translate)
    fastenings(translate)
    wear_locations(translate)
    family_recipients(translate)
    family_groups(translate)
    family_grid(translate)
    marked_containers(grammar, translate)
    artisans(translate)
    combined_work(translate)
    marked_prepositions(translate)
    carrying_places(translate)
    pronoun_actions(translate)
    member_references(translate)
    named_garments(translate)
    clipped_heads(grammar, translate)
    raw_materials(grammar, translate)
    fibre_gender(translate)
    glass_and_minerals(grammar, translate)
    prepared_catch(grammar, translate)
    ash_and_alloys(grammar, translate)
    ashes_and_trees(translate)
    marked_titles(grammar, translate)
    beliefs(translate)
    belief_replays(grammar, handlers)
    if '--archive' in sys.argv:
        archive(translate)
        archived_modifiers(grammar, translate)
        clause_combinations(grammar, translate)
        recent_profiles(translate)
        archived_choices(grammar)
        archived_inventory(lua, handlers)
        archived_story_glyphs(translate)
        archived_card_edge(lua, grammar, translate)
        archived_pickups(lua, handlers)
        archived_natural_names(grammar)
        archived_shells(grammar)
        group_agreement(grammar, translate)
        instrument_forms(grammar)
        archived_items(grammar, translate)
        archived_descriptions(grammar, translate)
        early_journal(lua, grammar)

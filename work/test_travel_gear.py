"""English saves, mixed native strings and Russian Adventure Mode messages."""
import re
import sys
from common import W, BUILD, read, enc, dec, rows
from test_adventure_text import initial


def definitions(root):
    names = {}
    for path in sorted((root / 'data/vanilla/vanilla_items/objects').glob('item*.txt')):
        for item in re.split(r'\[ITEM_[A-Z]+:', read(path))[1:]:
            key = item.split(']')[0]
            assert key not in names, key
            words = re.search(r'\[NAME:([^\]]+)', item)[1].split(':')
            style = re.findall(r'\[ADJECTIVE:([^\]]+)', item)
            names[key] = words, style[0] + ' ' if style else ''
    return names


def check_items(g):
    def label(s):
        value = g[b'supply_text'](enc(s))
        assert value and not re.search(b'[a-zA-Z]', value), (s, dec(value or b''))
        return dec(value)

    original = definitions(W / 'staging/english')
    local = definitions(BUILD)
    assert original.keys() == local.keys() and len(local) == 112
    for key, (words, style) in original.items():
        for word, translated in zip(words, local[key][0], strict=True):
            assert label(word) == translated, (key, word, translated, label(word))
            for name in {style + 'iron ' + word, 'iron ' + style + word, style + word}:
                label(name)
    for group, count in [('gear_solid', 273), ('gear_wood', 146), ('stain_species', 1762), ('gear_limb', 655)]:
        pairs = list(g[b'd'][enc(group)].items())
        assert len(pairs) == count, (group, len(pairs))
        for key, value in pairs:
            if group == 'gear_limb':
                # The inventory uses shorter common names for these raw terms.
                body, _ = g[b'encounters'][b'body'](key)
                expected = {'upper body': 'верхняя часть тела', 'lower body': 'нижняя часть тела',
                            'mouths': 'рты'}.get(dec(key), dec(value))
                assert dec(body) == expected, (key, expected, dec(body))
            elif group == 'stain_species':
                assert label(dec(key) + ' leather glove').startswith('перчатка из кожи '), key
            else:
                assert 'перчатка' in label(dec(key) + ' glove'), key
    for group, stack in [('gear_fish', ''), ('gear_fish_many', ' [5]')]:
        fish = list(g[b'd'][enc(group)].items())
        assert len(fish) == 42
        for key, value in fish:
            for prep in ('', 'raw ', 'prepared '):
                assert label(prep + dec(key) + stack).endswith(dec(value) + stack), (key, prep, stack)
    shapes = list(g[b'd'][b'gem_shape'].items())
    assert len(shapes) == 22
    for shape, translated in shapes:
        title = dec(shape) + ' ruby' + ('' if shape.endswith(b' cut') else ' cabochon')
        assert dec(translated) in label(title), title
    gems = 'data/vanilla/vanilla_materials/objects/inorganic_stone_gem.txt'
    pattern = r'\[IS_GEM:([^:\]]+):([^:\]]+)'
    english = re.findall(pattern, read(W / 'staging/english' / gems))
    russian = re.findall(pattern, read(BUILD / gems))
    assert len(english) == len(russian) == 127
    for (one, many), (sg, pl) in zip(english, russian, strict=True):
        if many == 'STP':
            many = one + 's'
        assert label('rough ' + one).endswith(sg), one
        assert label('large ' + one).endswith(sg), one
        assert label('rose cut ' + many) == pl + ' огранки «роза»', many
        assert label('oval ' + one + ' cabochon').startswith('овальный кабошон из '), one
    for source, target in [
            ('reindeer leather trousers', 'штаны из кожи северного оленя'),
            ('северный кожа оленя штаны', 'штаны из кожи северного оленя'),
            ('oaken bow', 'лук из дуба'), ('oak bow', 'лук из дуба'),
            ('steel short sword', 'стальной короткий меч'),
            ('large, serrated iron disc', 'большой зубчатый железный диск'),
            ('pig tail trousers', 'штаны из волокон свинохвоста'),
            ('pig tail paper sheet', 'лист бумаги из волокон свинохвоста'),
            ('apple seeds', 'семена яблока'), ('apple wood bow', 'лук из древесины яблони'),
            ('peach leaves', 'листья персика'), ('wolf skull', 'череп волка'),
            ('left iron gauntlet', 'железная левая латная рукавица'),
            ('iron left gauntlet', 'железная левая латная рукавица'),
            ('bar of iron', 'железный слиток'), ('block of granite', 'гранитный блок'),
            ('hen eggs [3]', 'яйца курицы [3]'), ('cow meat', 'мясо коровы'),
            ('cow milk', 'молоко коровы'), ('plump helmet', 'толстошлемник')]:
        assert label(source) == target, (source, label(source))
    assert not g[b'supply_text'](b'UnknownMod UntranslatedRelic')


EVENTS = [
    ('You pick up your iron arrows [3].', 'Вы подбираете свои железные стрелы [3].'),
    ('You put your steel dagger in his backpack.', 'Вы кладёте свой стальной кинжал в его рюкзак.'),
    ('She takes your copper mace.', 'Она берёт вашу медную булаву.'),
    ('He gives you his bronze shield.', 'Он отдаёт вам свой бронзовый щит.'),
    ('You give her the steel pick.', 'Вы отдаёте ей стальную кирку.'),
    ('You fill your waterskin with water.', 'Вы наполняете свой бурдюк водой.'),
    ('You pick up the iron arrow and put it in your quiver.', 'Вы подбираете железную стрелу и кладёте в колчан.'),
    ('You drop +iron pick+.', 'Вы бросаете на землю +железную кирку+.'),
    ('You drop +iron box+.', 'Вы бросаете на землю +железный сундук+.'),
    ('You talk to her.', 'Вы говорите с ней.'), ('They follow you.', 'Они следуют за вами.'),
    ('You see yourself.', 'Вы видите себя.'), ('He helps himself.', 'Он помогает себе.'),
    ('I give him my iron shield.', 'Я отдаю ему свой железный щит.'),
    ('We pick up our copper mace.', 'Мы подбираем свою медную булаву.'),
    ('They drop their iron spear.', 'Они бросают на землю своё железное копьё.'),
    ('It attacks you.', 'Оно атакует вас.'), ('We stand up.', 'Мы встаём.'),
    ('You speak to them.', 'Вы обращаетесь к ним.'), ('You join him.', 'Вы присоединяетесь к нему.'),
    ('You take it from her.', 'Вы берёте это у неё.'), ('He talks to me.', 'Он говорит со мной.'),
    ('They put their boots on.', 'Они надевают свои сапоги.'),
    ('You run east.', 'Вы бежите на восток.'), ('I run.', 'Я бегу.'),
    ('You begin to climb.', 'Вы начинаете карабкаться.'), ('She runs away.', 'Она убегает.'),
    ('They stop sneaking.', 'Они перестают красться.'),
    ('She picks up a raw cave fish.', 'Она подбирает неразделанную пещерную рыбу.'),
    ('You pick up your rough emerald.', 'Вы подбираете свой неогранённый изумруд.'),
    ('The farmer says: Wait here.', 'Фермер: Подождите здесь.'),
    ('A distant voice: Who are you?', 'Голос издали: Кто вы?'),
    ('The королева-консорт Тикут Ликотэстил: Пока я выслеживаю добычу в краю под названием Гранитный Холм, на моём счету уже five — пещерные драконы.',
     'Королева-консорт Тикут Ликотэстил: Охочусь в краю «Гранитный Холм». На моём счету уже 5 пещерных драконов.'),
    ('They attack you but You dodge!', 'Они атакуют вас, но вы уклоняетесь!'),
    ('You dodge away from The flying iron bolt!', 'Вы уклоняетесь от железного болта!'),
    ('You put on your wool shirt.', 'Вы надеваете свою шерстяную рубаху.'),
    ('You drink the water.', 'Вы выпиваете воду.'),
    ('You take the iron arrow from your quiver.', 'Вы берёте железную стрелу из колчана.'),
    ('She gives her steel pick to you.', 'Она отдаёт вам свою стальную кирку.'),
    ('He: Follow me!  Join her.', 'Он: Следуйте за мной! Присоединяйтесь к ней.'),
    ('They shout: Wait for me!', 'Они кричат: Подождите меня!'),
    ('Your right hand is broken.', 'Ваша правая кисть сломана.'),
    ('Your waterskin is empty.', 'Ваш бурдюк пуст.'),
    ('The farmer stabs you in the right hand with his iron dagger!', 'Фермер колет вас железным кинжалом в правую кисть!'),
    ('You stab him in the right hand with your iron dagger, tearing the muscle!',
     'Вы колете его железным кинжалом в правую кисть, надрывая мышцу!'),
    ('She jumps away from The spinning iron spear!', 'Она отпрыгивает от вращающегося железного копья!'),
    ('Flying медный болт бьёт генерал Зулбан Кибурмим в правую голень, разрывая the мышца and bruising the кость through the xсеверный кожа оленя штаныx!',
     'Медный болт попадает генералу (Зулбан Кибурмим) в правую голень, надрывая мышцу и ушибая кость сквозь xштаны из кожи северного оленяx!'),
    ('В легендах говорится о a сокровищницу, Отзывчивые Состязания, where the хамелеоноподобное чудище Собус Ученоаббатствова — Беспощадный смогли вырвать her силу у Подземного мира, призвав her истинное имя.',
     'В легендах упоминается убежище «Отзывчивые Состязания». Там хамелеоноподобное чудище Собус Ученоаббатствова — Беспощадный обретает силу Преисподней, произнеся своё истинное имя.'),
]


# The game draws some materials and all fish names itself. Check those
# against the native dictionary as well as names composed by the overlay.
def catalog(h, trial):
    offers = [row.split('\t') for row in read(W / 'screens' / trial / 'offers.txt').splitlines()]
    metals = {v[9] for v in offers if v[1] == '5'}
    native = dict(rows('dictionary', BUILD))
    n = 0
    data = {}
    for row in offers:
        category, kind = int(row[1]), row[3]
        values = row[8:15]
        if kind == 'GOBLET' and row[9] in metals:
            values[-1] = 'metal'
        v = h[b'supply_label'](category, enc(kind), *(enc(s) for s in values))
        if v:
            label = dec(v)
            n += 1
        else:
            word = row[10] if kind == 'FISH' else row[8]
            if kind == 'ROUGH' and word.endswith(' glass'):
                word = 'raw ' + word
            label = native.get(word, word)
        assert label and not re.search('[a-zA-Z]', label), (trial, row, label)
        idx = category, int(row[2])
        assert idx not in data, idx
        data[idx] = label
    print(trial, len(data), 'catalogue entries,', n, 'generated,', len(data)-n, 'native')
    return data


def reload_bar(h):
    for source, expected in [('Загрузить am2o', 'Зарядка     2 '), ('Загрузить a12o', 'Зарядка    12 '),
                             ('Загрузить ammo', 'Зарядка       '), ('Загрузить игру', 'Загрузить игру')]:
        row = bytearray(enc(source))
        def text(x, y, width):
            assert y == 11 and 1 <= x and x - 1 + width <= len(row)
            return bytes(row[x - 1:x - 1 + width])
        def paint(x, y, old, new):
            assert text(x, y, len(old)) == old and not re.search(rb'\d', old)
            row[x - 1:x - 1 + len(old)] = new.ljust(len(old))
        for _ in range(2):
            h[b'reload_bar'](text, paint)
            assert dec(bytes(row)) == expected, (source, dec(bytes(row)))


def pronouns(g):
    forms = {
        'I': 'я меня мне меня мной мне', 'we': 'мы нас нам нас нами нас',
        'you': 'вы вас вам вас вами вас', 'thou': 'ты тебя тебе тебя тобой тебе',
        'he': 'он его ему его им нём', 'she': 'она её ей её ей ней',
        'it': 'оно его ему его им нём', 'they': 'они их им их ими них',
        'someone': 'кто-то кого-то кому-то кого-то кем-то ком-то',
        'something': 'что-то чего-то чему-то что-то чем-то чём-то',
        'everyone': 'все всех всем всех всеми всех',
    }
    for key, expected in forms.items():
        for case, word in enumerate(expected.split(), 1):
            assert dec(g[b'personal'](enc(key), case, False)) == word
    for key, forms in [('him', 'него нему него ним'), ('her', 'неё ней неё ней'),
                       ('them', 'них ним них ними'), ('us', 'нас нам нас нами')]:
        for case, word in enumerate(forms.split(), 2):
            assert dec(g[b'personal'](enc(key), case, True)) == word
    for key in ('myself', 'yourself', 'yourselves', 'himself', 'herself', 'itself', 'ourselves', 'themselves'):
        for case, word in enumerate('себя себе себя собой себе'.split(), 2):
            assert dec(g[b'personal'](enc(key), case)) == word
    for key, forms in [('my', 'мой мою моё мои'), ('our', 'наш нашу наше наши'),
                       ('your', 'ваш вашу ваше ваши'), ('self', 'свой свою своё свои'),
                       ('his', 'его '*4), ('her', 'её '*4), ('its', 'его '*4), ('their', 'их '*4)]:
        for gender, word in enumerate(forms.split(), 1):
            assert dec(g[b'possessive'](enc(key), gender, 4)) == word
    assert 'I' not in dict(rows('dictionary', BUILD)), 'Keep the keyboard shortcut'


def check(trials):
    _, g, h, f = initial()
    check_items(g)
    pronouns(g)
    reload_bar(h)
    if trials:
        inventories = [catalog(h, trial) for trial in trials]
        assert len(inventories[0]) == 10359
        assert all(options == inventories[0] for options in inventories)
    for source, target in EVENTS:
        translated = f('announcement', source, False)
        assert translated == target, (source, target, translated)
        assert f('announcement', translated, False) == target, target
    title = 'Книга «You pick up your iron arrows [3].»'
    assert f('announcement', title, False) == title
    assert f('near_action', 'Talk to him (East)', 54) == 'Поговорить с ним (Восток)'
    assert f('inventory_slot', 'Strapped to Upper Body') == 'Крепление на туловище'
    assert f('inventory_slot', 'Stuck in left arm', 'iron arrow') == 'Застряла в левой руке'
    for en, ru in [
            ('Use a bandage', 'Использовать бинт'), ('Put on your iron helm', 'Надеть железный шлем'),
            ('Drop the steel pick', 'Бросить на землю стальную кирку'), ('Put in your backpack', 'Убрать в рюкзак'),
            ('Read the book', 'Прочитать книгу'), ('Open the door', 'Открыть дверь'),
            ('Fill your waterskin with water', 'Наполнить бурдюк водой')]:
        assert dec(g[b'gear_command'](enc(en))) == ru, en
    print('Adventure gear OK, 112 definitions, 419 materials, 1762 species, 655 body labels,',
          '42 catches, 127 gems, 22 shapes,', len(EVENTS), 'events')


if __name__ == '__main__':
    check(sys.argv[1:])

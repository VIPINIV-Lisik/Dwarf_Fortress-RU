"""Adventure weather, tracking and adjacent actions, using the game's byte font.

The P3 probes and combinations of fragments are synthetic. No live capture is
required here. Use --archive to compare recorded menus and journal samples,
--catalogue for plants, creatures and materials, --handoff for the shared
announcement paths, --native for the Cyrillic-only report pass and
--theatre for the six performance archives and optional Big2F. Use --guidance
after merging the travel and rest fragments into the executable dictionary.
Use --omens after merging N03-1144..1214 into the speech and UI tables.
Use --fragments after merging N03-300, N03-303 and N03-1215 together.
Use --chosen after merging the additional quest fragments N03-1225..1238.
Use --outside after merging N03-2163..2175 and --headings after the
native tracking labels L27269..27280 have been updated.
"""
import sys

from common import W, BUILD, enc, dec, read, rows
from test_adventure_text import initial


# English, destination, location, origin. Keep the four forms independent.
COMPASS = (
    ('north', 'на север', 'на севере', 'с севера'),
    ('northeast', 'на северо-восток', 'на северо-востоке', 'с северо-востока'),
    ('east', 'на восток', 'на востоке', 'с востока'),
    ('southeast', 'на юго-восток', 'на юго-востоке', 'с юго-востока'),
    ('south', 'на юг', 'на юге', 'с юга'),
    ('southwest', 'на юго-запад', 'на юго-западе', 'с юго-запада'),
    ('west', 'на запад', 'на западе', 'с запада'),
    ('northwest', 'на северо-запад', 'на северо-западе', 'с северо-запада'),
)


def preview_factory(lua):
    return lua.eval(b"""function(raw,id)
        local event={text=raw,id=id}
        return setmetatable({[0]={parent=event,str=raw}},{__len=function() return 1 end})
    end""")


def journal(lua, handlers):
    """Render the eight probes against DF's zero-based parent/preview pairs."""
    make = preview_factory(lua)
    for ident, (src, ru) in enumerate([
            ('You walk through the shallow water.', 'Вы идёте по мелководью.'),
            ('You see fresh wolf tracks in the snow.', 'Вы видите на снегу свежие следы волка.'),
            ('You see a wolf to the north.', 'Вы видите волка на севере.'),
            ('You hear a noise to the north.', 'Вы слышите шум на севере.'),
            ('There is a strong breeze blowing from the west.', 'С запада дует свежий ветер.'),
            ('The sun is setting to the west.', 'Солнце садится на западе.'),
            ('You climb up the oak tree.', 'Вы забираетесь на дуб.'),
            ('You walk through the snow.', 'Вы идёте по снегу.'),
            ('You see fresh wolf tracks in the snow. x3', 'Вы видите на снегу свежие следы волка. х3'),
            ('You hear nearby grinding.', 'Поблизости слышен скрежет.'),
            ('You see a snow goat to the north.', 'Вы видите снежную козу на севере.'),
            ('Здесь находится свежий ветер дует с Запад.', 'С запада дует свежий ветер.'),
            ('Солнце садится на Запад.', 'Солнце садится на западе.'),
            ('Урист: Солнце садится на Запад.', 'Урист: Солнце садится на Запад.'),
            ('Вы видите на снегу свежие следы волка.', 'Вы видите на снегу свежие следы волка.'),
    ], 1):
        for kind in (b'upper', b'journal'):
            rows = make(enc(src), ident)
            for _ in range(2):
                handlers[b'previews'](rows, kind)
                assert dec(rows[0][b'str']) == ru, (kind, src, dec(rows[0][b'str']))
                parent = rows[0][b'parent']
                assert parent[b'text'] == enc(src) and parent[b'id'] == ident


def repaint_menu(lua, handlers, grid, context, tmx, tmy, depths):
    """Recreate DF's zero-based option vector and redraw the same frame twice."""
    state = lua.eval(b"""function(c,x,y,depths)
        local options={}
        for i,d in ipairs(depths) do options[i-1]={depth=d} end
        setmetatable(options,{__len=function() return #depths end})
        local menu={open=true,context=c,context_tmx=x,context_tmy=y,option=options,scroll_position=0}
        return {adventure={option_list=menu},view_sheets={open=false},help={open=false}}
    end""")(context, tmx, tmy, lua.table_from(depths))
    w, height = len(grid[0]), len(grid)

    def text(left, top, size):
        return bytes(grid[top][left:left+size])

    def paint(left, top, old, new):
        assert text(left, top, len(old)) == old
        value = new.ljust(len(old))
        grid[top][left:left+len(value)] = value
        assert len(grid[top]) == w

    old_df, old_dfhack = lua.globals()[b'df'], lua.globals()[b'dfhack']
    try:
        lua.execute(b'dfhack={gui={matchFocusString=function(expected,actual) return expected==actual end}}')
        lua.execute(b'df={adventure_environment_pick_up_ground_itemst={is_instance=function() return false end}}')
        for i in range(2):
            handlers[b'inventory_ground'](state, b'dungeonmode/OptionList', w, height, text, paint)
            if not i:
                first = [bytes(row) for row in grid]
            else:
                assert first == grid, 'menu changed on second draw'
    finally:
        lua.globals()[b'df'], lua.globals()[b'dfhack'] = old_df, old_dfhack


def action_menu(lua, handlers):
    """The game supplies the action key and depth outside the translated label."""
    menu = [
        ('Move to a slope (East)', 'Перейти к склону (Восток)'),
        ('Look at a puddle (NW)', 'Осмотреть лужу (Северо-запад)'),
        ('View a snow goat (South)', 'Осмотреть снежную козу (Юг)'),
        ('Move to the snow-covered shrub (NE)', 'Перейти к заснеженному кустарнику (Северо-восток)'),
        ('Move to the shallow water (Юго-вос...', 'Перейти к мелководью (Юго-восток)'),
    ]
    for w, height, context in [(160, 66, 7), (192, 67, 6)]:
        x, y = w // 2 - 34, height - 8 - 3 * len(menu)
        grid = [bytearray(b' ' * w) for _ in range(height)]

        def put(left, top, value):
            grid[top][left:left+len(value)] = value
            assert len(grid[top]) == w

        def read(left, top, size):
            return bytes(grid[top][left:left+size])

        put(x, y, enc('Что вы хотите сделать?'))
        put(x+59, y, enc('Отмена'))
        for i, (src, _) in enumerate(menu, 1):
            depth = i - 1
            put(x+6, y+3*i, enc(chr(96+i) + ' ' + ' ' * depth + src))
            put(x+64, y+3*i, b'|')
        repaint_menu(lua, handlers, grid, context, x-6, y, list(range(len(menu))))
        for i, (_, expected) in enumerate(menu, 1):
            line = dec(read(x+6, y+3*i, 58)).rstrip()
            assert line == chr(96+i) + ' ' * i + expected, (w, i, line)
            assert read(x+64, y+3*i, 1) == b'|'
        assert read(x+59, y, 6) == enc('Отмена')


def spoor(event, call):
    # Exceptional animal names already occur as sources of blood and ichor.
    # In a sighting they take the animate accusative, in tracks the genitive.
    for kind, seen, left_by in [
            ('ogress', 'огриху', 'огрихи'),
            ('raven hatchling', 'детёныша чёрного ворона', 'детёныша чёрного ворона'),
            ('giant raven hatchling', 'детёныша гигантского чёрного ворона', 'детёныша гигантского чёрного ворона'),
            ('worker ant woman', 'муравьеженщину-рабочую', 'муравьеженщины-рабочей'),
            ('juvenile aegirocassis', 'молодого эгирокассиса', 'молодого эгирокассиса'),
            ('elk', 'вапити', 'вапити'), ('fox', 'лису', 'лисы')]:
        event(f'You see the {kind} to the east.', f'Вы видите {seen} на востоке.')
        event(f'You see fresh {kind} tracks in the mud.', f'Вы видите в грязи свежие следы {left_by}.')
    for source, name in [('wolf left paw', 'левой лапы волка'), ('fox right paw', 'правой лапы лисы'),
                         ('left front paw', 'левой передней лапы'), ('deer hoof', 'копыта оленя'),
                         ('left boot', 'левого сапога'), ('right shoe', 'правого башмака'),
                         ('left hand', 'левой кисти'), ('right hoof', 'правого копыта')]:
        event(f'You see a {source} imprint in the sand.', f'Вы видите на песке отпечаток {name}.')
    event('You see свежие следы in the snow.', 'Вы видите на снегу свежие следы.')
    event('You see едва заметные следы in the mud.', 'Вы видите в грязи едва заметные следы.')
    event('You see fresh wolf следы in the снег.', 'Вы видите на снегу свежие следы волка.')
    event('You see a faint left foot отпечаток на снег.', 'Вы видите на снегу едва заметный отпечаток левой ступни.')
    event('A слабый left foot отпечаток на грязь здесь.', 'Здесь в грязи едва заметный отпечаток левой ступни.')
    event('A поверхностный правый hoof отпечаток на снег здесь.', 'Здесь на снегу неглубокий отпечаток правого копыта.')
    event('A vague left rear paw imprint in the clay is here.',
          'Здесь на глине нечёткий отпечаток левой задней лапы.')
    event('A слабый левый ступня отпечаток на грязь здесь.',
          'Здесь в грязи едва заметный отпечаток левой ступни.')
    event('A light right ступня imprint in the sand is here.',
          'Здесь на песке слабый отпечаток правой ступни.')
    event('You see a fresh footwear print on the ice.', 'Вы видите на льду свежий отпечаток обуви.')
    event('You see a faint правый башмак print in the snow.', 'Вы видите на снегу едва заметный отпечаток правого башмака.')
    event('You see a left shoe print.', 'Вы видите отпечаток левого башмака.')
    event('You see a левый boot след in the snow.', 'Вы видите на снегу след левого сапога.')
    for raw in ('You see a wooden left paw imprint in the snow.', 'You see a wolf right shoulder imprint.',
                'You see fresh Minecart tracks in the mud.', 'You see a wolf left paw imprint in the Citadel.'):
        assert call('field_event', raw) is None, raw


def liquid_depth(event, call, show):
    # Fragments 9205..9209, 9211 and 9212 are separately assembled by the map.
    for kind, noun, acc, dat in [
            ('Water', 'вода', 'воду', 'воде'),
            ('Salt water', 'солёная вода', 'солёную воду', 'солёной воде'),
            ('Stagnant water', 'стоячая вода', 'стоячую воду', 'стоячей воде'),
            ('Stagnant salt water', 'стоячая солёная вода', 'стоячую солёную воду', 'стоячей солёной воде'),
            ('Magma', 'магма', 'магму', 'магме'), ('Lava', 'лава', 'лаву', 'лаве')]:
        for depth in range(1, 8):
            mark = f' [{depth}/7]'
            assert call('field_tile', kind + mark) == noun + mark, kind
            assert call('field_tile', noun + mark) == noun + mark, noun
            event(f'You see {kind}{mark}.', f'Вы видите {acc}{mark}.')
            for verb, ru in [('Look at', 'Осмотреть ' + acc), ('Move to', 'Перейти к ' + dat)]:
                action = f'{verb} {kind}{mark} (NW)'
                got = show('near_action', action, 54)
                assert got == ru + mark + ' (Северо-запад)', (action, got)
                narrow = show('near_action', action, 31)
                assert narrow and mark in narrow and len(enc(narrow)) <= 31, (action, narrow)
                assert narrow.endswith((' (СЗ)', ' (Северо-запад)')), (action, narrow)
    event('You are standing in water [3/7].', 'Вы стоите в воде [3/7].')
    event('You walk through salt water [2/7].', 'Вы идёте по солёной воде [2/7].')
    for text in ('water [8/7]', 'water [0/7]', 'water [1/2]', 'water [1/7', 'water [1/7] [2]',
                 'Snow [3/7]', 'Water of Light [2/7]', 'Magma [f/7]', 'pool of blood [3/7]'):
        assert call('field_tile', text) is None, text
        assert show('near_action', 'Move to ' + text + ' (E)', 54) is None, text
    for text in ('You walk through magma [4/7].', 'You are standing in lava [1/7].'):
        assert call('field_event', text) is None, text


def winter_ground(event, call, show):
    from edits.y_winter import tiles

    # A fully translated snow label can re-enter through the action list.
    # Restoration must work in every gender and for plural surfaces.
    for english, mixed, noun, gender in tiles():
        golden = ('заснеженный', 'заснеженная', 'заснеженное', 'заснеженные')[gender] + ' ' + noun
        assert call('field_tile', english) == noun, english
        for word in ('snow-covered ' + english, 'Под снегом — ' + mixed, golden.capitalize()):
            assert call('field_tile', word) == golden, (word, call('field_tile', word))
        for word in (english, golden):
            action = show('near_action', 'Move to ' + word + ' (E)', 64)
            assert action and action.endswith(' (Восток)'), (word, action)
            assert action != 'Перейти к ' + call('field_tile', word) + ' (Восток)', (word, action)
    for text, noun in [('дуб дерево', 'дуб'), ('Заснеженная берёза', 'заснеженная берёза'),
                       ('Заснеженное апельсиновое дерево', 'заснеженное апельсиновое дерево'),
                       ('куст голубики', 'куст голубики'), ('blackberry куст', 'куст ежевики'),
                       ('голубика куст', 'куст голубики'), ('малина bush', 'куст малины'),
                       ('Заснеженный куст черники', 'заснеженный куст черники'),
                       ('shallow вода', 'мелководье'), ('поверхностный вода', 'мелководье'),
                       ('Густой Сухая трава', 'густая сухая трава'), ('deep вода', 'глубокая вода')]:
        assert call('field_tile', text) == noun, (text, call('field_tile', text))
    for raw, ru in [
            ('You see the dense grass.', 'Вы видите густую траву.'),
            ('You see the stairs.', 'Вы видите ступени.'),
            ('You see a birch дерево.', 'Вы видите берёзу.'),
            ('You see an apple tree to the south.', 'Вы видите яблоню на юге.'),
            ('You see a raspberry bush to the east.', 'Вы видите куст малины на востоке.'),
            ('You see a snow-covered blueberry bush.', 'Вы видите заснеженный куст голубики.'),
            ('You walk through the snow-covered grass.', 'Вы идёте по заснеженной траве.'),
            ('You walk through the sparse dry grass.', 'Вы идёте по редкой сухой траве.'),
            ('You walk through the Заснеженная густая трава.', 'Вы идёте по заснеженной густой траве.'),
            ('You walk through the поверхностный вода.', 'Вы идёте по мелководью.'),
            ('You walk across the snow-covered ground.', 'Вы идёте по заснеженной земле.'),
            ('You go down the stairs.', 'Вы спускаетесь по ступеням.'),
            ('You go up the ramp.', 'Вы поднимаетесь по пандусу.'),
            ('You climb down the stairway.', 'Вы спускаетесь по лестнице.'),
            ('You walk up the snow-covered stairs.', 'Вы поднимаетесь по заснеженным ступеням.'),
            ('You climb up the snow-covered tree trunk.', 'Вы забираетесь по заснеженному стволу дерева.'),
            ('You climb down the oak trunk.', 'Вы спускаетесь по стволу дуба.')]:
        event(raw, ru)
    for text in ('snowball', 'snowmen', 'a handful of snow', 'a piece of ice', 'snow-covered axe',
                 'Заснеженная левая рука', 'a pile of steel', 'snow-covered snow goat', 'oak wood tree'):
        assert call('field_tile', text) is None, text
    for raw in ('You walk through the snow-covered tree.', 'You walk up the mud.',
                'You climb up the stairs of Glory.', 'You climb up the elephant trunk.'):
        assert call('field_event', raw) is None, raw


def searching(event, report, call, show):
    # Four VERMIN_SOIL_COLONY records in the 53.18 creature raws.
    for plural, one, russian, genitive in [
            ('ants', 'ant', 'муравьи', 'муравьёв'),
            ('termites', 'termite', 'термиты', 'термитов'),
            ('honey bees', 'honey bee', 'медоносные пчёлы', 'медоносных пчёл'),
            ('bumblebees', 'bumblebee', 'шмели', 'шмелей')]:
        for key in [plural, one, russian]:
            expected = 'Вы нашли колонию ' + genitive
            event(f"You've found a colony of {key}.", expected + '.')
            event(f"You've found a colony of {key} and another small creature.",
                  expected + ' и ещё одно мелкое существо.')
            event(f"You've found a colony of {key} and some other small creatures.",
                  expected + ' и ещё несколько мелких существ.')
            assert call('field_tile', f'a colony of {key}') == 'колония ' + genitive
            assert show('near_action', f'Look at a colony of {key} (E)', 54) == f'Осмотреть колонию {genitive} (Восток)'
        event(f'Вы нашли колонию {plural}.', f'Вы нашли колонию {genitive}.')
        event(f'You see a colony of {plural} to the west.', f'Вы видите колонию {genitive} на западе.')
    for side, dest, place, _ in COMPASS:
        event(f"You've located a wolf to the {side}.", f'Вы обнаружили волка {place}.')
        for level, ru in [('above', 'выше'), ('below', 'ниже')]:
            event(f"You've located a trap {level} and to the {side}.",
                  f'Вы обнаружили ловушку {ru} и к {dest[3:]}у от вас.')
    for text, ru in [
            ("You've located a pressure plate right under you.", 'Вы обнаружили нажимную плиту прямо под собой.'),
            ("You've located a cage trap right under you.", 'Вы обнаружили ловушку-клетку прямо под собой.'),
            ("You've located a hive in the east.", 'Вы обнаружили улей на востоке.'),
            ("You've located a nest above and west.", 'Вы обнаружили гнездо выше и к западу от вас.'),
            ("You've located a hatch.", 'Вы обнаружили люк.'),
            ('Вы обнаружили weapon trap прямо под вами.', 'Вы обнаружили ловушку с оружием прямо под собой.'),
            ('Вы обнаружили trap снизу и к северо-запада.', 'Вы обнаружили ловушку ниже и к северо-западу от вас.'),
            ("You've found a colony of honey bees и ещё одно мелкое существо.",
             'Вы нашли колонию медоносных пчёл и ещё одно мелкое существо.')]:
        event(text, ru)
    for text in ("You've found a colony of dwarves.", "You've found a colony of giant bees.",
                 "You've found a colony of honey bees and an artefact.", "You've located a trap above and nowhere.",
                 "You've located a dragon named West.", "You've located a key to the City.",
                 "You've located a pressure plate under the tower.", 'Вы обнаружили тайник на востоке.'):
        assert call('field_event', text) is None, text
    for text, ru in [
            ('Your intense search turns up nothing.', 'Вы всё тщательно обыскали, но ничего не нашли.'),
            ("You've found a small creature.", 'Вы нашли маленькое существо.'),
            ("You've found some small creatures.", 'Вы нашли несколько маленьких существ.'),
            ("You've already searched this area recently.", 'Вы недавно обыскивали это место.')]:
        report(text, ru)


def discovered_sites(event, call, show):
    # L24970 is the actual discovery prefix. DF can localise the following
    # label independently. Whole reports below are controlled combinations.
    ui = dict(rows('exe_dict', BUILD))
    for raw, noun, dat, acc in [
            ('Ruined house', 'развалины дома', 'развалинам дома', ''),
            ('Houses', 'дома', 'домам', ''),
            ('Hillock', 'пригорок', 'пригорку', ''),
            ('Underground Farms', 'подземные фермы', 'подземным фермам', ''),
            ('Underground Stair', 'подземная лестница', 'подземной лестнице', 'подземную лестницу'),
            ('Underground Fortress', 'подземная крепость', 'подземной крепости', 'подземную крепость'),
            ('Fruit and vegetable market', 'рынок овощей и фруктов', 'рынку овощей и фруктов', ''),
            ('Cheese market', 'сырный рынок', 'сырному рынку', ''),
            ('Meat market', 'мясной рынок', 'мясному рынку', ''),
            ('Ruined houses', 'развалины домов', 'развалинам домов', ''),
            ('Ruined hillock', 'разрушенный пригорок', 'разрушенному пригорку', ''),
            ('Abandoned house', 'заброшенный дом', 'заброшенному дому', ''),
            ('Ruined hillocks', 'разрушенные пригорки', 'разрушенным пригоркам', ''),
            ('Abandoned houses', 'заброшенные дома', 'заброшенным домам', ''),
            ('Abandoned hillock', 'заброшенный пригорок', 'заброшенному пригорку', ''),
            ('House', 'дом', 'дому', ''),
            ('Abandoned hillocks', 'заброшенные пригорки', 'заброшенным пригоркам', ''),
            ('Barrow', 'курган', 'кургану', ''),
            ('Warehouse', 'склад', 'складу', ''),
            ('Empty market', 'пустой рынок', 'пустому рынку', ''),
            ('Fortress Entrance', 'вход в крепость', 'входу в крепость', ''),
            ('Trenches', 'рвы', 'рвам', ''),
            ('market square', 'рыночная площадь', 'рыночной площади', 'рыночную площадь'),
            ('shop', 'мастерская', 'мастерской', 'мастерскую'),
            ('yard', 'двор', 'двору', ''),
            ('cottage plot', 'коттеджный участок', 'коттеджному участку', ''),
            ('dormitory', 'общежитие', 'общежитию', ''),
            ('mythical lair', 'мифическое логово', 'мифическому логову', ''),
            ('mythical dungeon', 'мифическое подземелье', 'мифическому подземелью', ''),
            ('mythical palace', 'мифический дворец', 'мифическому дворцу', ''),
            ('vault', 'убежище', 'убежищу', ''),
            ('Counting House', 'счётный двор', 'счётному двору', ''),
            ('Guildhall', 'зал гильдии', 'залу гильдии', ''),
            ('Tower', 'башня', 'башне', 'башню'),
            ('Abandoned shop', 'заброшенная лавка', 'заброшенной лавке', 'заброшенную лавку'),
            ('Leather shop', 'кожевенная лавка', 'кожевенной лавке', 'кожевенную лавку'),
            ('Sewer Access', 'спуск в канализацию', 'спуску в канализацию', ''),
            ('Castle Mound', 'холм-крепость', 'холму-крепости', ''),
            ('Civic Mound', 'общественный холм', 'общественному холму', ''),
            ('Drinking Mound', 'питейный холм', 'питейному холму', ''),
            ('Shaping Tree', 'дерево изменений', 'дереву изменений', ''),
            ('Market Tree', 'торговое дерево', 'торговому дереву', ''),
            ('Tower Tree', 'башенное дерево', 'башенному дереву', ''),
            ('Counting Tree', 'счётное дерево', 'счётному дереву', ''),
            ('Guild Tree', 'дерево гильдии', 'дереву гильдии', ''),
            ('Tavern Tree', 'питейное дерево', 'питейному дереву', ''),
            ('Library Tree', 'дерево-библиотека', 'дереву-библиотеке', ''),
            ('The Home Tree', 'дерево-дом', 'дереву-дому', ''),
            ('Tree House', 'дом на дереве', 'дому на дереве', '')]:
        acc = acc or noun
        assert call('field_tile', raw) == noun, raw
        assert call('field_tile', noun) == noun
        event('Вы обнаружили ' + ui[raw] + '.', 'Вы обнаружили ' + acc + '.')
        event(f'You see the {raw.lower().removeprefix("the ")} to the west.', f'Вы видите {acc} на западе.')
        assert show('near_action', f'Look at {raw} (E)', 64) == f'Осмотреть {acc} (Восток)'
        assert show('near_action', f'Move to {raw} (NW)', 64) == f'Перейти к {dat} (Северо-запад)'
    for raw, noun in [('Processed goods market', 'рынок готовых изделий'),
                      ('Imported clothing market', 'рынок привозной одежды'),
                      ('Imported goods market', 'рынок привозных товаров'),
                      ('Imported food market', 'рынок привозных продуктов'),
                      ('Stone furniture shop', 'лавка каменной мебели'),
                      ('Metal furniture shop', 'лавка металлической мебели'),
                      ('Leather goods shop', 'лавка кожаных изделий'),
                      ("Carpenter's shop", 'лавка плотника'), ("Armorsmith's shop", 'лавка бронника'),
                      ('Metal craft shop', 'лавка металлических изделий'),
                      ("Bowyer's shop", 'лавка лукодела'), ("Blacksmith's shop", 'лавка кузнеца'),
                      ("Gem cutter's shop", 'лавка ювелира'), ("Weaponsmith's shop", 'лавка оружейника'),
                      ("Bone carver's shop", 'лавка резчика по кости'),
                      ('Leather clothing shop', 'лавка кожаной одежды'),
                      ('Cloth shop', 'лавка ткани'), ('Woven clothing shop', 'лавка тканой одежды')]:
        acc = noun.replace('лавка ', 'лавку ')
        dat = noun.replace('лавка ', 'лавке ').replace('рынок ', 'рынку ')
        assert call('field_tile', raw) == noun == call('field_tile', noun)
        event(f'You see a {raw.lower()}.', f'Вы видите {acc}.')
        event(f'Вы обнаружили {ui[raw]}!', f'Вы обнаружили {acc}!')
        assert show('near_action', f'Move to {raw} (W)', 64) == f'Перейти к {dat} (Запад)'
    event('You have discovered a ruined house.', 'Вы обнаружили развалины дома.')
    event('You have discovered an underground fortress!', 'Вы обнаружили подземную крепость!')
    event('You have discovered a Подземная лестница.', 'Вы обнаружили подземную лестницу.')
    event('Вы видите Вход в крепость на севере.', 'Вы видите вход в крепость на севере.')
    event('Вы видите Спуск в канализацию.', 'Вы видите спуск в канализацию.')
    event('Вы видите Дом на дереве.', 'Вы видите дом на дереве.')
    event('You have discovered a counting house.', 'Вы обнаружили счётный двор.')
    event('Вы обнаружили счетный двор.', 'Вы обнаружили счётный двор.')
    event('You see the fruit and vegetable market.', 'Вы видите рынок овощей и фруктов.')
    event('Вы видите Рынок овощей и фруктов.', 'Вы видите рынок овощей и фруктов.')
    # The two earlier Russian labels for these different buildings
    # differed only by case. Repainting a heading must not swap them.
    for raw, heading in [('The Home Tree', 'Дерево-Дом'), ('Дерево-Дом', 'Дерево-Дом'),
                         ('Tree House', 'Дом на дереве'), ('Дерево-дом', 'Дом на дереве')]:
        label = show('near_action', raw + ' (S)', 54)
        assert label == heading + ' (Юг)' == show('near_action', label, 54), raw
    for correct in ('Вы обнаружили подземную крепость.', 'Вы видите вход в крепость на севере.'):
        assert show('announcement', correct, False) == correct
    for text in ('You have discovered a market of secrets.', 'You have discovered a House of Ash.',
                 'You see a ruined house on a wolf.', 'Вы обнаружили святилище Окон.',
                 'You see the fortress entrance in the Unknown.', 'You have discovered a blue shop.',
                 'You walk through a warehouse.', 'You have discovered a a ruined house.',
                 'You climb up the counting tree.', 'You climb up the tree house.'):
        assert call('field_event', text) is None, text


def shop_signs(event, call, show):
    # L26906…26913, L27018 and L27022…27033. Static signs may already be
    # in Russian when a mixed observation reaches the journal or action list.
    ui = dict(rows('exe_dict', BUILD))
    for kind, title in [
            ('general imports', 'Лавка привозных товаров'), ('food imports', 'Лавка привозных продуктов'),
            ('clothing imports', 'Лавка привозной одежды'), ('cloth shop', 'Лавка ткани'),
            ('leather shop', 'Кожевенная лавка'), ('woven clothing shop', 'Лавка тканой одежды'),
            ('leather goods shop', 'Лавка кожаных изделий'), ("carpenter's shop", 'Лавка плотника'),
            ('stone furniture shop', 'Лавка каменной мебели'), ('metal furniture shop', 'Лавка металлической мебели'),
            ("bowyer's shop", 'Лавка лукодела'), ("blacksmith's shop", 'Лавка кузнеца'),
            ("armorsmith's shop", 'Лавка бронника'), ('metal craft shop', 'Лавка металлических изделий'),
            ('leather clothing shop', 'Лавка кожаной одежды'), ("bone carver's shop", 'Лавка резчика по кости'),
            ("gem cutter's shop", 'Лавка ювелира'), ("weaponsmith's shop", 'Лавка оружейника'),
            ('tavern', '')]:
        raw = kind + ' sign'
        tail = f' «{title}»' if title else ' таверны'
        label = 'вывеска' + tail
        assert call('field_tile', raw) == label, raw
        assert call('field_tile', label) == label
        event(f'You see a {raw} to the south.', 'Вы видите вывеску' + tail + ' на юге.')
        event('Вы видите ' + ui[raw] + '.', 'Вы видите вывеску' + tail + '.')
        assert show('near_action', f'Look at {raw} (W)', 72) == 'Осмотреть вывеску' + tail + ' (Запад)'
        assert show('near_action', f'Move to {raw} (E)', 72) == 'Перейти к вывеске' + tail + ' (Восток)'
    for source in ('You see a sign of the End.', 'Вы видите знак «Север».', 'You see a trade sign.',
                   'You see a cloth shop sign [3].', 'You cannot travel through the tavern sign.',
                   'You see a cloth shop sign named Tree.', 'Traveling through a tavern sign'):
        assert call('field_event', source) is None


def named_sites(event, call, show):
    # L41507 and L41508. Place names are synthetic, including names with
    # a direction, an internal dash, a proper noun that looks like a plant,
    # and a Latin spelling for which a Russian record may be unavailable.
    for raw, noun, dat, acc in [
            ('lair', 'логово', 'логову', ''),
            ('cavern', 'пещера', 'пещере', 'пещеру'),
            ('cave', 'пещера', 'пещере', 'пещеру'),
            ('mountain halls', 'горный город', 'горному городу', ''),
            ('hillocks', 'пригорки', 'пригоркам', ''),
            ('mysterious lair', 'таинственное логово', 'таинственному логову', ''),
            ('monument', 'монумент', 'монументу', ''),
            ('camp', 'лагерь', 'лагерю', ''),
            ('important location', 'важное место', 'важному месту', ''),
            ('pits', 'ямы', 'ямам', ''),
            ('forest retreat', 'лесное убежище', 'лесному убежищу', ''),
            ('hamlet', 'селение', 'селению', ''),
            ('labyrinth', 'лабиринт', 'лабиринту', ''),
            ('monastery', 'монастырь', 'монастырю', ''),
            ('castle', 'замок', 'замку', ''),
            ('mysterious palace', 'мистический дворец', 'мистическому дворцу', ''),
            ('mysterious dungeon', 'мистическое подземелье', 'мистическому подземелью', ''),
            ('temple', 'храм', 'храму', ''),
            ('temple complex', 'храмовый комплекс', 'храмовому комплексу', ''),
            ('shrine', 'святилище', 'святилищу', ''),
            ('fortress', 'крепость', 'крепости', ''),
            ('capital', 'столица', 'столице', 'столицу'),
            ('village', 'деревня', 'деревне', 'деревню'),
            ('town', 'городок', 'городку', ''),
            ('city', 'город', 'городу', ''),
            ('outpost', 'аванпост', 'аванпосту', ''),
            ('metropolis', 'метрополия', 'метрополии', 'метрополию'),
            ('library', 'библиотека', 'библиотеке', 'библиотеку'),
            ('tomb', 'гробница', 'гробнице', 'гробницу'),
            ('tavern', 'таверна', 'таверне', 'таверну'),
            ('market', 'рынок', 'рынку', ''),
            ('well', 'колодец', 'колодцу', ''),
            ('ruins', 'руины', 'руинам', ''),
            ('volcano', 'вулкан', 'вулкану', ''),
            ('hospital', 'госпиталь', 'госпиталю', ''),
            ('keep', 'крепость', 'крепости', ''),
            ('mead hall', 'медовый зал', 'медовому залу', ''),
            ('dark tower', 'тёмная башня', 'тёмной башне', 'тёмную башню'),
            ('underworld spire', 'шпиль преисподней', 'шпилю преисподней', ''),
            ('sewers', 'канализация', 'канализации', 'канализацию'),
            ('dungeon', 'подземелье', 'подземелью', ''),
            ('catacombs', 'катакомбы', 'катакомбам', ''),
            ('unknown underground area', 'неизвестная подземная область', 'неизвестной подземной области', 'неизвестную подземную область'),
            ('unknown structure', 'неизвестная постройка', 'неизвестной постройке', 'неизвестную постройку')]:
        acc = acc or noun
        assert call('field_tile', raw) == noun, raw
        assert call('field_tile', noun) == noun
        event(f'You have located "Белая Стрела", a {raw}.', f'Вы обнаружили {acc} «Белая Стрела».')
        event(f'Вы обнаружили «Тихая Река», {noun}.', f'Вы обнаружили {acc} «Тихая Река».')
        event(f'You see the {raw} to the southeast.', f'Вы видите {acc} на юго-востоке.')
        assert show('near_action', f'Move to {raw} (NW)', 72) == f'Перейти к {dat} (Северо-запад)'
    event('You have located a tower.', 'Вы обнаружили башню.')
    event('You have located "Луки", an underground fortress!', 'Вы обнаружили подземную крепость «Луки»!')
    event('You have located "The Silver Hall", a village.', 'Вы обнаружили деревню «The Silver Hall».')
    event('Вы обнаружили "Восток", a пещера.', 'Вы обнаружили пещеру «Восток».')
    event('Вы обнаружили «Шрам-Прерия», деревня.', 'Вы обнаружили деревню «Шрам-Прерия».')
    event('Вы обнаружили «Ясень», Темная башня.', 'Вы обнаружили тёмную башню «Ясень».')
    event('Вы обнаружили «Север», Шпиль подземного мира.', 'Вы обнаружили шпиль преисподней «Север».')
    event('Вы обнаружили «Река», Святыня.', 'Вы обнаружили святилище «Река».')
    # Locale-dependent Lua %c can classify Cyrillic font bytes as controls.
    for first_letter in 'АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ':
        name = 'Знак ' + first_letter
        event(f'Вы обнаружили «{name}», дом.', f'Вы обнаружили дом «{name}».')
    for raw in ('You have located "Tower", a wolf.', 'You have located "House", a cave bear.',
                'You have located "Tower", a tavern sign.', 'You have located "Снег", a forest of mist.',
                'You have located "House, a camp.', 'You have located "Hollow", a cave in the north.',
                'You have located "Hill" and "Tunnel", a town.', 'You have located "", a camp.',
                'You have located "Hidden\x0bName", a house.', 'Вы обнаружили «Башня», логово Гордона.',
                'You have located "North", a wind.', 'You see a tower called West.'):
        assert call('field_event', raw) is None, raw


def airborne_effects(event, call, show):
    # L9157..9163, L9169, L9170, L9172 and four labels from the weather
    # panel. An ocean wave is singular, even though an old UI said "волны".
    for raw, noun, acc, dat in [
            ('Sea Foam', 'морская пена', 'морскую пену', 'морской пене'),
            ('Magma Mist', 'испарения магмы', 'испарения магмы', 'испарениям магмы'),
            ('Item Cloud', 'облако предметов', 'облако предметов', 'облаку предметов'),
            ('An Ocean Wave', 'океанская волна', 'океанскую волну', 'океанской волне'),
            ('Ocean Waves', 'океанские волны', 'океанские волны', 'океанским волнам'),
            ('Smoke', 'дым', 'дым', 'дыму'), ('A Web', 'паутина', 'паутину', 'паутине'),
            ('Lava Mist', 'испарения лавы', 'испарения лавы', 'испарениям лавы'),
            ('Steam', 'пар', 'пар', 'пару'), ('Mist', 'дымка', 'дымку', 'дымке'),
            ('Miasma', 'миазмы', 'миазмы', 'миазмам'), ('Thick fog', 'густой туман', 'густой туман', 'густому туману'),
            ('Fog', 'туман', 'туман', 'туману'), ('Thin mist', 'лёгкая дымка', 'лёгкую дымку', 'лёгкой дымке'),
            ('Dragonfire', 'драконий огонь', 'драконий огонь', 'драконьему огню'),
            ('waterfall mist', 'брызги водопада', 'брызги водопада', 'брызгам водопада'),
            ('slush', 'слякоть', 'слякоть', 'слякоти')]:
        assert call('field_tile', raw) == noun == call('field_tile', noun), raw
        event(f'You see {raw.lower()} to the northwest.', f'Вы видите {acc} на северо-западе.')
        assert show('near_action', f'Look at {raw} (SE)', 60) == f'Осмотреть {acc} (Юго-восток)'
        assert show('near_action', f'Move to {raw} (W)', 60) == f'Перейти к {dat} (Запад)'
    event('You walk through the slush.', 'Вы идёте по слякоти.')
    event('You are standing in slush.', 'Вы стоите в слякоти.')
    event('You walk through a web.', 'Вы пробираетесь сквозь паутину.')
    event('You see an ocean wave and sea foam.', 'Вы видите океанскую волну и морскую пену.')
    event('You see a wolf in the mist.', 'Вы видите в дымке волка.')
    event('You see a fox in the smoke.', 'Вы видите в дыму лису.')
    event('You see an ogre in the thick fog to the west.', 'На западе вы видите огра в густом тумане.')
    for raw, what, where in [('smoke', 'дым', 'в дыму'), ('mist', 'дымку', 'в дымке'),
                             ('thin mist', 'лёгкую дымку', 'в лёгкой дымке'),
                             ('thick fog', 'густой туман', 'в густом тумане'),
                             ('fog', 'туман', 'в тумане'), ('steam', 'пар', 'в облаке пара'),
                             ('waterfall mist', 'брызги водопада', 'под брызгами водопада')]:
        event(f'You walk through the {raw}.', f'Вы идёте сквозь {what}.')
        event(f'You walk north through the {raw}.', f'Вы идёте на север сквозь {what}.')
        event(f'You are standing in the {raw}.', f'Вы стоите {where}.')
    for raw, gen in [('dust', 'пыли'), ('ash', 'пепла'), ('blood', 'крови'), ('smoke', 'дыма'),
                     ('mist', 'тумана'), ('steam', 'пара'), ('snow', 'снега'), ('sand', 'песка'),
                     ('miasma', 'миазмов'), ('vapor', 'пара')]:
        key = 'a cloud of ' + raw
        label = 'облако ' + gen
        assert call('field_tile', key) == label == call('field_tile', label)
        event(f'You see {key}.', f'Вы видите {label}.')
        event(f'You walk through {key}.', f'Вы идёте сквозь {label}.')
        event(f'You are standing in {key}.', f'Вы стоите в облаке {gen}.')
        event(f'You see the wolf in {key}.', f'Вы видите в облаке {gen} волка.')
    event('Вы видите Облако из ясень.', 'Вы видите облако пепла.')
    event('Вы видите Морская пена.', 'Вы видите морскую пену.')
    assert show('announcement', 'Вы видите океанские волны.', False) == 'Вы видите океанские волны.'
    for raw in ('A Web of Memory', 'steam engine', 'mist dragon', 'Sea Foam [3]', 'smoke from the castle',
                'a cloud of dreams', 'a cloud of ash trees', 'slush of iron', 'a web named River', 'Fire'):
        assert call('field_tile', raw) is None, raw
    for raw in ('You walk through an ocean wave.', 'You walk through a web of lies.',
                'You walk on the fog.', 'You walk across a cloud of steam.', 'You walk on a web.',
                'You see a cloud of smoke from the North.', 'You see the ash tree in the Mist of Names.',
                'You see a dragonfire sword.', 'You see a rising tide of fog.'):
        assert call('field_event', raw) is None, raw


def remembered_tiles(event, call, show):
    # L9167..9186. Preserve the native standalone label. A sensed creature
    # isn't a remembered object or something the hero has just heard.
    ui = dict(rows('exe_dict', BUILD))
    for raw, noun, acc, dat in [
            ('Open air', 'открытое пространство (знакомое)', 'знакомое открытое пространство',
             'знакомому открытому пространству'),
            ('Upward stair', 'лестница вверх (знакомая)', 'знакомую лестницу вверх', 'знакомой лестнице вверх'),
            ('Downward stair', 'лестница вниз (знакомая)', 'знакомую лестницу вниз', 'знакомой лестнице вниз'),
            ('Structure', 'постройка (знакомая)', 'знакомую постройку', 'знакомой постройке'),
            ('Wall', 'стена (знакомая)', 'знакомую стену', 'знакомой стене'),
            ('Downward ramp', 'спуск (знакомый)', 'знакомый спуск', 'знакомому спуску'),
            ('Floor', 'пол (знакомый)', 'знакомый пол', 'знакомому полу'),
            ('Updown stair', 'сквозная лестница (знакомая)', 'знакомую сквозную лестницу',
             'знакомой сквозной лестнице'),
            ('Upward ramp', 'подъём (знакомый)', 'знакомый подъём', 'знакомому подъёму'),
            ('Creature', 'существо (знакомое)', 'знакомое существо', 'знакомому существу'),
            ('Object', 'предмет (знакомый)', 'знакомый предмет', 'знакомому предмету')]:
        original = raw + ' (remembered)'
        for value in (original, ui[original], noun):
            assert call('field_tile', value) == noun, value
            assert show('near_action', f'{value} (NW)', 60) == noun.capitalize() + ' (Северо-запад)'
            assert show('near_action', f'Look at {value} (E)', 64) == 'Осмотреть ' + acc + ' (Восток)'
            assert show('near_action', f'Move to {value} (W)', 64) == 'Перейти к ' + dat + ' (Запад)'
        event(f'You see the {original.lower()}.', 'Вы видите ' + acc + '.')
    sensed = 'Blood of the living (sensed)'
    label = 'кровь живого существа (чутьё)'
    for value in (sensed, ui[sensed], label):
        assert call('field_tile', value) == label, value
        assert show('near_action', value + ' (E)', 64) == label.capitalize() + ' (Восток)'
    for raw in ('Wall (sensed)', 'Wolf (remembered)', 'Blood of the living (remembered)',
                'Door (heard)', 'a floor (remembered twice)', 'Sword (remembered)', 'Floor (S)',
                'Король (знакомый)', 'легенда (знакомая)', 'Track (remembered)'):
        assert call('field_tile', raw) is None, raw
    for raw in ('You climb down the Downward stair (remembered).',
                'You walk through the Open air (remembered).', 'You walk on the Floor (remembered).'):
        assert call('field_event', raw) is None, raw


def heard_actions(event, call, show):
    for raw, sound in [('Music', 'музыка'), ('Quiet grinding', 'тихий скрежет'),
                       ('Preaching', 'проповедь'), ('Light combat', 'звуки схватки'),
                       ('Quiet movement', 'тихий шорох'), ('Poem recitation', 'чтение стихов')]:
        for suffix, mark in [(' (heard)', ''), (' (heard recently)', ' (недавно)')]:
            key = raw + suffix
            assert show('near_action', f'Move to {key} (W)', 70) == 'Идти на звук — ' + sound + mark + ' (Запад)'
            assert show('near_action', f'Look at {key} (N)', 70) == 'Осмотреть место — ' + sound + mark + ' (Север)'
            assert call('field_event', f'You see {key}.') is None
            assert call('field_event', f'You have discovered a {key}.') is None
            assert call('field_event', f'Traveling through {key}') is None
    assert show('near_action', 'Move to Singing (heard) (S)', 54) == 'Идти на звук — пение (Юг)'
    assert show('near_action', 'Look at floor (remembered) (S)', 54) == 'Осмотреть знакомый пол (Юг)'


def audible_clues(event, call, show):
    # L9125..9138 and L9181..9188 label sounds. DF can localise the
    # description, the marker, and the time of hearing separately.
    ui = dict(rows('exe_dict', BUILD))
    for raw, title, sound, gender in [
            ('Light combat', 'лёгкая схватка', 'звуки схватки', 4),
            ('Loud vocalization', 'громкий голос', 'громкий голос', 1),
            ('Quiet movement', 'тихое движение', 'тихий шорох', 1),
            ('Heavy combat', 'жаркий бой', 'шум ожесточённого боя', 1),
            ('Quiet grinding', 'тихий скрежет', 'тихий скрежет', 1),
            ('Storytelling', 'повествование', 'рассказ', 1),
            ('Quiet vocalization', 'тихий звук голоса', 'тихий голос', 1),
            ('Loud grinding', 'громкий скрежет', 'громкий скрежет', 1),
            ('Loud movement', 'шумное движение', 'громкий топот', 1),
            ('Musical voice', 'музыкальный голос', 'мелодичный голос', 1),
            ('Dancing', 'танец', 'топот танцующих', 1),
            ('Preaching', 'проповедь', 'проповедь', 2),
            ('Poem recitation', 'чтение стихов', 'чтение стихов', 3),
            ('Singing', 'пение', 'пение', 3),
            ('Music', 'музыка', 'музыка', 2)]:
        acc = 'музыку' if sound == 'музыка' else sound
        heard = ('слышен', 'слышна', 'слышно', 'слышны')[gender - 1]
        flow = 'доносятся' if gender == 4 else 'доносится'
        event(f'You hear {raw.lower()}.', f'Вы слышите {acc}.')
        event(f'You hear {raw.lower()} to the northwest.', f'Вы слышите {acc} на северо-западе.')
        event(f'You hear {raw.lower()} from the south.', f'С юга {flow} {sound}.')
        event(f'You hear {raw.lower()} nearby.', f'Поблизости {heard} {sound}.')
        event('Вы слышите, как ' + ui[raw] + '.', f'Вы слышите {acc}.')
        for en, ru in [(' (heard)', ' (услышано)'), (' (heard recently)', ' (услышано недавно)')]:
            for key in [raw + en, raw + ru, ui[raw] + en, ui[raw] + ru]:
                assert call('field_tile', key) == title + ru, key
                assert show('near_action', key + ' (SW)', 70) == title.capitalize() + ru + ' (Юго-запад)', key
    event('You hear nearby singing from the east.', 'Поблизости, к востоку от вас, слышно пение.')
    event('You hear distant music from the north.', 'С севера доносится далёкая музыка.')
    event('You hear distant singing from the west.', 'С запада доносится далёкое пение.')
    event('You hear distant light combat from the east.', 'С востока доносятся далёкие звуки схватки.')
    event('Вы слышите, как Тихий скрежет с запада.', 'С запада доносится тихий скрежет.')
    for raw in ('A song (heard)', 'Dust (heard recently)', 'Preaching (remembered)',
                'Quiet grinding (heard in the West)', 'Music (heard recently) and a wolf', 'Loud combat (heard)'):
        assert call('field_tile', raw) is None, raw
    for raw in ('You hear the Music of the Mountains.', 'You hear a voice named North.',
                'You hear a quiet movement from the Sea of Salt.', 'You hear a singing sword.',
                'You hear nearby singing from the Sea of Salt.', 'You hear a dancer telling a story.'):
        assert call('field_event', raw) is None, raw


def track_labels(event, call, show):
    # L9189..L9204. The slash is part of the track overlay. A bearing
    # appended to an action describes a different direction.
    for source, code in [('N', 'С'), ('NE', 'СВ'), ('E', 'В'), ('SE', 'ЮВ'),
                         ('S', 'Ю'), ('SW', 'ЮЗ'), ('W', 'З'), ('NW', 'СЗ')]:
        for raw, text in [('deep left paw print', 'глубокий отпечаток левой лапы'),
                          ('wolf right rear paw imprint', 'отпечаток правой задней лапы волка'),
                          ('broken vegetation', 'сломанные растения'),
                          ('unintelligible', 'неразборчивые'),
                          ('snow goat', 'снежная коза')]:
            key = 'Track/Spoor: ' + raw + '/' + source
            expected = 'Следы: ' + text + '/' + code
            assert call('field_tile', key) == expected[0].lower() + expected[1:], key
            event(key, expected)
            assert show('near_action', key + ' (W)', 80) == expected + ' (Запад)'
        event(f"Track/Spoor: left boot print/{source}/yours or companion's",
              f'Следы: отпечаток левого сапога/{code}/ваши или ваших спутников')
        event(f'Следы: глубокий левый лапа отпечаток/{source}', f'Следы: глубокий отпечаток левой лапы/{code}')
        event(f'Следы: левый сапог след/{code}', f'Следы: отпечаток левого сапога/{code}')
        event(f'Следы: неразборчивый/{code}', f'Следы: неразборчивые/{code}')
    event('Track/Spoor', 'Следы')
    event('Track/Spoor: wolf', 'Следы: волк')
    event('Следы: волк след/СВ', 'Следы: след волка/СВ')
    event('Следы: волк левый лапа след/С', 'Следы: отпечаток левой лапы волка/С')
    assert show('near_action', 'Move to Track/Spoor: broken vegetation/NE (W)', 62) == (
        'Перейти к следам: сломанные растения/СВ (Запад)')
    assert show('near_action', 'Look at Track/Spoor: broken vegetation/NE (W)', 62) == (
        'Осмотреть следы: сломанные растения/СВ (Запад)')
    assert show('near_action', 'Move to Track/Spoor (W)', 40) == 'Перейти к следам (Запад)'
    event("Track/Spoor: left boot print/yours or companion's", 'Следы: отпечаток левого сапога/ваши или ваших спутников')
    event('Следы: сломанные растения/E', 'Следы: сломанные растения/В')
    event('You see broken vegetation in the mud.', 'Вы видите в грязи сломанные растения.')
    event('You see an unintelligible print in the sand.', 'Вы видите на песке неразборчивый отпечаток.')
    event('You see unintelligible tracks in the snow.', 'Вы видите на снегу неразборчивые следы.')
    assert show('near_action', 'Track/Spoor: left boot print/NW (SE)', 64) == (
        'Следы: отпечаток левого сапога/СЗ (Юго-восток)')
    key = "Track/Spoor: deep right boot print/NW/yours or companion's (SE)"
    for width in range(24, 81):
        actual = show('near_action', key, width)
        assert actual and len(actual) <= width and actual.startswith('Следы:'), (width, actual)
        assert actual.endswith(('/СЗ/свои (ЮВ)', '/СЗ/ваши или ваших спутников (ЮВ)',
                                '/СЗ/ваши или ваших спутников (Юго-восток)')), (width, actual)
    for raw in ('Track/Spoor: ', 'Track/Spoor: wolf/NN', 'Track/Spoor: wolf/NE/SE',
                'Track/Spoor: iron sword/E', 'Track/Spoor: Temple of Ice/W', 'Track/Spoor: a path/W',
                'Track/Spoor: snow [2]/E', 'Track/Spoor: minecart track/N', 'Track/Spoor: wolf/North',
                'Следы: левый сапог след/СВ/другое', 'Track/Spoor: left boot print//N',
                'Track/Spoor: fox/yours or companion\'s/W', 'Track/Spoor: fox/W/', 'Track/Spoor: /NW'):
        assert call('field_event', raw) is None and call('field_tile', raw) is None, raw


def injury_panels(lua, handlers):
    from test_adventure_text import run_panel
    # run_panel also compares colour runs, row counts, and a second pass.
    for width in (53, 63, 75):
        for raw, full in [
                ('His left forearm has a compound fracture.  His right wrist is swollen.',
                 'У него открытый перелом левого предплечья. У него опухло правое запястье.'),
                ('Her right wrist is fractured.  Her left hand is heavily swollen.',
                 'У неё трещина в правом запястье. У неё сильно распухла левая кисть.'),
                ('Your left true ribs have compound fractures.  Your left hand is frozen.',
                 'У вас открытые переломы левых истинных рёбер. У вас замёрзла левая кисть.'),
                ('Его предплечье has a compound fracture.  Его лоб is bruised.',
                 'У него открытый перелом предплечья. У него ушиблен лоб.')]:
            text, ink = run_panel(lua, handlers, 'unit_health', '', [(raw, 6)], width)
            assert text == full and set(ink) == {6}, (width, text)
        raw = 'Его левая кисть слегка опух.  Его ступни сильно распух.'
        text, ink = run_panel(lua, handlers, 'unit_health', '', [(raw, 6)], width)
        # At 63 cells the input fits on one line, so the shorter variant
        # must fit there too. At 53 it can use two lines.
        expected = ('Левая кисть слегка опухла. Ступни сильно распухли.' if width == 63 else
                    'У него слегка опухла левая кисть. У него сильно распухли ступни.')
        assert text == expected and set(ink) == {6}, (width, text)


def combat_wounds(event, call, show):
    # N01-182. The combat module has extra names with no side specified.
    # Keep body() as its base lookup, and check this fallback through
    # wound_text and the actual journal entry point.
    for raw, full, short in [
            ('His forehead is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
            ('Его forehead is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
            ('Его лоб is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
            ('His лоб is bruised.', 'У него ушиблен лоб.', 'Лоб ушиблен.'),
            ('Her inner ear is bruised.', 'У неё ушиблено внутреннее ухо.', 'Внутреннее ухо ушиблено.'),
            ('Your outer ear is frost-bitten.', 'У вас обморожено внешнее ухо.', 'Внешнее ухо обморожено.'),
            ('Her lower jaw is broken.', 'У неё сломана нижняя челюсть.', 'Нижняя челюсть сломана.'),
            ('Your left temple is bruised.', 'У вас ушиблен левый висок.', 'Левый висок ушиблен.'),
            ('My right temple is bruised.', 'У меня ушиблен правый висок.', 'Правый висок ушиблен.'),
            ('Their upper teeth are broken.', 'У них сломаны верхние зубы.', 'Верхние зубы сломаны.'),
            ('Your upper teeth are gone.', 'У вас нет верхних зубов.', 'Нет верхних зубов.'),
            ('Your toe is missing.', 'У вас нет пальца ноги.', 'Нет пальца ноги.'),
            ('Its paw is bruised.', 'У него ушиблена лапа.', 'Лапа ушиблена.'),
            ('His forehead is covered in mud.', 'Его лоб покрыт грязью.', 'Лоб покрыт грязью.'),
            ('Her wrist is covered in snow.', 'Её запястье покрыто снегом.', 'Запястье покрыто снегом.'),
            ('Your forearm is covered in ice.', 'Ваше предплечье покрыто льдом.', 'Предплечье покрыто льдом.'),
            ('Her inner ear is missing.', 'У неё нет внутреннего уха.', 'Нет внутреннего уха.'),
            ('His cheek is bruised. Her shin is bruised.', 'У него ушиблена щека. У неё ушиблена голень.',
             'Щека ушиблена. Голень ушиблена.')]:
        for compact, expected in ((False, full), (True, short)):
            for method in ('wound_text', 'announcement'):
                actual = show(method, raw, compact)
                assert actual == expected, (method, raw, expected, actual)
    for raw in ('His forehead ornament is bruised.', 'Her temple of Light is gone.',
                'His inner ear of steel is broken.', 'His left hand of iron is covered in snow.',
                'His headband is missing.', '«His forehead is bruised.»'):
        assert show('wound_text', raw, False) == raw, raw
    # A temple on the map is a building, not a head injury.
    event('You see the temple to the east.', 'Вы видите храм на востоке.')


def grade_positions(event, call, show):
    # A modifier before a noun and a wood species after it must not
    # prevent the ramp or stair from being recognised as a way up.
    for raw, dat, loc in [
            ('wet oak ramp', 'мокрому пандусу из дуба', 'мокром пандусе из дуба'),
            ('warm oak stairway', 'тёплой лестнице из дуба', 'тёплой лестнице из дуба'),
            ('smooth oak stairway', 'гладкой лестнице из дуба', 'гладкой лестнице из дуба'),
            ('snow-covered oak ramp', 'заснеженному пандусу из дуба', 'заснеженном пандусе из дуба'),
            ('snow-covered granite stairway', 'заснеженной гранитной лестнице', 'заснеженной гранитной лестнице'),
            ('limestone ramp', 'известняковому пандусу', 'известняковом пандусе'),
            ('stairs', 'ступеням', 'ступенях'), ('murky pool slope', 'склону мутного пруда', 'склоне мутного пруда')]:
        event(f'You climb up the {raw}.', f'Вы поднимаетесь по {dat}.')
        event(f'You go down the {raw}.', f'Вы спускаетесь по {dat}.')
        event(f'You walk on the {raw}.', f'Вы идёте по {dat}.')
        event(f'You are standing on the {raw}.', f'Вы стоите на {loc}.')
        event(f'You see a wolf on the {raw}.', f'Вы видите на {loc} волка.')
        assert show('near_action', f'Climb down the {raw} (SW)', 64) == f'Спуститься по {dat} (Юго-запад)'
    event('You are standing on a granite upward slope.', 'Вы стоите на гранитном подъёме.')
    event('You are standing on a grassy downward slope.', 'Вы стоите на травянистом спуске.')
    event('You are standing on an ice up/down stairway.', 'Вы стоите на ледяной лестнице, ведущей вверх и вниз.')
    event('You see fresh wolf tracks on the oak upward stairway.',
          'Вы видите на лестнице из дуба, ведущей вверх, свежие следы волка.')
    event('You see a wolf on the ice downward stairway to the west.',
          'На западе вы видите волка на ледяной лестнице, ведущей вниз.')
    for invalid in ('the unusable oak ramp', 'an unusable ice downward stairway',
                    'the ruined tower', 'a warm oak wall', 'a wolf', 'the stairs of Ash'):
        assert call('field_event', 'You walk on ' + invalid + '.') is None, invalid
        assert call('field_event', 'You are standing on ' + invalid + '.') is None, invalid
    assert call('field_event', 'You climb up a wet oak downward stairway.') is None
    assert show('near_action', 'Climb down a wet oak upward stairway (SW)', 64) is None


def winter_paths(event, call, show):
    # L38172 may be replaced before or after a road / bridge label. Keep
    # the exceptional locatives in на мосту, в лесу, на льду, на лугу.
    for src, label, dat, acc, spot in [
            ('road', 'заснеженная дорога', 'заснеженной дороге', 'заснеженную дорогу', 'на заснеженной дороге'),
            ('path', 'заснеженная тропа', 'заснеженной тропе', 'заснеженную тропу', 'на заснеженной тропе'),
            ('ice', 'заснеженный лёд', 'заснеженному льду', 'заснеженный лёд', 'на заснеженном льду'),
            ('bridge', 'заснеженный мост', 'заснеженному мосту', 'заснеженный мост', 'на заснеженном мосту'),
            ('wooden bridge', 'заснеженный деревянный мост', 'заснеженному деревянному мосту',
             'заснеженный деревянный мост', 'на заснеженном деревянном мосту'),
            ('stone bridge', 'заснеженный каменный мост', 'заснеженному каменному мосту',
             'заснеженный каменный мост', 'на заснеженном каменном мосту'),
            ('meadow', 'заснеженный луг', 'заснеженному лугу', 'заснеженный луг', 'на заснеженном лугу'),
            ('forest', 'заснеженный лес', 'заснеженному лесу', 'заснеженный лес', 'в заснеженном лесу'),
            ('pasture', 'заснеженное пастбище', 'заснеженному пастбищу', 'заснеженное пастбище', 'на заснеженном пастбище'),
            ('steep slope', 'заснеженный крутой склон', 'заснеженному крутому склону',
             'заснеженный крутой склон', 'на заснеженном крутом склоне'),
            ('frozen pond', 'заснеженный замёрзший пруд', 'заснеженному замёрзшему пруду',
             'заснеженный замёрзший пруд', 'на заснеженном замёрзшем пруду'),
            ('frozen river', 'заснеженная замёрзшая река', 'заснеженной замёрзшей реке',
             'заснеженную замёрзшую реку', 'на заснеженной замёрзшей реке'),
            ('frozen lake', 'заснеженное замёрзшее озеро', 'заснеженному замёрзшему озеру',
             'заснеженное замёрзшее озеро', 'на заснеженном замёрзшем озере'),
            ('pebbles', 'заснеженные камешки', 'заснеженным камешкам', 'заснеженные камешки', 'на заснеженных камешках'),
            ('clay', 'заснеженная глина', 'заснеженной глине', 'заснеженную глину', 'на заснеженной глине'),
            ('wet soil', 'заснеженная мокрая почва', 'заснеженной мокрой почве',
             'заснеженную мокрую почву', 'на заснеженной мокрой почве')]:
        raw = 'snow-covered ' + src
        native = 'Под снегом — ' + call('field_tile', src)
        for word in (raw, native, label):
            assert call('field_tile', word) == label, word
            assert show('near_action', 'Move to ' + word + ' (E)', 64) == 'Перейти к ' + dat + ' (Восток)', word
        event('You see the ' + raw + '.', 'Вы видите ' + acc + '.')
        event('You walk on the ' + raw + '.', 'Вы идёте по ' + dat + '.')
        prep = 'in' if src == 'forest' else 'on'
        event('You are standing ' + prep + ' the ' + raw + '.', 'Вы стоите ' + spot + '.')
        event('You see wolf tracks ' + prep + ' the ' + raw + '.', 'Вы видите ' + spot + ' следы волка.')
        if src.endswith('bridge'):
            event('You cross the ' + raw + '.', 'Вы переходите по ' + dat + '.')
    event('You go down the snow-covered steep slope.', 'Вы спускаетесь по заснеженному крутому склону.')
    event('You walk through the snow-covered forest to the east.', 'Вы идёте на восток по заснеженному лесу.')
    for src in ('snow-covered river', 'snow-covered snow goat', 'snow-covered water', 'snow-covered sword',
                'snow-covered Great Bridge', 'snow-covered bridge of Ash', 'Под снегом — мост Дуба', 'заснеженный мостик'):
        assert call('field_tile', src) is None, src
        assert call('field_event', 'You cross the ' + src + '.') is None, src


def mineral_discoveries(event, call, show):
    # L38179 and L26713 are genuine noun fragments, the surrounding
    # discovery messages and mineral combinations are synthetic.
    for raw, native, nominative, acc, dat in [
            ('Cluster', 'Друза', 'друза', 'друзу', 'друзе'),
            ('amethyst Cluster', 'аметист Друза', 'друза аметиста', 'друзу аметиста', 'друзе аметиста'),
            ('red diamond Cluster', 'красный алмаз Друза', 'друза красного алмаза',
             'друзу красного алмаза', 'друзе красного алмаза'),
            ('bauxite deposit', 'боксит залежи', 'залежи боксита', 'залежи боксита', 'залежам боксита'),
            ('native copper deposit', 'самородная медь залежи', 'залежи самородной меди',
             'залежи самородной меди', 'залежам самородной меди'),
            ('raw adamantine deposit', 'необработанный адамантин залежи', 'залежи необработанного адамантина',
             'залежи необработанного адамантина', 'залежам необработанного адамантина'),
            ('the volcano', 'вулкан', 'вулкан', 'вулкан', 'вулкану'),
            ('the underworld portal', 'врата в подземный мир', 'врата в подземный мир',
             'врата в подземный мир', 'вратам в подземный мир'),
            ('the pit', 'яма', 'яма', 'яму', 'яме'),
            ('the magma pool', 'озеро магмы', 'озеро магмы', 'озеро магмы', 'озеру магмы'),
            ('the subterranean water', 'подземные воды', 'подземные воды', 'подземные воды', 'подземным водам'),
            ('the underworld', 'подземный мир', 'подземный мир', 'подземный мир', 'подземному миру'),
            ('the river', 'река', 'река', 'реку', 'реке'),
            ('the cave', 'пещера', 'пещера', 'пещеру', 'пещере')]:
        for word in (raw, native, nominative):
            assert call('field_tile', word) == nominative, word
            assert show('near_action', 'Move to ' + word + ' (SW)', 64) == 'Перейти к ' + dat + ' (Юго-запад)', word
            assert show('near_action', 'Look at ' + word + ' (SW)', 64) == 'Осмотреть ' + acc + ' (Юго-запад)', word
        event('You have located ' + raw + ' below and to the northeast.',
              'Вы обнаружили ' + acc + ' ниже и к северо-востоку от вас.')
        event('Вы обнаружили ' + native + ' прямо под вами.', 'Вы обнаружили ' + acc + ' прямо под собой.')
    event('You have discovered a ruby cluster.', 'Вы обнаружили друзу рубина.')
    event('You see a blue jade Друза.', 'Вы видите друзу голубого нефрита.')
    event('You see a рубин Cluster.', 'Вы видите друзу рубина.')
    event('You have located a hematite deposit right under you.', 'Вы обнаружили залежи гематита прямо под собой.')
    for raw in ('a cluster of wolves', 'a ruby cluster [3]', 'a *ruby* Cluster', 'cut ruby Cluster',
                'an unknown deposit', 'a hemp deposit', 'oak deposit', 'an iron sword deposit',
                'a wooden cluster', 'a copper cluster', 'a pit named Rain', 'the Underworld Bridge'):
        assert call('field_tile', raw) is None, raw
        assert call('field_event', 'You have located ' + raw + '.') is None, raw
    assert call('field_event', 'Traveling through a ruby cluster') is None
    assert call('field_event', 'You cannot travel through the ruby cluster.') is None
    for raw, label in [('a ruby', 'рубин'), ('rough rubies', 'неогранённые рубины')]:
        assert call('field_event', 'You see ' + raw + '.') is None
        assert show('announcement', 'You see ' + raw + '.', False) == 'Вы видите ' + label + '.'


def water_landmarks(event, call, show):
    # The same pond is в пруду in summer and на замёрзшем пруду in winter.
    for name, spot, acc, dat in [
            ('pond', 'в пруду', 'пруд', 'пруду'),
            ('murky pool', 'в мутном пруду', 'мутный пруд', 'мутному пруду'),
            ('lake', 'в озере', 'озеро', 'озеру'),
            ('river', 'в реке', 'реку', 'реке'),
            ('freshwater river', 'в пресной реке', 'пресную реку', 'пресной реке'),
            ('brackish pool', 'в солоноватом пруду', 'солоноватый пруд', 'солоноватому пруду'),
            ('saltwater lake', 'в солёном озере', 'солёное озеро', 'солёному озеру'),
            ('Tropical Freshwater Pool', 'в тропическом пресном пруду', 'тропический пресный пруд', 'тропическому пресному пруду'),
            ('Temperate Brackish River', 'в солоноватой реке умеренного пояса',
             'солоноватую реку умеренного пояса', 'солоноватой реке умеренного пояса')]:
        event(f'You are standing in the {name}.', f'Вы стоите {spot}.')
        event(f'You see a wolf in the {name}.', f'Вы видите {spot} волка.')
        event(f'You swim across the {name}.', f'Вы переплываете {acc}.')
        event(f'You cross the {name}.', f'Вы переправляетесь через {acc}.')
        assert show('near_action', f'Move to {name} (NE)', 72) == f'Перейти к {dat} (Северо-восток)'
    event('You ford the saltwater river.', 'Вы переходите солёную реку вброд.')
    event('You cannot travel through the murky pool.', 'Вы не можете переправиться через мутный пруд.')
    for name, spot in [
            ('swamp', 'на болоте'), ('mangrove swamp', 'на мангровом болоте'), ('marsh', 'в топи'),
            ('freshwater swamp', 'на пресном болоте'), ('saltwater marsh', 'в солёной топи'),
            ('Tropical Freshwater Swamp', 'на тропическом пресном болоте'),
            ('Temperate Saltwater Marsh', 'в солёной топи умеренного пояса'),
            ('wetland', 'в болотистой местности'), ('taiga', 'в тайге'), ('tundra', 'в тундре'),
            ('grassland', 'на лугах'), ('temperate savanna', 'в саванне умеренного пояса'),
            ('temperate shrubland', 'среди кустарников умеренного пояса'),
            ('tropical dry brdlf forest', 'в сухом тропическом лиственном лесу'),
            ('temperate conifer forest', 'в хвойном лесу умеренного пояса'), ('mountains', 'в горах'),
            ('cave', 'в пещере'), ('sand desert', 'в песчаной пустыне'), ('woodland', 'в редколесье')]:
        event(f'You are standing in the {name}.', f'Вы стоите {spot}.')
        event(f'You see wolf tracks in the {name}.', f'Вы видите {spot} следы волка.')
    event('You see fresh wolf tracks on the glacier.', 'Вы видите на леднике свежие следы волка.')
    event('You see a wolf in the tropical brackish lake to the east.',
          'На востоке вы видите волка в тропическом солоноватом озере.')
    for invalid in ('brackish swamp', 'brackish marsh', 'a River of Ash', 'an ash deposit', 'the magma pool',
                    'the underworld portal', 'the subterranean chasm', 'the subterranean magma', 'the volcano'):
        assert call('field_event', 'You are standing in ' + invalid + '.') is None, invalid
        assert call('field_event', 'You swim across ' + invalid + '.') is None, invalid


def gemstone_pickups(event, call, show):
    # Cards1114R/gatherGoldChoices:46 and retakeStone:49. The unabridged
    # label is 56 cells, but the ground menu can paint only 54.
    source = 'Get large квадратной бриллиантовой огранки оникс'
    full = 'Подобрать крупный оникс квадратной бриллиантовой огранки'
    short = 'Подобрать крупный оникс кв. бриллиантовой огранки'
    assert len(full) == 56 and len(short) == 49
    for raw in (source, 'Pick up large square brilliant cut onyx', 'Get large square brilliant cut onyx'):
        for width in range(49, 61):
            expected = full if width >= len(full) else short
            assert show('near_action', raw, width) == expected, (width, raw, show('near_action', raw, width))
        assert show('near_action', raw + ' (NE)', 54) == short + ' (СВ)'
    for raw, expected in [
            ('Get *large square brilliant cut onyx*', 'Подобрать *крупный оникс кв. бриллиантовой огранки*'),
            ('Get large square brilliant cut onyx [2]', 'Подобрать крупный оникс кв. бриллиантовой огранки [2]'),
            ('Get large round brilliant cut onyx', 'Подобрать крупный оникс круглой бриллиантовой огранки'),
            ('Get large square brilliant cut blue jade', 'Подобрать крупный голубой нефрит кв. брилл. огранки'),
            ('Get large square brilliant cut red spinel', 'Подобрать крупную красную шпинель кв. брилл. огранки'),
            ('Get large square brilliant cut precious fire opal', 'Подобрать крупный благородный огненный опал кв. брилл.'),
            ('Get large round brilliant cut precious fire opal', 'Подобрать крупный благородный огненный опал кругл. бр.'),
            ('Get *large square brilliant cut onyx* [2]', 'Подобрать *крупный оникс кв. брилл. огранки* [2]')]:
        assert show('near_action', raw, 54) == expected, (raw, show('near_action', raw, 54))
    assert show('announcement', 'You take the ' + source[4:] + '.', False) == (
        'Вы берёте крупный оникс квадратной бриллиантовой огранки.')
    assert show('near_action', 'Get a stone called «square brilliant cut onyx»', 54) == 'Взять камень «square brilliant cut onyx»'
    assert show('fit_pickup', full, 54) == short
    assert show('fit_pickup', short, 54) == short
    assert show('fit_pickup', full, 56) == full
    title = 'Подобрать картину «Оникс квадратной бриллиантовой огранки»'
    assert show('fit_pickup', title, 54) == title


def pickup_marks(event, call, show):
    for text, expected in [
            ('Get *large square brilliant cut precious fire opal* [4]',
             'Подобрать *кр. благородный огненный опал кв. бр.* [4]'),
            ('Get +large round brilliant cut precious fire opal+ [12] (NE)',
             'Подобрать +кр. благор. огн. опал кругл. бр.+ [12] (СВ)')]:
        assert show('near_action', text, 54) == expected, (text, show('near_action', text, 54))
    for raw, end in [('Get *large square brilliant cut onyx* [10] (NE)', '* [10] (СВ)'),
                     ('Get +large round brilliant cut onyx+ [2] (E)', '+ [2] (В)'),
                     ('Get *iron sword* [25] (W)', '* [25] (З)')]:
        for width in range(26, 42):
            text = show('near_action', raw, width)
            assert text and len(text) <= width, (width, raw, text)
            valid = (end, end.replace('(З)', '(Запад)'))
            assert text.endswith(valid) and text.count(end[0]) == 2, (width, raw, text)


def mixed_sights(event, call, show):
    # A common ending can apply to both a physical feature and a trace.
    # An unknown inventory item still belongs to the inventory renderer.
    for raw, ru in [
            ('wolf tracks and a fox in the snow', 'на снегу следы волка и лису'),
            ('a wolf and fox tracks to the north', 'волка и следы лисы на севере'),
            ('fresh fox tracks and an oak tree to the south', 'свежие следы лисы и дуб на юге'),
            ('wolves and fresh tracks', 'волков и свежие следы'),
            ('a snow goat, deer tracks, and a birch tree', 'снежную козу, следы оленя и берёзу'),
            ('broken vegetation and a wolf in the field', 'в поле сломанные растения и волка'),
            ('a fox or fresh fox tracks on the road', 'на дороге лису или свежие следы лисы'),
            ('both a wolf and faint tracks to the northeast', 'и волка, и едва заметные следы на северо-востоке'),
            ('wolves and deep hoof prints in the mud', 'в грязи волков и глубокие отпечатки копыта')]:
        event('You see ' + raw + '.', 'Вы видите ' + ru + '.')
    event('You see a wolf and fox tracks in the snow to the west.',
          'На западе вы видите волка и следы лисы на снегу.')
    event('Вы видите волк и сломанные растения на Север.', 'Вы видите волка и сломанные растения на севере.')
    for phrase in ('a wolf track and a *copper dagger* in the snow', 'a bucket of ice and a footprint',
                   'a wolf and another small creature in a sack', 'a wolf and tracks of «The Wolves»',
                   'fresh fox tracks and oak',
                   'a fox and tracks on the North Road', 'a wolf and a track [3]', 'unknown tracks and a wolf',
                   'fresh tracks and a wolf to the west and a fox'):
        assert call('field_event', 'You see ' + phrase + '.') is None, phrase
    assert call('field_event', 'You find a wolf and fresh tracks.') is None


def tracking_sections(event, call, show):
    # L27269..27280 can head the evidence in a neighbouring cell. A
    # track may then lead in a different direction from that cell.
    evidence = [
        ('The vegetation is broken.', 'Растения сломаны.', 'растения сломаны.'),
        ('The vegetation has been slightly perturbed.', 'Растительность слегка примята.',
         'растительность слегка примята.'),
        ('The vegetation is bent.', 'Растения пригнуты к земле.', 'растения пригнуты к земле.'),
        ('The vegetation is heavily damaged.', 'Растительность сильно повреждена.',
         'растительность сильно повреждена.'),
        ('There is an unintelligible mess.', 'Здесь невозможно разобрать следы.', 'невозможно разобрать следы.'),
        ('The signs lead east.', 'Следы ведут на восток.', 'следы ведут на восток.'),
        ('fresh wolf tracks', 'свежие волк следы', 'свежие следы волка'),
    ]
    headings = [('At your location', 'Там, где вы находитесь', 'Здесь')]
    headings.extend(('To the ' + side, dest.capitalize(), place.capitalize()) for side, dest, place, _ in COMPASS)
    for title, old, place in headings:
        for raw, native, ru in evidence:
            target = place + ' ' + ru
            event(title + ': ' + raw, target)
            event(old + ': ' + native, target)
            event(place + ': ' + native, target)
        event(title + ': A faint left foot imprint in the sand.',
              place + ' на песке едва заметный отпечаток левой ступни.')
        assert show('announcement', place + ' растения сломаны.', False) == place + ' растения сломаны.'
    event('To the west: The signs lead to the southeast.', 'На западе следы ведут на юго-восток.')
    event('На север: The vegetation is bent.', 'На севере растения пригнуты к земле.')
    event('To the northwest: Растения сломаны.', 'На северо-западе растения сломаны.')
    for src in ('To the north: The captain orders a march.', 'To the Northern Gate: The vegetation is bent.',
                'To the east: The signs lead to the West Tower.', 'To the west: a sword',
                'To the west: wolf tracks to the east.', 'На юге: волк следы на север.',
                'Здесь: Волк.', 'Север: Растения сломаны.', 'На юг: Загадка в трёх частях.',
                'На север: Следы ведут на запад от башни.', 'Там, где вы находитесь: Глава 2.',
                'На юге: Мне нравятся растения.', 'The farmer: The vegetation is broken.'):
        assert call('field_event', src) is None, src
        assert not call('field_native_lead', src), src


def tracks_of(event, call, show):
    # Both orders name the same owner. Keep animal names out of the
    # inventory path, and reject contradictory or unrecognised owners.
    for source, expected in [
            ('tracks of a wolf', 'следы волка'), ('the tracks of the wolves', 'следы волков'),
            ('fresh tracks of a snow goat', 'свежие следы снежной козы'),
            ('the faint tracks of a giant cave spider', 'едва заметные следы гигантского пещерного паука'),
            ('the tracks of raven hatchlings', 'следы детёнышей чёрного ворона'),
            ('a left paw imprint of a fox', 'отпечаток левой лапы лисы'),
            ('deep hoof prints of a horse', 'глубокие отпечатки копыта лошади'),
            ('the right foot imprint of a dwarf', 'отпечаток правой ступни дварфа'),
            ('the tracks of волк', 'следы волка'), ('свежие следы of лиса', 'свежие следы лисы')]:
        event('You see ' + source + ' in the snow.', 'Вы видите на снегу ' + expected + '.')
        event('You find ' + source + ' in the mud.', 'Вы находите в грязи ' + expected + '.')
    event('You see the tracks of a wolf and the tracks of a fox to the east.',
          'Вы видите на востоке следы волка и следы лисы.')
    event('You see a wolf and the tracks of a fox.', 'Вы видите волка и следы лисы.')
    caption = 'Track/Spoor: deep left paw print of a fox/N'
    event(caption, 'Следы: глубокий отпечаток левой лапы лисы/С')
    assert show('near_action', 'Look at ' + caption + ' (W)', 70) == (
        'Осмотреть следы: глубокий отпечаток левой лапы лисы/С (Запад)')
    for raw in ('the tracks of Urist', 'wolf tracks of a fox', 'left hoof prints of the Iron Gate',
                'a ring of a fox', 'the tracks of «Wolf»', 'a paw print of a fox of the North',
                'the tracks of wolves [3]', 'unknown tracks of a dog', 'the tracks of a snow goat sword'):
        assert call('field_event', 'You see ' + raw + '.') is None, raw


def separate_sights(event, call, show):
    # A trailing compass direction may apply to an entire group, or the
    # individual observations can each have a different location.
    for src, dst in [
            ('a wolf to the north and a fox to the west', 'волка на севере и лису на западе'),
            ('a wolf to the north, a deer to the south, and a fox to the east',
             'волка на севере, оленя на юге и лису на востоке'),
            ('a wolf in the field and a fox on the ice', 'волка в поле и лису на льду'),
            ('a wolf on the road to the north and a fox to the east',
             'волка на дороге к северу от вас и лису на востоке'),
            ('a snow goat to the southwest and a frozen river to the northwest',
             'снежную козу на юго-западе и замёрзшую реку на северо-западе'),
            ('fresh wolf tracks in the snow and faint fox tracks on the ice',
             'свежие следы волка на снегу и едва заметные следы лисы на льду'),
            ('a wolf to the south and fresh fox tracks in the snow',
             'волка на юге и свежие следы лисы на снегу'),
            ('a wolf in the field or a fox on the road', 'волка в поле или лису на дороге'),
            ('both a wolf to the east and a fox to the west', 'и волка на востоке, и лису на западе')]:
        event('You see ' + src + '.', 'Вы видите ' + dst + '.')
    event('Вы видите волк на Север и лиса на Восток.', 'Вы видите волка на севере и лису на востоке.')
    event('Вы видите дуб на Юг и ледяная стена на СЗ.', 'Вы видите дуб на юге и ледяную стену на северо-западе.')
    event('You find wolf tracks in the mud and fox tracks in the snow.',
          'Вы находите следы волка в грязи и следы лисы на снегу.')
    event('You see a wolf and a fox to the north.', 'Вы видите волка и лису на севере.')
    event('You see a wolf and a fox on the snow.', 'Вы видите на снегу волка и лису.')
    for raw in ('a wolf on the ice and a fox', 'wolf tracks on the ice and a fox',
                'a wolf on the ice and a fox at the North Gate', 'a wolf to the north and unknown to the east',
                'a wolf to the north and a fox to the West Tower', 'a wolf to the west and a *steel sword* to the east',
                'a wolf to the west and a fox to the east [3]', 'a wolf to the west and «Wolf» to the east',
                'a wolf to the west and a fox to the east through the mud', 'neither a wolf to the east nor a fox to the west'):
        assert call('field_event', 'You see ' + raw + '.') is None, raw
    assert call('field_event', 'You find a wolf in the mud and a fox in the grass.') is None


def mining_results(event, call, show):
    # L50354 supplies the start, L50349 a separate optional exclamation.
    # A combat target cannot fill the mineral slot after "struck".
    for raw, native, acc in [
            ('hematite', 'гематит', 'гематит'), ('native copper', 'самородная медь', 'самородную медь'),
            ('bituminous coal', 'каменный уголь', 'каменный уголь'), ('mica', 'слюда', 'слюду'),
            ('raw adamantine', 'необработанный адамантин', 'необработанный адамантин'),
            ('red spinel', 'красная шпинель', 'красную шпинель'), ('amethyst', 'аметист', 'аметист'),
            ('petrified wood', 'окаменелое дерево', 'окаменелое дерево'), ('rock salt', 'каменная соль', 'каменную соль'),
            ('clay', 'глина', 'глину'), ('fire clay', 'огнеупорная глина', 'огнеупорную глину'),
            ('gabbro', 'габбро', 'габбро'), ('limestone', 'известняк', 'известняк')]:
        for label in (raw, native):
            event('You have struck ' + label + '!', 'Вы нашли ' + acc + '!')
            if label != acc:
                event('Вы нашли ' + label + '!', 'Вы нашли ' + acc + '!')
            else:
                unchanged = 'Вы нашли ' + acc + '!'
                assert show('announcement', unchanged, False) == unchanged
    for space in (' ', '  '):
        for praise in ('Praise the miners!', 'Слава шахтёрам!'):
            event('You have struck raw adamantine!' + space + praise, 'Вы нашли необработанный адамантин! Слава шахтёрам!')
    event('You have struck amethysts!', 'Вы нашли аметисты!')
    event('Вы нашли красная шпинель!  Слава шахтёрам!', 'Вы нашли красную шпинель! Слава шахтёрам!')
    for word in ('the goblin', 'Urist', 'a dragon', 'your companion', 'the wall', 'an iron sword',
                 'a vein of wonder', 'a named ruby', 'oak', 'linen', 'bronze', 'porcelain', 'the target',
                 'blood', 'ruby [3]', '«Глина»', 'gold in the mountain', 'ruby! Praise the warriors'):
        assert call('field_event', 'You have struck ' + word + '!') is None, word
    assert call('field_event', 'Вы нашли кольцо из золота!') is None


def underground_features(event, call, show):
    # L41400..41406 are actual map labels. Parentheses here describe
    # aquifer strength, not the action's direction or a memory marker.
    for source, noun, dat, acc in [
            ('water pool', 'водоём', 'водоёму', 'водоём'),
            ('stagnant pool', 'стоячий водоём', 'стоячему водоёму', 'стоячий водоём'),
            ('lava pool', 'озеро лавы', 'озеру лавы', 'озеро лавы'),
            ('Aquifer (Light)', 'слабый аквифер', 'слабому аквиферу', 'слабый аквифер'),
            ('Aquifer (Heavy)', 'мощный аквифер', 'мощному аквиферу', 'мощный аквифер'),
            ('Underground River', 'подземная река', 'подземной реке', 'подземную реку'),
            ('Underground Pool', 'подземное озеро', 'подземному озеру', 'подземное озеро'),
            ('Magma Pool', 'озеро магмы', 'озеру магмы', 'озеро магмы'),
            ('Magma Pipe', 'магмовый канал', 'магмовому каналу', 'магмовый канал'),
            ('Bottomless Pit', 'бездонная яма', 'бездонной яме', 'бездонную яму'),
            ('magma sea', 'море магмы', 'морю магмы', 'море магмы'),
            ('great magma sea', 'большое море магмы', 'большому морю магмы', 'большое море магмы'),
            ('deep pit', 'глубокая яма', 'глубокой яме', 'глубокую яму'),
            ('downward passage', 'проход вниз', 'проходу вниз', 'проход вниз'),
            ('cave entrance', 'вход в пещеру', 'входу в пещеру', 'вход в пещеру')]:
        for word in (source, noun.capitalize()):
            assert call('field_tile', word) == noun, word
            assert show('near_action', 'Move to ' + word + ' (SW)', 58) == 'Перейти к ' + dat + ' (Юго-запад)', word
            assert show('near_action', 'Look at ' + word + ' (N)', 58) == 'Осмотреть ' + acc + ' (Север)', word
        event('You see the ' + source + '.', 'Вы видите ' + acc + '.')
        event('You have located the ' + source + ' right under you.', 'Вы обнаружили ' + acc + ' прямо под собой.')
        event('Вы обнаружили ' + noun.capitalize() + ' снизу и к СЗ.',
              'Вы обнаружили ' + acc + ' ниже и к северо-западу от вас.')
    for alias in ('Магмовое озеро', 'бассейн магмы'):
        assert call('field_tile', alias) == 'озеро магмы'
        event('Вы обнаружили ' + alias + ' прямо под вами.', 'Вы обнаружили озеро магмы прямо под собой.')
    for label, acc, spot in [('water pool', 'водоём', 'в водоёме'),
                             ('stagnant pool', 'стоячий водоём', 'в стоячем водоёме'),
                             ('underground pool', 'подземное озеро', 'в подземном озере'),
                             ('underground river', 'подземную реку', 'в подземной реке')]:
        event('You swim across the ' + label + '.', 'Вы переплываете ' + acc + '.')
        event('You are standing in the ' + label + '.', 'Вы стоите ' + spot + '.')
    event('You ford the underground river.', 'Вы переходите подземную реку вброд.')
    for label in ('lava pool', 'magma pool', 'Magma Pipe', 'Bottomless Pit', 'deep pit',
                  'Aquifer (Light)', 'Aquifer (Heavy)', 'magma sea', 'great magma sea'):
        assert call('field_event', 'You swim across the ' + label + '.') is None, label
    for label in ('Aquifer (Cold)', 'pond (Heavy)', 'Underground Pool (Heavy)', 'pool of lava fish',
                  'Bottomless Pit [4]', 'a downward passage through gold'):
        assert call('field_tile', label) is None, label
        assert call('field_event', 'You have located the ' + label + '.') is None, label


def grouped_sounds(event, call, show):
    # The adjective and number depend on whether the sound itself or the
    # hero is the subject. Each independent direction stays with its noun.
    for source, expected in [
            ('You hear a growl and footsteps.', 'Вы слышите рычание и шаги.'),
            ('You hear a scream, a howl and a roar.', 'Вы слышите крик, вой и рёв.'),
            ('You hear rustling, a growl, and footsteps to the west.',
             'Вы слышите шорох, рычание и шаги на западе.'),
            ('You hear music and singing to the north.', 'Вы слышите музыку и пение на севере.'),
            ('You hear distant music and singing to the west.', 'Вдалеке на западе слышны музыка и пение.'),
            ('You hear a nearby scream and a howl.', 'Поблизости слышны крик и вой.'),
            ('You hear music and singing from the north.', 'С севера доносятся музыка и пение.'),
            ('You hear a growl to the east and footsteps to the west.',
             'Вы слышите рычание на востоке и шаги на западе.'),
            ('You hear a growl from the east and footsteps from the west.',
             'Вы слышите рычание с востока и шаги с запада.'),
            ('You hear a quiet movement from the northeast and music to the southwest.',
             'Вы слышите тихий шорох с северо-востока и музыку на юго-западе.'),
            ('You hear quiet grinding in the east, a scream from the southwest, and singing to the south.',
             'Вы слышите тихий скрежет на востоке, крик с юго-запада и пение на юге.'),
            ('Вы слышите, как Музыка и Пение на Юг.', 'Вы слышите музыку и пение на юге.'),
            ('Вы слышите, как Громкий скрежет и Шумное движение с СЗ.',
             'С северо-запада доносятся громкий скрежет и громкий топот.'),
            ('Вы слышите, как Пение на Восток и Музыка на Север.',
             'Вы слышите пение на востоке и музыку на севере.'),
            ('Вы слышите, как Тихое движение с СЗ и footsteps на Юг.',
             'Вы слышите тихий шорох с северо-запада и шаги на юге.')]:
        event(source, expected)
        assert show('announcement', expected, False) == expected
    for raw in ('a growl to the east and footsteps', 'music and the Song of Gold',
                'a scream to the southeast and a voice from the Sea of Salt',
                'distant footsteps and a growl from the north', 'a cry for help and a scream',
                'a howl and a wolf', 'a door open and footsteps', 'nearby music and singing from the west',
                'a distant scream and a howl to the Fens', 'singing and a voice telling a story',
                'singing and "Music"', 'a roar nor a howl', 'the Music and Dance of Rain'):
        assert call('field_event', 'You hear ' + raw + '.') is None, raw


def wading(event, call, show):
    # Synthetic movement strings use the seven actual depth markers.
    for raw, native, dat in [('water', 'вода', 'воде'), ('salt water', 'солёная вода', 'солёной воде'),
                             ('stagnant water', 'стоячая вода', 'стоячей воде'),
                             ('stagnant salt water', 'стоячая солёная вода', 'стоячей солёной воде')]:
        for depth in range(1, 8):
            mark = f' [{depth}/7]'
            event(f'You wade through {raw}{mark}.', 'Вы бредёте по ' + dat + mark + '.')
            event(f'Вы are wading through {native}{mark}.', 'Вы бредёте по ' + dat + mark + '.')
    for raw, expected in [
            ('You wade through the water.', 'Вы бредёте по воде.'),
            ('You wade through the mud and slush.', 'Вы бредёте по грязи и слякоти.'),
            ('You are wading through deep snow.', 'Вы бредёте по глубокому снегу.'),
            ('You wade east through muddy water.', 'Вы бредёте на восток по мутной воде.'),
            ('You wade through the icy water to the west.', 'Вы бредёте на запад по ледяной воде.'),
            ('You are wading through the shallow water to the southwest.', 'Вы идёте на юго-запад по мелководью.'),
            ('You wade northwest through salt water [2/7].', 'Вы бредёте на северо-запад по солёной воде [2/7].'),
            ('You are wading through a brook.', 'Вы переходите ручей вброд.'),
            ('You wade through a puddle of water.', 'Вы бредёте по луже воды.'),
            ('You are standing in a puddle of water.', 'Вы стоите в луже воды.'),
            ('You walk through the murky water.', 'Вы идёте по мутной воде.'),
            ('You see a puddle of water.', 'Вы видите лужу воды.')]:
        event(raw, expected)
    for word, noun in [('a puddle of water', 'лужа воды'), ('murky water', 'мутная вода')]:
        assert call('field_tile', word) == noun
    for word in ('magma [2/7]', 'lava [1/7]', 'water [8/7]', 'mud [1/7]', 'the ice', 'a bridge', 'a painting',
                 'a sword', 'the forest', 'water and lava', 'a pool of blood', 'salt water from the north',
                 'shallow water to the West Gate', 'mud and a crowd', 'a snow goat'):
        assert call('field_event', 'You wade through ' + word + '.') is None, word
    for raw in ('You ford the snow.', 'You ford the mud.', 'You ford water [3/7].',
                'You wade NE through water to the north.', 'You wade somewhere through water.'):
        assert call('field_event', raw) is None, raw


def injury_phrases(event, call, show):
    # These are generated unit-health sentences. L18101/2 have their own
    # finite verb. L18078..80, L18113..15 are degrees of swelling.
    for raw, full, short in [
            ('His left forearm has a compound fracture.', 'У него открытый перелом левого предплечья.',
             'Открытый перелом левого предплечья.'),
            ('Her right leg has a compound fracture.', 'У неё открытый перелом правой ноги.',
             'Открытый перелом правой ноги.'),
            ('Your left true ribs have compound fractures.', 'У вас открытые переломы левых истинных рёбер.',
             'Открытые переломы левых истинных рёбер.'),
            ('Его ступни have compound fractures.', 'У него открытые переломы ступней.', 'Открытые переломы ступней.'),
            ('Её правая голень has a compound fracture.', 'У неё открытый перелом правой голени.',
             'Открытый перелом правой голени.'),
            ('Your right arm has a compound fracture.', 'У вас открытый перелом правой руки.',
             'Открытый перелом правой руки.'),
            ('Её левые истинные рёбра have compound fractures.', 'У неё открытые переломы левых истинных рёбер.',
             'Открытые переломы левых истинных рёбер.'),
            ('Your left wrist is fractured.', 'У вас трещина в левом запястье.', 'Трещина в левом запястье.'),
            ('Her right false ribs are fractured.', 'У неё трещины в правых ложных рёбрах.',
             'Трещины в правых ложных рёбрах.'),
            ('My lower jaw is fractured.', 'У меня трещина в нижней челюсти.', 'Трещина в нижней челюсти.'),
            ('His left forearm is fractured.', 'У него трещина в левом предплечье.', 'Трещина в левом предплечье.'),
            ('His left hand is swollen.', 'У него опухла левая кисть.', 'Левая кисть опухла.'),
            ('Its nose is slightly swollen.', 'У него слегка опух нос.', 'Нос слегка опух.'),
            ('Her forehead is quite swollen.', 'У неё заметно опух лоб.', 'Лоб заметно опух.'),
            ('His right foot is very swollen.', 'У него сильно опухла правая ступня.', 'Правая ступня сильно опухла.'),
            ('His ears are heavily swollen.', 'У него сильно распухли уши.', 'Уши сильно распухли.'),
            ('Their right cheek is completely swollen.', 'У них вся правая щека распухла.',
             'Вся правая щека распухла.'),
            ('Your inner ear is swollen.', 'У вас опухло внутреннее ухо.', 'Внутреннее ухо опухло.'),
            ('Her feet are swollen.', 'У неё опухли ступни.', 'Ступни опухли.'),
            ('Его левая кисть слегка опух.', 'У него слегка опухла левая кисть.', 'Левая кисть слегка опухла.'),
            ('Ваши ступни сильно распух.', 'У вас сильно распухли ступни.', 'Ступни сильно распухли.'),
            ('Её правое ухо раздут.', 'У неё опухло правое ухо.', 'Правое ухо опухло.'),
            ('His nose is frozen.', 'У него замёрз нос.', 'Нос замёрз.'),
            ('Her left hand is frozen.', 'У неё замёрзла левая кисть.', 'Левая кисть замёрзла.'),
            ('Your left ear is frozen.', 'У вас замёрзло левое ухо.', 'Левое ухо замёрзло.'),
            ('His feet are frozen.', 'У него замёрзли ступни.', 'Ступни замёрзли.'),
            ('His back teeth are rotten.', 'У него сгнили коренные зубы.', 'Коренные зубы сгнили.'),
            ('His guts are spilled.', 'У него выпали кишки.', 'Кишки выпали.'),
            ('Her left wrist is fractured.  Her right cheek is swollen.',
             'У неё трещина в левом запястье.  У неё опухла правая щека.',
             'Трещина в левом запястье.  Правая щека опухла.')]:
        for compact, expected in ((False, full), (True, short)):
            actual = show('wound_text', raw, compact)
            assert actual == expected, (raw, expected, actual)
            assert show('wound_text', expected, compact) == expected
            assert show('announcement', raw, compact) == expected, raw
    for raw in ('His left glove is swollen.', 'His left hand is swollen with pride.',
                'His left hand has a compound fracture of the wrist.', 'His sword is fractured.',
                'His stomach has a compound fracture.', '«Her left wrist is fractured.»',
                'Her frozen pond is here.', 'Its snow-covered branch has a compound fracture.'):
        assert show('wound_text', raw, False) == raw, raw


def travel_distances(event, call, show):
    # The site finder already handles the abbreviated atlas card.
    # These synthetic free-standing messages use L24791/2/4, L24805,
    # L5219..5224 and L41442 with an explicit destination bearing.
    for source, expected in [
            ("A day's travel to the north.", 'День пути на север.'),
            ("A half day's travel to the northeast.", 'Полдня пути на северо-восток.'),
            ("Nearly a day's travel NE.", 'Почти день пути на северо-восток.'),
            ("More than a day's travel south.", 'Больше дня пути на юг.'),
            ("1/2 day's travel to the SW.", 'Полдня пути на юго-запад.'),
            ('A short walk to the west.', 'Пара шагов на запад.'),
            ('A short trip to the east.', 'Недалеко на восток.'),
            ('полдня пути to the north-northwest.', 'Полдня пути на северо-северо-запад.'),
            ('почти день пути to the NNE.', 'Почти день пути на северо-северо-восток.'),
            ('в паре шагов to the SW.', 'Пара шагов на юго-запад.'),
            ('The signs lead to the west.', 'Следы ведут на запад.'),
            ('The signs lead to the east-northeast.', 'Следы ведут на восток-северо-восток.'),
            ('The signs lead to the СВ.', 'Следы ведут на северо-восток.'),
            ('The signs lead на Юг.', 'Следы ведут на юг.')]:
        event(source, expected)
    ui = dict(rows('exe_dict', BUILD))
    for label, expected in [("nearly a day's travel", 'Почти день пути'), ("a half day's travel", 'Полдня пути'),
                            ("a day's travel", 'День пути'), ('a short walk', 'Пара шагов'),
                            ('A short trip', 'Недалеко'), ("1/2 day's travel", 'Полдня пути')]:
        for phrase in (label, ui[label]):
            event(phrase + ' to the northeast.', expected + ' на северо-восток.')
    for count, days in [(1, 'день'), (2, 'дня'), (4, 'дня'), (5, 'дней'), (11, 'дней'),
                        (12, 'дней'), (14, 'дней'), (20, 'дней'), (21, 'день'), (22, 'дня'),
                        (25, 'дней'), (101, 'день'), (112, 'дней'), (124, 'дня')]:
        event(f"{count} days' travel to the southeast.", f'{count} {days} пути на юго-восток.')
        event(f'{count} дней пути to the WNW.', f'{count} {days} пути на западо-северо-запад.')
        event(f'{count} дней пути на СЗ.', f'{count} {days} пути на северо-запад.')
    for raw in ("A day's travel in the rain.", "A day's travel to the West Gate.", "0 days' travel north.",
                "2.5 days' travel west.", "-3 days' travel north.", "1e9 days' travel north.",
                "01 days' travel to the west.", "2 days' travel to the Northwest Passage.",
                "The signs lead to the mountains.", 'The signs lead to the North Star.', 'A short walk.',
                'До поселения: 2 дня пути на СЗ', 'День пути на север.', 'Следы ведут на север.'):
        assert call('field_event', raw) is None, raw


def animal_groups(event, call, show):
    # A track can belong to a group. Do not treat its name as an
    # inventory item, a singular actor with a number, or a type of tree.
    for raw, subject, gen in [
            ('wolves', 'волки', 'волков'), ('foxes', 'лисы', 'лис'),
            ('dogs', 'собаки', 'собак'), ('hares', 'зайцы', 'зайцев'),
            ('ravens', 'чёрные вороны', 'чёрных воронов'),
            ('raven hatchlings', 'детёныши чёрного ворона', 'детёнышей чёрного ворона'),
            ('mountain goats', 'снежные козы', 'снежных коз'), ('snow goats', 'снежные козы', 'снежных коз'),
            ('giant cave spiders', 'гигантские пещерные пауки', 'гигантских пещерных пауков'),
            ('geese', 'гуси', 'гусей'), ('horses', 'лошади', 'лошадей'),
            ('kittens', 'котята', 'котят'), ('goblins', 'гоблины', 'гоблинов'),
            ('dwarves', 'дварфы', 'дварфов'), ('elves', 'эльфы', 'эльфов'), ('humans', 'люди', 'людей')]:
        event(f'You see {raw} to the northeast.', f'Вы видите {gen} на северо-востоке.')
        event(f'You see the {raw}.', f'Вы видите {gen}.')
        event(f'Вы видите {subject} на СЗ.', f'Вы видите {gen} на северо-западе.')
        event(f'The {raw} are caught in a cloud of dust!', f'{subject.capitalize()} попадают в облако пыли!')
        event(f'The {raw} cannot hold the terrain.', f'{subject.capitalize()} не могут ухватиться за опору.')
        event(f'You see fresh {raw} tracks in the snow.', f'Вы видите на снегу свежие следы {gen}.')
        assert call('field_tile', raw) is None, raw
        assert call('field_event', f'The {raw} is caught in a cloud of dust!') is None, raw
    for raw, ru in [
            ("You see the wolves' tracks in the mud.", 'Вы видите в грязи следы волков.'),
            ("You find the snow goat's tracks in the snow.", 'Вы находите на снегу следы снежной козы.'),
            ("You see a wolf's left paw imprint.", 'Вы видите отпечаток левой лапы волка.'),
            ("You see the geese's tracks in the snow.", 'Вы видите на снегу следы гусей.'),
            ('You see wolves to the north and foxes to the south.', 'Вы видите волков на севере и лис на юге.'),
            ('You see a wolf and the dogs on the ice.', 'Вы видите на льду волка и собак.'),
            ('You see mountain goats and a snow-covered birch tree.', 'Вы видите снежных коз и заснеженную берёзу.')]:
        event(raw, ru)
    for raw in ('The wolves 2 are caught in a cloud of dust!', 'The wolf are caught in a cloud of dust!',
                'The wolves of dusk cannot hold the terrain.', 'The Bears of Old are caught in a cloud of dust!',
                'The oak trees cannot hold the terrain.', 'You see a wolves.', 'You see the wolfes.',
                'You see the paintings.', 'You see +iron spears+.', 'You see a sword in the snow.',
                "You see Urist's tracks.", "You see the wolf's tracks from the Iron Gate.",
                'You see a Snow Goat Sword.', 'You see clouds of wolves.'):
        assert call('field_event', raw) is None, raw


def action_limits(event, call, show):
    # L25861 and L25836 are inserted after a name. The complete reasons
    # for the jump failing have their own translations in reports.tsv.
    for who, stem in [
            ('I', 'Я не могу'), ('You', 'Вы не можете'), ('We', 'Мы не можем'), ('They', 'Они не могут'),
            ('Everyone', 'Никто не может'), ('Everybody', 'Никто не может'),
            ('He', 'Он не может'), ('She', 'Она не может'), ('The snow goat', 'Снежная коза не может'),
            ('The goblin 3', 'Гоблин 3 не может'), ('The farmer', 'Фермер не может'),
            ('The wolves', 'Волки не могут'), ('The dwarves', 'Дварфы не могут'),
            ('The raven hatchlings', 'Детёныши чёрного ворона не могут')]:
        for word, verb in [('jump', 'прыгать'), ('speak', 'говорить')]:
            event(who + ' cannot ' + word + '.', stem + ' ' + verb + '.')
            event(who + ' не может ' + verb + '.', stem + ' ' + verb + '.')
    for src, ru in [
            ('Вы не может прыгать.', 'Вы не можете прыгать.'),
            ('Они не может говорить.', 'Они не могут говорить.'),
            ('Волки не может прыгать.', 'Волки не могут прыгать.'),
            ('Дварфы не может говорить.', 'Дварфы не могут говорить.'),
            ('Лисы не может ухватиться за опору.', 'Лисы не могут ухватиться за опору.'),
            ('Я не может прыгать.', 'Я не могу прыгать.')]:
        event(src, ru)
        assert show('announcement', ru, False) == ru
    for src in ('The sword cannot jump.', 'The Goblins of Gold cannot jump.', 'You cannot jump over the gate.',
                'The wolf cannot speak my language.', 'The wolves 2 cannot jump.', '«The elf cannot speak.»',
                'Urist: You cannot jump.', 'Небо не может говорить.', 'The left arm cannot jump.'):
        assert call('field_event', src) is None, src
    ui = dict(rows('exe_dict', BUILD))
    assert ui['Where will you jump?'] == 'Куда хотите прыгнуть?'
    assert ui['Jump to the '] == 'Прыгнуть на '
    for part in ['north', 'northeast', 'east', 'southeast', 'south', 'southwest', 'west', 'northwest']:
        assert show('near_action', 'Jump to the ' + part, 54) == show('near_action', ui['Jump to the '] + part, 54)
    for raw, expected in [('You cannot jump while wrestling.', 'Во время борьбы прыгать нельзя.'),
                          ('There is nowhere to jump.', 'Здесь некуда прыгнуть.'),
                          ('You cannot jump while in the air.', 'Пока вы в воздухе, прыгнуть нельзя.'),
                          ('You are too injured to jump.', 'Раны не дают вам прыгнуть.'),
                          ('You cannot jump while swimming.', 'Пока вы плывёте, прыгнуть нельзя.'),
                          ('You cannot jump while prone.', 'Чтобы прыгнуть, нужно встать.')]:
        assert call('translate_report', raw) == show('announcement', raw, False) == ui[raw] == expected


def terrain_grip(event, call, show):
    # L25843 is shared with the combat grapple. Only a recognised scenic
    # support warrants the environmental sense of "grab".
    for raw, noun, acc, place in [
            ('oak branch', 'ветка дуба', 'ветку дуба', 'ветке дуба'),
            ('oak trunk', 'ствол дуба', 'ствол дуба', 'стволе дуба'),
            ('birch tree', 'берёза', 'берёзу', 'берёзе'),
            ('snow-covered birch branch', 'заснеженная ветка берёзы',
             'заснеженную ветку берёзы', 'заснеженной ветке берёзы'),
            ('granite wall', 'гранитная стена', 'гранитную стену', 'гранитной стене'),
            ('snow-covered granite wall', 'заснеженная гранитная стена',
             'заснеженную гранитную стену', 'заснеженной гранитной стене'),
            ('stone pillar', 'каменная колонна', 'каменную колонну', 'каменной колонне'),
            ('ice wall', 'ледяная стена', 'ледяную стену', 'ледяной стене'),
            ('oak pillar', 'колонна из дуба', 'колонну из дуба', 'колонне из дуба')]:
        for label in ('the ' + raw, noun):
            event('You fail to grab ' + label + '!', 'Вам не удаётся ухватиться за ' + acc + '!')
            event('You grab ' + label + '.', 'Вы хватаетесь за ' + acc + '.')
            event('You hang from ' + label + '.', 'Вы висите на ' + place + '.')
            assert show('near_action', 'Hold ' + label + ' (NE)', 72) == 'Ухватиться за ' + acc + ' (Северо-восток)'
            assert show('near_action', 'Hang from ' + label + ' (N)', 72) == 'Повиснуть на ' + place + ' (Север)'
        event('Не получилось ухватиться за ' + noun + '.', 'Вам не удаётся ухватиться за ' + acc + '.')
    event('You release your hold on the birch branch.', 'Вы отпускаете ветку берёзы.')
    event('You release your hold on the oak pillar.', 'Вы отцепляетесь от колонны из дуба.')
    event('You release your hold on the ice wall.', 'Вы отцепляетесь от ледяной стены.')
    assert show('near_action', 'Release hold on the granite wall (NE)', 55) == 'Отцепиться от гранитной стены (Северо-восток)'
    assert show('near_action', 'Climb to the stone pillar (W)', 55) == 'Взобраться на каменную колонну (Запад)'
    for src, ru in [('You fail to grab the goblin!', 'Вам не удаётся схватить гоблина!'),
                    ('You fail to grab the +iron spear+!', 'Вам не удаётся схватить +железное копьё+!')]:
        assert call('field_event', src) is None
        assert show('announcement', src, False) == ru
    for label in ('город', 'ветку дуба', 'ледяную стену'):
        assert not call('field_native_lead', 'Не получилось ухватиться за ' + label + '.')
    for target in ('the wolf', 'the snow goat', 'a +birch spear+', 'Urist', 'the left hand', 'the mud',
                   'the Temple of Trees', 'the oak branch and run', 'a bucket of ice', 'a wall of fire'):
        for prefix in ('You fail to grab ', 'You grab ', 'You hang from ', 'You release your hold on '):
            assert call('field_event', prefix + target + '.') is None, target


def legacy_camp(event, call, show):
    # Older saves can contain the final Russian string, including the
    # obsolete native prefix. Treat only complete actions as reports.
    for beginning, corrected in [
            ('Вы чувствуете себя слишком упорно смотрящим на ', 'Под чужими взглядами вы не можете '),
            ('Вы не чувствуете себя в достаточной безопасности для ', 'Здесь слишком опасно, чтобы ')]:
        for old, verb in [('разжигать огонь', 'развести костёр'), ('рубить деревья', 'рубить деревья'),
                          ('сочинять', 'сочинять'), ('писать', 'писать'), ('путешествие', 'отправиться в путь'),
                          ('спать', 'заснуть'), ('отдых', 'отдохнуть'), ('ждать', 'подождать')]:
            event(beginning + old + '.', corrected + verb + '.')
            assert show('announcement', corrected + verb + '.', False) == corrected + verb + '.'
        for tail in ('долгой дороги', 'Уриста', 'путешествие в горы', 'сон в городе', '«Огонь»'):
            text = beginning + tail + '.'
            assert not call('field_native_lead', text)
            assert call('field_event', text) is None
            assert show('announcement', text, False) == text


def local_weather(event, call, show):
    # Synthetic combinations of the two L27244/L27249 fragments, with
    # substances also used in questions and descriptions of precipitation.
    for substance, label, predicate in [
            ('Mud', 'Грязь', 'льётся грязь'), ('Dust', 'Пыль', 'сыплется пыль'),
            ('Soot', 'Сажа', 'сыплется сажа'), ('Sand', 'Песок', 'сыплется песок'),
            ('Slime', 'Слизь', 'капает слизь'), ('Vomit', 'Рвота', 'льётся рвота'),
            ('Filth', 'Нечистоты', 'сыплются нечистоты'), ('Water', 'Вода', 'льётся вода')]:
        for raw in (substance + ' is falling from the sky.', label + ' is falling с неба.',
                    substance + ' падает с неба.', label + ' падает с неба.'):
            event(raw, 'С неба ' + predicate + '.')
    event('There is fog outside.', 'Снаружи туман.')
    event('There is a mist outside.', 'Снаружи дымка.')
    event('It is hot.', 'Жарко.')
    event('It is cold.', 'Очень холодно.')
    event('The sky is clear.', 'Небо ясное.')
    event('The sky above you is clear.', 'Над вами ясное небо.')
    event('It is raining lightly.', 'Идёт мелкий дождь.')
    event('There is a light breeze blowing from the west.', 'С запада дует лёгкий ветерок.')
    event('There is a strong wind blowing from the east.', 'С востока дует сильный ветер.')
    for where, lead in [('outside', 'Снаружи'), ('here', 'Здесь')]:
        for condition, state in [
                ('deathly cold', 'смертельный мороз'), ('below freezing', 'температура ниже нуля'),
                ('freezing', 'морозно'), ('cold', 'холодно'), ('cool', 'прохладно'), ('warm', 'тепло'),
                ('hot', 'жарко'), ('scorching', 'палящий жар'), ('windy', 'ветрено'),
                ('snowing', 'идёт снег'), ('raining', 'идёт дождь'), ('raining heavily', 'идёт сильный дождь'),
                ('snowing heavily', 'идёт сильный снег'), ('raining lightly', 'идёт мелкий дождь')]:
            event(f'It is {condition} {where}.', lead + ' ' + state + '.')
        for cover, desc in [('fog', 'туман'), ('thick fog', 'густой туман'), ('a mist', 'дымка'),
                            ('a thin mist', 'лёгкая дымка'), ('no wind', 'безветренно')]:
            event(f'There is {cover} {where}.', lead + ' ' + desc + '.')
    for raw in ('A dust storm is falling from the sky.', 'The Ash King is falling from the sky.',
                'Snow goat is falling from the sky.', 'Water is falling from the roof.',
                'It is hot iron outside.', 'It is raining lightly on the tent.', 'It is noon outside the tower.',
                'There is a strong wind blowing from the West Tower.', 'The sky is clear of birds.',
                'Зола падает с потолка.', 'Грязь падает с неба на мост.'):
        assert call('field_event', raw) is None, raw


def native_ground(event, call, show):
    # Rebuild the uninflected labels that reach the HUD after the native
    # dictionary has replaced every fragment, including L24819 " is here.".
    ui = dict(rows('exe_dict', BUILD))
    for label, material, expected in [
            ('A smear of ', 'blood', 'пятно крови'),
            ('A pool of ', 'water', 'лужа воды'),
            ('A pool of ', 'wolf blood', 'лужа крови волка'),
            ('A spattering of ', 'mud', 'брызги грязи'),
            ('A spattering of ', 'blood', 'брызги крови'),
            ('A pile of ', 'snow', 'куча снега'),
            ('A small pile of ', 'snow', 'кучка снега'),
            ('A dusting of ', 'snow', 'тонкий слой снега'),
            ('A thin layer of ', 'ice', 'тонкий слой льда'),
            ('A thin layer of ', 'mud', 'тонкий слой грязи'),
            ('A thin layer of ', 'ash', 'тонкий слой золы')]:
        src = ui[label] + ' '.join(ui[x] for x in material.split()) + ui[' is here.']
        event(src, 'Здесь ' + expected + '.')
        assert call('field_native_lead', src)
        assert not call('field_native_lead', 'Здесь ' + expected + '.')
    event('Слабый волк след на снег здесь.', 'Здесь на снегу едва заметный след волка.')
    event('Глубокий правая ступня след на снег здесь.', 'Здесь на снегу глубокий след правой ступни.')
    event('Едва заметные волк следы здесь.', 'Здесь едва заметные следы волка.')
    event('A ' + ui['thick '] + 'layer of ' + ui['ice'] + ui[' is here.'], 'Здесь толстый слой льда.')
    event('A thick слой of snow is here.', 'Здесь толстый слой снега.')
    for src in ('Пятно крови здесь.', 'Лужа воды здесь.', 'Куча вещей здесь.', 'Волк здесь.',
                'Ваши следы здесь.', 'Я видел след здесь.', 'Кучка «Лёд» здесь.', 'Тонкий слой снега здесь.'):
        assert not call('field_native_lead', src), src
        assert show('announcement', src, False) == src


def surface_layers(event, call, show):
    # L9213..9220 label the whole layer. The same material by itself can
    # instead be a creature, a tree, an item or the name of a settlement.
    for raw, title, acc in [
            ('A pool of water', 'лужа воды', 'лужу воды'),
            ('A pool of stagnant salt water', 'лужа стоячей солёной воды', 'лужу стоячей солёной воды'),
            ('A pool of blood', 'лужа крови', 'лужу крови'),
            ('A pool of wolf blood', 'лужа крови волка', 'лужу крови волка'),
            ('A spattering of mud', 'брызги грязи', 'брызги грязи'),
            ('A smear of blood', 'мазок крови', 'мазок крови'),
            ('A small pile of snow', 'кучка снега', 'кучку снега'),
            ('A pile of snow', 'куча снега', 'кучу снега'),
            ('A dusting of snow', 'тонкий слой снега', 'тонкий слой снега'),
            ('A thin layer of snow', 'тонкий слой снега', 'тонкий слой снега'),
            ('A thick layer of ice', 'толстый слой льда', 'толстый слой льда'),
            ('A thin layer of ash', 'тонкий слой золы', 'тонкий слой золы'),
            ('A thick layer of mud', 'толстый слой грязи', 'толстый слой грязи'),
            ('A Campfire', 'костёр', 'костёр'), ('A Fire', 'огонь', 'огонь')]:
        assert call('field_tile', raw) == title, (raw, call('field_tile', raw))
        event(raw + ' is here.', 'Здесь ' + title + '.')
        event('You see ' + raw.lower() + '.', 'Вы видите ' + acc + '.')
        assert show('near_action', 'Look at ' + raw + ' (SW)', 55) == 'Осмотреть ' + acc + ' (Юго-запад)'
    for text, ru in [
            ('Лужа water здесь.', 'Здесь лужа воды.'),
            ('Кучка snow здесь.', 'Здесь кучка снега.'),
            ('A thin layer of снег здесь.', 'Здесь тонкий слой снега.'),
            ('A pool of ogress blood is here.', 'Здесь лужа крови огрихи.'),
            ('You see a pool of fox blood to the east.', 'Вы видите лужу крови лисы на востоке.'),
            ('A wolf is here.', 'Здесь волк.')]:
        event(text, ru)
    for text in ('A pile of snow goat', 'A pool of «Snow»', 'A layer of snow from the North',
                 "A pool of Urist's blood", 'A pool of Moon Lake water', 'A smear of unknown blood', 'Fire'):
        assert call('field_tile', text) is None, text
    assert show('near_action', 'Move to A Campfire (S)', 54) == 'Перейти к костру (Юг)'
    assert show('near_action', 'Fire (S)', 54) is None


def tree_parts(event, call, show):
    for label, nominative, dative in [
            ('trees', 'деревья', 'деревьям'), ('oak trees', 'дубы', 'дубам'),
            ('apple trees', 'яблони', 'яблоням'), ('birch trees', 'берёзы', 'берёзам'),
            ('snow-covered pine trees', 'заснеженные сосны', 'заснеженным соснам'),
            ('blueberry bushes', 'кусты голубики', 'кустам голубики'),
            ('snow-covered bushes', 'заснеженные кусты', 'заснеженным кустам'),
            ('snow-covered blackberry bushes', 'заснеженные кусты ежевики', 'заснеженным кустам ежевики'),
            ('the oak tree leaves', 'листья дуба', 'листьям дуба'),
            ('the branches of the apple tree', 'ветви яблони', 'ветвям яблони'),
            ('the roots of the birch tree', 'корни берёзы', 'корням берёзы'),
            ('a branch of the oak tree', 'ветка дуба', 'ветке дуба'),
            ('the pine tree trunk', 'ствол сосны', 'стволу сосны'),
            ('the snow-covered birch', 'заснеженная берёза', 'заснеженной берёзе')]:
        assert call('field_tile', label) == nominative, (label, call('field_tile', label))
        assert call('field_tile', nominative) == nominative, nominative
        move = show('near_action', 'Move to ' + label + ' (S)', 54)
        assert move == f'Перейти к {dative} (Юг)', (label, move)
    for raw, ru in [
            ('You see oak trees to the northeast.', 'Вы видите дубы на северо-востоке.'),
            ('You see birch trees in the snow.', 'Вы видите на снегу берёзы.'),
            ('You see a branch of the apple tree.', 'Вы видите ветку яблони.'),
            ('You see the roots of the oak tree.', 'Вы видите корни дуба.'),
            ('You see blueberry bushes to the west.', 'Вы видите кусты голубики на западе.'),
            ('You walk through the snow-covered bushes.', 'Вы пробираетесь сквозь заснеженные кусты.'),
            ('You walk through the raspberry bushes.', 'Вы пробираетесь сквозь кусты малины.'),
            ('You walk through the trees.', 'Вы идёте между деревьями.'),
            ('You climb up the snow-covered birch.', 'Вы забираетесь на заснеженную берёзу.')]:
        event(raw, ru)
    for text in ('apple', 'apples', 'blueberries', 'birch wood', 'oaken', 'the branch of the Oak Guard',
                 'trees of Glory', 'pine wood trees', 'snow-covered axe', 'branch of a snow goat'):
        assert call('field_tile', text) is None, text
    for text in ('You climb up the trees.', 'You climb up the bushes.', 'You climb down the apple.',
                 'You walk through the apple.', 'You climb up the birch trees.'):
        assert call('field_event', text) is None, text


def tree_groups(event, call, show):
    # A fruit may be a mass noun even where the source clearly says "trees".
    for raw, group, dat, ins in [
            ('almond', 'миндальные деревья', 'миндальным деревьям', 'миндальными деревьями'),
            ('avocado', 'деревья авокадо', 'деревьям авокадо', 'деревьями авокадо'),
            ('cashew', 'деревья кешью', 'деревьям кешью', 'деревьями кешью'),
            ('ginkgo', 'деревья гинкго', 'деревьям гинкго', 'деревьями гинкго'),
            ('lychee', 'деревья личи', 'деревьям личи', 'деревьями личи'),
            ('mango', 'деревья манго', 'деревьям манго', 'деревьями манго'),
            ('persimmon', 'деревья хурмы', 'деревьям хурмы', 'деревьями хурмы'),
            ('pomelo', 'деревья помело', 'деревьям помело', 'деревьями помело')]:
        noun = raw + ' trees'
        assert call('field_tile', noun) == group == call('field_tile', group), raw
        assert call('field_tile', raw + ' tree') != group, raw
        event('You see the ' + noun + '.', 'Вы видите ' + group + '.')
        event('You walk through the ' + noun + '.', 'Вы идёте между ' + ins + '.')
        event('You walk through the snow-covered ' + noun + '.', 'Вы идёте между заснеженными ' + ins + '.')
        assert show('near_action', 'Move to ' + noun + ' (South)', 55) == 'Перейти к ' + dat + ' (Юг)'
        assert call('field_event', 'You climb up the ' + noun + '.') is None, noun
    event('You see a persimmon tree.', 'Вы видите хурму.')
    event('You walk through the apple trees.', 'Вы идёте между яблонями.')
    for kind, label, dat in [('abaca tree', 'абака', 'абаке'), ('banana tree', 'банановое дерево', 'банановому дереву'),
                             ('saguaro', 'сагуаро', 'сагуаро')]:
        assert call('field_tile', kind) == label == call('field_tile', label), (kind, label)
        assert show('near_action', f'Move to {kind} (E)', 55) == f'Перейти к {dat} (Восток)'
    event('You see the leaves of a banana tree.', 'Вы видите листья бананового дерева.')
    event('You see the abaca tree.', 'Вы видите абаку.')
    event('You see a snow-covered banana tree.', 'Вы видите заснеженное банановое дерево.')
    event('You walk through the saguaros.', 'Вы идёте между кактусами сагуаро.')
    assert show('announcement', 'You see a banana.', False) == 'Вы видите банан.'
    assert show('announcement', 'You see a saguaro fruit.', False) == 'Вы видите плод сагуаро.'
    assert call('field_tile', 'a banana') is None
    assert call('field_tile', 'saguaro rib tree') is None


def tree_ages(event, call, show):
    # L38101 and L38106 are distinct ("Sapling" and " Sapling").
    # L38107, L38174 and L38186 are adjectives supplied before a map noun.
    for raw, label, dat, acc in [
            ('oak саженец', 'саженец дуба', 'саженцу дуба', None),
            ('дуб саженец', 'саженец дуба', 'саженцу дуба', None),
            ('Apple Sapling', 'саженец яблони', 'саженцу яблони', None),
            ('Young birch sapling', 'молодой саженец берёзы', 'молодому саженцу берёзы', None),
            ('Молодой берёза саженец', 'молодой саженец берёзы', 'молодому саженцу берёзы', None),
            ('a young tree', 'молодое дерево', 'молодому дереву', None),
            ('Young willow', 'молодая ива', 'молодой иве', 'молодую иву'),
            ('Молодой ива', 'молодая ива', 'молодой иве', 'молодую иву'),
            ('a young oak tree', 'молодой дуб', 'молодому дубу', None),
            ('a dead ash tree', 'мёртвый ясень', 'мёртвому ясеню', None),
            ('Мёртвый берёза', 'мёртвая берёза', 'мёртвой берёзе', 'мёртвую берёзу'),
            ('Dry pine tree', 'сухая сосна', 'сухой сосне', 'сухую сосну'),
            ('young apple trees', 'молодые яблони', 'молодым яблоням', None),
            ('dead trees', 'мёртвые деревья', 'мёртвым деревьям', None),
            ('the branch of a young birch tree', 'ветка молодой берёзы', 'ветке молодой берёзы',
             'ветку молодой берёзы'),
            ('snow-covered young apple tree', 'заснеженная молодая яблоня', 'заснеженной молодой яблоне',
             'заснеженную молодую яблоню')]:
        for key in (raw, label):
            assert call('field_tile', key) == label, (key, call('field_tile', key))
            event('You see ' + key + '.', 'Вы видите ' + (acc or label) + '.')
            assert show('near_action', 'Move to ' + key + ' (S)', 65) == 'Перейти к ' + dat + ' (Юг)', key
    event('You climb up the young birch tree.', 'Вы забираетесь на молодую берёзу.')
    event('You climb down the dead oak tree.', 'Вы спускаетесь с мёртвого дуба.')
    event('You walk through the young apple trees.', 'Вы идёте между молодыми яблонями.')
    assert show('near_action', 'Fell the dead birch tree (NE)', 65) == 'Срубить мёртвую берёзу (Северо-восток)'
    assert show('near_action', 'Hold the branch of the young oak tree (S)', 65) == (
        'Ухватиться за ветку молодого дуба (Юг)')
    for raw in ('young wolf', 'dead wolf', 'dead snow goat', 'dry apple', 'young banana', 'young birch wood',
                'young young tree', 'dead young oak', 'a dead unknown tree', 'dead iron sword', 'dead goblin',
                'young apple tree [2]', 'unknown саженец', 'oak саженец of Urist', 'branch of a young goat'):
        assert call('field_tile', raw) is None, raw
    for src in ('You climb up a young wolf.', 'You climb up a young birch sapling.',
                'You climb up the young apple trees.'):
        assert call('field_event', src) is None, src
    for src, expected in [('an apple', 'яблоко'), ('apples', 'яблоки'), ('an oak log', 'бревно из дуба'),
                          ('a birch crutch', 'костыль из берёзы'), ('a wooden sword', 'деревянный меч')]:
        assert call('field_tile', src) is None, src
        assert show('announcement', 'You see ' + src + '.', False) == 'Вы видите ' + expected + '.'


def grass_cover(event, call, show):
    for raw, noun, dat, acc in [
            ('meadow-grass', 'мятлик', 'мятлику', 'мятлик'),
            ('cave moss', 'пещерный мох', 'пещерному мху', 'пещерный мох'),
            ('dense field sedge', 'густая полевая осока', 'густой полевой осоке', 'густую полевую осоку'),
            ('Густой полевая осока', 'густая полевая осока', 'густой полевой осоке', 'густую полевую осоку'),
            ('sparse dry hair grass', 'редкая сухая щучка', 'редкой сухой щучке', 'редкую сухую щучку'),
            ('dead common reed', 'мёртвый тростник', 'мёртвому тростнику', 'мёртвый тростник'),
            ('trampled meadow-grass', 'примятый мятлик', 'примятому мятлику', 'примятый мятлик'),
            ('trampled blue sedge', 'примятая голубая осока', 'примятой голубой осоке', 'примятую голубую осоку'),
            ('trampled common reeds', 'примятые тростники', 'примятым тростникам', 'примятые тростники'),
            ('snow-covered cave moss', 'заснеженный пещерный мох', 'заснеженному пещерному мху',
             'заснеженный пещерный мох'),
            ('floor fungi', 'напольные грибы', 'напольным грибам', 'напольные грибы'),
            ('rushes', 'ситники', 'ситникам', 'ситники'),
            ('arrow bamboo', 'стреловидный бамбук', 'стреловидному бамбуку', 'стреловидный бамбук')]:
        assert call('field_tile', raw) == noun == call('field_tile', noun), (raw, noun)
        event('You see the ' + raw + '.', 'Вы видите ' + acc + '.')
        event('You walk through the ' + raw + '.', 'Вы идёте по ' + dat + '.')
        assert show('near_action', 'Move to ' + raw + ' (E)', 64) == 'Перейти к ' + dat + ' (Восток)', raw
    for key in ('thick wool', 'trampled iron sword', 'dead wolf', 'a dead snow goat', 'a dry banana',
                'sparse dense meadow-grass', 'cave moss [3]', 'Rush of Water', 'hair grass of Urist',
                'trampled dead grass', 'dry dead field sedge', 'snow-covered *reedgrass*'):
        assert call('field_tile', key) is None, key
    assert show('announcement', 'You see hair grass [3].', False) == 'Вы видите щучку [3].'


def collected_plants(event, call, show):
    # N03-517..523. Once picked up, each intact plant must keep the same
    # name it had on the ground, including stack counts and all shortcuts.
    for raw, noun, acc in [('cotton', 'хлопчатник', 'хлопчатник'), ('flax', 'лён', 'лён'),
                           ('ramie', 'рами', 'рами'), ('hemp', 'конопля', 'коноплю'),
                           ('jute', 'джут', 'джут'), ('kenaf', 'кенаф', 'кенаф'),
                           ('long yam', 'длинный ямс', 'длинный ямс')]:
        plant = raw + ' plant'
        assert call('field_tile', plant) == noun
        assert show('near_action', f'Get {plant} (N)', 55) == f'Подобрать {acc} (Север)'
        for compact in (False, True):
            assert show('announcement', f'You take the {plant}.', compact) == f'Вы берёте {acc}.'
            assert show('announcement', f'You see {plant} [3].', compact) == f'Вы видите {acc} [3].'
        assert call('field_event', f'You see {plant} [3].') is None, plant


def growing_plants(event, call, show):
    # "cotton plant" is a living plant. Fabric and stored bundles have
    # their own quantity, condition, quality marks and inventory handlers.
    for raw, noun, dat, acc in [
            ('cotton plant', 'хлопчатник', 'хлопчатнику', 'хлопчатник'),
            ('cotton plants', 'хлопчатники', 'хлопчатникам', 'хлопчатники'),
            ('hemp plant', 'конопля', 'конопле', 'коноплю'),
            ('flax plant', 'лён', 'льну', 'лён'),
            ('ramie plant', 'рами', 'рами', 'рами'),
            ('kenaf plant', 'кенаф', 'кенафу', 'кенаф'),
            ('jute plant', 'джут', 'джуту', 'джут'),
            ('strawberry plant', 'клубника', 'клубнике', 'клубнику'),
            ('tomato plant', 'томат', 'томату', 'томат'),
            ('long yam plant', 'длинный ямс', 'длинному ямсу', 'длинный ямс'),
            ('quarry bush', 'карьерный куст', 'карьерному кусту', 'карьерный куст'),
            ('quarry bushes', 'карьерные кусты', 'карьерным кустам', 'карьерные кусты'),
            ('caper bush', 'каперсник', 'каперснику', 'каперсник'),
            ('cranberry vine', 'клюква', 'клюкве', 'клюкву'),
            ('grape vine', 'виноградная лоза', 'виноградной лозе', 'виноградную лозу'),
            ('whip vine', 'хлыстовая лоза', 'хлыстовой лозе', 'хлыстовую лозу')]:
        assert call('field_tile', raw) == noun == call('field_tile', noun), (raw, noun)
        event('You see the ' + raw + '.', 'Вы видите ' + acc + '.')
        assert show('near_action', 'Move to ' + raw + ' (SW)', 55) == 'Перейти к ' + dat + ' (Юго-запад)', raw
        assert show('near_action', 'Look at ' + raw + ' (N)', 55) == 'Осмотреть ' + acc + ' (Север)', raw
    event('You see a cotton plant.', 'Вы видите хлопчатник.')
    event('You see a flax plant and a hemp plant.', 'Вы видите лён и коноплю.')
    event('You see a snow-covered quarry bush.', 'Вы видите заснеженный карьерный куст.')
    event('You see an onion plant.', 'Вы видите репчатый лук.')
    event('You walk through the quarry bushes.', 'Вы пробираетесь сквозь карьерные кусты.')
    event('You walk through the snow-covered quarry bushes.', 'Вы пробираетесь сквозь заснеженные карьерные кусты.')
    event('You walk through the grape vines.', 'Вы пробираетесь сквозь виноградные лозы.')
    event('You walk through the whip vines.', 'Вы пробираетесь сквозь хлыстовые лозы.')
    event('You walk through the caper bushes.', 'Вы пробираетесь сквозь каперсники.')
    for raw in ('лук', 'bow', 'flax', 'cotton', 'cotton plant [3]', 'cotton plant in a bag',
                'a *cotton plant*', 'snow goat plant', 'a bush of Urist', 'a quarry bush leaf'):
        assert call('field_tile', raw) is None, raw
    for raw, acc in [('a cotton cloth', 'ткань из волокон хлопка'), ('a *cotton shirt*', '*рубаху из волокон хлопка*'),
                     ('a hemp rope', 'верёвку из волокон конопли'), ('an iron bow', 'железный лук'),
                     ('a quarry bush leaf', 'лист карьерного куста'), ('a cotton plant in a bag', 'хлопчатник в мешке')]:
        assert call('field_event', 'You see ' + raw + '.') is None
        assert show('announcement', 'You see ' + raw + '.', False) == 'Вы видите ' + acc + '.'


def wounds(show):
    # Use the same anatomical names as combat, including the distinction
    # between a hand, a fist, a wrist and a forearm.
    for limb, name in [('left forearm', 'левое предплечье'), ('right forearm', 'правое предплечье'),
                       ('left lower arm', 'левое предплечье'), ('right lower arm', 'правое предплечье'),
                       ('left hand', 'левая кисть'), ('right wrist', 'правое запястье'),
                       ('left fist', 'левый кулак'), ('right fist', 'правый кулак'),
                       ('right foot', 'правая ступня'), ('left paw', 'левая лапа')]:
        assert show('body', limb) == name, (limb, show('body', limb))
    for raw, full, short in [
            ('His right fist is covered in snow.', 'Его правый кулак покрыт снегом.', 'Правый кулак покрыт снегом.'),
            ('Your left forearm is covered in mud.', 'Ваше левое предплечье покрыто грязью.',
             'Левое предплечье покрыто грязью.'),
            ('Her left wrist is broken.', 'Её левое запястье сломано.', 'Левое запястье сломано.'),
            ('Your left foot is gone.', 'У вас нет левой ступни.', 'Нет левой ступни.'),
            ('His upper body is covered in snow and ice.', 'Его верхняя часть тела покрыта снегом и льдом.',
             'Верхняя часть тела покрыта снегом и льдом.'),
            ('Her lower body is covered in mud.', 'Её нижняя часть тела покрыта грязью.',
             'Нижняя часть тела покрыта грязью.'),
            ('Your right hand is covered in snow and the mud.', 'Ваша правая кисть покрыта снегом и грязью.',
             'Правая кисть покрыта снегом и грязью.')]:
        for compact, expected in [(False, full), (True, short)]:
            assert show('wound_text', raw, compact) == expected, raw
            assert show('announcement', raw, compact) == expected, raw
    for raw in ('His right fist of iron is broken.', 'His left hand is covered in snow goat.',
                '«Her left forearm is broken.»', 'His painting is gone.'):
        assert show('wound_text', raw, False) == raw, raw


def crossings(event, call, show):
    for source, ru in [
            ('You ford the river.', 'Вы переходите реку вброд.'),
            ('You ford the stream.', 'Вы переходите ручей вброд.'),
            ('You cross the river.', 'Вы переправляетесь через реку.'),
            ('You cross the stream.', 'Вы переходите через ручей.'),
            ('You cross the wooden bridge.', 'Вы переходите по деревянному мосту.'),
            ('You walk across the bridge.', 'Вы идёте по мосту.'),
            ('You walk across the frozen pond.', 'Вы идёте по замёрзшему пруду.'),
            ('You walk through the deep water.', 'Вы идёте по глубокой воде.'),
            ('You wade through shallow water.', 'Вы идёте по мелководью.'),
            ('You wade through the river.', 'Вы переходите реку вброд.'),
            ('You swim across the river.', 'Вы переплываете реку.'),
            ('You swim across the lake.', 'Вы переплываете озеро.'),
            ('You walk up the snow-covered slope.', 'Вы поднимаетесь по заснеженному склону.'),
            ('You walk down the slope.', 'Вы спускаетесь по склону.'),
            ('You climb to the oak tree.', 'Вы забираетесь на дуб.'),
            ('You walk through snow and mud.', 'Вы идёте по снегу и грязи.'),
            ('You walk through the grass and the snow.', 'Вы идёте по траве и снегу.'),
            ('You walk through the snow to the west.', 'Вы идёте на запад по снегу.'),
            ('You walk southeast through the mud.', 'Вы идёте на юго-восток по грязи.'),
            ('You are standing in a puddle.', 'Вы стоите в луже.'),
            ('You are standing in the mud.', 'Вы стоите в грязи.'),
            ('You are standing on the ice.', 'Вы стоите на льду.'),
            ('You are standing in the snow.', 'Вы стоите в снегу.'),
            ('Traveling through shallow water', 'Путь через мелководье'),
            ('Путь через shallow water', 'Путь через мелководье'),
            ('Traveling through the snow', 'Путь через снег')]:
        event(source, ru)
    assert call('field_event', 'Путь через вода') == 'Путь через воду'
    for source, label in [
            ('Move to a ford (West)', 'Перейти к броду (Запад)'),
            ('Look at the ford (West)', 'Осмотреть брод (Запад)'),
            ('Climb to the birch tree (SW)', 'Взобраться на берёзу (Юго-запад)'),
            ('Climb to the slope (North)', 'Взобраться на склон (Север)'),
            ('Hang from the oak branch (S)', 'Повиснуть на ветке дуба (Юг)'),
            ('Hold the oak trunk (E)', 'Ухватиться за ствол дуба (Восток)'),
            ('Hold the snow-covered birch branch (NW)', 'Ухватиться за заснеженную ветку берёзы (Северо-запад)'),
            ('Release hold on the oak branch (NE)', 'Отпустить ветку дуба (Северо-восток)'),
            ('Отпустить ветка дуба (Север)', 'Отпустить ветку дуба (Север)'),
            ('Climb down (East)', 'Спуститься (Восток)'),
            ('Climb down the birch tree (NW)', 'Спуститься с берёзы (Северо-запад)'),
            ('Climb down the slope (North)', 'Спуститься по склону (Север)'),
            ('Go below hatch (N)', 'Спуститься через люк (Север)'),
            ('Спуститься в люк (Север)', 'Спуститься через люк (Север)'),
            ('Развести костер (NE)', 'Развести костёр (Северо-восток)'),
            ('Идти на oak tree (север)', 'Перейти к дубу (Север)'),
            ('Осмотреть oak tree (северо-запада)', 'Осмотреть дуб (Северо-запад)'),
            ('Переход к снег (северо-востока)', 'Перейти к снегу (Северо-восток)'),
            ('View a slope (юго-востока)', 'Осмотреть склон (Юго-восток)'),
            ('Прыгнуть на юго-запада', 'Прыгнуть на юго-запад'),
            ('Fell the pine tree (N)', 'Срубить сосну (Север)'),
            ('Make Campfire (NW)', 'Развести костёр (Северо-запад)'),
            ('Path to here (no climbing/jumping)', 'Идти сюда без лазания и прыжков')]:
        got = show('near_action', source, 54)
        assert got == label, (source, label, got)
    for source in ('You ford the River of Light.', 'You cross the bridge of the Dead.',
                   'You walk through the snow and draw your sword.', 'You swim across the ice.',
                   'You walk through the mud to the North Gate.', 'You walk through the snow goat.',
                   'Traveling through Snow Mountain', 'You climb to the moon.'):
        assert call('field_event', source) is None, source
    for source in ('Hold the snow goat (NE)', 'Fell the tree of Urist (S)', 'Hang from the mud (NE)',
                   'Release hold on a dwarf (NE)', 'Climb down the snow goat (West)',
                   'Переход к снег (Север...', 'Переход к снег (Северный вход)', 'Идти на Совет'):
        assert show('near_action', source, 54) is None, source


def standing_places(event, call, show):
    # The Russian locative is not always the dictionary's prepositional
    # case. A "field" and a "floor" need different forms and prepositions.
    for source, place in [
            ('in a field', 'в поле'), ('on a floor', 'на полу'),
            ('in a snow-covered field', 'в заснеженном поле'), ('on a snow-covered floor', 'на заснеженном полу'),
            ('in a forest', 'в лесу'), ('in a meadow', 'на лугу'), ('in a pasture', 'на пастбище'),
            ('on the sand', 'на песке'), ('on the earth', 'на земле'), ('on the stones', 'на камнях'),
            ('on the road', 'на дороге'), ('on a path', 'на тропе'), ('on a steep slope', 'на крутом склоне'),
            ('on the snow-covered slope', 'на заснеженном склоне'), ('on the stairs', 'на ступенях'),
            ('in deep snow', 'в глубоком снегу'), ('in fresh snow', 'в свежевыпавшем снегу'),
            ('on cave moss', 'на пещерном мху'), ('on trampled cave moss', 'на примятом пещерном мху'),
            ('in a snowdrift', 'в сугробе'), ('on a wooden bridge', 'на деревянном мосту'),
            ('on the stone bridge', 'на каменном мосту'), ('on the frozen pond', 'на замёрзшем пруду'),
            ('on the frozen lake', 'на замёрзшем озере'), ('on the frozen river', 'на замёрзшей реке'),
            ('in a stream', 'в ручье'), ('in a ford', 'на броду'), ('in a pool of water', 'в луже воды'),
            ('in the muddy water', 'в мутной воде'), ('in icy water', 'в ледяной воде'),
            ('in dense dry grass', 'в густой сухой траве'), ('in trampled grass', 'в примятой траве'),
            ('in trampled blue sedge', 'в примятой голубой осоке')]:
        event('You are standing ' + source + '.', 'Вы стоите ' + place + '.')
    for ground, dat in [('a field', 'полю'), ('a meadow', 'лугу'), ('a pasture', 'пастбищу'),
                        ('a snow-covered field', 'заснеженному полю'), ('a steep slope', 'крутому склону'),
                        ('the clay', 'глине'), ('the pebbles', 'камешкам'), ('the earth', 'земле')]:
        event('You walk across ' + ground + '.', 'Вы идёте по ' + dat + '.')
        assert show('near_action', 'Move to ' + ground + ' (SW)', 55) == 'Перейти к ' + dat + ' (Юго-запад)'
    for place in ('in a snow goat', 'on a *steel sword*', 'on the Forest of Light', 'on a frozen dragon',
                  'in the lava', 'on the magma flow', 'in the river [5]', 'on the Deep Road'):
        assert call('field_event', 'You are standing ' + place + '.') is None, place


def native_headings(call, show):
    # L27269..27280 are locations in the tracking view. Walking and
    # tracks leading away from that cell still indicate a destination.
    for layer in ('exe_dict', 'dictionary'):
        ui = dict(rows(layer, BUILD))
        for point, destination, place, origin in COMPASS:
            key = 'To the ' + point
            assert ui[key] == call('field_event', key) == place.capitalize(), (layer, key, ui[key])
            assert show('announcement', 'You go to the ' + point + '.', False) == 'Вы идёте ' + destination + '.'
            assert show('announcement', 'The signs lead ' + point + '.', False) == 'Следы ведут ' + destination + '.'
            assert show('announcement', 'You hear footsteps from the ' + point + '.', False) == (
                origin.capitalize() + ' доносятся шаги.')
        assert ui['At your location'] == call('field_event', 'At your location') == 'Здесь'
        assert ui['Freshest track'] == 'Самый свежий след'
        if layer == 'exe_dict':
            assert ui[' to the east'] == ' на востоке' and ui[' to the west'] == ' на западе'
    print('Nine track headings in both UI tables, destinations and origins OK')


def native_weather_fragments(show, ui):
    # The leading modifier from L16498 cannot use one gender-specific
    # adjective for both day and night. Keep the two edge spaces intact.
    for key, name in [('day', 'день'), ('night', 'ночь'), ('dawn', 'рассвет'), ('sunset', 'закат')]:
        src = ui['Seems a pleasant enough '] + ui[key] + ui[' out there.']
        expected = f'Похоже, {name} сегодня на славу.'
        assert src == expected, (src, expected)
        for compact in (True, False):
            assert show('embedded_speech', src, compact) == expected
            assert show('announcement', 'The farmer says: ' + src, compact) == 'Фермер: ' + expected
    for src in ("No. That's disgusting.", "No.  That's disgusting."):
        for compact in (True, False):
            assert show('embedded_speech', src, compact) == 'Нет. Какая гадость.'
            assert show('announcement', 'The farmer says: ' + src, compact) == 'Фермер: Нет. Какая гадость.'
    assert show('embedded_speech', "That's disgusting.", False) == 'Это отвратительно.'
    for raw, code in [('N', 'С'), ('NE', 'СВ'), ('E', 'В'), ('SE', 'ЮВ'),
                      ('S', 'Ю'), ('SW', 'ЮЗ'), ('W', 'З'), ('NW', 'СЗ')]:
        line = ui['Track/Spoor: '] + ui['broken vegetation'] + ui['/' + raw]
        assert line == 'Следы: сломанные растения/' + code
    print('Native day/night, two versions of L25872 and eight spoor headings OK')


def travel_omens(lua, handlers, show):
    # N03-1144..1214. These sentences can appear alone, in a report or
    # after the speaker's name. Use only after the new say table is built.
    make = preview_factory(lua)
    ui = dict(rows('exe_dict', BUILD))
    inputs = [
        ("You will have a great accomplishment.", 'Вас ждёт великое свершение.'),
        ("See to your responsibilities.", 'Исполните свои обязанности.'),
        ("Today you will have a moment of weakness.", 'Сегодня вы на миг проявите слабость.'),
        ("The burden will be lifted soon.", 'Скоро с ваших плеч спадёт тяжкое бремя.'),
        ("Focus today.", 'Сегодня сосредоточьтесь на главном.'),
        ("An important decision awaits your careful deliberation.", 'Вам предстоит принять важное решение. Хорошо всё обдумайте.'),
        ("You will make your final stand.", 'Вам предстоит дать последний бой.'),
        ("Be cautious of fatigue today.", 'Сегодня берегите силы.'),
        ("Keep your own counsel today.", 'Сегодня держите свои мысли при себе.'),
        ("Do not be reckless.", 'Не поступайте опрометчиво.'),
        ("Make a change or forever remain.", 'Измените что-нибудь, иначе всё навсегда останется как есть.'),
        ("Give up the hopeless cause.", 'Оставьте это безнадёжное дело.'),
        ("Do not hold on for too long.", 'Не держитесь за это слишком долго.'),
        ("Hold to hope when all else is lost.", 'Даже когда всё потеряно, храните надежду.'),
        ("Beware those that lack passion.", 'Остерегайтесь равнодушных.'),
        ("All is not as it seems.", 'Не всё так, как кажется.'),
        ("Follow your desire.", 'Следуйте своему желанию.'),
        ("Rely on willpower to see you through.", 'В трудную минуту вас выручит сила воли.'),
        ("The partnership is one-sided.", 'В этом союзе нет взаимности.'),
        ("Look to another for what you need.", 'Попросите у другого то, что вам нужно.'),
        ("Do not be stopped by fear.", 'Не позволяйте страху остановить вас.'),
        ("Focus on living in harmony.", 'Старайтесь жить в согласии с окружающими.'),
        ("Fulfillment will be yours.", 'Вас ждёт исполнение желаний.'),
        ("Stay the course.", 'Не сворачивайте с намеченного пути.'),
        ("Expect a change.", 'Ждите перемен.'),
        ("Look out for a chance encounter.", 'Будьте готовы к случайной встрече.'),
        ("A coming disaster can be delayed, but not avoided.", 'Грядущую беду можно отсрочить, но избежать её нельзя.'),
        ("A great sadness is coming.", 'Грядёт великая печаль.'),
        ("A reckoning awaits.", 'Вас ждёт расплата.'),
        ("You will awaken to a new possibility.", 'Перед вами откроется новая возможность.'),
        ("You have been granted mercy.", 'К вам проявили милосердие.'),
        ("Freedom is allowed even in this.", 'Даже в этом вы вольны выбирать.'),
        ("Your happiness is still desired.", 'Вам по-прежнему желают счастья.'),
        ("You are free to do as you choose.", 'Поступайте как пожелаете.'),
        ("Peace is cherished.", 'Миром дорожат.'),
        ("Think on what came before and what follows.", 'Подумайте о том, что было и что ещё предстоит.'),
        ("It will not be fair.", 'Это будет несправедливо.'),
        ("Beware a hidden plan.", 'Остерегайтесь тайного замысла.'),
        ("Be sure to keep to a high standard today.", 'Сегодня не снижайте планку.'),
        ("Do not stall.", 'Не медлите.'),
        ("The effort will reach a culmination.", 'Ваши труды близятся к завершению.'),
        ("You will received bad advice.", 'Вам дадут дурной совет.'),
        ("A clever strategy will be required.", 'Вам понадобится хитроумный план.'),
        ("There is no right choice.", 'Верного выбора нет.'),
        ("Today, somebody will be cruel.", 'Сегодня кто-то проявит жестокость.'),
        ("Master yourself today; discipline will be required.", 'Сегодня держите себя в руках. Вам понадобится выдержка.'),
        ("It is time to leave it behind.", 'Пора оставить это позади.'),
        ("Accept the loss and move on.", 'Смиритесь с потерей и живите дальше.'),
        ("Make the decision quickly.", 'Решайтесь скорее.'),
        ("An obstacle will present itself.", 'На вашем пути возникнет препятствие.'),
        ("Do not avoid a necessary conflict today.", 'Сегодня не уклоняйтесь от конфликта, если он необходим.'),
        ("Your ambition is misguided.", 'Ваше честолюбие ведёт вас по ложному пути.'),
        ("The object of your ambition will be realized.", 'Вы добьётесь того, к чему стремитесь.'),
        ("Follow your desire to reconcile.", 'Если хотите помириться, сделайте первый шаг.'),
        ("Explore today.", 'Сегодня исследуйте окрестности.'),
        ("Be mindful of others around you.", 'Будьте внимательны к окружающим.'),
        ("Prepare for disappointment.", 'Приготовьтесь к разочарованию.'),
        ("The enterprise will be a failure.", 'Затея обернётся неудачей.'),
        ("Accept a defeat.", 'Признайте поражение.'),
        ("Do not keep everything for yourself.", 'Не забирайте всё себе.'),
        ("The situation cannot get worse.", 'Хуже уже некуда.'),
        ("Ask a question.", 'Задайте вопрос.'),
        ("Do not give them too much.", 'Не отдавайте им слишком много.'),
        ("Your dreams will come true.", 'Ваши мечты сбудутся.'),
        ("Beware a rival.", 'Опасайтесь соперника.'),
        ("Bring comfort to someone today.", 'Утешьте кого-нибудь сегодня.'),
        ("Now is a time for calm.", 'Сейчас важно сохранять спокойствие.'),
        ("Be generous today.", 'Сегодня будьте щедры.'),
        ("If you accept the gift, one will be expected in return.", 'Если примете подарок, от вас будут ждать ответного дара.'),
        ("Consider the consequences carefully.", 'Тщательно обдумайте последствия.'),
        ("Act quickly today.", 'Сегодня действуйте быстро.'),
    ]
    assert len(inputs) == 71
    for ident, (raw, expected) in enumerate(inputs, 1144):
        assert ui.get(raw) == expected, (ident, raw, expected, ui.get(raw))
        caption = 'The farmer says: ' + raw
        full = 'Фермер: ' + expected
        for compact in (True, False):
            assert show('embedded_speech', raw, compact) == expected, ident
            assert show('announcement', raw, compact) == expected, ident
            assert show('announcement', caption, compact) == full, ident
            assert show('announcement', 'Урист: ' + raw, compact) == 'Урист: ' + expected, ident
        for kind in (b'upper', b'journal'):
            item = make(enc(caption), ident)
            handlers[b'previews'](item, kind)
            assert dec(item[0][b'str']) == full, (kind, ident, raw)
            assert item[0][b'parent'][b'text'] == enc(caption) and item[0][b'parent'][b'id'] == ident
    print(len(inputs), 'travel omens, 710 speech and preview checks OK')


def chosen_story(lua, handlers, show):
    source = ('«Приветствую вас.  Моё имя — Муп. Мой выбор пал на вас — вам суждено стать орудием смерть.  '
              'Реликвии времён сотворения мира, первозданная молния, должны быть у моих последователей, '
              'Личиночное Братство.  Разыщите Кунод Закрытошёпотова in Собор Соков и исполните своё предназначение».')
    expected = ('«Приветствую вас. Я Муп. Я избираю вас орудием смерти. Наследие сотворения мира — '
                'первозданная молния — принадлежит моей общине «Личиночное Братство». Исполните своё предназначение. '
                'Разыщите моего представителя по имени Кунод Закрытошёпотова. Место встречи — Собор Соков».')
    for text in (source, source.replace(' in ', ' в ')):
        assert show('chosen_message', text) == expected
    for text in (source.replace(' in ', ' near '), expected, 'Разыщите Уриста in Собор Соков'):
        assert show('chosen_message', text) is None
    # Refuse to overpaint a linked page or a partially covered message.
    probe = lua.eval(b"""function(draw,src,rows,obstruct,links)
        local writes=0
        local data={popups={[0]={text=src,portrait_hfid=296},[1]=true},
            mega_text={link=links,current_width=50,max_y=5}}
        local function text(x,y,n)
            if obstruct and y==32 then return '???' end
            return (rows[y-28] or ''):sub(1,n)
        end
        draw(data,192,67,text,function() writes=writes+1 end)
        return writes
    end""")
    from textwrap import wrap
    lines = lua.table_from([enc(s) for s in wrap(' '.join(source.split()), 50)])
    for covered, linked, changes in [(False, False, 6), (True, False, 0), (False, True, 0)]:
        links = lua.table_from([1] if linked else [])
        assert probe(handlers[b'chosen_popup'], enc(source), lines, covered, links) == changes
    for role, result in [('барон', 'Новая должность — барон'), ('holy mucus', 'Новый титул — «Священная слизь»')]:
        title = show('log_event', f"Галка Кругобоев's повышение to {role} of Личиночное Братство")
        assert title == f'Галка Кругобоев. {result} («Личиночное Братство»)', title
        assert show('log_event', title) == title
    unrelated = "Урист's повышение to unknown of Место"
    assert show('log_event', unrelated) == unrelated


def chosen_guidance(ui):
    # The agreement screen renders the verb, player and task on separate
    # lines. The final space distinguishes these tasks from menu commands.
    for key in ('asked that', 'requested that'):
        assert ui[key] == 'просит, чтобы'
    assert ui['serve'] == 'служить' and ui['retrieve'] == 'добыть'
    if 'serve ' in ui:
        assert ui['serve '] == 'служили общине ' and ui['retrieve '] == 'добыли '
    # L24736-43 form several different lines. Never infer the speaker's
    # gender from the name of the deity. Leave both names in the nominative.
    for name in ('Муп', 'Засин', 'Урист Седая Скала'):
        greeting = ui['"Greetings.  I am '] + name + ui[', and I have chosen you'] + ui[' as my instrument of ']
        assert greeting == f'«Приветствую вас.  Моё имя — {name}. Мой выбор пал на вас — вам суждено стать орудием ', greeting
        advice = ui["Why wasn't "] + name + ui[', a jealous deity, consulted first?']
        assert advice == f'Почему вы сперва не узнали, что скажет {name}? Это божество не терпит соперников!', advice
        other = ui["Don't you know that "] + name + ui[' is a jealous deity?  Why consult another?']
        assert other == f'Разве вы не знаете, что {name} не терпит соперников? Зачем же вопрошать другое божество?'
    assert ui[', belong with my followers, '] == ', должны быть у моих последователей, '
    goal = ui['Seek out '] + 'храм' + ui[' and fulfill your destiny."']
    assert goal == 'Разыщите храм и исполните своё предназначение».', goal
    end = ui["!  See to yourself before you face what's ahead."] + ui['  Remember that ice and snow can be heated by a campfire.']
    assert end == ('!  Сперва позаботьтесь о себе, ведь впереди вас ждут испытания.'
                   '  Помните, что лёд и снег можно растопить на костре.'), end
    for need, phrase in [('in need of drink', 'нужно попить'), ('in need of sustenance and sleep', 'нужно поесть и поспать'),
                         ('in a state', 'сейчас нелегко')]:
        line = ui['  But my chosen, you are '] + ui[need] + end
        assert line.startswith('  Но, избранник мой, вам ' + phrase + '!  Сперва позаботьтесь о себе,'), line
    service = ('  There are other ways you can serve, if you offer your service again.  '
               'You may also live your life as you see fit now if you choose.  You have done well."')
    for key, phrase in [
            ('"Congratulations!  Now you must return this precious object to its proper home."', 'верните это сокровище'),
            ('"This place is dangerous.  Steel yourself against ancient enemies.  Try not to let yourself be surrounded, '
             'and remain standing.  Enter and vanquish!  Or slip in unseen.  Securing the treasure is all that matters."',
             'Не дайте им окружить вас или сбить с ног.'),
            ('"Congratulations, my faithful chosen!' + service, 'Поздравляю, мой верный избранник!'),
            ('"My other worshippers?  As you wish, my faithful chosen!' + service, 'Как пожелаете, мой верный избранник!'),
            ('"You may return the object to the faithful by gifting it to one of the priests, '
             'or you may simply drop it in this structure wherever you see fit."', 'подарите его одному из жрецов')]:
        value = ui[key]
        assert value.startswith('«') and value.endswith('».') and phrase in value, value
        assert ' ты ' not in value.lower() and ' тебя' not in value.lower() and '"' not in value
        if key.endswith(service):
            assert value.endswith('Теперь вы вольны жить, как пожелаете.  Вы славно послужили мне».')


def journey_guidance(ui):
    """Reassemble the Chosen route instructions without changing the saved names."""
    for site in ('Силообиталище', 'Редкие Пальцы'):
        advice = ui['The journey is long.  Be sure to travel to '] + site + ui[', rather than walking leisurely."']
        assert advice == f'Путь неблизкий.  Ваша цель — {site}. Чтобы не идти весь путь пешком, перейдите в режим путешествия."', advice
    address = ui['"You\'ve found '] + 'моих последователей' + ui[
        '!  My chosen, you must speak to them and offer your service."']
    assert address == '«Вам удалось найти моих последователей!  Мой избранник, поговорите с ними и предложите свои услуги».'
    prefix = ui['"You are close.  Follow your senses to the entrance.'] + ui['  But my chosen, you are ']
    assert prefix == '"Вы близко.  Доверьтесь чутью, и оно приведёт вас ко входу.  Но, избранник мой, вам '
    for condition, expected in [
            ('in need of sustenance and sleep', 'нужно поесть и поспать'),
            ('in need of sustenance', 'нужно поесть'),
            ('in need of drink and sustenance', 'нужно попить и поесть'),
            ('in need of drink and sleep', 'нужно попить и поспать'),
            ('in need of drink', 'нужно попить'), ('in need of sleep', 'нужно поспать'),
            ('in a state', 'сейчас нелегко')]:
        assert ui[condition] == expected, (condition, prefix + ui[condition])
    for key, wording in [
            ('.  If you do not find the location in your log, ask others for directions.  '
             'You may also follow the pull from your senses."', 'Если не найдёте это место в журнале, спросите дорогу'),
            ('"Do you feel the pull?  You sense the direction of my representative.  '
             'It is possible to travel quickly to reach them, or you may journey more deliberately.  It is your decision."',
             'в какой стороне мой представитель'),
            ('"You will have to leave this structure first before you can travel.  '
             'Try to make your way out to the settlement."', 'выйти на улицы поселения'),
            ('"With the treasure, you are near to glory and fulfillment of your task.  '
             'Your senses can lead you on your return journey."', 'Чутьё укажет вам обратный путь'),
            ('No significant structures', 'Примечательных построек нет'),
            ('A howling spirit.  The ceaseless noise is making sleep difficult.', 'вой мешает спать')]:
        assert wording in ui[key], (key, ui[key])
    procession = ui['  It started at '] + 'храме' + ui[' and returned there after following its route.']
    assert procession == '  Оно началось в храме и вернулось туда, пройдя весь маршрут.'
    assert ui['Adventure: Display Strongest Odor'].endswith(ui['Strongest Odor: '].rstrip(': ').lower())
    assert ui['Adventure: Freshest Track'].endswith(ui['Freshest track'].lower())


def travel_restrictions(event, call):
    # L25366 contains two spaces after the first sentence. The report
    # handler also receives a form with a single space from G.clean.
    goods = " because you are carrying someone else's goods.  Purchase them or put some distance between yourself and the site."
    native = ' потому что вы несёте чужие товары.  Купите их или отойдите на некоторое расстояние от этого места.'
    shorter = ' потому что вы несёте чужие товары.  Купите их или отойдите подальше отсюда.'
    for action, ru, fragment in [
            ('travel', 'отправиться в путь', 'путешествие'), ('rest', 'отдохнуть', 'отдых'),
            ('sleep', 'заснуть', 'спать'), ('wait', 'подождать', 'ждать'),
            ('build a fire', 'развести костёр', 'развести костёр'), ('fell trees', 'рубить деревья', 'рубить деревья'),
            ('write', 'писать', 'писать'), ('compose', 'сочинять', 'сочинять')]:
        expected = f'У вас чужие товары. Чтобы {ru}, купите их или отойдите подальше от этого места.'
        for src in ['You cannot ' + action + goods, "You can't " + action + goods.replace('  ', ' '),
                    'Вы не можете ' + action + native, 'Вы не можете ' + fragment + native,
                    'Вы не можете ' + fragment + shorter]:
            event(src, expected)
    for who, ru in [
            ('You', 'Вы не можете'), ('I', 'Я не могу'), ('We', 'Мы не можем'), ('They', 'Они не могут'),
            ('She', 'Она не может'), ('The snow goat', 'Снежная коза не может'),
            ('The goblin 3', 'Гоблин 3 не может'), ('The farmer', 'Фермер не может')]:
        for suffix in (' cannot hold the terrain.', ' не может удержаться за поверхность.', ' не может ухватиться за опору.'):
            event(who + suffix, ru + ' ухватиться за опору.')
    for who, ru in [('Мы', 'Мы не можем'), ('Вы', 'Вы не можете'), ('Они', 'Они не могут')]:
        assert call('field_event', who + ' не может ухватиться за опору.') == ru + ' ухватиться за опору.'
    event('Они are caught in a cloud of ash!', 'Они попадают в облако пепла!')
    for src in ['You cannot throw a book' + goods, 'You cannot travel' + goods.split('  ')[0],
                'You cannot travel' + goods + ' Extra words.', 'You cannot hold the iron sword.',
                'The flying carpet cannot hold the terrain.', 'The *sword* cannot hold the terrain.',
                'Урист: You cannot hold the terrain.']:
        assert call('field_event', src) is None, src


def camping(event, report, call, show):
    # Stopping, resting and making a campfire. Native fragments 25339-25369
    # are joined into synthetic sentences with known actions and causes.
    event("You haven't been able to act for a while.", 'Вы уже некоторое время не можете действовать.')
    for src, ru in [
            ("You can't travel until you emerge from underground or enter a tunnel.",
             'Чтобы отправиться в путь, выйдите на поверхность или войдите в туннель.'),
            ("You must move away from surrounding obstacles such as the site's walls and rivers before you can travel.",
             'Чтобы отправиться в путь, отойдите от препятствий, например от стен и рек.'),
            ('The webs make it impossible to stand.', 'Паутина не даёт вам встать.'),
            ('You are too tired to stand.', 'Вы слишком устали, чтобы встать.'),
            ('You are riding and cannot lie down.', 'Чтобы лечь, сначала спешьтесь.'),
            ('You are too injured to climb.', 'Раны не дают вам карабкаться.'),
            ("You can't stand up -- somebody is in the way.", 'Кто-то мешает вам встать.'),
            ('You do not have a free grasp.', 'У вас нет свободной руки.'),
            ('You cannot fell the trees here.', 'Здесь нельзя рубить деревья.'),
            ('You need to be holding an axe.', 'Нужно взять в руки топор.'),
            ('You need to be holding an axe with a sharp edge.', 'Нужно взять в руки острый топор.'),
            ('You cannot fell trees in the arena.', 'На арене нельзя рубить деревья.'),
            ('You are too injured to hold the terrain.', 'Из-за ран вы не можете ухватиться за опору.'),
            ('You need a free grasp to hold the terrain.', 'Чтобы ухватиться за опору, нужна свободная рука.'),
            ('You cannot climb or mount while prone.', 'Лёжа нельзя карабкаться или садиться верхом.'),
            ('There is nothing to hold here.', 'Здесь не за что ухватиться.'),
            ('There is no furniture, building, or vehicle to interact with here.',
             'Поблизости нет подходящей мебели, построек или транспорта.'),
            ('The door is operated by a remote mechanism.  You cannot proceed.',
             'Дверь управляется дистанционно. Пройти нельзя.'),
            ('The hatch is operated by a remote mechanism.  You cannot proceed.',
             'Люк управляется дистанционно. Пройти нельзя.')]:
        report(src, ru)
    for action, ru in [('compose', 'сочинять'), ('write', 'писать'),
                       ('build a fire', 'развести костёр'), ('fell trees', 'рубить деревья')]:
        for prefix, translated in [('You feel too watched to ', 'Под чужими взглядами вы не можете '),
                                   ("You don't feel safe enough to ", 'Здесь слишком опасно, чтобы ')]:
            expected = translated + ru + '.'
            event(prefix + action + '.', expected)
            event(prefix + ru + '.', expected)
            event(translated + action + '.', expected)
            assert call('field_event', expected) == expected
            assert show('announcement', expected, False) == expected
    for source, ru in [
            ('You must move away from the water before you can build a fire.',
             'Чтобы развести костёр, отойдите от воды.'),
            ('You must come down from the mountains before you can travel.',
             'Чтобы отправиться в путь, спуститесь с гор.'),
            ('You cannot build a fire because you are swimming.', 'На плаву нельзя развести костёр.'),
            ("You can't rest until you are on a stable surface.", 'Чтобы отдохнуть, встаньте на твёрдую поверхность.'),
            ('You cannot fell trees until you leave this site.', 'Чтобы рубить деревья, покиньте это место.'),
            ('You cannot sleep because you are drowning.', 'Вы тонете и не можете заснуть.'),
            ("You cannot rest because you can't breathe.", 'Вы задыхаетесь и не можете отдохнуть.'),
            ("You can't rest until you've stopped the bleeding.", 'Чтобы отдохнуть, остановите кровотечение.'),
            ('You feel too watched to sleep.', 'Под чужими взглядами вы не можете заснуть.'),
            ("You don't feel safe enough to rest.", 'Здесь слишком опасно, чтобы отдохнуть.'),
            ("You don't feel safe enough to build a fire.", 'Здесь слишком опасно, чтобы развести костёр.'),
            ('Вы не можете build a fire потому что вы плывёте.', 'На плаву нельзя развести костёр.'),
            ('Вы не можете sleep пока не окажетесь на устойчивой поверхности.',
             'Чтобы заснуть, встаньте на твёрдую поверхность.'),
            ('Вы не можете rest пока вы едете на вагонетке.', 'Чтобы отдохнуть, сойдите с вагонетки.'),
            ('Вы не можете sleep пока вы летите на снаряде.', 'В полёте на снаряде нельзя заснуть.'),
            ('Вам нужно отойти от воды, прежде чем вы сможете build a fire.',
             'Чтобы развести костёр, отойдите от воды.'),
            ('Вам нужно спуститься с горы, прежде чем вы сможете travel.',
             'Чтобы отправиться в путь, спуститесь с гор.'),
            ('Вы чувствуете себя слишком упорно смотрящим на build a fire.',
             'Под чужими взглядами вы не можете развести костёр.'),
            ('Вы не чувствуете себя в достаточной безопасности для sleep.', 'Здесь слишком опасно, чтобы заснуть.'),
            ('You cannot sleep because you are starving to death.', 'Вы умираете от голода и не можете заснуть.'),
            ('You cannot rest because you are dying of thirst.', 'Вы умираете от жажды и не можете отдохнуть.'),
            ('You cannot travel until you stop riding this projectile.', 'В полёте на снаряде нельзя отправиться в путь.'),
            ('You cannot travel until you stop riding this vehicle.', 'Чтобы отправиться в путь, сойдите с вагонетки.'),
            ('You set up camp.', 'Вы разбиваете лагерь.'),
            ('You rest until dawn.', 'Вы отдыхаете до рассвета.'),
            ('You sleep until dawn.', 'Вы спите до рассвета.'),
            ('You wait until dawn.', 'Вы ждёте до рассвета.'),
            ('You cannot see in the dark.', 'В темноте вам ничего не видно.'),
            ('You can barely see in the darkness.', 'В темноте вы едва различаете предметы.'),
            ('It is noon.', 'Полдень.'), ('Dawn is breaking.', 'Рассветает.'),
            ('Night is falling.', 'Наступает ночь.'),
            ('The cackling fades away.', 'Хихиканье затихает.'),
            ('You are surrounded by incessant cackling.', 'Со всех сторон доносится непрерывное хихиканье.'),
            ('You are still surrounded by cackling.', 'Со всех сторон по-прежнему доносится хихиканье.')]:
        event(source, ru)
    for source, ru in [
            ('Вы не можете отдых потому что вы тонете.', 'Вы тонете и не можете отдохнуть.'),
            ('Вы не можете спать потому что вы не можете дышать.', 'Вы задыхаетесь и не можете заснуть.'),
            ('Вы не можете спать так как вы умираете от голода.', 'Вы умираете от голода и не можете заснуть.'),
            ('Вы не можете спать так как вы умираете от жажды.', 'Вы умираете от жажды и не можете заснуть.'),
            ('Вы не можете отдых пока не остановите кровотечение.', 'Чтобы отдохнуть, остановите кровотечение.'),
            ('Вы не можете путешествие пока не покинете это место.', 'Чтобы отправиться в путь, покиньте это место.')]:
        assert call('field_event', source) == ru, source
    for source, ru in [
            ('You cannot see.', 'Вам ничего не видно.'), ('Cannot see dawn.', 'Отсюда не видно рассвета.'),
            ('You awaken from your slumber.', 'Вы просыпаетесь.'),
            ('You make a campfire.', 'Вы разводите костёр.'),
            ('You set a fire.', 'Вы разводите огонь.'),
            ('The steam around the vegetation stops you from setting the fire.', 'Пар не даёт поджечь растения.'),
            ('The vegetation is submerged.', 'Растения под водой.'),
            ('The vegetation is too wet.', 'Растения слишком мокрые.'),
            ('You must move away from the river before you can travel.', 'Чтобы отправиться в путь, отойдите от реки.'),
            ('You cannot jump while swimming.', 'Пока вы плывёте, прыгнуть нельзя.'),
            ('You need a free grasp to climb.', 'Чтобы карабкаться, нужна свободная рука.'),
            ('You will wait, staying awake until dawn.', 'Вы дождётесь рассвета без сна.'),
            ('You will sleep as necessary until dawn.', 'Вы отдохнёте до рассвета и поспите, если понадобится.'),
            ('Your sleep has been interrupted!', 'Ваш сон прерван!')]:
        report(source, ru)
    for text in ('You cannot sleep because you are swimming in the river of Night.',
                 'You feel too watched to speak.', 'You cannot ', 'You wait until Dawn Tower opens.',
                 'You must move away from the water before you can order a drink.'):
        assert call('field_event', text) is None, text
    for mode, line in [('wait', 'Вы дождётесь рассвета без сна.'),
                       ('rest', 'Вы отдохнёте до рассвета и поспите, если понадобится.')]:
        begin = 'You will wait, staying awake' if mode == 'wait' else 'You will sleep as necessary'
        assert show('rest_time', begin + ' until dawn.') == line
        for value, duration in [('an hour', '1 час'), ('two hours', '2 часа'), ('four hours', '4 часа'),
                                ('eleven hours', '11 часов'), ('twenty-one hours', '21 час'),
                                ('22 часа', '22 часа'), ('twenty-four часов', '24 часа')]:
            expected = (f'Вы проведёте {duration} без сна.' if mode == 'wait'
                        else f'Вы отдохнёте {duration} и поспите, если понадобится.')
            raw = f'{begin} for {value}.'
            assert show('rest_time', raw) == expected, (raw, show('rest_time', raw))
            event(raw, expected)
    for raw, ru in [
            ('Вы will wait, staying awake for eight час.', 'Вы проведёте 8 часов без сна.'),
            ('Вы will sleep as necessary for eight час.', 'Вы отдохнёте 8 часов и поспите, если понадобится.'),
            ('Вы will wait, staying awake until dawn.', 'Вы дождётесь рассвета без сна.'),
            ('Вы will sleep as necessary до рассвета.', 'Вы отдохнёте до рассвета и поспите, если понадобится.'),
            ('Вы проведёте без сна two hours.', 'Вы проведёте 2 часа без сна.'),
            ('Вы проведёте без сна 2 часа.', 'Вы проведёте 2 часа без сна.'),
            ('Вы будете бодрствовать an час.', 'Вы проведёте 1 час без сна.'),
            ('Вы проведёте 21 час без сна.', 'Вы проведёте 21 час без сна.'),
            ('Вы будете бодрствовать twenty three часs.', 'Вы проведёте 23 часа без сна.'),
            ('Вы отдохнёте и при желании поспите twenty four hours.',
             'Вы отдохнёте 24 часа и поспите, если понадобится.'),
            ('Вы отдохнёте 3 часа и поспите, если понадобится.', 'Вы отдохнёте 3 часа и поспите, если понадобится.')]:
        assert show('rest_time', raw) == ru, (raw, show('rest_time', raw))
        assert call('field_event', raw) == ru, raw
    for text in ('You will wait, staying awake for 0 hours.', 'You will sleep as necessary for 25 hours.',
                 'You will wait, staying awake for 1e1 hours.', 'You will sleep as necessary for 0x10 hours.',
                 'You will wait, staying awake for 1-2 hours.', 'You will wait, staying awake for -3 hours.',
                 'You will wait, staying awake for 4 hours in the tavern.',
                 'Do you want to sleep as necessary until dawn?', 'You will wait, staying awake at Dawn Hall.'):
        assert show('rest_time', text) is None, text
        assert call('field_event', text) is None, text


def recorded_pickups(lua, handlers):
    """Use the archived gem description in a reconstructed pickup option."""
    folder = W / 'screens/Cards1114R'
    sample = 'large квадратной бриллиантовой огранки оникс'
    assert 'raw_description\tThis is a ' + sample + '.' in read(folder / 'cardFields2.txt')
    old_df, old_dfhack = lua.globals()[b'df'], lua.globals()[b'dfhack']
    try:
        stub = lua.eval(b"""function(raw, count)
            df={item_type={[1]='GEM'},adventure_environment_pick_up_ground_itemst={
                is_instance=function(self,opt) return opt.item~=nil end}}
            dfhack={gui={matchFocusString=function(expected,actual) return expected==actual end},
                items={getDescription=function(obj) return obj.name end}}
            local options={[0]={depth=0,item={name=raw,getType=function() return 1 end}}}
            for i=1,count-1 do options[i]={depth=0} end
            setmetatable(options,{__len=function() return count end})
            local menu={open=true,context=0,option=options,scroll_position=0}
            return {adventure={option_list=menu},view_sheets={open=false},help={open=false}}
        end""")
        for frame, y, count in [('gatherGoldChoices', 46, 5), ('retakeStone', 49, 4)]:
            header, *lines = read(folder / (frame + '.txt')).splitlines()
            assert header.split() == ['160', 'x', '66', 'dungeonmode/OptionList']
            assert lines[y][52:].strip() == 'a Get ' + sample
            grid = [bytearray(enc(row.ljust(160))) for row in lines]
            state = stub(enc(sample), count)

            def text(x, y0, n):
                return bytes(grid[y0][x:x+n])

            def paint(x, y0, before, after):
                assert text(x, y0, len(before)) == before
                assert len(after) <= 54
                row = after.ljust(len(before))
                grid[y0][x:x+len(row)] = row

            for _ in range(2):
                handlers[b'inventory_ground'](state, b'dungeonmode/OptionList', 160, 66, text, paint)
                actual = dec(text(54, y, 54)).rstrip()
                assert actual == 'Подобрать крупный оникс кв. бриллиантовой огранки', (frame, actual)
                for j, line in enumerate(lines):
                    expected = line[:54] + actual if j == y else line
                    assert bytes(grid[j]) == enc(expected.ljust(160)), (frame, j)
    finally:
        lua.globals()[b'df'], lua.globals()[b'dfhack'] = old_df, old_dfhack
    print('Cards1114R: both onyx menus repainted twice, shortcuts and other rows intact')


def replay_ground(lua, handlers, show):
    """Use recorded ground and pointer contexts, including their different widths."""
    for tag, frame, metadata, y, labels in [
            ('advLearn3', 'groundL', 'groundInfo', 46, [
                'a Развести костёр (СЗ)', 'b Развести костёр (З)',
                'c Развести костёр (ЮЗ)', 'd Развести костёр (Ю)']),
            ('playGroundPre107', 'point00', 'info00', 30, [
                'a Развести костёр (Север)', 'b Перейти к гладкому микроклиновому полу (Север)',
                'c Идти сюда', 'd Идти сюда без лазания и прыжков'])]:
        root = W / 'screens' / tag
        header, *lines = read(root / (frame + '.txt')).splitlines()
        assert header.split() == ['160', 'x', '66', 'dungeonmode/OptionList'] and len(lines) == 66
        info = dict(row.split('\t', 1) for row in read(root / (metadata + '.txt')).splitlines())
        assert info['open'] == 'true' and info['scroll_position'] == '0' and info['option'].endswith('len=4')
        grid = [bytearray(enc(row.ljust(160))) for row in lines]
        x = lines[y].index('Что вы хотите сделать?') + 6
        after = lines.copy()
        for i, label in enumerate(labels, 1):
            row = y + 3*i
            assert lines[row][x:x+2] == label[:2]
            after[row] = lines[row][:x] + label
        repaint_menu(lua, handlers, grid, int(info['context']), int(info['context_tmx']),
                     int(info['context_tmy']), [0] * len(labels))
        for i, expected in enumerate(after):
            assert bytes(grid[i]) == enc(expected.ljust(160)), (tag, i, dec(bytes(grid[i])), expected)
    # This earlier capture has no option metadata. Check the label in isolation.
    raw = read(W / 'screens/advLearn/menuAGROUND.txt').splitlines()[56].strip()
    assert raw == 'b Развести костер (NE)'
    assert raw[:2] + show('near_action', raw[2:], 54) == 'b Развести костёр (Северо-восток)'
    print('advLearn3 and playGroundPre107: 8 menu actions, 2 redraws, original shortcuts intact')


REGION_EVENT = 'Начало осени 25 года. Человек Киту Пятнокусова отправляется в «Редкие Пальцы»'
REGION_SHOWN = REGION_EVENT.replace('Редкие Пальцы', 'редкие пальцы')


def repaint_story(lua, handlers, w, h, frame=None, *, source=REGION_EVENT, shown=REGION_SHOWN,
                  key='a', mode=6, kind=12, filtering=False, help_open=False, restore=True,
                  index=0, ident=3512, full=None, search=None, cells=80, menu_width=78):
    """Draw the active story twice and check the whole screen, key and pen."""
    x, y = w // 2 - 45, 19 + 3 * index
    right = x + 2 + cells
    grid = [bytearray(enc(row).ljust(w)) for row in frame] if frame else [bytearray(b' ' * w) for _ in range(h)]
    assert len(grid) == h and all(len(row) == w for row in grid)

    def put(left, top, value):
        grid[top][left:left+len(value)] = value

    def text(left, top, size):
        return bytes(grid[top][left:left+size])

    if not frame:
        put(x+83, 16, enc('Готово'))
        put(x, y, enc(key + ' ' + shown))
        put(x-1, y, b'|')
        put(right, y, b'|')
    if help_open:
        put(w-93, 11, enc('В меню выступлений можно прочесть стихи'))
        put(w-70, 24, enc('Хорошо'))
    assert text(x, y, 1) == enc(key) and text(x+1, y, cells+1).strip() == enc(shown)
    expected = [row.copy() for row in grid]
    if restore:
        expected[y][x+1:right] = enc(' ' + source).ljust(cells+1)
    changes = []

    def write(pen, left, top, value, map_layer):
        assert not map_layer and top == y and left > x and left+len(value) <= right
        assert (pen[b'fg'], pen[b'bg'], pen[b'bold']) == (5, 1, True)
        put(left, top, value)
        changes.append(value)

    previous = lua.globals()[b'df'], lua.globals()[b'dfhack']
    try:
        full = enc(source if full is None else full)
        search = enc(source.lower() if search is None else search)
        state = lua.eval(b"""function(caption,mode,kind,filter,help,write,idx,id,full,search)
            df={global={world={status={adv_announcement={}}}}}
            dfhack={screen={paintString=write,readTile=function() return {fg=5,bg=1,bold=true} end}}
            local choice=setmetatable({[idx]={type=kind,id=id,print_name=caption,list_name=full,simple_filter_name=search}},
                {__len=function() return idx+1 end})
            for i=0,idx-1 do choice[i]={type=kind,print_name=''} end
            local panel={open=true,mode=mode,choice=choice,scroll_position_choice=0,
                         entering_filter=filter,filter_str=''}
            local closed={open=false}
            return {help={open=help,context=62},view_sheets=closed,adventure={
                perform=panel,announcements=closed,movement_options=closed,create=closed,abilities=closed,
                sleep=closed,assume_identity=closed,barter=closed,conversation=closed}}
        end""")(enc(source), mode, kind, filtering, help_open, write, index, ident, full, search)
        state[b'adventure'][b'perform'][b'para_tex_width'] = menu_width
        for i in range(2):
            handlers[b'adventure_view'](state, b'dungeonmode/Perform', w, h, text, None)
            assert grid == expected, (w, dec(bytes(grid[y])), dec(bytes(expected[y])))
            assert bool(changes) == (restore and i == 0), (i, changes)
            changes.clear()
            entry = state[b'adventure'][b'perform'][b'choice'][index]
            assert entry[b'print_name'] == enc(source) and entry[b'id'] == ident
            assert entry[b'list_name'] == full and entry[b'simple_filter_name'] == search
    finally:
        lua.globals()[b'df'], lua.globals()[b'dfhack'] = previous


def story_rows(lua, handlers):
    for w, h in ((160, 66), (192, 67)):
        repaint_story(lua, handlers, w, h)
        # Big2F/civs13p4, 84 bytes. Check the last available cell too.
        wide = '44 г. Основание поселения «Волнистый Леопард». Основатели — Совет Мгл (Царство Жара)'
        for source in (wide, wide + '.'):
            shown = source.replace('Волнистый Леопард', 'волнистый леопард')
            repaint_story(lua, handlers, w, h, source=source, shown=shown, cells=85, menu_width=87)
            for block in (dict(mode=5), dict(kind=13), dict(help_open=True), dict(filtering=True),
                          dict(key='b'), dict(menu_width=78)):
                opts = dict(cells=85, menu_width=87, restore=False)
                repaint_story(lua, handlers, w, h, source=source, shown=shown, **{**opts, **block})
            repaint_story(lua, handlers, w, h, source=source, shown=shown.replace('44 г.', '45 г.'),
                          cells=85, menu_width=87, restore=False)
        repaint_story(lua, handlers, w, h, source=wide + '?!', shown=wide + '?', cells=85, menu_width=87,
                      restore=False)
        caption = '65 г. Схватка. Нгоканг Романокошмарова против 18 людей в краю «Паукоизбитый»'
        repaint_story(lua, handlers, w, h, source=caption, shown=caption.replace('18', '19'), restore=False)
        caption = '39 г. Человек Луки Ключезевова селится в краю «Жрецочердак»'
        repaint_story(lua, handlers, w, h, source=caption, shown=caption.replace('Человек Луки', 'Луки человека'))
        caption = 'Динго Лук Шёпототлова нападает на дварфа по имени Морул Латуннозевова'
        repaint_story(lua, handlers, w, h, source=caption, shown=caption.replace('Динго Лук', 'Лук динго'))
        repaint_story(lua, handlers, w, h, source=caption, shown=caption.replace('Динго Лук', 'Лук волка'),
                      restore=False)
        for options in [dict(key='b'), dict(mode=5), dict(kind=13), dict(filtering=True), dict(help_open=True),
                        dict(shown=REGION_SHOWN[:-4]), dict(shown=REGION_SHOWN.replace('пальцы', 'камни')),
                        dict(shown=REGION_EVENT)]:
            repaint_story(lua, handlers, w, h, restore=False, **options)


def recorded_wide_stories(lua, handlers):
    """The F build could display 85 bytes after its shortcut, not 87."""
    root = W / 'screens/theatre114Big2F'
    file = root / 'eventPages.txt'
    if not file.is_file():
        return
    frames = {}
    changed = set()
    clipped = total = 0
    for line in read(file).split('\n'):
        row = line.rstrip('\r').split('\t')
        if len(row) != 7 or row[2] != '12':
            continue
        tag, position, _, number, full, caption, search = row
        if tag not in frames:
            header, *frame = read(root / (tag + '.txt')).replace('\r', '').split('\n')
            assert header.split() == ['160', 'x', '66', 'dungeonmode/Perform']
            frames[tag] = frame[:66]
        frame = frames[tag]
        index, ident = int(position), int(number)
        if not 0 <= index < 12:
            continue
        x, y = 35, 19 + 3 * index
        shown = frame[y][x+1:x+87].strip()
        visible = caption.replace('\x0b', ' ').replace('\x0c', ' ')[:85].strip()
        assert shown.lower() == visible.lower(), (tag, number, shown, visible)
        # Cropped labels must be shortened upstream from the full title.
        # Neither invent the missing suffix nor overwrite the right edge.
        restore = len(caption) <= 85 and shown != visible
        if restore:
            changed.add(ident)
        elif len(caption) > 85:
            clipped += 1
        repaint_story(lua, handlers, 160, 66, frame, source=caption, shown=shown,
                      key=chr(97+index), index=index, ident=ident, restore=restore, full=full,
                      search=search, cells=85, menu_width=87)
        total += 1
    assert total == 6960 and clipped == 1217 and changed == {376, 7380}, (total, clipped, changed)
    print(total, 'wide F captions, two names restored,', clipped, 'over-width originals left to story.lua')


def recorded_stories(lua, handlers):
    # On these five pages the frame still shows the previous 12 rows.
    # Changing a digit would be particularly hard to notice at a glance.
    prior = {'sites68p3', 'sites72p5', 'sites73p1', 'sites76p3', 'sites82p5'}
    names = {59, 1214, 1959, 2033, 2037, 2039, 2041, 2043, 3512, 4783, 6511, 7261, 7266, 7271, 9413}
    # Event IDs are local to the save. Values in the second world can
    # also occur in the first world with an entirely different meaning.
    second_names = {15836, 17011, 17232, 18362, 15503, 4055, 1240}
    total = changed = unchanged = pages = regions = 0
    recovered, second_recovered = set(), set()
    for folder in ('theatre114A', 'theatre114B', 'theatre114C', 'theatre114Big1A',
                   'theatre114Big1C', 'theatre114Big2C'):
        root = W / 'screens' / folder
        frames = {}
        for records in ('performList', 'eventPages'):
            file = root / (records + '.txt')
            if not file.exists():
                continue
            # 0x0C is a glyph in DF, not a row boundary.
            for line in read(file).split('\n'):
                row = line.rstrip('\r').split('\t')
                if len(row) != 7 or row[2] != '12':
                    continue
                tag, position, _, number, full, caption, search = row
                if tag not in frames:
                    path = root / (tag + '.txt')
                    if not path.exists():
                        continue
                    header, *frame = read(path).replace('\r', '').split('\n')
                    assert header.endswith('dungeonmode/Perform')
                    w, h = map(int, header.split()[:3:2])
                    frames[tag] = w, h, frame[:h]
                w, h, frame = frames[tag]
                index, ident = int(position), int(number)
                if not 0 <= index < (h-28)//3:
                    continue
                x, y = w // 2 - 45, 19 + 3 * index
                shown = frame[y][x+1:x+82].strip()
                restore = False
                if folder == 'theatre114Big1C' and tag in prior:
                    assert shown != caption, (tag, number)
                    unchanged += 1
                elif shown != caption.replace('\x0b', ' ').replace('\x0c', ' ').strip():
                    if folder == 'theatre114Big2C':
                        if shown.lower() == caption.lower():
                            assert 'Волнистый Леопард' in caption or 'Гелиотроповый Путь' in caption, caption
                            regions += 1
                        else:
                            assert ident in second_names, (folder, tag, number, shown, caption)
                            second_recovered.add(ident)
                    else:
                        assert ident in names, (folder, tag, number, shown, caption)
                        if ident == 3512:
                            assert caption == REGION_EVENT and shown == REGION_SHOWN
                        recovered.add(ident)
                    restore = True
                    changed += 1
                repaint_story(lua, handlers, w, h, frame, source=caption, shown=shown, key=chr(97+index),
                              index=index, ident=ident, restore=restore, full=full, search=search)
                total += 1
        pages += len(frames)
    assert recovered == names and second_recovered == second_names and regions == 31
    assert changed == 59 and unchanged == 60 and total >= 16675
    print(total, 'recorded story rows on', pages, 'pages,', changed, 'captions restored,',
          unchanged, 'previous-page rows preserved, two redraws')
    recorded_wide_stories(lua, handlers)


def replay_sleep(lua, handlers, root):
    """Repaint the archived 114A prompts in memory without touching DF keys."""
    state = lua.eval(b"""function(help)
        local closed={open=false}
        return {help={open=help},view_sheets=closed,adventure={
            sleep={open=true},announcements=closed,perform=closed,movement_options=closed,
            assume_identity=closed,barter=closed,conversation=closed}}
    end""")
    previous = lua.globals()[b'df']
    repeated = root.with_name(root.name.replace('114A', '114B'))
    lua.execute(b'df={global={world={status={adv_announcement={}}}}}')
    try:
        for frame in ('tipSLEEP', 'outSLEEP'):
            header, *lines = read(root / (frame + '.txt')).splitlines()
            w, h = map(int, header.split()[:3:2])
            assert len(lines) == h and 'dungeonmode/Sleep' in header
            x, y = w // 2 - 44, h - 13
            assert 's Спать w Ждать' in ' '.join(lines[h-30].split()) and 'Enter Начать' in ' '.join(lines[h-10].split())
            prompt = lines[y].strip()
            assert prompt == 'Вы will wait, staying awake for eight час.', (root, frame, prompt)
            current, *updated = read(repeated / (frame + '.txt')).splitlines()
            assert current == header and updated[y].strip() == 'Вы проведёте 8 часов без сна.', (repeated, frame)
            for key_row in (h-30, h-10):
                assert updated[key_row] == lines[key_row], (repeated, frame, key_row)
            for raw, expected in [(prompt, 'Вы проведёте 8 часов без сна.'),
                                  ('Вы will sleep as necessary for eight час.', 'Вы отдохнёте 8 часов и поспите, если понадобится.')]:
                grid = [enc(row.ljust(w)) for row in lines]
                grid[y] = grid[y][:x] + enc(raw).ljust(82) + grid[y][x+82:]
                before = grid.copy()

                def text(left, top, size):
                    return grid[top][left:left+size]

                def paint(left, top, old, new):
                    assert text(left, top, len(old)) == old
                    value = new.ljust(len(old))
                    grid[top] = grid[top][:left] + value + grid[top][left+len(value):]

                for _ in range(2):
                    handlers[b'adventure_view'](state(frame == 'tipSLEEP'), enc(header.split()[-1]), w, h, text, paint)
                    assert dec(grid[y][x:x+82]).rstrip() == expected, (frame, dec(grid[y]))
                    if raw == prompt:
                        assert dec(grid[y]).rstrip() == updated[y].rstrip(), (repeated, frame)
                    assert grid[:y] == before[:y] and grid[y+1:] == before[y+1:]
                    assert grid[y][:x] == before[y][:x] and grid[y][x+82:] == before[y][x+82:]
    finally:
        lua.globals()[b'df'] = previous


def real_field_actions(lua, handlers, show):
    """Events created with A_SEARCH and A_HOLD, without journal injection."""
    messages = [
        'Вы всё тщательно обыскали, но ничего не нашли.',
        'Вы недавно обыскивали это место.',
        'Чтобы ухватиться за опору, нужна свободная рука.',
        'Здесь не за что ухватиться.',
    ]
    for tag, size in [('playField114AS', '160 x 66'), ('playField114AW', '192 x 67')]:
        root = W / 'screens' / tag
        plan = read(root / 'plan.txt')
        assert 'ifkey dungeonmode/Default A_SEARCH' in plan and 'ifkey dungeonmode/Default A_HOLD' in plan
        hits = {}
        for line in read(root / 'hints.txt').splitlines():
            action, kind, pos, ident, raw, label = line.split('\t', 5)
            if action == 'journal' and kind == '2':
                assert show('announcement', raw, False) == (label or raw), (tag, raw, label)
                hits[int(pos)] = (int(ident), label or raw)
        assert [hits[i][1] for i in range(4)] == messages
        assert len({hits[i][0] for i in range(4)}) == 4
        for frame in ('earlyHold', 'journalHold'):
            header, *lines = read(root / (frame + '.txt')).splitlines()
            assert header.startswith(size) and 'dungeonmode/Announcements' in header
            title = next(i for i, line in enumerate(lines) if 'Сообщения' in line and 'Готово' in line)
            assert [line.strip() for line in lines[title+2:title+6]] == messages
        for frame, expected in [('outSEARCH1', messages[0]), ('outSEARCH2', messages[1]),
                                ('outHOLD1', messages[2]), ('outHOLD2', 'Лёжа нельзя карабкаться или садиться верхом.')]:
            header, *lines = read(root / (frame + '.txt')).splitlines()
            assert header.startswith(size) and 'dungeonmode/Default' in header
            assert lines[7].strip().endswith(expected), (tag, frame, lines[7])
        movement = read(root / 'outMOVEMENT.txt').splitlines()
        assert 'dungeonmode/MovementOptions' in movement[0]
        assert movement[-20].strip().endswith('Темнота') and movement[-19].strip() == 'Ясная погода'
        replay_sleep(lua, handlers, root)
        print(tag, '4 actual journal entries, 4 HUD messages, movement and sleep-panel replays matched 114B')


def archive(lua, handlers, show):
    """Compare injected DF journal samples with the current handler and both frames."""
    standard = {
        'There is a strong breeze blowing from the west.': 'С запада дует свежий ветер.',
        'The sun is setting to the west.': 'Солнце садится на западе.',
        'It is cool.': 'Прохладно.',
        'You see fresh wolf tracks in the snow.': 'Вы видите на снегу свежие следы волка.',
        'You walk through the shallow water.': 'Вы идёте по мелководью.',
        'You hear distant footsteps to the west.': 'Вдалеке на западе слышны шаги.',
    }
    more = {
        'Здесь находится свежий ветер дует с Запад.': 'С запада дует свежий ветер.',
        'Солнце садится на Запад.': 'Солнце садится на западе.',
        'The cackling fades away.': 'Хихиканье затихает.',
    }
    expanded = {
        **standard, **more,
        'You see a wolf to the north.': 'Вы видите волка на севере.',
        'You hear a noise to the north.': 'Вы слышите шум на севере.',
        'You climb up the oak tree.': 'Вы забираетесь на дуб.',
        'You walk through the snow.': 'Вы идёте по снегу.',
        'A слабый left foot отпечаток на грязь здесь.': 'Здесь в грязи едва заметный отпечаток левой ступни.',
        'Солнце низко на восточный небо едва заметна за облаками.': 'Солнце низко на востоке и едва видно за облаками.',
        'You feel too watched to build a fire.': 'Под чужими взглядами вы не можете развести костёр.',
        "You don't feel safe enough to build a fire.": 'Здесь слишком опасно, чтобы развести костёр.',
    }
    observed = {
        'You see the apple tree.': 'Вы видите яблоню.',
        'You see the apple.': 'Вы видите яблоко.',
        'You see tracks.': 'Вы видите следы.',
        'You see the *iron sword*.': 'Вы видите *железный меч*.',
        'You see the raven hatchling.': 'Вы видите детёныша чёрного ворона.',
        'You see a blueberry bush.': 'Вы видите куст голубики.',
        'Вы слышите, как помол.': 'Вы слышите скрежет.',
        'Вы чувствуете запах дым.': 'Вы чувствуете запах дыма.',
        'Ясень падает с неба.': 'С неба сыплется пепел.',
        'Путь через вода': 'Путь через воду',
        'Вы не можете отдых потому что вы тонете.': 'Вы тонете и не можете отдохнуть.',
        'You feel too watched to compose.': 'Под чужими взглядами вы не можете сочинять.',
        "You don't feel safe enough to write.": 'Здесь слишком опасно, чтобы писать.',
        'Вы will wait, staying awake for eight час.': 'Вы проведёте 8 часов без сна.',
        'Вы will sleep as necessary for eight час.': 'Вы отдохнёте 8 часов и поспите, если понадобится.',
    }
    native = {
        **recorded_native(NATIVE_OBSERVATIONS),
        'You see Smooth Microcline Floor.': 'Вы видите гладкий микроклиновый пол.',
        'You see Сырой камень стена.': 'Вы видите сырую каменную стену.',
        'Я не может ухватиться за опору.': 'Я не могу ухватиться за опору.',
        'Вы не может ухватиться за опору.': 'Вы не можете ухватиться за опору.',
    }
    for tag, size, expected in [
            ('shared114S', '160 x 66', standard), ('shared114W', '192 x 67', standard),
            ('shared114CS', '160 x 66', {**standard, **more}), ('shared114CW', '192 x 67', {**standard, **more}),
            ('shared114DS', '160 x 66', expanded), ('shared114DW', '192 x 67', expanded),
            ('observe114AS', '160 x 66', observed), ('observe114AW', '192 x 67', observed),
            ('native114BS', '160 x 66', native), ('native114BW', '192 x 67', native)]:
        root = W / 'screens' / tag
        samples = {row.split('\t', 2)[2] for row in read(root / 'replay.txt').splitlines() if '\tSample\t' in row}
        assert samples >= expected.keys(), tag
        positions = {}
        for line in read(root / 'sharedLog.txt').splitlines():
            kind, _, pos, _, src, label = line.split('\t', 5)
            if kind == 'journal' and src in expected:
                assert label == expected[src], (tag, src, label)
                current = CURRENT_PHASES.get(src, label)
                assert show('announcement', src, False) == current, (tag, src, current)
                positions[src] = int(pos)
        assert positions.keys() == expected.keys(), tag
        for frame in ('logEarly', 'log'):
            header, *lines = read(root / (frame + '.txt')).splitlines()
            assert header.startswith(size) and 'dungeonmode/Announcements' in header, (tag, frame)
            title = next(i for i, line in enumerate(lines) if 'Сообщения' in line and 'Готово' in line)
            for source, pos in positions.items():
                assert lines[title+2+pos].strip() == expected[source], (tag, frame, source)
        print(tag, size, len(expected), 'injected journal messages, both frames checked')
    for capture, index, line in [
            ('tryPrepare7/zoomed', 60, 'Чтобы переместить карту, нажмите wasd или перетащите её, зажав среднюю кнопку мыши.'),
            ('tryPopup4/tipSLEEP', 57, 'Enter Начать'),
            ('tryCards1/tutLOOK', 58, 'Наведите курсор и нажмите Enter для взаимодействия.'),
            ('playDiaryWideP12/tabMAP', 3, 'Tab Участники Организации')]:
        saved = read(W / 'screens' / (capture + '.txt')).splitlines()[index+1]
        assert line in ' '.join(saved.split()), (capture, index, saved)
    print('F0003, F0004, F0124, F0161: original shortcuts confirmed')
    replay_ground(lua, handlers, show)
    # Older frozen test bundles predate this optional recording.
    if (W / 'screens/Cards1114R/retakeStone.txt').is_file():
        recorded_pickups(lua, handlers)
    real_field_actions(lua, handlers, show)
    old = W / 'screens' / 'playFieldM1'
    frames = (read(frame).splitlines() for pattern in ('tip*.txt', 'out*.txt') for frame in old.glob(pattern))
    labels = [frame[12] for frame in frames if len(frame) > 12]
    obsolete = [line for line in labels if line.startswith('Рельсы видны: 0')]
    assert len(obsolete) == 28 and sum(line.strip() == 'Рельсы видны: 0' for line in obsolete) == 25
    assert dict(rows('exe_dict', BUILD))['Tracks Visible: '] + '0' == 'Следы видны: 0'
    print('playFieldM1: 28 old tracking labels, corrected exe_dict prefix verified')


def distant_bearings(event, call, show):
    # L24781, L24799..24804, L24806. These are world directions. They
    # must not turn a clipped local menu direction into an ambiguous guess.
    for word, short, ru, abbr in [
            ('north-northwest', 'NNW', 'северо-северо-запад', 'ССЗ'),
            ('north-northeast', 'NNE', 'северо-северо-восток', 'ССВ'),
            ('west-southwest', 'WSW', 'западо-юго-запад', 'ЗЮЗ'),
            ('west-northwest', 'WNW', 'западо-северо-запад', 'ЗСЗ'),
            ('east-northeast', 'ENE', 'восток-северо-восток', 'ВСВ'),
            ('east-southeast', 'ESE', 'восток-юго-восток', 'ВЮВ'),
            ('south-southwest', 'SSW', 'юго-юго-запад', 'ЮЮЗ'),
            ('south-southeast', 'SSE', 'юго-юго-восток', 'ЮЮВ')]:
        for side in (word, short, ru, abbr):
            event(f'You move {side}.', f'Вы движетесь на {ru}.')
            event(f'You see a fox to the {side}.', f'Вы видите лису на {ru}е.')
            event(f'You hear footsteps from the {side}.', f'С {ru}а доносятся шаги.')
            event(f'There is a heavy wind blowing from the {side}.', f'С {ru}а дует сильный ветер.')
            event(f'The signs lead {side}.', f'Следы ведут на {ru}.')
    for word, to, at, origin in COMPASS:
        event(f'The signs lead {origin[2:]}.', 'Следы ведут ' + to + '.')
        event(f'You see a fox {at}.', f'Вы видите лису {at}.')
        event(f'You hear distant footsteps {origin}.', f'{origin.capitalize()} доносятся далёкие шаги.')
        event(f'You hear a distant scream from the {word}.', f'{origin.capitalize()} доносится далёкий крик.')
    event('You hear distant growling from the southwest.', 'С юго-запада доносится далёкое рычание.')
    event('You hear поблизости помол.', 'Поблизости слышен скрежет.')
    event('Вы слышите, как вдали grinding.', 'Вдалеке слышен скрежет.')
    for text, ru in [('Вы слышите, как поблизости помол.', 'Поблизости слышен скрежет.'),
                     ('Вы слышите, как вдали помол.', 'Вдалеке слышен скрежет.')]:
        assert call('field_event', text) == ru, text
    for text in ('You move north-northeast and stop.', 'You move NNN.', 'The signs lead northwest of Oak.',
                 'You hear distant chanting from the west.', 'You see a wolf to the Northern Gate.'):
        assert call('field_event', text) is None, text
    assert show('near_action', 'Move to snow (North...', 54) is None


def native_sky(event, call):
    """Recombine the exact 53.18 Russian fragments with raw slots."""
    for phase, name, visible in [
            ('убывающий полумесяц', 'Луна в последней четверти', 'видна'),
            ('луна после полнолуния', 'Луна после полнолуния', 'видна'),
            ('новолунье', 'Луна в фазе новолуния', 'видна'),
            ('убывающий серп луны', 'Серп убывающей луны', 'виден'),
            ('почти полная луна', 'Луна перед полнолунием', 'видна'),
            ('полная луна', 'Полная луна', 'видна'),
            ('растущий серп луны', 'Серп растущей луны', 'виден'),
            ('растущий полумесяц', 'Луна в первой четверти', 'видна')]:
        for where, result in [
                ('встает на востоке', 'восходит на востоке'),
                ('садится на западе едва заметна за облаками', f'заходит на западе и едва {visible} за облаками'),
                ('is directly above you ярко светит из-за облаков', 'прямо над вами и ярко светит сквозь облака'),
                ('прямо над вами бледнеет за облаками', 'прямо над вами и бледно светит сквозь облака')]:
            event(f'The {phase} {where}.', f'{name} {result}.')
    event('The full moon садится на западе.', 'Полная луна заходит на западе.')
    event('A полная луна is rising to the east.', 'Полная луна восходит на востоке.')
    event('The waxing crescent moon встает.', 'Серп растущей луны восходит.')
    event('Солнце восходит in the east.', 'Солнце восходит на востоке.')
    event('Солнце низко на восточный небо едва заметна за облаками.',
          'Солнце низко на востоке и едва видно за облаками.')
    event('Солнце садится на западный небо за облаками.', 'Солнце садится на западе, за облаками.')
    event('Солнце в зените ярко светит из-за облаков.', 'Солнце в зените и ярко светит сквозь облака.')
    for text, ru in [
            ('Ясень падает с неба.', 'С неба сыплется пепел.'),
            ('Снег падает с неба.', 'С неба идёт снег.'),
            ('Полная луна садится на западе едва заметна за облаками.',
             'Полная луна заходит на западе и едва видна за облаками.')]:
        assert call('field_event', text) == ru, text
    for text in ('Ясень падает с дерева.', 'Огромный ясень падает с неба.', 'The full moon садится в море.',
                 'Солнце ниже башни за облаками.', 'Урист: Солнце садится на Запад.'):
        assert call('field_event', text) is None, text


def wind_events(event, call):
    # P3-05, L27224 and L27227-L27230. Mixed forms can survive the native pass.
    for wind, ru in [('strong breeze', 'свежий ветер'), ('gentle breeze', 'лёгкий ветерок'),
                     ('heavy wind', 'сильный ветер'), ('mighty wind', 'мощный ветер')]:
        for point, _, _, origin in COMPASS:
            event(f'There is a {wind} blowing from the {point}.', f'{origin.capitalize()} дует {ru}.')
    event('There is a свежий ветер blowing from the Запад.', 'С запада дует свежий ветер.')
    event('Здесь находится strong breeze дует с Северо-восток.', 'С северо-востока дует свежий ветер.')
    event('There is a gentle breeze.', 'Дует лёгкий ветерок.')
    for text in ('There is a mighty wind blowing from the North Tower.',
                 'There is a strong breeze blowing from the ', 'There is a statue of the west.',
                 '«There is a gentle breeze.»', 'С запада дует свежий ветер.'):
        assert call('field_event', text) is None, text


def sky_positions(event, call):
    # P3-06 and L27191-L27226. DF also appends some of these without a stop.
    event('The sun is setting to the west.', 'Солнце садится на западе.')
    event('The sun is rising in the east', 'Солнце восходит на востоке')
    event('The sun is setting to the western sky.', 'Солнце садится на западе.')
    event('The sun is directly above you', 'Солнце в зените')
    for sky, where in [('western', 'на западе'), ('eastern', 'на востоке')]:
        for height, ru in [('', ''), ('high ', 'высоко '), ('low ', 'низко ')]:
            event(f'The sun is {height}in the {sky} sky.', f'Солнце {ru}{where}.')
    event('Солнце низко на eastern небо.', 'Солнце низко на востоке.')
    event('The sun is high in the западный небо.', 'Солнце высоко на западе.')
    event('The sun is setting to the Запад.', 'Солнце садится на западе.')
    event('The sun is rising in the east, pale behind the clouds.',
          'Солнце восходит на востоке и бледно светит сквозь облака.')
    event('The sun is hardly visible behind the clouds.', 'Солнце едва видно за облаками.')
    event('The sun is directly above you behind the clouds.', 'Солнце в зените, за облаками.')
    for phase, name, visible in [
            ('waning half moon', 'Луна в последней четверти', 'видна'),
            ('waning gibbous moon', 'Луна после полнолуния', 'видна'),
            ('new moon', 'Луна в фазе новолуния', 'видна'),
            ('waning crescent moon', 'Серп убывающей луны', 'виден'),
            ('waxing gibbous moon', 'Луна перед полнолунием', 'видна'),
            ('full moon', 'Полная луна', 'видна'),
            ('waxing crescent moon', 'Серп растущей луны', 'виден'),
            ('waxing half moon', 'Луна в первой четверти', 'видна')]:
        for pos, result in [('is rising to the east', 'восходит на востоке'),
                            ('is setting to the west', 'заходит на западе'),
                            ('is directly above you', 'прямо над вами'),
                            ('is hardly visible behind the clouds', f'едва {visible} за облаками')]:
            event(f'The {phase} {pos}.', f'{name} {result}.')
    event('A full moon is bright behind the clouds.', 'Полная луна ярко светит сквозь облака.')
    event('The full moon is setting to the west, hardly visible behind the clouds.',
          'Полная луна заходит на западе и едва видна за облаками.')
    event('The moon is rising.', 'Луна восходит.')
    for text in ('The sun is setting to the Western Gate.', 'The sun is in the ',
                 'A full moon is visible through the window.', 'The sun is high in the unknown sky.',
                 'The full moon is rising in the east, a wolf howls.'):
        assert call('field_event', text) is None, text


def daylight_and_rain(event, call):
    # Whole 53.18 entries (L27207-L27214, fog and temperature precede them).
    fixed = {
        'The sky is alive with vortices of purple light and dark, boiling clouds':
            'В небе клубятся тёмные тучи и кружатся вихри пурпурного света',
        'The area gives off a sickly light': 'Всё вокруг излучает мертвенный свет',
        'The stars are out': 'На небе видны звёзды',
        'Fog enshrouds the area.': 'Всё вокруг окутано туманом.',
        'There is a heavy blanket of fog enveloping everything.': 'Густой туман скрывает всё вокруг.',
        'There is thick fog outside.': 'Снаружи густой туман.',
        'There is a thin mist here.': 'Здесь лёгкая дымка.',
        'The temperature is as it has been and always will be.': 'Температура здесь никогда не меняется.',
        'Being dead is cold and clammy.': 'Мёртвым холодно и сыро.',
        'It is burning.': 'Обжигающий жар.',
        'The temperature cannot be judged.': 'Невозможно определить температуру.',
    }
    for source, expected in fixed.items():
        event(source, expected)
    for time, ru in [('dawn', 'рассветает'), ('day', 'сейчас день'),
                     ('sunset', 'солнце садится'), ('night', 'сейчас ночь')]:
        source = 'You cannot see the sky clearly from here, but the available sunlight indicates the ' + time
        expected = 'Отсюда плохо видно небо, но, судя по свету, ' + ru
        event(source, expected)
        event(source + '.', expected + '.')
    for source, ru in [('Snow', 'идёт снег'), ('Rain', 'идёт дождь'), ('Hail', 'сыплется град'),
                       ('Ash', 'сыплется пепел'), ('Blood', 'льётся кровь')]:
        event(source + ' is falling from the sky.', 'С неба ' + ru + '.')
    event('Снег is falling с неба.', 'С неба идёт снег.')
    assert call('field_event', 'Urist is falling from the sky.') is None



def strange_weather(event, report, call):
    # 50111 and 50120..50122. A cloud cannot use the roaming-animal
    # pattern even when the final words "has drifted nearby!" coincide.
    for raw, ru in [
            ('It is raining blood.', 'Идёт кровавый дождь.'),
            ('It is raining mud!', 'Идёт грязевой дождь!'),
            ('It is raining slime.', 'Идёт дождь из слизи.'),
            ('It is raining кровь.', 'Идёт кровавый дождь.'),
            ('It is snowing ash.', 'С неба сыплются хлопья пепла.'),
            ('It is snowing пепел.', 'С неба сыплются хлопья пепла.'),
            ('Идёт дождь blood.', 'Идёт кровавый дождь.'),
            ('Идёт снег ash.', 'С неба сыплются хлопья пепла.'),
            ('Rain падает с неба.', 'С неба идёт дождь.'),
            ('Осадки is falling с неба.', 'С неба идёт дождь.'),
            ('Зола is falling from the sky.', 'С неба сыплется пепел.')]:
        event(raw, ru)
    for subject, genitive in [('dust', 'пыли'), ('ash', 'пепла'), ('blood', 'крови'), ('smoke', 'дыма'),
                              ('mist', 'тумана'), ('steam', 'пара'), ('snow', 'снега'),
                              ('пыль', 'пыли'), ('дым', 'дыма'), ('зола', 'пепла'), ('пар', 'пара')]:
        for lead in ('A cloud of ', 'Облако из '):
            event(lead + subject + ' has drifted nearby!', f'Поблизости появилось облако {genitive}!')
    for raw in ('A cloud of Dust and Dreams has drifted nearby!', 'A cloud of unknown matter has drifted nearby!',
                'It is raining in the North.', 'It is snowing on my tent.', 'It is raining blood and fire.',
                'It is raining blood of the King.', 'Ash is falling from the tower.'):
        assert call('field_event', raw) is None, raw
    for raw, ru in [('It is raining heavily.', 'Идёт сильный дождь.'), ('It is snowing lightly.', 'Идёт лёгкий снег.'),
                    ('It is raining.', 'Идёт дождь.'), ('It is snowing.', 'Идёт снег.'),
                    ('Spring has arrived on the calendar.', 'По календарю наступила весна.'),
                    ('Spring has arrived!', 'Пришла весна!'),
                    ('The wet season has arrived!', 'Начался сезон дождей!'),
                    ('Autumn has come.', 'Пришла осень.'),
                    ('The dry season has come.', 'Наступил сухой сезон.'),
                    ('Summer has arrived on the calendar.', 'По календарю наступило лето.'),
                    ('It is now summer.', 'Наступило лето.')]:
        report(raw, ru)


def cloud_reports(event, report, call):
    # Combat shares the field's plural species names. Check the boundary
    # here as the weather and combat handlers own different hazards.
    for source, expected in [
            ('The wolves are caught in a pool of lava!', 'Волки попадают в лужу лавы!'),
            ('The wolves are caught in a cloud of flames!', 'Волки оказываются в облаке пламени!'),
            ('The wolves are caught in a burst of steam!', 'Волки попадают под струю пара!'),
            ('The wolves are caught in dragonfire!', 'Волки попадают под струю драконьего пламени!'),
            ('The foxes are freezing to death!', 'Лисы замерзают насмерть!'),
            ('The wolves are burning alive!', 'Волки сгорают заживо!')]:
        report(source, expected)
    # L49660 is a fragment. A complete report also names the subject and
    # the cloud material. Here ash is airborne, elsewhere it can be a tree.
    for raw, genitive in [('dust', 'пыли'), ('ash', 'пепла'), ('steam', 'пара'), ('smoke', 'дыма'),
                          ('blood', 'крови'), ('snow', 'снега'), ('sand', 'песка'), ('mist', 'тумана'),
                          ('miasma', 'миазмов'), ('пыль', 'пыли'), ('зола', 'пепла'), ('ясень', 'пепла'),
                          ('пар', 'пара'), ('дым', 'дыма'), ('снег', 'снега'), ('кровь', 'крови')]:
        event(f'You are caught in a cloud of {raw}!', f'Вы попадаете в облако {genitive}!')
        event(f'The wolf is caught in a cloud of {raw}!', f'Волк попадает в облако {genitive}!')
    for src, ru in [
            ('The goblin 42 is caught in a cloud of snow!', 'Гоблин 42 попадает в облако снега!'),
            ('The wolf was caught in a cloud of ash!', 'Волк попадает в облако пепла!'),
            ('The farmer is caught in a cloud of dust!', 'Фермер попадает в облако пыли!'),
            ('The snow goat is caught in a cloud of dust!', 'Снежная коза попадает в облако пыли!'),
            ('The raven hatchling is caught in a cloud of dust!', 'Детёныш чёрного ворона попадает в облако пыли!'),
            ('They are caught in a cloud of ash!', 'Они попадают в облако пепла!'),
            ('We are caught in a cloud of steam!', 'Мы попадаем в облако пара!'),
            ('I am caught in a cloud of dust!', 'Я попадаю в облако пыли!'),
            ('She was caught in a cloud of sand!', 'Она попадает в облако песка!'),
            ('Everyone is caught in a cloud of smoke!', 'Все попадают в облако дыма!'),
            ('Вы are caught in a cloud of ash!', 'Вы попадаете в облако пепла!'),
            ('You see an ash tree.', 'Вы видите ясень.'),
            ('You climb up the ash tree.', 'Вы забираетесь на ясень.')]:
        event(src, ru)
    for src in ('The snow is caught in a cloud of dust!', 'You are caught in a cloud of Cold Steel!',
                'You are caught in a cloud of «ash»!', 'The wolf is caught in a cloud of dust and fire!',
                'The goblin [2] is caught in a cloud of ash!', 'The wolf are caught in a cloud of dust!',
                'her is caught in a cloud of snow!', 'I is caught in a cloud of dust!',
                'They 2 are caught in a cloud of dust!', 'You was caught in a cloud of dust!',
                'The *iron sword* is caught in a cloud of snow!', 'You are caught in a cloud of '):
        assert call('field_event', src) is None, src
    for src, ru in [
            ('You are caught in a cloud of flames!', 'Вы оказываетесь в облаке пламени!'),
            ('The wolf is caught in a cloud of flames!', 'Волк оказывается в облаке пламени!'),
            ('You are caught in a burst of steam!', 'Вы попадаете под струю пара!'),
            ('You are caught in a lava mist!', 'Вы попадаете в облако раскалённых капель лавы!')]:
        assert call('field_event', src) is None, src
        report(src, ru)


OUTSIDE_LINES = {
    'Is that rain falling outside?': 'Неужели там идёт дождь?',
    'Is that snow falling outside?': 'Неужели там идёт снег?',
    'Is that hail falling outside?': 'Неужели там град?',
    'Is that blood falling outside?': 'Неужели с неба льётся кровь?',
    'Is that ash falling outside?': 'Неужели с неба сыплется пепел?',
    'Is that soot falling outside?': 'Неужели с неба сыплется сажа?',
    'Is that dust falling outside?': 'Неужели с неба сыплется пыль?',
    'Is that mud falling outside?': 'Неужели с неба льётся грязь?',
    'Is that slime falling outside?': 'Неужели с неба капает слизь?',
    'Is that filth falling outside?': 'Неужели с неба сыплются нечистоты?',
    'Is that vomit falling outside?': 'Неужели с неба льётся рвота?',
}


def outside_speech(lua, handlers, show):
    # L16475 + known weather substances + L16472. These are assembled
    # probes. The seven neighbouring lines are literal utterances.
    make = preview_factory(lua)
    for n, (raw, ru) in enumerate(OUTSIDE_LINES.items()):
        text = 'The farmer says: ' + raw
        for short in (False, True):
            assert show('embedded_speech', raw, short) == ru, raw
            assert show('announcement', raw, short) == ru, raw
            assert show('announcement', text, short) == 'Фермер: ' + ru, raw
            assert show('embedded_speech', raw + '  Look at those clouds!', short) == ru + ' Вот это тучи!', raw
        for kind in (b'upper', b'journal'):
            item = make(enc(text), 105000 + n)
            handlers[b'previews'](item, kind)
            assert item[0][b'parent'][b'text'] == enc(text) and item[0][b'parent'][b'id'] == 105000 + n
            assert dec(item[0][b'str']) == 'Фермер: ' + ru, (kind, raw, dec(item[0][b'str']))
    assert show('embedded_speech', 'Is that a weapon?', False) == 'Это что, оружие?'
    assert show('embedded_speech', 'Is that the Winter Palace falling outside?', False) == (
        'Is that the Winter Palace falling outside?')
    # The standalone prefix is also used in other questions. Keep that
    # value general and use a number-neutral suffix after the substance.
    for layer in ('exe_dict', 'dictionary'):
        ui = dict(rows(layer, BUILD))
        for word, noun in [('rain', 'дождь'), ('snow', 'снег'), ('ash', 'зола'), ('blood', 'кровь'),
                           ('mud', 'грязь'), ('soot', 'сажа'), ('filth', 'нечистоты'), ('vomit', 'рвота')]:
            sentence = ui['Is that '] + ui[word] + ui[' falling outside?']
            assert sentence == 'Неужели это ' + noun + ' с неба?', (layer, sentence)
            assert show('announcement', 'The farmer says: ' + sentence, False) == 'Фермер: ' + sentence
    print(len(OUTSIDE_LINES), 'questions about precipitation, replies and parent messages OK')


def weather_speech(show):
    # L16468…16477 and L16484…16492 include complete lines. Four are assembled from
    # L16498 + the time of day + L16495. Check both speech and the speaker.
    lines = {
        'There is fog outside.': 'Снаружи туман.',
        'There is a mist outside.': 'Снаружи дымка.',
        'Looks to be snowing outside.': 'Похоже, снаружи идёт снег.',
        'Look at the fog out there!': 'Посмотрите, какой там туман!',
        'Looks like rain outside.': 'Похоже, снаружи идёт дождь.',
        'It is freezing cold!': 'Ну и мороз!',
        'It is scorching hot!': 'Ну и пекло!',
        'The weather does not look too bad today.': 'Сегодня погода получше.',
        'The weather looks to be fine today.': 'Сегодня хорошая погодка.',
        'I hope this mist passes.': 'Надеюсь, дымка скоро рассеется.',
        'Look at those clouds!': 'Вот это тучи!',
        'Curse this fog!  I cannot see a thing.': 'Проклятый туман! Хоть глаз выколи.',
        'I hope this fog lifts soon.': 'Надеюсь, туман скоро рассеется.',
        'It is raining.': 'Идёт дождь.',
        'It is snowing.': 'Идёт снег.',
        'I wonder what the weather is like outside.': 'Интересно, какая погода снаружи.',
    }
    for time, expected in {
        'day': 'Похоже, на улице погожий день.',
        'night': 'Похоже, ночь выдалась славная.',
        'dawn': 'Похоже, нынче славный рассвет.',
        'sunset': 'Похоже, сегодня красивый закат.',
    }.items():
        lines['Seems a pleasant enough ' + time + ' out there.'] = expected
    for source, expected in lines.items():
        for compact in (False, True):
            spoken = show('embedded_speech', source, compact)
            assert spoken == expected, (source, spoken, expected)
            full = show('announcement', 'The farmer says: ' + source, compact)
            assert full == 'Фермер: ' + expected, (source, full, expected)


def clouds_and_cold(report):
    # Existing whole phrases in reports.tsv keep precedence over field grammar.
    for source, expected in {
        'There is no wind here.': 'Здесь безветренно.',
        'It is raining outside.': 'Снаружи идёт дождь.',
        'It is snowing outside.': 'Снаружи идёт снег.',
        'There is a thin mist outside.': 'Снаружи лёгкая дымка.',
        'There are scattered puffy clouds above you.': 'Над вами плывут редкие пушистые облака.',
        'There are mounds of clouds above you, smooth on the bottom with prominent upward bulges.':
            'Над вами кучевые облака с плоским основанием и выпуклыми вершинами.',
        'There are scattered clouds underneath a striped sky.':
            'Под тонкими полосами облаков виднеются отдельные тучи.',
        'Mounds of clouds are clustered through a striped sky.': 'Среди облачных полос теснятся кучевые облака.',
        'A dark, menacing cloud towers above you, crowned by an anvil.':
            'Над вами нависла зловещая тёмная туча с вершиной в форме наковальни.',
        'The sky is striped with thin clouds.': 'По небу тянутся тонкие полосы облаков.',
        'The sky above you is gray.': 'Над вами серое небо.',
        'The sky above you is a uniform and dark gray.': 'Всё небо затянуто тёмно-серыми облаками.',
        'A dark, towering cloud rises into a striped sky.': 'Среди облачных полос поднимается высокая тёмная туча.',
        'The sky above you is hazy and white.': 'Над вами белёсое небо.',
        'The sky above you is nearly black, ripped through with towering clouds.':
            'Над вами почти чёрное небо, рассечённое громадами облаков.',
        'A towering gray cloud descends from the white sky above you.':
            'С белого неба спускается огромная серая туча.',
        'The sky above you is completely gray, with dark cloud pillars pressing through it.':
            'Сквозь серую пелену неба проступают тёмные столбы облаков.',
        'It is freezing.': 'Морозно.',
        'It is warm.': 'Тепло.',
        'It is scorching.': 'Палящий жар.',
        'It is deathly cold.': 'Смертельный мороз.',
        'The temperature is pleasant.': 'Приятная температура.',
    }.items():
        report(source, expected)


def heard_motion(event, call):
    # 12688, 12692..12694 and 12732 can meet after the noun has already
    # been translated. A static, open door is not an audible action.
    for text, ru in [
            ('You hear a door open.', 'Вы слышите, как открывается дверь.'),
            ('You hear the doors close.', 'Вы слышите, как закрываются двери.'),
            ('You hear the floodgate close.', 'Вы слышите, как закрывается шлюз.'),
            ('You hear nearby hatch covers open.', 'Вы слышите, как поблизости открываются люки.'),
            ('You hear distant iron doors close.', 'Вы слышите, как вдали закрываются железные двери.'),
            ('You hear a wooden door open to the north.', 'Вы слышите, как на севере открывается деревянная дверь.'),
            ('Вы слышите, как the hatch closes.', 'Вы слышите, как закрывается люк.'),
            ('Вы слышите, как distant решётки закрываются.', 'Вы слышите, как вдали закрываются решётки.'),
            ('You hear a дверь открывается.', 'Вы слышите, как открывается дверь.'),
            ('The iron doors close.', 'Железные двери закрываются.'),
            ('The hatch opens.', 'Люк открывается.'),
            ('The oak door closes.', 'Дверь из дуба закрывается.'),
            ('The floodgates open.', 'Шлюзы открываются.')]:
        event(text, ru)
    for text in ('You hear a door is open.', 'You hear the door to the North Hall open.',
                 'You hear a gatekeeper close.', 'The gates of Heaven close.', 'The mouth opens.',
                 'A small door opens into the garden.', 'You hear an iron sword open.'):
        assert call('field_event', text) is None, text


def directions_and_sounds(event, report, call):
    # P3-03 and P3-04. "To" locates a sight or sound but gives a destination
    # for movement. A sound can also explicitly come FROM that direction.
    for point, destination, place, origin in COMPASS:
        event(f'You see a wolf to the {point}.', f'Вы видите волка {place}.')
        event(f'You hear a noise to the {point}.', f'Вы слышите шум {place}.')
        event(f'You hear footsteps from the {point}.', f'{origin.capitalize()} доносятся шаги.')
        event(f'You go to the {point}.', f'Вы идёте {destination}.')
        event(f'You are moving {point}.', f'Вы движетесь {destination}.')
        report(f'You walk {point}.', f'Вы идёте {destination}.')
        report(f'The signs lead {point}.', f'Следы ведут {destination}.')
        event(f'To the {point}', place.capitalize())
    event('At your location', 'Здесь')
    event('Freshest track', 'Самый свежий след')
    event('You see a snow goat to the southwest!', 'Вы видите снежную козу на юго-западе!')
    event('You see the giant wolf in the east.', 'Вы видите гигантского волка на востоке.')
    event('Вы see a fox to the Север.', 'Вы видите лису на севере.')
    event('You hear a noise from the NE.', 'С северо-востока доносится шум.')
    event('You hear distant grinding.', 'Вдалеке слышен скрежет.')
    event('You hear nearby grinding.', 'Поблизости слышен скрежет.')
    event('Вы слышите, как distant помол.', 'Вдалеке слышен скрежет.')
    event('You hear grinding.', 'Вы слышите скрежет.')
    event('You hear a distant scream.', 'Вдалеке слышен крик.')
    event('You hear a scream nearby.', 'Поблизости слышен крик.')
    event('You hear footsteps nearby.', 'Поблизости слышны шаги.')
    event('You hear distant footsteps to the west.', 'Вдалеке на западе слышны шаги.')
    event('You see a tower to the north.', 'Вы видите башню на севере.')
    for text in ('You hear the call of the North.', 'You see a tower of Winter to the north.',
                 'You see a wolf to the North Gate.', 'You hear footsteps from the mountains.',
                 'You see a wolf named Snow to the west.', 'To the northern hall',
                 'You go north and draw a sword.', 'You hear nearby ', 'You see «Wolf» to the west.'):
        assert call('field_event', text) is None, text


def track_reports(event, report, call):
    # P3-02. DF supplies the visibility, print, substrate and location separately.
    for source, expected in {
        'You see fresh wolf tracks in the snow.': 'Вы видите на снегу свежие следы волка.',
        'You see fresh волк tracks in the снег.': 'Вы видите на снегу свежие следы волка.',
        'You see faint fox tracks in the mud.': 'Вы видите в грязи едва заметные следы лисы.',
        'You see a fresh snow goat track on the ice.': 'Вы видите на льду свежий след снежной козы.',
        'You find a deep horse track in the sand.': 'Вы находите на песке глубокий след лошади.',
        'You see shallow tracks in the fresh snow.': 'Вы видите на свежем снегу неглубокие следы.',
        'You see a vague wolf track.': 'Вы видите нечёткий след волка.',
        'You see light tracks in the grass.': 'Вы видите в траве слабые следы.',
        'You see wolf tracks to the north.': 'Вы видите на севере следы волка.',
        'You see fresh tracks in the snow to the west.': 'На западе вы видите свежие следы на снегу.',
        'You see animal tracks in the mud.': 'Вы видите в грязи следы животного.',
        'You see fresh footprints.': 'Вы видите свежие следы ног.',
        'You see a wolf paw imprint in the snow.': 'Вы видите на снегу отпечаток лапы волка.',
        'A faint left foot imprint in the mud is here.': 'Здесь в грязи едва заметный отпечаток левой ступни.',
        'A deep hoof imprint in the sand is here.': 'Здесь на песке глубокий отпечаток копыта.',
        'You see fresh dog tracks.': 'Вы видите свежие следы собаки.',
        'You see fresh snowy owl tracks.': 'Вы видите свежие следы полярной совы.',
        'You see a wolf track in the dirt.': 'Вы видите на земле след волка.',
        'You see faint tracks.': 'Вы видите едва заметные следы.',
        'You see trampled grass.': 'Вы видите примятую траву.',
        'You see a wolf in the snow.': 'Вы видите на снегу волка.',
    }.items():
        event(source, expected)
    assert call('field_event', 'You see tracks.') == 'Вы видите следы.'
    for text in ('You see deep unknown tracks in the snow.', 'You see wolf tracks in the Snow Hall.',
                 'You see wolf tracks on the ice and a bear.', 'You see tracks of the Iron Road.',
                 'You see a minecart track.', 'A sound track is here.', 'A deep imprint in the ',
                 'You see fresh tracks in the snow [2].', 'You see fresh wolf tracks in the snow. x3'):
        assert call('field_event', text) is None, text
    for source, expected in {
        'The vegetation is broken.': 'Растения сломаны.',
        'The vegetation is bent.': 'Растения пригнуты к земле.',
        'The vegetation has been slightly perturbed.': 'Растительность слегка примята.',
        'The vegetation is heavily damaged.': 'Растительность сильно повреждена.',
        'There is an unintelligible mess.': 'Здесь невозможно разобрать следы.',
        'The vegetation is broken here.': 'Здесь поломаны растения.',
        'The vegetation is bent here.': 'Здесь примяты растения.',
        'The vegetation has been slightly perturbed here.': 'Растения здесь слегка примяты.',
        'The vegetation is heavily damaged here.': 'Растения здесь сильно повреждены.',
        'This is an unintelligible mess.': 'Следы так перепутаны, что ничего не разобрать.',
        'You see no tracks.': 'Вы не видите следов.',
        'You see a trail of blood.': 'Вы видите кровавый след.',
        'You find some tracks.': 'Вы находите следы.',
    }.items():
        report(source, expected)


def track_surfaces(event, call):
    # L24822 contains both "imprint" and the preposition. L9198, L3442
    # and L3536 may be supplied separately. Do not lose the final bearing.
    for raw, expected in {
        'A faint left foot imprint на снег здесь.': 'Здесь на снегу едва заметный отпечаток левой ступни.',
        'A слабый left foot imprint на лед здесь.': 'Здесь на льду едва заметный отпечаток левой ступни.',
        'You see fresh wolf tracks на снег.': 'Вы видите на снегу свежие следы волка.',
        'You see fresh волк следы в грязь.': 'Вы видите в грязи свежие следы волка.',
        'You see a wolf paw imprint on snow.': 'Вы видите на снегу отпечаток лапы волка.',
        'You find wolf tracks in deep snow.': 'Вы находите в глубоком снегу следы волка.',
        'You find faint tracks in the trampled grass.': 'Вы находите в примятой траве едва заметные следы.',
        'You find footprints on the cave moss.': 'Вы находите на пещерном мху следы ног.',
        'You see a wolf in the shallow water.': 'Вы видите на мелководье волка.',
        'You see a fox on the frozen river.': 'Вы видите на замёрзшей реке лису.',
        'You see a fox on the wooden bridge.': 'Вы видите на деревянном мосту лису.',
        'You see the wolf in the forest.': 'Вы видите в лесу волка.',
        'You see the wolf in the field.': 'Вы видите в поле волка.',
        'You see a wolf on the road to the north.': 'На севере вы видите волка на дороге.',
        'You see a wolf on the granite floor.': 'Вы видите на гранитном полу волка.',
        'You see wolf tracks in the dry grass to the south.': 'На юге вы видите следы волка в сухой траве.',
        'You see wolf tracks in the fresh snow.': 'Вы видите на свежем снегу следы волка.',
    }.items():
        event(raw, expected)
    for src in ('You see wolf tracks in the the snow.', 'You see a wolf in Iron Hall.',
                'You see wolf tracks на Snow Mountain.', 'You see a wolf on a spear.',
                'You see a fox on the *iron sword*.', 'You see a fox on the ice and a bear.',
                'A deep left foot imprint на снег [3] здесь.', 'You see a fox on the Chasm of Night.'):
        assert call('field_event', src) is None, src


def world_routes(event, call, show):
    # L3388…3435 and the abbreviated map labels in L24867, L24868, L24870.
    # Read actual capitalisation and spelling from the executable's dictionary.
    names = dict(rows('exe_dict', BUILD))
    # Match the entire set of map labels. Do not invent brackish marshes or
    # swamps; only rivers, pools and lakes have the third salinity in DF.
    regions = [
        'Glacier', 'Tundra', 'Grassland', 'Desert', 'Mountains', 'Lake', 'Ocean', 'Forest',
        'Wetland', 'Hills', 'Tropical Dry Brdlf Forest', 'Tropical Moist Brdlf Forst',
        'Temperate Conifer Forest', 'Woodland', 'Heavily Forested', 'Brook', 'River',
        'Mangrove Swamp', 'Temperate Coniferous Forest', 'Temperate Broadleaf Forest', 'Taiga',
        'Tropical Moist Broadleaf Forest', 'Tropical Coniferous Forest', 'Tropical Dry Broadleaf Forest',
        'Rocky Wasteland', 'Sand Desert', 'Badlands', 'Arctic Ocean', 'Subterranean Chasm',
        'Subterranean Magma', 'Subterranean Water',
    ]
    for climate in ['Temperate ', 'Tropical ']:
        for kind in ['Shrubland', 'Savanna', 'Grassland', 'Ocean']:
            regions.append(climate + kind)
        for water in ['Freshwater ', 'Brackish ', 'Saltwater ']:
            for kind in ['Lake', 'River', 'Pool', 'Marsh', 'Swamp']:
                if water == 'Brackish ' and kind in ('Marsh', 'Swamp'):
                    continue
                regions.append(climate + water + kind)
    assert len(set(regions)) == len(regions) == 65
    for raw in regions:
        noun = names[raw].lower()
        assert call('field_tile', raw) == noun == call('field_tile', noun), (raw, noun)
        target = call('field_event', 'Traveling through ' + raw)
        assert target and target.startswith('Путь через '), raw
        assert show('announcement', 'Путь через ' + noun, False) == target, raw
        assert call('field_event', 'You see the ' + raw + '.') == target.replace('Путь через ', 'Вы видите ') + '.'
        action = show('near_action', 'Move to ' + raw + ' (NE)', 72)
        assert action and action.endswith(' (Северо-восток)') and not action.startswith('Перейти к ' + noun + ' ('), (raw, action)
        if not raw.endswith('Ocean') and not raw.startswith('Subterranean '):
            place = call('field_event', 'You are standing in the ' + raw + '.')
            assert place and place.startswith(('Вы стоите в ', 'Вы стоите во ', 'Вы стоите на ', 'Вы стоите среди ')), raw
            assert place == call('field_event', 'You are standing in the ' + names[raw] + '.'), (raw, place)
    for raw, dat, acc in [
            ('Glacier', 'леднику', 'ледник'), ('Tundra', 'тундре', 'тундру'),
            ('Mountains', 'горам', 'горы'), ('Hills', 'холмам', 'холмы'),
            ('Wetland', 'болотистой местности', 'болотистую местность'),
            ('Woodland', 'редколесью', 'редколесье'), ('Taiga', 'тайге', 'тайгу'),
            ('Rocky Wasteland', 'каменистой пустоши', 'каменистую пустошь'),
            ('Badlands', 'бесплодным землям', 'бесплодные земли'),
            ('Sand Desert', 'песчаной пустыне', 'песчаную пустыню'),
            ('Arctic Ocean', 'полярному океану', 'полярный океан'),
            ('Temperate Shrubland', 'кустарникам умеренного пояса', 'кустарники умеренного пояса'),
            ('Tropical Savanna', 'тропической саванне', 'тропическую саванну'),
            ('Tropical Grassland', 'тропическим лугам', 'тропические луга'),
            ('Temperate Conifer Forest', 'хвойному лесу умеренного пояса', 'хвойный лес умеренного пояса'),
            ('Tropical Dry Brdlf Forest', 'сухому тропическому лиственному лесу', 'сухой тропический лиственный лес'),
            ('Tropical Moist Brdlf Forst', 'влажному тропическому лиственному лесу', 'влажный тропический лиственный лес'),
            ('Tropical Brackish River', 'тропической солоноватой реке', 'тропическую солоноватую реку'),
            ('Temperate Freshwater Marsh', 'пресной топи умеренного пояса', 'пресную топь умеренного пояса'),
            ('Tropical Saltwater Swamp', 'тропическому солёному болоту', 'тропическое солёное болото'),
            ('Temperate Brackish Lake', 'солоноватому озеру умеренного пояса', 'солоноватое озеро умеренного пояса'),
            ('Tropical Freshwater Pool', 'тропическому пресному пруду', 'тропический пресный пруд'),
            ('Subterranean Chasm', 'подземной пропасти', 'подземную пропасть'),
            ('Subterranean Magma', 'подземной магме', 'подземную магму'),
            ('Subterranean Water', 'подземным водам', 'подземные воды')]:
        noun = names[raw].lower()
        event('Traveling through ' + raw, 'Путь через ' + acc)
        event('Путь через ' + noun, 'Путь через ' + acc)
        event('You see the ' + raw + '.', 'Вы видите ' + acc + '.')
        assert show('near_action', 'Move to ' + raw + ' (N)', 66) == 'Перейти к ' + dat + ' (Север)', raw
    for src, ru in [
            ('You cannot travel through the mountains.', 'Вы не можете пройти через горы.'),
            ('You cannot travel through the river.', 'Вы не можете переправиться через реку.'),
            ('You cannot travel through the ocean.', 'Вы не можете пересечь океан.'),
            ('You cannot travel through the sand desert.', 'Вы не можете пройти через песчаную пустыню.'),
            ('Вы не можете путешествовать сквозь Пустыня.', 'Вы не можете пройти через пустыню.'),
            ('Вы не можете путешествовать сквозь река.', 'Вы не можете переправиться через реку.'),
            ('You cross the Tropical Brackish River.', 'Вы переправляетесь через тропическую солоноватую реку.'),
            ('You swim across a temperate freshwater lake.', 'Вы переплываете пресное озеро умеренного пояса.'),
            ('You ford the brook.', 'Вы переходите ручей вброд.'),
            ('You walk through the forest.', 'Вы идёте по лесу.'),
            ('You walk through the taiga.', 'Вы идёте по тайге.')]:
        event(src, ru)
    for src in ('Traveling through River Gate', 'Traveling through the Snow Mountain', 'Путь через Горы Уриста',
                'You cannot travel through the iron sword.', 'You cannot travel through the oak tree.',
                'You cannot travel through the Forest of Doors.', 'You swim across a swamp.',
                'You cannot travel through the Wolf.', 'You cannot travel through the .'):
        assert call('field_event', src) is None, src
    for src in ('Tropical Brackish Swamp', 'Tropical Brackish Marsh', 'Ocean of Urist', 'Bright Forest'):
        assert call('field_tile', src) is None, src


def map_features(event, call, show):
    # L38102, L38108…38115, L38120…38125, L38216 and L38255 are tile
    # labels. The journals and adjacent-cell buttons below are synthetic.
    for raw, label, dat, acc in [
            ('Ashes', 'пепел', 'пеплу', None),
            ('Glowing Barrier', 'светящаяся преграда', 'светящейся преграде', 'светящуюся преграду'),
            ('Glowing Floor', 'светящийся пол', 'светящемуся полу', None),
            ('Lava Flow', 'поток лавы', 'потоку лавы', None),
            ('Semi-molten Rock', 'полурасплавленная порода', 'полурасплавленной породе',
             'полурасплавленную породу'),
            ('River Source', 'исток реки', 'истоку реки', None),
            ('Waterfall', 'водопад', 'водопаду', None),
            ('Eerie Glowing Pit', 'жуткая светящаяся яма', 'жуткой светящейся яме', 'жуткую светящуюся яму'),
            ('Chasm', 'пропасть', 'пропасти', None),
            ('Murky Pool', 'мутный пруд', 'мутному пруду', None),
            ('Magma Flow', 'поток магмы', 'потоку магмы', None),
            ('Underworld Gate', 'врата преисподней', 'вратам преисподней', None),
            ('Driftwood', 'плавник', 'плавнику', None),
            ('Open Space', 'пустота', 'пустоте', 'пустоту')]:
        for key in (raw, label):
            assert call('field_tile', key) == label, (key, call('field_tile', key))
            event(f'You see {key}.', 'Вы видите ' + (acc or label) + '.')
            assert show('near_action', f'Move to {key} (N)', 55) == 'Перейти к ' + dat + ' (Север)', key
            assert show('near_action', f'Look at {key} (E)', 55) == 'Осмотреть ' + (acc or label) + ' (Восток)', key
    event('You see the waterfall to the northwest.', 'Вы видите водопад на северо-западе.')
    event('You see the ash trees.', 'Вы видите ясени.')
    event('You see the ashes.', 'Вы видите пепел.')
    event('You are standing on the glowing floor.', 'Вы стоите на светящемся полу.')
    event('You walk across the glowing floor.', 'Вы идёте по светящемуся полу.')
    event('You cannot travel through the chasm.', 'Вы не можете пройти через пропасть.')
    for src in ('You walk across the lava flow.', 'You swim across the magma flow.',
                'You are standing on the chasm.', 'You walk through the glowing barrier.',
                'You see the Waterfall of Urist.', 'You see a waterfall mist dragon.'):
        assert call('field_event', src) is None, src
    for key in ('ash', '2 ashes', 'Waterfall of Urist', 'glowing floor [4]', 'unknown chasm'):
        assert call('field_tile', key) is None, key


def building_surfaces(event, call, show):
    # L38168…38181. The archived Russian source appears on point00 in
    # playGroundPre107. The English combinations here are constructed.
    for raw, label, dat, acc in [
            ('Smooth Microcline Floor', 'гладкий микроклиновый пол', 'гладкому микроклиновому полу', None),
            ('Гладкий microcline Пол', 'гладкий микроклиновый пол', 'гладкому микроклиновому полу', None),
            ('a granite floor', 'гранитный пол', 'гранитному полу', None),
            ('a muddy ice floor', 'грязный ледяной пол', 'грязному ледяному полу', None),
            ('a straight basalt wall', 'ровная базальтовая стена', 'ровной базальтовой стене', 'ровную базальтовую стену'),
            ('a shoddy stone wall', 'неказистая каменная стена', 'неказистой каменной стене', 'неказистую каменную стену'),
            ('a mossy shale floor', 'замшелый пол из глинистого сланца', 'замшелому полу из глинистого сланца', None),
            ('a rough-hewn cavern floor', 'неотёсанный пол пещеры', 'неотёсанному полу пещеры', None),
            ('oak floor', 'пол из дуба', 'полу из дуба', None),
            ('a limestone ramp', 'известняковый пандус', 'известняковому пандусу', None),
            ('an exposed granite boulder', 'открытый гранитный валун', 'открытому гранитному валуну', None),
            ('Damp stone wall', 'сырая каменная стена', 'сырой каменной стене', 'сырую каменную стену'),
            ('Сырой камень стена', 'сырая каменная стена', 'сырой каменной стене', 'сырую каменную стену'),
            ('Wet stone pillar', 'мокрая каменная колонна', 'мокрой каменной колонне', 'мокрую каменную колонну'),
            ('granite pebbles', 'гранитные камешки', 'гранитным камешкам', None),
            ('гранитная галька', 'гранитные камешки', 'гранитным камешкам', None),
            ('smooth granite wall', 'гладкая гранитная стена', 'гладкой гранитной стене', 'гладкую гранитную стену'),
            ('green glass wall', 'стена из зелёного стекла', 'стене из зелёного стекла', 'стену из зелёного стекла'),
            ('snow-covered granite wall', 'заснеженная гранитная стена', 'заснеженной гранитной стене',
             'заснеженную гранитную стену')]:
        for key in (raw, label):
            assert call('field_tile', key) == label, (key, call('field_tile', key))
            event(f'You see {key}.', 'Вы видите ' + (acc or label) + '.')
            assert show('near_action', f'Move to {key} (N)', 55) == 'Перейти к ' + dat + ' (Север)', key
            assert show('near_action', f'Look at {key} (S)', 55) == 'Осмотреть ' + (acc or label) + ' (Юг)', key
    event('You walk across the smooth microcline floor.', 'Вы идёте по гладкому микроклиновому полу.')
    event('You walk across the oak floor.', 'Вы идёте по полу из дуба.')
    event('You climb up the limestone ramp.', 'Вы поднимаетесь по известняковому пандусу.')
    event('You are standing on a granite floor.', 'Вы стоите на гранитном полу.')
    event('You are standing on a mossy shale floor.', 'Вы стоите на замшелом полу из глинистого сланца.')
    event('You are standing on a snow-covered granite floor.', 'Вы стоите на заснеженном гранитном полу.')
    for src in ('silver crown', 'a smooth iron sword', 'smooth unknown floor', 'Mossy Iron Hall',
                'wooden wall of Urist', 'floor из Незнакомца', 'a snow-covered iron sword', 'unknown wall',
                'granite floor [3]', 'floor (S)', 'granite wall and a sword', 'stone wall of fire',
                'the the snow', 'a the snow', 'the a layer of snow', 'a the smooth granite floor'):
        assert call('field_tile', src) is None, src
    for src in ('You climb up a smooth granite wall.', 'You walk across a wet stone pillar.',
                'You see an iron floor [2].', 'You see a smooth granite spear.'):
        assert call('field_event', src) is None, src


def surface_modifiers(event, call, show):
    # L38103, L38104, L38164…38166. The Russian prefix may still be in
    # the masculine when DF has translated it separately from the cell.
    for raw, label, dat, acc in [
            ('Furrowed Soil', 'вспаханная почва', 'вспаханной почве', 'вспаханную почву'),
            ('Вспаханный земля', 'вспаханная земля', 'вспаханной земле', 'вспаханную землю'),
            ('Furrowed Field', 'вспаханное поле', 'вспаханному полю', None),
            ('Wet Clay', 'мокрая глина', 'мокрой глине', 'мокрую глину'),
            ('Damp soil', 'сырая почва', 'сырой почве', 'сырую почву'),
            ('Dry Sand', 'сухой песок', 'сухому песку', None),
            ('Warm Granite Wall', 'тёплая гранитная стена', 'тёплой гранитной стене', 'тёплую гранитную стену'),
            ('Тёплый granite Стена', 'тёплая гранитная стена', 'тёплой гранитной стене', 'тёплую гранитную стену'),
            ('Warm stone pebbles', 'тёплые камешки', 'тёплым камешкам', None),
            ('Warm granite pebbles', 'тёплые гранитные камешки', 'тёплым гранитным камешкам', None),
            ('Detailed Wall', 'украшенная стена', 'украшенной стене', 'украшенную стену'),
            ('Sculpted granite pillar', 'резная гранитная колонна', 'резной гранитной колонне',
             'резную гранитную колонну'),
            ('Damp smooth basalt wall', 'сырая гладкая базальтовая стена', 'сырой гладкой базальтовой стене',
             'сырую гладкую базальтовую стену'),
            ('Мокрый резной granite колонна', 'мокрая резная гранитная колонна', 'мокрой резной гранитной колонне',
             'мокрую резную гранитную колонну'),
            ('Warm smooth oak floor', 'тёплый гладкий пол из дуба', 'тёплому гладкому полу из дуба', None)]:
        for key in (raw, label):
            assert call('field_tile', key) == label, (key, call('field_tile', key))
            event('You see ' + key + '.', 'Вы видите ' + (acc or label) + '.')
            assert show('near_action', 'Move to ' + key + ' (S)', 70) == 'Перейти к ' + dat + ' (Юг)', key
    event('You walk across the furrowed field.', 'Вы идёте по вспаханному полю.')
    event('You are standing in a furrowed field.', 'Вы стоите на вспаханном поле.')
    event('You are standing on wet sand.', 'Вы стоите на мокром песке.')
    event('You are standing on a warm smooth oak floor.', 'Вы стоите на тёплом гладком полу из дуба.')
    event('You find footprints in the damp soil.', 'Вы находите на сырой почве следы ног.')
    for raw in ('warm iron sword', 'smooth smooth basalt floor', 'wet damp wall', 'warm unknown wall',
                'furrowed giant', 'furrowed stone wall', 'warm old goat', 'detailed wooden shield',
                'wet soil [2]', 'dry wet sand', 'smooth rough-hewn floor', 'Sculpted Gate of Urist'):
        assert call('field_tile', raw) is None, raw


def rail_links(event, call, show):
    # L12568…12657 and L38132…38260 use 15 sets of connections. "NE" in
    # a rail label is two ends. A separate "(NE)" after it is a bearing.
    names = dict(rows('exe_dict', BUILD))
    count = 0
    for mask in ('N', 'S', 'E', 'W', 'NS', 'NE', 'NW', 'SE', 'SW', 'EW', 'NSE', 'NSW', 'NEW', 'SEW', 'NSEW'):
        links = ' (' + mask.translate(str.maketrans('NSEW', 'СЮВЗ')) + ')'
        ramp = 'Track/Ramp (' + mask + ')'
        assert names[ramp] == 'Путь/пандус' + links
        for key in (ramp, names[ramp]):
            assert call('field_tile', key) == 'путь/пандус' + links, key
            event('You see ' + key + '.', 'Вы видите путь/пандус' + links + '.')
            assert show('near_action', 'Look at ' + key, 64) == 'Осмотреть путь/пандус' + links
            assert show('near_action', 'Move to ' + key + ' (S)', 64) == (
                'Перейти к пути/пандусу' + links + ' (Юг)')
        count += 1
        for prefix, label, dat in [('', 'путь', 'пути'), ('Ice ', 'ледяной путь', 'ледяному пути'),
                                   ('granite ', 'гранитный путь', 'гранитному пути')]:
            for step, slope in [('', ''), ('Upward ', ' вверх'), ('Downward ', ' вниз')]:
                if not prefix and step:
                    continue
                suffix = step + 'Track (' + mask + ')'
                raw, expected = prefix + suffix, label + slope + links
                if prefix == 'granite ':
                    assert names[' ' + suffix] == ' путь' + slope + links
                else:
                    assert names[raw] == expected[0].upper() + expected[1:]
                count += 1
                for key in (raw, expected):
                    assert call('field_tile', key) == expected, (key, call('field_tile', key))
                    event('You see ' + key + '.', 'Вы видите ' + expected + '.')
                    assert show('near_action', 'Look at ' + key, 64) == 'Осмотреть ' + expected, key
                    assert show('near_action', 'Move to ' + key + ' (SW)', 64) == (
                        'Перейти к ' + dat + slope + links + ' (Юго-запад)'), key
    assert count == 120, count
    event('You see the granite путь вверх (ВЗ).', 'Вы видите гранитный путь вверх (ВЗ).')
    event('You see an oak Track (NE) to the west.', 'Вы видите путь из дуба (СВ) на западе.')
    assert show('near_action', 'Move to Ice Upward Track (NE)', 54) == 'Перейти к ледяному пути вверх (СВ)'
    assert show('near_action', 'Ice Track (NE)', 54) == 'Ледяной путь (СВ)'
    assert show('near_action', 'Переход к Ледяной путь (СВ) (СЗ)', 54) == (
        'Перейти к ледяному пути (СВ) (Северо-запад)')
    assert show('near_action', 'Move to путь из дуба (СВ) (СЗ)', 54) == (
        'Перейти к пути из дуба (СВ) (Северо-запад)')
    assert show('near_action', 'Look at iron track вверх (З)', 54) == 'Осмотреть железный путь вверх (З)'
    for width in range(24, 54):
        got = show('near_action', 'Move to Ice Downward Track (NSEW) (NW)', width)
        assert got and len(got) <= width and got.endswith((' (СЮВЗ) (СЗ)', ' (СЮВЗ) (Северо-запад)')), (width, got)
    for raw in ('track', 'tracks', 'wolf track', 'wolf Track (NE)', 'minecart track', 'sound track (N)',
                'Looping ambient track (S)', 'Ice Track (North)', 'Ice Track (NN)', 'Ice Track (SВ)',
                'Ice Track (NNE)', 'Ice Track (EN)', 'Ice Track (N...', 'ice unknown track (S)', 'snow (N)',
                'granite track of Urist (S)', 'granite track and a spear (NE)', 'ice Track down (S)'):
        assert call('field_tile', raw) is None, raw
    assert call('field_event', 'You see granite track of Urist (S).') is None
    assert call('field_event', 'You see a minecart track.') is None
    event('You see a wolf track in the snow.', 'Вы видите на снегу след волка.')


def compact_grades(event, call, show):
    for width in range(24, 73):
        for item, prefix, end in [
                ('blue jade Up/Down Stairway', 'вверх и вниз', '(СВ)'),
                ('snow-covered granite Upward Stairway', 'вверх', '(СВ)'),
                ('snow-covered oak Downward Stairway', 'вниз', '(СВ)'),
                ('Ice Downward Track (NSEW)', 'вниз (СЮВЗ)', '(СВ)'),
                ('granite Upward Track (NE)', 'вверх (СВ)', '(СВ)')]:
            for cmd in ('Move to ', 'Look at ', ''):
                result = show('near_action', cmd + item + ' (NE)', width)
                assert result and len(result) <= width, (width, item, result)
                assert result.endswith((end, '(Северо-восток)')), (width, item, result)
                assert not result.startswith(('Лестнице ', 'Лестницу ', 'Пути ', 'Неприг. лестнице ')), result
                assert prefix in result.replace('вверх/вниз', 'вверх и вниз'), (width, item, result)
                if width >= 32:
                    noun = 'лест' if 'Stairway' in item else 'пут'
                    assert noun in result.lower(), (width, item, result)
        for item, noun in [('snow-covered granite Downward Slope', 'спуску'),
                           ('wet blue jade Upward Slope', 'подъёму')]:
            result = show('near_action', 'Move to ' + item + ' (NE)', width)
            assert result and len(result) <= width and noun in result.lower(), (width, item, result)
            assert result.endswith(('(СВ)', '(Северо-восток)'))
        result = show('near_action', 'Move to Unusable granite Up/Down Stairway (NE)', width)
        assert not result.startswith(('Неприг. лестнице ', 'Непригодной лестнице ')), result
        assert result and 'непри' in result.lower() and result.endswith(('(СВ)', '(Северо-восток)')), result
    assert show('near_action', 'Move to granite Upward Stairway (NE)', 72) == (
        'Перейти к гранитной лестнице вверх (Северо-восток)')


def graded_materials(event, call, show):
    # DF appends L38119, L38129, L38131, L38137 or L38227 after the
    # material. An adjacent command has a second, independent compass hint.
    for raw, noun, acc, dat, way, verb in [
            ('granite Upward Stairway', 'гранитная лестница вверх', 'гранитную лестницу вверх',
             'гранитной лестнице', 'up', 'поднимаетесь'),
            ('oak Downward Stairway', 'лестница из дуба вниз', 'лестницу из дуба вниз',
             'лестнице из дуба', 'down', 'спускаетесь'),
            ('blue jade Up/Down Stairway', 'лестница из голубого нефрита вверх и вниз',
             'лестницу из голубого нефрита вверх и вниз', 'лестнице из голубого нефрита', 'down', 'спускаетесь'),
            ('wet marble Downward Stairway', 'мокрая мраморная лестница вниз', 'мокрую мраморную лестницу вниз',
             'мокрой мраморной лестнице', 'down', 'спускаетесь'),
            ('snow-covered Ice Downward Stairway', 'заснеженная ледяная лестница вниз',
             'заснеженную ледяную лестницу вниз', 'заснеженной ледяной лестнице', 'down', 'спускаетесь'),
            ('snow-covered oak Up/Down Stairway', 'заснеженная лестница из дуба вверх и вниз',
             'заснеженную лестницу из дуба вверх и вниз', 'заснеженной лестнице из дуба', 'up', 'поднимаетесь'),
            ('Под снегом — гранит лестница вверх', 'заснеженная гранитная лестница вверх',
             'заснеженную гранитную лестницу вверх', 'заснеженной гранитной лестнице', 'up', 'поднимаетесь')]:
        direction = ' вверх и вниз' if noun.endswith(' вверх и вниз') else ' ' + noun.split()[-1]
        for label in (raw, noun):
            assert call('field_tile', label) == noun, label
            event(f'You see the {label}.', f'Вы видите {acc}.')
            event(f'You climb {way} the {label}.', f'Вы {verb} по {dat}.')
            assert show('near_action', f'Move to {label} (SW)', 76) == f'Перейти к {dat}{direction} (Юго-запад)'
            if ' и ' not in direction:
                other = 'down' if way == 'up' else 'up'
                assert call('field_event', f'You climb {other} the {label}.') is None
    for raw, title, dat, way, route in [
            ('granite Upward Slope', 'гранитный подъём', 'гранитному подъёму', 'up', 'гранитному склону'),
            ('ice Downward Slope', 'ледяной спуск', 'ледяному спуску', 'down', 'ледяному склону'),
            ('oak Upward Slope', 'подъём из дуба', 'подъёму из дуба', 'up', 'склону из дуба'),
            ('мрамор спуск', 'мраморный спуск', 'мраморному спуску', 'down', 'мраморному склону'),
            ('snow-covered granite Downward Slope', 'заснеженный гранитный спуск', 'заснеженному гранитному спуску',
             'down', 'заснеженному гранитному склону')]:
        verb = 'спускаетесь' if way == 'down' else 'поднимаетесь'
        for label in (raw, title):
            assert call('field_tile', label) == title, label
            event(f'You see the {label}.', f'Вы видите {title}.')
            event(f'You climb {way} the {label}.', f'Вы {verb} по {route}.')
            assert show('near_action', f'Move to {label} (NE)', 72) == f'Перейти к {dat} (Северо-восток)'
    event('You climb up the oak Up/Down Stairway.', 'Вы поднимаетесь по лестнице из дуба.')
    event('You see an Unusable granite Up/Down Stairway.', 'Вы видите непригодную гранитную лестницу вверх и вниз.')
    event('Вы видите Непригодный Ледяная лестница вниз.', 'Вы видите непригодную ледяную лестницу вниз.')
    assert show('near_action', 'Climb down the oak Downward Stairway (S)', 54) == 'Спуститься по лестнице из дуба (Юг)'
    for src in ('iron Up/Down Slope', 'unknown Upward Stairway', 'лестница из дерева чудес вниз',
                'granite floor вверх', 'granite Upward Stairway вниз', 'oak slope upward of Urist',
                'the stone Downward Stairway [2]', 'Upward Stairway of Marble', 'Unusable stone wall'):
        assert call('field_tile', src) is None, src
    for src in ('You climb down the iron Upward Slope.', 'You climb up the granite Downward Slope.',
                'You climb down the Unusable granite Downward Stairway.', 'You climb up the спуск в канализацию.',
                'You climb up the Unusable marble stairway.', 'You climb down an unusable ice ramp.'):
        assert call('field_event', src) is None, src


def slopes_and_stairs(event, call, show):
    # L38118–38139 and L38221–38256. The labels are native. The complete
    # observations, climbing reports and menu actions are synthetic.
    for kind, adj, acc, dat in [('Ice ', 'ледяная ', 'ледяную ', 'ледяной '),
                                ('Grassy ', 'травянистая ', 'травянистую ', 'травянистой '),
                                ('', '', '', '')]:
        for title, direction, ways in [('Upward', ' вверх', ('up',)),
                                       ('Downward', ' вниз', ('down',)),
                                       ('Up/Down', ' вверх и вниз', ('up', 'down'))]:
            key = kind + title + ' Stairway'
            label = adj + 'лестница' + direction
            for raw in [key, label]:
                assert call('field_tile', raw) == label, raw
                event(f'You see {raw}.', 'Вы видите ' + acc + 'лестницу' + direction + '.')
                assert show('near_action', f'Move to {raw} (W)', 55) == (
                    'Перейти к ' + dat + 'лестнице' + direction + ' (Запад)')
            for way, verb in [('up', 'поднимаетесь'), ('down', 'спускаетесь')]:
                src = f'You climb {way} the {key}.'
                if way in ways:
                    event(src, 'Вы ' + verb + ' по ' + dat + 'лестнице.')
                else:
                    assert call('field_event', src) is None, src
    for kind, label, dat, route in [
            ('', '{}', '{}', 'склону'),
            ('Grassy ', 'травянистый {}', 'травянистому {}', 'травянистому склону'),
            ('Glacial ', 'ледниковый {}', 'ледниковому {}', 'ледниковому склону'),
            ('Dry Grass ', '{} по сухой траве', '{} по сухой траве', 'склону, покрытому сухой травой'),
            ('Dead Grass ', '{} по мёртвой траве', '{} по мёртвой траве', 'склону, покрытому мёртвой травой')]:
        for name, way, noun, verb in [('Upward', 'up', 'подъём', 'поднимаетесь'),
                                      ('Downward', 'down', 'спуск', 'спускаетесь')]:
            key = kind + name + ' Slope'
            assert call('field_tile', key) == label.format(noun), key
            event(f'You see {key}.', 'Вы видите ' + label.format(noun) + '.')
            event(f'You climb {way} the {key}.', 'Вы ' + verb + ' по ' + route + '.')
            assert show('near_action', f'Move to {key} (N)', 55) == 'Перейти к ' + dat.format(noun + 'у') + ' (Север)'
    event('You climb down the Мёртвая трава, спуск.', 'Вы спускаетесь по склону, покрытому мёртвой травой.')
    event('You see Сухая трава, подъём.', 'Вы видите подъём по сухой траве.')
    event('You climb up the Murky Pool Slope.', 'Вы поднимаетесь по склону мутного пруда.')
    assert show('near_action', 'Climb down the Ice Downward Stairway (SW)', 55) == (
        'Спуститься по ледяной лестнице (Юго-запад)')
    for src in ('You climb down the Glacial Upward Slope.', 'You climb up the Dry Grass Downward Slope.',
                'You see an Ice Upward Stairway of Urist.', 'You see the Downward Slope [2].'):
        assert call('field_event', src) is None, src
    for src in ('Upward Stairway of Urist', 'Stairway to Heaven', 'unknown Upward Slope', 'Glacial Gate'):
        assert call('field_tile', src) is None, src


def observations(event, call, show):
    """Synthetic lists share the surface and direction of the observation."""
    for source, expected in {
        'You see an apple tree and a blueberry bush.': 'Вы видите яблоню и куст голубики.',
        'You see snow and mud.': 'Вы видите снег и грязь.',
        'You see a snow goat and snow.': 'Вы видите снежную козу и снег.',
        'You see a wolf and a fox to the north.': 'Вы видите волка и лису на севере.',
        'You see a wolf, a deer, and a fox to the north.': 'Вы видите волка, оленя и лису на севере.',
        'You see a birch tree и a willow tree.': 'Вы видите берёзу и иву.',
        'You see a wolf and a fox on the snow.': 'Вы видите на снегу волка и лису.',
        'You see fresh wolf tracks and faint fox tracks in the snow.':
            'Вы видите на снегу свежие следы волка и едва заметные следы лисы.',
        'You find wolf tracks and fox tracks in the mud.':
            'Вы находите в грязи следы волка и следы лисы.',
        'You see a left foot imprint and a right foot imprint.':
            'Вы видите отпечаток левой ступни и отпечаток правой ступни.',
    }.items():
        event(source, expected)
    for source in ('a wolf and an iron sword', 'an apple tree and Unknown', 'a wolf and a fox [3]',
                   'a wolf and «Snow and Storm»', 'a wolf and \x01a fox\x02', 'a wolf and a fox in the Snow Hall',
                   'a wolf and', 'a wolf and a fox to the North Gate', 'neither a wolf nor a fox'):
        assert call('field_event', 'You see ' + source + '.') is None, source
    for source, expected in {
        'You see an apple.': 'Вы видите яблоко.',
        'You see an apple and a pear.': 'Вы видите яблоко и грушу.',
        'You see an apple and a *iron sword*.': 'Вы видите яблоко и *железный меч*.',
        'You see the *iron sword*.': 'Вы видите *железный меч*.',
    }.items():
        assert call('field_event', source) is None, source
        assert show('announcement', source, False) == expected


def terrain(event, call, show):
    # P3-01, P3-07 and P3-08. A single terrain noun has distinct cases
    # in the map label, the movement command and the adventurer's report.
    for source, expected in {
        'You walk through the shallow water.': 'Вы идёте по мелководью.',
        'You walk through the snow.': 'Вы идёте по снегу.',
        'You are walking through the snow.': 'Вы идёте по снегу.',
        'Вы walk through the fresh snow.': 'Вы идёте по свежему снегу.',
        'You walk through the mud.': 'Вы идёте по грязи.',
        'You walk through the grass.': 'Вы идёте по траве.',
        'You walk across the ice.': 'Вы идёте по льду.',
        'You walk through a puddle.': 'Вы идёте по луже.',
        'You walk through the bushes.': 'Вы пробираетесь сквозь кусты.',
        'You climb up the oak tree.': 'Вы забираетесь на дуб.',
        'You climb down the oak tree.': 'Вы спускаетесь с дуба.',
        'You climb up the birch tree.': 'Вы забираетесь на берёзу.',
        'You climb down the apple tree.': 'Вы спускаетесь с яблони.',
        'You climb up the snow-covered pine tree.': 'Вы забираетесь на заснеженную сосну.',
        'You climb up the slope.': 'Вы поднимаетесь по склону.',
        'You climb down the steep slope.': 'Вы спускаетесь по крутому склону.',
        'You see a slope to the north.': 'Вы видите склон на севере.',
        'You see a shrub.': 'Вы видите кустарник.',
        'You see a pool of water.': 'Вы видите лужу воды.',
        'You see a snow goat.': 'Вы видите снежную козу.',
        'You see a snow-covered oak tree.': 'Вы видите заснеженный дуб.',
        'You see a puddle.': 'Вы видите лужу.',
        'You see the shallow water.': 'Вы видите мелководье.',
        'You see a tree.': 'Вы видите дерево.',
    }.items():
        event(source, expected)
    for source, label in [
            ('a bush', 'куст'), ('a shrub', 'кустарник'), ('the slope', 'склон'),
            ('a puddle', 'лужа'), ('water', 'вода'), ('mud', 'грязь'), ('ice', 'лёд'),
            ('the snow', 'снег'), ('an oak tree', 'дуб'), ('the apple tree', 'яблоня'),
            ('Дуб tree', 'дуб'), ('oak дерево', 'дуб'), ('a willow tree', 'ива'),
            ('a blueberry bush', 'куст голубики'), ('a raspberry bush', 'куст малины'),
            ('a snow-covered oak tree', 'заснеженный дуб'), ('snow-covered slope', 'заснеженный склон'),
            ('trampled grass', 'примятая трава'), ('fresh snow', 'свежий снег')]:
        assert call('field_tile', source) == label, (source, call('field_tile', source))
    for key in ('snow goat', 'mountain goat', 'snowy owl', 'Snow and Storm', 'Snow Hill',
                'oak tree branch of Urist', 'wolf tree', 'a snow-covered sword', 'a cedar wood tree',
                'snow-covered ModRelic', '«snow»', '[C:2:0:1]snow', 'a bush (North)', ''):
        assert call('field_tile', key) is None, key
    for text in ('You walk through the snow goat.', 'You walk through the Snow Gate.',
                 'You climb up the Iron Tower.', 'You climb down the ice.',
                 'You climb up the ash tree and jump.', 'You walk through the forest of Urist.'):
        assert call('field_event', text) is None, text
    for key, acc, dat in [('a slope', 'склон', 'склону'),
                          ('a steep slope', 'крутой склон', 'крутому склону'),
                          ('a snow-covered slope', 'заснеженный склон', 'заснеженному склону'),
                          ('the snow-covered shrub', 'заснеженный кустарник', 'заснеженному кустарнику'),
                          ('a shrub', 'кустарник', 'кустарнику'), ('a bush', 'куст', 'кусту'),
                          ('a pool of water', 'лужу воды', 'луже воды'),
                          ('a puddle', 'лужу', 'луже'), ('mud', 'грязь', 'грязи'),
                          ('snow', 'снег', 'снегу'), ('ice', 'лёд', 'льду'),
                          ('trampled grass', 'примятую траву', 'примятой траве'),
                          ('the shallow water', 'мелководье', 'мелководью'),
                          ('the blueberry bush', 'куст голубики', 'кусту голубики'),
                          ('the birch tree', 'берёзу', 'берёзе'),
                          ('the apple tree', 'яблоню', 'яблоне'),
                          ('the snow-covered apple tree', 'заснеженную яблоню', 'заснеженной яблоне')]:
        for verb, ru in [('Look at', 'Осмотреть ' + acc), ('View', 'Осмотреть ' + acc),
                         ('Move to', 'Перейти к ' + dat), ('Go to', 'Перейти к ' + dat)]:
            action = f'{verb} {key} (NE)'
            got = show('near_action', action, 54)
            assert got == ru + ' (Северо-восток)', (action, ru, got)
    for point, destination, _, _ in COMPASS:
        direction = destination[3:].capitalize()
        assert show('near_action', f'Jump to the {point}', 54) == 'Прыгнуть ' + destination
        assert show('near_action', f'Move to snow ({point})', 54) == f'Перейти к снегу ({direction})'
    assert show('near_action', 'Look at the snow goat (NE)', 54) == 'Осмотреть снежную козу (Северо-восток)'
    assert show('near_action', 'Move to the steep slope (Northw...', 54) == 'Перейти к крутому склону (Северо-запад)'
    assert show('near_action', 'Переход к Склон (Север)', 54) == 'Перейти к склону (Север)'
    assert show('near_action', 'Move to the shallow water (Юго-вос...', 54) == 'Перейти к мелководью (Юго-восток)'
    assert show('near_action', 'Move to the shallow water (Northeast)', 26) == 'Перейти к мелководью (СВ)'
    for raw in ('Move to snow (North...', 'Move to snow (North Gate)', 'Move to the snow goat (NE)',
                'View the «Snow and Storm» (East)', 'a Move to snow (N)', 'Move to snow [2] (N)'):
        assert show('near_action', raw, 54) is None, raw



def odours(event, call):
    # L27177-L27186 are fragments, including the final space in "You smell ".
    for source, genitive in [('brimstone', 'серы'), ('freshly-baked goods', 'свежей выпечки'),
                             ('soot', 'сажи'), ('filth', 'нечистот'), ('soil', 'земли'),
                             ('vomit', 'рвоты'), ('smoke', 'дыма'), ('cooked flesh', 'приготовленного мяса'),
                             ('bug innards', 'внутренностей насекомого')]:
        event(f'You smell {source}.', f'Вы чувствуете запах {genitive}.')
    event('You smell smoke and soot.', 'Вы чувствуете запах дыма и сажи.')
    event('Вы чувствуете запах freshly-baked goods.', 'Вы чувствуете запах свежей выпечки.')
    for src in ('You smell smoke and Wonder.', 'You smell «Smoke».', 'You smell your cloak.'):
        assert call('field_event', src) is None, src


def mineral_catalogue(g, call, show):
    """Match the translated mineral/gem definitions, not the metal and textile rows."""
    names = {dec(v): dec(k) for k, v in g[b'd'][b'gear_solid'].items()}
    source = BUILD / 'data/vanilla/vanilla_materials/objects'
    count = 0
    strikes = 0
    for group, total in [('mineral', 58), ('gem', 127), ('layer', 25), ('soil', 21)]:
        records = read(source / f'inorganic_stone_{group}.txt').split('[INORGANIC:')[1:]
        assert len(records) == total, group
        for record in records:
            if group == 'gem':
                name = record.split('[IS_GEM:', 1)[1].split(':', 1)[0]
            else:
                # Native gold has a separate name in powder form.
                marker = '[STATE_NAME_ADJ:ALL_SOLID:' if '[STATE_NAME_ADJ:ALL_SOLID:' in record else '[STATE_NAME:SOLID:'
                name = record.split(marker, 1)[1].split(']', 1)[0]
            raw = names[name]
            acc = dec(g[b'inflect'](enc(name), 4))
            for label in (raw, name):
                source_line, expected = 'You have struck ' + label + '!', 'Вы нашли ' + acc + '!'
                assert call('field_event', source_line) == show('announcement', source_line, False) == expected, label
                strikes += 1
            if group in ('layer', 'soil'):
                continue
            tail = ' ' + dec(g[b'inflect'](enc(name), 2))
            assert tail.strip() != name, name
            if group == 'gem':
                for cut in ('square', 'round'):
                    action = f'Get large {cut} brilliant cut {raw}'
                    full = show('near_action', action, 90)
                    for width in (54, 55):
                        actual = show('near_action', action, width)
                        assert actual == show('fit_pickup', full, width), (action, actual)
                        assert '...' not in actual and len(actual) <= width and ' бр' in actual, actual
                        assert actual.startswith('Подобрать крупн') and ' огранки' in full, actual
                    marked = f'Get +large {cut} brilliant cut {raw}+ [12] (NE)'
                    short = show('near_action', marked, 54)
                    assert short.count('+') == 2 and short.endswith('+ [12] (СВ)'), (marked, short)
                    assert '...' not in short and len(short) <= 54, short
            for key, noun, acc, dat in [('deposit', 'залежи', 'залежи', 'залежам'), ('Cluster', 'друза', 'друзу', 'друзе')]:
                if group == 'mineral' and key == 'Cluster':
                    assert call('field_tile', f'{raw} Cluster') is None, raw
                    continue
                title = noun + tail
                for word in (f'{raw} {key}', f'{name} {key}', f'{raw} {noun}', f'{name} {noun}', title):
                    assert call('field_tile', word) == title, (word, title)
                assert call('field_event', f'You see the {raw} {key}.') == 'Вы видите ' + acc + tail + '.', raw
                assert show('near_action', f'Move to {name} {noun} (S)', 70) == 'Перейти к ' + dat + tail + ' (Юг)', raw
                count += 1
    assert count == 312 and strikes == 462
    print(count, 'deposits and crystal clusters, five forms each checked,', strikes, 'mining discoveries')


def graded_catalogue(g, call, show):
    """Keep the physical material on both sides of the directional suffix."""
    checked = 0
    for group in (b'gear_solid', b'gear_wood'):
        for material in sorted(g[b'd'][group]):
            for raw, noun, way, tail in [('Upward Stairway', 'лестница', 'up', ' вверх'),
                                         ('Downward Stairway', 'лестница', 'down', ' вниз'),
                                         ('Up/Down Stairway', 'лестница', 'both', ' вверх и вниз'),
                                         ('Upward Slope', 'подъём', 'up', ''),
                                         ('Downward Slope', 'спуск', 'down', '')]:
                key = dec(material) + ' ' + raw
                label = dec(g[b'material_name'](material, enc(noun), 2 if tail else 1))
                title = label + tail
                assert call('field_tile', key) == title == call('field_tile', title), (key, title)
                acc = dec(g[b'inflect'](enc(label), 4))
                dat = dec(g[b'inflect'](enc(label), 3))
                assert dat != label and (not tail or acc != label), (key, dat, acc)
                assert call('field_event', f'You see the {key}.') == 'Вы видите ' + acc + tail + '.', key
                assert show('near_action', f'Move to {key} (E)', 90) == 'Перейти к ' + dat + tail + ' (Восток)', key
                loc = dec(g[b'inflect'](enc(label), 6))
                assert {'лестница': 'лестнице', 'спуск': 'спуске', 'подъём': 'подъёме'}[noun] in loc.split(), key
                at = loc + (', ведущей' + tail if tail else '')
                assert call('field_event', f'You are standing on the {key}.') == 'Вы стоите на ' + at + '.', key
                route = dat.replace('спуску', 'склону').replace('подъёму', 'склону')
                for move, verb in [('up', 'поднимаетесь'), ('down', 'спускаетесь')]:
                    expected = f'Вы {verb} по {route}.' if way in ('both', move) else None
                    assert call('field_event', f'You climb {move} the {key}.') == expected, (key, expected)
                checked += 1
            for state, noun, loc in [('wet', 'ramp', 'пандусе'), ('warm', 'stairway', 'лестнице')]:
                key = f'{state} {dec(material)} {noun}'
                title = call('field_tile', key)
                at = dec(g[b'inflect'](enc(title), 6))
                assert loc in at.split() and at.startswith(('мокром ', 'тёплой ')), (key, at)
                assert call('field_event', f'You are standing on the {key}.') == 'Вы стоите на ' + at + '.', key
                dat = dec(g[b'inflect'](enc(title), 3))
                assert call('field_event', f'You go down the {key}.') == 'Вы спускаетесь по ' + dat + '.', key
    assert checked >= 2095, checked
    print(checked, 'directional stairways and slopes checked')


def material_catalogue(g, call, check_bare):
    """Compare map labels with the agreed material in the item lexicon."""
    count = 0
    for group in (b'gear_solid', b'gear_wood'):
        for material in sorted(g[b'd'][group]):
            for kind, body, gender in [('floor', 'пол', 1), ('wall', 'стена', 2), ('ramp', 'пандус', 1),
                                      ('pillar', 'колонна', 2), ('pebbles', 'камешки', 4)]:
                src = dec(material) + ' ' + kind
                label = dec(g[b'material_name'](material, enc(body), gender))
                assert call('field_tile', src) == label == call('field_tile', label), (src, label)
                adj = {1: 'заснеженный', 2: 'заснеженная', 4: 'заснеженные'}[gender]
                assert call('field_tile', 'snow-covered ' + src) == adj + ' ' + label, src
                acc = dec(g[b'inflect'](enc(label), 4))
                dat = dec(g[b'inflect'](enc(label), 3))
                assert dat != label and (gender != 2 or acc != label), (src, acc, dat)
                if kind == 'floor':
                    assert call('field_event', 'You walk across the ' + src + '.') == 'Вы идёте по ' + dat + '.', src
                message, expected = 'You see the ' + src + '.', 'Вы видите ' + acc + '.'
                assert call('field_event', message) == expected == call('translate_report', message), src
                check_bare(message, expected)
                count += 1
    assert count >= 2095, count
    print(count, 'material and terrain combinations checked')


def plant_catalogue(names, g, call, show, check_bare):
    """Verify coverage against 53.18 plant definitions, independent of the wood list."""
    aliases = {'PEBBLE PLANTS': 'pebble plant', 'WORMY TENDRILS': 'wormy tendril',
               'EYEBALL': 'staring eyeball', 'BUBBLE BULBS': 'bubble bulb', 'FLOOR FUNGI': 'floor fungus',
               'BAMBOO, ARROW': 'arrow bamboo', 'BAMBOO, GOLDEN': 'golden bamboo', 'BAMBOO, HEDGE': 'hedge bamboo'}
    raw_trees, grasses, crops = set(), {}, {}
    for path in (BUILD / 'data/vanilla/vanilla_plants/objects').glob('*.txt'):
        for plant in read(path).split('[PLANT:')[1:]:
            key = plant.split(']', 1)[0]
            tag = '[NAME:' if '[NAME:' in plant else '[ALL_NAMES:'
            label = plant.split(tag, 1)[1].split(']', 1)[0]
            if '[TREE:' in plant:
                raw_trees.add(label)
            elif '[GRASS]' in plant:
                grasses[aliases.get(key, key.lower())] = label
            else:
                crops[key.lower().replace('_', ' ')] = label
    assert len(raw_trees) >= 72 and raw_trees <= names, (len(raw_trees), raw_trees - names)
    assert len(grasses) >= 41, len(grasses)
    for key, name in grasses.items():
        assert call('field_tile', key) == name == call('field_tile', name), (key, name)
        for prefix in ('', 'sparse ', 'dense dead ', 'snow-covered ', 'trampled ', 'snow-covered trampled '):
            source = prefix + key
            label = call('field_tile', source)
            assert label and label == call('field_tile', prefix + name) == call('field_tile', label), (source, label)
            sight = 'You see ' + source + '.'
            expected = call('field_event', sight)
            assert expected and expected.startswith('Вы видите ') and call('translate_report', sight) == expected
            if prefix == 'trampled ':
                check_bare(sight, expected)
            walk = call('field_event', 'You walk through the ' + source + '.')
            assert walk and walk.startswith('Вы идёте по ') and walk.endswith('.'), (source, walk)
            action = show('near_action', 'Move to ' + source + ' (E)', 88)
            assert action == 'Перейти к ' + walk[len('Вы идёте по '):-1] + ' (Восток)', (source, action)
    print(len(grasses), 'ground covers, 6 forms each checked')
    assert len(crops) >= 112, len(crops)
    count = 0
    for key, label in crops.items():
        # A bare лук can mean a bow. Only take an onion when its type is explicit.
        assert call('field_tile', label) == (None if label == 'лук' else label), (key, label)
        for suffix in (' plant', ' plants', ' vine', ' vines', ' bush', ' bushes'):
            name = key + suffix
            plant = g[b'natural_item'](enc(name))
            if not plant:
                continue
            tile = call('field_tile', name)
            assert tile and (tile == dec(plant[0]) or tile.startswith(('куст ', 'кусты '))), (name, tile)
            acc = dec(g[b'inflect'](enc(tile), 4))
            dat = dec(g[b'inflect'](enc(tile), 3))
            action = show('near_action', 'Move to ' + name + ' (E)', 64)
            assert action == 'Перейти к ' + dat + ' (Восток)', (name, action)
            source, expected = 'You see the ' + name + '.', 'Вы видите ' + acc + '.'
            assert call('field_event', source) == expected == call('translate_report', source), name
            check_bare(source, expected)
            count += 1
    assert count >= 116, count
    print(len(crops), 'other plants,', count, 'explicit plant, bush and vine names checked')


def tree_catalogue(trees, g, call, show, check_bare):
    count = 0
    for raw in sorted(trees):
        singular = call('field_tile', raw)
        species = raw.removesuffix(' tree')
        genitive = dec(g[b'inflect'](enc(singular), 2))
        check_bare('You see ' + species + ' саженец.', 'Вы видите саженец ' + genitive + '.')
        for adj in ('young ', 'dead ', 'dry '):
            tree = adj + raw
            for key in (tree, tree + 's', 'the branch of the ' + tree,
                        adj + species + ' sapling', 'snow-covered ' + tree):
                label = call('field_tile', key)
                assert label and call('field_tile', label) == label, (key, label)
                dat = dec(g[b'inflect'](enc(label), 3))
                acc = dec(g[b'inflect'](enc(label), 4))
                move = show('near_action', 'Move to ' + key + ' (S)', 100)
                assert move == 'Перейти к ' + dat + ' (Юг)', (key, move)
                sight = 'You see ' + key + '.'
                assert call('field_event', sight) == show('announcement', sight, False) == 'Вы видите ' + acc + '.'
                count += 1
            assert call('field_event', 'You climb up the ' + tree + '.')
            assert call('field_event', 'You walk through the ' + tree + 's.')
    print(count, 'tree, sapling and branch combinations checked')


def group_catalogue(g, call, show, check_bare):
    # Compare gate, display forms and cases against the actual name file,
    # including young animals. Invariant singular/plural names stay with
    # the original singular path unless their number can be established.
    entries = read(BUILD/'df-ru/adaptation/names-en.tsv').split('\n')
    group_name = g[b'encounters'][b'group_name']
    # The historic names file calls both elk and moose «лось». Only these
    # English plural slots unambiguously identify ELK, GIANT_ELK or ELK_MAN.
    elk = {'elk men': 'люди-вапити', 'elk women': 'женщины-вапити',
           'elk fawns': 'оленята вапити', 'giant elk fawns': 'оленята гигантского вапити'}
    for raw in ('the wolf', 'wolf 3', 'the wolves 2', 'a wolves', 'The Wolves of Dusk',
                'the wolves (Urist)', 'The oak trees', 'deer', 'The goblin 1', '+weapons+', 'They'):
        assert group_name(enc(raw)) is None, raw
    groups = {}
    for entry in entries:
        if '\t' not in entry:
            continue
        key, noun = entry.rstrip('\r').split('\t', 1)
        noun = elk.get(key, noun)
        cloud = call('field_event', 'The ' + key + ' are caught in a cloud of dust!')
        if not cloud:
            continue
        assert cloud == noun.capitalize() + ' попадают в облако пыли!', (key, cloud)
        assert not g[b'd'][b'stain_species'][enc(key)] and call('field_tile', key) is None, key
        cases = g[b'cases'][enc(noun)]
        if cases:
            gen = dec(cases[2])
            assert gen == dec(cases[4]) and gen != noun, key
        else:
            assert key in ('raven hatchlings', 'giant raven hatchlings'), key
            gen = noun.replace('детёныши ', 'детёнышей ')
        for label in (key, noun):
            assert group_name(enc('The ' + label)) == group_name(enc(label)) == enc(noun), label
            seen = 'You see the ' + label + ' to the northwest.'
            expected = 'Вы видите ' + gen + ' на северо-западе.'
            assert call('field_event', seen) == show('announcement', seen, False) == expected, label
            trace = 'You see fresh ' + label + ' tracks in the mud.'
            assert call('field_event', trace) == 'Вы видите в грязи свежие следы ' + gen + '.', label
        check_bare('You see the ' + key + '.', 'Вы видите ' + gen + '.')
        groups[key] = noun
    assert len(groups) >= 1565 and len(set(groups.values())) >= 1558
    assert elk.items() <= groups.items()
    assert groups['moose men'] == 'люди-лоси' and groups['moose women'] == 'женщины-лоси'
    print(len(groups), 'plural species labels with separate actor and track forms checked')


def catalogue(g, call, show, check_bare):
    """Compare the same subject in a bare sighting and with a bearing."""
    animals = {dec(k) for k in g[b'd'][b'stain_species']}
    shrubs = {dec(k) for k, unit in g[b'd'][b'natural_unit'].items() if unit == enc('куст') and k.endswith(b' bush')}
    woods = {dec(k) for k in g[b'd'][b'gear_wood'] if not k.endswith(b' wood')}
    labels = {w if w.endswith(' tree') else w + ' tree' for w in woods} | {'abaca tree', 'banana tree', 'saguaro'}
    trees = {key for key in labels if call('field_tile', key)}
    names = {call('field_tile', key) for key in trees}
    plant_catalogue(names, g, call, show, check_bare)
    tree_catalogue(trees, g, call, show, check_bare)
    assert len(animals) >= 1762 and len(trees) >= 72 and len(shrubs) >= 4
    for key in sorted(animals | trees | shrubs):
        simple = f'You see the {key}.'
        expected = call('field_event', simple)
        assert expected and expected.startswith('Вы видите ') and expected.endswith('.'), (key, expected)
        assert not any(c.isascii() and c.isalpha() for c in expected), (key, expected)
        assert call('translate_report', simple) == expected, key
        check_bare(simple, expected)
        for src, ru in [(f'You see the {key} to the west.', expected[:-1] + ' на западе.'),
                        (f'You see the {key} in the snow.', expected.replace('Вы видите ', 'Вы видите на снегу '))]:
            assert call('field_event', src) == ru, (src, ru)
            assert show('announcement', src, False) == ru, (src, ru)
        if key in animals:
            for prefix in ('', 'young ', 'dead ', 'dry ', 'trampled ', 'snow-covered '):
                assert call('field_tile', prefix + key) is None, (prefix, key)
            trace = f'You see fresh {key} tracks in the mud.'
            ru = call('field_event', trace)
            assert ru and ru.startswith('Вы видите в грязи свежие следы '), (key, ru)
            assert show('announcement', trace, False) == ru, (trace, ru)
        else:
            covered = f'You see the snow-covered {key}.'
            ru = call('field_event', covered)
            assert ru and show('announcement', covered, False) == ru, (covered, ru)
            plural = key + ('s' if key in trees else 'es')
            group = call('field_tile', plural)
            assert group and group != call('field_tile', key) and call('field_tile', group) == group, (key, group)
            seen = 'Вы видите ' + group + '.'
            assert call('field_event', 'You see the ' + plural + '.') == seen, (plural, seen)
            check_bare('You see the ' + plural + '.', seen)
            assert call('field_tile', 'snow-covered ' + plural) == 'заснеженные ' + group, (plural, group)
            walk = call('field_event', 'You walk through the ' + plural + '.')
            if key in trees:
                instrumental = dec(g[b'inflect'](enc(group), 5))
                assert instrumental != group and walk == 'Вы идёте между ' + instrumental + '.', (plural, walk)
            else:
                assert walk == 'Вы пробираетесь сквозь ' + group + '.', (plural, walk)
    print(len(animals), 'species,', len(trees), 'trees,', len(shrubs), 'berry bushes checked')


# Synthetic combinations after complete substitution of native fragments.
CURRENT_PHASES = {
    'Почти полная луна бледнеет за облаками.': 'Луна перед полнолунием бледно светит сквозь облака.',
    'Луна после полнолуния прямо над вами.': 'Луна после полнолуния прямо над вами.',
}


def recorded_native(pairs):
    """Keep the original input and output of the two frozen 1.1.4 captures."""
    earlier = {
        'Почти полная луна бледнеет за облаками.': 'Растущая луна бледно светит сквозь облака.',
        'Луна после полнолуния прямо над вами.': 'Убывающая луна прямо над вами.',
    }
    return {key: earlier.get(key, value) for raw, value in pairs
            for key in ['Луна после полнолуния прямо над вами.' if raw == 'Убывающая луна прямо над вами.' else raw]}


# First 17 samples of native114. The release checker also imports this
# exact sequence to compare each parent record to the injected sample.
NATIVE_OBSERVATIONS = [
    ('Полная луна садится на западе едва заметна за облаками.',
     'Полная луна заходит на западе и едва видна за облаками.'),
    ('Убывающий серп луны встает на востоке.', 'Серп убывающей луны восходит на востоке.'),
    ('Новолунье прямо над вами.', 'Луна в фазе новолуния прямо над вами.'),
    ('Почти полная луна бледнеет за облаками.', 'Луна перед полнолунием бледно светит сквозь облака.'),
    ('Убывающая луна прямо над вами.', 'Луна после полнолуния прямо над вами.'),
    ('Растущий полумесяц встает на востоке.', 'Луна в первой четверти восходит на востоке.'),
    ('Убывающий полумесяц встает на востоке.', 'Луна в последней четверти восходит на востоке.'),
    ('Растущий серп луны встает на востоке.', 'Серп растущей луны восходит на востоке.'),
    ('Вы обнаружили ловушка прямо под вами.', 'Вы обнаружили ловушку прямо под собой.'),
    ('Вы нашли колонию муравьи.', 'Вы нашли колонию муравьёв.'),
    ('Вам нужно отойти от воды, прежде чем вы сможете путешествие.',
     'Чтобы отправиться в путь, отойдите от воды.'),
    ('Вам нужно спуститься с горы, прежде чем вы сможете путешествие.',
     'Чтобы отправиться в путь, спуститесь с гор.'),
    ('Здесь слишком опасно, чтобы путешествие.', 'Здесь слишком опасно, чтобы отправиться в путь.'),
    ('Под чужими взглядами вы не можете отдых.', 'Под чужими взглядами вы не можете отдохнуть.'),
    ('Снег падает с неба.', 'С неба идёт снег.'),
    ('Идёт дождь кровь.', 'Идёт кровавый дождь.'),
    ('Идёт снег пепел.', 'С неба сыплются хлопья пепла.'),
]

# These are synthetic inputs. They are not in the native114 captures.
NATIVE_TRACKS = [
    ('Слабый левый ступня отпечаток на снег здесь.', 'Здесь на снегу едва заметный отпечаток левой ступни.'),
    ('Глубокий копыто отпечаток на глина здесь.', 'Здесь на глине глубокий отпечаток копыта.'),
    ('Левый сапог отпечаток на грязь здесь.', 'Здесь в грязи отпечаток левого сапога.'),
    ('Вы видите свежий след на снег.', 'Вы видите на снегу свежий след.'),
    ('Вы видите свежие волк следы на снег.', 'Вы видите на снегу свежие следы волка.'),
    ('Вы видите едва заметные следы в грязь.', 'Вы видите в грязи едва заметные следы.'),
    ('Вы видите волк на север.', 'Вы видите волка на севере.'),
]


NATIVE_SITES = [
    ('Вы обнаружили Подземная крепость.', 'Вы обнаружили подземную крепость.'),
    ('Вы обнаружили «Тихая Река», деревня.', 'Вы обнаружили деревню «Тихая Река».'),
    ('Вы обнаружили «Шрам-Прерия», деревня.', 'Вы обнаружили деревню «Шрам-Прерия».'),
    ('Вы обнаружили «Ясень», Темная башня.', 'Вы обнаружили тёмную башню «Ясень».'),
    ('Вы обнаружили «Север», Шпиль подземного мира.', 'Вы обнаружили шпиль преисподней «Север».'),
    ('Вы обнаружили «Река», Святыня.', 'Вы обнаружили святилище «Река».'),
    ('Вы видите знак "Лавка вязаной одежды".', 'Вы видите вывеску «Лавка тканой одежды».'),
    ('Вы видите вывеска «Лавка ткани».', 'Вы видите вывеску «Лавка ткани».'),
    ('Вы видите Вход в крепость на севере.', 'Вы видите вход в крепость на севере.'),
    ('Вы видите Дом на дереве.', 'Вы видите дом на дереве.'),
]


NATIVE_LANDMARKS = [
    ('Вы видите Облако из ясень.', 'Вы видите облако пепла.'),
    ('Вы видите Морская пена.', 'Вы видите морскую пену.'),
    ('Следы: волк левый лапа след/С', 'Следы: отпечаток левой лапы волка/С'),
    ('Следы: левый сапог отпечаток/СЗ', 'Следы: отпечаток левого сапога/СЗ'),
    ('Вы видите Непригодный Ледяная лестница вниз.', 'Вы видите непригодную ледяную лестницу вниз.'),
    ('Вы видите Аметист Друза.', 'Вы видите друзу аметиста.'),
    ('Вы обнаружили Аметист Друза прямо под вами.', 'Вы обнаружили друзу аметиста прямо под собой.'),
    ('Вы обнаружили Яма снизу и к Север.', 'Вы обнаружили яму ниже и к северу от вас.'),
    ('Вы видите волк на Север и лиса на Восток.', 'Вы видите волка на севере и лису на востоке.'),
    ('Вы видите дуб на Юг и ледяная стена на СЗ.', 'Вы видите дуб на юге и ледяную стену на северо-западе.'),
    ('Вы видите волк в Пресная река умеренного пояса.', 'Вы видите в пресной реке умеренного пояса волка.'),
    ('Вы видите свежие волк следы на Под снегом — мост.', 'Вы видите на заснеженном мосту свежие следы волка.'),
    ('Вы видите волк в Под снегом — лес.', 'Вы видите в заснеженном лесу волка.'),
    ('Вы видите волк на дуб лестница вверх.', 'Вы видите на лестнице из дуба, ведущей вверх, волка.'),
    ('Вы видите следы на Под снегом — тропа.', 'Вы видите на заснеженной тропе следы.'),
    ('Вы видите следы на ледяная лестница вниз.', 'Вы видите на ледяной лестнице, ведущей вниз, следы.'),
    ('Вы видите волк в Тропический хвойный лес.', 'Вы видите в тропическом хвойном лесу волка.'),
    ('Вы обнаружили самородный алюминий залежи прямо под вами.',
     'Вы обнаружили залежи самородного алюминия прямо под собой.'),
    ('Вы видите собака в Мутный пруд.', 'Вы видите в мутном пруду собаку.'),
]


NATIVE_JOURNEY = [
    ('Вы обнаружили Магмовое озеро прямо под вами.', 'Вы обнаружили озеро магмы прямо под собой.'),
    ('Вы обнаружили Бездонная яма снизу и к СЗ.', 'Вы обнаружили бездонную яму ниже и к северо-западу от вас.'),
    ('Вы видите Подземная река на ЮЗ.', 'Вы видите подземную реку на юго-западе.'),
    ('Вы видите Глубокая яма и Проход вниз.', 'Вы видите глубокую яму и проход вниз.'),
    ('Вы видите Слабый аквифер на Север.', 'Вы видите слабый аквифер на севере.'),
    ('Вы нашли самородная медь!', 'Вы нашли самородную медь!'),
    ('Вы нашли красная шпинель!  Слава шахтёрам!', 'Вы нашли красную шпинель! Слава шахтёрам!'),
    ('2 дней пути на СЗ.', '2 дня пути на северо-запад.'),
    ('21 дней пути на ЮВ.', '21 день пути на юго-восток.'),
    ('112 дней пути на ССЗ.', '112 дней пути на северо-северо-запад.'),
]


def integration(lua, g, handlers, call, show):
    """Compare all complete observations with the independent item path."""
    mismatches = []
    preview = preview_factory(lua)
    checked = 0

    def check_bare(src, expected):
        nonlocal checked
        if '--handoff' in sys.argv or '--native' in sys.argv:
            checked += 1
            value = show('announcement', src, False)
            if expected != value:
                mismatches.append(('announcement', src, value, expected))
                return
            for kind in (b'upper', b'journal'):
                data = preview(enc(src), 10000 + checked)
                handlers[b'previews'](data, kind)
                assert data[0][b'parent'][b'text'] == enc(src)
                assert data[0][b'parent'][b'id'] == 10000 + checked
                if dec(data[0][b'str']) != expected:
                    mismatches.append((dec(kind), src, dec(data[0][b'str']), expected))
                    return

    catalogue(g, call, show, check_bare)
    group_catalogue(g, call, show, check_bare)
    material_catalogue(g, call, check_bare)
    mineral_catalogue(g, call, show)
    graded_catalogue(g, call, show)
    for src, expected in [
            ('You see tracks.', 'Вы видите следы.'),
            ('You see an apple tree.', 'Вы видите яблоню.'),
            ('You see a blueberry bush.', 'Вы видите куст голубики.'),
            ('Вы слышите, как помол.', 'Вы слышите скрежет.'),
            ('Вы слышите, как Музыка и Пение на Юг.', 'Вы слышите музыку и пение на юге.'),
            ('Вы слышите, как Громкий скрежет и Шумное движение с СЗ.',
             'С северо-запада доносятся громкий скрежет и громкий топот.'),
            ('Вы слышите, как Пение на Восток и Музыка на Север.',
             'Вы слышите пение на востоке и музыку на севере.'),
            ('Вы чувствуете запах дым.', 'Вы чувствуете запах дыма.'),
            ('Ясень падает с неба.', 'С неба сыплется пепел.'),
            ('Путь через вода', 'Путь через воду'),
            ('Вы не можете отдых потому что вы тонете.', 'Вы тонете и не можете отдохнуть.')]:
        assert call('field_event', src) == expected, (src, expected)
        check_bare(src, expected)
    if '--native' in sys.argv or '--handoff' in sys.argv:
        native_ground(check_bare, call, show)
        legacy_camp(check_bare, call, show)
        tracking_sections(check_bare, call, show)
        for src, expected in NATIVE_OBSERVATIONS + NATIVE_TRACKS + NATIVE_SITES + NATIVE_LANDMARKS + NATIVE_JOURNEY:
            assert g[b'field_native_lead'](enc(src)), src
            assert call('field_event', src) == expected, (src, expected, call('field_event', src))
            assert call('translate_report', src) == expected, src
            check_bare(src, expected)
            assert show('announcement', expected, False) == expected, expected
        for src in ('Лунная песня', 'Полная банка воды.', 'Вы видите ловушку.', 'Вам нужно починить меч.',
                    'Вы видите снег.', 'Вы видите следы волка на снегу.', 'Вы видите волка на севере.',
                    'На снегу виден отпечаток железной печати здесь.',
                    'Снег покрывает землю.', 'Урист: Полная луна садится.'):
            assert not g[b'field_native_lead'](enc(src)), src
    if checked:
        print(checked, 'shared observations checked,', len(mismatches), 'mismatches')
    for kind, src, actual, expected in mismatches:
        print(kind, src, '=>', actual, 'expected', expected)
    assert not mismatches, f'{len(mismatches)} announcements need a shared handler update'


def replay_reports(lua, handlers, reports):
    """A second display of a translated event must leave its wording intact."""
    make = preview_factory(lua)
    for ident, (src, expected) in enumerate(reports.items(), 114000):
        for kind in (b'upper', b'journal'):
            for text in (src, expected):
                item = make(enc(text), ident)
                handlers[b'previews'](item, kind)
                assert item[0][b'parent'][b'text'] == enc(text) and item[0][b'parent'][b'id'] == ident
                visible = dec(item[0][b'str'])
                assert visible == expected, (kind, text, visible, expected)
    print(len(reports), 'source and translated reports replayed in both views, parent text and ID intact')


def check():
    lua, g, h, show = initial()

    reports, events = {}, set()

    def call(method, source):
        result = g[enc(method)](enc(source))
        return dec(result) if isinstance(result, bytes) else result

    def report(source, expected):
        reports[source] = expected
        got = call('translate_report', source)
        assert got == expected, ('translate_report', source, expected, got)
        for compact in (False, True):
            got = show('announcement', source, compact)
            assert got == expected, (source, expected, got)

    def event(source, expected):
        events.add(source)
        got = call('field_event', source)
        assert got == expected, ('field_event', source, expected, got)
        report(source, expected)

    wind_events(event, call)
    sky_positions(event, call)
    native_sky(event, call)
    daylight_and_rain(event, call)
    clouds_and_cold(report)
    weather_speech(show)
    if '--outside' in sys.argv:
        outside_speech(lua, h, show)
    if '--headings' in sys.argv:
        native_headings(call, show)
    strange_weather(event, report, call)
    cloud_reports(event, report, call)
    directions_and_sounds(event, report, call)
    heard_motion(event, call)
    distant_bearings(event, call, show)
    track_reports(event, report, call)
    track_surfaces(event, call)
    observations(event, call, show)
    terrain(event, call, show)
    map_features(event, call, show)
    compact_grades(event, call, show)
    graded_materials(event, call, show)
    slopes_and_stairs(event, call, show)
    building_surfaces(event, call, show)
    surface_modifiers(event, call, show)
    rail_links(event, call, show)
    world_routes(event, call, show)
    odours(event, call)
    wounds(show)
    spoor(event, call)
    camping(event, report, call, show)
    travel_restrictions(event, call)
    crossings(event, call, show)
    standing_places(event, call, show)
    winter_ground(event, call, show)
    tree_parts(event, call, show)
    tree_groups(event, call, show)
    tree_ages(event, call, show)
    grass_cover(event, call, show)
    collected_plants(event, call, show)
    growing_plants(event, call, show)
    searching(event, report, call, show)
    discovered_sites(event, call, show)
    shop_signs(event, call, show)
    named_sites(event, call, show)
    airborne_effects(event, call, show)
    remembered_tiles(event, call, show)
    heard_actions(event, call, show)
    audible_clues(event, call, show)
    track_labels(event, call, show)
    combat_wounds(event, call, show)
    injury_panels(lua, h)
    grade_positions(event, call, show)
    winter_paths(event, call, show)
    mineral_discoveries(event, call, show)
    water_landmarks(event, call, show)
    gemstone_pickups(event, call, show)
    pickup_marks(event, call, show)
    mixed_sights(event, call, show)
    tracking_sections(event, call, show)
    tracks_of(event, call, show)
    separate_sights(event, call, show)
    mining_results(event, call, show)
    underground_features(event, call, show)
    grouped_sounds(event, call, show)
    wading(event, call, show)
    injury_phrases(event, call, show)
    travel_distances(event, call, show)
    animal_groups(event, call, show)
    action_limits(event, call, show)
    terrain_grip(event, call, show)
    legacy_camp(event, call, show)
    local_weather(event, call, show)
    native_ground(event, call, show)
    surface_layers(event, call, show)
    liquid_depth(event, call, show)
    journal(lua, h)
    action_menu(lua, h)
    story_rows(lua, h)
    print('P3-01..08,', len(events), 'field events,', len(reports), 'distinct reports, both action menus OK')
    if '--handoff' in sys.argv:
        replay_reports(lua, h, reports)
    if '--archive' in sys.argv:
        archive(lua, h, show)
    if '--theatre' in sys.argv:
        recorded_stories(lua, h)
    if '--guidance' in sys.argv:
        journey_guidance(dict(rows('exe_dict', BUILD)))
        print('21 merged hints, named destinations and seven conditions OK')
    if '--omens' in sys.argv:
        travel_omens(lua, h, show)
    if '--chosen' in sys.argv:
        chosen_story(lua, h, show)
        for layer in ('exe_dict', 'dictionary'):
            chosen_guidance(dict(rows(layer, BUILD)))
        print('14 quest fragments, three names and needs in both UI tables OK')
    if '--fragments' in sys.argv:
        native_weather_fragments(show, dict(rows('exe_dict', BUILD)))
    if '--catalogue' in sys.argv or '--handoff' in sys.argv or '--native' in sys.argv:
        integration(lua, g, h, call, show)


if __name__ == '__main__':
    check()

"""Stockpile type panel, fortStockNames[Wide], CURRENT[:BASELINE]."""
import sys
from common import W, enc, dec, read
from screens import verify_overlay
from test_grammar import lua_init

# Names in the test plan, C++ flags and the form after "Склад".
CATEGORIES = {
    'Ammo': ('ammo', 'боеприпасов'), 'Animals': ('animals', 'животных'),
    'Armor': ('armor', 'одежды и доспехов'), 'Bars': ('bars_blocks', 'слитков и блоков'),
    'Cloth': ('cloth', 'нитей и тканей'), 'Coins': ('coins', 'монет'),
    'Corpses': ('corpses', 'трупов'), 'Food': ('food', 'еды'),
    'Furn': ('furniture', 'мебели'), 'Gems': ('gems', 'самоцветов'),
    'Goods': ('finished_goods', 'готовых товаров'), 'Leather': ('leather', 'кожи'),
    'Refuse': ('refuse', 'мусора'), 'Sheet': ('sheet', 'бумаги и пергамента'),
    'Stone': ('stone', 'камня'), 'Weapons': ('weapons', 'оружия'),
    'Wood': ('wood', 'древесины'),
}


def check_name():
    lua, _, _, tr = lua_init()
    b, settings, flags = lua.table(), lua.table(), lua.table()
    b[b'settings'], settings[b'flags'] = settings, flags
    b[b'stockpile_number'] = 27
    render = tr[b'pile_name']
    for flag, what in CATEGORIES.values():
        flags[flag.encode()] = True
        b[b'name'] = b''
        original = enc('Gem Склад #27')
        assert dec(render(b, original)) == 'Склад '+what+' № 27'
        assert render(b, enc('Склад #2')) is None
        b[b'name'] = original
        assert render(b, original) is None
        flags[flag.encode()] = False
    b[b'name'] = b''
    flags[b'food'] = flags[b'wood'] = True
    assert dec(render(b, enc('Склад #27'))) == 'Склад № 27'
    assert render(b, enc('Личный склад')) is None


def check_trial(arg):
    name, _, old = arg.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    folder = W/'screens'/name
    before = W/'screens'/old if old else None
    for root in [folder, before] if before else [folder]:
        verify_overlay(root)
        status = read(root/'status.txt')
        assert status.rstrip().endswith('test finished') and 'ERROR' not in status
    if before:
        for stem in ['plan', 'buildings', 'curPile', 'pileCat', 'links', 'flagsAll', 'flagsBoth']:
            assert read(folder/(stem+'.txt')) == read(before/(stem+'.txt')), stem
    found = {}
    for key, (flag, what) in CATEGORIES.items():
        spec = 'flags'+key+'.txt'
        flags = read(folder/spec)
        if before:
            assert flags == read(before/spec), key
        assert [row for row in flags.splitlines() if row.endswith('true')] == [flag+'\ttrue']
        lines = read(folder/('pile'+key+'.txt')).splitlines()
        assert lines[0].endswith('dwarfmode/Stockpile/Some/Default')
        label = lines[7].strip()
        if name in ('fortStockN3', 'fortStockWideN3'):
            what = {'Armor': 'доспехов', 'Cloth': 'тканей', 'Sheet': 'листов'}.get(key, what)
        assert label == 'Склад '+what+' № 1', (key, label)
        assert lines[21][10:18] == 'Слитки и' and lines[22][10:15] == 'блоки'
        assert lines[33][10:17] == 'Готовые' and lines[34][10:16] == 'товары'
        found[flag] = label
    for stem in ('pileAll', 'clickedAll', 'clear', 'pileTypes'):
        lines = read(folder/(stem+'.txt')).splitlines()
        assert lines[7].strip() == 'Склад № 1', stem
        assert ('У склада пока нет типа.' in lines[41]) == (stem in ('clear', 'pileTypes'))
    print(name, len(found), 'categories, all, clear and stockpile flags OK')
    return found


if __name__ == '__main__':
    check_name()
    results = [check_trial(a) for a in sys.argv[1:]]
    assert results and all(r == results[0] for r in results[1:])

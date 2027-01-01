"""Replay Adventure actions with material labels from recorded equipment lists."""
import sys

from common import dec, enc
from test_114_language import events
from test_adventure_text import initial


def catalogue(render):
    """Compare each complete label with its control without the material."""
    from evidence import Evidence
    from test_adv_ui_gear import data, read_pages

    recording = Evidence('playGearFull110OW')
    offers = data(recording)
    labels = read_pages(recording, offers)
    assert not recording.errors, recording.errors[:3]
    assert len(labels) == 10359
    # Omit mass nouns, individual named instruments, their separately
    # tested parts and groups that cannot be split into singular items.
    skip = {'CLOTH', 'DRINK', 'INSTRUMENT', 'THREAD', 'POWDER_MISC', 'SHEET'}
    sets = {'доспехи', 'гамаши', 'штаны', 'порты', 'валики для свитка'}
    samples = set()
    for (group, index), (label, _) in labels.items():
        if offers[group][index][3] in skip or ' для «' in label:
            continue
        head, _, material = label.partition(' из ')
        if material and head not in sets:
            samples.add((head, material))
    assert len(samples) == 5721, len(samples)
    controls = {}
    for head, material in sorted(samples):
        for prefix in ('You take one of my ', 'You take both of your ', 'You take 5 '):
            if (prefix, head) not in controls:
                plain = render('inventory_report', prefix + head + '.')
                assert plain and plain.startswith('Вы берёте '), (prefix, head, plain)
                controls[prefix, head] = plain
            expected = controls[prefix, head][:-1] + ' из ' + material + '.'
            source = prefix + head + ' из ' + material + '.'
            actual = render('inventory_report', source)
            assert actual == expected, (source, expected, actual)
            again = render('inventory_report', actual)
            assert again in (None, actual), (source, actual, again)
    print(len(samples), 'material labels, three quantities each, second pass stable')


def material_descriptions(render):
    examples = {
        'The handle is made from elk leather.': 'Ручка сделана из кожи вапити.',
        'The handle is made from giant moose hoof.': 'Ручка сделана из копыта гигантского лося.',
        'The handle is made from goat horn and silver.': 'Ручка сделана из рога козы и серебра.',
        'The handle is made from gold.': 'Ручка сделана из золота.',
        'Ручка сделана из сталь.': 'Ручка сделана из стали.',
        'Ручка сделана из коза рог.': 'Ручка сделана из рога козы.',
        'Ручка сделана из кожи лося и кости козы.': 'Ручка сделана из кожи лося и кости козы.',
        'Валки сделаны из кожи лося.': 'Стержни сделаны из кожи лося.',
        'Валки сделаны из кожи лося и silver.': 'Стержни сделаны из кожи лося и серебра.',
        'This is a bucket. The handle is made from goat horn.': 'Это ведро. Ручка сделана из рога козы.',
        'This is a dagger. The handle is made from copper.': 'Это кинжал. Рукоять сделана из меди.',
        'The handle is made from giant elk yarn.': 'Ручка сделана из пряжи из шерсти гигантского вапити.',
    }
    for source, expected in examples.items():
        actual = render('item_desc', source) or source
        assert actual == expected, (source, expected, actual)
        again = render('item_desc', actual) or actual
        assert again == expected, (source, expected, again)
    print(len(examples), 'translated handles and rollers, including mixed lists, second pass stable')


def tissue_matrix(grammar, render):
    # A Cartesian product tests the parser, not the availability of
    # each animal material in the game.
    species = sorted(dec(key) for key in grammar[b'd'][b'stain_species'])
    materials = ('leather', 'hide', 'wool', 'yarn', 'silk', 'bone', 'horn',
                 'hoof', 'tooth', 'shell', 'scale', 'ivory', 'tusk', 'pearl')
    assert len(species) == 1762

    def repeat(label):
        source = f'The handle is made from {label}.'
        first = render('item_desc', source)
        assert first and first.startswith('Ручка сделана из '), (source, first)
        again = render('item_desc', first) or first
        assert again == first, (source, first, again)

    for name in species:
        for material in materials:
            repeat(f'{name} {material}')
    print(len(species) * len(materials), 'synthetic material pairs stable on second pass')
    for catalogue, expected in [(b'gear_solid', 273), (b'gear_wood', 146)]:
        labels = sorted(dec(key) for key in grammar[b'd'][catalogue] if key.isascii())
        assert len(labels) == expected
        for label in labels:
            repeat(label)
        print(len(labels), catalogue.decode('ascii'), 'material names stable on second pass')


def check():
    _, grammar, _, render = initial()
    material_descriptions(render)
    events(render, {
        'You take one of my iron pikes.': 'Вы берёте одну из моих железных пик.',
        'She takes one of your iron pikes and puts it into her backpack.':
            'Она берёт одну из ваших железных пик и кладёт её в рюкзак.',
        'You take 5 iron pikes.': 'Вы берёте 5 железных пик.',
        'You take two of my scrolls and put them into your backpack.':
            'Вы берёте два из моих свитков и кладёте их в рюкзак.',
        'You take 5 scrolls.': 'Вы берёте 5 свитков.',
    })
    # Peaks outside item slots and pike as a fish have different readings.
    assert dec(grammar[b'inflect'](enc('горные пики'), 2)) == 'горных пиков'
    assert render('announcement', 'The pike bites you in the right hand!', False) == (
        'Щука кусает вас за правую кисть!')
    # Labels from playGearFull110OW. Only the item changes
    # number and case. The material keeps its existing genitive.
    events(render, {
        'You take one of my рюкзаки из кожи лисы.':
            'Вы берёте один из моих рюкзаков из кожи лисы.',
        'She takes one of your учебные мечи из древесины манго and puts it into her backpack.':
            'Она берёт один из ваших учебных мечей из древесины манго и кладёт его в рюкзак.',
        'You take one of her перчатки из кожи койота and put it on.':
            'Вы берёте одну из её перчаток из кожи койота и надеваете её.',
        'You take both of your кольца из розового золота.':
            'Вы берёте оба своих кольца из розового золота.',
        'You take both of your длинные юбки из кожи лисы.':
            'Вы берёте обе свои длинные юбки из кожи лисы.',
        'You take one of my +вёдра из древесины миндаля+.':
            'Вы берёте одно из моих +вёдер из древесины миндаля+.',
        'You take 2 учебные мечи из древесины манго.':
            'Вы берёте 2 учебных меча из древесины манго.',
        'You take 5 свитки из волокон льна.': 'Вы берёте 5 свитков из волокон льна.',
        'You take 21 шапки из шерсти овцы.': 'Вы берёте 21 шапку из шерсти овцы.',
        'You take 12 кольца из хрусталя.': 'Вы берёте 12 колец из хрусталя.',
        'You take 2 сапоги из кожи вапити.': 'Вы берёте 2 сапога из кожи вапити.',
        'You take 5 шлемы из кожи чернопёрой рифовой акулы.':
            'Вы берёте 5 шлемов из кожи чернопёрой рифовой акулы.',
        'You take 2 серьги из янтаря.': 'Вы берёте 2 серьги из янтаря.',
        'You take 5 амулеты из глинистого сланца.': 'Вы берёте 5 амулетов из глинистого сланца.',
        'You take 5 брёвна из рёбер сагуаро.': 'Вы берёте 5 брёвен из рёбер сагуаро.',
    })
    for raw in ('кольца из Северной крепости', 'кольца из коллекции Уриста',
                'реликвии из кожи лисы', 'кольца из кожи лисы и мечи', 'амулеты из unknown'):
        assert not grammar[b'stack_item'](enc(raw), b'1'), raw
    if '--archive' in sys.argv:
        catalogue(render)
    if '--materials' in sys.argv:
        tissue_matrix(grammar, render)


if __name__ == '__main__':
    check()

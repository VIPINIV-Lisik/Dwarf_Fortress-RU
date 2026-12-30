"""Scenario 13. Plan and verify Legends links without launching the game."""
import argparse
from itertools import groupby
import json
import re
from typing import NamedTuple

from common import W, digest, read
from hd_capture import PROFILES
from leg_corpus import Page
from screens import menu_save, verify_finished, verify_overlay


class Story(NamedTuple):
    world: str
    source: str
    translated: str
    records: str
    position: int
    artifact: int
    maker: int
    holder: int
    clicks: tuple


STORIES = {
    'old': Story('План Чуда', 'tryWorldBook3', 'legUIMerge110B3', 'legUIMerge110B3',
                 0, 30, 901, 1750, (8, 20, 12)),
    'new': Story('Планета Знамений', 'menuSmall1', 'legUIMovFSw', 'legUIRelicS1',
                 2, 37, 759, 132, (9, 18, 11)),
}
OLD_ELK_TEXT = {
    'legends.lua': '03206b4e7b9df610fcbcfb7169bd90409a19b2dbff88babd19428e313aafef45',
    'narrative.lua': '025e94a61ca429bb405efff2c34a85564c13884aa0f54efd281e21d571f94f9d',
}
OLD_IMAGE_SCRIPT = '23cf4fdee20ce1684e46de04598ff266ab0a9e0ee0b60a1a3ee8fe1bf897c5a2'
IMAGES = {
    'old': (2, 119, 88, 'Моном Резохватова', 'Моном Резохватову', 'Ущелье Материков.'),
    'new': (3, 140, 93, 'Стакуд Кругокрышев', 'Стакуда Кругокрышева', 'Залах Песка.'),
}


def steps(story):
    # Page index, link id and word-slot index are three different quantities.
    return [('card', 3, story.position), ('maker', 1, story.maker),
            ('returned', 3, story.position), ('holder', 1, story.holder)]


def plan(case, profile):
    """Return world number, commands and optional generated save for hd_capture.execute."""
    story = STORIES[case]
    _, _, width, height, _, _ = PROFILES[profile]
    dx, dy = (width - 192) // 2, height - 67
    generated = menu_save('gameWorld50C') if case == 'new' else None
    world = int(generated.name.removeprefix('region')) if generated else 20832
    commands = [
        'wait 32', 'snap title', f'click {89 + dx} {36 + dy}', 'wait 24', 'snap worlds',
        f'picklocal region{world}', 'until choose_game_type 800', 'wait 215', 'snap mode',
        f'click {94 + dx} 29', 'until legends/Default 900', 'wait 64',
        f'savecheck region{world}', 'snap homeL', 'legart artRows', 'tab 0', 'wait 16',
        f'click {71 + dx} {24 + dy}', 'wait 36', 'snap listL3', 'legpos 3 0',
        f'click 9 {13 + 3 * story.position}', 'wait 18',
    ]
    for i, (name, mode, pos) in enumerate(steps(story)):
        if i:
            commands.extend([f'legfollow {story.clicks[i-1]}', 'wait 18'])
        commands.extend([f'legend {name} {mode} {pos}', f'snap {name}Grid'])
    return world, commands + ['quit'], generated


# Real event ids, source fragments and zero-based paragraphs for the two saves.
# The two biographies describe the same gift from different perspectives.
EVENTS = {
    'old': [
        (7116, 'ARTIFACT_CREATED', dict(year=41, creator_hfid=901, site=26),
         'was created in', 'создала артефакт', dict(card=3, maker=8)),
        (7117, 'ARTIFACT_CLAIM_FORMED', dict(year=41, histfig=901, claim_type=1),
         'was made a family heirloom by', 'семейной реликвией', dict(card=4, maker=9)),
        (8776, 'ITEM_STOLEN', dict(year=46, seconds=193200, histfig=1750, site=26, theft_method=2),
         'was looted from', 'захватило как добычу', dict(card=6, holder=8)),
        (8777, 'ARTIFACT_CLAIM_FORMED', dict(year=46, seconds=193200, histfig=1750, claim_type=2),
         'was claimed by', 'заявило права', dict(card=7, holder=9)),
    ],
    'new': [
        (5494, 'ARTIFACT_CREATED', dict(year=33, creator_hfid=759, site=31),
         'was created in', 'создала артефакт', dict(card=4, maker=7)),
        (5495, 'ARTIFACT_GIVEN', dict(year=33, giver_hf=759, receiver_hf=132, receiver_entity=92),
         'was offered to', 'предложила артефакт', dict(card=5, maker=8, holder=30)),
        (5497, 'ARTIFACT_STORED', dict(year=33, histfig=132, site=31),
         'was stored in', 'оставила на хранение', dict(card=7, holder=31)),
    ],
}


def links(paragraph):
    return [tuple(map(int, key)) for key, _ in groupby(paragraph.bag, key=lambda row: row[5:8])
            if key[0] != '-1']


def click_points(story, pages):
    targets = [(0, story.maker), (2, story.artifact), (0, story.holder)]
    for (name, _, _), index, pair in zip(steps(story)[:3], story.clicks, targets, strict=True):
        hits = [w for p in pages[name].paras for w in p.bag if int(w[5]) == index and len(w[8]) > 1]
        assert hits and all(tuple(map(int, w[6:8])) == pair for w in hits), (name, index, pair)
        word = hits[0]
        assert int(word[1]) < 50, (name, index, 'link outside legfollow range')
        yield name, (index, *pair, int(word[0]) + 3, int(word[1]) + 9, word[8])


def archive(case):
    story = STORIES[case]
    root = W / 'screens'
    records = {}
    for line in read(root / story.records / 'relicevents.txt').splitlines():
        if line.startswith('event\t'):
            _, kind, key, fields = line.split('\t', 3)
            records[int(key)] = kind, dict(field.split('=', 1) for field in fields.split(';') if '=' in field)

    def pages(folder):
        return {name: Page(root / folder / f'lex{mode}p{pos}.txt') for name, mode, pos in steps(story)}

    source, expected = pages(story.source), pages(story.translated)
    index, actor, org, person, _, _ = IMAGES[case]
    original, local = source['card'].paras[index], expected['card'].paras[index]
    assert f'appointment of the дварф {person} to the position of ' in original.text and original.text.endswith(' in 1.')
    assert links(original) == links(local)
    assert [row[1:] for row in links(local)] == [(0, actor)] * 3 + [(6, org)]
    assert f'На нём {person}, дварф и другие дварфы.' in local.text and 'как в 1 году' in local.text
    if case == 'old':
        inlays = [row.split('\t') for row in read(root / story.records / 'inlays.txt').splitlines()]
        hoof, = [r for r in inlays if r[:6] == ['im', '0', '30', '0', '0', 'ART_IMAGE']]
        assert hoof[7] == 'CREATURE_MAT:ELK:HOOF'
        assert expected['card'].paras[2].text.count('из копыта лося.') == 1
    for key, kind, fields, english, russian, paragraphs in EVENTS[case]:
        actual_kind, values = records[key]
        assert kind == actual_kind and int(values['id']) == key
        artifact = {'ARTIFACT_CREATED': 'artifact_id', 'ITEM_STOLEN': 'item'}.get(kind, 'artifact')
        assert int(values[artifact]) == story.artifact
        assert all(int(values[k]) == v for k, v in fields.items()), (key, values)
        for name, at in paragraphs.items():
            original, local = source[name].paras[at], expected[name].paras[at]
            assert english in original.text and russian in local.text, (case, key, name, at)
            assert ('2', str(story.artifact)) in local.links and original.links == local.links
            assert str(fields['year']) in original.text and str(fields['year']) in local.text
            # DF's passive English sentence lists the recipient before the giver.
            if kind == 'ARTIFACT_GIVEN':
                assert [v[2] for v in links(original) if v[1] == 0] == [story.holder, story.maker]
                assert [v[2] for v in links(local) if v[1] == 0] == [story.maker, story.holder]
            else:
                actor = fields.get('histfig', fields.get('creator_hfid'))
                assert [v[2] for v in links(local) if v[1] == 0] == [actor]
    assert len(list(click_points(story, expected))) == 3
    print(case, 'source events:', len(EVENTS[case]), 'artifact:', story.artifact, 'figures:', story.maker, story.holder)
    return expected


def check(case, profile, tag):
    """Verify one completed game capture. Archive checks alone cannot prove clicks."""
    assert tag.isalnum()
    story, expected = STORIES[case], archive(case)
    x, y, width, height, tw, th = PROFILES[profile]
    world, _, generated = plan(case, profile)
    folder = W / 'screens' / tag
    verify_finished(folder)
    verify_overlay(folder)
    log = read(folder / 'stdout.log')
    assert re.findall('New window size: ([0-9]+x[0-9]+)', log)[-1] == f'{x}x{y}'
    assert re.findall('Resizing font to ([0-9]+x[0-9]+)', log)[-1] == f'{tw}x{th}'
    meta = json.loads((folder / 'profile.json').read_text('utf8'))
    assert meta['trial'] == tag and meta['pixels'] == [x, y] and meta['grid'] == [width, height]
    assert meta['world'] == (generated.name if generated else world) and meta['verified_files'] > 0
    assert meta['plan_sha256'] == digest(folder / 'plan.txt')
    status = read(folder / 'status.txt')
    assert f'selected local region{world} ' in status and f'verified region{world} year ' in status
    header = f'{width} x {height}  legends/'
    home = read(folder / 'homeL.txt')
    assert home.startswith(header) and 'историю мира ' + story.world + '.' in home
    assert read(folder / 'listL3.txt').startswith(header + 'Артефакты')
    items = [line.split('\t') for line in read(folder / 'artRows.txt').splitlines()]
    item, = [line for line in items if line[:2] == ['3', str(story.position)]]
    assert list(map(int, item[2:4])) == [story.artifact, story.artifact], item
    assert item[7] == {'old': 'INORGANIC:BISMUTH_BRONZE', 'new': 'INORGANIC:COPPER'}[case]
    visits = read(folder / 'pages.txt').splitlines()
    pages, grids = {}, {}
    for row, (name, mode, pos) in zip(visits, steps(story), strict=True):
        key, given_mode, given_pos, actual_mode, actual_pos, slots, title = row.split('\t', 6)
        assert key == name and list(map(int, (given_mode, given_pos, actual_mode, actual_pos))) == [mode, pos] * 2
        page = pages[name] = Page(folder / (name + '.txt'))
        assert page.title == title == expected[name].title and page.slots == int(slots), (tag, name, title)
        focus, *grid = read(folder / (name + 'Grid.txt')).split('\n')
        assert focus == header + title and any(title in line for line in grid), (tag, name, focus)
        grids[name] = grid
        flow = int(re.search(rf'leg {name} \d+ width (\d+)', status)[1])
        assert 0 < flow <= width - 2
        if mode == 3:
            # Both selected cards fit on screen. Check every rendered word
            # on first visit and after returning from the creator's biography.
            for i, paragraph in enumerate(page.paras):
                for word in paragraph.bag:
                    col, line, text = int(word[0]) + 2, int(word[1]) + 9, word[8]
                    assert 0 <= line < height and 2 <= col and col + len(text) <= flow + 2
                    assert grid[line][col:col+len(text)] == text, (tag, name, i, col, line, text)
        for *_, paragraphs in EVENTS[case]:
            section = 'card' if name == 'returned' else name
            if section not in paragraphs:
                continue
            at = paragraphs[section]
            actual, baseline = page.paras[at], expected[section].paras[at]
            assert actual.text == baseline.text and links(actual) == links(baseline), (tag, name, at, actual.text)
            assert all(int(w[0]) + len(w[8]) <= flow for w in actual.bag), (tag, name, at, flow)
    assert read(folder / 'card.txt') == read(folder / 'returned.txt'), tag
    index, _, _, person, accusative, org = IMAGES[case]
    previous, inlay = expected['card'].paras[index], pages['card'].paras[index]
    wanted = previous.text
    if case == 'old':
        legacy = all(meta['scripts'][name] == sha for name, sha in OLD_ELK_TEXT.items())
        if not legacy:
            wanted = wanted.replace('из копыта лося.', 'из копыта вапити.')
        print(tag, 'historical ELK wording before correction' if legacy else 'ELK hoof correctly named вапити')
    historical = meta['scripts']['annals.lua'] == OLD_IMAGE_SCRIPT
    if not historical:
        wanted = wanted.replace(f'На нём {person}, дварф', f'На нём дварф {person}').replace('как в 1 году', 'как в 1-м году')
    assert inlay.text == wanted and links(inlay) == links(previous), (tag, inlay.text)
    labels = [' '.join(w[8] for w in words if w[8])
              for key, words in groupby(inlay.bag, key=lambda row: row[5:8]) if key[0] != '-1']
    first = person + ', дварф' if historical else 'дварф ' + person
    assert labels == [first, accusative, 'дварф ' + person, org], (tag, labels)
    print(tag, 'historical image wording' if historical else 'corrected image and date with all four link labels')
    followed = read(folder / 'followed.txt').splitlines()
    for row, (name, expected_hit) in zip(followed, click_points(story, pages), strict=True):
        *values, word = row.split('\t', 5)
        hit = (*map(int, values), word)
        assert hit == expected_hit, (tag, name, hit, expected_hit)
        _, _, _, col, line, _ = hit
        assert 0 < col < width and 0 <= line < height
        assert grids[name][line][col-1:col-1+len(word)] == word, (tag, name, hit)
    print(tag, f'{x}x{y}', 'three verified Legends links and two biographies')


def same_build(case, full, quad):
    """Old captures include only script hashes. Compare all recorded hashes."""
    folders = [W / 'screens' / tag for tag in (full, quad)]
    first, second = [json.loads((d / 'profile.json').read_text('utf8')) for d in folders]
    for key in ('scripts', 'test_sha256', 'verified_files', 'world'):
        assert first[key] == second[key], (case, key)
    for key in ('build_sha256', 'package_sha256'):
        if key in first or key in second:
            assert first[key] == second[key] and re.fullmatch('[a-f0-9]{64}', first[key]), (case, key)
    return folders


def compare(case, full, quad):
    """Compare every paragraph independently of where it wraps."""
    folders = same_build(case, full, quad)
    count = 0
    for name in ('card', 'maker', 'holder'):
        a, b = [Page(d / (name + '.txt')) for d in folders]
        assert a.title == b.title
        for i, (left, right) in enumerate(zip(a.paras, b.paras, strict=True)):
            assert left.text == right.text and links(left) == links(right), (case, name, i)
            count += 1
    print(case, 'matching paragraphs with link targets across both resolutions:', count)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', action='store_true', help='verify both sets of source records only')
    parser.add_argument('captures', nargs='*', metavar='old:F:tag')
    args = parser.parse_args()
    if not args.archive and not args.captures:
        parser.error('specify --archive or completed captures such as old:F:tag and new:Q:tag')
    if args.archive:
        for key in STORIES:
            archive(key)
    trials = {}
    for capture in args.captures:
        key, profile, tag = capture.split(':')
        check(key, profile, tag)
        trials.setdefault(key, {})[profile] = tag
    for key, pair in trials.items():
        if set(pair) == {'F', 'Q'}:
            compare(key, pair['F'], pair['Q'])

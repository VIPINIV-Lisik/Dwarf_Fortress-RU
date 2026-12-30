"""Test exit buttons in the settings and Legends against their native bounds."""
import json
import sys

from common import W, enc, read
from hd_capture import PROFILES, instructions, verify_profile
from test_grammar import lua_init
from test_hd_labels import grid, check_row


def plan(case, profile):
    if case == 'legendexit':
        from hd_scenarios import legends
        world, steps = legends(profile)
        stop = steps.index('legend destination')+1
        w = PROFILES[profile][2]
        return world, steps[:stop]+[f'click {w-6} 2', 'wait 64', 'snap done', 'quit'], None
    assert case == 'settings'
    world, steps = instructions('Key', profile == 'Q')
    assert steps.pop() == 'quit'
    for tab, col in [('messages', 42), ('audio', 13), ('game', 22), ('videoAgain', 5)]:
        steps.extend([f'click {col} 1', 'wait 26', 'snap '+tab])
    w = PROFILES[profile][2]
    return world, steps + [f'click {w-8} 3', 'wait 28', 'snap done', 'quit'], None


def replay():
    lua, _, _, handlers = lua_init()
    options = handlers[b'options_settings']
    for profile, (_, _, w, h, _, _) in PROFILES.items():
        base = W/'screens'/('hdPixels1'+profile)
        for name, mode in [('video', 0), ('key', 3)]:
            snapshot = read(base/f'{name}.txt').splitlines()[1:]
            original = [enc(row.ljust(w)) for row in snapshot]
            assert original[3][w-12:w-4] == enc('  Готово')
            for muted in (False, True):
                actual = original.copy()
                if muted:
                    actual[2] = b' '*w
                before = actual.copy()
                def text(x, y, n):
                    return actual[y][x:x+n]
                def paint(x, y, old, new, *style):
                    assert text(x,y,len(old)) == old
                    if y == 3:
                        assert style == (w-10, 3) and not muted
                    actual[y] = actual[y][:x] + new.ljust(len(old)) + actual[y][x+max(len(old),len(new)):]
                state = lua.table()
                state[b'current_mode'] = mode
                state[b'keybinding_selected_category'] = 0
                options(state, w, h, text, paint)
                after = actual.copy()
                options(state, w, h, text, paint)
                assert after == actual
                if not muted:
                    before[3] = before[3][:w-12] + enc(' Готово ') + before[3][w-4:]
                assert actual == before, (profile, name, actual[3][-13:], before[3][-13:])
    print('Four native settings headers, missing headers and second render verified')
    for profile, (_, _, w, h, _, _) in PROFILES.items():
        for prefix, names in (('hdNativeLeg1', ('homeL',)), ('liveLegends1', ('bio','city'))):
            for name in names:
                frame = W/'screens'/(prefix+profile)/f'{name}.txt'
                row = enc(read(frame).splitlines()[3].ljust(w))
                assert row[w-10:w-2] == enc('  Готово')
                for muted in (False, True):
                    actual = row if not muted else b' '*15 + row[15:]
                    before = actual
                    def text(x, y, n):
                        assert y == 2 and 0 <= x <= x+n <= w
                        return actual[x:x+n]
                    def paint(x, y, old, new, *style):
                        nonlocal actual
                        assert text(x,y,len(old)) == old and not muted
                        assert style == (w-8, 2)
                        actual = actual[:x] + new.ljust(len(old)) + actual[x+max(len(old),len(new)):]
                    for _ in range(2):
                        handlers[b'legend_header'](w,h,text,paint)
                        expected = before if muted else before[:w-10]+enc(' Готово ')+before[w-2:]
                        assert actual == expected
    print('Six native Legends headers, missing export buttons and second render verified')


def legend_check(folder, profile):
    _, _, w, h, _, _ = PROFILES[profile]
    native = W/'screens'/('hdNativeLeg1'+profile)
    border = grid(native/'homeLEdge.txt', w,h)[2][w-10:w-2]
    assert border[0] != border[-1] and len(set(border[1:-1])) == 1
    for page in ('homeL','bio','city'):
        header, *lines = read(folder/f'{page}.txt').splitlines()
        assert '  legends/' in header and lines[2].startswith('    Экспорт XML')
        lines = [row.ljust(w) for row in lines]
        frame = lines, grid(folder/f'{page}Edge.txt',w,h), grid(folder/f'{page}Paint.txt',w,h)
        assert lines[2][w-10:w-2] == ' Готово ' and frame[1][2][w-10:w-2] == border
        check_row(frame, 2, w-9, 'Готово', None, 7)
    after = read(folder/'done.txt').splitlines()[0]
    assert '  legends/' not in after, after
    print(folder.name, 'Legends start, biography and location exit button verified', after)


def check(case, profile, tag):
    assert case in ('settings', 'legendexit') and tag.endswith(profile)
    _, _, w, h, _, _ = PROFILES[profile]
    folder = W/'screens'/tag
    verify_profile(folder, profile)
    meta = json.loads((folder/'profile.json').read_text('utf8'))
    if case == 'legendexit':
        assert meta['world'] == 20832 and meta['verified_files'] > 0
        legend_check(folder, profile)
        return meta['build_sha256'], meta['test_sha256']
    assert meta['world'] == 0
    native = W/'screens'/('hdPixels1'+profile)
    border = grid(native/'videoEdge.txt', w, h)[3][w-12:w-4]
    assert border[0] != border[-1] and len(set(border[1:-1])) == 1
    for page in ('video', 'key', 'messages', 'audio', 'game', 'videoAgain'):
        header, *lines = read(folder/f'{page}.txt').splitlines()
        assert header.endswith('title/Settings'), (page, header)
        lines = [r.ljust(w) for r in lines]
        tiles = grid(folder/f'{page}Edge.txt', w, h)
        glyphs = grid(folder/f'{page}Paint.txt', w, h)
        assert lines[3][w-12:w-4] == ' Готово ', (tag, page, lines[3])
        assert tiles[3][w-12:w-4] == border, (tag, page, tiles[3][-12:])
        check_row((lines, tiles, glyphs), 3, w-11, 'Готово', None, 7)
    assert read(folder/'done.txt').splitlines()[0].endswith('title/Default')
    print(tag, 'six views, native background and click-to-close confirmed')
    return meta['build_sha256'], meta['test_sha256']


if __name__ == '__main__':
    replay()
    for full, quad in zip(sys.argv[1::2], sys.argv[2::2], strict=True):
        case = 'legendexit' if full.startswith('liveLegendexit') else 'settings'
        assert check(case, 'F', full) == check(case, 'Q', quad)

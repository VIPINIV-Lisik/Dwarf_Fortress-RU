"""Reproduce the two native, unnamed people observed under the Look cursor."""
from common import W, enc, read
from hd_capture import PROFILES, verify_profile
from test_grammar import lua_init


CASES = (
    ('liveOutside1F', 'aimed', 'A greasy-волосы прядильщик', 'Прядильщик с сальными волосами'),
    ('liveOutside1Q', 'options', 'A fuse-lobed-уши глазуровщик', 'Глазуровщик с приросшими мочками ушей'),
)


def replay(entries=()):
    lua, _, _, functions = lua_init()
    render = functions[b'look_people']
    assert render is not None, 'Look has no localization for unnamed people'
    lua.execute(b'dfhack={gui={matchFocusString=function(key,scr) return key==scr end}}')
    for tag, frame, native, expected in CASES:
        folder = W/'screens'/tag
        verify_profile(folder, tag[-1])
        _, _, w, h, _, _ = PROFILES[tag[-1]]
        first, *rows = read(folder/(frame+'.txt')).splitlines()
        focus = first.split('  ',1)[1]
        x = w-96
        assert rows[4][x:] == native and rows[5][x:] == 'Вы' and rows[6][x:] == 'песок'
        original = [enc(row.ljust(w)) for row in rows]
        def verify(screen, line, expected_line, *, prompt=True):
            data = original.copy()
            data[4] = data[4][:x] + enc(line).ljust(w-x)
            if not prompt:
                data[h-8] = b' '*w
            wanted = data.copy()
            wanted[4] = data[4][:x] + enc(expected_line).ljust(w-x)
            def text(col, row, n):
                assert 0 <= row < h and 0 <= col and col+n <= w
                return data[row][col:col+n]
            def paint(col, row, old, new):
                assert row == 4 and col == x and text(col,row,len(old)) == old
                end = col+max(len(old),len(new))
                assert end <= w-2
                data[row] = data[row][:col] + new.ljust(len(old)) + data[row][end:]
            for attempt in range(2):
                render(enc(screen), w, h, text, paint)
                assert data == wanted, (tag, line, attempt, data[4][x:])
        verify(focus, native, expected)
        for line, label in entries:
            verify(focus, line, label)
        verify('dungeonmode/Announcements', native, native)
        verify('dungeonmode/Default', native, native)
        verify(focus, native, native, prompt=False)
        for keep in (native+' Урист', 'A Greasy Stone', '«'+native+'»', native+' встаёт.',
                     '  '+native, 'Вы', 'песок', 'A strange new plant', expected):
            verify(focus, keep, keep)
    print('Look captions at both widths, second render, player names, other screens and terrain preserved')


if __name__ == '__main__':
    replay()

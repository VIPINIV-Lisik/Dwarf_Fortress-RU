"""Replay the caption measurements from five window sizes on the built translation."""
from common import BUILD, W, dec, enc, rows
from test_grammar import lua_init


def records(name):
    path = W / 'testplans' / (name + '115.tsv')
    return [line.split('\t') for line in path.read_text('utf8').splitlines()[1:]]


def check():
    lua, _, _, tr = lua_init()
    lua.execute(b"""
        dfhack={gui={matchFocusString=function(key,scr)
            for part in scr:gmatch('[^|]+') do
                if part==key or part:sub(1,#key+1)==key..'/' then return true end
            end
            return false
        end}}
        df={global={plotinfo={hauling={routes={}}}}}
    """)
    stop = lua.eval(b'{hauling_stop_conditions={open=true,route_id=1},help={open=false}}')
    plate = lua.eval(b'{plate_info={flags={track=true}}}')
    cases = {int(n): (key, old, new) for n, _, key, old, new in records('labels')}
    assert set(cases) == set(range(1, 31))
    exe, ui = (dict(rows(name, BUILD)) for name in ('exe_dict', 'dictionary'))
    menu = {old: new for context, old, new in rows('short_ui', BUILD) if context == '3EB773'}
    assert any('«Машины/жидкости»' in s for s in exe.values())
    checked = set()
    for num, size, width, height, focus, row, start, left, right, trial in records('positions'):
        n, w, h, y, x, low, high = map(int, (num, width, height, row, start, left, right))
        key, old, expected = cases[n]
        caption = exe[key]
        if key in ui:
            assert ui[key] == caption, key
        if n in (20, 21):
            caption = menu.get(caption, caption)
        if n == 29:
            caption += '190'
        if n == 25 and w == 128:
            expected = 'Достаточно одного.'
        if n in (4, 5, 16, 17, 18, 19, 22, 25, 27):
            if n != 25:
                assert caption == old, (n, 'shared key', caption)
            original = enc(caption).ljust(w - x).rjust(w)
            lines = {y: original}
            tab = n in (16, 17, 18, 19)
            if tab:
                lines[y + 1] = original

            def text(col, at, length):
                return lines[at][col:col + length] if at in lines else b' ' * length

            def paint(col, at, before, value, *style):
                assert at in lines and text(col, at, len(before)) == before
                if tab:
                    assert style == (None, None, b'top' if at == y else b'bottom')
                line = lines[at]
                value = value.ljust(len(before))
                lines[at] = line[:col] + value + line[col + len(value):]

            tr[b'compact_labels'](b'dwarfmode/Default', w, h, text, paint)
            assert all(line == original for line in lines.values())
            if n == 27:
                tr[b'plate_labels'](plate, None, w, h, text, paint)
            elif n == 25:
                tr[b'haul_draw'](stop, enc(focus), w, h, text, paint)
            else:
                tr[b'compact_labels'](enc(focus), w, h, text, paint)
            line = lines[y]
            if tab:
                assert line == lines[y + 1], (n, size, 'tab halves differ')
            if n == 22:
                lines[y] = original
                tr[b'compact_labels'](b'dwarfmode/ViewSheets/UNIT/Labor', w, h, text, paint)
                assert lines[y] == line, (n, size, 'idle header differs')
            caption = dec(line).strip()
            pos = len(line) - len(line.lstrip())
            assert pos == int(trial), (n, size, pos, trial)
        else:
            # Native buttons can center the new text differently. Use the
            # measured trial origin for those and the fixed origin otherwise.
            pos = int(trial) if trial != '-' else x
            if n == 29:
                pos = x + len(caption) - len(caption.lstrip())
                caption = caption.lstrip()
        assert caption == expected, (n, size, caption, expected)
        assert low <= pos <= pos + len(caption) - 1 <= high < w, (n, size, pos, low, high)
        checked.add((n, size))
    assert len(checked) == 150
    print('30 captions across five recorded layouts OK')


if __name__ == '__main__':
    check()

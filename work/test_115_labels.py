"""Replay the caption measurements from five window sizes on the built translation."""

import os

from common import BUILD, W, dec, enc, rows
from test_grammar import lua_init


def records(name):
    path = W / 'testplans' / (name + '115.tsv')
    return [line.split('\t') for line in path.read_text('utf8').splitlines()[1:]]


def check_tab_paint(lua):
    if os.getenv('DF_RU_TEST_BUILT_LUA') == '1':
        source = (BUILD / 'hack/scripts/ru-view.lua').read_bytes()
    else:
        source = enc((W / 'adaptation/ru-view.lua').read_text('utf8'))
    start = source.index(b'local function paint(')
    end = source.index(b'\nend', start) + len(b'\nend')
    # A shorter caption must leave the panel, button edges and adjacent
    # switches intact, including under the spaces that erase the old suffix.
    lua.execute(b"""
        local cells, base, popup = {}, {}, {}
        local gps={dimx=192, dimy=67, screentexpos_lower=base, screentexpos_top_lower=popup}
        local df={global={gps=gps}}
        local screen = {
            readTile=function(x,y) return {fg=7, bg=0, tile=y*100+x} end,
            paintTile=function(p,x,y,ch)
                assert(p.tile==y*100+x and p.write_to_lower)
                assert(y==15 or y==16, 'tile without half flags hides the foreground character')
                assert(p.top_of_text==(y==15) and p.bottom_of_text==(y==16))
                cells[y]=(cells[y] or '')..string.char(ch)
            end,
            paintString=function(p,x,y,value)
                assert(p.keep_lower and not p.tile and not p.write_to_lower)
                -- On this game build plain glyphs reset their lower tile even
                -- when keep_lower is set. Include the cells under the padding.
                local background=gps.top_in_use and popup or base
                for i=0,#value-1 do background[(x+i)*gps.dimy+y]=899 end
                cells[y]=value
            end,
        }
    """ + source[start:end] + b"""
        paint(20,15,'abcdefgh','short',nil,nil,'top')
        paint(20,16,'abcdefgh','short',nil,nil,'bottom')
        assert(cells[15]=='short   ' and cells[16]==cells[15])
        paint(38,11,'abcdef',' OK')
        for x=38,43 do assert(base[x*67+11]==1100+x, 'lost button edge') end
        gps.top_in_use=true
        paint(120,14,'abcdefghi','short.')
        for x=120,128 do assert(popup[x*67+14]==1400+x, 'lost switch') end
        assert(not popup[119*67+14] and not popup[129*67+14] and not base[120*67+14])
        assert(cells[11]==' OK   ' and cells[14]=='short.   ')
    """)


def check():
    lua, _, _, tr = lua_init()
    check_tab_paint(lua)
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

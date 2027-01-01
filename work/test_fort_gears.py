"""Individual mechanism names in stocks, item sheets and installed components."""

import sys

from common import BUILD, W, dec, enc, read, rows
from screens import verify_finished, verify_overlay
from test_fort_levers import MECHANISM, records
from test_fort_materials import sheet
from test_fort_production import screen
from test_grammar import lua_init


def grammar(lua, g, handlers):
    draw = lua.eval(b"""function(g,raw,deco,old,cap,grade,count,kind)
        local olddf,oldhack=df,dfhack
        df={item_type={TRAPPARTS=67}}
        dfhack={items={getDescription=function(_,_,marks) return marks and deco or raw end}}
        local obj={getType=function() return kind end,getStackSize=function() return count end,
                   getQuality=function() return grade end}
        local result=old
        local function read(x,y,n)
            assert(x==55 and y==13 and n==cap)
            return (old..string.rep(' ',cap)):sub(1,cap)
        end
        local function paint(x,y,prior,value)
            assert(y==13 and (x==55 or x==56) and #value+x<=55+cap)
            assert(prior==old:sub(x-54))
            result=old:sub(1,x-55)..value
        end
        g.mechanism_row(obj,55,13,cap,read,paint)
        df,dfhack=olddf,oldhack
        return result
    end""")

    materials = {row[1] for row in rows('agree', BUILD) if row[0] == 'M'}
    assert len(materials) >= 700
    for material in sorted(materials):
        raw = enc(material+' механизмы')
        old, plural = g[b'item_name'](raw)
        one, singular = g[b'item_name'](enc(material+' механизм'))
        assert (plural, singular) == (4, 1) and one != old
        for current in (raw, old):
            assert draw(g, raw, raw, current, 54, 0, 1, 67) == one
        assert draw(g, raw, raw, old, 54, 0, 2, 67) == old
        assert draw(g, raw, raw, old, 54, 0, 1, 68) == old
        assert draw(g, raw, raw, old, len(one)-1, 0, 1, 67) == old
        assert draw(g, raw, b'*'+raw+b'*', b'*'+old+b'*', 54, 3, 1, 67) == b'*'+one+b'*'
        assert draw(g, raw, b'\x0f'+raw+b'\x0f', b' '+old, 54, 5, 1, 67) == b' '+one
        translated = handlers[b'item_desc'](b'These are '+raw+b'.')
        assert translated == enc('Это ')+one+b'.', (material, dec(translated or b''))
    raw = enc('гранит механизмы')
    for s in ('Гранитные механизмы [6]', 'мраморные механизмы', 'гранитные механизмы для моста',
              'гранитные механизмы [1]', 'подпись игрока', ''):
        assert draw(g, raw, raw, enc(s), 54, 0, 1, 67) == enc(s)
    print(len(materials), 'material labels, decoration, stack and bounds checks OK')


def cards(entry, handlers):
    name, _, old = entry.partition(':')
    assert name.isalnum() and (not old or old.isalnum())
    p = W/'screens'/name
    prev = W/'screens'/old if old else None
    width = int(read(p/'main.txt').split()[0])
    x = width//3+2
    assert width in (160, 192)
    for folder in ([p, prev] if prev else [p]):
        verify_finished(folder)
        verify_overlay(folder)
        assert 'no display match' not in read(folder/'status.txt')
        assert read(folder/'contents.txt') == read(folder/'after.txt')
        assert read(folder/'contentsItems.txt') == read(folder/'afterItems.txt')
    if prev:
        for key in ('plan', 'contents'):
            assert read(p/(key+'.txt')) == read(prev/(key+'.txt')), key
        # The furniture fixture includes a statue with a random subject.
        # Compare its ID and material, and all fields of the mechanisms.
        for key, column, keep in [('samples', 0, 5), ('contentsItems', 2, 4)]:
            def stable(folder):
                return [r[:keep] if r[column] == 'STATUE' else r for r in records(folder, key)]
            assert stable(p) == stable(prev), key
    group, = (r for r in records(p, 'contents') if r[2] == 'TRAPPARTS')
    assert group[3:] == ['6', '0']
    ids = [r[2] for r in records(p, 'samples') if r[0] == 'TRAPPARTS']
    assert len(ids) == len(set(ids)) == 6
    marks = [b'', b'-', b'+', b'*', b'\xf0', b'\x0f']
    quality = ['', ' хорошей работы', ' тонкой работы', ' превосходного качества',
               ' исключительного качества', ' мастерской работы. Создатель — Рисен Иденробер']
    for n in range(6):
        stem = f'Gear{n:02}'
        pick = screen(p, 'pick'+stem)
        assert pick[10][x-5:width-52].strip() == 'Гранитные механизмы [6]'
        data = records(p, 'data'+stem)
        assert len(data) == 6 and {r[1] for r in data} == set(ids)
        if prev:
            assert records(prev, 'data'+stem) == data
        for i, (index, iid, row, raw) in enumerate(data):
            grade = ids.index(iid)
            marker = marks[grade]
            assert int(index) == i and int(row) == 13+3*i
            assert enc(raw) == marker+enc('гранит механизмы')+marker
            visible = dec(marker) if grade != 5 else ''
            label = visible+MECHANISM+visible
            assert pick[int(row)][x:width-52].strip() == label, (stem, row, pick[int(row)])
            if grade == 5:
                assert pick[int(row)][x] == ' '
            if i == n:
                view, title, body = sheet(p, prev, stem, iid, handlers, width)
                assert title == label and body == 'Это '+MECHANISM+quality[grade]+'.', (title, body)
                if grade == 5:
                    assert view[6][width-91] == ' '
                if prev and grade > 0:
                    assert 'These are ' in read(prev/('view'+stem+'.txt'))
    print(name, width, 'six grade symbols, six cards and stable stock IDs OK')


if __name__ == '__main__':
    lua, _, g, t = lua_init()
    grammar(lua, g, t)
    for arg in sys.argv[1:]:
        cards(arg, t)

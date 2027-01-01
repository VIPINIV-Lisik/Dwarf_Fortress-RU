"""Exercise the bottom map bookmark when QHD gains a visible row."""

import sys

from common import W, dec, enc, read
from test_grammar import lua_init


def verify(labels, tag, w, h, count, live=False):
    head, *lines = read(W / 'screens' / tag / 'bookmarks.txt').splitlines()
    assert head == f'{w} x {h}  dwarfmode/Hotkey'
    assert len(lines) == h
    screen = [enc(row.ljust(w)) for row in lines]
    x = w - 78
    last = 15 + (count - 1) * 6
    before = screen[:]

    def text(col, y, length):
        return screen[y][col:col+length]

    def paint(col, y, old, new, *style):
        assert text(col, y, len(old)) == old
        value = new.ljust(len(old))
        screen[y] = screen[y][:col] + value + screen[y][col+len(value):]

    if not live:
        # A player can name a location after a shortcut. Only the generated
        # position and key rows underneath it should be translated.
        screen[last-3] = (b' '*x + enc('Hotkey: F12')).ljust(w)
        name = screen[last-3]
        screen[last-1] = (b' '*x + enc('Recenter to elevation -3, position 21, 37')).ljust(w)
        labels(w, h, text, paint)
        assert screen[last-3] == name
        assert dec(text(x, last-1, 43)).strip() == 'Высота -3, координаты 21, 37'
    for i in range(count):
        visible = dec(text(x, 15 + 6*i, 43)).strip()
        assert visible == f'Клавиша — F{i+1}', (tag, i+1, visible)
    assert screen[h-7:] == before[h-7:]
    checked = screen[:]
    labels(w, h, text, paint)
    assert screen == checked
    print(tag, count, 'map shortcuts OK')


if __name__ == '__main__':
    _, _, _, tr = lua_init()
    capture = tr[b'recenter_labels']
    assert len(sys.argv) in (1, 3)
    for i, (suffix, width, height, count) in enumerate([('F',192,67,7), ('Q',182,68,8)]):
        verify(capture, 'hdFort1'+suffix, width, height, count)
        if len(sys.argv) == 3:
            verify(capture, sys.argv[i+1], width, height, count, live=True)

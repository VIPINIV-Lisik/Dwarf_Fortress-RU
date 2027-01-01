"""Verify the creator at the two measured HD grid heights."""
import sys

from common import W, enc
from test_adv_ui_fate import check as fate
from test_grammar import lua_init
from test_hd_labels import PROFILES, read_frame


def difficulty():
    lua, _, _, tr = lua_init()
    probe = lua.eval(enc("""function(draw,w,h,x,y)
        df={viewscreen_setupadventurest={is_instance=function() return true end}}
        local scr={mode=0}
        local lines={'Сложность','влияет на','навыки и вещи','в начале игры.'}
        local function row(i)
            return string.rep(' ',x)..(lines[i] or '')..string.rep(' ',w)
        end
        local function text(col,line,n)
            return row(line-y+1):sub(col+1,col+n)
        end
        local function run(expected)
            local count=0
            draw(scr,w,h,text,function(col,line,old,value)
                assert(col==x and line==y+1)
                assert(old=='влияет на' and value=='влияет лишь на')
                count=count+1
            end)
            assert(count==expected,'unexpected difficulty edits at height '..h..': '..count)
        end
        run(1)
        for i,value in ipairs({'Сложность героя','влияет на имя','навыки и вещи!','в начале похода.'}) do
            local previous=lines[i]
            lines[i]=value
            run(0)
            lines[i]=previous
        end
        lines[2]='влияет лишь на'
        run(0)
        lines[2]='влияет на'
        scr.mode=5
        scr.active_sheet_index=-1
        run(0)
    end"""))
    for grid in ((192, 67, 112, 46), (182, 68, 107, 47)):
        probe(tr[b'creation_draw'], *grid)
    print('Difficulty wording and protected text passed at both heights')


def check(tag):
    """Check actual initial and selected species, control captions and sex tiles."""
    assert tag.isalnum() and tag[-1] in 'FQ'
    size = {'F': '1920×1080', 'Q': '2560×1440'}[tag[-1]]
    w, h, _ = PROFILES[size]
    def frame(name):
        return read_frame(W / 'screens' / tag, name, size, 'setupadventure')

    assert fate(tag)
    for name, species in (('race0', 'гоблина'), ('race1', 'дварфа')):
        lines, _, _ = frame(name)
        assert [lines[i].strip() for i in (13, 16, 19)] == ['Гоблин', 'Дварф', 'Человек']
        assert 'Выбрать ' + species in lines[h-3] and 'Назад к выбору сложности' in lines[h-3]
        assert any(warning in lines[h-2] for warning in ('Новые герои не сохранятся!', 'Все изменения пропадут!'))
    identity = None
    for name, action in [('hero', 'Принять биографию'), ('step1', 'Подтвердить выбор'),
                         ('sampleApp', 'Принять внешность'), ('sampleChar', 'Принять характер'),
                         ('pets1', 'Завершить подготовку')]:
        lines, _, paints = frame(name)
        assert lines[13].split() == ['Биография', 'Навыки', 'Внешность', 'Характер', 'Снаряжение', 'Животные']
        assert action in lines[h-3], (name, lines[h-3])
        assert lines[10][10:53].strip() and lines[10][54:60] == 'Дварф,'
        symbol = int(paints[10][61].split(',')[0])
        assert symbol in (11, 12)
        current = lines[10], lines[11], symbol
        if identity:
            assert current == identity, (name, identity, current)
        identity = current
    for row in range(17, h-7, 3):
        x = w//2 + 8
        label = lines[row][x:].split(',', 1)[0].rstrip()
        assert label and lines[row][x+len(label)] == ',', (row, label)
        assert int(paints[row][x+len(label)+2].split(',')[0]) in (11, 12), (row, label)
    print(tag, 'species, character tabs, names, controls, pet symbols passed')


if __name__ == '__main__':
    difficulty()
    for trial in sys.argv[1:]:
        check(trial)

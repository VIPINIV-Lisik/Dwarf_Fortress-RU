"""Stock rows, resource sheets, and generated uses in test fortress 91."""
import re
import sys
from collections import Counter

from common import W, dec, enc, read
from screens import verify_finished, verify_overlay
from test_fort_production import screen
from test_fort_stores import metadata
from test_grammar import lua_init
from test_music import corpus


def generated_uses(lua, grammar):
    draw = lua.eval(b"""function(g,code,job,shown,original,header)
        local stored=df
        local v={item_use={{value=original}}, item_use_reaction_index={0}}
        df={global={world={raws={reactions={reactions={[0]={code=code,name=job}, {}}}}}}}
        local result=shown
        local function read(x,y,count)
            assert(x==64)
            if y==19 then return header end
            -- A normal Lua array starts at 1. This row exercises the
            -- second display position, as on a sheet with two uses.
            if y==22 then return (shown..string.rep(' ',count)):sub(1,count) end
            return ''
        end
        local function paint(x,y,old,new)
            assert(x==64 and y==22 and old==shown and #new<=54)
            result=new
        end
        g.fort_uses(v,64,66,read,paint)
        df=stored
        return result
    end""")
    heading = enc('Применения:')
    counts = Counter()
    for world, kind, _, code, job, _, _ in corpus():
        if kind != 'r' or not re.match(r'^MAKE_ENT\d+ IN', code):
            continue
        counts[world] += 1
        raw = enc(job.capitalize())
        expected = grammar[b'music_job'](enc(job))
        assert expected and not re.search('[a-zA-Z]', dec(expected)) and len(expected) <= 54
        assert draw(grammar, enc(code), enc(job), raw, raw, heading) == expected
    for job, old, target in (
            ('make зулаш keyboard', 'Изготовить: клавиатура зулаш', 'Изготовить клавиатуру для «зулаш»'),
            ('make кабат sound-chest', 'Изготовить: резонатор кабат', 'Изготовить резонатор для «кабат»')):
        code = b'MAKE_ENT38 INK2_KEYBOARD' if 'keyboard' in job else b'MAKE_ENT38 INS1_BODY'
        raw = enc(job.capitalize())
        assert dec(draw(grammar, code, enc(job), enc(old), raw, heading)) == target
        for key, shown, actual, marker in ((b'OTHER', enc(old), raw, heading), (code, enc(old), b'', heading),
                                           (code, enc(old), raw, b''), (code, b'My label', raw, heading)):
            assert draw(grammar, key, enc(job), shown, actual, marker) == shown
    print(sum(counts.values()), 'native instrument jobs from', len(counts), 'saved catalogues OK')


def records(p, stem):
    return [s.split('\t') for s in read(p/(stem+'.txt')).split('\n') if s]


def audit(p, prev):
    for folder in (p, prev) if prev else (p,):
        verify_finished(folder)
        verify_overlay(folder)
        assert 'no display match' not in read(folder/'status.txt')
        for suffix in ('', 'Items'):
            assert records(folder, 'contents'+suffix) == records(folder, 'after'+suffix)
    if prev:
        for stem in ('plan', 'contents', 'contentsItems', 'samples'):
            assert records(p, stem) == records(prev, stem), stem
    return int(read(p/'main.txt').split()[0])


def sheet(p, prev, name, iid, handlers, width):
    assert (read(p/('view'+name+'.txt')).split('\n')[0]).endswith('dwarfmode/ViewSheets/ITEM')
    info = metadata(p, 'meta'+name)
    assert info['active_id'] == iid and info['active_sheet'] == '1'
    if prev:
        old = metadata(prev, 'meta'+name)
        assert old['active_id'] == iid and info['raw_description'] == old['raw_description']
    rows = screen(p, 'view'+name)
    raw = info['raw_description']
    body = ' '.join(' '.join(r[width-96:width-42] for r in rows[10:18]).split())
    assert body and body == dec(handlers[b'item_desc'](enc(raw)) or b''), (name, body, raw)
    title = rows[6][width-91:width-51].strip()
    assert title and not re.search(r'[a-zA-Z]|\.\.\.', title+body), (title, body)
    return rows, title, body


def uses(p, prev, handlers):
    w = audit(p, prev)
    expected = {'Wood00': 5, 'Blocks00': 0, 'Boulder00': 2, 'Rough00': 0, 'Smallgem00': 0,
                'Bar00': 8, 'Bar01': 5, 'Bar02': 16}
    seen = set()
    for name, count in expected.items():
        labels = records(p, 'uses'+name)
        mark, iid = labels[0]
        assert mark == 'item' and iid not in seen and len(labels)-1 == count
        seen.add(iid)
        index, item, y, raw = records(p, 'data'+name)[int(name[-2:])]
        assert iid == item and screen(p, 'pick'+name)[int(y)][w//3+2:w-52].strip()
        rows, title, body = sheet(p, prev, name, iid, handlers, w)
        if prev:
            assert records(prev, 'uses'+name) == labels
        if name in ('Rough00', 'Smallgem00'):
            want = 'неогранённые рубины' if name == 'Rough00' else 'огранённые рубины'
            assert title == want and body == 'Это '+want+'.'
            slot = screen(p, 'pick'+name)
            assert slot[10][w//3-3:w-52].strip() == want.capitalize()
            assert slot[13][w//3+2:w-52].strip() == want
            if prev:
                assert 'These are ' in read(prev/('view'+name+'.txt'))
        if count:
            y = 23 if name == 'Wood00' else 19
            assert rows[y][w-96:w-42].strip() == 'Применения:'
            for i, rid, old, code, job in labels[1:]:
                actual = rows[y+2+int(i)][w-96:w-42].strip()
                if code.startswith('MAKE_ENT'):
                    assert rid != '-1' and old == job.capitalize()
                    assert actual == {
                        'make зулаш keyboard': 'Изготовить клавиатуру для «зулаш»',
                        'make кабат sound-chest': 'Изготовить резонатор для «кабат»',
                    }[job]
                    if prev:
                        assert 'Изготовить: ' in screen(prev, 'view'+name)[y+2+int(i)]
                else:
                    assert actual == old, (name, actual, old)
    print(p.name, w, 'eight materials and', sum(expected.values()), 'native uses checked')


if __name__ == '__main__':
    lua, _, grammar, handlers = lua_init()
    generated_uses(lua, grammar)
    for entry in sys.argv[1:]:
        trial, _, before = entry.partition(':')
        assert trial.isalnum() and (not before or before.isalnum())
        uses(W/'screens'/trial, W/'screens'/before if before else None, handlers)

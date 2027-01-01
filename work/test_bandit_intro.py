"""Replay the bandit opening from the archived adventure log and a tutorial box."""
from itertools import product
from textwrap import wrap

from common import BUILD, W, dec, enc, read
from test_adventure_text import initial


SITE = 'Дагтаба'
NAME = 'Бексур Кинжаловерёвков'
PREFIX = ('Жители поселения Дагтаба страдают от набегов разбойников. '
          'Шайка led by the человек Бексур Кинжаловерёвков даже прислала сюда своих людей, '
          'чтобы те не давали горожанам покоя.')
EXPECTED = ('Жители поселения Дагтаба страдают от набегов разбойников. '
            'Их главарь — человек Бексур Кинжаловерёвков. '
            'Шайка даже прислала сюда своих людей, чтобы те не давали горожанам покоя.')


def original():
    rows = read(W / 'screens/MindElf1114R/gamelog.txt').splitlines()
    line, = [r for r in rows if r.startswith(PREFIX)]
    rest = line[len(PREFIX):]
    assert rest.startswith('  Ну вот, вы собрали') and rest.endswith('вам напомнит.')
    return line, EXPECTED + rest


def combinations():
    tables = [dict(line.split('\t', 1) for line in read(BUILD / 'df-ru' / (key + '.txt')).splitlines()
                   if '\t' in line) for key in ('dictionary', 'exe_dict')]
    before = 'The citizens of '
    after = ' are plagued by bandits.  The gang'
    lead = ' led by '
    end = ' has even sent some troublemakers to harass people right here in town.'
    for key in (before, after, end):
        assert tables[0][key] == tables[1][key]
    for city, gang, link, finish, article, race in product(
            (before, tables[0][before]), (after, tables[0][after]), (lead, tables[0][lead]),
            (end, tables[0][end]), ('the ', ''), ('human', 'человек')):
        raw = city + SITE + gang + link + article + race + ' ' + NAME + finish
        yield raw


def tutorial(lua, handlers, source):
    # A model of the help word vector, not a capture of this rare popup.
    # Preserve the following paragraph and skip linked names.
    draw = lua.eval(b"""function(help, raw, linked)
        local words, n = {}, 0
        for token in raw:gmatch('[^ ]+') do
            words[n]={str=token,px=0,py=n,link_index=n==linked and 17 or -1}
            n=n+1
        end
        words[n]={str='tail',px=0,py=n,link_index=99}
        setmetatable(words,{__len=function() return n+1 end})
        local box={word=words,current_width=57}
        local window={open=true,context=1,text={box}}
        local first
        for i=1,2 do
            help(window)
            local result={}
            for j=0,n-1 do
                assert(words[j].link_index==(j==linked and 17 or -1))
                result[#result+1]=words[j].str
            end
            assert(words[n].str=='tail' and words[n].link_index==99)
            local line=table.concat(result,' ')
            if first then assert(first==line) end
            first=line
        end
        return first,box.current_width
    end""")
    for linked, expected, width in ((-1, EXPECTED, 0), (12, source, 57)):
        text, after = draw(handlers[b'help'], enc(source), linked)
        assert dec(text) == expected and after == width, (dec(text), after)
    brief = source.replace('led by the ', 'led by ')
    text, after = draw(handlers[b'help'], enc(brief), -1)
    assert dec(text) == EXPECTED.replace('своих людей', 'людей') and after == 0
    assert len(source.split()) == len(EXPECTED.split()) == 25
    assert len(wrap(source, 57)) == len(wrap(EXPECTED, 57)) == 4


def notices(lua, handlers, source, expected):
    preview = lua.eval(b"""function(draw, kind, raw, count, width)
        local event={id=3,text=raw}
        local v=setmetatable({},{__len=function() return count end})
        for i=0,count-1 do
            v[i]={parent=event,str=raw:sub(i*width+1,(i+1)*width)}
        end
        local first
        for _=1,2 do
            draw(v,kind)
            local lines={}
            for i=0,count-1 do
                assert(v[i].parent==event and event.id==3 and event.text==raw and #v[i].str<=width)
                lines[#lines+1]=v[i].str
            end
            local joined=table.concat(lines,' ')
            if first then assert(first==joined) end
            first=joined
        end
        return first
    end""")
    assert len(wrap(source, 57)) == len(wrap(expected, 57)) == 6
    for kind, width in [(b'upper', 96), (b'journal', 80)]:
        rows = len(wrap(source, width))
        assert len(wrap(expected, width)) == rows
        text = preview(handlers[b'previews'], kind, enc(source), rows, width)
        assert dec(text).split() == expected.split(), dec(text)


def check():
    lua, grammar, handlers, render = initial()
    source, expected = original()
    for short in (False, True):
        text = render('announcement', source, short)
        assert text == expected, text
        assert render('announcement', text, short) == text
    assert render('translate_report', source) == expected
    sources = set(combinations())
    assert len(sources) == 64 and PREFIX in sources
    for raw in sources:
        text = render('announcement', raw, False)
        assert text == EXPECTED, (raw, text)
        assert render('translate_report', raw) == EXPECTED, raw
        assert render('announcement', text, False) == text
    continuation = "  You've finally got your equipment together, such as it is. Now it's time for action and adventure!"
    message = EXPECTED + '  Вот вы и собрали своё нехитрое снаряжение. Вперёд, навстречу приключениям!'
    assert render('announcement', PREFIX + continuation, False) == message
    assert render('translate_report', PREFIX + continuation) == message
    for kind, translated in [('goblin', 'гоблин'), ('elf', 'эльф'), ('dwarf', 'дварф'), ('кобольд', 'кобольд')]:
        for city, name in [('Каменистая Даль', 'Омба «Рубин»'), ('Northern Vale', 'Urist Silver')]:
            raw = PREFIX.replace(SITE, city).replace(NAME, name).replace('человек', kind)
            wanted = EXPECTED.replace(SITE, city).replace(NAME, name).replace('человек', translated)
            assert render('announcement', raw, False) == wanted
    for raw in ('Книга «' + PREFIX + '».', PREFIX.replace('человек', 'unknown'),
                PREFIX.replace(NAME, ''), PREFIX.replace('led by the', 'met the'),
                PREFIX.replace('даже прислала', 'ушла в лес и прислала'), PREFIX[:-1], EXPECTED):
        assert not grammar[b'journey_intro'](enc(raw)), raw
        assert render('announcement', raw, False) == raw, raw
    tutorial(lua, handlers, PREFIX)
    notices(lua, handlers, source, expected)
    print('One recorded bandit opening, 64 fragment combinations, protected names and a 57-cell tutorial replay')


if __name__ == '__main__':
    check()

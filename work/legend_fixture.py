"""Replay Legends word slots. Only DF's vectors and translation API are simulated."""

from functools import cache

from common import dec, enc
from test_grammar import lua_init
from test_legoffline import page_renderer


@cache
def runtime():
    """Load the phrase tables on the first replay and share one Lua state per test."""
    lua, _, grammar, handlers = lua_init()
    return lua, grammar, handlers, page_renderer(lua)


def fixture(setup):
    lua, grammar, handlers, process = runtime()
    lua.execute(enc("""
        function vector(...)
            local data={...}
            local v={}
            for i,k in ipairs(data) do v[i-1]=k end
            return setmetatable(v,{__len=function() return #data end})
        end
        dfhack={translation={translateName=function(n,en) assert(not en) return n.value end}}
    """))
    lua.execute(enc(setup))
    prepare = lua.eval(b"""function(c,fn,reset)
        if reset then c.clear() c.step() end
        return function(box) fn(box,c.page(scr,page)) end
    end""")

    def render(parts, repeat=1, reset=True):
        lines = []
        for i, (kind, ident, text) in enumerate(parts):
            for token in text.split():
                link = i if kind >= 0 else -1
                lines.append(enc(f'0\t0\t{int(not lines)}\t0\t0\t{link}\t{kind}\t{ident}\t{token}'))
        words = b'\n'.join([b'page'] + lines * repeat)
        translated = process(words, prepare(grammar[b'chronicle'], handlers[b'translate'], reset))
        output = translated.split(b'\n')[1:]
        assert [x.split(b'\t', 8)[:8] for x in output] == [x.split(b'\t', 8)[:8] for x in lines * repeat]
        return ' '.join(dec(x.split(b'\t', 8)[8]) for x in output if x.split(b'\t', 8)[8])

    return lambda code: lua.execute(enc(code)), render


def plain(text):
    return -1, -1, text


def replay(rows):
    """Replay consecutive paragraphs with the captured word slots and link targets."""
    lua, grammar, handlers, process = runtime()
    prepare = lua.eval(b"""function(c,fn)
        c.clear() c.step()
        return function(box)
            local refs={}
            for i,w in ipairs(box.word) do
                local k=w.link_index
                if k>=0 then refs[i]={k,box.link[k].type,box.link[k].id} end
            end
            fn(box,c.page(scr,page))
            for i,w in ipairs(box.word) do
                local k,r=w.link_index,refs[i]
                if r then assert(k==r[1] and box.link[k].type==r[2] and box.link[k].id==r[3])
                else assert(k<0) end
            end
        end
    end""")
    lines = ['page']
    for words in rows:
        for i, word in enumerate(words):
            lines.append('\t'.join(word[:2] + [str(int(i == 0)), '0', '0'] + word[5:]))
    result = process(enc('\n'.join(lines)), prepare(grammar[b'chronicle'], handlers[b'translate']))
    out = []
    for line, original in zip(dec(result).split('\n')[1:], lines[1:], strict=True):
        *fields, value = line.split('\t', 8)
        assert fields == original.split('\t', 8)[:8]
        if fields[2] == '1':
            out.append([])
        if value:
            out[-1].append(value)
    return [' '.join(text) for text in out]

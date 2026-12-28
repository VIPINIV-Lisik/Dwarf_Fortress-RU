"""Replay Legends word slots. Only DF's vectors and translation API are simulated."""
from common import enc, dec
from test_grammar import lua_init
from test_legoffline import page_renderer


lua, _, grammar, handlers = lua_init()
process = page_renderer(lua)


def fixture(setup):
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

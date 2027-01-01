import sys

from common import BUILD, W, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init


def run(tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    _,_,G,tr=lua_init()
    rows_=[r.split('\t') for r in (W/'edits/spheres.tsv').read_text('utf8').splitlines()]
    names=t.table('terms')
    assert [r[:2] for r in names]==[[str(i),r[0].upper()] for i,r in enumerate(rows_)]
    assert len(names)==130
    def render(s,inst):
        return dec(G[b'spheres'](enc(s),inst))
    def instr(v):
        more={'смертью','снами','славой','свободой','справедливостью','светом','страданием','звёздами','слухами','счастьем','щедростью'}
        return ('со ' if v in more else 'с ')+v
    for i,(en,src,nom,ins) in enumerate(rows_):
        aliases={en,nom}
        if en!='dusk':
            aliases.add(src)
        if en=='war':
            aliases.add('боевой')
        if en=='hunting':
            aliases.add('охотничий')
        for k in aliases:
            for a in (k,'the '+k):
                ok(render(a,False)==nom,'name',a,nom,render(a,False))
                ok(render(a,True)==instr(ins),'instrumental',a,ins,render(a,True))
                stats['single forms']+=2
        for other in rows_:
            pair='the '+en+' and '+other[0]
            ok(render(pair,True)==instr(ins)+' и '+other[3],'pair',pair)
            stats['pairs']+=1
        stats['spheres']+=1
    for raw,nom,ins in [
        ('охотничий, the ветер and the небо','охота, ветер и небо','с охотой, ветром и небом'),
        ('боевой, сила и металлы','война, сила и металлы','с войной, силой и металлами'),
        ('смерть, вода and пещеры','смерть, вода и пещеры','со смертью, водой и пещерами'),
        ('war, art, and wind','война, искусство и ветер','с войной, искусством и ветром'),
        ('dusk and twilight','угасание дня и сумерки','с угасанием дня и сумерками'),
        ('writing, the seasons and travelers','письменность, времена года и путники','с письменностью, временами года и путниками')]:
        ok(render(raw,False)==nom and render(raw,True)==ins,'list',raw,render(raw,False),render(raw,True))
        stats['examples']+=1
    adjectives={r[1]:r[2] for r in rows('agree',BUILD) if r[0]=='A'}
    ok(adjectives['war']=='боевой' and adjectives['hunting']=='охотничий','unrelated adjectives changed')
    return t.result('spheres')

if __name__=='__main__':
    assert run(sys.argv[1])

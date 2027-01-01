import re

from common import REP, W, dec, enc, read, to_tsv
from test_grammar import lua_init


def clothcorpus(trial='rerun1'):
    d=W/'screens'/trial
    samples=[]
    for f in list(d.glob('gear*UD.txt'))+[d/'shirtD.txt']:
        for line in read(f).splitlines():
            item,width,src,rend=line.split('\t')
            img=d/(f.stem[:-1]+'Desc'+item+'.txt')
            if not img.exists():
                continue
            screen=read(img).splitlines()
            if '/ViewSheets/ITEM' not in screen[0]:
                continue
            body=' '.join(s.strip() for s in screen[11:17] if s.strip())
            samples.append([f.stem,item,src,rend,body])
    return samples
def test():
    L,mod,G,tr=lua_init()
    # World map and item cards do not always have the same material names.
    cases=[
        ('This is a изначальный камень.', 'Это изначальный камень.'),
        ('This is a розовый гранат-переплётный кодекс.', 'Это кодекс в переплёте из розового граната.'),
        ('This is an iron spear.', 'Это железное копьё.'),
        ('This is the железо боевой топор.', 'Это железный боевой топор.'),
        ('It is a finely-crafted copper battle axe.', 'Это медный боевой топор тонкой работы.'),
        ('This is a кожаная перчатка.', 'Это кожаная перчатка.'),
        ('This is a steel left glove.', 'Это стальная левая перчатка.'),
        ('This is an exceptional silver spear. It is covered with water.',
         'Это серебряное копьё исключительного качества. На поверхности капли воды.'),
        ('This is a большой железо кинжал. Этот предмет угрожает шипами из лев кость.',
         'Это большой железный кинжал. Выступающие шипы из кости льва.'),
        ('This is a книга «The Player Name».','Это книга «The Player Name».'),
    ]
    for raw,expected in cases:
        actual=dec(tr[b'item_desc'](enc(raw)) or enc(raw))
        assert actual==expected,(raw,expected,actual)
    assert not tr[b'item_desc'](b'This is a made-up mod token.')
    lines=[]
    for f,i,s,r,body in clothcorpus():
        out=tr[b'item_desc'](enc(s))
        lines.append((f,i,dec(out) if out else '?',s.strip(),body))
    (REP/'garments.tsv').write_text(to_tsv(lines),encoding='utf8')
    unique=set(x[2] for x in lines)
    assert lines and all(not re.search('[a-zA-Z?]',ru) for ru in unique)
    print('sample',len(lines),'distinct',len(unique))
    for ru in sorted(unique):
        if re.search('[a-zA-Z?]',ru):
            print('FAIL',ru)
    for n in ('перчатка','красители','краситель из коры гранатового','боевой','кирка','парящих потрохов'):
        print(next((s for s in sorted(unique) if n in s),'-'))
if __name__=='__main__':
    test()

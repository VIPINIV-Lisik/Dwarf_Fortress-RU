from test_grammar import *
def clothcorpus(trial='rerun1'):
    d=W/'screens'/trial
    samples=[]
    for f in list(d.glob('gear*UD.txt'))+[d/'shirtD.txt']:
        for l in read(f).splitlines():
            item,width,src,rend=l.split('\t')
            img=d/(f.stem[:-1]+'Desc'+item+'.txt')
            if not img.exists():continue
            screen=read(img).splitlines()
            if '/ViewSheets/ITEM' not in screen[0]:continue
            body=' '.join(s.strip() for s in screen[11:17] if s.strip())
            samples.append([f.stem,item,src,rend,body])
    return samples
def test():
    L,mod,G,tr=lua_init()
    lines=[]
    for f,i,s,r,body in clothcorpus():
        out=tr[b'item_desc'](enc(s))
        lines.append((f,i,dec(out) if out else '?',s.strip(),body))
    (REP/'garments.tsv').write_text(to_tsv(lines),encoding='utf8')
    unique=set(x[2] for x in lines)
    print('sample',len(lines),'distinct',len(unique))
    for ru in sorted(unique):
        if re.search('[a-zA-Z?]',ru):print('FAIL',ru)
    for n in ('перчатка','красители','краситель из коры гранатового','боевой','кирка','парящих потрохов'):
        print(next((s for s in sorted(unique) if n in s),'-'))
if __name__=='__main__':test()

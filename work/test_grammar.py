from common import *
from lupa.lua53 import LuaRuntime
def lua_init():
    L=LuaRuntime(encoding=None)
    def module(n):
        src=(W/'adaptation'/(n+'.lua')).read_text('utf8').replace("'df-ru/","'work/build/df-ru/")
        if n=='legends':src=src.replace('return {legends=enter','return {paragraph=paragraph, translate=translate, material=material, legends=enter')
        return L.execute(enc(src))
    grammar=module('grammar')
    grammar[b'load'](b'work/build/df-ru/phrases.txt')
    module('prose')(grammar)
    tr=module('character')(grammar)
    for n in ('names','titles','narrative','chapters','background','ages','legends','log','beliefs','conversation','identity','help','items','story','misc','sheets','music','orders','tasks','combat','reports','stock','relics','worldmap','finder','expedition','animals','outfit','workshop','uniform','venues','roster','hauling','supplies','pack','inventory','coins','barter','field','skills'):
        if (W/'adaptation'/(n+'.lua')).exists():
            for k,v in module(n)(grammar).items():tr[k]=v
    return L,module,grammar,tr
def corpus():
    cor=collections.defaultdict(list)
    for path in sorted((W/'screens').glob('*/advCorpus*.txt')):
        for l in read(path).splitlines():
            if not l or l.count('\t')!=2:continue
            k,g,v=l.split('\t')
            if not g.lstrip('-').isdigit():continue
            if (g,v) not in cor[k]:cor[k].append((g,v))
    return cor
def check():
    L,module,grammar,tr=lua_init()
    miss=collections.Counter()
    grammar[b'onmiss']=lambda k,s:miss.update([(dec(k),dec(s))])
    data=corpus()
    allstats={}
    for k,samples in data.items():
        fn=tr[enc(k)]
        if fn is None:continue
        txt=[]
        errors=0
        for g,v in samples:
            src=re.sub(r'\s+',' ',v.replace('|',' ')).strip()
            result=dec(fn(enc(src),int(g)))
            if re.search('[a-zA-Z{}]',result):errors+=1
            if k.startswith('background') and re.search('[a-zA-Z{}]',result):miss[src,result]+=1
            txt.append([g,src,result.replace('\n',' ')])
        allstats[k]=dict(tested=len(txt),errors=errors)
        write(REP/(k+'.tsv'),to_tsv(txt))
    print(allstats)
    savejson(REP/'grammar.json',allstats)
    write(REP/'grammar-miss.tsv',to_tsv((n,a,b) for (a,b),n in miss.most_common()))
    print('Unknown',len(miss))
    for (a,b),n in miss.most_common(8):print(n,a[:130],'=>',b[:115])
if __name__=='__main__':check()


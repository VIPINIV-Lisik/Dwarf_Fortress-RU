import collections
import os
import re
import tempfile
from pathlib import Path

from common import BUILD, REP, W, dec, enc, read, savejson, to_tsv, write

# common adds the optional work/deps directory to sys.path.
from lupa.lua53 import LuaRuntime


def lua_init(table_root=None):
    L=LuaRuntime(encoding=None)
    # Release tests may run while another translation draft is being edited.
    # Always pair the selected script set with the built phrase tables.
    built=os.environ.get('DF_RU_TEST_BUILT_LUA')=='1'
    modules=BUILD/'df-ru/adaptation' if built else W/'adaptation'
    # Use an ASCII relative path in the one-byte Lua source, even if the
    # project itself is in a directory with a non-ASCII name.
    tables=Path(os.path.relpath(table_root or BUILD/'df-ru')).as_posix()+'/'
    def module(n, terms_path=None):
        path=modules/(n+'.lua')
        if built and n=='ru-view':
            path=BUILD/'hack/scripts/ru-view.lua'
        source=dec(path.read_bytes()) if built else path.read_text('utf8')
        src=source.replace("'df-ru/","'"+tables)
        if terms_path is not None:
            src=src.replace(tables+'adaptation/legend_terms.tsv', Path(os.path.relpath(terms_path)).as_posix())
        if n=='legends':
            src=src.replace('return {legends=enter','return {paragraph=paragraph, translate=translate, material=material, legends=enter')
        return L.execute(enc(src))
    grammar=module('grammar')
    grammar[b'load'](enc(tables+'phrases.txt'))
    module('bestiary')(grammar)
    # Source tests can run against the frozen 1.2.1 dictionary, which
    # predates the past-tense rows. Never repair a built package in tests.
    terms=Path(tables)/'adaptation/legend_terms.tsv'
    if not built and not any(row.startswith(b'past\t') for row in terms.read_bytes().splitlines()):
        from edits.t_english import past_predicates
        with tempfile.TemporaryDirectory(dir=REP) as scratch:
            path=Path(scratch)/terms.name
            path.write_bytes(enc(to_tsv(past_predicates()))+terms.read_bytes())
            module('english',path)(grammar)
    else:
        module('english')(grammar)
    module('inscriptions')(grammar)
    module('subjects')(grammar)
    module('literature')(grammar)
    module('bonds')(grammar)
    module('duels')(grammar)
    module('battles')(grammar)
    module('incidents')(grammar)
    module('manuscripts')(grammar)
    module('communities')(grammar)
    module('offices')(grammar)
    module('construction')(grammar)
    module('journeys')(grammar)
    module('deaths')(grammar)
    module('festivals')(grammar)
    module('festival_stories')(grammar)
    module('roads')(grammar)
    module('chronicle')(grammar)
    module('legend_past')(grammar)
    module('long_history')(grammar)
    module('intrigue')(grammar)
    module('annals')(grammar)
    module('fortress')(grammar)
    module('winter')(grammar)
    module('wayfarer')(grammar)
    module('prose')(grammar)
    tr=module('character')(grammar)
    for n in ('names','titles','narrative','chapters','background','ages','legends','log','beliefs','conversation','identity','help','gemstones','items','story','misc','encounters','aim','sheets','music','orders','tasks','harvest','combat','reports','stock','relics','worldmap','finder','expedition','animals','outfit','workshop','placement','options','arena_options','title_options','arena_gear','notification_settings','uniform','venues','roster','hauling','supplies','pack','inventory','coins','barter','field','skills','creation'):
        if (modules/(n+'.lua')).exists():
            load = grammar[b'load_handlers']
            handlers = load(enc(n),module(n)) if load else module(n)(grammar)
            for k,v in handlers.items():
                tr[k]=v
    return L,module,grammar,tr
def corpus():
    cor=collections.defaultdict(list)
    for path in sorted((W/'screens').glob('*/advCorpus*.txt')):
        for line in read(path).splitlines():
            if not line or line.count('\t')!=2:
                continue
            k,g,v=line.split('\t')
            if not g.lstrip('-').isdigit():
                continue
            if (g,v) not in cor[k]:
                cor[k].append((g,v))
    return cor
def check():
    L,module,grammar,tr=lua_init()
    miss=collections.Counter()
    grammar[b'onmiss']=lambda k,s:miss.update([(dec(k),dec(s))])
    data=corpus()
    allstats={}
    for k,samples in data.items():
        fn=tr[enc(k)]
        if fn is None:
            continue
        txt=[]
        errors=0
        for g,v in samples:
            src=re.sub(r'\s+',' ',v.replace('|',' ')).strip()
            result=dec(fn(enc(src),int(g)))
            if re.search('[a-zA-Z{}]',result):
                errors+=1
            if k.startswith('background') and re.search('[a-zA-Z{}]',result):
                miss[src,result]+=1
            txt.append([g,src,result.replace('\n',' ')])
        allstats[k]=dict(tested=len(txt),errors=errors)
        write(REP/(k+'.tsv'),to_tsv(txt))
    print(allstats)
    savejson(REP/'grammar.json',allstats)
    write(REP/'grammar-miss.tsv',to_tsv((n,a,b) for (a,b),n in miss.most_common()))
    print('Unknown',len(miss))
    for (a,b),n in miss.most_common(8):
        print(n,a[:130],'=>',b[:115])
if __name__=='__main__':
    check()


import collections
import re
import sys

from common import BUILD, W, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init


def run(tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    _,_,G,tr=lua_init()
    names={dec(k):dec(v) for k,v in tr[b'skill_names'].items()}
    reference={r[1]:r[2:4] for r in t.table('skillvocab') if not r[1].startswith(('MODSKILL','UNUSED'))}
    ok(len(names)==137 and set(names)==set(reference),'skills',names.keys()-reference.keys())
    terms=rows('phrases',BUILD)
    base={r[2]:r[3] for r in rows('phrases') if r[:2]==['D','skill'] and not r[2].startswith('skill ')}
    codes={r[2]:r[3] for r in terms if r[:2]==['D','skill']}
    ok(len(codes)==sum(r[:2]==['D','skill'] for r in terms),'duplicates')
    sources=(W/'edits/skill-terms.tsv').read_text('utf8').splitlines()
    vocab={r[0]:r[1:] for r in (v.split('\t') for v in sources)}
    ok(len(vocab)==len(reference)==len(sources),'term count')
    english={}
    typed=[v for v in terms if v[0]=='T' and '@skill' in v[1]]
    templates=[v for v in typed if v[1].startswith('I have ')]
    thoughts=[v for v in typed if v[1].startswith('{P} ')]
    keys=[v[1] for v in terms if v[0]=='T']
    ok(len(templates)==2,'templates',templates)
    ok(len(thoughts)==16 and len(typed)==18,'thought templates',thoughts)
    for _,source,dest in thoughts:
        ok(source.count('[C:*]')==dest.count('[C:*]')==2,'colour markers',source,dest)
        ok(source.endswith(' {X@skill}.') and dest.endswith('«{X}».'),'typed skill',source,dest)
        if 'satisfied ' in source:
            generic=source.replace('satisfied','{E@emo_feels}' if ' feels ' in source or ' felt ' in source else '{E@emo_is}')
            ok(generic in keys and keys.index(source)<keys.index(generic),'specific before general',source)
    for r in templates:
        ok(keys.index(r[1])<keys.index(r[1].replace('@skill','')),'fallback priority',r)
    for key,name in names.items():
        labels=vocab[key]
        ok(reference[key]==labels[:2],'captions',key,labels,reference[key])
        stats['skills']+=1
        for en in labels:
            english[en.lower()]=key
            ok(codes.get(en)==name and codes.get(en.lower())==name,'name',key,en,name)
            ok(dec(G[b'd'][b'skill'][enc(en)])==name,'loaded',key,en)
            for _,source,dest in templates:
                line=dest.replace('{X}',codes[en])
                ok(line.endswith('навыком «'+name+'».') and not re.search(r'[a-zA-Z{}]',line),'remark',line)
                stats['remarks']+=1
            stats['labels']+=1
            for prefix,want in [('He feels satisfied upon improving ','Он доволен ростом навыка'),
                                ('She felt satisfied upon mastering ','Она была довольна овладением навыком')]:
                line=tr[b'skill_thought'](enc(prefix+en+'.'))
                ok(line and dec(line[0])==want+' «'+name+'».','skill thought',en,name,line)
                stats['skill thoughts']+=1
    ok(len(english)==280 and not base.keys()-english.keys(),'aliases',base.keys()-english.keys())
    stats['different captions']=len(english)
    groups=collections.defaultdict(set)
    for key,word in base.items():
        groups[word.lower()].add(english[key])
    for key,word in names.items():
        groups[word.lower()].add(key)
    for ru,values in groups.items():
        if len(values)>1:
            ok(ru not in codes,'ambiguous caption',ru,values)
            stats['ambiguous']+=1
        else:
            name=names[next(iter(values))]
            ok(codes[ru]==codes[ru.capitalize()]==name,'Russian case',ru,name)
            stats['Russian aliases']+=1
    return t.result('skillwords')

if __name__=='__main__':
    assert len(sys.argv)==2 and run(sys.argv[1])

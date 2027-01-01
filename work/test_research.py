"""Scientific topics in the subject list and the two types of discovery."""

import collections
import re
import sys

from common import BUILD, REP, W, dec, enc, rows
from edits.s_research import subjects
from history_rows import open_rows


def terms():
    data=list(subjects())
    assert len(data)==345
    exe=dict(rows('exe_dict',BUILD))
    ui=dict(rows('dictionary',BUILD))
    phrases=rows('phrases',BUILD)
    alias={k:p for kind,typ,k,p in (r for r in phrases if len(r)==4) if (kind,typ)==('D','discovery')}
    assert len(alias)==1000 and 'дедуктивные суждения' not in alias
    assert len(set(alias.values()))==345
    for i,k,old,topic,phrase in data:
        assert exe[k]==ui[k]==topic and alias[k]==alias[topic]==phrase,(i,k)
        if i not in (21183,21187):
            assert alias[old]==phrase,(i,old)
        for text in (topic,phrase):
            assert dec(enc(text))==text and not re.search(r'[a-zA-Z]|\s{2,}|[{}]',text),(i,text)
    legacy=(W/'edits/research_legacy.tsv').read_text('utf8').splitlines()
    by_id={str(i):p for i,k,old,topic,p in data}
    assert len(legacy)==30
    for row in legacy:
        num,label=row.split('\t')
        assert alias[label]==by_id[num],(num,label)
    assert alias['the method of writing the history of a single individual']=='описывает, как составить жизнеописание одного человека'
    assert alias['фазы луны']=='описывает фазы луны'
    assert alias['discourse on the nature of existence']=='рассуждает о природе бытия'
    assert alias['изготовлением и использованием клапанов']=='описывает устройство и применение клапанов'
    assert alias['dialectic reasoning']!=alias['deductive reasoning']
    subjects_in=[(s,t) for tag,s,t in (r for r in phrases if len(r)==3) if tag=='T' and '@discovery' in s]
    assert len(subjects_in)==6
    assert all(t.endswith(' впервые в истории {X}.' if 'very first' in s else ' независимо от других {X}.') for s,t in subjects_in)
    print('subjects',len(data),'accepted forms',len(alias),'date and discovery variants',len(subjects_in))
    return alias

def history(tags,alias):
    from leg_corpus import Page
    from staging.generator.survey import TRIALS
    from test_grammar import lua_init
    from test_legoffline import page_renderer
    lua,_,_,handlers=lua_init()
    render=page_renderer(lua)
    originals={f'legUIMerge110B{n}':folder for n,_,folder in TRIALS}
    old={
        'классифицирует живых существ по физическим признакам':
            'классифицирует живых существ по внешним признакам',
        'объясняет, как испарение и конденсация воды приводят к образованию дождя':
            'объясняет появление дождя испарением и конденсацией воды',
        'описывает, как делают хирургический разрез':'описывает метод хирургического разреза',
        'предлагает царапать одни материалы другими, чтобы сравнить их твёрдость':
            'предлагает сравнивать твёрдость материалов по оставляемым ими царапинам',
    }
    changed=0
    counts=collections.Counter()
    seen=set()
    for trial in tags:
        with open_rows(REP/trial) as f:
            for row in f:
                k,i,r,e,p=row.rstrip('\n').split('\t',4)
                src=re.search(r'(was the very first to discover|independently discovered) (.+?)\.$',e)
                if not src:
                    continue
                prefix='впервые в истории' if 'very first' in src[1] else 'независимо от других'
                predicate=alias[src[2]]
                archived=prefix+' '+old.get(predicate,predicate)+'.'
                assert r.endswith(archived),(trial,k,i,e,r,archived)
                # Check the updated renderer against the original English
                # word slots. Keep the historical Russian recording intact.
                page=Page(W/'screens'/originals[trial]/(k+'.txt')).paras[int(i)]
                assert page.text==e,(trial,k,i,page.text,e)
                lines=['page']
                for j,item in enumerate(page.bag):
                    lines.append('\t'.join(item[:2]+[str(int(j==0)),'0','0']+item[5:]))
                result=render(enc('\n'.join(lines)),handlers[b'translate'])
                actual=' '.join(s.split('\t')[-1] for s in dec(result).splitlines()[1:] if s.split('\t')[-1])
                expected=prefix+' '+predicate+'.'
                assert actual.endswith(expected),(trial,k,i,e,actual,expected)
                changed+=archived!=expected
                counts[prefix]+=1
                seen.add(src[2])
    print(counts,'distinct game topics',len(seen),'updated discovery descriptions',changed)
    assert changed==8
    assert counts=={'впервые в истории':59,'независимо от других':11} and len(seen)==49

if __name__=='__main__':
    alias=terms()
    if sys.argv[1:]:
        history(sys.argv[1:],alias)

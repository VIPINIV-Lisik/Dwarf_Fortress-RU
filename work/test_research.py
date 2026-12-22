"""Scientific topics in the subject list and the two types of discovery."""
from common import *
from edits.s_research import subjects

def terms():
    data=list(subjects())
    assert len(data)==345
    exe=dict(rows('exe_dict',BUILD))
    ui=dict(rows('dictionary',BUILD))
    phrases=rows('phrases',BUILD)
    alias={k:p for kind,typ,k,p in (r for r in phrases if len(r)==4) if (kind,typ)==('D','discovery')}
    assert len(alias)==973 and 'дедуктивные суждения' not in alias
    assert len(set(alias.values()))==345
    for i,k,old,topic,phrase in data:
        assert exe[k]==ui[k]==topic and alias[k]==alias[topic]==phrase,(i,k)
        if i not in (21183,21187):
            assert alias[old]==phrase,(i,old)
        for text in (topic,phrase):
            assert dec(enc(text))==text and not re.search(r'[a-zA-Z]|\s{2,}|[{}]',text),(i,text)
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
    counts=collections.Counter()
    seen=set()
    for trial in tags:
        report=REP/trial/'all.tsv'
        with report.open(encoding='utf8') as f:
            for row in f:
                k,i,r,e,p=row.rstrip('\n').split('\t',4)
                src=re.search(r'(was the very first to discover|independently discovered) (.+?)\.$',e)
                if not src:continue
                prefix='впервые в истории' if 'very first' in src[1] else 'независимо от других'
                expected=prefix+' '+alias[src[2]]+'.'
                assert r.endswith(expected),(trial,k,i,e,r,expected)
                counts[prefix]+=1
                seen.add(src[2])
    print(counts,'distinct game topics',len(seen))
    assert counts=={'впервые в истории':59,'независимо от других':11} and len(seen)==49

if __name__=='__main__':
    alias=terms()
    if sys.argv[1:]:history(sys.argv[1:],alias)

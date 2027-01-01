"""Named and unnamed undead on figure, site and battle pages of the same world."""

import collections
import json
import re
import sys

from common import REP, W, read
from history_rows import glob_pages
from leg_corpus import verify


def check(tag):
    root=W/'screens'/tag
    figures=[3492,5377,5894,9116,9794,10657,*range(12406,12416),12489,12616,12617,
             13023,13024,13025,13403,14220,15684,15686,15948,16410,17667]
    pages={f'lex1p{n}' for n in figures}|{'lex2p258','lex2p316','lex5p47'}
    assert {f.stem for f in glob_pages(root)}==pages
    totals=collections.Counter()
    results={}
    def compare(key,page,control):
        assert control is not None,key
        for i,(current,source) in enumerate(zip(page.paras,control.paras,strict=True)):
            s=current.text
            assert current.links==source.links,(key,i)
            assert not collections.Counter(re.findall(r'\d+',source.text))-collections.Counter(re.findall(r'\d+',s)),(key,i)
            assert re.findall('[♂♀]',source.text)==re.findall('[♂♀]',s),(key,i)
            assert not re.search(r'(?<!-)зомби (гоблин|эльф|человек|горлак|дварф|кобольд)\b',s),(key,i,s)
            if not re.search(r'\bzombie (?:гоблин|эльф|человек|горлак|дварф|кобольд)\b',source.text):
                continue
            assert s.count('-зомби')==1,(key,i,s)
            totals['mentions']+=1
            if 'formed a false friendship with' in source.text:
                assert re.search(r'дружбу с (?:эльфом|дварфом|человеком|кобольдом)-зомби ради сведений',s),s
                totals['friendship']+=1
            elif re.search(r'при нападении (?:человека|кобольда)-зомби (?:Кокуисака|Имбогулгуд|Куешостси) ',s):
                totals['attacker']+=1
            elif re.search(r'(?:Имбогулгуд \(человек|Куешостси \(кобольд|Кокуисак \(человек)-зомби\) ',s):
                if 'Кокуисак (' in s:
                    assert 'Кокуисак (человек-зомби) погиб ' in s,s
                elif 'при нападении' in s:
                    assert '-зомби) погибла ' in s,s
                totals['actor']+=1
            else:
                assert re.search(r'(?:эльф|человек|дварф|кобольд)-зомби (?:поселяется|погиб|участвовал) ',s),s
                totals['unnamed']+=1
        results[key]=page.title,tuple(p.text for p in page.paras)
    verify(tag,'menuGold1',compare)
    stats=json.loads((REP/tag/'summary.json').read_text('utf8'))
    assert (stats['pages'],stats['paragraphs'],stats['links'])==(32,1444,2857),stats
    for field in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','missing_reference'):
        assert not stats.get(field),(field,stats)
    assert totals=={'mentions':109,'friendship':15,'attacker':24,'actor':24,'unnamed':46},totals
    print(tag,dict(totals))
    return int(read(root/'homeL.txt').split()[0]),results


if __name__=='__main__':
    samples=dict(check(k) for k in sys.argv[1:])
    assert set(samples)=={160,192} and samples[160]==samples[192]

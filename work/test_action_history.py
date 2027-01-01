"""Verify old action forms across complete Russian Legends indices and paragraphs.

The generated subject can also appear inside a book. Join paragraphs using
the same pages as the source-and-link checks, so a wrap cannot hide a word.
"""

import collections
import json
import re
import sys

from common import BASE, BUILD, REP, W, read, rows, savejson
from screens import verify_finished, verify_overlay
from test_nameforms import ACTION_SLOTS
from test_release_diff import rows_of


def replacements():
    source=rows('words',BASE)
    output=rows('words',BUILD)
    values={}
    for i,corrected in ACTION_SLOTS.items():
        assert output[i][15]==corrected
        old=source[i][15].title()
        assert old!=corrected.title() and values.get(old,corrected.title())==corrected.title()
        values[old]=corrected.title()
    assert len(values)==27
    return values


def titles(tag):
    result={}
    for row in read(W/'screens'/tag/'pages.txt').split('\n'):
        if not row:
            continue
        page,_,ordinal,_,index,_,title=row.split('\t',6)
        assert page not in result and ordinal==index==page.split('p')[-1]
        result[page]=title
    return result


def compare(pair):
    old,new=pair.split(':')
    convert=replacements()
    pat=re.compile(r'(?<![а-яё])(?:'+'|'.join(map(re.escape,sorted(convert,key=len,reverse=True)))+r')(?![а-яё])',re.I)
    for tag in old,new:
        verify_finished(W/'screens'/tag)
        verify_overlay(W/'screens'/tag)
    def summary(tag):
        d=json.loads((REP/tag/'summary.json').read_text('utf8'))
        assert not any(d.get(k,0) for k in ('latin','linkdiffs','tagleaks','mismatchlen',
            'headlatin','overflow','unique_miss','missing_reference')),(tag,d)
        return {k:d[k] for k in ('pages','paragraphs','links')}
    total=summary(new)
    assert total==summary(old)
    a,b=titles(old),titles(new)
    assert a.keys()==b.keys() and len(a)==total['pages']
    stats=collections.Counter()
    seen=collections.Counter()
    changed=set()
    incomplete=[]
    def check(page,index,before,after,source=''):
        bad=pat.findall(after)
        if bad:
            incomplete.append([page,index,'bad ending',bad,after[:500]])
        forms=pat.findall(before)
        if not forms:
            return
        changed.add(page)
        seen.update(forms)
        stats['titles' if index=='-' else 'in_text']+=len(forms)
        expected=pat.sub(lambda m:convert[m[0].title()],before)
        if after==expected:
            stats['exact']+=len(forms)
            return
        need=collections.Counter(convert[w.title()] for w in forms)
        if all(after.count(modern)>=qty for modern,qty in need.items()):
            stats['rephrased']+=len(forms)
            return
        # The theft formatter replaces the whole old name of an attack
        # with the actual participants and place. It has its own live test.
        if (' was stolen ' in source and ' during ' in source and
                'во время события «' in before and not pat.search(before.split('во время события «')[0]) and
                re.search(r'во время (?:(?:второго|третьего|четвёртого|пятого|шестого) )?'
                          r'(?:набега|нападения) на [А-Яа-яЁё]',after)):
            stats['event_rewritten']+=len(forms)
            return
        incomplete.append([page,index,'missing',forms,before[:500],after[:500]])
    for page in a:
        check(page,'-',a[page],b[page])
    count=0
    for p,r in zip(rows_of(old),rows_of(new),strict=True):
        assert p[:2]==r[:2] and p[3:]==r[3:],(old,new,p[:2],r[:2])
        count+=1
        check(p[0],p[1],p[2],r[2],p[4])
    assert count==total['paragraphs']
    stats['affected_pages']=len(changed)
    report=dict(before=old,after=new,counts=total,results=stats,old_forms=seen,
                problems=len(incomplete),examples=incomplete[:40])
    print(new,total,dict(stats),'failures',len(incomplete))
    savejson(REP/('action-history-'+new+'.json'),report)
    assert not incomplete,incomplete[:2]
    assert stats['titles']+stats['in_text']==stats['exact']+stats['rephrased']+stats['event_rewritten']>0
    return report


if __name__=='__main__':
    assert sys.argv[1:]
    for pair in sys.argv[1:]:
        compare(pair)

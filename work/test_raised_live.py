"""Verify old-save unnamed figures, with their original clickable targets."""

import collections
import json
import re
import sys

from common import REP, W, read
from history_rows import glob_pages
from leg_corpus import verify


def check(tag):
    sample={f'lex1p{i}' for first in (23241,23606,23948) for i in range(first,first+10)}
    path=W/'screens'/tag
    assert {f.stem for f in glob_pages(path)}==sample
    totals=collections.Counter()
    result={}
    labels={r[0]:r[-1] for r in (s.split('\t') for s in read(path/'pages.txt').split('\n') if s)}
    def compare(key,page,control):
        assert page.title==labels[key]
        assert control.title.endswith("'s corpse"),control.title
        assert control.paras[0].text==('This nameless being was '+control.title+', animated by unknown forces.')
        match=re.fullmatch('Тело ([А-ЯЁ][а-яё]+ [А-ЯЁ][а-яё]+)',page.title)
        assert match,(key,page.title)
        assert page.paras[0].text==f'Это безымянное существо — тело {match[1]}, оживлённое неведомыми силами.'
        for i,(before,after) in enumerate(zip(control.paras,page.paras,strict=True)):
            assert before.links==after.links,(key,i)
            original=re.sub(r'^Five ', '5 ',before.text)
            assert re.findall(r'\d+',original)==re.findall(r'\d+',after.text),(key,i,original,after.text)
            assert re.findall('[♂♀]',original)==re.findall('[♂♀]',after.text)
            assert not re.search(r'(?<!-)зомби ',after.text),after.text
            if ' у ' in after.text and '-зомби' in after.text:
                assert after.text.endswith((' у эльфа-зомби.',' у гоблина-зомби.')),after.text
                totals['wounds']+=1
            if '-зомби участвовал в сражении' in after.text:
                totals['battles']+=1
            totals['mentions']+=after.text.count('-зомби')
        result[key]=(page.title,tuple(p.text for p in page.paras))
    verify(tag,'classicPeople1',compare)
    stats=json.loads((REP/tag/'summary.json').read_text('utf8'))
    assert stats['pages']==30 and stats['paragraphs']==375
    for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','missing_reference'):
        assert not stats.get(k,0),(k,stats)
    assert totals=={'wounds':25,'battles':45,'mentions':145},totals
    assert result['lex1p23241'][0]=='Тело Типи Ваданевиле'
    assert result['lex1p23246'][0]=='Тело Бакс Матосмангес'
    assert result['lex1p23614'][0]=='Тело Бакса Нгордаксснанга'
    print(tag,dict(totals))
    return int(read(path/'homeL.txt').split()[0]),result


if __name__=='__main__':
    samples=dict(check(k) for k in sys.argv[1:])
    assert set(samples)=={160,192} and samples[160]==samples[192]

"""Replay the same real coin descriptions at both viewport widths, including old mixed text."""
import hashlib
import re
import sys
from common import W, enc, read
from screens import verify_finished, verify_overlay
from test_adventure_text import initial
from test_coin_cards import recorded

def check(tags):
    _,g,_,f=initial()
    cards=results=None
    widths=set()
    for tag in tags:
        assert tag.isalnum()
        p=W/'screens'/tag
        verify_finished(p)
        verify_overlay(p)
        data=[r.split('\t') for r in read(p/'coinproof.txt').splitlines() if r]
        source=[r[2] for r in data[1:-1]]
        # Do not silently drop a troublesome combination on a random character reroll.
        assert len(source)==len(set(source))==69
        key=hashlib.sha256(enc('\n'.join(source)+'\n')).hexdigest()
        assert key=='61f31229f4946be57a33836d39833ab0f65ccedc4398b9c4892be79d4ba9c085',key
        if cards is None:
            cards=source
            results=[f('item_desc',s) for s in cards]
            for raw,shown in zip(cards,results,strict=True):
                assert shown and not re.search('[a-zA-Z]',shown), (raw,shown)
                assert shown.count('На лицевой стороне')==shown.count('На оборотной стороне')==1
                assert shown.count('Год чеканки — 30.')==1
            for key,expected in [('изображение of люкs.', 'На лицевой стороне — люки.'),
                                 ('two наконечник стрелы баллистыs.', 'изображение двух наконечников стрел баллисты.')]:
                assert any(key in a and expected in b for a,b in zip(cards,results,strict=True)),key
        assert source==cards
        widths.add(recorded(p,cards,results,g,f,None))
    assert widths=={160,192},widths

if __name__=='__main__':
    check(sys.argv[1:])

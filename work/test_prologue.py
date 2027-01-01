"""Replay a siege warning from the introductory Adventure tutorial."""

import re
import sys

from common import W, read
from evidence import Evidence
from test_adventure_text import initial


def original():
    # A rare intro recorded before the fix. Names and the two role labels
    # are supplied by the game. The rest of the tutorial varies by hero.
    text=read(W/'screens/playFieldN2/advOk.txt')
    body=' '.join(s.strip() for s in text.split('\n')[12:16])
    assert body.count('the гоблин')==2 and 'пощадят.' in body
    return body.split('пощадят.')[0]+'пощадят.'


def variants():
    _,_,_,f=initial()
    src=original().split(' никого')[0]
    for mask in range(4):
        base=src.replace('the гоблин Дамсто',('the ' if mask&1 else '')+'человек Дамсто')
        base=base.replace('the гоблин Пебу',('the ' if mask&2 else '')+'эльф Пебу')
        result=f('siege_opening',base)
        assert not re.search('[a-zA-Z]',result)
        assert 'Войска человека Дамсто Ныркобеспощаднова' in result and 'эльф Пебу Щеподушев. Они' in result
        assert len(base.split())==len(result.split())
        assert not f('siege_opening',result)
    assert not f('siege_opening','Командир сказал «'+src+'».')
    assert not f('siege_opening',src.replace('the гоблин','the unknown'))
    assert '«Туман»' in f('siege_opening',src.replace('Пебу','Пебу «Туман»'))


def live(tag):
    test=Evidence(tag)
    w,h,rows=test.snap('siege')
    test.expect('Режим приключений' in rows[7],'title')
    visible=[s.strip() for s in rows[11:15] if re.search('[а-яё]{3}',s)]
    required=('Мирный город Тибамтеккуд в опасности! Войска гоблина Дамсто Ныркобеспощаднова '
              'выступили в поход. Во главе армии стоит гоблин Пебу Щеподушев. Они никого не пощадят.')
    test.expect(' '.join(visible)==required,'visible text',visible)
    test.expect(max(map(len,visible))<=57,'overflow')
    test.expect(any('Перед дорогой освоим основы управления.' in s for s in rows[14:24]),'tutorial')
    test.expect(any('Хорошо' in s for s in rows[16:28]),'button')
    for name in ('openingWords','siegeWords'):
        captured=test.raw(name)
        test.expect(captured.startswith('Режим приключений\nbox\t0\t57\n'),name,'layout')
        test.expect('Перед дорогой освоим основы управления.' in captured,name,'unchanged follow-up')
    test.expect('world dungeonmode/Default' in test.raw('status'),'return')
    assert test.result('prologue')
    return w,h


if __name__=='__main__':
    variants()
    assert {live(arg) for arg in sys.argv[1:]}=={(160,66),(192,67)}

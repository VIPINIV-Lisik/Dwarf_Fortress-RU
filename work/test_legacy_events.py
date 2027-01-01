"""Replay old English-world event names and two versions of the same ceremony."""

import collections
import re

from common import REP, W
from history_rows import page_file
from leg_corpus import Page
from test_grammar import lua_init
from test_legoffline import page_renderer


def check():
    lua,_,g,h=lua_init()
    render=page_renderer(lua)
    temp=REP/'legacy_events'
    temp.mkdir(parents=True,exist_ok=True)
    stats=collections.Counter()
    for name in ('lex2p8','lex9p0'):
        source=W/'screens/enPocket4'/(name+'.txt')
        target=temp/source.name
        target.write_bytes(render(page_file(source).read_bytes().replace(b'\r',b''),h[b'translate']))
        for old,new in zip(Page(source).paras,Page(target).paras,strict=True):
            if 'shooting of' in old.text:
                assert 'гоблин Боса' in new.text and 'дварф Эдзул' in new.text
                assert 'ранним летом 27 года' in new.text,new.text
                assert 'Предупреждённые Ады' in new.text and 'Приглаженная Дюна' in new.text
                if 'featured' in old.text:
                    assert 'костюмы и знамёна' in new.text and '«Роскошный локон»' in new.text
                    stats['ceremony']+=1
                else:
                    assert '«Земное Празднество»' in new.text
                    stats['story']+=1
            elif 'Участники —' in old.text or 'Нападающий —' in old.text:
                stats['event']+=1
            elif 'Age of Roc' in old.text:
                stats['age']+=1
                assert 'Эпоха руха и титана холмов' in new.text
            else:
                continue
            assert not re.search('[a-zA-Z]',new.text),new.text
            assert old.links==new.links and collections.Counter(re.findall(r'\d+',old.text))==collections.Counter(re.findall(r'\d+',new.text))
    print('Guarded event phrases',dict(stats))
    assert stats['ceremony']==2 and stats['story']>=1 and stats['event']>=4 and stats['age']==1


if __name__=='__main__':
    check()

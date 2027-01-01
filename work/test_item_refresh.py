"""A steady item card must not flash the old description on a native refresh."""

import re
import sys

from common import W, read
from screens import verify_finished, verify_overlay

DRESS='Это платье из шёлка гигантского пещерного паука.'
NORMAL=DRESS+' Цвет нити — серебряный. Использован краситель из коры гранатового дерева. На поверхности капли воды.'


def item_text(p):
    header,*body=read(p).split('\n')
    assert 'mode/ViewSheets/ITEM' in header,(p.stem,header)
    w=int(header.split()[0])
    lines=[row[w-96:w-40].rstrip() for row in body[10:16]]
    return w,' '.join(' '.join(lines).split())


def stable(trial):
    folder=W/'screens'/trial
    verify_overlay(folder)
    assert 'dyeprobe' not in read(folder/'plan.txt')
    verify_finished(folder)
    memory=folder/'cardmemory.txt'
    state=[]
    if memory.is_file():
        state=[line.split('\t') for line in read(folder/'cardmemory.txt').split('\n') if line]
        assert len(state)==120 and len({(line[1],line[3]) for line in state})==1
        assert {line[2] for line in state}=={'0','54'},'native refresh was not observed'
    expected=NORMAL
    if (folder/'packed.txt').exists():
        from test_adventure_text import initial
        _,_,_,f=initial()
        expected=f('item_desc',state[0][3])
        assert expected.startswith('Это рюкзак из кожи ') and not re.search('[a-zA-Z]',expected),expected
        assert item_text(folder/'packed.txt')[1]==expected
    bad=[]
    for i in range(120):
        w,s=item_text(folder/('card'+str(i)+'.txt'))
        if s!=expected:
            bad.append(i)
    print(trial,w,'columns, unexpected frames:',len(bad),bad[:14])
    if not bad:
        assert state,'missing native refresh evidence'
    return w,bad


if __name__=='__main__':
    tests=[stable(k) for k in sys.argv[1:]]
    assert tests and not any(bad for _,bad in tests),'description changed on an untouched card'
    if len(tests)>1:
        assert {k for k,_ in tests}=={160,192}

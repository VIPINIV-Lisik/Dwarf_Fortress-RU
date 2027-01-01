"""Compare captions against full site lists by ID, even when native names repeat."""

import collections
import re
import sys

from common import W, dec, read
from history_rows import glob_pages, page_file
from test_grammar import lua_init
from test_subjects import name, records

# Each probe ran on the same saved world as the reference, not its new generation.
CASES={n:f'playSite110R{n}' for n in range(46,52)}


def check(cases):
    L,_,g,h=lua_init()
    total=0
    duplicates=0
    regions=0
    mismatches=[]
    unknown=[]
    for n in cases:
        trial=CASES[n]
        data=records(n)
        sites={x[1]:x for x in data if x[0]=='site'}
        ui={x[1]:x[2] for x in data if x[0]=='ui'}
        source=W/'screens'/trial
        assert 'test finished' in read(source/'status.txt')
        assert len(ui)==len(list(glob_pages(source, 'lex2p*.txt')))>0,trial
        counts=collections.Counter(x[2] for x in sites.values())
        for index,id in ui.items():
            raw=sites[id]
            with page_file(source/f'lex2p{index}.txt').open('rb') as f:
                header=dec(f.readline().strip())
            match=re.fullmatch(r'(.+?), ["«](.+)["»], (.+)',header)
            if not match:
                unknown.append((trial,index,header,raw[:4]))
                continue
            assert raw[2].lower()==match[1].lower(),(trial,id,raw,header)
            total+=1
            if counts[raw[2]]>1:
                duplicates+=1
            value=g[b'generated_name'](name(L,raw))
            translated=dec(value) if value else ''
            if translated!=match[2]:
                mismatches.append((trial,index,id,raw[3],raw[9],match[2],translated))
        area={r[1]:r for r in data if r[0]=='region'}
        positions={r[1]:r[2] for r in data if r[0]=='map'}
        assert len(positions)==len(list(glob_pages(source, 'lex5p*.txt')))>0,trial
        for index,id in positions.items():
            raw=area[id]
            with page_file(source/f'lex5p{index}.txt').open('rb') as f:
                header=dec(f.readline().strip())
            match=re.fullmatch(r'(.+?), ["«](.+)["»]',header)
            assert match and raw[2].lower()==match[1].lower(),(trial,id,raw,header)
            regions+=1
            text=dec(g[b'generated_name'](name(L,raw)) or b'')
            if text!=match[2]:
                mismatches.append(('region',trial,index,id,raw[3],raw[9],match[2],text))
    print('Sites',total,'regions',regions,'repeated native names',duplicates,'unmatched',len(unknown),'wrong',len(mismatches))
    assert not unknown,unknown[:4]
    assert not mismatches,mismatches[:8]
    if set(cases)==set(CASES):
        assert duplicates


if __name__=='__main__':
    check(list(map(int,sys.argv[1:])) or list(CASES))

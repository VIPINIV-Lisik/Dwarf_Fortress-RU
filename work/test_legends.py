"""Compare visible pages against original pages from the same world, link by link."""

import collections
import json

from common import REP, W
from history_rows import glob_pages
from leg_corpus import verify

CASES = (
    ('l1h','plainEvents',45,1954,4831),
    ('l2h','midNative',69,1633,3504),
    ('l3h','l3Native',84,4180,9520),
    ('l4h','l4Native',94,4537,10340),
)

def check():
    count=collections.Counter()
    for trial,reference,n,paragraphs,links in CASES:
        def fileset(k):
            return {p.name for p in glob_pages(W/'screens'/k)}
        assert len(fileset(trial))==n and fileset(trial)<=fileset(reference),trial
        verify(trial,reference)
        summary=json.loads((REP/trial/'summary.json').read_text('utf8'))
        assert [summary[k] for k in ('pages','paragraphs','links')]==[n,paragraphs,links]
        for k in ('linkdiffs','tagleaks','mismatchlen','headlatin','overflow','latin','unique_miss'):
            assert not summary.get(k),(trial,k,summary.get(k))
        count.update(summary)
    print('Legends:',count['pages'],'pages,',count['paragraphs'],'paragraphs,',count['links'],'links')

if __name__=='__main__':
    check()

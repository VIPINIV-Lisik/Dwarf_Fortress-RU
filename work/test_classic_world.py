"""Verify isolated classic -gen exports and their later opening in graphical Legends."""

import json
import re
import sys

from common import REP, W, digest, read, savejson
from leg_corpus import Page
from world_check import LAB, exported_seeds


def inspect(name):
    source=LAB/name
    info=json.loads((source/'qa/generation.json').read_text('utf8'))
    assert info['classic'] and info['kind'] in ('english','dfhack','full')
    assert name.endswith(info['kind']) and info['seed']==95482 and info['param']=='SMALL ISLAND'
    assert info['rc']==0 and info['world_size']>0 and info['template'] is None
    phases=[info['times'][key] for key in ('started','parameters','image_exported','world_file','exported')]
    assert phases==sorted(phases) and phases[-1]<=info['elapsed']
    assert b'[USE_CLASSIC_ASCII:YES]' in (source/'prefs/init.txt').read_bytes()
    prefix='region'+str(info['world'])
    params=(source/(prefix+'-world_gen_param.txt')).read_bytes()
    assert info['exported_seeds']==exported_seeds(params) and b'[END_YEAR:250]' in params
    for suffix in ('-detailed.bmp','-world_history.txt','-world_sites_and_pops.txt'):
        assert any(p.endswith(suffix) and (source/p).stat().st_size>0 for p in info['exports'])
    local=W/('leanqa_world_'+name)
    assert b'[USE_CLASSIC_ASCII:NO]' in (local/'prefs/init.txt').read_bytes()
    def hashes(p):
        return {f.relative_to(p):digest(f) for f in p.rglob('*') if f.is_file() and f.suffix!='.log'}
    saved=source/'save'/prefix
    other=local/'save'/prefix
    assert (saved/'world.dat').stat().st_size==info['world_size']
    original=hashes(saved)
    assert original==hashes(other)
    d=W/'screens'/('read'+name)
    summary=json.loads((d/'summary.json').read_text('utf8'))
    assert summary['rc']==666 and summary['trial']==d.name
    status=read(d/'status.txt')
    assert status.strip().endswith('test finished') and 'homeL legends/Default' in status
    assert not re.search('ERROR|timeout|timed out',status,re.I)
    assert not re.search(r'ru-local: |stack traceback|[.]lua:\d+:',read(d/'stderr.log'))
    p=Page(d/'lex1p0.txt')
    assert p.title in read(d/'opened1p0.txt') and p.paras
    assert not re.search('[a-zA-Z]',p.title)
    assert all(not re.search('[a-zA-Z]',a.text) for a in p.paras)
    return dict(case=name,seconds=info['elapsed'],bytes=info['world_size'],files=len(original),
                paragraphs=len(p.paras),sha256=digest(saved/'world.dat'),seeds=info['exported_seeds'])


if __name__=='__main__':
    labels=sys.argv[1:] or ['classicA','classicB']
    assert all(n.isalnum() for n in labels)
    records=[inspect(label+variant) for label in labels for variant in ('english','dfhack','full')]
    savejson(REP/'classic-worlds.json',records)
    print('Classic exports reopened in graphical Legends:',len(records),
          'paragraphs:',sum(r['paragraphs'] for r in records),'unchanged files:',sum(r['files'] for r in records))

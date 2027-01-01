"""Evidence of generation, saving, return to title, reload and a live Legends page."""

import json
import re
import sys

from common import REP, W, digest, read, savejson
from leg_corpus import Page


def verify_menu(trial,years):
    d=W/'screens'/trial
    assert re.fullmatch('gameWorld[0-9]+[A-Za-z0-9]+',trial)
    def s(name):
        return read(d/(name+'.txt'))
    status=s('status')
    info=json.loads((d/'summary.json').read_text('utf8'))
    assert info['rc']==666 and info['trial']==trial and status.strip().endswith('test finished')
    marks=('worlding new_region','worldDone new_region','saved title','savedList title',
           'mode choose_game_type','homeL legends/Default','leg lex1p0','opened1p0 legends/')
    order=[status.index(x) for x in marks]
    assert order==sorted(order) and not re.search('ERROR|timeout|timed out',status,re.I)
    log=read(d/'stderr.log')
    assert all(t not in log for t in ('ru-local: ','stack traceback','chronicle.lua:','legends.lua:'))
    assert f"simple_history\t{ {50:1,250:3}[years] }\n" in s('worldopts')
    page=s('worldDone')
    world=re.search(r'Мир (.*?) \(«(.*?)»\)',page)
    age=re.search(r'^ *([А-ЯЁ][а-яА-ЯёЁ «»\-]+), год '+str(years)+r' *$',page,re.M)
    assert world and age,(trial,years)
    hf=int(re.search(r'Исторические личности: (\d+)',page)[1])
    events=int(re.search(r'всего событий — (\d+)',page)[1])
    assert hf>0 and events>0 and 'Сохранить мир' in page
    assert 'Новая игра в существующем мире' in s('savedList')
    assert 'историю мира '+world[2] in s('homeL')
    shown=int(re.search(r'Исторические личности +(\d+)',s('homeL'))[1])
    assert 0<shown<=hf
    bio=Page(d/'lex1p0.txt')
    assert bio.title in s('opened1p0') and bio.paras
    wrong=[p.text[:120] for p in bio.paras if re.search('[a-zA-Z]',p.text)]
    assert not wrong,wrong[:4]
    worlds=[p for p in (W/f'leanqa_empty_{trial}'/'save').glob('region*/world.dat') if p.stat().st_size>0]
    assert len(worlds)==1
    result=dict(years=years,age=age[1],world=world[1],name=world[2],events=events,figures=hf,listed=shown,paragraphs=len(bio.paras),
                file=worlds[0].relative_to(W).as_posix(),world_sha256=digest(worlds[0]))
    print(trial,result)
    savejson(REP/f'world-{trial}.json',result)


if __name__=='__main__':
    args=sys.argv[1:] or ['gameWorld50C','gameWorld250A']
    assert len(args)==2
    for trial,years in zip(args,[50,250]):
        verify_menu(trial,years)

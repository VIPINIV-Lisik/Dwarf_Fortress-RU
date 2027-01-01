"""Emit an ASCII --plan argument for a fresh, unsaved world-generation check."""
from common import W, enc
import sys

BIOMES='Marsh Desert Forest Mountain Ocean Glacier Tundra Meadow Hills'.split()
LIMITS={'Midlands':177,'Altitude':178,'Highlands':179,'Rain':180,
        'Drain':183,'Wild':186,'Volcanism':189}
# A small map gives a reproducible limit on available cells. Each entry
# specifies a preset row, option index, target value and other edits to
# keep an unrelated, earlier rejection from masking the intended one.
FEATURES={
    'Peaks':(30,78,200,((18,399),)),
    'Volcanoes':(30,81,200,((78,0),(34,99))),
    'Edge':(33,79,4,((78,0),(80,0),(17,100))),
    'Rivers':(30,147,800,((78,0),(81,0))),
    'MountainCaves':(33,170,800,((78,0),(81,0),(147,0))),
    'OtherCaves':(33,171,800,((78,0),(81,0),(147,0),(170,0))),
    'Subregions':(33,151,1,((78,0),(81,0),(147,0))),
    'HighSavagery':(33,37,100,((78,0),(81,0),(147,0),(170,0),(171,0))),
    'Cities':(33,175,300,((78,0),(81,0),(147,0),(170,0),(171,0),(176,0))),
}
CHOICES=[*BIOMES,*LIMITS,*FEATURES,'Settings']

def option(i,value,capture=False):
    offset=max(0,min(i-4,175))
    y=10+3*(i-offset)
    codes=' '.join(str(ord(x)) for x in str(value))
    setup=[f'scrollgen {offset}','wait 22']
    if capture:
        setup+=['snap limits']
    setup+=[f'hover 69 {y}','wait 18',f'click 69 {y}','wait 12']
    if capture:
        setup+=['snap editing']
    setup+=['typebytes 0 0 0 0 0 '+codes,'wait 16']
    if capture:
        setup+=['snap typed']
    setup+=['key SELECT','wait 20']
    return setup

def plan(name,wide=False):
    if name not in CHOICES:
        raise ValueError('Choose one of '+' '.join(CHOICES))
    source=W/'testplans/floraGrow.txt'
    prefix=source.read_text('ascii').split('snap basic')[0]
    if wide:
        prefix=prefix.replace('78 36','94 36').replace('79 22','95 22')
    parameters='152 63' if wide else '118 62'
    start='137 63' if wide else '105 62'
    parts=prefix.splitlines()+['snap basic','click '+parameters,'until new_region/Advanced 150',
                              'untiltile 4 10 text 240','wait 38','snap advanced']
    if name=='Settings':
        steps=(W/'testplans/tryWorld5.txt').read_text('ascii').split('fields params')[1]
        return parts+['fields params']+steps.strip().splitlines()
    if name in FEATURES:
        preset,idx,limit,edits=FEATURES[name]
        parts+=['hover 31 6','wait 9','click 31 6','wait 18','snap openList',
                f'hover 12 {preset}','wait 9',f'click 12 {preset}','wait 16','snap pocket',
                'fields selected']
        for field,value in edits:
            parts+=option(field,value)+[f'snap param{field}']
    # Suppress the three unrelated elevation minima before forcing a
    # specific failure. Defaults can reject maps before the intended check.
    target=LIMITS.get(name)
    if name not in FEATURES:
        offset,y=(175,10+3*(target-175)) if target else (109+3*BIOMES.index(name),40)
    parts+=['scrollgen 175','wait 22']
    for i in (177,178,179):
        if i!=target:
            row=str(10+3*(i-175))
            parts+=['hover 68 '+row,'wait 5','click 68 '+row,'wait 12',
                    'typebytes 0 0 0 0 0 48','wait 8','key SELECT','wait 9']
    caption=' '.join(map(str,enc('Продолжить')))
    if name in FEATURES:
        parts+=['snap minCleared']+option(idx,limit,True)
        attempts=2400 if name=='Cities' else 920
    else:
        parts+=['snap minCleared',f'scrollgen {offset}','wait 22','snap limits',
            f'hover 69 {y}','wait 18',f'click 69 {y}','wait 12','snap editing',
            'typebytes 0 0 0 0 0 54 54 48 52 57','wait 16','snap typed','key SELECT','wait 20']
        attempts=460
    return parts+['snap changed','fields changedFields','hover '+start,'wait 15',
        'click '+start,'wait 40','snap loading',f'untilcaption 12 {attempts} '+caption,
        'wait 34','snap rejected','fields rejection','hover 29 15','wait 14',
        'click 29 15','wait 55','snap afterAbort','fields afterFields','quit']

if __name__=='__main__':
    args=sys.argv[1:]
    if len(args) not in (1,2) or args[1:] not in ([],['wide']):
        raise SystemExit('usage: terrain_plan.py ('+'|'.join(CHOICES)+') [wide]')
    print(';'.join(plan(args[0],bool(args[1:]))))

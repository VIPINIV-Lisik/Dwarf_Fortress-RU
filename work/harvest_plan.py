"""Emit an ASCII --plan argument for a disposable copy of QA world 91."""

import sys

from common import W

HEIGHTS={'PLANT':1368,'SEEDS':1056,'PLANT_GROWTH':2400}
CARDS={
    'PLANT':('P/BUCKWHEAT','P/ONION','P/BLUEBERRY','P/WHITE_MILLET',
             'P/TOMATO','P/CABBAGE','P/WALNUT','P/EGGPLANT'),
    'PLANT_GROWTH':('G/BLUEBERRY/2','G/ONION/2','G/BUCKWHEAT/0','G/WALNUT/1',
                    'G/GRAPE/2','G/CRANBERRY/2','G/FEATHER/0','G/APPLE/1',
                    'G/APPLE/2','G/MANGROVE/2','G/TOMATO/2','G/EGGPLANT/2'),
    'SEEDS':('S/BUCKWHEAT','S/ONION','G/OAK/2','G/WALNUT/3','S/CHICKPEA',
             'S/RICE','S/PEA','S/MUSHROOM_HELMET_PLUMP','S/STRING_BEAN',
             'G/ALMOND/2','S/RED_BEAN','S/CASHEW','S/OAK'),
}
BAGS={'SEEDS':tuple('saved/'+str(i) for i in (135,119,93,134,128,125))}
CASES=('pages','singles','cards','bags','refresh','wrap')


def plan(case,wide=False):
    assert case in CASES
    path=W/'testplans'/('fortBuildMenuWide.txt' if wide else 'fortBuildMenu.txt')
    commands=path.read_text('ascii').split('snap rFort')[0].splitlines()
    mode='singles' if case=='singles' else 'all'
    commands+=['snap rFort','harvestsample things '+mode]
    start=['key D_STOCKS','wait 12','closehelp','wait 10']
    commands+=start+['snap stock','stockdump contents']
    x=101 if wide else 69
    def tab(kind):
        return ['harvesttab '+kind,'wait 10','click 13 7','wait 12']
    if case in ('pages','singles'):
        for kind,height in HEIGHTS.items():
            commands+=tab(kind)
            for offset in [*range(0,height-48,48),height-48]:
                commands.append(f'harvestpage {kind} {offset}')
    else:
        sets=CARDS
        if case=='bags':
            sets=BAGS
        if case=='refresh':
            sets={'SEEDS':('S/BUCKWHEAT',)}
        if case=='wrap':
            sets={'SEEDS':BAGS['SEEDS'][:1]}
        n=0
        for kind,keys in sets.items():
            for key in keys:
                if n:
                    commands+=['key LEAVESCREEN','wait 10']+start
                commands+=tab(kind)+[f'harvestpick stock{n} {key}','wait 19',
                                      f'untiltile {x} 7 text 12','wait 5']
                if case!='wrap':
                    commands.append(f'cardframe card{n}')
                if case in ('wrap','bags'):
                    commands+=[f'fortparent link{n}',f'click {x+44} 20','wait 20',
                               f'untiltile {x} 7 text 12','wait 5']
                    if case=='wrap':
                        commands.append('cardframe card0')
                    else:
                        commands+=[f'snap parent{n}',f'game box{n} view_sheets']
                n+=1
        if case in ('refresh','wrap'):
            commands+=[f'cardframe card{i} steady' for i in range(1,120)]
    return commands+['quit']


if __name__=='__main__':
    args=sys.argv[1:]
    if not args or args[0] not in CASES or args[1:] not in ([],['wide']):
        raise SystemExit('usage: harvest_plan.py ('+'|'.join(CASES)+') [wide]')
    print(';'.join(plan(args[0],bool(args[1:]))))

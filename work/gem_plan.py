"""Emit an ASCII --plan argument for a disposable copy of QA world 91."""

import sys

from common import W

KINDS=('ROUGH','SMALLGEM','GEM')


def plan(case,wide=False):
    mode={'stocks':'series','cards':'shape','stacks':'pile','refresh':'shape'}[case]
    path=W/'testplans'/('fortBuildMenuWide.txt' if wide else 'fortBuildMenu.txt')
    commands=path.read_text('ascii').split('snap rFort')[0].splitlines()
    commands+=['snap rFort','gemsample stones '+mode]
    start=['key D_STOCKS','wait 12','closehelp']
    def tab(kind):
        return ['gemtab '+kind,'wait 9','click 15 7','wait 9']
    if case=='refresh':
        commands+=start+['wait 8']+tab('GEM')
        x=144 if wide else 112
        commands+=[f'click {x} 19','wait 16',f'untiltile {x-43} 7 text 12','cardframe card0']
        commands+=[f'cardframe card{n} steady' for n in range(1,120)]
    elif case=='stocks':
        commands+=start+['wait 9']
        for kind in KINDS:
            commands+=tab(kind)
            for offset in [*range(0,721,48),732]:
                key=kind+str(offset)
                commands.append(f'gemrows r{key} {kind} {offset} p{key}')
        commands+=['key LEAVESCREEN','wait 12']
        for i in range(2):
            commands+=[f'samples facets sent{i} {15*i} {15*i+15}',
                       'wait 9','key D_ANNOUNCE','wait 15']
            if i==0:
                commands+=['closehelp','wait 14']
            commands+=[f'snap msg{i}','key LEAVESCREEN','wait 12']
    else:
        n=0
        stacks=case=='stacks'
        # Narrow lists without a scroll bar place the eye two cells farther right.
        x=(144 if wide else 112)+(2 if stacks else 0)
        for kind in KINDS:
            for j in range(6 if stacks else 9):
                if n:
                    commands+=['key LEAVESCREEN','wait 9']
                commands+=start+['wait 8']+tab(kind)
                offset=6 if j==8 else 0
                y=13+(j//2)*9+(j%2)*3 if stacks else 13+j*6-offset
                if offset:
                    # After scrolling, wait for the displayed rows to change.
                    # The stock model can already point at the next item.
                    commands+=[f'gemrows list{n} {kind} {offset} stock{n}']
                else:
                    op='fortstockrows' if stacks else 'gemrows'
                    commands+=[f'{op} list{n} {kind} 0','wait 13',f'snap stock{n}']
                commands+=[f'click {x} {y}','wait 19',f'untiltile {x-(45 if stacks else 43)} 7 text 12',
                           'wait 5',f'cardframe card{n}']
                n+=1
    return commands+['quit']


if __name__=='__main__':
    args=sys.argv[1:]
    if not args or args[0] not in ('stocks','cards','stacks','refresh') or args[1:] not in ([],['wide']):
        raise SystemExit('usage: gem_plan.py (stocks|cards|stacks|refresh) [wide]')
    print(';'.join(plan(args[0],bool(args[1:]))))

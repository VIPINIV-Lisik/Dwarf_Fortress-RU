"""Main menu. Compare full labels, ranges, input names and stable binding IDs.

Pass current:control:interaction for each resolution. Capture with the
options UI plans, using identical clean preferences on each side.
"""

import re
import sys

from common import BUILD, rows
from evidence import Evidence
from screens import verify_overlay

# Native parameter order in DF 53.18. Keep the leading indent on child choices.
VIDEO = (
    'Scale interface to fit grid height/width',
    ' Desired grid width for scaling (default = 170)',
    ' Desired grid height for scaling (default = 64)',
    ' Interface scaling percentage if not fitting width',
    'Initial window width (if windowed)',
    'Initial window height (if windowed)',
    'Window is resizable (takes effect on restart)',
    'Maximum interface percentage (not counting minimap/elevation)',
    'Graphical FPS cap (default 50)',
    'Use Classic ASCII glyphs',
    'Scaling mode',
)
GAME = (
    'Display all errorlogs on screen',
    'Portable mode',
    'Autosave frequency',
    'Autosave the game after embark',
    'Pause after every autosave',
    'Pause after loading',
    'Announcements show oldest first',
    'Confirmation window for all embarks',
    'Prepare carefully embark confirmation',
    'Show tunnels on world map',
    'Enable temperature',
    'Enable weather',
    'Enable caveins',
    'Enable artifact moods',
    'Enable testing arena (on next title)',
    'Walking spreads spatter',
    'Walking spreads spatter (adv mode)',
    'Keyboard cursor enabled',
    'Log world generation map rejects',
    'Enable multithreading',
    'Default embark width',
    'Default embark height',
    'Default high traffic path cost',
    'Default normal traffic path cost',
    'Default low traffic path cost',
    'Default restricted traffic path cost',
    'Storage path decrease (# of contained item cap)',
    'Storage path decrease (seed bag combine)',
    'Storage path decrease (bucket combine)',
    'Storage path decrease (barrel combine)',
    'Storage path decrease (bin combine)',
    'Population cap',
    'Strict population cap (includes births)',
    'Baby+child cap',
    'Baby+child cap (percentage of total)',
    'Visitor cap',
    'Cull dead units at',
    'Seed cap (per species)',
    'Total seed cap',
    'Engravings start obscured',
    'Show improvement quality in item names',
    'Show numeric liquid levels',
    'Show up/down arrows on ramps at current elevation',
    'Number of lower elevation layers to show',
    'Show all historical events in engravings etc.',
    'Nickname position (fort mode)',
    'Nickname position (adv mode)',
    'Nickname position (legends mode)',
    'Grazing coefficient (higher = less grass)',
    'Show frames-per-second',
    'Game frames-per-second cap (default 100)',
    'Key hold milliseconds before repeat',
    'Milliseconds for each key repeat',
    'Number of key repeats before accelerating',
    'Maximum key repeat acceleration multiplier',
    'Milliseconds interface shutdown after recenter',
    'Milliseconds between macro instructions',
    'Compressed saves (recommended!)',
    'Maximum embark dimension',
    'Display worn clothing dyes (fort mode)',
    'Display worn clothing dyes (adv mode)',
    'Classic varied ground tiles',
    'Show rectangle dimensions',
    'Horizontal keyboard scroll tiles',
    'Horizontal keyboard scroll tiles (fast)',
    'Vertical keyboard scroll tiles',
    'Vertical keyboard scroll tiles (fast)',
    'Horizontal keyboard scroll tiles (world)',
    'Horizontal keyboard scroll tiles (world, fast)',
    'Vertical keyboard scroll tiles (world)',
    'Vertical keyboard scroll tiles (world, fast)',
)
# The right-hand button cycles REPLACE_FIRST, REPLACE_ALL, CENTRALIZE.
NICKS = ('Вместо имени', 'Только прозвище', 'Между именем и фамилией')
KEYCAP = {'Home':'Home','Delete':'Delete','Up':'Вверх','At':'@','Space':'Пробел'}
PAGES = (('cmd','common','ck',341,0), ('type','text','tk',92,3))


def recorded_label(trial, key, current):
    """Keep the original screen and the current, more specific label under test."""
    if trial not in ('fortOptions107K', 'fortOptionsWide107K', 'opt114BMenuS', 'opt114BMenuW'):
        return current
    if key=='Storage path decrease (bin combine)':
        assert current=='На сколько клеток считать ящик с такими же вещами ближе', current
        return 'На сколько клеток считать ларь с такими же вещами ближе'
    match=re.fullmatch(r'(Horizontal|Vertical) keyboard scroll tiles(?: \((world|fast|world, fast)\))?',key)
    if match:
        flags=match[2] or ''
        speed='быстрой ' if 'fast' in flags else ''
        axis='по горизонтали' if match[1]=='Horizontal' else 'по вертикали'
        world=' (мир)' if 'world' in flags else ''
        assert current==f'Шаг {speed}прокрутки клавишами {axis}{world}, клеток',current
        suffix=' карты мира' if world else ''
        return f'Шаг {speed}прокрутки{suffix} {axis}, клеток'
    return current


def labels(t, old, lookup):
    ok=t.expect
    observed=t.table('raw')
    ok(observed==old.table('raw'),'mode or scroll position changed')
    covered={}
    ranges={}
    for tag,kind,offset,total,mode in observed:
        assert kind=='P' and mode in ('0','2')
        keys,top=(VIDEO,16) if mode=='0' else (GAME,7)
        start=int(offset)
        ok(len(keys)==int(total),'unexpected option count',tag,total)
        width,_,lines=t.snap(tag)
        w0,_,baseline=old.snap(tag)
        ok(width==w0,'control size',width,w0)
        for j,key in enumerate(keys[start:start+18]):
            n=start+j
            y=top+j*3
            expected=lookup[key]
            if key=='Walking spreads spatter':
                expected+=lookup[' (fort mode)']
            line=lines[y]
            actual=line[4:65].rstrip()
            ok(actual==recorded_label(t.trial,key,expected),tag,n,expected,actual)
            ok(not re.search(r'[a-zA-Z]|\.\.\.|\bсоб\.',actual.replace('ASCII','')),tag,n,actual)
            value=line[67:].strip()
            before=baseline[y][67:].strip()
            if key.startswith('Nickname position'):
                ok(before=='Заменить начало',tag,n,before)
                before=NICKS[0]
            ok(bool(value) and value==before,tag,n,'value',before,value)
            key_id=(mode,n)
            if key_id in covered:
                ok(covered[key_id]==(actual,value),'overlap',key_id)
            else:
                if actual!=baseline[y][4:65].rstrip():
                    t.stats['changed_options']+=1
                covered[key_id]=(actual,value)
            original=baseline[y+1].strip()
            new=lines[y+1].strip()
            if original:
                m=re.fullmatch(r'Допустимо от (-?\d+) (?:to|до) (-?\d+)',original)
                ok(m and new==f'Допустимо от {m[1]} до {m[2]}',tag,n,original,new)
                ranges[key_id]=new
            else:
                ok(not new,tag,n,'stray range',new)
    ok(len(covered)==82 and len(ranges)==44,'parameter coverage',len(covered),len(ranges))
    t.stats.update(options=len(covered),numeric=len(ranges))
    ok('Звук отключён' in t.raw('audio') and '[SOUND:NO]' in t.raw('audio'),'disabled audio')
    macro=t.snap('macro')[2]
    for i,(key,verb) in enumerate(zip('rpsl',('записи','воспроизведения','сохранения','загрузки'))):
        line=macro[6+i][27:].strip()
        ok('Ctrl+'+key+' для ' in line and verb in line and ' ,' not in line,'macro',key,line)
        t.stats['macros']+=1


def bindings(t, old, lookup):
    ok=t.expect
    for prefix,name,state,size,cat in PAGES:
        records=t.table(name)
        ok(records==old.table(name) and len(records)==size,'native keys or names changed',name)
        covered=set()
        commands=set()
        for start in range(0,size,17):
            tag=prefix+str(start)
            stateinfo=dict(t.table(state+str(start)))
            ok(stateinfo==dict(old.table(state+str(start))),tag,'native state changed')
            ok(int(stateinfo['keybinding_scroll_position_key'])==start
               and int(stateinfo['keybinding_selected_category'])==cat,tag,'wrong page')
            lines=t.snap(tag)[2]
            before=old.snap(tag)[2]
            for j,(idx,number,code,src,key) in enumerate(records[start:start+18]):
                i=start+j
                y=7+3*j
                label=lines[y][27:82].rstrip()
                keycap=lines[y][85:109].rstrip()
                expected=lookup.get(src,src)
                ok(i==int(idx) and label==expected,tag,i,'label',label,expected)
                ok(not re.search(r'\.\.\.|Mwheel|Numpad|\b(?:Up|Down|Left|Right)\b',label+' '+keycap),
                   tag,i,'untranslated fragment',label,keycap)
                ok(keycap==KEYCAP.get(key,lookup.get(key,key)),tag,i,'binding',key,keycap)
                ok(before[y][110:]==lines[y][110:],tag,i,'repeat controls changed')
                ok(before[y][27:82].strip() or not src,tag,i,'empty control label')
                if cat==3 and i>0:
                    char=int(code.split('_A')[1])
                    sample='Пробел' if char==32 else 'Ввести «'+chr(char)+'»'
                    ok(label==f'{sample} (код {char:03})',tag,i,'character',label)
                if i not in covered:
                    if label!=before[y][27:82].rstrip():
                        t.stats['changed_names']+=1
                    if keycap!=before[y][85:109].rstrip():
                        t.stats['changed_keycaps']+=1
                commands.add((number,code))
                covered.add(i)
        ok(len(covered)==size and len(commands)==(277 if cat==0 else 92),'coverage',size,len(covered),len(commands))
        t.stats['rows']+=len(covered)
        t.stats['commands']+=len(commands)


def actions(t,main):
    ok=t.expect
    ok(t.table('common')==main.table('common')==t.table('after'),'key IDs changed after cancellation')
    reference=t.snap('begin')[2]
    for y in (40,43,46):
        for step in (1,2,3):
            current=t.snap(f'nick{y}x{step}')[2]
            ok(current[y][67:].strip()==NICKS[step%3],'wrong nickname choice',y,step,current[y])
            ok(all(current[j]==reference[j] for j in (40,43,46) if j!=y),'affected another mode',y,step)
            t.stats['nickname_clicks']+=1
    for a,b in [('path','discard'),('beforeKeys','postAdd'),('beforeKeys','postEdit')]:
        ok(t.snap(a)[2]==t.snap(b)[2],'cancel changed visible page',a,b)
    edit=dict(t.table('mod'))
    ok(edit['entering_value_str']=='true' and edit['entering_value_index']=='21','wrong numeric field')
    ok(t.snap('editing')[2][20].strip()=='Допустимо от 1 до 16','active range')
    for tag,index,fresh in [('addData','2','true'),('bindData','4','false')]:
        r=dict(t.table(tag))
        ok((r['keybinding_registering_index'],r['keybinding_registering_adding_new'])==(index,fresh),tag,'wrong binding')
    t.stats['cancelled_edits']+=3


def check(spec,lookup):
    main,old,clicks=map(Evidence,spec.split(':'))
    for data in (main,old,clicks):
        verify_overlay(data.path)
    for data in (main,old,clicks):
        assert 'no display match' not in data.raw('status')
    labels(main,old,lookup)
    bindings(main,old,lookup)
    actions(clicks,main)
    main.expect(main.snap('main')[:2]==clicks.snap('back')[:2],'different window sizes')
    main.expect(not old.errors,'control',old.errors[:3])
    return main.result('options') & clicks.result('options-actions')


if __name__=='__main__':
    words=dict(rows('exe_dict',BUILD))
    words.update(rows('dictionary',BUILD))
    result=[check(spec,words) for spec in sys.argv[1:]]
    assert result and all(result)

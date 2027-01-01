"""Read the same DWARF name across the overview, equipment and health tabs."""

import collections
import re
import sys

from common import W, dec, enc, read
from screens import verify_finished, verify_overlay
from test_grammar import lua_init


def draw_checks():
    lua,_,_,h=lua_init()
    render=lua.execute(enc("""
return function(draw,w,sex,native,top,old,nick,editing,id,race,kind,custom)
    local n={has_name=true,type=kind,nickname=nick,first_name='тикут'}
    local unit={id=56,race=572,sex=sex,name=n}
    local v={open=true,unit_overview_customizing=custom,
        unit_overview_entering_nickname=editing,unit_overview_entering_profession_nickname=false,
        viewing_unid=setmetatable({[0]=56},{__len=function() return 1 end}),active_id=id}
    df={unit={find=function(i) if i==56 then return unit end end},
        global={game={main_interface={name_creator={open=false}}},
          world={raws={creatures={all={[572]={creature_id=race}}}}}}}
    dfhack={translation={translateName=function() return native end}}
    local lines={[6]=top,[7]=old}
    local function text(x,y,len)
        assert(x==w-84 and (y==6 or y==7))
        return (lines[y]..string.rep(' ',60)):sub(1,len)
    end
    local edits=0
    local function paint(x,y,from,to)
        assert(x==w-84 and y==7 and from==old)
        edits=edits+1
        lines[y]=to
    end
    draw(v,w,66,text,paint)
    draw(v,w,66,text,paint)
    assert(edits<=1 and n.first_name=='тикут' and n.nickname==nick and unit.sex==sex)
    assert(lines[6]==top)
    return lines[7]
end
"""))
    draw=h[b'unit_gloss']
    assert draw is not None
    count=0
    def check(w,sex,old,new=None,nick='',editing=False,uid=56,race='DWARF',kind=0,custom=False,
              title='Тикут Ликотэстил, королева-консорт',native='тикут ликотэстил'):
        nonlocal count
        got=render(draw,w,sex,enc(native),enc(title),enc(old),enc(nick),editing,uid,enc(race),kind,custom)
        assert dec(got)==(new or old),(w,sex,old,new,dec(got))
        count+=1
    m='"Тикут Чернилекружев"'
    f='"Тикут Чернилекружева"'
    for w in (160,192):
        for old in (m,f):
            check(w,0,old,f)
            check(w,1,old,m)
        for kwargs in (dict(nick='Сова'),dict(editing=True),dict(custom=True),dict(uid=48),
                       dict(race='HUMAN'),dict(kind=7),dict(title='Тикут Ликот, королева'),
                       dict(native='Тикут Ликот'),dict(title='Личное имя')):
            check(w,0,m,**kwargs)
        for label in ('"Тикут Лис"','"Не Тикутов"','Тикут Мастеров','"Тикут Синьков" (тест)',
                      '"Тикут Мастеров-второй"','"Тикут Masterов"'):
            check(w,0,label)
        check(w,-1,m)
    print(count,'identity, sex, race, input and repeated render checks OK')


def live(arg,trace=False):
    tag,_,prior=arg.partition(':')
    root=W/'screens'/tag
    verify_finished(root)
    verify_overlay(root)
    fort=tag.startswith('fort')
    if prior:
        verify_finished(W/'screens'/prior)
        assert read(root/'plan.txt')==read(W/'screens'/prior/'plan.txt')
    versions=collections.defaultdict(set)
    stable=collections.defaultdict(set)
    issues=[]
    tab_counts=collections.Counter()
    records=[s.split('\t') for s in read(root/'unitNames.txt').splitlines() if s]
    if fort:
        keys={f'{part}{ch}{i}' for part in ('face','gear') for ch in 'abcdefg' for i in range(24)}
    else:
        keys={f'player{i}' for i in range(48)}|{f'visitor{i}' for i in range(56)}
        keys.update(f'own{part}{i}' for part in 'skills combat social other academic health wounds body traits values likes needs ties gear'.split() for i in range(8))
        keys.update(f'other{part}{i}' for part in ('belongings','state','injuries','describe') for i in range(26))
    assert {r[0] for r in records}==keys and len(records)==len(keys),(tag,len(records))
    for key,uid,active,race,sex,kind,first,nick,native in records:
        assert uid==active and race=='DWARF' and sex in ('0','1') and kind=='0' and not nick,(tag,key,uid,active,race,sex,kind,nick)
        head,*rows=read(root/(key+'.txt')).split('\n')
        w,h=map(int,head.split()[:3:2])
        x=w-84
        assert 'mode/ViewSheets/UNIT/' in head,(tag,key,head)
        tab_counts[head.split('  ',1)[1].split('|')[0]]+=1
        native_label=rows[6][x:].strip().split(', ',1)[0]
        gloss=rows[7][x:].strip()
        assert native_label.lower()==native.lower(),(tag,key,native_label,native)
        m=re.fullmatch(r'"([^ "]+) ([А-ЯЁа-яё]+[ое]в)(а?)"',gloss)
        assert m and m[1].lower()==first.lower(),(tag,key,first,gloss)
        if m[3]!=('а' if sex=='0' else ''):
            issues.append((key,uid,sex,gloss))
        versions[uid].add(gloss)
        stable[uid].add((native,sex,first,m[2]))
    assert len(versions)==(7 if fort else 2) and all(len(v)==1 for v in stable.values()),(tag,stable)
    if fort:
        assert any('Items' in k for k in tab_counts) and any('Overview' in k for k in tab_counts)
    else:
        assert '56' in versions
        assert any('/Skills/Knowledge' in k for k in tab_counts)
        assert any('/Health/Description' in k for k in tab_counts)
        assert any('/Personality/Traits' in k for k in tab_counts)
        if not trace:
            assert versions['56']=={'"Тикут Чернилекружева"'}
            assert 'Оттенока' not in read(root/'academic.txt')
    print(tag,w,'columns, frames',len(records),'units',len(versions),'states',len(tab_counts),'wrong endings',len(issues),issues[:1])
    if not trace:
        assert not issues and all(len(v)==1 for v in versions.values())
    return (fort,w),{'frames':len(records),'views':dict(tab_counts),'errors':len(issues),
                     'labels':{k:sorted(v) for k,v in versions.items()}}


if __name__=='__main__':
    args=sys.argv[1:]
    trace='--trace' in args
    if not trace:
        draw_checks()
    runs=[live(t,trace) for t in args if t!='--trace']
    if len(runs)>=4:
        assert {k for k,_ in runs}=={(f,w) for f in (True,False) for w in (160,192)}

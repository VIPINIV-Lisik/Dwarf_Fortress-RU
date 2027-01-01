"""Check the generated gloss separately from the native name and edited names."""

import re
import sys

from common import W, dec, enc, read
from screens import verify_finished, verify_overlay
from test_grammar import lua_init


def draw_checks():
    lua,_,g,h=lua_init()
    # Only the fields used by the creation name overlay are exposed here.
    render=lua.execute(enc("""
return function(draw,sex,rendered,native,custom,nick,editing,type_id,race_id,creator)
    local n={has_name=true,type=type_id,nickname=nick,first_name='солон'}
    local a={race=572,caste=0,sub_mode=6,entering_name=editing,name=n}
    local race={creature_id=race_id,caste={[0]={sex=sex},[1]={sex=1}}}
    local scr={active_sheet_index=0,csheet={[0]=a,[1]=false}}
    df={viewscreen_setupadventurest={is_instance=function() return true end},
        global={game={main_interface={name_creator={open=creator}}},
          world={raws={creatures={all={[572]=race}}}}}}
    dfhack={translation={translateName=function()return native end}}
    local lines={[10]='  Имя     '..custom,[11]='          '..rendered}
    local function read(x,y,w)
        return (lines[y]..string.rep(' ',60)):sub(x+1,x+w)
    end
    local function paint(x,y,old,new)
        assert(x==10 and y==11 and old==rendered)
        rendered=new
    end
    draw(scr,192,67,read,paint)
    assert(n.nickname==nick and n.first_name=='солон')
    return rendered
end
"""))
    def test(sex,old,expected=None,native='солон эдосригот',displayed='Солон Эдосригот',nick='',editing=False,kind=0,race='DWARF',creator=False):
        got=render(h[b'pack_draw'],sex,enc(old),enc(native),enc(displayed),enc(nick),editing,kind,enc(race),creator)
        assert dec(got)==(expected or old),(sex,old,dec(got),expected)
    for stem in ('Изумомастеров','Пиковершев'):
        m='"Солон '+stem+'"'
        f='"Солон '+stem+'а"'
        for old in (m,f):
            test(0,old,f)
            test(1,old,m)
        for kwargs in (dict(nick='Пламя'),dict(editing=True),dict(creator=True),
                       dict(kind=1),dict(race='HUMAN'),dict(displayed='Новое имя')):
            test(0,m,**kwargs)
        test(-1,m)
    for special in ('"Солон Старший"', '"Солон Иванов-младший"', '"Другое Имянов"',
                    '"Солон Testов"', '"Солон Лисов" (мой герой)', 'Солон Изумомастеров'):
        test(0,special)
    print('28 generated, nicknamed, custom and non-dwarf name cases OK')


def live(tag):
    root=W/'screens'/tag
    verify_finished(root)
    verify_overlay(root)
    samples=[r.split('\t') for r in read(root/'heroNames.txt').splitlines() if r]
    assert len(samples)==96 and len({tuple(r[1:5]+r[6:]) for r in samples})==1
    assert {s[0] for s in samples}=={f'intro{i}' for i in range(24)}|{f'face{i}' for i in range(72)}
    names=set()
    for key,index,race,caste,sex,mode,editing,first,nick,native,gloss in samples:
        assert sex in ('0','1') and editing=='false' and nick==''
        header,*body=read(root/(key+'.txt')).split('\n')
        assert 'setupadventure' in header and body[10][10:52].strip().lower()==native.lower()
        displayed=body[11][10:52].strip()
        match=re.fullmatch('"([^ ]+) ([А-ЯЁа-яё]+[ое]в)(а?)"',displayed)
        assert match and match[1].lower()==first.lower(),(tag,key,displayed,first)
        assert match[3]==('а' if sex=='0' else ''),(tag,key,displayed,sex)
        names.add(displayed)
    assert len(names)==1,(tag,names)
    print(tag,header.split()[0],'columns,',len(samples),'stable frames, sex',sex,names.pop())
    return int(header.split()[0])


if __name__=='__main__':
    draw_checks()
    widths={live(t) for t in sys.argv[1:]}
    if len(sys.argv)>2:
        assert widths=={160,192}

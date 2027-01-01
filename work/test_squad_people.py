"""Definition of an office, military appointment and the citizen's occupation."""

import sys

from common import dec, enc
from evidence import Evidence
from test_grammar import lua_init


def names():
    lua,_,_,tr=lua_init()
    lua.execute(b"dfhack={translation={translateName=function(s,_) return s.native end}}")
    create=lua.eval(b"function(s,n,k) return {name={native=s,nickname=n,type=k}} end")
    label=tr[b'squad_member_label']
    def show(old,native,nick='',kind=0):
        v=label(enc(old),create(enc(native),enc(nick),kind))
        return tuple(map(dec,v)) if isinstance(v,tuple) else dec(v) if v else None
    clipped='Ниш Асдугуз...'
    assert show(clipped,'ниш асдугузол')=='Ниш Асдугузол'
    assert show('Мафол Утирл...','мафол утирликот')==('Мафол','Утирликот')
    for args in [(clipped,'ниш борол'),(clipped,'ниш асдугузол','Ниш'),(clipped,'ниш асдугузол','',7),
                 ('Ниш Асдугузол','ниш асдугузол'),('Имя родово...','имя родовое имя'),
                 (clipped,'ниш асдугузол\nтекст'),(clipped,'ниш асдугузолоченьдлинный'),
                 ('Назначить бойца 2','ниш асдугузол')]:
        assert show(*args) is None,args
    print('Squad name limits, other members, custom labels and editing safeguards OK')


def check(pair):
    trial,control=pair.split(':')
    test,old=Evidence(trial),Evidence(control)
    ok,stats=test.expect,test.stats
    ok(not old.errors,control,old.errors)
    for tag in ('plan','unitNames','workerIDs','shopWorkers','plots','target'):
        ok(test.raw(tag)==old.raw(tag),'different route or selection',tag)
    def screen(tag,session=test):
        width,height,grid=session.snap(tag)
        ok(width==w and height==h,tag,'dimensions')
        return grid
    w,h,_=test.snap('rFort')
    ok((w,h) in ((160,66),(192,67)),w,h)
    ok('verified region1 year 50 sites 108' in test.raw('status'),'wrong fortress')
    for tag,stage in [('nobleHelp','first'),('bothHelp','second')]:
        screen_now=screen(tag)
        before=screen(tag,old)
        rows=[r for r in test.table('guide') if r[0]==stage]
        ok(rows[0][1:]==['P','true','17','20'] and rows[1][1:4]==['B','0','57'],tag,'tutorial')
        ok('счетов. Назначив' in before[20],tag,'missing reproduction')
        for row in rows:
            if row[1]!='W':
                continue
            _,_,panel,_,x,y,link,word=row
            left=w-89+int(x)
            line=screen_now[11+int(y)]
            ok(panel=='0' and link=='-1' and line[left:left+len(word)]==word,tag,x,y,word,line.strip())
            stats['tutorial spans']+=1
        ok('управляющему и счетоводу.' in screen_now[20],tag,'officials')
        ok(any('Хорошо' in r for r in screen_now[26:40]),tag,'close')
    ok('Знак       Биография' in screen('badge',old)[37],'old symbol')
    badge=screen('badge')
    ok('Выбрать знак отряда.' in badge[23] and badge[37][w-62:w-41].split()==['Знак','Фон'],'background')
    unit='Ниш Асдугузол'
    role='командир ополчения'
    job='мастер по дереву'
    caption=unit+', '+role
    for stage in ('start','chief','squad','worker'):
        def row(session):
            result=[r for r in session.table(stage+'Jobs') if r[0]=='830']
            assert len(result)==1
            return result[0]
        u=row(test)
        ok(u==row(old) and u[2:4]==['WOODWORKER',''] and u[7]==unit.lower(),stage,u)
        ok(u[4]==('Woodworker' if stage in ('start','chief') else role),stage,'shown occupation',u[4])
        stats['office stages']+=1
    ok(unit+', '+job in screen('firstPick')[15],'occupation')
    appointment=screen('firstCaptain')
    ok(role.capitalize() in appointment[15] and unit in appointment[15] and
       job in ' '.join(appointment[15:17]).lower(),'different job must stay visible')
    installed=screen('both')
    for y,what,who in [(12,'Лидер экспедиции','Стодир Идтад'),(15,role.capitalize(),unit)]:
        ok(' '.join(installed[y].split())==what+' '+who,'office or duplicate',installed[y])
        if w==192:
            ok(who+', '+what.lower() in screen('both',old)[y],'reproduce duplicate',y)
    ok(dict(test.table('squadState'))['viewing_squad_index']=='0','wrong squad')
    for tag in ('squadMember','namesAgain'):
        now,then=screen(tag),screen(tag,old)
        x=w-21
        ok(then[27][x:x+14]=='Ниш Асдугуз...' and now[27][x:x+14].strip()==unit,tag,'truncated')
        for i in range(2,11):
            y=24+3*i
            ok('Назначить бойца '+str(i) in now[y] and now[y][x-4:]==then[y][x-4:],tag,'open slot',i)
            stats['free positions']+=1
    for tag,uid,actual,race,sex,kind,first,nick,raw in test.table('unitNames'):
        ok(uid==actual=='830' and raw==unit.lower() and nick=='',tag,actual,raw)
        page=screen(tag)
        ok(caption in page[6] and role.capitalize() in page[8] and role.capitalize() in page[24],tag,'rank')
        stats['portraits']+=1
    residents=screen('residents')
    ok(stats['portraits']==2 and unit in residents[16] and role.capitalize() in residents[17],'residents')
    for source in ('workerIDs','shopWorkers'):
        ok(test.table(source)==[['0','830']],source)
    for tag in ('assigned','placesWorks'):
        ok(caption in screen(tag)[12],tag,caption)
    raw=[r[-1] for r in test.table('reportsLog') if 'CANCEL_JOB' in r]
    ok(len(raw)==1 and raw[0].startswith(caption+' cancels ') and raw[0].endswith(' in linked stockpile.'),'job',raw)
    expected=role.capitalize()+' '+unit+' отменяет задание «Изготовить деревянную бочку». На связанном складе нужны брёвна.'
    ok(expected in [s.strip() for s in screen('news')],'cancellation')
    return test.result('squad-duty')


if __name__=='__main__':
    names()
    assert all([check(v) for v in sys.argv[1:]])

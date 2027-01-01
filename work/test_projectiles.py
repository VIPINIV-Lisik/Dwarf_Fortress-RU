"""Russian labels and messages for the Adventure Mode aiming screen."""

import re
import sys

from common import dec, enc
from evidence import Evidence
from test_adventure_text import initial


def cases(f):
    name='тикут ликотэстил'
    options=[
        ('Прицельно метнуть в The королева-консорт Тикут Ликот...',name,55,
         'Прицельно метнуть в супругу короля (Тикут Ликотэстил)'),
        ('Быстро метнуть в The королева-консорт Тикут Ликотэст...',name,55,
         'Быстро метнуть в супругу короля (Тикут Ликотэстил)'),
        ('Прицельно метнуть в The королева-консорт Тикут Ликот...',name,43,
         'Прицельно — Тикут Ликотэстил'),
        ('Быстро метнуть в The генерал Зулбан Кибурмим',None,43,'Быстро — генерал (Зулбан Кибурмим)'),
        ('Прицельно метнуть в The генерал Зулбан Кибурмим',None,43,'Прицельно — генерал (Зулбан Кибурмим)'),
        ('Быстро выстрелить The генерал Зулбан Кибурмим',None,55,
         'Быстро выстрелить в генерала (Зулбан Кибурмим)'),
        ('Быстро выстрелить The генерал Зулбан Кибурмим',None,43,'Быстрый выстрел — Зулбан Кибурмим'),
        ('Прицельно выстрелить The генерал Зулбан Кибурмим',None,43,'Прицельный выстрел — Зулбан Кибурмим'),
        ('Aim carefully and shoot the tangled-зубы фермер',None,55,'Прицельно выстрелить в кривозубого фермера'),
        ('Метнуть в the upturned-нос чистильщик рыбы',None,55,'Метнуть в курносого чистильщика рыбы'),
        ('Прицельно выстрелить The волк',None,55,'Прицельно выстрелить в волка'),
        ('Стрелять The гоблин',None,55,'Выстрелить в гоблина'),
        ('Гладкий микроклиновый пол',name,55,None),
        ('«Стрелять The генерал»',None,55,None),
    ]
    for src,native,limit,want in options:
        got=f('projectile_choice',src,native,limit)
        assert got==want,(src,got,want)
        if got:
            assert len(got)<=limit
    wrong=f('projectile_choice',options[0][0],'зулбан кибурмим',55)
    assert 'Зулбан' not in (wrong or '') and 'Ликотэстил' not in (wrong or '')
    reports=[
        ('You begin to throw the Кирарлимул 30 серебро монета at королева-консорт.',
         'Вы готовитесь метнуть серебряную монету (Кирарлимул, 30) в супругу короля.'),
        ('You begin to throw the железо боевой топор at королева-консорт.',
         'Вы готовитесь метнуть железный боевой топор в супругу короля.'),
        ('You begin to throw the медь щит.','Вы готовитесь метнуть медный щит.'),
        ('Spinning Кирарлимул 30 серебряная монета промахивается по королева-консорту Тикут Ликотэстил!',
         'Вращаясь, серебряная монета (Кирарлимул, 30) пролетает мимо супруги короля (Тикут Ликотэстил)!'),
        ('Spinning железный боевой топор промахивается по генералу Зулбан Кибурмим!',
         'Вращаясь, железный боевой топор пролетает мимо генерала (Зулбан Кибурмим)!'),
        ('You begin to throw the медь щит at the tangled-зубы фермер.',
         'Вы готовитесь метнуть медный щит в кривозубого фермера.'),
        ('Spinning железная булава бьёт генерал Зулбан Кибурмим в левое плечо, ушибая the мышца through the рубаха из свинохвоста!',
         'Вращаясь, железная булава попадает генералу (Зулбан Кибурмим) в левое плечо, ушибая мышцу сквозь рубаху из свинохвоста!'),
        ('Spinning медный щит бьёт генерал Зулбан Кибурмим в правую голень, ушибая the мышца through the штаны из кожи северного оленя!',
         'Вращаясь, медный щит попадает генералу (Зулбан Кибурмим) в правую голень, ушибая мышцу сквозь штаны из кожи северного оленя!'),
        ('You have nothing left to fire.','Боеприпасы закончились.'),
        ('You begin заряжать the медь болт into the железо арбалет с намерением выстрелить в королева-консорт.',
         'Вы заряжаете железный арбалет медным болтом, чтобы выстрелить в супругу короля.'),
        ('You begin заряжать the медь болт into the железо арбалет.',
         'Вы заряжаете железный арбалет медным болтом.'),
        ('You finish заряжать the медь болт into the железо арбалет.',
         'Вы зарядили железный арбалет медным болтом.'),
        ('Вы заканчиваете заряжать the медный болт into the железный арбалет и готовитесь к выстрелу.',
         'Вы зарядили железный арбалет медным болтом и готовы стрелять.'),
        ('You prepare to shoot генерал with the медь болт in the железо арбалет.',
         'Вы целитесь в генерала из железного арбалета (медный болт).'),
        ('Вы готовитесь выстрелить из генерал with the медь болт in the железо арбалет.',
         'Вы целитесь в генерала из железного арбалета (медный болт).'),
        ('You shoot the медь болт at королева-консорт from the железо арбалет.',
         'Вы выпускаете медный болт из железного арбалета в супругу короля.'),
        ('Flying медный болт бьёт генерал Зулбан Кибурмим в верх тела, разрывая the мышца and разрывая the правое лёгкое through the xсвинохвост рубахаx!',
         'Медный болт попадает генералу (Зулбан Кибурмим) в верхнюю часть тела, надрывая мышцу и правое лёгкое сквозь xрубаху из волокон свинохвостаx!'),
        ('The железо арбалет уже готово к выстрелу.','Железный арбалет уже заряжен.'),
    ]
    for src,want in reports:
        got=f('announcement',src,False)
        assert got==want,(src,got,want)
        assert f('announcement',got,False)==got,got
    for s in ['Он прочитал «Spinning» вслух.','Набросок «You begin to throw the меч».']:
        assert f('announcement',s,False)==s,s
    return len(reports)+len(options)


def spatter_edge(lua,commands):
    """The native label on the wounded archer's target used 42 cells."""
    lua.execute(b"df={unit={find=function() return {inventory={}} end}}")
    v=lua.table_from({b'active_id':57,b'viewing_unid':lua.table_from([57]),b'scroll_position_inventory':0})
    for w,h in ((160,66),(192,67)):
        grid=[bytearray(b' '*w) for _ in range(h)]
        x=w-89
        src=enc("брызги of Зулбан Сетеплавов's кровь дварфа")
        assert len(src)==42
        grid[18][x:x+len(src)]=src
        grid[18][x+46]=ord('?')
        grid[19][x:x+13]=enc('Правое лёгкое')
        grid[21][x:x+12]=enc('брызги крови')
        def text(col,y,n):return bytes(grid[y][col:col+n])
        def paint(col,y,old,new):
            assert old==text(col,y,len(old))
            grid[y][col:col+len(old)]=new.ljust(len(old))
        commands[b'worn_gear'](v,w,h,text,paint,None)
        assert text(x,18,46).rstrip()==enc('брызги крови (Зулбан Сетеплавов)'),dec(text(x,18,46))
        assert text(x+46,18,1)==b'?' and text(x,21,12)==enc('брызги крови')


def targeted_frames(t):
    for direction,n in [('C',5),('D',4)]:
        for i in range(1,n+1):
            page=direction+str(i)
            w,h,rows=t.snap('aimPage'+page)
            offset=int(dict(t.table('projectile'+page))['scroll_position_aim_target'])
            yield w,h,rows,page,offset


def replay(t,lua,commands,f):
    lua.execute(b"dfhack={gui={matchFocusString=function(a,b) return a==b end}}")
    focus=b'dungeonmode/AimProjectile'
    a=lua.table_from({b'aim_projectile':lua.table_from({b'open':True,b'aiming_carefully':True}),
                      b'option_list':lua.table_from({b'open':False})})
    checked=set()
    for w,h,rows,page,offset in targeted_frames(t):
        x=w//2-49
        grid=[bytearray(enc(s)) for s in rows]
        def text(col,y,n):return bytes(grid[y][col:col+n])
        def paint(col,y,old,new,*_):
            assert text(col,y,len(old))==old,(col,y,old)
            grid[y][col:col+len(old)]=new.ljust(len(old))
            assert len(grid[y])==w
        draw=commands[b'projectile_draw']
        draw(a,b'dungeonmode/Default',w,h,text,paint)
        assert [dec(bytes(g)) for g in grid]==rows
        draw(a,focus,w,h,text,paint)
        i=0
        for y,src in enumerate(rows):
            out=dec(bytes(grid[y]))
            if 'бросок' not in src:
                assert src==out,(page,y)
                continue
            start=x+5
            end=src.rindex('·')+1
            assert src[:start]==out[:start] and out[end:]==src[end:],(src,out)
            assert 'верх тела' not in out and 'низ тела' not in out and ', ' not in out[start:end],out
            checked.add(offset+i)
            i+=1
    assert checked==set(range(56)),checked
    t.stats['targets']=len(checked)
    examples={row[4] for row in t.table('lastRows') if row[4].startswith(('You begin to throw ','Spinning '))}
    # A projectile can land without a second event if its target has moved.
    assert sum(s.startswith('You begin to throw ') for s in examples)==3
    assert sum(s.startswith('Spinning ') for s in examples)>=2
    for raw in examples:
        val=f('announcement',raw,False)
        assert not re.search('[a-zA-Z]',val),(raw,val)
    t.stats['reports']=len(examples)
    assert t.result('projectiles-replay')


def live(t,f):
    seen={}
    for tag in ('One','Two','Three'):
        width,height,lines=t.snap('prompt'+tag)
        row=lines[height-8]
        assert row.strip()=='Щёлкните по цели или наведите курсор и нажмите Enter.',(tag,row)
        _,_,help_rows=t.snap('help'+tag)
        assert help_rows[height-8].strip()==row.strip(),(tag,help_rows[height-8])
        assert '{%d:2/0/true}Enter'%row.index('Enter') in t.raw('ink'+tag),tag
        _,_,options=t.snap('target'+tag)
        ink=t.raw('targetInk'+tag)
        for i,verb in enumerate(('Прицельно','Быстро')):
            y=height-14+3*i
            start=width//2-28
            label=options[y][start:].rstrip()
            key=chr(97+i)
            assert '{%d:2/0/true}%s'%(start,key) in ink,(tag,y)
            assert label.startswith(key+' ') and verb in label,(tag,label)
            assert '...' not in label and not re.search('[a-zA-Z]',label[1:]),(tag,label)
            assert len(label)<=57 and ('Тикут Ликотэстил' if tag=='One' else 'Зулбан Кибурмим') in label,(tag,label)
            t.stats['actions']+=1
        assert options[height-8].strip().startswith('c '),tag
    for w,h,rows,page,offset in targeted_frames(t):
        x=w//2-49
        ink=t.raw('cellsPage'+page)
        choices=[line for line in rows if 'бросок' in line and '··' in line]
        assert len(choices)>=16,(page,len(choices))
        for i,line in enumerate(choices):
            key=chr(97+i)
            assert line[x+3:x+5]==key+' ',line
            name=line[x+5:].split('·',1)[0]
            assert name and ', ' not in name and not re.search('[a-zA-Z]',name),line
            assert seen.setdefault(i+offset,name)==name,(page,offset,i,name)
            assert '{%d:2/0/true}%s'%(x+3,key) in ink,(page,offset,i)
            flags=line[x+93:].strip()
            if flags:
                assert re.fullmatch('[+!-]+',flags),(page,line)
                t.stats['markers']+=1
            t.stats['rows']+=1
    assert set(seen)==set(range(56)),seen
    assert seen[0]=='верхняя часть тела' and seen[1]=='нижняя часть тела'
    assert 'второй палец правой ступни' in seen.values()
    t.stats['targets']=len(seen)
    entries={}
    for _,kind,idx,msg,raw,shown in t.table('extendedRows'):
        if kind!='2' or not raw.startswith(('You begin to throw ','Spinning ')):
            continue
        entries.setdefault((msg,raw),[]).append(shown.strip())
    assert len(entries)>=4,len(entries)
    for (msg,raw),lines in entries.items():
        out=' '.join(s for s in lines if s)
        assert out in (f('announcement',raw,False),f('announcement',raw,True)),(raw,out)
        assert not re.search('[a-wyzA-WYZ]{2,}',out),(raw,out)
        t.stats['reports']+=1
    assert any('монет' in raw and 'Кирарлимул, 30' in ' '.join(lines) for (_,raw),lines in entries.items())
    assert t.result('projectiles')


def bow(t,f,before=False):
    if not before and t.trial.startswith('combatUIBoltTravel'):
        # Check the progress label on the map independently of the journal.
        digits=set()
        for tag in ('releaseFirst','advanceShot1','advanceShot2','nock','advanceNock1','advanceNock2'):
            _,_,screen=t.snap(tag)
            label=screen[11][1:15].strip()
            if not label:
                continue
            match=re.fullmatch(r'Зарядка +(\d+)',label)
            assert match,(tag,label)
            digits.add(match[1])
        assert {'22','2'}<=digits,digits
        t.stats['reload values']=len(digits)
    rows=t.table('reportDataFinish')
    originals={}
    for _,kind,idx,msg,raw,shown in rows:
        if kind!='2' or ': ' in raw:
            continue
        originals.setdefault((msg,raw),[]).append(shown.strip())
    assert any('заряжать the ' in raw for _,raw in originals),t.trial
    assert any('shoot the ' in raw for _,raw in originals),t.trial
    for (msg,raw),values in originals.items():
        expected=f('announcement',raw,False)
        assert not re.search('[a-zA-Z]{2,}',expected),(raw,expected)
        if not before and raw.startswith(('You ','Flying ','Вы заканчиваете заряжать the ','Вы готовитесь выстрелить из ')):
            got=' '.join(s for s in values if s)
            assert got in (expected,f('announcement',raw,True)),(raw,expected,got)
        t.stats['events']+=1
    if before:
        assert t.result('projectiles-archery-source')
        return
    expected='Щёлкните по цели или наведите курсор и нажмите Enter.'
    for tag in ('shotHelp','shotPrompt','preparedHelp','preparedShot'):
        width,h,screen=t.snap(tag)
        if tag.startswith('shot'):
            assert screen[h-11].strip()==expected,(tag,screen[h-11])
            assert (screen[h-9].strip(),screen[h-8].strip()) in (
                ('Сначала нужно зарядить оружие. Это займёт время.',
                 'Зарядить заранее можно клавишей n или через инвентарь.'),
                ('Выстрел задержится. Нужно зарядить оружие или наложить стрелу.',
                 'Подготовьтесь заранее клавишей n или через инвентарь.'),
            ),screen[h-9:h-7]
        else:
            assert screen[h-8].strip()==expected,(tag,screen[h-8])
            assert 'оружие' not in screen[h-9],screen[h-9]
    ink=t.raw('shotInk')
    assert ':2/0/true}n{' in ink and ':2/0/true}Enter{' in ink,ink[-500:]
    assert any(':6/0/true}'+start in ink for start in ('Сначала','Выстрел')),ink[-500:]
    for tag in ('targetOne','targetTwo','confirm'):
        _,_,screen=t.snap(tag)
        picked=[s.strip() for s in screen if re.search('выстрел|Прицельно —|Быстро —|[Tt]he ',s)]
        picks=[s for s in picked if re.match(r'^[a-z] ',s)]
        assert len(picks)==2,(tag,picked)
        assert 'Прицельн' in picks[0] and 'Быстр' in picks[1],picks
        assert all('...' not in s and not re.search('[a-zA-Z]{2,}',s) for s in picks),picks
        if tag=='confirm':
            assert all('выстрел' in s for s in picks),picks
            assert any('Атаковать ' in s for s in screen),tag
        t.stats['actions']+=2
    seen={}
    for w,h,screen,page,offset in targeted_frames(t):
        x=w//2-49
        options=[line for line in screen if 'выстрел' in line and '··' in line]
        assert len(options)>=16,(page,len(options))
        for i,line in enumerate(options):
            name=line[x+5:].split('·',1)[0]
            assert line[x+3:x+5]==chr(97+i)+' ' and ', ' not in name,line
            assert seen.setdefault(i+offset,name)==name,line
            t.stats['rows']+=1
    assert len(seen)==56 and seen[0]=='верхняя часть тела' and seen[1]=='нижняя часть тела',seen
    t.stats['targets']=len(seen)
    for tag in ('belongings','wounds','describe'):
        w,_,screen=t.snap(tag)
        for line in screen[18:]:
            content=line[w-96:].strip()
            if content.startswith(('брызги ','слой ')):
                assert ' of ' not in content and not re.search(r'  +\S',content),content
                t.stats['spatters']+=1
    assert t.result('projectiles-archery')


if __name__=='__main__':
    lua,gen,commands,f=initial()
    print('Projectile text:',cases(f))
    spatter_edge(lua,commands)
    for tag in sys.argv[1:]:
        if tag.startswith('before='):
            replay(Evidence(tag.split('=',1)[1]),lua,commands,f)
        elif tag.startswith('bow-src='):
            bow(Evidence(tag.split('=',1)[1]),f,True)
        elif tag.startswith('combatUIBolt'):
            bow(Evidence(tag),f)
        else:
            live(Evidence(tag),f)

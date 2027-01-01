"""World-generation settings, rejection dialogs and optional game logs."""

import re
import sys
import textwrap

from common import BUILD, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init

# Dialog title, opener, habitat advice and last sentence. The game uses
# the same last sentence for tundra, meadows and hills.
BIOMES=[
    ('Swamp','болотистых',19436,19410,19411,19412),
    ('Desert','пустынных',19437,19413,19312,19313),
    ('Forest','лесных',19446,19314,19315,19308),
    ('Mountain','горных',19447,19309,19310,19311),
    ('Ocean','океанских',19448,19320,19321,19322),
    ('Glacier','ледниковых',19449,19323,19316,19317),
    ('Tundra','тундровых',19442,19318,19319,19328),
    ('Grassland','луговых',19443,19329,19330,19328),
    ('Hill','холмистых',19444,19331,19324,19328),
]
# Title, label of the test value, sequence of sentences, diagnostic log.
LIMITS=[
    (19427,19297,(19380,19381,19390,19391),22932),
    (19428,19298,(19392,19393,19390,19391),22931),
    (19429,19299,(19386,19387,19390,19391),22943),
    (19439,19292,(19400,19401,19394),22938),
    (19440,19295,(19395,19396,19397),22939),
    (19441,19306,(19406,19407,19408),22936),
    (19434,19301,(19409,19402,19403),22937),
]
# Title, setting, displayed limit, advice, rejection-log entry.
FEATURES=[
    (19426,19172,'200',(19382,19383,19384,19379),22933),
    (19435,19175,'200',(19404,19405,19414,19417),22959),
    (19438,19173,'4',(19388,19389,19398,19399),22940),
    (19445,19222,'800',(19325,19326,19327),22901),
    (19455,19289,'800',(19339,19332,19333),22906),
    (19456,19290,'800',(19334,19335,19344),22904),
    (19454,19218,'1',(19336,19337,19338),22898),
    (19451,'Мин. дикость','100',(19351,19352,19353,19354),22916),
    (19457,19287,'300',(19345,19346,19347,19340,19341),22918),
]
SETTINGS={
    19426:(18,'Макс. высота','399'),
    19435:(34,'Макс. вулканизм','99'),
    19438:(17,'Мин. высота','100'),
    19457:(176,'Требуется цивилизация, за которую можно играть','Нет'),
}
ALTERNATES=[
    (19382,19385,19378,19379),
    (19404,19415,19416,19417),
    (19348,19349,19350),
]
BUTTONS={12:19453,15:19462,18:19463,21:19464}

def check_dictionary(exe):
    lookup=dict(exe)
    for name,adj,*_ in BIOMES:
        for before,noun,kind,phase in (
            ('Initial ','square','клеток','в начале'),('','region','областей','в начале'),
            ('Final ','region','областей','в конце'),
        ):
            key=name.lower() if before else name
            src=f'{before}{key} {noun} count fails by '
            assert lookup[src]==f'Не хватает {adj} {kind} {phase}. Разница с минимумом: ',src
    minimum=[v for i,(_,v) in enumerate(exe) if 19292<=i<=19307 and i!=19296]
    assert len(set(minimum))==15
    assert all(v.startswith('Минимум клеток') and len(v)<=62 for v in minimum)
    assert 'тундр' not in exe[19328][1] and 'средней' not in exe[19391][1]
    assert 'низин' in exe[22931][1] and 'средней' in exe[22930][1]
    for i,span in ((19393,'0 до 99'),(19381,'100 до 299'),(19387,'300 до 400')):
        assert span in exe[i][1]
    for i in [*range(19308,19355),*range(19378,19418),*BUTTONS.values()]:
        assert not re.search(r'[a-zA-Z]',exe[i][1]),exe[i]
    for index,value in [(19384,'400'),(19385,'400'),(19414,'100'),(19415,'100'),(19389,'0 до 99')]:
        assert value in exe[index][1],exe[index]
    for sequence in [x[3] for x in FEATURES]+ALTERNATES:
        body=' '.join(exe[k][1].strip() for k in sequence)
        assert not re.search('[a-zA-Z]',body)
        assert len(textwrap.wrap(body,65))<=7,body
    assert 'садовые' in exe[22914][1] and 'полевые' in exe[22915][1]
    print('Terrain dictionary: 27 biome checks, 15 minima, 3 elevation bands')

def check_render(exe):
    _,_,g,tr=lua_init()
    domain={dec(k):dec(v) for k,v in g[b'd'][b'terrain'].items()}
    assert domain=={k.strip():v.strip() for k,v in exe if k.startswith('The world generator ') and k.endswith('.  ')}
    assert len(domain)==27
    def render(body,expected=None,buttons=True,width=160):
        grid=[' '*width for _ in range(66)]
        for y,s in enumerate(textwrap.wrap(body,65),4):
            assert y<=10
            grid[y]=(' Ус  '+s.ljust(66)+'|').ljust(width)
        if buttons:
            for y,i in BUTTONS.items():
                grid[y]=(' '*7+exe[i][1]).ljust(width)
        def text(x,y,n):
            return enc(grid[y][x:x+n])
        def paint(x,y,old,new,*_):
            assert x==5 and 4<=y<=10 and len(new)<=len(old)==66
            assert text(x,y,len(old))==old
            grid[y]=grid[y][:x]+dec(new).ljust(len(old))+grid[y][x+len(old):]
        before=grid.copy()
        tr[b'generation_draw'](width,len(grid),text,paint)
        if expected is None:
            assert before==grid,body
        else:
            assert ' '.join(' '.join(s[5:71] for s in grid[4:11]).split())==expected,body
            for y,line in enumerate(grid):
                if 4<=y<=10:
                    assert before[y][:5]+before[y][71:]==line[:5]+line[71:]
                else:
                    assert before[y]==line
            before=grid.copy()
            tr[b'generation_draw'](width,len(grid),text,paint)
            assert before==grid
    for src,dst in domain.items():
        tail=' '+exe[19390][1].strip()
        for width in (160,192):
            render(src+tail,dst+tail,width=width)
        render(src+tail,buttons=False)
        render(dst+tail)
        render(src+' Unknown advice.')
    for seq in [x[3] for x in FEATURES]+ALTERNATES:
        opener=exe[seq[0]][0].strip()
        tail=' '+' '.join(exe[k][1].strip() for k in seq[1:])
        if opener in domain:
            for width in (160,192):
                render(opener+tail,domain[opener]+tail,width=width)
    render('The world generator is having trouble placing something else. Проверьте параметры.')
    render('The world generator is having trouble placing hills')
    print('Terrain display: 27 openers at two widths, unchanged controls, unknown text left intact')

def check_screen(trial,exe):
    t=Evidence(trial)
    ok=t.expect
    ok(not any(k in t.raw('status') for k in ('STOPPED','no display match')),'navigation')
    def ru(i):
        return exe[i][1].strip()
    w,h,screen=t.snap('rejected')
    ok(dict(t.table('rejection')).get('reject_dialogue')=='1','no warning')
    title=screen[2][5:].strip()
    body=' '.join(' '.join(r[5:71] for r in screen[4:11]).split())
    ok(not re.search('[a-zA-Z]',title+body),'English',title,body)
    ok(all(not r[71:76].strip() for r in screen[4:11]),'dialog overflow')
    for y,i in BUTTONS.items():
        ok(screen[y][7:].strip()==ru(i),'button',y,screen[y][7:])
    _,_,changed=t.snap('changed')
    expected=[(k,'Минимум '+adj+' клеток в начале','66049',seq,'Не хватает '+adj+' клеток в начале. Разница с минимумом: ')
              for _,adj,k,*seq in BIOMES]
    expected.extend((k,ru(row),'66049',seq,ru(log)) for k,row,seq,log in LIMITS)
    expected.extend((k,ru(row) if isinstance(row,int) else row,value,seq,ru(log)) for k,row,value,seq,log in FEATURES)
    selected=[(label,value,seq,log) for k,label,value,seq,log in expected if title==ru(k)]
    ok(len(selected)==1,'unexpected title',title)
    if selected:
        label,value,seq,log=selected[0]
        ok(any(r[4:66].strip()==label and r[67:].strip()==value for r in changed),'setting',label,value)
        if value!='66049':
            _,_,setup=t.snap('pocket')
            ok(setup[6][36:53].split()==['17','17'],'world size',setup[6])
            for k,(index,setting,number) in SETTINGS.items():
                if title!=ru(k):
                    continue
                _,_,params=t.snap(f'param{index}')
                ok(params[22][4:66].strip()==setting and params[22][67:].strip()==number,
                   'secondary option',params[22])
        ok(body==' '.join(ru(i) for i in seq),'body',body)
        if (t.path/'map_rejection_log.txt').is_file():
            records=[r.partition(': ')[2] for r in t.raw('map_rejection_log').splitlines()]
            qualifying=[r for r in records if r.startswith(log)]
            ok(qualifying,'missing reason',log)
            if log==ru(22898):
                ok(all(re.fullmatch(r' [1-9]\d*\)',r[len(log):]) for r in qualifying),'excess',log)
            if log==ru(22933):
                for record in set(qualifying):
                    m=re.fullmatch(r' (\d+)<(\d+)',record[len(log):])
                    ok(m and int(m[1])<int(m[2])==int(value),'peak comparison',record)
            if log.endswith(': '):
                ok(all(re.fullmatch(r'-[1-9]\d*',r[len(log):]) for r in qualifying),'difference',log)
            if log in (ru(22938),ru(22939)):
                ok(all(re.fullmatch(r' \d+-\d+-\d+',r[len(log):]) for r in qualifying),'distribution',log)
            t.stats['matching-log-records']=len(qualifying)
    ok('title/Default' in t.raw('afterAbort').splitlines()[0],'abort')
    t.stats['width']=w
    t.stats['buttons']=len(BUTTONS)
    return t.result('terrain')

if __name__=='__main__':
    exe=rows('exe_dict',BUILD)
    check_dictionary(exe)
    check_render(exe)
    assert all([check_screen(k,exe) for k in sys.argv[1:]])

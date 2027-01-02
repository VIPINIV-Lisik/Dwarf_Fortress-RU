import collections
import re
import sys

from common import dec
from evidence import Evidence
from test_grammar import lua_init


def noun(n):
    if 11<=n%100<=14:
        return 'очков'
    if n%10==1:
        return 'очко'
    if 2<=n%10<=4:
        return 'очка'
    return 'очков'
def points(n):return f'{n} {noun(n)}'
def confirm(m,n):
    z=[]
    if m:
        z.append(points(m)+' на покупки')
    if n:
        z.append(points(n)+' навыков')
    return 'Вы уверены?'+(' Осталось '+' и '.join(z)+'.' if z else '')

def offline(tr):
    for n in range(1001):
        assert dec(tr[b'embark_points'](n))==points(n)
        for a,b in [(0,n),(n,0),(n,70),(1,n)]:
            assert dec(tr[b'embark_confirm'](a,b))==confirm(a,b)
    print('Point labels 1001, departure warnings 4004')

def check(tag,tr):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    names={dec(k):dec(v) for k,v in tr[b'skill_names'].items()}
    if tag in ('tryPrepare4','tryPrepare5'):
        assert names['MAKE_MUSIC']=='Музыка' and names['DISSECT_FISH']=='Вскрытие рыбы'
        names.update(MAKE_MUSIC='Сочинение музыки',DISSECT_FISH='Разделка рыбы')
    team=t.table('team')
    sets=collections.defaultdict(list)
    for r in team:
        if r[1]=='S':
            key,k,i,j,code,n=r
            sets[key].append((int(i),int(j),code,int(n)))
    skills={}
    tabs={}
    scores=set()
    for r in team:
        if r[1]!='P':
            continue
        key,k,off,size,tab,dwarf,avail,budget,total,confirmation,profile=r
        off,size,tab,dwarf,avail,budget,total=map(int,(off,size,tab,dwarf,avail,budget,total))
        w,h,a=t.snap(key)
        ok('setupdwarfgame/Dwarves' in t.raw(key).splitlines()[0],'screen',key)
        ok((23,34,20,46)[tab]==size==len(sets[key]),'list',key,tab,size)
        x=w//2+8
        header='Доступно '+points(avail)+' навыков' if avail else 'Все очки распределены'
        ok(a[5][x:x+23].strip()=='Доступные навыки' and a[5][x+23:].strip()==header,'header',key,repr(a[5][x:]))
        scores.add(avail)
        for p,(i,j,code,n) in enumerate(sets[key][off:off+16]):
            line=a[9+3*p][x:w-17].rstrip()
            expected=names[code]+(' — нет опыта' if not n else f' — ур. {n}')
            ok(line==expected,'label',key,i,code,n,line,expected)
            ok(not re.search('[a-zA-Z]',line),'latin',line)
            skills[tab,i]=code
            tabs[code]=j
            stats['rows']+=1
        if key.startswith('picked'):
            step=int(key[6:])
            ok(sets[key][0][3]==min(step,5) and sets[key][1][3]==max(step-5,0),'selected skill',step)
            ok(dwarf==0 and avail==10-step and total==70-step,'selection',key,avail,total)
            stats['clicks']+=1
        if key in ['afterBack','afterProfile','returnedDwarf']:
            ok(confirmation=='false' and profile=='0' and avail==0 and dwarf==0,'return',key,dwarf,avail)
        if key=='otherDwarf':
            ok(dwarf==1 and avail==10,'new dwarf',dwarf,avail)
        if key=='profile':
            ok(profile!='0' and 'Как назвать профиль экспедиции?' in a[h-6] and 'Записать Отмена' in a[h-5],'profile',a[h-5])
        if key=='bottom':
            ok(confirmation=='true' and total==60 and budget==384,'selection total')
            ok(re.fullmatch(r'\s*'+re.escape(confirm(budget,total))+r'\s+Всё готово!\s+Назад\s*',a[h-5]),'remaining',a[h-5])
    ok(scores==set(range(11)),'points',scores)
    ok(len(skills)==123 and stats['clicks']==10,'skill coverage',len(skills))
    ok(set(['bottom','profile','otherDwarf','afterProfile','returnedDwarf'])<=set(sets),'states')
    stats['available']=len(skills)
    stats['skills']=len(tabs)
    return t.result('expedition'),skills

if __name__=='__main__':
    _,_,_,tr=lua_init()
    offline(tr)
    data=[check(tag,tr) for tag in sys.argv[1:]]
    if data:
        assert all(r[0] for r in data) and all(r[1]==data[0][1] for r in data)

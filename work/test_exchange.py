import collections
import re
import sys

from common import BUILD, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init


def offline():
    _,_,g,tr=lua_init()
    def f(name,s,*args):
        v=tr[enc(name)](enc(s),*args)
        if isinstance(v,tuple):
            v=v[0]
        return dec(v) if v else None
    d=dict(rows('exe_dict',BUILD))
    ui=dict(rows('dictionary',BUILD))
    for src,expected in [('Distrusts you','Не доверяет вам'),('Trusts you','Доверяет вам'),
                         ('Even odds','Шансы равны'),('Favorable odds','Шансы хорошие'),
                         ('Unfavorable odds','Шансы невелики'),('Mortified','Жгучий стыд'),
                         ('Exhilarated','Душевный подъём'),('Amused','Веселье'),('In Awe','Благоговение')]:
        assert d[src]==ui[src]==expected,(src,expected,d.get(src),ui.get(src))
    feelings=list(rows('exe_dict',BUILD))
    emotions=[feelings[i] for i in [*range(13755,13786),*range(13794,13800),*range(13801,13806),13807,13816,*range(13818,13882),13918,*range(13928,13944)]]
    for src,ru in emotions:
        out=f('dialogue_mood','К вам: Нейтральное отношение, '+ru)
        assert out and len(out)<=96 and not re.search('[a-zA-Z]',out),(src,ru,out)
        assert out and not any(k in out for k in ('анимационная','содержание','изолированные','подвыпивший','омертвелый'))
    for i in range(250):
        form='предметов' if 11<=i%100<=14 else ('предмет' if i%10==1 else ('предмета' if i%10 in (2,3,4) else 'предметов'))
        for start in ('Содержит','Contains'):
            value=f('barter_contents',f'{start} {i} item'+('s' if i!=1 else ''))
            assert value==f'Внутри {i} {form}',value
    for role,gen,ins in [
            ('performer','артиста','артистом'),('tavern keeper','трактирщика','трактирщиком'),
            ('monster slayer','истребителя чудовищ','истребителем чудовищ'),
            ('doctor','врача','врачом'),('surgeon','хирурга','хирургом'),
            ('diagnostician','диагноста','диагностом'),('bone doctor','костоправа','костоправом'),
            ('scholar','учёного','учёным'),('scribe','писца','писцом'),('mercenary','наёмника','наёмником')]:
        for name in (role,d[role]):
            opt=f('choice_option','Попросить о назначении '+name+' for Башня',210,0,0)
            text=f('announcement','Вы: Хочу стать '+name+' for Башня.  Вы меня примете?',False)
            assert opt=='Попросить должность '+gen+' в организации «Башня»',opt
            assert text=='Вы: Хочу служить '+ins+' в организации «Башня». Примете меня?',text
    for k in ('золотой','серебро','медь','платина'):
        raw='You receive a Кирарлимул 30 '+k+' монета , чтобы завершить сделку.'
        out=f('inventory_report',raw,False)
        assert out and ' монету (Кирарлимул, 30)' in out and not re.search('[a-zA-Z]',out),(raw,out)
    print('Moods',len(emotions),'count forms 500, service positions 10, mixed coin names 4')

def check(tag):
    t=Evidence(tag)
    ok,stats=t.expect,t.stats
    choices=collections.defaultdict(list)
    for r in t.table('choiceData'):
        if r[1]=='C':
            choices[r[0]].append(r)
    for name,expected in (('job','210'),('give','94')):
        if not choices[name]:
            ok(False,name,'missing')
            continue
        choice=choices[name][0]
        ok(choice[4]==expected,name,'wrong action',choice)
        ok(choice[7] in t.raw(name),name,'menu row',choice)
        ok(not re.search('[a-zA-Z]',choice[7]),name,choice[7])
        ok('Отношение к вам — ' in t.raw(name) and 'Настрой — ' in t.raw(name),'mood',name)
        stats['dialogue']+=1
    ok('Попросить должность артиста' in t.raw('job'),'occupation')
    markers={}
    sides={}
    items=collections.defaultdict(list)
    for row in t.table('exchanged'):
        name,kind=row[:2]
        if kind=='P':
            markers[name]=row
        elif kind=='S':
            sides[name,int(row[2])]=row
        elif kind=='G':
            items[name,int(row[2])].append(row)
    ok(len(markers)>=27,'partial',len(markers))
    if markers.get('open',['','','false'])[2]!='true':
        ok(False,'no barter window')
        return t.result('exchange')
    def ids(name,side,only=False):
        return [r[4] for r in items[name,side] if not only or r[11]=='1']
    base=[ids('open',side) for side in range(2)]
    stats['goods']=sum(map(len,base))
    ok(all(base),'empty offer')
    pages={}
    for name,m in markers.items():
        w,h,a=t.snap(name)
        pages[name]=a
        ok(m[2]=='true' and m[3]=='56','partner',name,m)
        line=a[h-7]
        ok('Попросить денег' in line and 'Предложить деньги' in line and 'Показать' in line,name,'action',line)
        ok(a[h-10].count('Выбрать всё')==2 and a[h-10].count('Снять выбор')==2,name,'mark',a[h-10])
        for i,s in enumerate(a[5:h-5],5):
            ok(not re.search('[a-zA-Z]{2}|Вес: [<0-9]+т|Содержит [0-9]+|Жидкий',s),name,i,s)
            if 19<=i<h-11:
                for v in re.finditer(r'Вес: [<0-9]+',s):
                    stats['weights']+=1
                    ok(s[v.start()-1]==' ',name,i,'collision',s)
        for side in (0,1):
            if name!='done':
                ok(ids(name,side)==base[side],name,'item order changed',side)
            ok(len(items[name,side])==int(sides[name,side][8]),name,'length',side)
    def selection(name,side,expected):
        ok(ids(name,side,True)==expected,name,'selected',side,ids(name,side,True),expected)
        stats['selections']+=1
    selection('marked',0,base[0])
    selection('unmarked',0,[])
    selection('copperOn',1,[base[1][1]])
    for name in ('copperOff','cuirass','allBack'):
        selection(name,1,[])
    selection('reset',1,[])
    for name in ('sell','offer','bid','display','pair'):
        selection(name,1,[base[1][0]])
    selection('pair',0,[base[0][0]])
    for side in (0,1):
        selection('done',side,[])
        ok(set(ids('done',side))==set(base[side][1:]+[base[1-side][0]]),'wrong transfer',side)
    legacy=bool(re.fullmatch(r'tryVisit[4-9]',tag))
    give='Дать' if legacy else 'Отдать'
    quantity='Сколько предложить?' if legacy else 'Сколько денег предложить?'
    ok(give in pages['sell'][-7] and 'Обменять' in pages['pair'][-7],'action state')
    ok(quantity in pages['ten'][7] and pages['ten'][8][31:35].strip() in ('10','10_'),'quantity')
    ok(markers['ten'][5:7]==['1','10'] and sides['bid',1][6]=='10' and 'Вы предлагаете 10' in pages['bid'][-9],'money')
    offer='Вы это дарите или хотите обменять?'
    if tag=='tryVisit4':
        offer='Это подарок?  Или вы хотите что-то взамен?'
    elif re.fullmatch(r'tryVisit[5-9]',tag):
        offer='Это подарок? Или хотите что-то взамен?'
    ok(offer in pages['display'][7] and markers['display'][4]!='0','presentation')
    ok('По рукам!' in pages['done'][7] and sides['done',1][6]=='0','settlement')
    ok('Жидкости' in t.raw('bplast') and 'Внутри 1 предмет' in t.raw('bplast'),'container')
    ok('медная кираса' in pages['copper'][22] and 'медная кираса' in pages['cuirass'][22],'armour')
    for r in items['open',0]:
        if 'гигантский пещерный паук шёлковый' not in r[-1]:
            continue
        y=next((j for j in range(19,h-12) if 'Вес:' in pages['open'][j][24:w//2-6] and
                sum('Вес:' in row[24:w//2-6] for row in pages['open'][19:j])==int(r[3])),None)
        if y is None:
            continue
        caption=pages['open'][y][24:w//2-6].split('Вес:')[0].strip()
        extra=pages['open'][y+1][24:w//2-6].strip()
        actual=' '.join(s for s in (caption,extra) if s)
        expected=re.sub('гигантский пещерный паук шёлковый (башмак|носок|рубаха|туника)',
                        r'\1 из шёлка гигантского пещерного паука',r[-1])
        if expected!=r[-1]:
            ok(actual==expected,'full silk label',expected,actual)
            stats['silk labels']+=1
    ok(sides['silkE',0][4]==sides['silkY',0][4] and
        [s[14:w//2] for s in pages['silkE'][19:h-11]]==[s[14:w//2] for s in pages['silkY'][19:h-11]],'yo')
    for name in ('silkE','silkY','shoe','leather','copper','cuirass'):
        side=int(name in ('copper','cuirass'))
        query=sides[name,side][5]
        ok(query and query in pages[name][16],name,'filter query')
        stats['searches']+=1
    journal=t.raw('journal')
    ok('Хочу служить артистом' in journal,'spoken request')
    ok('золотую монету' in journal and 'серебряную монету' in journal,'payment')
    for row in t.table('said'):
        if row[:2]!=['journal','2']:
            continue
        msg=row[5] or row[4]
        ok(not re.search('[a-zA-Z]{2}',msg),'adventure log',msg)
        stats['reports']+=1
    return t.result('exchange')

if __name__=='__main__':
    offline()
    if sys.argv[1:]:
        sys.exit(not all([check(k) for k in sys.argv[1:]]))

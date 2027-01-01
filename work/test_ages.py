import collections
import re
import sys
from itertools import permutations

from common import BUILD, W, dec, enc, read, rows
from evidence import Evidence
from test_grammar import lua_init


def samples():
    _,_,_,tr=lua_init()
    counts=collections.Counter()
    def check(key,en,expected):
        result=dec(tr[enc(key)](enc(en)))
        assert result==expected,(en,result,expected)
        assert dec(tr[enc(key)](enc(result)))==result,(key,result)
        counts[key]+=1
    base=rows('exe_dict')
    output=rows('exe_dict',BUILD)
    for i in [*range(16798,16809),16811]:
        for variant in [base[i][0],base[i][1],output[i][1]]:
            check('era_title','The '+variant,output[i][1])
            check('era_year','The '+variant+', год 50',output[i][1]+', год 50')
    beasts={
        'dragon':'дракона','dragons':'драконов','bronze colossus':'бронзового колосса','bronze colossuses':'бронзовых колоссов',
        'giant':'великана','giants':'великанов','cyclops':'циклопа','cyclopes':'циклопов',
        'ettin':'эттина','ettins':'эттинов','minotaur':'минотавра','minotaurs':'минотавров',
        'hydra':'гидры','hydras':'гидр','roc':'руха','rocs':'рухов','forest titan':'лесного титана',
        'savanna titan':'титана саванны','glacier titan':'ледникового титана','hills titan':'титана холмов'}
    table={r[2]:r[3] for r in rows('phrases',BUILD) if r[:2]==['D','era_beast']}
    for en,ru in beasts.items():
        fix='Эпоха '+ru
        for word in [en.title(),table[en].title()]:
            check('era_title','The '+word+' Age',fix)
            check('era_year','The '+word+' Age, год 47',fix+', год 47')
            check('era_title','The Age of the '+word,fix)
    for a,b in permutations(beasts,2):
        check('era_title','The Age of the '+a.title()+' and the '+b.title(),'Эпоха '+beasts[a]+' и '+beasts[b])
    for n in range(1001):
        unit='карт' if 11<=n%100<=14 else ('карта' if n%10==1 else 'карты' if n%10 in (2,3,4) else 'карт')
        ending='отклонена' if unit=='карта' else 'отклонено'
        check('generation_header',f'Создаётся Опуорид, "Вечные Вселенные" ({n} отбраковано)',
              f'Мир Опуорид («Вечные Вселенные») ({ending} {n} {unit})')
    for s in ['The Age of Two Powers','The Эпоха Двух Сил','Age of Two Powers']:
        check('era_title',s,'Эпоха двух сил')
    for s in ['Эпоха гидры и ледникового титана','Эпоха руха и титана саванны','Мир без конца','The Passage','The Age of an Unknown Name']:
        check('era_title',s,s)
    for trial in ('tryGrow1','tryGrow3','tryGrow5','tryGrow7'):
        t=W/'screens'/trial/'worldDone.txt'
        s=read(t).split('\n')[6].strip()
        v=dec(tr[b'era_year'](enc(s)))
        assert v.endswith(', год 50') and not re.search('[a-zA-Z]',v),(s,v)
        counts['archived']+=1
    print('Age checks',dict(counts))
    return tr

def live(trial,tr):
    t=Evidence(trial)
    ok,stats=t.expect,t.stats
    w,h,basic=t.snap('basic')
    _,_,initial=t.snap('basicRaw')
    _,_,again=t.snap('basicAgain')
    ok('no display match' not in t.raw('status') and 'STOPPED' not in t.raw('status'),'navigation')
    for y in [4,9,14,19,24,29,34,39]:
        ok(basic[y]==again[y],'redisplay',y)
        ok(len(re.findall(r'\S(?:[^ ]| (?! ))*',basic[y]))==5,'column count',y)
        ok('ООчень' not in basic[y] and '..' not in basic[y],'first letter',y)
        stats['settings']+=5
    ok(initial[29]!=basic[29] and initial[39]!=basic[39],'raw labels')
    _,_,raw=t.snap('worldRaw')
    _,_,current=t.snap('worldDone')
    _,_,repeated=t.snap('worldRepeat')
    ok(raw[1].strip().startswith('Создаётся ') and raw[1]!=current[1],'unmodified frame',raw[1],current[1])
    for y,key in [(1,b'generation_header'),(5,b'era_year')]:
        translated=dec(tr[key](enc(raw[y].strip())))
        ok(current[y]==repeated[y] and current[y].strip()==translated,'redraw',y,raw[y],current[y],translated)
        stats['headers']+=1
    ok(current[1].strip().startswith('Мир ') and '«' in current[1] and '»' in current[1],'world name',current[1])
    ok(current[5].strip().endswith(', год 50') and not re.search('[a-zA-Z]',current[5]),'year',current[5])
    ok(current[8].strip().startswith('Краткая летопись (всего событий — ') and re.search(r'[0-9]+\)$',current[8].strip()),'chronicle',current[8])
    for y in (1,5,6,8):
        ok(re.findall(r'\d+',current[y])==re.findall(r'\d+',raw[y]),'digits',y)
    for y in (6,8,22):
        ok(current[y]==raw[y]==repeated[y],'unrelated text',y)
    ok('Играть' in current[22] and 'Сохранить мир' in current[22],'buttons')
    print(trial,current[1].strip(),current[5].strip(),current[6].strip(),current[8].strip())
    return t.result('ages')

if __name__=='__main__':
    tr=samples()
    result=[live(q,tr) for q in sys.argv[1:]]
    if not all(result):
        sys.exit(1)

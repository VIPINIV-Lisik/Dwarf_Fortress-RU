"""Verify old and current item cards, count agreement and the original dates."""

import collections
import re
import sys

from coin_samples import coin_samples
from common import BUILD, W, dec, enc, read, rows
from screens import verify_finished, verify_overlay
from test_adventure_text import initial

Q=W/'screens'


def actions(g,f):
    from edits.y_coin_actions import OBJECTS, ALONE
    dictionary=dict(rows('exe_dict',BUILD))
    checked=0
    intro='This is a Кирарлимул 30 серебро монета. Это серебро валюта Кирарлимул с года 30. '
    for verb,(one,many,case) in OBJECTS.items():
        key=verb+' '
        translated=(dictionary['making a submissive gesture']+dictionary[' before '] if verb.endswith(' before')
                    else dictionary[key]).strip()
        for word in (verb,translated):
            for who,be,action in (('гоблин','is',one),('гоблины','are',many)):
                caption=f'На лицевой стороне монеты этоn изображение of {who} and a дварф. '
                raw=intro+caption+f'The {who} {be} {word} the дварф.'
                obj={3:'дварфу',4:'дварфа',5:'дварфом',6:'дварфе'}[case]
                result=f('item_desc',raw)
                assert result.endswith(f'На лицевой стороне {who} {action} {obj}.'),(verb,result)
                checked+=1
    for verb,(one,many) in ALONE.items():
        for word in (verb,dictionary[verb].strip()):
            for who,be,action in (('дварф','is',one),('дварфы','are',many)):
                raw=intro+f'На лицевой стороне монеты этоn изображение of {who}. The {who} {be} {word}.'
                result=f('item_desc',raw)
                expected=f'На лицевой стороне {who} {action}.'
                if who=='дварфы' and word in ('смеются','путешествуют'):
                    expected='На лицевой стороне — '+('смеющиеся дварфы.' if word=='смеются' else 'дварфы в пути.')
                assert result.endswith(expected),(verb,result)
                checked+=1
    assert checked==160
    # Extra characters must not disappear when only two of them interact.
    raw=intro+'На оборотной стороне монеты этоn изображение of дварф, эльф, and гоблин. The гоблин is обнимают the дварф.'
    result=f('item_desc',raw)
    assert 'эльф' in result and 'Гоблин обнимает дварфа.' in result,result
    print(checked,'bilingual singular and plural image actions OK')


def image_plurals(g,f):
    # A coin from a freshly generated adventurer had "изображение of люкs".
    # Verify the full sentence, its case, and the untouched title on the other side.
    head='This is a Кирарлимул 30 серебро монета. Это серебро валюта Кирарлимул с года 30. '
    face='На лицевой стороне монеты этоn изображение of '
    back=' На оборотной стороне монеты это исполнение Ключs, a шедеврального исполнения изображение of горы.'
    for noun,want in [('люкs','люки'),('ведроs','вёдра'),('шапкаs','шапки'),('накидкаs','накидки'),
                      ('ножs','ножи'),('корпусs','корпуса'),('игральная костьs','игральные кости'),
                      ('боевой топорs','боевые топоры'),('люк','люк'),('люки','люки'),('Новый Люкs','Новый Люкs')]:
        translated=f('item_desc',head+face+noun+'.'+back)
        assert 'На лицевой стороне — '+want+'.' in translated and '«Ключs»' in translated,(noun,translated)
    for name,expected in [('люк','люков'), ('наконечник стрелы баллисты','наконечников стрел баллисты'),
                          ('вытяжной стол','вытяжных столов'), ('игрушка','игрушек'), ('тотем','тотемов'),
                          ('инструмент','инструментов'), ('сосуд','сосудов'), ('камень','камней'), ('нить','нитей'),
                          ('самоцвет','самоцветов'), ('рог','рогов'), ('куб','кубов')]:
        translated=f('item_desc',head+face+'two '+name+'s.')
        assert translated.endswith('изображение двух '+expected+'.'),(name,translated)
    forms=g[b'item_plurals']
    assert forms
    pairs={dec(k):dec(v) for k,v in forms.items()}
    assert len(pairs)>=180 and pairs['люк']=='люки' and pairs['шапка']=='шапки'
    for single,plural in pairs.items():
        assert not re.search('[a-zA-Z]',single+plural)
        sentence=f('item_desc',head+face+single+'s.')
        assert sentence.endswith('На лицевой стороне — '+plural+'.'),(single,plural,sentence)
    print(len(pairs),'item plurals checked on coin faces')


def contents():
    lua,g,_,f=initial()
    image_plurals(g,f)
    cards=list(coin_samples())
    assert len(cards)==45 and len(set(cards))==44
    shapes={dec(k):dec(v) for k,v in (g[b'd'][b'coin_shape'] or {}).items()}
    assert len(shapes)==466,len(shapes)
    for old,new in (('многоконечный звёзды','многоконечные звёзды'),
                    ('many-pointed звезда','многоконечная звезда'),('кубический куб','куб'),
                    ('сияющий солнце','сияющее солнце'),('длинный шестигранный шестигранные призмы','длинные шестигранные призмы'),
                    ('огранки «пойнт» самоцветы','самоцветы огранки «пойнт»'),
                    ('oval cut gems','самоцветы овальной огранки'),('full moons','полные луны'),
                    ('галька','камешек'),('smooth гальки','гладкие камешки')):
        assert shapes[old]==new,(old,shapes.get(old))
    for old,new in shapes.items():
        raw='This is a Кирарлимул 30 серебро монета. Это серебро валюта Кирарлимул с года 30. '
        raw+='На лицевой стороне монеты этоn изображение of '+old+'.'
        result=f('item_desc',raw)
        assert result.endswith('На лицевой стороне — '+new+'.'),(old,result)
    for raw,one,many in (('золотой','золотая','золотые'),('серебро','серебряная','серебряные'),
                         ('медь','медная','медные'),('платина','платиновая','платиновые'),
                         ('бронза','бронзовая','бронзовые'),('железо','железная','железные'),
                         ('сталь','стальная','стальные')):
        for token in (raw,one,many):
            assert f('pack_label',f'Кирарлимул 30 {token} монетаs [13]',None,'COIN')==f'{many} монеты (Кирарлимул, 30) [13]',token
            assert f('pack_label',f'{token} монета (Кирарлимул, 30) [13]',None,'COIN')==f'{many} монеты (Кирарлимул, 30) [13]',token
        for n in range(1,201):
            head=f'Это пачка {n} Кирарлимул 30 {raw} монета. Это {raw} валюта Кирарлимул с года 30.'
            form='ых монет'
            if not 11<=n%100<=14:
                if n%10==1:
                    form='ая монета'
                if n%10 in (2,3,4):
                    form='ые монеты'
            expected=f'В стопке {n} {one[:-2]+form}. Валюта «Кирарлимул». Год чеканки — 30.'
            assert f('item_desc',head)==expected,(head,f('item_desc',head),expected)
    results=[f('item_desc',s) for s in cards]
    for i,(raw,text) in enumerate(zip(cards,results,strict=True),1):
        assert text and not re.search('[a-zA-Z]',text),(i,text)
        assert text.count('На лицевой стороне')==text.count('На оборотной стороне')==1,(i,text)
        assert text.count('Год чеканки — 30.')==1 and text.count('«Кирарлимул»')==1,(i,text)
        # The game repeats the year in the inventory title and the currency sentence.
        digits=re.findall(r'\d+',raw)
        digits.remove('30')
        assert re.findall(r'\d+',text)==digits,(i,text,digits)
        for named in re.findall(r'исполнение ([^,]+), an? ',raw)+re.findall(r'изображение of ([^,.]+?) the ',raw):
            assert named in text,(i,named,text)
        for face in ('многоконечный звёзды','медь боевой молот','огранки «триллион» самоцветы',
                     'октаэдрический октаэдр','гоблины и дварфы. Гоблины','изображение. На нём'):
            assert face not in text,(i,face,text)
    for number,snippet in [(1,'самоцветы огранки «триллион»'),(3,'медный боевой молот «Оплотокоготь — Торговля Тревог»'),
                           (3,'изображение октаэдра'),(6,'изображение самоцвета овальной огранки'),
                           (7,'дварфы в пути'),(15,'изображение многоконечных звёзд'),(16,'В 4 году Думед Пылкохомутова стала баронессой'),
                           (19,'изображение самоцветов огранки «пойнт»'),
                           (43,'На оборотной стороне гоблин обнимает дварфа.'),
                           (44,'дварфы принимают победную позу'),(44,'Пятнадцатое состязание в метании коротких мечей'),
                           (22,'гоблины сражаются с дварфами'),(22,'«Ремзуустрок» («Разгромленные Битвы»)'),
                           (22,'В 25 году Зон Ключечуов стал королём'),(24,'«Уту Кок» («Натиск Штурмов»)')]:
        assert snippet in results[number-1],(number,snippet,results[number-1])
    for original,expected in [('two споровые деревья','двух споровых деревьев'),
                              ('four многоконечный звёзды','четырёх многоконечных звёзд'),
                              ('five дварфы','пяти дварфов'),('six point cut gems','шести самоцветов огранки «пойнт»'),
                              ('twelve gizzard stones','двенадцати гастролитов')]:
        case=cards[39].replace('two споровые деревья',original)
        assert 'изображение '+expected+'.' in f('item_desc',case),original
    cited='This is a книга «Золотые монеты». Это не валюта героя с года 30.'
    assert not f('coin_description',cited)
    altered=cards[0].replace('изначальный камень','Unmarked Title')
    assert 'Unmarked Title' in f('item_desc',altered)
    actions(g,f)
    print(len(cards),'coin descriptions,',len(shapes),'shape labels and 1400 stack amounts OK')
    return cards,results,g,f


def panel(folder,name):
    header,*body=read(folder/(name+'.txt')).split('\n')
    assert 'mode/ViewSheets/ITEM' in header,(folder,name,header)
    w=int(header.split()[0])
    rows=[line[w-96:w-40].rstrip() for line in body]
    return w,rows[10:18],(rows[5:8],rows[20])


def wrap(g,text):
    lines=[dec(s) for s in g[b'wrap'](enc(text),53).values()]
    assert all(len(s)<=53 for s in lines)
    assert ' '.join(' '.join(lines).split())==text,(text,lines)
    return lines


def visible(folder,key,expected,start=0):
    width,actual,outside=panel(folder,key)
    correct=(expected+['']*8)[start:start+8]
    assert actual==correct,(folder.name,key,[(k,a,b) for k,(a,b) in enumerate(zip(actual,correct)) if a!=b][:2])
    return width,outside


def recorded(folder,cards,results,g,f,prior):
    data=[s.split('\t') for s in read(folder/'coinproof.txt').splitlines() if s]
    original=data[0][2]
    assert [r[0] for r in data]==['original']+[str(i+1) for i in range(len(cards))]+['0']
    assert [r[2] for r in data]==[original,*cards,original]
    if prior:
        base=Q/prior
        verify_finished(base)
        assert read(base/'plan.txt')==read(folder/'plan.txt')
        cells=[s.split('\t') for s in read(base/'coinproof.txt').splitlines() if s]
        assert [row[:3] for row in cells]==[row[:3] for row in data]
    cursors=[tuple(map(int,row.split('\t')[1:])) for row in read(folder/'mintcursor.txt').splitlines() if row]
    assert len(cursors)==len(data)
    edges=None
    long=0
    for i,(tag,w,raw,lines) in enumerate(data):
        assert w=='54'
        expected=f('item_desc',original) if tag in ('original','0') else results[i-1]
        rows=wrap(g,expected)
        stored=lines.split('|')
        assert len(stored)>=len(rows) and rows+['']*(len(stored)-len(rows))==stored,(folder.name,tag,lines)
        width,other=visible(folder,'initialMint' if tag=='original' else 'mint'+tag,rows)
        if edges is None:
            edges=other
        assert other==edges,(tag,other)
        bottom,actual,settled=cursors[i]
        assert bottom==actual==max(0,len(stored)-8)
        if len(stored)>8:
            assert settled>=5
            assert visible(folder,'endMint'+tag,stored,len(stored)-8)[1]==edges
        if len(rows)>8:
            long+=1
    assert long>=3
    assert 'dwarfmode/Default' in read(folder/'leftMint.txt').split('\n')[0]
    print(folder.name,width,'columns,',len(cards),'examples,',long,'long descriptions, original restored')
    return width


def inventory(folder,g,f):
    data=[s.split('\t') for s in read(folder/'coinlines.txt').splitlines() if s]
    assert [row[0] for row in data]==['bag','flask','water','gold','silver']
    items=[s.split('\t') for s in read(folder/'bagRaw.txt').splitlines() if '\tI\t' in s]
    assert [x[2:] for x in items if x[0]=='pack']==[x[2:] for x in items if x[0]=='back']
    expected={}
    info={}
    for tag,i,w,source,lines in data:
        raw,=[x for x in items if x[0]=='pack' and x[9]==i]
        assert int(w)==54
        result=f('item_desc',source)
        assert result and not re.search('[a-zA-Z]',result),(tag,result)
        expected[tag]=wrap(g,result)
        width,(header,where)=visible(folder,tag,expected[tag])
        info[tag]=(header,where)
        assert 'Вес: ' in header[2],(tag,header)
        if tag in ('gold','silver'):
            name=f('pack_label',raw[11],None,'COIN')
            assert header[0].strip()==name and 'Владелец: ' in header[1],(tag,name,header)
            assert result.count('Год чеканки — 30.')==1 and result.count('На лицевой стороне')==1
            if tag=='gold':
                assert result.startswith('В стопке 13 золотых монет.')
            else:
                assert result.startswith('Серебряная монета.')
        if tag=='water':
            assert header[1].strip()=='вода [3]' and result=='Здесь 3 порции воды.'
        if tag!='bag':
            parent=info['flask' if tag=='water' else 'bag'][0][0].strip()
            assert ('Вместилище — '+parent) in where,(tag,parent,where)
    frames=[s.split('\t') for s in read(folder/'cardmemory.txt').splitlines() if s]
    assert len(frames)==120 and {r[2] for r in frames}=={'0','54'}
    assert {(r[1],r[3]) for r in frames}=={(data[3][1],data[3][3])}
    for pos,row in enumerate(frames):
        assert row[0]=='card'+str(pos)
        assert visible(folder,row[0],expected['gold'])[1]==info['gold'],(folder.name,pos)
    print(folder.name,width,'columns, 120 frames, nested container, water and two coin faces OK')
    return width


if __name__=='__main__':
    cards,results,g,f=contents()
    widths=collections.defaultdict(set)
    for spec in sys.argv[1:]:
        name,_,prior=spec.partition(':')
        assert name.isalnum() and (not prior or prior.isalnum())
        folder=Q/name
        verify_overlay(folder)
        verify_finished(folder)
        if (folder/'coinproof.txt').exists():
            widths['recorded'].add(recorded(folder,cards,results,g,f,prior))
        else:
            widths['live'].add(inventory(folder,g,f))
    if len(sys.argv)>2:
        assert all(ws=={160,192} for ws in widths.values()),widths

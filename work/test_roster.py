from test_venues import fixture
from test_grammar import *
def symbols(doc):
    return {int(l.split('\t')[0]):[int(s) for s in l.split('\t')[1:] if s in ('11','12')] for l in doc.splitlines()}
def run(folder):
    prev,_=fixture('tryCritters2')
    txt,view=fixture(folder)
    errors=[s for s in txt('status').splitlines() if s.startswith('ERROR')]
    if errors:print('QA script errors',errors[:2])
    for key,n in [('penHex',10),('petHex',10),('officeHex',6)]:
        old=symbols(prev(key))
        new=symbols(txt(key))
        assert old==new,(key,old,new)
        assert sum(len(v) for v in new.values())>=n,(key,n)
    for name,x,start in [('penSelect',52,8),('livestock',11,13)]:
        a=view(name)
        for j,nm in enumerate(('Собака','Собака','Собака','Кошка','Кошка','Козёл','Самка яка','Самка яка','Козлёнок','Детёныш ламы')):
            y=start+3*j
            second='Без хозяина'+('. Нужно пастбище' if j>=5 else '')
            adj='ручной' if j in (5,8,9) else 'ручная'
            assert a[y][x:x+29].strip()==nm+'   ('+adj+')',(name,y,a[y][x:x+29])
            assert a[y+1][x:x+29].strip()==second,(name,y+1,a[y+1][x:x+29])
            if name=='livestock':assert a[y][50:70].strip()==('Одомашненный' if j in (5,8,9) else 'Одомашненная')
    header=view('kidSheet','UNIT/Overview')
    assert 'Ручной козлёнок без хозяина' in header[6]
    assert 'Меньше года' in header[17],header[17]
    assert symbols(txt('kidHex'))[17]==[12]
    assert 'Ручная собака без хозяина' in view('dogViewA')[6]
    a=view('rsMenu','Info/CREATURES')
    assert 'мастер по дереву' in a[17].lower() and 'Мастер По' not in a[17]
    assert 'Ниш Асдугузол, мастер по дереву' in view('rsUnit')[6]
    assert 'Ниш Асдугузол, мастер по дереву' in view('rsCandidates')[15]
    officials=view('rsMedical')
    assert 'Стодир Идтад' in officials[12] and '...' not in officials[12][:68]
    assert 'Ниш Асдугузол' in officials[27] and '...' not in officials[27][:68]
    assert 'Мастер По' not in officials[27]
    assert 'Ниш Асдугузол, главный лекарь' in view('rsAssign')[14]
    assert 'Рисен Иденробер, шахтёр' in view('rsAssigned')[12]
    for key,x,y,n in [('rsMenu',11,13,31),('rsCandidates',13,12,48),('rsAssign',52,11,45)]:
        lines=view(key)
        for k in range(7):
            line=lines[y+3*k][x:x+n].strip()
            assert line and not re.search(', [А-ЯЁ]|,$| По ',line),(key,k,line)
    def ids(s):
        return sorted(tuple(l.split('\t')[:4]) for l in s.splitlines())
    assert ids(prev('rawCitizen'))==ids(txt('rawCitizen'))
    for tag,phrase in [('buOne','1 житель'),('buTwo','2 жителя'),('buFive','5 жителей')]:
        v=view(tag,'Burrow')
        assert v[14][12:30].strip()==phrase,(tag,v[14])
    assert 'Рисен Иденробер, шахтёр' in view('rsBuUnits')[11]
    assert 'Выберите вагонетку' in view('rsCartChoice')[6]
    assert 'Маршрут 1' in view('rsCartChoice')[6]
    print(folder,'20 animal rows, 26 sex symbols, 7 citizens/3 lists, titles, assignments, 3 counts, route selection')
if __name__=='__main__':
    for s in sys.argv[1:]:run(s)

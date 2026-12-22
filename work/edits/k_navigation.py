from common import *
def apply(t):
    # All fifteen possible junctions use the same compass alphabet.
    cardinal=str.maketrans('NSEW','СЮВЗ')
    tracks={'Track':'Путь','Track/Ramp':'Путь/пандус','Ice Track':'Ледяной путь',
        'Ice Upward Track':'Ледяной путь вверх','Ice Downward Track':'Ледяной путь вниз',
        ' Track':' путь',' Upward Track':' путь вверх',' Downward Track':' путь вниз'}
    covered=collections.Counter()
    all_keys=set(t.data['dictionary'])|set(t.data['exe_dict'])
    for k in sorted(all_keys):
        m=re.fullmatch(r'(.+) \(([NSEW]{1,4})\)',k)
        if not m or m[1] not in tracks:continue
        covered[m[1]]+=1
        t.term(k,tracks[m[1]]+' ('+m[2].translate(cardinal)+')','existing')
    assert all(covered[x]==15 for x in tracks)
    axes={'up':'вверх','left':'влево','down':'вниз','right':'вправо'}
    for k in sorted(all_keys):
        m=re.fullmatch(r'Move keyboard cursor (up|down|left|right)(?: and (left|right))?( \(z\))?(?:, (fast|aux))?',k)
        if m:
            a,b,z,how=m.groups()
            step=axes[a]+('-'+axes[b] if b else '')
            if z:step='на уровень '+('выше' if a=='up' else 'ниже')
            t.term(k,'Клавиатурный курсор '+step+{'fast':', быстро','aux':', доп.',None:''}[how],'existing')
    changes={
        'Seek Patient for Suturing':'Искать пациента для наложения швов',
        'Seek Patient for Carry':'Искать пациента для переноски',
        'Seek Patient for Crutch':'Найти пациента, чтобы дать ему костыль',
        'Seek Patient for Immobilize Break':'Искать пациента для фиксации перелома',
        'Page secondary selector up':'Второй курсор на страницу вверх',
        'Page secondary selector down':'Второй курсор на страницу вниз',
        'the career change from ':'смена профессии с ',
        'Unit has misaligned bp modifiers.  Adjusting.':'Исправлены смещённые модификаторы частей тела существа.',
    }
    for k,v in changes.items():
        assert k in all_keys,k
        t.term(k,v,'existing')


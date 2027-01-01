"""Check native keys, compact reports and real adventure screens."""

import collections
import re
import sys

from common import BUILD, dec, enc, load_terms, rows
from evidence import Evidence
from test_adventure_text import initial


def static():
    lua,g,h,f=initial()
    keys = load_terms('adventure-reports.tsv')
    assert len(keys)==102
    # Keep these independent of the translation table. In particular, entering
    # a tunnel permits travel. The old caption incorrectly prohibited it.
    assert keys["You can't travel until you emerge from underground or enter a tunnel."]==(
        'Чтобы отправиться в путь, выйдите на поверхность или войдите в туннель.')
    assert keys['The signs lead northeast.']=='Следы ведут на северо-восток.'
    assert keys['You do not have a free grasp and your quiver and packs are full.']==(
        'Руки заняты, а колчан и рюкзаки полны.')
    assert keys['They look sick suddenly.']=='Похоже, внезапно стало плохо.'
    assert keys['It makes them look even more sick.']=='Похоже, от этого стало ещё хуже.'
    for table in ('exe_dict','dictionary'):
        entries={r[0]:r[1] for r in rows(table,BUILD)}
        for src,ru in keys.items():
            assert entries[src]==ru,(table,src,entries[src],ru)
    # DF vectors are indexed from 0. Keep native parent IDs, text and report
    # order intact while changing the temporary visible copies.
    make=lua.eval(b"""function(raw,id)
        local m={text=raw,id=id}
        return setmetatable({[0]={parent=m,str=raw}},{__len=function() return 1 end})
    end""")
    for ident,(src,ru) in enumerate(keys.items()):
        assert f('announcement',src,False)==ru
        assert f('announcement',re.sub('^You ','Вы ',src),True)==ru
        for kind in (b'upper',b'journal'):
            pre=make(enc(src),ident)
            h[b'previews'](pre,kind)
            assert dec(pre[0][b'str'])==ru,(src,dec(pre[0][b'str']))
            assert pre[0][b'parent'][b'text']==enc(src) and pre[0][b'parent'][b'id']==ident
    for raw,expected in [('Дварф божество','Божество в облике дварфа.'),
                         ('Человек божество','Божество в облике человека.'),
                         ('Кобольд божество','Божество в облике кобольда.'),
                         ('Рыжая рысь божество','Божество в облике рыжей рыси.'),
                         ('Великий Повар божество','Божество в облике «Великий Повар».'),
                         ('This site is the capital of Империя.','Столица цивилизации «Империя».'),
                         ('This site is a fortress of Стража.','Крепость сообщества «Стража».'),
                         ('This site is controlled by Совет.','Под властью сообщества «Совет».'),
                         ('This creature lives in Берег, Холм, and Мыс.','Места обитания — Берег, Холм и Мыс.'),
                         ('1st Granite in 30','1 Гранита 30-го года'),
                         ('Дварфийский','Дварфийский')]:
        assert f('log_event',raw)==expected
    print(len(keys),'journal messages and HUD copies verified')


def field(tag):
    test=Evidence(tag)
    hold='Чтобы ухватиться за опору, нужна свободная рука.'
    absent='Здесь не за что ухватиться.'
    first='Вы всё тщательно обыскали, но ничего не нашли.'
    second='Вы недавно обыскивали это место.'
    prone='Лёжа нельзя карабкаться или садиться верхом.'
    journal=test.snap('journalHold')
    bottom=' '.join(s.strip() for s in journal[2][30:])
    for msg in (hold,absent,first,second):
        test.expect(msg in bottom,'journal',msg)
    for key,msgs in [('SEARCH1',[first]),('SEARCH2',[second]),('HOLD1',[hold,absent]),('HOLD2',[prone]),
                     ('SHOOT',['Боеприпасы закончились.']),('NOCK',['У вас в руках нет стрелкового оружия.']),
                     ('MOVEMENT',['Как вы будете двигаться?','Скорость:']),('JUMP2',['Куда хотите прыгнуть?']),
                     ('SLEEP',['Поспать или подождать?','Длительность','часов без сна.']),
                     ('COMPANIONS',['Спутники']),('COMBAT',['Выберите тактику боя','Защита от натиска']),
                     ('ACTION',['Разделать тушу','Собрать каменный топор'])]:
        grid=test.snap('out'+key)[2]
        text=' '.join(' '.join(s[20:] for s in grid[2:]).split())
        for msg in msgs:
            test.expect(msg in text,key,msg)
        test.expect(not re.search('[a-zA-Z]{2,}',text.replace('Enter','')),key,'latin')
    src={r[4]:r[5] for r in test.table('hints') if len(r)>=6 and r[5]}
    test.expect(src.get('You need a free grasp to hold the terrain.')==hold,'original hold')
    test.expect(src.get('You cannot climb or mount while prone.')==prone,'original prone')
    assert test.result('field')
    return journal[:2]

def diary(tag):
    test=Evidence(tag)
    headers=('Договоры','События','Личности','Места','Группы','Края','Бестиарий','Артефакты','Интриги')
    w,h,rows=test.snap('people')
    test.expect(all(label in rows[0] for label in headers),'tabs',rows[0])
    data=collections.defaultdict(list)
    for section,i,name,title,body in test.table('peopleData'):
        if body:
            data[section].append((int(i),name,title,body.rstrip('|')))
        test.expect(not re.search('[a-zA-Z]',name+title+body),'untranslated',section,i,body)
    test.expect(sum(map(len,data.values()))==67,'visible cached entries')
    for (_,_,_,details),nation in zip(data['entity_entry'],['Кобольды','Люди','Дварфы','Гоблины',
                                                           'Кобольды','Гоблины','Дварфы'],strict=True):
        lines=details.split('||')
        test.expect(lines[0] in ('Власти поселения','Цивилизация') and lines[1]==nation,'people',details)
    for _,_,_,person in data['histfig_entry']:
        if 'Вы почитаете это божество' in person:
            test.expect(re.match('Божество в облике [а-яё-]+(?: [а-яё-]+)*[.]',person),'deity',person)
    event_grid=test.snap('tabEVENTS')[2]
    for i,name,title,body in data['adventure_log_event']:
        # A single-line title uses p_list_name only. The optional text box
        # is allocated for a wrapped name or when DF pre-wrapped the source.
        if title:
            test.expect(' '.join(title.split('|'))==name,'event box',name,title)
        else:
            test.expect(len(name)<=49,'unwrapped event title',name)
        cells=' '.join(s[:50].strip() for s in event_grid[2+5*i:2+5*i+(1 if not title else len(title.split("|")))]).strip()
        # Archived captures use the earlier label for a known presence.
        current=name.replace('Место встречи — ', 'Место пребывания — ', 1)
        test.expect(cells==name and 'Место пребывания — ' in current,'event name',i,cells,name)
        test.expect(re.match(r'Это случилось [0-9]+ Гранита 30-го года\.',body),'date',body)
    for i,_,_,body in data['bestiary_entry']:
        lines=body.split('||')[0].split('|')
        test.expect('ради' not in lines and 'с' not in lines,'orphan word',i,lines)
        test.expect(all(len(line)<=51 for line in lines),'bestiary wrap',i,lines)
    test.expect('ради ценной шерсти.' in data['bestiary_entry'][0][3],'alpaca')
    test.stats['entries']=sum(map(len,data.values()))
    assert test.result('diary')
    return w,h


if __name__=='__main__':
    static()
    for tag in sys.argv[1:]:
        if tag.startswith('playDiary'):
            diary(tag)
        else:
            field(tag)

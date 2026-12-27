"""Verify text in captured gameplay, including shortcuts and both display sizes."""
import re
import sys
from evidence import Evidence
from test_adventure_text import initial


def check(tag, runtime):
    _, _, _, f = runtime
    test = Evidence(tag)
    screens = set()

    def frame(name):
        w, h, lines = test.snap(name)
        screens.add((w,h))
        return lines

    def includes(name, *patterns):
        text = '\n'.join(frame(name))
        for pattern in patterns:
            test.expect(pattern in text, name, pattern)
        return text

    if tag.startswith('playForeign'):
        includes('civ0', 'Стать чужаком')
        hero = includes('hero', 'человеческое селение')
        test.expect(hero.count('Человеческое селение') >= 2 and 'Человеческий селение' not in hero, 'home')
    elif tag.startswith('playBag'):
        includes('pack', 'Ваш инвентарь', 'Груз: ', 'Верхняя часть тела', 'Нижняя часть тела')
        includes('shield','Лизнуть медный')
        includes('flask','Лизнуть бурдюк из кожи')
        for key in ('pack','pack2'):
            test.expect(re.search(r'Груз: [\d.,]+ из [\d.,]+',test.raw(key)),key,'weight')
        screen = frame('log')
        # A long pickup animation can finish while the journal opens. Require
        # the same message in both the HUD and the separate journal area.
        shown='\n'.join(frame('take')[:24]+screen[:24])
        msg = re.search(r'Вы подбираете (?:левой|правой) рукой медный (?:щит|баклер)\.',shown)
        assert msg,tag
        test.expect(any(r[0]=='take' and r[4].startswith('You pick up ') and r[5]==msg[0]
                        for r in test.table('messages')),'pickup report')
        test.expect(any(msg[0] in s for s in screen[30:]),'journal pickup')
        test.expect(any('Вы бросаете на землю медный' in s for s in screen[30:]),'journal drop')
        for s in ('drop','take','logEarly','log'):
            test.expect(not re.search(r'(?:You|Вы) (?:pick up |drop )|with your ',test.raw(s)),s)
        includes('packed','рюкзак из кожи','золотые монеты','серебряная монета','(Кирарлимул, 30)')
        rows=frame('packed')
        x=len(rows[0])-91
        owner=rows[6][x:].strip().removeprefix('Владелец: ')
        carrier=rows[20][x:].strip()
        test.expect(owner and carrier.startswith('Несёт '+owner) and '...' not in carrier,
                    'owner and carrier',owner,carrier)
        test.expect(not re.search(', [А-ЯЁ]',carrier),'profession case',carrier)
    elif tag.startswith(('playGear','playDye')):
        for i,who in enumerate(('Рисен Иденробер, шахтёр','Ниш Асдугузол, мастер по дереву',
                                'Мафол Утирликот, каменщик','Вуток Рунгаконул, чеканщик',
                                'Асоб Амнектоб, рыбак','Кол Лертетакрул, земледелец',
                                'Стодир Идтад, лидер экспедиции')):
            rows=frame('detail'+str(i))
            x=len(rows[0])-91
            owner=who if len(who)<=30 else who.partition(', ')[0]
            test.expect(rows[6][x:x+40].strip()=='Владелец: '+owner,'owner',i)
            test.expect(rows[20][x:x+41]==('Несёт '+who).ljust(41),'holder',i)
            test.expect(rows[20][x+41:x+49]=='Смотреть','native button',i)
    elif tag.startswith('playTurns'):
        journal=' '.join(s.strip() for s in frame('log')[30:] if s.strip())
        test.expect('Тикут Ликотэстил' in journal and 'Королева-консорт' in journal,'actor')
        for src,expected in (('is с трудом дышит','тяжело дышит!'),
                             ('железная булава','железной булавой'),
                             ('железо копьё','железным копьём'),
                             ('промахиваетесь','промахиваетесь по супруге короля')):
            if any(src in row[4] for row in test.table('acts')):
                test.expect(expected in journal,'journal',expected)
        for name in ['afterHit',*('turn'+str(i) for i in range(1,16)),'log']:
            screen=frame(name)
            main=' '.join(s[20:] for s in screen[2:-2])
            test.expect(not re.search('[a-zA-Z]{2,}',main),'turn text',name)
    elif tag.startswith('playUse'):
        kind=next(r[5] for r in test.table('bagRaw') if r[0]=='choices' and r[3]=='adventure_option_eat_drink_itemst')
        command,verb={'SHIELD':('Лизнуть','облизываете'),'FLASK':('Лизнуть','облизываете'),
                      'LIQUID_MISC':('Выпить','выпиваете'),'MEAT':('Съесть','съедаете')}[kind]
        menu=frame('choices')
        label=next(s.partition(command+' ')[2].strip() for s in menu if command+' ' in s)
        test.expect(label and not re.search('[a-zA-Z]',label),'target',label)
        sentence='Вы '+verb+' '+label+'.'
        includes('result',sentence)
        log=frame('log')
        test.expect(any(sentence in s for s in log[30:]),'journal action',sentence)
    elif tag.startswith('playFight'):
        includes('before','Поговорить с супругой короля','Осмотреть супругу короля')
        includes('combatOpts','Начать бой с супругой короля (Тикут Ликотэстил)?')
        includes('selection','Уклонение — ур. 2')
        includes('optionsBlow','Цель — верхняя часть тела','плотный удар')
        includes('confirm','Поговорить с супругой короля','Осмотреть супругу короля','Атаковать супругу короля')
        log=frame('log')
        test.expect('Вы сзади' in ' '.join(log[:20]) and 'Вы сзади' in ' '.join(log[45:]),'attack and journal')
        overview=includes('observed','Нужен приличный кабинет','Уклонение — ур. 13')
        test.expect(re.search('Брак: Кубук Колесоличинов +Признательность', overview), 'spouse column')
        gear=includes('belongings','Верхняя часть тела','Нижняя часть тела')
        test.expect(not re.search('паук[а-я]* +ука|Застрял в Верх тела',gear), 'truncated gear')
        wounds=includes('wounds','Верхняя часть тела — кожа','Верхняя часть тела — мышца','· ')
        test.expect('верх тела,' not in wounds and '· ·' not in wounds,'wound rows')
        description=includes('describe','верхняя часть тела')
        test.expect(not re.search(r'(сердце|печень|лёгкое)\s+сломан', description),'organ')
        if 'железное копьё' in gear:
            test.expect('Застряло в верхней части тела' in gear,'embedded spear')
    elif tag.startswith('playResidents'):
        includes('face0','В норме')
        bowyer=frame('face1')
        test.expect(any(row.rstrip().endswith('Изготовление луков — ур. 1') for row in bowyer),
                    'bowyer label has trailing characters')
        smith=frame('face3')
        test.expect(any('Художественная ковка — ур. 5  Все потребности удовлетворены' in row for row in smith),
                    'adjacent needs column')
        includes('units0','Асоб Амнектоб, рыбак','Рыбачить')
        includes('face4','Рыбачить','Нет отряда','Рыбалка — ур. 5')
        includes('gear4','Рыбачить')
        for i in range(7):
            overview=includes('face'+str(i),'Обзор','Здоровье')
            test.expect('Отряд: Нет' not in overview,'squad',i)
            gear=includes('gear'+str(i),'Верхняя часть тела','Нижняя часть тела','слой воды')
            test.expect(not re.search('[Вв]ерх тела|[Нн]из тела',gear),'body slot',i)
        includes('build','Мастерские')
        includes('jobs','Асоб Амнектоб, рыбак')
        includes('choosePile','разметить склад')
        includes('customOpen','Готовые товары','Самоцветы')
    elif tag.startswith('playOrders'):
        includes('newOrder','Изготовить мехи для «ремрит»','Любая мастерская')
        includes('adminPick','Организация — ур. 2','Нет подходящих навыков')
    elif tag.startswith('playOffice'):
        for y in (15,18,21,24,27,30,33):
            includes('pick'+str(y),'Никого не назначать','Нет подходящих навыков')
        includes('pick24','Организация — ур. 2')
        includes('pick33','Счетоводство — ур. 5')
        candidates=frame('pick30')
        for y,labels in [
                (11,['Запугивание — ур. 1','Беседа — ур. 2']),
                (12,['Убеждение — ур. 2','Переговоры — ур. 2','Обман — ур. 1']),
                (15,['Проницательность — 1','Оценка — ур. 4'])]:
            x=63+(len(candidates[y])-160)//2
            for n,label in enumerate(labels):
                cell=candidates[y][x+22*n:x+22*(n+1)]
                test.expect(cell==label.ljust(22),'candidate skill',y,n,cell)
        test.expect('Стодир Идтад, лидер экспедиции' in candidates[12]
                    and 'Рисен Иденробер, шахтёр' in candidates[15],'candidate names')
    elif tag.startswith('playWork'):
        includes('craftAdd','Ремесленная мастерская','Изготовить кольцо из бивня или зуба')
        includes('afterRing','Изготовить каменное кольцо')
    elif tag.startswith(('playMeet','playMoves')):
        includes('initial','Выберите, с кем заговорить','a Обратиться ко всем')
        for key in ('initial','nearby') if tag.startswith('playMeet') else ('initial',):
            group=frame(key)
            ids=[r[4] for r in test.table('talk') if r[0]==key and r[1]=='T' and r[3]=='adventure_option_talk_new_conversationst']
            for hf, who, title in [('27','Амас Нравственнопровожатыев','Безопасный'),
                                   ('30','Устут Оградопоискова','Защищённая Цитадель Щитов')]:
                if hf in ids:
                    test.expect(any('b '+who in row and title in group[y+1] for y,row in enumerate(group[:-1])),key,who)
                    test.expect(who+' — '+title in test.raw('hero'),key,'biography',hf)
                    test.stats['epithets']+=1
        if tag.startswith('playMeet'):
            for key, ins, acc in [('57','генералом','генерала'),('66','управляющим','управляющего'),
                                  ('69','командиром ополчения','командира ополчения')]:
                includes('menu'+key, 'a Поговорить с '+ins+' (','b Осмотреть '+acc+' (',
                         'c Развести костёр (','d Перейти к гладкому микроклиновому полу (')
        else:
            grid=frame('optionsBlow')
            options=[s for s in grid if '··' in s]
            test.expect(len(options)==5,'missing moves')
            for i,line in enumerate(options):
                test.expect(re.search(r'\b'+chr(97+i)+r' [^/·]+··+',line) and '/' not in line,'raw move',line)
            first=next(r[3] for r in test.table('myItems') if r[:3]==['inventory','0','WEAPON'])
            if first in ('железо короткий меч','железо боевой топор'):
                for src in ('шлёпаете/плоская сторона/','ударяете/навершие/'):
                    wanted=f('aim_weapon',(src+first)[:36],first,36)
                    test.expect(any(wanted+'··' in s for s in options),'weapon face',first,wanted)
    else:
        raise ValueError(tag)
    assert len(screens)==1 and test.result('play'), (tag,screens)
    return screens.pop()


if __name__=='__main__':
    r=initial()
    sizes={check(tag,r) for tag in sys.argv[1:]}
    assert sizes=={(160,66),(192,67)},sizes

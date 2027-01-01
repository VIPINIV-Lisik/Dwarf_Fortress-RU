import collections
import re
import sys

from common import BUILD, REP, W, dec, enc, read, to_tsv
from test_grammar import lua_init


def archived_revisions(tag):
    """Pin each changed recording to its exact English input and both Russian texts."""
    if tag in ('fortLife112SB', 'fortLife112WB'):
        # Both the alert list and its zoom popup recorded the pre-glossary wording.
        revisions = {}
        for idx, item, noun, action in (
            ('3', 'a green glass window', 'окна из зелёного стекла', 'установку'),
            ('15', 'a wooden pressure plate', 'деревянной нажимной плиты', 'установку'),
            ('16', 'a granite gear assembly', 'гранитной зубчатой передачи', 'сборку'),
            ('20', 'a screw pump', 'винтового насоса', 'установку'),
            ('25', 'a water wheel', 'водяного колеса', 'сборку'),
            ('26', 'a farm plot', 'грядки', 'обустройство'),
            ('28', 'a steel lever', 'стального рычага', 'установку'),
            ('29', 'a cage trap', 'ловушки-клетки', 'установку'),
        ):
            key = idx, f'The dwarves suspended the construction of {item}.'
            revisions[key] = (f'Дварфы приостанавливают строительство {noun}.',
                              f'Дварфы приостанавливают {action} {noun}.', 2)
        for idx, title, old, new in (('11', 'bookkeeper', 'счетовод', 'счетовода'),
                                     ('52', 'manager', 'управляющий', 'управляющего')):
            key = idx, f'Урист has been appointed to the position of {title}.'
            revisions[key] = (f'Урист получает назначение на должность «{old}».',
                              f'Урист вступает в должность {new}.', 2)
        revisions['51', 'Урист, Miner has been elected to the position of mayor.'] = (
            'Шахтёр Урист побеждает на выборах на должность «староста».',
            'Шахтёр Урист побеждает на выборах старосты.', 2)
        revisions['53', 'Урист has claimed the position of baron.'] = (
            'Урист занимает должность «барон».', 'Урист получает титул барона.', 2)
        return revisions
    if tag in ('tryAlert3','tryReports7'):
        revisions = {}
        for idx, source, old, new in (
            (64, 'is stricken by melancholy!', 'впадает в глубокое уныние!', 'впадает в тоску!'),
            (70, 'was spotted sneaking around!', 'пытается пробраться незаметно. Тревога!',
             'пытается прокрасться и попадается на глаза!'),
            (100, 'is partially paralyzed!', 'почти не может двигаться!', 'страдает от частичного паралича!'),
            (104, 'is completely paralyzed!', 'не может пошевелиться!', 'страдает от полного паралича!'),
            (106, 'has fully overcome the paralysis.', 'снова свободно двигается.', 'полностью оправляется от паралича.'),
            (110, 'has partially overcome the paralysis.', 'понемногу обретает способность двигаться.',
             'частично оправляется от паралича.'),
            (122, 'collapses and falls to the ground from over-exertion.', 'падает на землю без сил.',
             'падает на землю от перенапряжения.'),
            (124, 'passes out from exhaustion.', 'теряет сознание от истощения.', 'теряет сознание от изнеможения.'),
        ):
            for offset, prefix in enumerate(('', 'The ')):
                revisions[str(idx-offset), prefix+'рисен '+source] = ('Рисен '+old, 'Рисен '+new, 1)
        for idx, source, old, new in (
            ('18', 'You have partially overcome the paralysis.', 'Вы понемногу обретаете способность двигаться.',
             'У вас частично прошёл паралич.'),
            ('19', 'You are partially paralyzed!', 'Часть вашего тела парализована!', 'У вас частичный паралич!'),
            ('20', 'You are completely paralyzed!', 'Вы не можете пошевелиться!', 'У вас полный паралич!'),
            ('22', 'You are numb!', 'Вы ничего не чувствуете!', 'Вы теряете чувствительность!'),
            ('23', 'You are no longer stunned.', 'Вы приходите в себя.', 'У вас прошло оглушение.'),
            ('27', 'You collapse and fall to the ground from over-exertion.', 'Вы падаете на землю без сил.',
             'Вы падаете на землю от перенапряжения.'),
            ('28', 'You pass out from exhaustion.', 'Вы теряете сознание от истощения.',
             'Вы теряете сознание от изнеможения.'),
            ('31', 'You retch.', 'Вас тошнит.', 'У вас рвотные позывы.'),
            ('32', 'You retch!', 'Вас тошнит!', 'У вас рвотные позывы!'),
        ):
            revisions[idx, source] = (old, new, 1)
        return revisions
    if tag=='flora114ReportsA':
        revisions = {}
        prefix = 'Шахтёр Урист отменяет задание '
        revisions['103', 'Урист, Miner cancels Fish: No mechanism for trigger.'] = (
            prefix+'«Рыбалка». Нет механизма для подключения рычага.',
            prefix+'«Рыбалка». Нет механизма для источника сигнала.', 2)
        revisions['104', 'Урист, Miner cancels Kidnap: No trigger.'] = (
            prefix+'«Похищение». Нет рычага.', prefix+'«Похищение». Нет источника сигнала.', 2)
        door = 'Каменщик Урист отменяет задание «Изготовить каменную дверь». Нужен '
        revisions['320', 'Урист, Mason cancels Make rock door: Needs millstone.'] = (
            door+'жернов.', door+'жёрнов.', 2)
        for idx, job, old, new, why, reason in (
            ('28', 'Immobilize break', 'Наложить шину', 'Зафиксировать место перелома',
             'Nothing in cage', 'Клетка пуста'),
            ('59', 'Collect hive products', 'Сбор продуктов улья', 'Собрать продукты улья',
             'Nothing in building', 'В постройке пусто'),
            ('77', 'Pull the lever', 'Потянуть рычаг', 'Дёрнуть рычаг',
             'In existential crisis', 'Потерян смысл жизни'),
            ('78', 'Link a building to trigger', 'Связать постройку с рычагом', 'Подключить постройку',
             'Too insane', 'Безумие'),
            ('111', 'Beat criminal', 'Наказать преступника', 'Наказать преступника побоями',
             'Webbed', 'В паутине'),
            ('131', 'Store item in location', 'Отнести в заведение', 'Отнести предмет в заведение',
             'Interrupted by goblin', 'Помеха — гоблин'),
            ('145', 'Operate pump', 'Качать насос', 'Работать на насосе',
             'Need valid, active sand collection zone', 'Нужна действующая зона сбора песка'),
        ):
            key = idx, f'Урист, Miner cancels {job}: {why}.'
            revisions[key] = (f'Шахтёр Урист отменяет задание «{old}». {reason}.',
                              f'Шахтёр Урист отменяет задание «{new}». {reason}.', 2)
        for idx, job, label, why, old, new in (
            ('13', 'Make potash from lye', 'Получить поташ из щёлока',
             'No available colony', 'Нет свободной колонии', 'Нет доступного роя пчёл'),
            ('23', 'Release small creature', 'Отпустить мелкое существо',
             'No partner', 'Нет пары', 'Нет партнёра'),
            ('34', 'Suture', 'Наложить швы',
             'Already leading creature', 'Уже ведёт животное', 'Уже ведёт существо'),
            ('35', 'Set bone', 'Вправить кость',
             'No food available', 'Нет еды', 'Нет доступной еды'),
            ('38', 'Cage small animal', 'Посадить зверька в клетку',
             'Water source contaminated', 'Вода загрязнена', 'Источник воды загрязнён'),
            ('41', 'Drain aquarium', 'Слить воду из аквариума',
             'Bucket full of extraneous material', 'Ведро нужно опорожнить', 'Ведро заполнено другим материалом'),
            ('64', 'Melt a metal object', 'Переплавить металлическую вещь',
             'Experiencing emotional shock', 'Потрясение', 'Сильное потрясение'),
            ('69', 'Collect webs', 'Собрать паутину',
             'Anguished', 'Тоска', 'Сильные страдания'),
            ('80', 'Smooth wall', 'Сгладить стену',
             'Oblivious', 'Безразличие', 'Отрешённость'),
            ('92', 'Dig channel', 'Выкопать канал',
             'Forbidden area', 'Запретная зона', 'Вход в эту зону запрещён'),
            ('99', 'Clean self', 'Умыться',
             'Target too injured', 'Цель слишком изранена', 'Цель слишком тяжело ранена'),
            ('116', 'Collect taxes', 'Сбор налогов',
             'Using well', 'У колодца', 'Пользуется колодцем'),
            ('124', 'Store item in stockpile', 'Перенести предмет на склад',
             'Need bag containing powder suitable for cast application', 'Нужен мешок с гипсовым порошком', 'Нужен мешок с гипсовым порошком для повязки'),
            ('128', 'Store item in vehicle', 'Погрузить предмет в вагонетку',
             'No longer requested', 'Просьба больше не актуальна', 'Задание больше не требуется'),
            ('147', 'Load stone trap', 'Зарядить ловушку с камнем',
             'No available colony', 'Нет свободной колонии', 'Нет доступного роя пчёл'),
            ('157', 'Extract from fish', 'Получить экстракт из рыбы',
             'No partner', 'Нет пары', 'Нет партнёра'),
            ('168', 'Mint gold coins', 'Отчеканить золотые монеты',
             'Already leading creature', 'Уже ведёт животное', 'Уже ведёт существо'),
            ('169', 'Encrust iron sword', 'Инкрустировать железный меч',
             'No food available', 'Нет еды', 'Нет доступной еды'),
            ('172', 'Train the dog', 'Обучить собаку',
             'Water source contaminated', 'Вода загрязнена', 'Источник воды загрязнён'),
            ('175', 'Tint cloth', 'Подкрасить ткань',
             'Bucket full of extraneous material', 'Ведро нужно опорожнить', 'Ведро заполнено другим материалом'),
        ):
            key = idx, f'Урист, Miner cancels {job}: {why}.'
            revisions[key] = (f'Шахтёр Урист отменяет задание «{label}». {old}.',
                              f'Шахтёр Урист отменяет задание «{label}». {new}.', 2)
        return revisions
    if tag in ('playGoodsJ1','playGoodsWideJ1'):
        start='Шахтёр Урист отменяет задание «Перенести предмет на склад». Нужны '
        return {('10','Урист, Miner cancels Store item in stockpile: Needs nickel silver bars.'):
                (start+'мельхиоровые слитки.', start+'нейзильберовые слитки.', 2),
                ('20','Урист, Miner cancels Immobilize break: Needs bag of plaster powder.'):
                ('Шахтёр Урист отменяет задание «Наложить шину». Нужен мешок с гипсовым порошком.',
                 'Шахтёр Урист отменяет задание «Зафиксировать место перелома». Нужен мешок с гипсовым порошком.', 2)}
    if tag in ('floraUINat3','floraUINat4'):
        plants='Фермер Урист отменяет задание «Обработать растения». Нужно 2 растения '
        meal='Повар Урист отменяет задание «Приготовить еду». Нужно 5 листьев '
        seeds='Фермер Урист отменяет задание «Посеять семена». Нужно 3 боба '
        return {
            ('35','Урист, Farmer cancels Process plants: Needs 2 onion plants.'):
                (plants+'лука.', plants+'репчатого лука.', 1),
            ('37','Урист, Cook cancels Prepare meal: Needs 5 onion leaves.'):
                (meal+'лука.', meal+'репчатого лука.', 1),
            ('44','Урист, Farmer cancels Plant seeds: Needs 3 red beans.'):
                (seeds+'красной фасоли.', seeds+'фасоли адзуки.', 1),
        }
    return {}


def check():
    L,m,G,tr=lua_init()
    rows=[r.split('\t') for r in read(BUILD/'df-ru/adaptation/reports.tsv').splitlines() if '\t' in r]
    examples={'X':'Урист','A':'кирка','B':'каменщик'}
    def sample(m):
        return examples[m[1]]
    def expected(m):
        if examples['X']=='гоблин' and m[1] in ('X:gen','X:acc'):
            return 'гоблина'
        return {'A:acc':'кирку','A:ins':'киркой','A:gen':'кирки','A:pre':'кирке'}.get(m[1],examples[m[1][0]])
    miss=[]
    out=[]
    for src,ru in rows:
        # These templates demand an oblique case. Exercise it with a known
        # animate noun. Bare names use a separate nominative construction.
        examples['X']='гоблин' if any(s in src for s in (
            'spotted sneaking around', 'paraly', 'no longer stunned')) else 'Урист'
        s=re.sub('{([XAB])}',sample,src)
        goal=re.sub('{([^}]+)}',expected,ru)
        goal=goal[0].upper()+goal[1:]
        result=dec(tr[b'translate_report'](enc(s)) or b'')
        out.append((s,goal,result))
        if result!=goal:
            miss.append((s,goal,result))
    (REP/'reports-ui.tsv').write_text(to_tsv(out),'utf8')
    print('templates',len(out),'test mismatches',len(miss),'latin',sum(bool(re.search('[a-zA-Z]',x[-1])) for x in out))
    for src,e,r in miss[:7]:
        print(src[:87],e[:70],r[:69])
    assert rows and not miss and all(not re.search('[a-zA-Z]',r[-1]) for r in out)
def trial(tag):
    p=W/'screens'/tag
    L,m,G,tr=lua_init()
    result=[]
    if (p/'groupAll.txt').exists():
        a=[s.split('\t') for q in sorted(p.glob('sent[0-9]*.txt'),key=lambda f:int(f.stem[4:])) for s in read(q).splitlines()]
        b=read(p/'groupAll.txt').splitlines()
        shown=[]
        for line in b:
            if '\t' not in line:
                continue
            k,value=line.split('\t',1)
            if not k.isdigit():
                continue
            if int(k)%3==0:
                shown.append(value.strip())
            elif value:
                shown[-1]=(shown[-1]+' '+value.strip()).strip()
        for i,(idx,temp,inp) in enumerate(reversed(a)):
            expected=dec(tr[b'translate_report'](enc(inp)) or b'')
            actual=shown[i] if i<len(shown) else ''
            result.append((idx,inp,expected,actual))
    for q in sorted(p.glob('psent[0-9]*.txt'),key=lambda f:int(f.stem[5:])):
        nn=q.stem[5:]
        a=[s.split('\t') for s in read(q).splitlines()]
        b=read(p/('win'+nn+'.txt')).splitlines()
        shown=[]
        for line in b:
            if '\t' not in line:
                continue
            k,value=line.split('\t',1)
            if not k.isdigit():
                continue
            if int(k)%3==0:
                shown.append(value.strip())
            elif value:
                shown[-1]=(shown[-1]+' '+value.strip()).strip()
        for i,(idx,temp,inp) in enumerate(reversed(a)):
            expected=dec(tr[b'translate_report'](enc(inp)) or b'')
            actual=shown[i] if i<len(shown) else ''
            result.append((idx,inp,expected,actual))
    for q in sorted(p.glob('sent[0-9]*.txt'),key=lambda f:int(f.stem[4:])):
        nn=q.stem[4:]
        a=[s.split('\t') for s in read(q).splitlines()]
        b=read(p/('msg'+nn+'.txt')).splitlines()
        shown=[b[i-1][6:125].rstrip() for i,s in enumerate(b) if s[6:11] in ('Date:','Дата:')]
        for i,(idx,temp,inp) in enumerate(reversed(a)):
            expected=dec(tr[b'translate_report'](enc(inp)) or b'')
            actual=shown[i] if i<len(shown) else ''
            result.append((idx,inp,expected,actual))
    revisions=archived_revisions(tag)
    seen=collections.Counter()
    failures=[]
    for row in result:
        idx,source,current,recorded=row
        key=idx,source
        if key in revisions:
            old,new,_=revisions[key]
            seen[key]+=1
            if recorded!=old or current!=new:
                failures.append(row)
        elif current!=recorded:
            failures.append(row)
    assert seen=={key:value[2] for key,value in revisions.items()},(tag,seen,revisions)
    print(tag,'actual',len(result),'revised',sum(seen.values()),'mismatch',len(failures),'latin',sum(bool(re.search('[a-zA-Z]',x[-1])) for x in result))
    (REP/(tag+'-qa.tsv')).write_text(to_tsv(result),'utf8')
    (REP/(tag+'-bad.tsv')).write_text(to_tsv(failures),'utf8')
    for index, _, _, recorded in failures[:14]:
        print(index, recorded[:90])
    assert result and not failures and all(r[-1] and not re.search('[a-zA-Z]',r[-1]) for r in result)


if __name__ == '__main__':
    check()
    for tag in sys.argv[1:]:
        trial(tag)

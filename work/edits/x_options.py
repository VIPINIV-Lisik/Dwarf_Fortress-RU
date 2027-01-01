"""Options in the main menu and during play. Only change display strings."""
import re
from common import load_terms


def apply(t):
    # The stock settings templates document the units and threshold semantics.
    # Traffic weights count steps per tile. The store-distance offsets apply to
    # a matching container, not the distance to the stockpile as a whole.
    captions = load_terms('options.tsv')
    for axis,ru in (('Horizontal','по горизонтали'),('Vertical','по вертикали')):
        for suffix,domain in (('',''),(' (fast)','быстрой '),(' (world)',''),(' (world, fast)','быстрой ')):
            where=' (мир)' if 'world' in suffix else ''
            captions[f'{axis} keyboard scroll tiles{suffix}']=f'Шаг {domain}прокрутки клавишами {ru}{where}, клеток'
    # Existing fragments keep the user's actual key name between them.
    captions.update(load_terms('macro-keys.tsv'))
    for src,dst in captions.items():
        assert src in t.data['exe_dict'] or src in t.data['dictionary'],src
        t.term(src,dst,'existing')
    directions={'up':'вверх','down':'вниз','left':'влево','right':'вправо'}
    for key in sorted(set(t.data['dictionary'])|set(t.data['exe_dict'])):
        m=re.fullmatch(r'(Adventure: )?[Mm]ove view/cursor ((?:up|down)(?: and (?:left|right))?|left|right)( \(z\))?(?:, (fast|aux))?',key)
        if m:
            prefix,direction,level,pace=m.groups()
            move='-'.join(directions[d] for d in direction.split(' and '))
            if level:
                move='на уровень '+('выше' if direction=='up' else 'ниже')
            label=('Приключения — ' if prefix else '')+'Камера или курсор '+move
            if pace:
                label+=', быстро' if pace=='fast' else ' (доп.)'
            t.term(key,label,'existing')
        m=re.fullmatch(r'String: Character (0[3-9]\d|1[0-2]\d)',key)
        if m and 32<=int(m[1])<=126:
            char=chr(int(m[1]))
            label='Пробел' if char==' ' else 'Ввести «'+char+'»'
            t.term(key,f'{label} (код {m[1]})','existing')
        m=re.fullmatch(r'Custom: (.*?)(Up|Down|Left|Right)',key)
        if m and 'Pg' not in key:
            t.term(key,'Сочетание: '+m[1]+directions[m[2].lower()],'existing')
    # Never translate a free-standing number or a preposition as a key.
    for mod in ('','Shift+','Ctrl+','Alt+','Shift+Ctrl+','Shift+Alt+','Ctrl+Alt+'):
        t.term(mod+'Page Up',mod+'PgUp','ui')
        t.term(mod+'Page Down',mod+'PgDn','ui')
    for mod in ('Shift','Ctrl','Alt','Shift+Ctrl','Shift+Alt','Ctrl+Alt'):
        for en,ru in directions.items():
            t.term(mod+'+'+en.title(),mod+'+'+ru,'ui')
        for d in ('up','down'):
            t.term(mod+'+Mwheel '+d,mod+'+колесо '+directions[d],'ui')
        for n in range(10):
            t.term(mod+'+Numpad '+str(n),mod+'+цифр. '+str(n),'ui')

"""The Wanderer's wilderness species and the biography of a newcomer."""

import re
import sys

from common import BUILD, W, dec, enc, read
from evidence import Evidence


def clean(text):
    return ' '.join(text.replace('|',' ').split())


def stories():
    from lupa.lua53 import LuaRuntime
    lua=LuaRuntime(encoding=None)
    path=BUILD/'df-ru'
    prefix=(path.relative_to(W.parent).as_posix()+'/').encode('ascii')
    grammar=lua.execute((path/'adaptation/grammar.lua').read_bytes().replace(b"'df-ru/",b"'"+prefix))
    grammar[b'load'](prefix+b'phrases.txt')
    handlers=lua.execute((path/'adaptation/background.lua').read_bytes())(grammar)
    jobs=[
        ('шахтёр','шахтёр','человеческий селение','человеческое селение'),
        ('прядильщик','прядильщик','дварфийский крепость','дварфийская крепость'),
        ('зашиватель ран','специалист по наложению швов','дварфийский пригорки','дварфийские пригорки'),
        ('бумажник','бумажный мастер','эльфийский лесное убежище','эльфийское лесное убежище'),
    ]
    n=0
    for src,lead in (
        ('You emerged from the wilds and came to be a ', 'Вы пришли из диких земель.'),
        ('Вы вышли из глуши, чтобы стать ', 'Вы пришли из диких земель.'),
        ('Вы вышли из глуши и сумели проявить себя положительно перед местными.  Наконец, вы стали ',
         'Вы пришли из диких земель и заслужили уважение местных жителей.'),
        ('You emerged from the wilds and managed to prove yourself to the locals.  Now you are finally a ',
         'Вы пришли из диких земель и заслужили уважение местных жителей.'),
    ):
        for noun,job,adj,kind in jobs:
            before=src+noun+' in Тихокирка, a '+adj+'.'
            after=lead+' Теперь вы — '+job+'. Ваш дом — '+kind+' Тихокирка.'
            for g in (0,1):
                got=dec(handlers[b'background_text'](enc(before),g))
                assert got==after,(before,got,after)
                n+=1
        for role,service in (
            ('стражник крепости','Теперь вы служите в крепостной страже. Ваш правитель — Бим Дозоромолотов.'),
            ('доверенное лицо','Теперь вы — доверенное лицо правителя по имени Бим Дозоромолотов.'),
        ):
            before=src+role+' на службе у правителя по имени Бим Дозоромолотов in Тихокирка, a дварфийский крепость. Судьба зовет!'
            after=lead+' '+service+' Ваш дом — дварфийская крепость Тихокирка. Судьба зовёт!'
            for g in (0,1):
                got=dec(handlers[b'background_text'](enc(before),g))
                assert got==after,(before,got,after)
                n+=1
    print('Wilderness biographies',n)
    labels=0
    names=set()
    long=0
    for path in (BUILD/'data/vanilla').glob('vanilla_creatures*/objects/creature*.txt'):
        for raw in read(path).split('[CREATURE:')[1:]:
            if not re.search(r'\[APPLY_CREATURE_VARIATION:ANIMAL_PERSON(?:_LEGLESS)?\]',raw):
                continue
            code=raw.partition(']')[0]
            name=re.search(r'\[NAME:([^:\]]+)',raw)[1]
            noun='человек-вапити' if code=='ELK_MAN' else name
            assert noun not in names,(code,noun)
            names.add(noun)
            acc='человека-вапити' if code=='ELK_MAN' else dec(grammar[b'inflect'](enc(noun),4))
            assert acc.startswith('человека-') and len('Выбрать '+acc)<=50,(code,acc)
            assert len('Здесь можно начать игру за '+acc+'.')<=69,(code,acc)
            for label in {name,*re.findall(r'\[CASTE_NAME:([^:\]]+)',raw)}:
                labels+=1
                if len(label)<=24:
                    continue
                long+=1
                parts=[dec(s) for s in grammar[b'wrap'](enc(label),24).values()]
                assert len(parts)==2 and max(map(len,parts))<=24 and ' '.join(parts)==label,(label,parts)
    assert len(names)==285 and labels==565 and long==50,(len(names),labels,long)
    print('Wilderness catalog',len(names),'species',labels,'titles',long,'long titles')


def character(test,selection):
    log={row[0]:row[1:] for row in test.table('backgrounds')}
    fields=dict(test.table('paths'))
    name=selection[7] if selection[6]!='ELK_MAN' else 'человек-вапити'
    test.expect(fields.get('chosen_race')==selection[4] and fields.get('chosen_destiny')=='2'
                and fields.get('chosen_is_from_wilderpop_or_feature')=='true','race and path',selection[:7])
    if 'wildcheck emptycard' in test.raw('plan'):
        first=test.table('origins')[0]
        test.expect(fields.get('civ_desc_id')=='-1' and first[2]==first[3] and first[4]
                    and 'цивилизация «' in test.raw(first[0]),'missing first civilization tooltip')
        test.stats['first_tooltips']+=1
    test.expect(name.capitalize()+' — странник' in test.raw('civ0'),'origin heading',name)
    test.expect(log['roleOne'][3]==log['home'][3] and log['religion'][4]==log['roleOne'][4],
                'lost home or occupation')
    if (test.path/'jobChange.txt').is_file():
        slot,y,old,new=test.table('jobChange')[0]
        options=test.table('occupations')
        test.expect(old!=new and old==log['roles'][4] and new==log['roleOne'][4],
                    'did not change occupation',old,new,log['roles'][4],log['roleOne'][4])
        test.expect(options[int(slot)][2]==new and int(y)==26+3*int(slot),'selected job row',slot,y)
        test.stats['changes']+=1
    else:
        test.expect(False,'no distinct occupation selected')
    badges=test.table('wildBadges')
    test.expect([r[0] for r in badges]==['home','roles','roleOne','religion','skills','wildLook','traits'],'tabs')
    markers=set()
    for tag,key,sex,original,mode,marker in badges:
        w,h,page=test.snap(tag)
        expected=original.replace('-лось','-вапити') if key=='ELK_MAN' else original
        title=page[10][52:104].strip().rstrip(',')
        if len(original)>24:
            tail=page[11][54:80].strip()
            test.expect(title and tail and len(title)<=24 and len(tail)<=24,tag,'wrapped title',title,tail)
            title=title+' '+tail
            test.stats['wrapped']+=1
        test.expect(key==selection[6] and title==expected.capitalize(),tag,'header',key,title,expected)
        test.expect(not re.search(r'[a-zA-Z]|дварфийский пригорки|человеческий селение',
                                  '\n'.join(page)),tag,'language or agreement')
        x=54+min(len(original),24)+2
        glyph={0:12,1:11}[int(sex)]
        test.expect(marker.startswith(f'{x}:{glyph}:') and ',' not in marker,tag,'sex mark',marker,x,glyph)
        markers.add(marker)
        if tag in log:
            rec=log[tag]
            body=clean(rec[9])
            actual=' '.join(s[:52].strip() for s in page[16:23] if s[:52].strip())
            test.expect(actual==body and body.startswith('Вы пришли из диких земель') and 'Ваш дом — ' in body,
                        tag,'biography',actual,body)
            if rec[4]=='RECRUIT':
                if 'крепостной страже' in body:
                    test.expect(re.search(r'Ваш правитель — [А-ЯЁ][^.]+\.',body) is not None,tag,'ruler name',body)
                    test.stats['guards']+=1
                else:
                    test.expect(re.search(r'доверенное лицо правителя по имени [А-ЯЁ][^.]+\.',body) is not None,
                                tag,'confidant and ruler',body)
                    test.stats['confidants']+=1
                test.expect('Судьба зовёт!' in body and 'уважение местных жителей' in body,
                            tag,'career',body)
            test.expect(rec[0]==key and rec[1]==sex,tag,'species or sex')
            test.stats['biographies']+=1
        if tag=='wildLook':
            src=next(s for field,_,s in test.table('wildPerson') if field=='appearance_text')
            if key=='ELK_MAN':
                src=src.replace('Человек с головой лося.','Человек с головой оленя вапити.')
            x=w//2-39
            actual=clean(' '.join(s[x:x+75] for s in page[17:h-15]))
            test.expect(actual==clean(src),tag,'appearance',actual,clean(src))
            if key=='ELK_MAN':
                test.expect('головой оленя вапити' in actual,tag,'species in appearance')
    test.expect(len(markers)==1,'unstable marker')
    test.stats['headers']=len(badges)


def check(trial):
    test=Evidence(trial)
    forms={q[1]:q[4] for line in read(BUILD/'df-ru/phrases.txt').splitlines()
           if len(q:=line.split('\t'))>=7 and q[0]=='C'}
    rows=test.table('wild')
    portrait=(test.path/'wildBadges.txt').is_file()
    if portrait:
        test.expect(len(rows)==1,'one selected species')
        character(test,rows[0])
    else:
        test.expect(len(rows)>16,'not enough entries',len(rows))
    identifiers=set()
    for pos,row in enumerate(rows):
        index,total,y,pick,race,hover=map(int,row[:6])
        key,nom,plural,desc=row[6:]
        tag='species'+str(index)
        w,h,page=test.snap(tag)
        test.expect(index==pick and race==hover and (portrait or (index==pos and len(rows)==total)),
                    tag,'selection',pos,pick,race,hover,total)
        test.expect(key not in identifiers,tag,'duplicate creature',key)
        identifiers.add(key)
        name='человек-вапити' if key=='ELK_MAN' else nom
        acc='человека-вапити' if key=='ELK_MAN' else forms.get(nom)
        title=page[y][10:52].strip()
        test.expect(title==name[0].upper()+name[1:],tag,'list name',title,name)
        button=page[h-3][2:52].strip()
        test.expect(acc and button=='Выбрать '+str(acc),tag,'button',button,acc)
        test.expect('Назад' in page[h-3][53:],tag,'return')
        src=desc.split('|')
        lines=[line[55:132].strip() for line in page[h-7-len(src):h-7]]
        tip=' '.join(s for s in lines if s)
        split=src.index('') if '' in src else -1
        test.expect(split>0 and lines[0]=='Здесь можно начать игру за '+str(acc)+'.'
                    and not any(lines[1:split+1]),tag,'help',lines[:split+1])
        if split>1:
            test.stats['wrapped_leads']+=1
        test.expect(not re.search(r'[a-zA-Z]|\.\.\.',tip),tag,'untranslated',tip)
        expected=clean(' '.join(src[split+1:]))
        if key=='ELK_MAN':
            expected='Человек с головой оленя вапити.'
        body=clean(' '.join(lines[split+1:]))
        test.expect(body and body==expected,tag,'description',body,expected)
        test.stats['choices']+=1
        if key=='ELK_MAN':
            test.expect('головой оленя вапити' in tip,tag,'elk',tip)
        if key=='MOOSE MAN':
            test.expect('лося' in tip,tag,'moose',tip)
        if ' ' in nom:
            test.stats['multiword']+=1
    return test.result('adv-wild')


if __name__=='__main__':
    if sys.argv[1:]:
        assert all([check(name) for name in sys.argv[1:]])
    else:
        stories()

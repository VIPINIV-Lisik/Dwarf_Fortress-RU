"""Descriptions on the Adventure Mode skill and attribute panels."""

import re
import sys

from common import BUILD, enc, rows
from evidence import Evidence


def descriptions():
    terms=dict(rows('exe_dict',BUILD))
    groups={
        'Affects physical size, attack power, charging, armor ungainliness, throwing power, carrying capacity, and movement speed.':
            ('натиск','доспех','броск','груз','скорост','размер'),
        'Affects trap detection, ambusher detection, charge defense, and provides enemy attack information.':
            ('засад','ловуш','натиск','атак'),
        'Affects wrestling and charging.':('борьб','натиск'),
        'Affects charging, your combat opportunities, and enemy combat opportunities.':('натиск','противник'),
        'Not useful unless you retire and subsequently become a resident in Fortress mode.':('крепост','отойдёт от дел'),
        'Partially used in place of low musical performance skills.':('частич','музык'),
        'Partially used in place of low melee skills.':('частич','ближн'),
        'Partially used in place of low ranged skills.':('частич','дальн'),
        'Required to climb difficult surfaces safely.':('сложн','безопас'),
        'Required to swim well without floundering.':('плава','уверенн'),
        'A novice level is required to read anything.':('чита','1-го уровня'),
        'Affects ability to block melee and ranged attacks with a shield.':('щит','ближн','дальн'),
        'Affects ability to dodge melee and ranged attacks.':('уклон','ближн','дальн'),
        'Affects response to attempts at flattery in arguments and generally.':('лесть','спор'),
        'Affected by attributes:':('характеристик',),
        'Affects stamina recover, ability to remain standing when tired, and breath.':('сил','дыхан','ног'),
    }
    errors=[]
    for key,stems in groups.items():
        value=terms[key]
        # Reject «пенсия» and its forms, but keep «компенсирует» in skill hints.
        if (not all(x in value.lower() for x in stems)
                or re.search(r'замах|\bпенси|каких-либо|\bатрибут|барахта|интерпретир',value.lower())
                or len(enc(value))!=len(value)):
            errors.append((key,value))
    print('description checks',len(groups),'failures',len(errors))
    for k,v in errors[:4]:
        print(k,v)
    assert not errors


def panels(trial):
    test=Evidence(trial)
    entries=test.table('hints')
    names={'att':{},'skill':{}}
    pages={}
    cards={}
    w,h,initial=test.snap('custom0')
    count=(h-24)//3+1
    for i in range((119+count-1)//count):
        page=test.snap('custom'+str(i))[2] if i else initial
        pages[i]=page
        test.expect(test.raw('custom'+str(i))==test.raw('return'+str(i)),'after closing help',i)
    for tag,kind,code,x,y,*box in entries:
        ix=int(tag[len(kind):])
        page=pages[ix//count]
        x,y=int(x)-1,int(y)
        name=page[y][x:x+52].split(' — ')[0].strip()
        names[kind][box[0]]=name
        cards[tag]=(kind,name,box,x,y,page)
    test.expect(len(names['att'])==19 and len(names['skill'])==119 and len(cards)==138,'complete set')
    for native,expected in [('Арбалет','Арбалеты'),('Щит','Владение щитом'),('Стрельба','Дальний бой'),
                             ('Рукопашный бой','Ближний бой'),('Фокус','Сосредоточенность')]:
        test.expect(names['skill'].get(native,names['att'].get(native))==expected,native,expected)
    groups=0
    links={'att':set(),'skill':set()}
    for tag,(kind,name,box,x,y,page) in cards.items():
        _,_,r=test.snap(tag)
        left=x+20
        top=min(y,max(17,h-6-len(box)))
        last=min(h-6,top+len(box))
        lines=[s[left:left+48].rstrip() for s in r[top:last]]
        test.expect(lines[0]==name,tag,'title',name,lines[0])
        test.expect(not any(re.search(r'[a-zA-Z]|и т\. д\.|\.\.\.|замах|барахта|на пенсию',s) for s in lines),
                    tag,'unfinished help')
        # Compare the native text box with the final visible panel.
        # The two lists have independent terminology for the same word.
        k='Связанные навыки' if kind=='att' else 'Важные характеристики'
        pos=box.index(k) if k in box else len(box)
        test.expect(pos<len(box) or (kind=='att' and box[0] in ('Восстановление','Иммунитет')
                                   and 'Не влияет на навыки.' in box),tag,'missing references')
        test.expect(lines[1:pos]==[s.rstrip() for s in box[1:pos]],tag,'description',lines[1:pos])
        if pos<len(box):
            aliases=names['skill' if kind=='att' else 'att']
            expect=[[],[]]
            for term in box[pos+1:]:
                base=term.removesuffix(' (слабо)')
                test.expect(base in aliases,tag,'cross-reference',base)
                expect[base!=term].append(aliases.get(base,base))
            seen=[[],[]]
            if len(box)>len(lines):
                groups+=1
                minor=None
                for s in lines[pos:]:
                    if s in ('Основное влияние','Слабое влияние'):
                        minor=s=='Слабое влияние'
                    elif s:
                        test.expect(minor is not None,tag,'group title')
                        seen[bool(minor)].extend(s.rstrip(',').split(', '))
            else:
                test.expect(lines[pos]==k,tag,'linked skills',lines[pos])
                for term in lines[pos+1:]:
                    base=term.removesuffix(' (слабо)')
                    seen[base!=term].append(base)
            test.expect(seen==expect,tag,'all linked names and weights',seen[0][:3],expect[0][:3])
            for weight,group in enumerate(seen):
                for other in group:
                    pair=(name,other) if kind=='att' else (other,name)
                    links[kind].add((*pair,weight))
        for j in range(17,h-6,3):
            # The column on the other side must not change.
            side=slice(0,w//2) if kind=='skill' else slice(w//2,w)
            test.expect(r[j][side]==page[j][side],tag,'other column',j)
            nearby=r[j][x:left]
            test.expect(nearby.strip() and not re.search('[a-zA-Z]',nearby),tag,'visible label',j,nearby)
            if top-1<=j<=last:
                # The tooltip occupies all but 18 cells of the label. With
                # longer labels the grade or rank is on the following line.
                level=page[j][x:x+52].partition(' — ')[2].strip()
                visible=' '.join(s[x:left].strip() for s in r[j:j+2]).strip()
                short=level.replace('нет опыта','0').removeprefix('ур. ')
                test.expect(visible.endswith(level) or visible.endswith(' — '+short),
                            tag,'retained grade',j,level,visible)
            if j<top-1 or j>last:
                test.expect(r[j][x:left]==page[j][x:left],tag,'outside panel',j)
        if w==192:
            price=w-18 if kind=='skill' else w//2-20
            test.expect(all(r[j][price:price+8]==page[j][price:price+8] for j in range(17,h-6,3)),
                        tag,'prices')
    test.expect(groups>=5,'long lists',groups)
    test.expect(len(links['att'])==517 and links['att']==links['skill'],'reciprocal links',
                len(links['att']),len(links['skill']),list(links['att']^links['skill'])[:3])
    test.stats.update(skills=len(names['skill']),attributes=len(names['att']),grouped=groups,links=len(links['att']))
    return test.result('adv-hints')


if __name__=='__main__':
    if sys.argv[1:]:
        assert all([panels(trial) for trial in sys.argv[1:]])
    else:
        descriptions()
